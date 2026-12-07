"""Piyoz videosi kadrlari (global kadr raqamlari ovoz bilan bir xil vaqt o'qida, 24 fps)."""
import math

import bpy
from mathutils import Vector

import common as C
import kitchen as K
import mixchar as M

SHOTS = {
    1: (1, 46), 2: (47, 84), 3: (85, 153), 4: (154, 205), 5: (206, 276), 6: (277, 329),
    7: (330, 425), 8: (426, 494), 9: (495, 564), 10: (565, 631), 11: (632, 707), 12: (708, 775),
}
KITCHEN_SHOTS = (1, 3, 4, 7, 10, 11, 12)
CUT1 = 30            # 1-kadrda pichoq piyozni kesadigan kadr
CUT12 = 728          # 12-kadrda sovuq piyozni kesish
MEGAN_LOC = Vector((K.BOARD.x - 0.13, -0.53, 0.0))


# ------------------------------------------------------------------ yordamchilar
_EYE = {}


def face_point(arm, f, kind="eye"):
    """Yuz nuqtalari kiprik (Eyelashes) meshidan: 'eye' — o'ng ko'z (x>markaz) markazi,
    'leye' — chap ko'z, 'face' — ikki ko'z o'rtasidan biroz pastda (burun)."""
    sc = bpy.context.scene
    sc.frame_set(int(f))
    lash = next(o for o in bpy.data.objects if o.name.endswith("_Eyelashes"))
    dg = bpy.context.evaluated_depsgraph_get()
    e = lash.evaluated_get(dg)
    mw = e.matrix_world
    pts = [mw @ v.co for v in e.data.vertices]
    if "split" not in _EYE:
        xs = sorted(p.x for p in pts)
        mid = (xs[0] + xs[-1]) / 2
        _EYE["R"] = [i for i, p in enumerate(pts) if p.x > mid]
        _EYE["L"] = [i for i, p in enumerate(pts) if p.x <= mid]
        _EYE["split"] = True
    r = sum((pts[i] for i in _EYE["R"]), Vector()) / len(_EYE["R"])
    l = sum((pts[i] for i in _EYE["L"]), Vector()) / len(_EYE["L"])
    down = Vector((0, 0, -0.006))
    if kind == "eye":
        return r + down
    if kind == "leye":
        return l + down
    return (r + l) / 2 + Vector((0, 0.005, -0.03))


def megan(anims):
    root, arm, meshes = K.add_megan(anims, loc=MEGAN_LOC, rot_z=math.pi)
    return root, arm


def cut_rig(arm, onion_base, cut_frame, start, end, lift=0.15):
    """O'ng qo'l (IK) pichoqni ko'tarib, cut_frame da piyozni kesadi; chap qo'l piyozni ushlaydi.
    Pichoq tig'i YZ tekisligida (uchi +Y, qirrasi pastda), kesim tekisligi x = piyoz.x."""
    knife = K.chef_knife()
    tgt = C.link(bpy.data.objects.new("RHandTgt", None))
    down = onion_base + Vector((0.0, -0.165, 0.028))
    up = down + Vector((0.0, -0.03, lift))
    keys = [(start, up + Vector((0.0, 0, 0.02))), (cut_frame - 7, up), (cut_frame, down),
            (cut_frame + 8, down + Vector((0, 0, 0.004))), (end, down + Vector((0.01, -0.02, 0.04)))]
    for f, p in keys:
        tgt.location = p
        tgt.keyframe_insert("location", frame=f)
    for c in M._fcurves(tgt.animation_data.action):
        for k in c.keyframe_points:
            if abs(k.co[0] - (cut_frame - 7)) < 0.1:
                k.interpolation = "QUAD"
                k.easing = "EASE_IN"       # pastga tez zarb
    # pichoq: tutqich qo'lda, tig' oldinga (+Y)
    knife.parent = tgt
    knife.location = (0.0, 0.065, -0.028)
    knife.rotation_euler = (0, 0, math.radians(-90))
    pr = M.bone_head_world(arm, "mixamorig:RightArm", start)
    K.hand_ik(arm, "Right", tgt, pole=pr + Vector((0.5, -0.3, -0.4)), rot=False)
    # chap qo'l: piyozni yon tomondan ushlab turadi, kesishdan oldin chetga oladi
    lt = C.link(bpy.data.objects.new("LHandTgt", None))
    lp = onion_base + Vector((-0.07, -0.02, 0.06))
    for f, p in [(start, lp), (cut_frame - 6, lp), (cut_frame - 1, lp + Vector((-0.05, -0.04, 0.03))),
                 (end, lp + Vector((-0.06, -0.05, 0.03)))]:
        lt.location = p
        lt.keyframe_insert("location", frame=f)
    pl = M.bone_head_world(arm, "mixamorig:LeftArm", start)
    K.hand_ik(arm, "Left", lt, pole=pl + Vector((-0.5, -0.3, -0.4)), rot=False)
    return knife, tgt


# ------------------------------------------------------------------ build
def build(shot):
    C.setup_render(576, 1024, samples=10)
    sc = bpy.context.scene
    sc.render.use_persistent_data = False   # Mixamo teksturalari + persistent => qora qahramon
    _EYE.clear()
    a, b = SHOTS[shot]
    if shot in KITCHEN_SHOTS:
        K.build_room()
        globals()[f"shot{shot:02d}"](a, b)
    else:
        import macro
        getattr(macro, f"shot{shot:02d}")(a, b)
    sc.frame_start, sc.frame_end = a, b
    return sc


def shot01(a, b):
    """HOOK: stol darajasidan keng ob'ektiv, pichoq piyozni kesadi, orqada Megan."""
    root, arm = megan([("Texting_While_Standing", -150, 1.0, "HOLD", 0, 0)])
    h1, h2, holder = K.cut_onion("CutOnion", K.ONION)
    K.split(h1, CUT1, 0.03)
    K.split(h2, CUT1, 0.03)
    knife, tgt = cut_rig(arm, K.ONION, CUT1, a, b)
    o = K.ONION
    # stol ustida, piyozning narigi tomonida (o'ng-orqa), Megan yuzi orqada
    cam = C.camera(lens=16, fstop=2.8)
    C.cam_path(cam, [(a, o + Vector((0.42, 0.3, 0.05))), (CUT1, o + Vector((0.22, 0.2, 0.035))),
                     (b, o + Vector((0.2, 0.15, 0.11)))],
               [(a, o + Vector((-0.05, -0.2, 0.18))), (CUT1, o + Vector((0.0, -0.05, 0.06))),
                (b, o + Vector((0.0, -0.03, 0.02)))], handheld=0.01, seed=1)
    cam.data.dof.focus_object = holder
    C.lens_anim(cam, [(a, 16), (b, 20)])
    return cam


def gas_volume(name, loc, size, start, end, density=3.0, rise=1.2, color=(0.75, 0.95, 0.55)):
    """Piyoz gazi: nimshaffof och-yashil volume, shovqin vaqt bilan yuqoriga ko'tariladi.
    loc — pastki markaz; size — (sx, sy, sz)."""
    bpy.ops.mesh.primitive_cube_add(size=1)
    v = bpy.context.object
    v.name = name
    v.scale = size
    v.location = Vector(loc) + Vector((0, 0, size[2] / 2))
    m = bpy.data.materials.new(name + "Mat")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    out = nt.nodes["Material Output"]
    vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Color"].default_value = (*color, 1)
    vol.inputs["Emission Color"].default_value = (*color, 1)
    vol.inputs["Emission Strength"].default_value = 0.6
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    mp.inputs["Scale"].default_value = (size[0] * 14, size[1] * 14, size[2] * 7)
    for f, zz in [(start, 0.0), (end, -rise * size[2] * 7)]:
        mp.inputs["Location"].default_value[2] = zz
        mp.inputs["Location"].keyframe_insert("default_value", index=2, frame=f)
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 1.0
    nz.inputs["Detail"].default_value = 6
    nz.inputs["Roughness"].default_value = 0.6
    nz.inputs["Distortion"].default_value = 0.6
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.5
    ramp.color_ramp.elements[1].position = 0.75
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    # chetlarda so'nish (Generated 0..1 -> markazdan masofa)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    edge = None
    for ax in ("X", "Y"):
        mth = nt.nodes.new("ShaderNodeMath")
        mth.operation = "PINGPONG"
        mth.inputs[1].default_value = 0.5
        nt.links.new(sep.outputs[ax], mth.inputs[0])
        sm = nt.nodes.new("ShaderNodeMapRange")
        sm.inputs["From Min"].default_value = 0.0
        sm.inputs["From Max"].default_value = 0.35
        nt.links.new(mth.outputs[0], sm.inputs["Value"])
        if edge is None:
            edge = sm
        else:
            mul = nt.nodes.new("ShaderNodeMath")
            mul.operation = "MULTIPLY"
            nt.links.new(edge.outputs[0], mul.inputs[0])
            nt.links.new(sm.outputs[0], mul.inputs[1])
            edge = mul
    # yuqoriga qarab biroz kamayadi
    zr = nt.nodes.new("ShaderNodeMapRange")
    zr.inputs["From Min"].default_value = 1.0
    zr.inputs["From Max"].default_value = 0.0
    nt.links.new(sep.outputs["Z"], zr.inputs["Value"])
    m1 = nt.nodes.new("ShaderNodeMath")
    m1.operation = "MULTIPLY"
    nt.links.new(ramp.outputs["Color"], m1.inputs[0])
    nt.links.new(edge.outputs[0], m1.inputs[1])
    m2 = nt.nodes.new("ShaderNodeMath")
    m2.operation = "MULTIPLY"
    nt.links.new(m1.outputs[0], m2.inputs[0])
    nt.links.new(zr.outputs[0], m2.inputs[1])
    dens = nt.nodes.new("ShaderNodeMath")
    dens.operation = "MULTIPLY"
    dens.inputs[1].default_value = density
    nt.links.new(m2.outputs[0], dens.inputs[0])
    nt.links.new(dens.outputs[0], vol.inputs["Density"])
    nt.links.new(dens.outputs[0], vol.inputs["Emission Strength"])
    nt.links.new(vol.outputs["Volume"], out.inputs["Volume"])
    C.assign(v, m)
    v.visible_shadow = False
    sc = bpy.context.scene
    sc.cycles.volume_step_rate = 3.0
    sc.cycles.volume_bounces = 0
    return v, dens


def kitchen_cut_scene(anims, cut_frame=None, gas=None):
    """Megan taxta oldida, piyoz allaqachon kesilgan (yoki cut_frame da kesiladi)."""
    root, arm = megan(anims)
    h1, h2, holder = K.cut_onion("CutOnion", K.ONION)
    return root, arm, h1, h2, holder


def shot03(a, b):
    """Kesimdan gaz ko'tariladi; kamera pastdan yuqoriga gaz ortidan Megan yuzigacha."""
    root, arm = megan([("Texting_While_Standing", -150, 1.0, "HOLD", 0, 0)])
    h1, h2, holder = K.cut_onion("CutOnion", K.ONION)
    K.split(h1, None, 0.03)
    K.split(h2, None, 0.03)
    cut_rig(arm, K.ONION, a - 40, a - 60, a - 10)
    o = K.ONION + Vector((0, 0, 0.04))
    gas, dens = gas_volume("Gas", o + Vector((0, 0, -0.01)), (0.22, 0.16, 0.7), a, b, density=60.0, rise=0.9)
    for f, d in [(a, 25.0), (a + 30, 60.0)]:
        dens.inputs[1].default_value = d
        dens.inputs[1].keyframe_insert("default_value", frame=f)
    face = face_point(arm, a + 30, "face")
    cam = C.camera(lens=28, fstop=2.2)
    C.cam_path(cam, [(a, o + Vector((0.2, 0.2, 0.0))), (b, o + Vector((0.3, 0.27, 0.32)))],
               [(a, o + Vector((0, 0, 0.03))), (a + 30, o + Vector((0, 0, 0.15))), (b, face + Vector((0, 0, -0.05)))],
               handheld=0.006, seed=3)
    tg = bpy.data.objects[cam.name + "_tgt"]
    cam.data.dof.focus_object = tg
    return cam


def shot04(a, b):
    """Megan yuzi yaqin plan: gaz yuz tomon suzib boradi; fokus ko'zda, sekin orbit."""
    root, arm = megan([("Texting_While_Standing", -150, 1.0, "HOLD", 0, 0)])
    h1, h2, holder = K.cut_onion("CutOnion", K.ONION)
    K.split(h1, None, 0.03)
    K.split(h2, None, 0.03)
    cut_rig(arm, K.ONION, a - 40, a - 60, a - 10)
    eye = face_point(arm, a + 20, "eye")
    face = face_point(arm, a + 20, "face")
    g0 = K.ONION + Vector((0, 0.02, 0.05))
    gas, dens = gas_volume("Gas", g0, (0.3, 0.3, (eye.z - g0.z) + 0.15), a - 40, b, density=5.0, rise=0.9)
    gas.location.y = (g0.y + eye.y) / 2 + 0.05
    gas.scale.y = abs(eye.y - g0.y) + 0.2
    cam = C.camera(lens=70, fstop=2.0)
    C.cam_path(cam, [(a, face + Vector((0.28, 0.5, -0.1))), (b, face + Vector((0.06, 0.42, -0.06)))],
               [(a, face + Vector((0, 0, 0.0))), (b, eye)], handheld=0.004, seed=4)
    cam.data.dof.focus_object = bpy.data.objects[cam.name + "_tgt"]
    return cam


def shot07(a, b):
    """'Ha, to'g'ri eshitdingiz': Megan ko'zlarini ishqalab yig'laydi. Past burchak, whip-orbit."""
    root, arm = megan([("Texting_While_Standing", -150, 1.0, "HOLD", 0, 0),
                       ("Crying", a - 8, 0.95, "HOLD", 6, 0)])
    h1, h2, holder = K.cut_onion("CutOnion", K.ONION)
    K.split(h1, None, 0.03)
    K.split(h2, None, 0.03)
    kn = K.chef_knife()
    kn.location = K.ONION + Vector((0.12, -0.02, 0.0))
    kn.rotation_euler = (0, 0, math.radians(-70))
    # kamera yo'li yog'och kosa ichidan o'tadi (qora kadrlar 338–347)
    bpy.data.objects["wooden_bowl_01"].hide_render = True
    gas, dens = gas_volume("Gas", K.ONION + Vector((0, 0, 0.03)), (0.25, 0.2, 0.6), a - 40, b, density=18.0)
    hd = M.bone_head_world(arm, "mixamorig:Head", a + 40)
    cam = C.camera(lens=20, fstop=2.8)
    # tez yon "whip" (dastlabki 8 kadr), keyin sekin past burchakdan orbit
    C.cam_path(cam, [(a, hd + Vector((-0.85, -0.15, -0.5))), (a + 8, hd + Vector((-0.55, 0.3, -0.52))),
                     (b, hd + Vector((-0.12, 0.5, -0.54)))],
               [(a, hd + Vector((-0.2, 0, -0.2))), (a + 8, hd + Vector((0, 0, -0.15))), (b, hd + Vector((0, 0, -0.12)))],
               handheld=0.008, seed=7)
    cam.data.dof.focus_object = bpy.data.objects[cam.name + "_tgt"]
    return cam


def tear_mat():
    """Ko'z yoshi: shaffof + kuchli yaltiroq (Fresnel) — sinish teri ichini ko'rsatib qoraymasin."""
    m = bpy.data.materials.new("Tear")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Roughness"].default_value = 0.12
    fr = nt.nodes.new("ShaderNodeLayerWeight")
    fr.inputs["Blend"].default_value = 0.25
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(fr.outputs[0], mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(gl.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    return m


def tears(arm, frame, start, end, n=3):
    """Yonoqdan oqib tushadigan ko'z yosh tomchilari (yuz yuzasidagi vertexlar bo'ylab)."""
    sc = bpy.context.scene
    body = next(o for o in bpy.data.objects if o.name.endswith("_Body") or o.name == "Body")
    sc.frame_set(frame)
    eye = face_point(arm, frame, "eye")
    dg = bpy.context.evaluated_depsgraph_get()
    e = body.evaluated_get(dg)
    mw = e.matrix_world
    pts = [mw @ v.co for v in e.data.vertices]
    water = tear_mat()
    out = []
    for i in range(n):
        xo = (i - (n - 1) / 2) * 0.004 + 0.002
        path = []
        z = eye.z - 0.007
        while z > eye.z - 0.075:
            cand = [p for p in pts if abs(p.z - z) < 0.003 and abs(p.x - (eye.x + xo + (eye.z - z) * 0.08)) < 0.005
                    and p.y > eye.y - 0.03]
            if cand:
                path.append(max(cand, key=lambda p: p.y) + Vector((0, 0.0016, 0)))
            z -= 0.004
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.003, segments=16, ring_count=8)
        d = bpy.context.object
        d.name = f"Tear{i}"
        d.scale = (0.8, 0.45, 2.0)
        C.assign(d, water)
        C.smooth(d)
        s0 = start + i * 14
        dur = 40
        for j, p in enumerate(path):
            f = s0 + dur * (j / max(1, len(path) - 1)) ** 1.6
            d.location = p
            d.keyframe_insert("location", frame=f)
        d.scale = (0.01,) * 3
        d.keyframe_insert("scale", frame=s0 - 1)
        d.scale = (0.8, 0.45, 2.0)
        d.keyframe_insert("scale", frame=s0 + 3)
        # ko'z ostida doimiy namlik (kichik linza)
        out.append(d)
    return out


def shot10(a, b):
    """Yuz juda yaqin: yonoqdan ko'z yosh oqadi, kamera tomchi bilan pastga tilt."""
    root, arm = megan([("Texting_While_Standing", -150, 1.0, "HOLD", 0, 0),
                       ("Crying", a - 175, 1.0, "HOLD", 0, 0)])
    eye = face_point(arm, a + 20, "eye")
    tears(arm, a + 20, a - 6, b)
    # ko'z yoshlarida yaltiroq aks etishi uchun kamera yonida yumshoq chiroq
    kl = C.area_light("TearKey", eye + Vector((0.25, 0.35, 0.2)), (0, 0, 0), 0.25, 6, color=(1, 0.97, 0.92))
    C.look_at(kl, eye)
    cam = C.camera(lens=100, fstop=2.0)
    C.cam_path(cam, [(a, eye + Vector((0.12, 0.42, 0.04))), (b, eye + Vector((0.08, 0.36, -0.05)))],
               [(a, eye + Vector((0, 0, -0.005))), (b, eye + Vector((0.002, 0, -0.05)))], handheld=0.003, seed=10)
    cam.data.dof.focus_object = bpy.data.objects[cam.name + "_tgt"]
    return cam


def frost_mat(mat, keys):
    """Piyoz materialiga ayoz: oq-havorang shovqinli qatlam, keys: [(kadr, 0..1)]."""
    nt = mat.node_tree
    p = nt.nodes.get("Principled BSDF")
    src = p.inputs["Base Color"].links[0].from_socket if p.inputs["Base Color"].links else None
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    # TUZOQ: Mix node da "A"/"B" nomli soketlar bir nechta (float/vector/color) — indeks bilan
    if src:
        nt.links.new(src, mix.inputs[6])
    else:
        mix.inputs[6].default_value = p.inputs["Base Color"].default_value
    mix.inputs[7].default_value = (0.88, 0.93, 1.0, 1)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 600
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    fac = nt.nodes.new("ShaderNodeMath")
    fac.operation = "MULTIPLY"
    nt.links.new(nz.outputs["Fac"], fac.inputs[0])
    for f, v in keys:
        fac.inputs[1].default_value = v * 1.4
        fac.inputs[1].keyframe_insert("default_value", frame=f)
    nt.links.new(fac.outputs[0], mix.inputs[0])
    nt.links.new(mix.outputs[2], p.inputs["Base Color"])
    for f, v in keys:
        p.inputs["Roughness"].default_value = 0.5 + 0.4 * v
        p.inputs["Roughness"].keyframe_insert("default_value", frame=f)


def fridge_set(fr):
    """Muzlatkich ichki kadri uchun sodda qism: model korpusi va eshigi yashiriladi, o'rniga
    ichki quti (bizniki) + yangi eshik (oq panel, ichki tokchalar bilan) o'ng chekkadan ochiladi."""
    for n in ("Modern refrigerator", "FridgeDoor"):
        bpy.data.objects[n].hide_render = True
    hinge = bpy.data.objects["FridgeHinge"]
    white = C.principled("FridgeWhite", (0.9, 0.91, 0.92), rough=0.25)
    bpy.ops.mesh.primitive_cube_add(size=1)
    d = bpy.context.object
    d.name = "NewDoor"
    d.scale = (0.5, 0.05, 1.62)
    d.parent = hinge
    d.location = (-0.25, -0.03, 0.88)
    C.assign(d, white)
    for z in (0.45, 0.85, 1.25):
        bpy.ops.mesh.primitive_cube_add(size=1)
        t = bpy.context.object
        t.scale = (0.42, 0.08, 0.06)
        t.parent = hinge
        t.location = (-0.25, 0.04, z)
        C.assign(t, white)
    # tashqi korpus chetlari (old ramka)
    for loc, sc in [((0.0, -0.44, 0.9), (0.03, 0.06, 1.75)), ((0.48, -0.44, 0.9), (0.03, 0.06, 1.75)),
                    ((0.24, -0.44, 1.75), (0.5, 0.06, 0.05)), ((0.24, -0.44, 0.08), (0.5, 0.06, 0.16))]:
        bpy.ops.mesh.primitive_cube_add(size=1)
        f = bpy.context.object
        f.location = Vector(loc) + fr
        f.scale = sc
        C.assign(f, white)
    # tokcha chetlari (ko'rinishi uchun)
    trim = C.principled("ShelfTrim", (0.95, 0.95, 0.95), rough=0.4)
    for z in (0.55, 0.95, 1.3):
        bpy.ops.mesh.primitive_cube_add(size=1)
        t = bpy.context.object
        t.location = fr + Vector((0.24, -0.41, z))
        t.scale = (0.44, 0.02, 0.025)
        C.assign(t, trim)
    for o in bpy.data.objects:
        if o.name.startswith("Shelf") and o.type == "MESH":
            m = o.active_material
            if m:
                m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.25
    return hinge


def shot11(a, b):
    """Muzlatkich ichidan: eshik ochiladi, Megan piyozni javonga qo'yadi, piyozga ayoz qoplanadi."""
    fr = Vector(K.FRIDGE)
    hinge = fridge_set(fr)
    K.open_fridge(hinge, [(a, 0), (a + 4, 0), (a + 18, 105), (b, 112)])
    mloc = fr + Vector((0.12, -0.86, 0))
    root, arm, meshes = K.add_megan([("Breathing_Idle", 1, 1.0, "HOLD", 0, 0)], loc=mloc, rot_z=math.pi)
    shelf = fr + Vector((0.22, -0.26, 0.95 + 0.01))
    on = K.whole_onion("ColdOnion", shelf)
    # piyoz yo'li: qo'lda tashqaridan -> javonga (a+16..a+40), so'ng qo'l chiqadi
    tgt = C.link(bpy.data.objects.new("RHandTgt", None))
    outside = fr + Vector((0.2, -0.55, 1.12))
    for f, p in [(a, outside), (a + 16, outside), (a + 40, shelf + Vector((0.0, -0.02, 0.06))),
                 (a + 46, shelf + Vector((0.0, -0.02, 0.07)))]:
        on.location = p - Vector((0, 0, 0.06))
        on.keyframe_insert("location", frame=f)
        tgt.location = p + Vector((0.0, -0.07, 0.03))
        tgt.keyframe_insert("location", frame=f)
    for f, p in [(a + 54, shelf + Vector((0.05, -0.4, 0.1))), (b, outside + Vector((0.05, -0.15, -0.3)))]:
        tgt.location = p
        tgt.keyframe_insert("location", frame=f)
    pr = M.bone_head_world(arm, "mixamorig:RightArm", a)
    K.hand_ik(arm, "Right", tgt, pole=pr + Vector((0.4, -0.3, -0.5)), rot=False,
              influence_keys=[(a, 0.6), (a + 10, 1.0), (a + 54, 1.0), (b, 0.0)])
    for o in [o for o in bpy.data.objects if o.parent == on]:
        for s in o.material_slots:
            if s.material:
                frost_mat(s.material, [(a + 46, 0.0), (b - 4, 0.55)])
    gas, dens = gas_volume("ColdMist", shelf + Vector((0, 0, -0.01)), (0.4, 0.35, 0.25), a, b,
                           density=5.0, rise=0.3, color=(0.85, 0.92, 1.0))
    # piyozni kamera tomondan yoritish (aks holda qarshi yorug'likda qora)
    fl = C.area_light("FridgeFill", fr + Vector((0.24, 0.1, 1.2)), (0, 0, 0), 0.3, 15, color=(0.9, 0.95, 1.0))
    C.look_at(fl, shelf)
    cam = C.camera(lens=20, fstop=2.8)
    C.cam_path(cam, [(a, fr + Vector((0.24, 0.3, 1.12))), (b, fr + Vector((0.23, 0.12, 1.08)))],
               [(a, fr + Vector((0.24, -1.0, 1.45))), (a + 40, fr + Vector((0.23, -1.0, 1.15))),
                (b, shelf + Vector((0, -0.3, 0.02)))],
               handheld=0.004, seed=11)
    cam.data.dof.focus_object = on
    return cam


def shot12(a, b):
    """Sovuq piyozni kesadi — gaz yo'q. Yakuniy keng plan: orbit + pull-back."""
    root, arm = megan([("Texting_While_Standing", -150, 1.0, "HOLD", 0, 0)])
    h1, h2, holder = K.cut_onion("CutOnion", K.ONION, frost=1.0)
    K.split(h1, CUT12, 0.03)
    K.split(h2, CUT12, 0.03)
    for h in (h1, h2):
        for o in [o for o in bpy.data.objects if o.parent == h]:
            for s in o.material_slots:
                if s.material and not s.material.name.startswith("OnionFlesh"):
                    frost_mat(s.material, [(a, 0.3)])
    cut_rig(arm, K.ONION, CUT12, a, b)
    o = K.ONION
    hd = M.bone_head_world(arm, "mixamorig:Head", a + 20)
    cam = C.camera(lens=24, fstop=2.8)
    # x < 0.75 da qolsin: o'ngda shkaf (Cube.211) va qora muzlatkich bloki (x 0.86+) bor
    C.cam_path(cam, [(a, o + Vector((0.3, 0.2, 0.12))), (CUT12 + 6, o + Vector((0.3, 0.18, 0.2))),
                     (b, o + Vector((0.3, -1.0, 0.42)))],
               [(a, o + Vector((0, -0.05, 0.05))), (CUT12 + 6, o + Vector((0, -0.1, 0.15))),
                (b, hd + Vector((-0.1, 0.1, -0.35)))], handheld=0.006, seed=12)
    C.lens_anim(cam, [(a, 24), (b, 18)])
    cam.data.dof.focus_object = holder
    return cam
