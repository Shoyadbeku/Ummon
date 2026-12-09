"""Oshxona sahnasi (piyoz/kitchen.py asosida): BlenderKit oshxona, likopchadagi achchiq qalampirlar,
Megan (og'iz ochilishi shape key), og'izdan chiqadigan hajmli olov, termometr, stakanlar (suv/sut), qatiq.

Koordinatalar: oshxona orqa devori +Y da, stol old tomoni y≈-0.34, stol usti z≈0.935.
Megan stolga qarab (+Y) turadi. Head fazosi (Mixamo, masshtabsiz): X chap, Y tepa, Z old.
"""
import math
import os

import bpy
from mathutils import Matrix, Vector

import common as C
import mixchar as M

PH = lambda *p: os.path.join(C.ASSETS, "ph", *p)
MX = lambda *p: os.path.join(C.ASSETS, "mixamo", *p)
BK = lambda *p: os.path.join(C.ASSETS, "bk", *p)

TOP = 0.935
BOARD = Vector((0.42, -0.12, TOP))
PLATE = Vector((0.36, -0.14, TOP + 0.041))          # taxta 4.1 sm qalin          # qalampirli likopcha (taxta ustida)
MEGAN_LOC = Vector((0.29, -0.95, 0.0))              # stoldan biroz nari: kameralar shkaflar ostidan tashqarida
MOUTH_Y = 0.026                                       # og'iz yorig'i (Head fazosi)
LIP = Vector((0.0, MOUTH_Y, 0.157))                   # lab oldi (Head fazosi)
HINGE = Vector((0.0, 0.05, 0.035))                    # jag' bo'g'imi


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


# ------------------------------------------------------------------ xona
def build_room():
    C.world_hdri(PH("hdri", "kloofendal_48d_partly_cloudy_puresky.hdr"), strength=0.6, rot=2.0)
    import_gltf(BK("984fd8f8_d.glb"), name="Kitchen")
    bpy.ops.mesh.primitive_plane_add(size=14, location=(0, -2, 0))
    floor = bpy.context.object
    floor.name = "Floor"
    C.assign(floor, C.pbr_texture("WoodFloor", PH("tex", "wood_floor"), scale=4.0, rough_mult=0.8))
    tiles = C.pbr_texture("Tiles", PH("tex", "long_white_tiles"), scale=3.0)
    plaster = C.principled("Plaster", (0.78, 0.74, 0.68), rough=0.85)
    C.add_noise_color(plaster, (0.8, 0.76, 0.7), (0.72, 0.68, 0.62), scale=3, bump=0.05)

    def wall(name, loc, rot, sx, sy, mat):
        bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
        w = bpy.context.object
        w.name = name
        w.scale = (sx, sy, 1)
        C.assign(w, mat)
        return w
    wall("WallBack", (0, 0.31, 1.6), (math.pi / 2, 0, 0), 8, 3.2, tiles)
    wall("WallRight", (3.2, -2, 1.6), (math.pi / 2, 0, math.pi / 2), 5, 3.2, plaster)
    wall("WallFront", (0, -4.4, 1.6), (math.pi / 2, 0, 0), 8, 3.2, plaster)
    for nm, loc, sc in [("WL1", (-2.6, -0.8, 1.6), (2.2, 3.2)), ("WL2", (-2.6, -3.5, 1.6), (1.8, 3.2)),
                        ("WL3", (-2.6, -1.8, 0.45), (1.6, 0.9)), ("WL4", (-2.6, -1.8, 2.75), (1.6, 0.9))]:
        wall(nm, loc, (math.pi / 2, 0, math.pi / 2), *sc, plaster)
    wall("Ceiling", (0, -2, 3.2), (0, 0, 0), 8, 5, C.principled("Ceil", (0.9, 0.88, 0.85), 0.9))

    import_gltf(PH("models", "wooden_bowl_01", "wooden_bowl_01.gltf"), loc=(-0.3, 0.0, TOP))
    for i, (dx, dy) in enumerate([(-0.03, 0.02), (0.04, -0.02), (0.0, 0.05)]):
        import_gltf(PH("models", "food_lime_01", "food_lime_01.gltf"), loc=(-0.3 + dx, dy, TOP + 0.03),
                    rot_z=i * 1.3, name=f"Lime{i}")
    import_gltf(PH("models", "vintage_electric_kettle", "vintage_electric_kettle.gltf"),
                loc=(-0.85, 0.05, TOP), rot_z=0.5)
    import_gltf(PH("models", "potted_plant_01", "potted_plant_01.gltf"), loc=(-2.1, -0.9, 0), scale=1.4)
    import_gltf(PH("models", "wooden_cutting_board", "wooden_cutting_board.gltf"), loc=BOARD)
    plate, _ = import_gltf(BK("78949041_d.glb"), loc=PLATE, rot_z=0.4, scale=1.25, name="ChiliPlate")
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name.startswith("Cylinder") and o.parent and o.parent.name.startswith("plate"):
            for s in o.material_slots:
                if s.material and s.material.name.startswith("pepper") and "top" not in s.material.name:
                    chili_skin(s.material)

    wl = C.area_light("Window", (-2.55, -1.8, 1.6), (0, math.radians(-90), 0), 1.6, 900,
                      color=(1.0, 0.95, 0.88), size_y=1.4)
    wl.visible_camera = False
    sun = bpy.data.lights.new("Sun", "SUN")
    sun.energy = 3.0
    sun.angle = math.radians(3)
    sun.color = (1.0, 0.9, 0.75)
    so = C.link(bpy.data.objects.new("Sun", sun))
    so.rotation_euler = (math.radians(60), 0, math.radians(-70))
    C.area_light("Ceil", (0.3, -1.2, 3.1), (0, 0, 0), 2.5, 350, color=(1.0, 0.94, 0.86))
    C.area_light("UnderCab", (-0.5, 0.0, 1.45), (0, 0, 0), 2.6, 60, color=(1.0, 0.85, 0.65), size_y=0.15)
    for o in bpy.data.objects:
        if o.type == "LIGHT":
            o.visible_camera = False
    return floor


def chili_skin(m):
    """Qalampir po'sti: to'yingan qizil, nam yaltiroq (coat), biroz SSS."""
    p = m.node_tree.nodes.get("Principled BSDF")
    if not p:
        return
    for l in list(p.inputs["Base Color"].links):
        m.node_tree.links.remove(l)
    p.inputs["Base Color"].default_value = (0.32, 0.006, 0.003, 1)
    p.inputs["Roughness"].default_value = 0.25
    p.inputs["Coat Weight"].default_value = 0.7
    p.inputs["Coat Roughness"].default_value = 0.08
    p.inputs["Subsurface Weight"].default_value = 0.2
    p.inputs["Subsurface Radius"].default_value = (1.0, 0.2, 0.1)
    p.inputs["Subsurface Scale"].default_value = 0.004


# ------------------------------------------------------------------ Megan
def add_megan(anims, loc=MEGAN_LOC, rot_z=math.pi, mouth=True):
    """anims: [(nom, start, speed, extrap, blend_in, blend_out)]. mouth=True -> 'jaw' shape key + og'iz ichi."""
    root, arm, meshes = M.import_character(MX("char", "Megan.fbx"), "Megan")
    root.location = loc
    root.rotation_euler[2] = rot_z
    bpy.context.view_layer.update()
    if mouth:
        open_mouth(arm, body_of(meshes))
    cache = {}
    for spec in anims:
        name, start, speed, extrap, bin_, bout = spec[:6]
        if name not in cache:
            cache[name] = M.load_action_path(MX("anim", name + ".fbx"))
        s = M.apply_action(arm, cache[name], start=start, speed=speed)
        if len(spec) > 6:                      # (src_a, src_b): harakatning faqat bir qismi
            s.action_frame_start, s.action_frame_end = spec[6]
            s.scale = 1.0 / speed
            s.frame_start = start
        s.use_auto_blend = False
        s.extrapolation = extrap
        s.blend_in = bin_
        s.blend_out = bout
    return root, arm, meshes


def body_of(meshes=None):
    return next(o for o in (meshes or bpy.data.objects) if o.name.endswith("_Body"))


def head_matrix(arm):
    """Head suyagining dunyo matritsasi, masshtabsiz (joriy kadrda)."""
    bpy.context.view_layer.update()
    m = arm.matrix_world @ arm.pose.bones["mixamorig:Head"].matrix
    l, r, _ = m.decompose()
    return Matrix.LocRotScale(l, r, Vector((1, 1, 1)))


def sstep(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def open_mouth(arm, body, deg=7.0):
    """solak.py usuli: dam holatida og'iz yorig'idan pastdagi vertekslarni jag' o'qi atrofida buramiz."""
    HM = head_matrix(arm)
    HMi = HM.inverted()
    Wb = body.matrix_world.copy()
    Wbi3 = Wb.inverted().to_3x3()
    if not body.data.shape_keys:
        body.shape_key_add(name="Basis", from_mix=False)
    kb = body.shape_key_add(name="jaw", from_mix=False)
    kb.value = 0.0
    rot = Matrix.Rotation(math.radians(deg), 3, "X")
    for i, v in enumerate(body.data.vertices):
        p = HMi @ (Wb @ v.co)
        if p.y > MOUTH_Y + 0.001 or p.y < -0.09 or p.z < 0.0 or abs(p.x) > 0.085:
            continue
        w = (sstep(MOUTH_Y + 0.001, MOUTH_Y - 0.003, p.y) * sstep(0.0, 0.05, p.z) * sstep(-0.09, -0.03, p.y)
             * (1 - sstep(0.06, 0.085, abs(p.x))))
        if w <= 0:
            continue
        q = HINGE + rot @ (p - HINGE)
        kb.data[i].co = v.co + Wbi3 @ (HM.to_3x3() @ ((q - p) * w))
    # og'iz ichi: qorong'i bo'shliq, tishlar, til
    anc = head_anchor(arm, "MouthAnchor")
    dark = C.principled("MouthDark", (0.08, 0.015, 0.015), rough=0.6)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.022, segments=24, ring_count=12)
    d = bpy.context.object
    d.name = "MouthIn"
    d.parent = anc
    d.location = (0, MOUTH_Y - 0.006, 0.128)
    d.scale = (1.0, 0.6, 1.0)
    C.assign(d, dark)
    teeth = C.principled("Teeth", (0.9, 0.87, 0.8), rough=0.25)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.019, minor_radius=0.0035, major_segments=32, minor_segments=8)
    t = bpy.context.object
    t.name = "Teeth"
    t.parent = anc
    t.location = (0, MOUTH_Y + 0.001, 0.131)
    t.scale = (1.0, 1.0, 0.75)
    C.assign(t, teeth)
    tongue = C.principled("Tongue", (0.6, 0.12, 0.13), rough=0.35, sss=0.3, sss_radius=(1, 0.3, 0.2), sss_scale=0.003)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.016, segments=20, ring_count=10)
    tg = bpy.context.object
    tg.name = "Tongue"
    tg.parent = anc
    tg.location = (0, MOUTH_Y - 0.012, 0.13)
    tg.scale = (1.0, 0.35, 1.3)
    C.assign(tg, tongue)
    for o in (d, t, tg):
        C.smooth(o)
    return kb


def jaw_keys(keys):
    kb = body_of().data.shape_keys.key_blocks["jaw"]
    for f, v in keys:
        kb.value = v
        kb.keyframe_insert("value", frame=f)


def head_anchor(arm, name="HeadAnchor", bone="mixamorig:Head"):
    """Suyakka yopishgan bo'sh ob'ekt (masshtabsiz): bolalarining mahalliy koordinatasi = suyak fazosi (m)."""
    if name in bpy.data.objects:
        return bpy.data.objects[name]
    e = C.link(bpy.data.objects.new(name, None))
    c = e.constraints.new("CHILD_OF")
    c.target = arm
    c.subtarget = bone
    c.use_scale_x = c.use_scale_y = c.use_scale_z = False
    c.set_inverse_pending = False
    c.inverse_matrix = Matrix.Identity(4)
    return e


def head_point(arm, f, p):
    """Head fazosidagi nuqta -> dunyo (f kadrda)."""
    bpy.context.scene.frame_set(int(f))
    return head_matrix(arm) @ Vector(p)


# ------------------------------------------------------------------ olov
def _m(nt, op, a, b=None, clamp=False):
    n = nt.nodes.new("ShaderNodeMath")
    n.operation = op
    n.use_clamp = clamp
    for i, x in enumerate((a, b)):
        if x is None:
            continue
        if isinstance(x, (int, float)):
            n.inputs[i].default_value = x
        else:
            nt.links.new(x, n.inputs[i])
    return n.outputs[0]


def fire_material(name, power_keys, flow_keys=None, w_keys=None):
    """Hajmli olov: 4D shovqin oqimi (+Z bo'ylab), konus bo'ylab so'nish, qizil->sariq-oq emissiya.
    power_keys: [(kadr, 0..1)] — umumiy kuch (zichlik va yorqinlik)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    out = nt.nodes["Material Output"]
    vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Color"].default_value = (0.0, 0.0, 0.0, 1)
    vol.inputs["Absorption Color"].default_value = (1.0, 0.3, 0.03, 1)   # orqadagi yorug'lik to'q sariqqa bo'yaladi
    tc = nt.nodes.new("ShaderNodeTexCoord")
    gen = tc.outputs["Generated"]
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(gen, sep.inputs["Vector"])
    gz = sep.outputs["Z"]
    # radial masofa (Generated XY markazdan), konus radiusiga nisbatan
    dx = _m(nt, "SUBTRACT", sep.outputs["X"], 0.5)
    dy = _m(nt, "SUBTRACT", sep.outputs["Y"], 0.5)
    rr = _m(nt, "SQRT", _m(nt, "ADD", _m(nt, "MULTIPLY", dx, dx), _m(nt, "MULTIPLY", dy, dy)))
    allowed = _m(nt, "ADD", _m(nt, "MULTIPLY", gz, 0.42), 0.08)
    radial = _m(nt, "SUBTRACT", 1.0, _m(nt, "DIVIDE", rr, allowed), clamp=True)
    along = _m(nt, "MULTIPLY", _m(nt, "POWER", _m(nt, "SUBTRACT", 1.0, gz, clamp=True), 0.5), sstep_node(nt, gz, 0.0, 0.05))
    # oqim shovqini
    mp = nt.nodes.new("ShaderNodeMapping")
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    mp.inputs["Scale"].default_value = (14, 14, 9)
    for f, z in (flow_keys or []):
        mp.inputs["Location"].default_value[2] = z
        mp.inputs["Location"].keyframe_insert("default_value", index=2, frame=f)
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.noise_dimensions = "4D"
    nz.inputs["Scale"].default_value = 1.0
    nz.inputs["Detail"].default_value = 5
    nz.inputs["Roughness"].default_value = 0.6
    nz.inputs["Distortion"].default_value = 0.8
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    for f, w in (w_keys or []):
        nz.inputs["W"].default_value = w
        nz.inputs["W"].keyframe_insert("default_value", frame=f)
    shape = _m(nt, "MULTIPLY", _m(nt, "POWER", radial, 0.7), along)
    raw = _m(nt, "SUBTRACT", _m(nt, "ADD", _m(nt, "MULTIPLY", shape, 1.0), _m(nt, "MULTIPLY", nz.outputs["Fac"], 1.2)), 0.85, clamp=True)
    power = nt.nodes.new("ShaderNodeValue")
    power.name = "Power"
    for f, v in power_keys:
        power.outputs[0].default_value = v
        power.outputs[0].keyframe_insert("default_value", frame=f)
    heat = _m(nt, "MULTIPLY", _m(nt, "MULTIPLY", raw, 4.0), power.outputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.0, (0.6, 0.03, 0.0, 1)
    e[1].position, e[1].color = 1.0, (1.0, 0.6, 0.08, 1)
    e.new(0.45).color = (1.0, 0.16, 0.0, 1)
    nt.links.new(heat, ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], vol.inputs["Emission Color"])
    nt.links.new(_m(nt, "MULTIPLY", heat, 60.0), vol.inputs["Emission Strength"])
    nt.links.new(_m(nt, "MULTIPLY", heat, 6.0), vol.inputs["Density"])
    nt.links.new(vol.outputs["Volume"], out.inputs["Volume"])
    return m, power


def sstep_node(nt, x, a, b):
    t = _m(nt, "DIVIDE", _m(nt, "SUBTRACT", x, a), b - a, clamp=True)
    return _m(nt, "MULTIPLY", _m(nt, "MULTIPLY", t, t), _m(nt, "SUBTRACT", 3.0, _m(nt, "MULTIPLY", t, 2.0)))


def mouth_fire(arm, power_keys, start, end, length=0.42, radius=0.13, tilt=12, light=True, name="Fire", gain=1.8):
    """Og'izdan old tomonga (Head +Z) chiqadigan olov konusi + titroq to'q sariq chiroq.
    gain — yorug' oshxonada olov ko'rinishi uchun kuch ko'paytiruvchisi."""
    power_keys = [(f, v * gain) for f, v in power_keys]
    anc = head_anchor(arm, "MouthAnchor")
    bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=0.018, radius2=radius, depth=length)
    cone = bpy.context.object
    cone.name = name
    pv = C.link(bpy.data.objects.new(name + "Pivot", None))
    pv.parent = anc
    pv.location = LIP + Vector((0, 0.0, -0.005))
    pv.rotation_euler = (math.radians(-tilt), 0, 0)
    cone.parent = pv
    cone.location = (0, 0, length / 2)
    n = max(2, (end - start) // 6)
    flow = [(start + (end - start) * i / n, -2.6 * (end - start) / 24 * i / n) for i in range(n + 1)]
    wk = [(start, 0.0), (end, (end - start) / 24 * 1.6)]
    mat, power = fire_material(name + "Mat", power_keys, flow, wk)
    for fc in (mat.node_tree.animation_data.action and M._fcurves(mat.node_tree.animation_data.action)) or []:
        if "Location" in fc.data_path or "W" in fc.data_path or "inputs[" in fc.data_path:
            for k in fc.keyframe_points:
                k.interpolation = "LINEAR"
    C.assign(cone, mat)
    cone.visible_shadow = False
    sc = bpy.context.scene
    sc.cycles.volume_step_rate = 2.0
    sc.cycles.volume_bounces = 0
    if light:
        l = bpy.data.lights.new(name + "Light", "POINT")
        l.color = (1.0, 0.45, 0.12)
        l.shadow_soft_size = 0.08
        lo = C.link(bpy.data.objects.new(name + "Light", l))
        lo.parent = pv
        lo.location = (0, 0.02, 0.16)
        lo.visible_camera = False
        for f, v in power_keys:
            l.energy = 60 * v
            l.keyframe_insert("energy", frame=f)
        fc = [c for c in M._fcurves(l.animation_data.action) if c.data_path == "energy"][0]
        nm = fc.modifiers.new("NOISE")
        nm.scale = 2.0
        nm.strength = 25
    return cone, pv, power


# ------------------------------------------------------------------ rekvizitlar
def hand_prop(arm, obj, loc, rot, bone="mixamorig:LeftHand", name=None):
    """obj ni qo'l suyagiga yopishtiradi (Hand fazosi: Y = barmoqlar tomon)."""
    anc = head_anchor(arm, name or f"{bone}_anchor", bone)
    obj.parent = anc
    obj.location = loc
    obj.rotation_euler = rot
    return anc


def pepper_in_hand(arm, loc=(0.0, 0.095, 0.002), rot=(0, 0, math.radians(90))):
    """Likopchadagi qalampirlardan birining nusxasi — origin dumchada, uzunasi +X."""
    src = bpy.data.objects["Cylinder.022"]
    me = src.data.copy()
    o = C.link(bpy.data.objects.new("HandPepper", me))
    o.scale = (1.25,) * 3
    for s, ms in zip(o.material_slots, src.material_slots):
        s.material = ms.material
    # origin -> dumcha (pepper top materiali) markazi
    top_idx = [i for i, ms in enumerate(src.material_slots) if ms.material and "top" in ms.material.name]
    vs = [me.vertices[v].co for p in me.polygons if p.material_index in top_idx for v in p.vertices]
    c = sum(vs, Vector()) / len(vs) if vs else Vector()
    far = max(me.vertices, key=lambda v: (v.co - c).length).co
    ax = (far - c).normalized()
    # mesh'ni shunday buramizki dumcha (0,0,0), uchi +X
    q = ax.rotation_difference(Vector((1, 0, 0))).to_matrix().to_4x4()
    me.transform(q @ Matrix.Translation(-c))
    hand_prop(arm, o, loc, rot)
    return o


def bite_cutter(pepper, frame, keep=0.6):
    """Tishlash: frame dan keyin qalampir uchi Boolean bilan kesiladi (uzunligining keep qismi qoladi)."""
    L = max(v.co.x for v in pepper.data.vertices)
    bpy.ops.mesh.primitive_cube_add(size=1)
    cut = bpy.context.object
    cut.name = "BiteCut"
    cut.parent = pepper
    cut.scale = (L, 0.2, 0.2)
    cut.location = (L * (keep + 0.5) + 5.0, 0, 0)
    cut.keyframe_insert("location", frame=frame - 1)
    cut.location = (L * (keep + 0.5), 0, 0)
    cut.keyframe_insert("location", frame=frame)
    for fc in M._fcurves(cut.animation_data.action):
        for k in fc.keyframe_points:
            k.interpolation = "CONSTANT"
    cut.hide_render = True
    cut.display_type = "WIRE"
    b = pepper.modifiers.new("Bite", "BOOLEAN")
    b.object = cut
    b.operation = "DIFFERENCE"
    b.solver = "EXACT"
    return cut


def clear_mat(name, tint=(1, 1, 1), blend=0.2):
    """Yorug' sahnada tiniq ko'rinadigan shisha/suv: Transparent (rangli) + Glossy, Fresnel bilan."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (*tint, 1)
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Roughness"].default_value = 0.05
    fr = nt.nodes.new("ShaderNodeLayerWeight")
    fr.inputs["Blend"].default_value = blend
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(fr.outputs[0], mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(gl.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    return m


def glass(name, fill="water", h=0.12, r=0.034, level=0.75):
    """Yupqa stakan (Solidify'siz, IOR 1.06 — tiniq) + ichida suv yoki sut. Origin = stakan tagi markazi."""
    root = C.link(bpy.data.objects.new(name, None))
    gm = clear_mat(name + "Glass", (1, 1, 1), 0.2)
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, vertices=48, end_fill_type="NOTHING")
    g = bpy.context.object
    g.name = name + "Wall"
    g.parent = root
    g.location = (0, 0, h / 2)
    C.assign(g, gm)
    C.smooth(g)
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=0.006, vertices=48)
    bt = bpy.context.object
    bt.parent = root
    bt.location = (0, 0, 0.003)
    C.assign(bt, gm)
    if fill == "milk":
        lm = C.principled(name + "Milk", (0.93, 0.92, 0.88), rough=0.3, sss=0.6, sss_radius=(1, 0.9, 0.7), sss_scale=0.01)
    else:
        lm = clear_mat(name + "Water", (0.75, 0.9, 1.0), 0.35)
    bpy.ops.mesh.primitive_cylinder_add(radius=r * 0.96, depth=h * level, vertices=48)
    lq = bpy.context.object
    lq.name = name + "Liquid"
    lq.parent = root
    lq.location = (0, 0, 0.006 + h * level / 2)
    C.assign(lq, lm)
    C.smooth(lq)
    return root


def yogurt_bowl(loc, r=0.075):
    """Qatiq: oq sopol kosa (yarim shar, Solidify) ichida silliq oq-krem yuz."""
    cer = C.principled("Ceramic", (0.92, 0.9, 0.86), rough=0.2, coat=0.6)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=48, ring_count=24)
    b = bpy.context.object
    b.name = "QatiqBowl"
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(b.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z > 0.0001], context="VERTS")
    bm.to_mesh(b.data)
    bm.free()
    b.scale = (1, 1, 0.7)
    b.location = (loc[0], loc[1], loc[2] + r * 0.7)
    b.modifiers.new("Solid", "SOLIDIFY").thickness = 0.005
    C.assign(b, cer)
    C.smooth(b)
    m = C.principled("Qatiq", (0.95, 0.94, 0.9), rough=0.3, sss=0.5, sss_radius=(1, 0.9, 0.8), sss_scale=0.005)
    C.add_noise_color(m, (0.96, 0.95, 0.91), (0.9, 0.88, 0.82), scale=40, bump=0.15, bump_scale=60)
    bpy.ops.mesh.primitive_cylinder_add(radius=r * 0.93, depth=0.004, vertices=48)
    s = bpy.context.object
    s.name = "QatiqTop"
    s.location = (loc[0], loc[1], loc[2] + r * 0.7 - 0.012)
    C.assign(s, m)
    return b


def upright_in_hand(arm, obj, frame, h=0.12, r=0.034, grip=0.07, bone="mixamorig:LeftHand"):
    """obj (origin = tagi) ni qo'lga bog'laydi: frame kadrda tik turadi, yon devori kaftga tegadi.
    Keyin qo'l bilan birga buriladi (ichganda egiladi)."""
    anc = head_anchor(arm, f"{bone}_anchor", bone)
    bpy.context.scene.frame_set(int(frame))
    bpy.context.view_layer.update()
    pm = arm.matrix_world @ arm.pose.bones[bone].matrix
    l, q, _ = pm.decompose()
    Hf = Matrix.LocRotScale(l, q, Vector((1, 1, 1)))
    palm = Hf @ Vector((0, grip, 0))
    hips = arm.matrix_world @ arm.pose.bones["mixamorig:Spine2"].matrix.to_translation()
    away = Vector((palm.x - hips.x, palm.y - hips.y, 0)).normalized()
    base = palm + away * (r + 0.012) - Vector((0, 0, h * 0.45))
    W = Matrix.Translation(base)
    obj.parent = anc
    obj.matrix_parent_inverse = Matrix.Identity(4)
    local = Hf.inverted() @ W
    obj.location = local.to_translation()
    obj.rotation_euler = local.to_euler()
    return anc


def glass_follow(arm, obj, f0, f1, h=0.12, r=0.034, bone="mixamorig:LeftHand"):
    """Stakanni har kadrda kalitlaydi: qo'l pastda — tik, kaftga tegib turadi; qo'l og'izga
    yaqinlashganda (≤ 0.2 m) — cheti labga tegadi va stakan ~60° egiladi (ichish)."""
    sc = bpy.context.scene
    obj.parent = None
    obj.rotation_mode = "QUATERNION"
    up = Vector((0, 0, 1))
    for f in range(int(f0), int(f1) + 1):
        sc.frame_set(f)
        bpy.context.view_layer.update()
        hm = arm.matrix_world @ arm.pose.bones[bone].matrix
        l, q, _ = hm.decompose()
        P = l + q @ Vector((0, 0.07, 0))
        HM = head_matrix(arm)
        Mo = HM @ (LIP + Vector((0, -0.006, -0.004)))
        F = (HM.to_3x3() @ Vector((0, 0, 1))).normalized()
        sp = arm.matrix_world @ arm.pose.bones["mixamorig:Spine2"].matrix.to_translation()
        away = Vector((P.x - sp.x, P.y - sp.y, 0)).normalized()
        d = sstep(0.24, 0.14, (P - Mo).length)
        base_hold = P + away * (r + 0.012) - up * (h * 0.45)
        ax_drink = (-F * 0.75 + up * 0.55).normalized()
        base_drink = Mo - ax_drink * h - F * 0.0
        ax = up.lerp(ax_drink, d).normalized()
        obj.location = base_hold.lerp(base_drink, d)
        obj.rotation_quaternion = up.rotation_difference(ax)
        obj.keyframe_insert("location", frame=f)
        obj.keyframe_insert("rotation_quaternion", frame=f)
    return obj


def thermometer(arm):
    """Og'izdagi raqamli termometr + suzib turgan '36.6°C' yozuvi (Head fazosida)."""
    anc = head_anchor(arm, "MouthAnchor")
    root = C.link(bpy.data.objects.new("Thermo", None))
    root.parent = anc
    root.location = LIP + Vector((0.0, -0.004, -0.02))
    root.rotation_euler = (math.radians(-15), 0, 0)
    white = C.principled("ThermoBody", (0.92, 0.93, 0.95), rough=0.3)
    metal = C.principled("ThermoTip", (0.8, 0.8, 0.82), rough=0.15)
    metal.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 1.0
    bpy.ops.mesh.primitive_cylinder_add(radius=0.006, depth=0.11, vertices=24)
    b = bpy.context.object
    b.parent = root
    b.rotation_euler = (math.radians(90), 0, 0)
    b.location = (0, 0, 0.075)
    b.rotation_euler = (0, 0, 0)
    C.assign(b, white)
    bpy.ops.mesh.primitive_cube_add(size=1)
    bx = bpy.context.object
    bx.parent = root
    bx.location = (0, 0.0, 0.1)
    bx.scale = (0.024, 0.012, 0.05)
    C.assign(bx, white)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.003, depth=0.03, vertices=16)
    tp = bpy.context.object
    tp.parent = root
    tp.location = (0, 0, 0.012)
    C.assign(tp, metal)
    # LCD
    lcd = C.principled("LCD", (0.6, 0.75, 0.6), rough=0.2, emission=(0.5, 1.0, 0.6), emit_strength=0.6)
    bpy.ops.mesh.primitive_plane_add(size=1)
    l = bpy.context.object
    l.parent = root
    l.location = (0, 0.0062, 0.1)
    l.rotation_euler = (math.radians(-90), 0, 0)
    l.scale = (0.018, 0.03, 1)
    C.assign(l, lcd)
    return root


def label(text, loc, size=0.06, color=(0.4, 1.0, 0.55), strength=4.0, rot=(math.radians(90), 0, 0)):
    """Kamera tomonga qaragan emissiyali matn (Inter ExtraBold bo'lsa o'sha)."""
    cu = bpy.data.curves.new("Lbl", "FONT")
    cu.body = text
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    cu.size = size
    cu.extrude = size * 0.08
    for f in ("/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        if os.path.exists(f):
            cu.font = bpy.data.fonts.load(f)
            break
    o = C.link(bpy.data.objects.new("Label", cu))
    o.location = loc
    o.rotation_euler = rot
    m = bpy.data.materials.new("LabelMat")
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Emission Color"].default_value = (*color, 1)
    p.inputs["Emission Strength"].default_value = strength
    o.data.materials.append(m)
    return o
