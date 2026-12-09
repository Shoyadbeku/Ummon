"""Oshxona rekvizitlari va qahramon yordamchilari (qiltanoq videosi).

- fish_plate: oq oval likopcha + qovurilgan baliq (yuqori fileti yeyilgan: umurtqa va qovurg'a suyaklari ko'rinadi), limon.
- uzbek_non: protsedural o'zbek noni (qalin qizarib pishgan chekka, o'rtasi chekich naqshli, kunjut + sedana).
- torn_bread_in_hand / fish_bite_in_hand: chap qo'ldagi non bo'lagi / baliq bo'lagi (Drinking harakati bilan og'izga).
- throat_grab: o'ng qo'l IK bilan tomoqni ushlaydi (Neck fazosi).
- overlay_bends: Spine/Neck/Head ga qo'shimcha burilishlar (yutish, yo'tal, silkinish) — NLA COMBINE.
"""
import math
import os
import random

import bmesh
import bpy
from mathutils import Matrix, Vector

import common as C

BK = lambda *p: os.path.join(C.ASSETS, "bk", *p)
PH = lambda *p: os.path.join(C.ASSETS, "ph", *p)
TOP = 0.9405     # stol usti (ray_cast bilan o'lchangan; kitchen.TOP 0.935 eski qiymat)
FISH_LOC = Vector((0.17, -0.15, TOP))
NON_LOC = Vector((0.55, -0.1, TOP))


# ------------------------------------------------------------------ geometriya yordamchilari
def revolve(name, prof, seg=96, sy=1.0):
    """prof: [(r, z)] — Z atrofida aylantirilgan sirt."""
    bm = bmesh.new()
    rings = []
    for r, z in prof:
        if r < 1e-6:
            rings.append([bm.verts.new((0, 0, z))])
            continue
        rings.append([bm.verts.new((r * math.cos(2 * math.pi * i / seg), sy * r * math.sin(2 * math.pi * i / seg), z))
                      for i in range(seg)])
    for a, b in zip(rings, rings[1:]):
        if len(a) == 1:
            for i in range(seg):
                bm.faces.new((a[0], b[i], b[(i + 1) % seg]))
        elif len(b) == 1:
            for i in range(seg):
                bm.faces.new((a[i], b[0], a[(i + 1) % seg]))
        else:
            for i in range(seg):
                bm.faces.new((a[i], b[i], b[(i + 1) % seg], a[(i + 1) % seg]))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = C.link(bpy.data.objects.new(name, me))
    C.smooth(o)
    return o


def import_gltf(path, loc=(0, 0, 0), rot_z=0.0, scale=1.0, name=None):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    root = C.link(bpy.data.objects.new(name or (os.path.basename(path) + "_root"), None))
    for o in new:
        if o.parent is None:
            o.parent = root
    root.location = loc
    root.rotation_euler[2] = rot_z
    root.scale = (scale,) * 3
    return root, new


# ------------------------------------------------------------------ materiallar
def fried_skin():
    m = C.principled("FriedSkin", (0.5, 0.26, 0.08), rough=0.35, coat=0.7, sss=0.1, sss_radius=(1, 0.5, 0.2), sss_scale=0.004)
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 30
    nz.inputs["Detail"].default_value = 10
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.35
    ramp.color_ramp.elements[0].color = (0.05, 0.018, 0.005, 1)
    ramp.color_ramp.elements[1].position = 0.7
    ramp.color_ramp.elements[1].color = (0.42, 0.19, 0.045, 1)
    nt.links.new(nz.outputs["Fac"], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], p.inputs["Base Color"])
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 160
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    add = nt.nodes.new("ShaderNodeMath")
    add.operation = "ADD"
    nt.links.new(vor.outputs["Distance"], add.inputs[0])
    nt.links.new(nz.outputs["Fac"], add.inputs[1])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.5
    bp.inputs["Distance"].default_value = 0.002
    nt.links.new(add.outputs[0], bp.inputs["Height"])
    nt.links.new(bp.outputs[0], p.inputs["Normal"])
    return m


def flesh_mat():
    m = C.principled("FishFlesh", (0.95, 0.9, 0.8), rough=0.45, sss=0.5, sss_radius=(1, 0.85, 0.7), sss_scale=0.005, coat=0.2)
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.inputs["Scale"].default_value = 60
    wv.inputs["Distortion"].default_value = 6
    wv.inputs["Detail"].default_value = 4
    nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.45
    bp.inputs["Distance"].default_value = 0.002
    nt.links.new(wv.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs[0], p.inputs["Normal"])
    return m


def bone_white():
    return C.principled("FishBoneSmall", (0.93, 0.9, 0.82), rough=0.25, sss=0.5, sss_radius=(1, 0.9, 0.7), sss_scale=0.002, coat=0.5)


def thin_bone(bm, p, q, r):
    """bm ga p->q ingichka konus (suyak) qo'shadi."""
    d = q - p
    L = d.length
    rot = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix().to_4x4()
    res = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=True, segments=6, radius1=r, radius2=r * 0.15, depth=L)
    M = Matrix.Translation((p + q) / 2) @ rot
    bmesh.ops.transform(bm, matrix=M, verts=res["verts"])


# ------------------------------------------------------------------ baliq
def fried_fish(name="FriedFish", eaten=True):
    """Qovurilgan baliq yonboshlab yotadi: uzunasi +X (bosh +X), qalinligi Z. Origin = tagi markazi."""
    root = C.link(bpy.data.objects.new(name, None))
    skin = fried_skin()
    flesh = flesh_mat()
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, segments=64, ring_count=32)
    b = bpy.context.object
    b.name = name + "Body"
    # baliq shakli: dum tomon ingichkalashadi
    for v in b.data.vertices:
        x = v.co.x
        w = 1.0 - 0.55 * max(0.0, -x) ** 1.6
        v.co.y *= w
        v.co.z *= (0.55 + 0.45 * w)
    b.scale = (0.11, 0.042, 0.021)
    b.parent = root
    b.location = (0, 0, 0.019)
    C.assign(b, skin)
    C.smooth(b)
    sub = b.modifiers.new("Sub", "SUBSURF")
    sub.levels = sub.render_levels = 1
    # dum suzgichi
    bm = bmesh.new()
    pts = [(-0.098, 0, 0), (-0.16, 0.05, 0), (-0.145, 0.0, 0), (-0.16, -0.05, 0)]
    vs = [bm.verts.new(p) for p in pts]
    bm.faces.new(vs)
    me = bpy.data.meshes.new(name + "Tail")
    bm.to_mesh(me)
    bm.free()
    t = C.link(bpy.data.objects.new(name + "Tail", me))
    t.parent = root
    t.location = (0, 0, 0.017)
    sol = t.modifiers.new("Sol", "SOLIDIFY")
    sol.thickness = 0.003
    t.modifiers.new("Sub", "SUBSURF").levels = 2
    C.assign(t, skin)
    # ko'z
    eye = C.principled("FishEye", (0.75, 0.72, 0.65), rough=0.1, coat=1.0)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.0065, segments=16, ring_count=8)
    e = bpy.context.object
    e.parent = root
    e.location = (0.083, 0.006, 0.036)
    e.scale = (1, 1, 0.5)
    C.assign(e, eye)
    C.smooth(e)
    if eaten:
        # yuqori filet yeyilgan: kesuvchi (go'sht materiali bilan) -> kesim yuzlari oq go'sht
        bpy.ops.mesh.primitive_cube_add(size=1)
        cut = bpy.context.object
        cut.name = name + "Eaten"
        cut.parent = root
        cut.scale = (0.12, 0.12, 0.05)
        cut.location = (-0.02, 0, 0.019 + 0.002 + 0.025)
        C.assign(cut, flesh)
        cut.hide_render = True
        cut.display_type = "WIRE"
        bo = b.modifiers.new("Eat", "BOOLEAN")
        bo.object = cut
        bo.operation = "DIFFERENCE"
        bo.solver = "EXACT"
        if hasattr(bo, "material_mode"):
            bo.material_mode = "TRANSFER"
        # umurtqa + qovurg'alar (yeyilgan joyda ochiq turadi)
        bm = bmesh.new()
        zc = 0.019 + 0.0035
        thin_bone(bm, Vector((-0.085, 0, zc)), Vector((0.06, 0, zc)), 0.0028)
        for i in range(14):
            x = -0.075 + i * 0.0095
            L = 0.028 + 0.012 * math.sin(math.pi * (i + 1) / 15)
            for s in (1, -1):
                thin_bone(bm, Vector((x, 0, zc)), Vector((x - 0.012, s * L, zc - 0.003)), 0.0011)
        me = bpy.data.meshes.new(name + "Bones")
        bm.to_mesh(me)
        bm.free()
        bo_ = C.link(bpy.data.objects.new(name + "Bones", me))
        bo_.parent = root
        C.assign(bo_, bone_white())
        C.smooth(bo_)
    return root


def plate(name="Plate", loc=FISH_LOC):
    prof = [(0.0, 0.004), (0.12, 0.004), (0.145, 0.012), (0.165, 0.02), (0.172, 0.021), (0.175, 0.019),
            (0.168, 0.014), (0.14, 0.006), (0.1, 0.0), (0.0, 0.0)]
    o = revolve(name, prof, seg=96, sy=0.72)
    o.location = loc
    C.assign(o, C.principled("PlateCeramic", (0.93, 0.92, 0.9), rough=0.12, coat=0.7))
    return o


def fish_plate():
    p = plate()
    f = fried_fish()
    f.location = FISH_LOC + Vector((0.0, 0.0, 0.004))
    f.rotation_euler[2] = math.radians(-12)
    lm, _ = import_gltf(PH("models", "lemon", "lemon.gltf"), loc=FISH_LOC + Vector((0.1, 0.06, 0.004)), scale=0.8, name="PlateLemon")
    return p, f


# ------------------------------------------------------------------ o'zbek noni
def non_material():
    m = bpy.data.materials.new("NonCrust")
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    p = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord")
    sep = N.new("ShaderNodeSeparateXYZ")
    L.new(tc.outputs["Object"], sep.inputs[0])
    vl = N.new("ShaderNodeVectorMath")
    vl.operation = "LENGTH"
    cmb = N.new("ShaderNodeCombineXYZ")
    L.new(sep.outputs[0], cmb.inputs[0])
    L.new(sep.outputs[1], cmb.inputs[1])
    L.new(cmb.outputs[0], vl.inputs[0])
    rr = vl.outputs["Value"]
    ramp = N.new("ShaderNodeValToRGB")
    L.new(rr, ramp.inputs[0])
    cr = ramp.color_ramp
    cr.elements[0].position = 0.0
    cr.elements[0].color = (0.42, 0.21, 0.07, 1)
    cr.elements[1].position = 0.066
    cr.elements[1].color = (0.48, 0.25, 0.08, 1)
    for pos, col in [(0.078, (0.2, 0.07, 0.018, 1)), (0.1, (0.14, 0.045, 0.012, 1)), (0.115, (0.3, 0.13, 0.04, 1))]:
        e = cr.elements.new(pos)
        e.color = col
    nz = N.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 40
    nz.inputs["Detail"].default_value = 8
    L.new(tc.outputs["Object"], nz.inputs["Vector"])
    mix = N.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.35
    L.new(ramp.outputs[0], mix.inputs[6])
    L.new(nz.outputs["Color"], mix.inputs[7])
    # chekich naqshi: o'rtada mayda chuqurchalar (Voronoi F1)
    vor = N.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 260
    L.new(tc.outputs["Object"], vor.inputs["Vector"])
    dots = N.new("ShaderNodeMapRange")
    dots.inputs["From Min"].default_value = 0.08
    dots.inputs["From Max"].default_value = 0.25
    L.new(vor.outputs["Distance"], dots.inputs["Value"])
    cen = N.new("ShaderNodeMapRange")
    cen.inputs["From Min"].default_value = 0.062
    cen.inputs["From Max"].default_value = 0.07
    cen.inputs["To Min"].default_value = 1.0
    cen.inputs["To Max"].default_value = 0.0
    L.new(rr, cen.inputs["Value"])
    hole = N.new("ShaderNodeMath")
    hole.operation = "MULTIPLY"
    inv = N.new("ShaderNodeMath")
    inv.operation = "SUBTRACT"
    inv.inputs[0].default_value = 1.0
    L.new(dots.outputs[0], inv.inputs[1])
    L.new(inv.outputs[0], hole.inputs[0])
    L.new(cen.outputs[0], hole.inputs[1])
    mix2 = N.new("ShaderNodeMix")
    mix2.data_type = "RGBA"
    L.new(hole.outputs[0], mix2.inputs["Factor"])
    L.new(mix.outputs[2], mix2.inputs[6])
    mix2.inputs[7].default_value = (0.3, 0.13, 0.04, 1)
    L.new(mix2.outputs[2], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.45
    p.inputs["Coat Weight"].default_value = 0.35
    p.inputs["Coat Roughness"].default_value = 0.2
    h = N.new("ShaderNodeMath")
    h.operation = "SUBTRACT"
    L.new(nz.outputs["Fac"], h.inputs[0])
    L.new(hole.outputs[0], h.inputs[1])
    bp = N.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.4
    bp.inputs["Distance"].default_value = 0.002
    L.new(h.outputs[0], bp.inputs["Height"])
    L.new(bp.outputs[0], p.inputs["Normal"])
    return m


def uzbek_non(name="Non", loc=NON_LOC, seed=2):
    prof = [(0.0, 0.0105), (0.04, 0.011), (0.064, 0.012), (0.07, 0.016), (0.078, 0.026), (0.09, 0.033),
            (0.102, 0.031), (0.11, 0.024), (0.116, 0.013), (0.117, 0.006), (0.113, 0.001), (0.1, 0.0), (0.0, 0.0)]
    o = revolve(name, prof, seg=128)
    o.location = loc
    C.displace(o, "CLOUDS", size=0.03, strength=0.003, coords="LOCAL", name=name + "_bumps")
    C.assign(o, non_material())
    # kunjut (och) va sedana (qora) urug'lari o'rtada
    rng = random.Random(seed)
    bm = bmesh.new()
    bm2 = bmesh.new()
    for i in range(170):
        a = rng.uniform(0, 2 * math.pi)
        r = 0.062 * math.sqrt(rng.random())
        target = bm if i % 3 else bm2
        res = bmesh.ops.create_icosphere(target, subdivisions=1, radius=1.0)
        M = (Matrix.Translation((r * math.cos(a), r * math.sin(a), 0.0115)) @ Matrix.Rotation(rng.uniform(0, 6.3), 4, "Z")
             @ Matrix.Diagonal((0.0018, 0.001, 0.0006, 1)))
        bmesh.ops.transform(target, matrix=M, verts=res["verts"])
    for b_, nm, col in ((bm, "Sesame", (0.85, 0.75, 0.55)), (bm2, "Nigella", (0.02, 0.02, 0.02))):
        me = bpy.data.meshes.new(name + nm)
        b_.to_mesh(me)
        b_.free()
        s = C.link(bpy.data.objects.new(name + nm, me))
        s.parent = o
        C.assign(s, C.principled(nm, col, rough=0.3, coat=0.3))
        C.smooth(s)
    return o


def room_dressing():
    """Megan ortidagi xona (kameralar -Y ga qaraganda fon bo'sh devor bo'lmasin): ovqat stoli, stullar,
    javon + vazalar, rasmlar, kreslo, shiftdagi chiroq."""
    M = lambda n: PH("models", n, n + ".gltf")
    import_gltf(M("WoodenTable_02"), loc=(0.7, -2.9, 0), rot_z=0.0, name="DiningTable")
    for i, (x, y, r) in enumerate([(0.15, -2.9, -math.pi / 2), (1.25, -2.9, math.pi / 2), (0.7, -3.55, 0.0)]):
        import_gltf(M("dining_chair_02"), loc=(x, y, 0), rot_z=r, name=f"Chair{i}")
    import_gltf(M("Shelf_01"), loc=(-1.3, -4.22, 0), rot_z=0.0, name="Shelf")
    import_gltf(M("ceramic_vase_01"), loc=(0.62, -2.85, 0.76), name="VaseT")
    import_gltf(M("ceramic_vase_03"), loc=(2.6, -4.1, 0), scale=1.6, name="VaseF")
    import_gltf(M("fancy_picture_frame_01"), loc=(0.7, -4.36, 1.55), rot_z=0.0, scale=1.6, name="Pic1")
    import_gltf(M("hanging_picture_frame_02"), loc=(3.15, -2.2, 1.5), rot_z=math.pi / 2, scale=1.4, name="Pic2")
    import_gltf(M("ArmChair_01"), loc=(2.4, -3.7, 0), rot_z=math.radians(-35), name="ArmChair")
    import_gltf(M("modern_ceiling_lamp_01"), loc=(0.7, -2.9, 3.2), name="Lamp")
    import_gltf(M("potted_plant_01"), loc=(-2.1, -3.9, 0), scale=1.6, name="Plant2")


def table_dressing():
    fish_plate()
    uzbek_non()
    room_dressing()


# ------------------------------------------------------------------ qo'ldagi rekvizitlar
def _anchor(arm, bone):
    import kitchen as K
    return K.head_anchor(arm, f"{bone}_anchor", bone)


def torn_bread_in_hand(arm, loc=(0.0, 0.1, 0.01), rot=(0, 0, 0), size=0.075):
    """Yirtilgan non bo'lagi (BlenderKit 3e4255ab) chap qo'lda, eng uzun o'lchami 'size'."""
    root, new = import_gltf(BK("3e4255ab_d.glb"), name="TornBread")
    bpy.context.view_layer.update()
    ms = [o for o in new if o.type == "MESH"]
    pts = [o.matrix_world @ v.co for o in ms for v in o.data.vertices]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    c = (lo + hi) / 2
    s = size / max(hi - lo)
    piv = C.link(bpy.data.objects.new("TornBreadPiv", None))
    root.parent = piv
    root.location = -c * s
    root.scale = (s,) * 3
    piv.parent = _anchor(arm, "mixamorig:LeftHand")
    piv.location = loc
    piv.rotation_euler = rot
    return piv


def fish_bite_in_hand(arm, loc=(0.0, 0.1, 0.01)):
    """Baliq bo'lagi (oq go'sht + qizarib qovurilgan teri tomoni) chap qo'lda."""
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.object
    o.name = "FishBite"
    o.scale = (0.04, 0.026, 0.014)
    o.modifiers.new("Sub", "SUBSURF").levels = 2
    C.displace(o, "CLOUDS", size=0.01, strength=0.004, coords="LOCAL", name="BiteLumps")
    o.data.materials.append(flesh_mat())
    o.data.materials.append(fried_skin())
    for p in o.data.polygons:
        p.material_index = 1 if p.normal.z < -0.5 else 0
    C.smooth(o)
    o.parent = _anchor(arm, "mixamorig:LeftHand")
    o.location = loc
    return o


# ------------------------------------------------------------------ IK: qo'l tomoqni ushlaydi
def throat_grab(arm, plan, side="Right"):
    """plan: [(kadr, ta'sir 0..1)]. Bilak bo'yinning yon-oldida, barmoqlar bo'yin atrofida, kaft bo'yinga qaragan.
    Neck fazosi: X = qahramonning chapi, Y = tepa, Z = old."""
    import kitchen as K
    sx = -1 if side == "Right" else 1
    neck = K.head_anchor(arm, "NeckAnchor", "mixamorig:Neck")

    def emp(nm, p):
        e = C.link(bpy.data.objects.new(nm, None))
        e.parent = neck
        e.location = p
        return e
    wrist = emp("ThroatWrist", (sx * 0.075, 0.0, 0.1))
    aim = emp("ThroatAim", (-sx * 0.04, 0.06, 0.085))
    palm = emp("ThroatPalm", (0.0, 0.05, 0.02))
    fa = arm.pose.bones[f"mixamorig:{side}ForeArm"]
    ik = fa.constraints.new("IK")
    ik.target = wrist
    ik.use_tail = True
    ik.chain_count = 2
    hb = arm.pose.bones[f"mixamorig:{side}Hand"]
    d = hb.constraints.new("DAMPED_TRACK")
    d.target = aim
    d.track_axis = "TRACK_Y"
    l = hb.constraints.new("LOCKED_TRACK")
    l.target = palm
    l.track_axis = "TRACK_Z" if side == "Right" else "TRACK_NEGATIVE_Z"
    l.lock_axis = "LOCK_Y"
    for c in (ik, d, l):
        for f, v in plan:
            c.influence = v
            c.keyframe_insert("influence", frame=f)
    # barmoqlarni biroz bukish (ushlash)
    for fn in ("Index", "Middle", "Ring", "Pinky"):
        for k in (1, 2):
            nm = f"mixamorig:{side}Hand{fn}{k}"
            if nm in arm.pose.bones:
                t = arm.pose.bones[nm].constraints.new("TRANSFORM")
                t.target = arm
                t.subtarget = f"mixamorig:{side}Hand"
                t.owner_space = t.target_space = "LOCAL"
                t.map_from = "LOCATION"
                t.from_min_x = -10
                t.from_max_x = 10
                t.map_to = "ROTATION"
                t.to_min_x_rot = t.to_max_x_rot = math.radians(40)
                for f, v in plan:
                    t.influence = v
                    t.keyframe_insert("influence", frame=f)
    return wrist


# ------------------------------------------------------------------ qo'shimcha burilishlar (COMBINE)
BENDS = ("Spine1", "Spine2", "Neck", "Head")


def overlay_bends(arm, keys, name="overlay"):
    """keys: [(kadr, spine, neck, head)] gradusda (+ = oldinga egilish). NLA COMBINE track sifatida qo'shiladi."""
    ad = arm.animation_data or arm.animation_data_create()
    prev = ad.action
    act = bpy.data.actions.new(name)
    ad.action = act
    pbs = {n: arm.pose.bones["mixamorig:" + n] for n in BENDS}
    for pb in pbs.values():
        pb.rotation_mode = "QUATERNION"
    from mathutils import Euler
    for f, sp, nk, hd in keys:
        for n, v in (("Spine1", sp * 0.5), ("Spine2", sp * 0.5), ("Neck", nk), ("Head", hd)):
            pbs[n].rotation_quaternion = Euler((math.radians(v), 0, 0)).to_quaternion()
            pbs[n].keyframe_insert("rotation_quaternion", frame=f, group=n)
    for n in BENDS:
        pbs[n].rotation_quaternion = (1, 0, 0, 0)
    ad.action = prev
    act.use_fake_user = True
    tr = ad.nla_tracks.new()
    tr.name = name
    st = tr.strips.new(name, int(min(k[0] for k in keys)), act)
    if hasattr(st, "action_slot") and act.slots:
        st.action_slot = act.slots[0]
    st.blend_type = "COMBINE"
    st.extrapolation = "HOLD"
    st.blend_in = st.blend_out = 0
    st.use_auto_blend = False
    return st


def cough_keys(f, strength=1.0):
    """Bitta yengil yo'tal: qisqa nafas (orqaga), keskin oldinga, qaytish."""
    s = strength
    return [(f - 6, 0, 0, 0), (f - 2, -3 * s, -3 * s, -5 * s), (f + 1, 7 * s, 6 * s, 10 * s), (f + 4, 4 * s, 3 * s, 5 * s),
            (f + 9, 0.5 * s, 0.5 * s, 1 * s)]


def gulp_keys(f):
    """Zo'r berib yutish: bosh oldinga-pastga (iyak ko'krakka), keyin keskin ko'tariladi."""
    return [(f - 10, 0, 0, 0), (f - 4, 2, 8, 10), (f, 3, 12, 14), (f + 5, -1, -4, -6), (f + 12, 0, 0, 0)]
