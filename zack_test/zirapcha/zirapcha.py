# Zirapcha (zanoza) — Zack D. Films uslubida 28.5 s video (684 kadr, 24 fps, 9:16).
# Asos: zack_test/scene3.py + mixchar.py, zack_test/ishqalash/ishqalash.py (yordamchilar, kamera, yorug'lik),
# zack_test/burish/parts.py (makro barmoq, teri kesimi materiallari).
# Assetlar: zack_test/tools/get_zirapcha.sh
# Render: OUT=/tmp/claude-0/frames/ SAMPLES=8 PCT=40 /tmp/claude-0/bvenv/bin/python -I zack_test/zirapcha/zirapcha.py --render
# Sinov:  FRAMES=20,50,100,180,330 PCT=35 OUT=/tmp/claude-0/test/ ... --render
import bpy, math, sys, os, random, bmesh
HERE = os.path.dirname(os.path.abspath(__file__))
ZT = os.path.dirname(HERE)
sys.path.insert(0, ZT); sys.path.insert(0, os.path.join(ZT, "burish"))
from mathutils import Vector, Matrix, Euler
import mixchar as mc

R = math.radians
OUT = os.environ.get("OUT", "/tmp/claude-0/frames/")
PH = os.environ.get("PH_DIR", "/tmp/claude-0/assets/ph/")
random.seed(11)
bpy.ops.wm.read_factory_settings(use_empty=True)
import parts as P
P.VIEWPORT_OFF = True
sc = bpy.context.scene
sc.render.fps = 24
END = 684
sc.frame_start, sc.frame_end = 1, END

# ---------------- kadrlar (ovoz so'zlariga bog'langan, STORYBOARD.md) ----------------
SHOTS = [(1, "hook"), (30, "grab"), (59, "look"), (90, "alarm"), (145, "cells"), (202, "attack"), (249, "fail"),
         (303, "pus"), (387, "days"), (449, "push"), (529, "deep"), (585, "capsule")]
S = {}
for i, (f, n) in enumerate(SHOTS):
    S[n] = (f, (SHOTS[i + 1][0] - 1) if i + 1 < len(SHOTS) else END)
def rng(*names): return [S[n] for n in names]
GARN = ("hook", "look")
MACN = ("grab", "days")
CUTN = ("alarm", "cells", "attack", "fail", "pus", "push", "deep", "capsule")
GAR = rng(*GARN); MACR = rng(*MACN); CUTR = rng(*CUTN)
SHALLOW = rng("alarm", "cells", "attack", "fail", "pus", "push")
DEEPR = rng("deep", "capsule")
F_IN = 48           # "kirib" — zirapcha teriga kiradi
F_NOW = 100         # "darhol" — signal
F_OUT = 514         # "chiqaradi" — uchi teridan chiqadi
F_DEEP = 556        # "chuqur"

# ---------------- yordamchilar (ishqalash.py dan) ----------------
empty = P.empty
def key(o, f, loc=None, rot=None, scale=None):
    if loc is not None: o.location = loc; o.keyframe_insert("location", frame=f)
    if rot is not None: o.rotation_euler = [R(a) for a in rot]; o.keyframe_insert("rotation_euler", frame=f)
    if scale is not None: o.scale = scale if isinstance(scale, (tuple, list)) else (scale,) * 3; o.keyframe_insert("scale", frame=f)

def fcurves(idb):
    ad = idb.animation_data
    if not ad or not ad.action: return []
    return mc._fcurves(ad.action)

def interp(idb, mode="LINEAR", path=None):
    for fc in fcurves(idb):
        if path and not fc.data_path.startswith(path): continue
        for k in fc.keyframe_points: k.interpolation = mode

def vis(o, ranges, recursive=True):
    objs = [o] + (list(o.children_recursive) if recursive else [])
    for x in objs:
        for fc in fcurves(x):
            if fc.data_path == "hide_render": fc.keyframe_points.clear()
    marks = sorted({1} | {a for a, b in ranges} | {b + 1 for a, b in ranges})
    for f in marks:
        on = any(a <= f <= b for a, b in ranges)
        for x in objs:
            x.hide_render = not on; x.keyframe_insert("hide_render", frame=f)
    for x in objs: interp(x, "CONSTANT", "hide_render")

def mat(name, col, rough=0.5, metal=0.0, emit=0.0, alpha=1.0, coat=0.0, trans=0.0, sss=0.0, emit_col=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal; b.inputs["Alpha"].default_value = alpha
    b.inputs["Coat Weight"].default_value = coat; b.inputs["Transmission Weight"].default_value = trans
    b.inputs["Subsurface Weight"].default_value = sss
    if emit:
        b.inputs["Emission Color"].default_value = (*(emit_col or col), 1); b.inputs["Emission Strength"].default_value = emit
    return m

def pbr(name, folder, scale=1.0, tint=None, proj="BOX"):
    m = bpy.data.materials.new(name); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links; b = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale,) * 3
    L.new(tc.outputs["Object"], mp.inputs[0])
    def img(fn, non_color=False):
        t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(PH, folder, fn))
        t.projection = proj; t.projection_blend = 0.25
        if non_color: t.image.colorspace_settings.name = "Non-Color"
        L.new(mp.outputs[0], t.inputs[0]); return t
    d = img("diff.jpg")
    if tint:
        mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs["Factor"].default_value = 1.0
        L.new(d.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (*tint, 1); L.new(mx.outputs[2], b.inputs["Base Color"])
    else:
        L.new(d.outputs[0], b.inputs["Base Color"])
    L.new(img("rough.jpg", True).outputs[0], b.inputs["Roughness"])
    n = img("nor.jpg", True); nm = N.new("ShaderNodeNormalMap"); L.new(n.outputs[0], nm.inputs["Color"]); L.new(nm.outputs[0], b.inputs["Normal"])
    return m

def box(name, size, loc, m, rot=(0, 0, 0), parent=None, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(location=(0, 0, 0)); o = bpy.context.object
    o.name = name; o.scale = [s / 2 for s in size]; bpy.ops.object.transform_apply(scale=True)
    o.location = loc; o.rotation_euler = [R(a) for a in rot]
    o.data.materials.append(m)
    if bevel:
        bv = o.modifiers.new("bv", "BEVEL"); bv.width = bevel; bv.segments = 2
    if parent: o.parent = parent
    return o

def plane(name, size, loc, m, rot=(0, 0, 0), parent=None):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0)); o = bpy.context.object
    o.name = name; o.scale = (size[0], size[1], 1); bpy.ops.object.transform_apply(scale=True); o.data.materials.append(m)
    o.location = loc; o.rotation_euler = [R(a) for a in rot]
    if parent: o.parent = parent
    return o

def uvs(name, r, loc, m, scale=(1, 1, 1), seg=48, rings=24, parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=r, location=(0, 0, 0))
    o = bpy.context.object; o.name = name; o.location = loc; o.scale = scale; o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = True
    if parent: o.parent = parent
    return o

def import_gltf(path, loc, rot_z=0.0, scale=1.0):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    root = empty(os.path.basename(path).split(".")[0] + "_grp", loc)
    for o in new:
        if o.parent is None: o.parent = root
    root.rotation_euler.z = R(rot_z); root.scale = scale if isinstance(scale, tuple) else (scale,) * 3
    return root

def value_node(m, name, v):
    n = m.node_tree.nodes.new("ShaderNodeValue"); n.name = name; n.outputs[0].default_value = v; return n.outputs[0]
val_key = P.mat_value
M_ = P.math_n

def child_of_bone(name, arm, bone):
    e = empty(name)
    c = e.constraints.new("CHILD_OF"); c.target = arm; c.subtarget = "mixamorig:" + bone
    c.use_scale_x = c.use_scale_y = c.use_scale_z = False; c.inverse_matrix = Matrix.Identity(4)
    return e

CAMS = {}
def camera(name, loc, target, lens, fstop=None, focus=None, clip=0.01):
    d = bpy.data.cameras.new(name); d.lens = lens; d.sensor_fit = "VERTICAL"; d.sensor_height = 24; d.clip_start = clip
    d.clip_end = 400
    c = bpy.data.objects.new(name, d); sc.collection.objects.link(c); c.location = loc
    if target is not None:
        t = c.constraints.new("TRACK_TO"); t.target = target; t.track_axis = "TRACK_NEGATIVE_Z"; t.up_axis = "UP_Y"
    if fstop:
        d.dof.use_dof = True; d.dof.aperture_fstop = fstop
        if isinstance(focus, (int, float)): d.dof.focus_distance = focus
        else: d.dof.focus_object = focus or target
    return c
def shot_cam(name, *a, **k):
    c = camera("cam_" + name, *a, **k); CAMS[name] = c; return c

def shake(cam, f0, f1, amp, seed=1, decay=True):
    rnd = random.Random(seed)
    base = {}
    for f in range(f0, f1 + 1):
        sc.frame_set(f); p = cam.location.copy()
        k = amp * ((1 - (f - f0) / max(1, f1 - f0)) ** 2 if decay else 1.0)
        base[f] = p + Vector((rnd.uniform(-k, k), rnd.uniform(-k, k), rnd.uniform(-k, k)))
    for f, p in base.items():
        cam.location = p; cam.keyframe_insert("location", frame=f)

def lens_keys(cam, pairs):
    for f, l in pairs: cam.data.lens = l; cam.data.keyframe_insert("lens", frame=f)

def path_keys(o, pts):
    for f, p in pts: key(o, f, loc=tuple(p))

def orbit(cam, f0, f1, center, r0, r1, a0, a1, z0, z1, step=2):
    for f in list(range(f0, f1 + 1, step)) + [f1]:
        t = (f - f0) / max(1, f1 - f0); t = t * t * (3 - 2 * t) * 0.5 + t * 0.5
        a = R(a0 + (a1 - a0) * t); rr = r0 + (r1 - r0) * t
        key(cam, f, loc=tuple(Vector(center) + Vector((rr * math.sin(a), -rr * math.cos(a), z0 + (z1 - z0) * t))))

def area(name, loc, size, col, keys, target=None, cam_vis=False, const=True):
    l = bpy.data.objects.new(name, bpy.data.lights.new(name, "AREA")); sc.collection.objects.link(l)
    l.data.size = size; l.data.color = col; l.location = loc
    for f, e in keys: l.data.energy = e; l.data.keyframe_insert("energy", frame=f)
    if const: interp(l.data, "CONSTANT")
    l.visible_camera = cam_vis
    if target is not None:
        t = l.constraints.new("TRACK_TO"); t.target = target; t.track_axis = "TRACK_NEGATIVE_Z"; t.up_axis = "UP_Y"
    return l

def point(name, loc, r, col, keys, const=True):
    l = bpy.data.objects.new(name, bpy.data.lights.new(name, "POINT")); sc.collection.objects.link(l)
    l.data.shadow_soft_size = r; l.data.color = col; l.location = loc; l.visible_camera = False
    for f, e in keys: l.data.energy = e; l.data.keyframe_insert("energy", frame=f)
    if const: interp(l.data, "CONSTANT")
    return l

def lights_for(ranges, energy):
    keys = [(1, 0)]
    for a, b in ranges: keys += [(a, energy), (b + 1, 0)]
    return keys

def ease(t): return t * t * (3 - 2 * t)
def V(*a): return Vector(a)
def ckey(idb, mode="CONSTANT", path=None): interp(idb, mode, path)
def wpos(o, f):
    sc.frame_set(f); bpy.context.view_layer.update(); return o.matrix_world.translation.copy()

# ---------------- yog'och (zirapcha) ----------------
def wood_mat(name, scale=1.0, dark=0.0, fiber=1.0):
    """tolalar mahalliy X bo'ylab; scale = 1/(tola oralig'i)"""
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.75
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.08 * scale, scale, scale); L.new(tc.outputs["Object"], mp.inputs[0])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 6.0; nz.inputs["Detail"].default_value = 8.0
    nz.inputs["Distortion"].default_value = 0.6; L.new(mp.outputs[0], nz.inputs["Vector"])
    wv = N.new("ShaderNodeTexWave"); wv.wave_type = "BANDS"; wv.bands_direction = "Y"; wv.inputs["Scale"].default_value = 9.0
    wv.inputs["Distortion"].default_value = 6.0; wv.inputs["Detail"].default_value = 6.0; wv.inputs["Detail Roughness"].default_value = 0.7
    L.new(mp.outputs[0], wv.inputs["Vector"])
    mx = M_(N, L, "MULTIPLY", wv.outputs["Fac"], nz.outputs["Fac"])
    cr = N.new("ShaderNodeValToRGB"); L.new(mx, cr.inputs[0])
    k = 1.0 - dark
    cr.color_ramp.elements[0].color = (0.32 * k, 0.19 * k, 0.09 * k, 1); cr.color_ramp.elements[1].color = (0.78 * k, 0.6 * k, 0.38 * k, 1)
    cr.color_ramp.elements[0].position = 0.15; cr.color_ramp.elements[1].position = 0.55
    L.new(cr.outputs[0], b.inputs["Base Color"])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.6 * fiber; L.new(mx, bp.inputs["Height"])
    L.new(bp.outputs[0], b.inputs["Normal"])
    return m

def splinter_mesh(name, length, w, h, seed=1, ragged=0.35):
    """zirapcha: X bo'ylab, uchi +X da o'tkir, orqa tomoni yirtiq; markazi (0,0,0)"""
    rnd = random.Random(seed)
    NR, NS = 26, 7
    verts, faces = [], []
    for i in range(NR):
        t = i / (NR - 1); x = -length / 2 + length * t
        taper = (1 - t) ** 0.7 if t > 0.45 else 1.0
        taper = max(0.04, taper * (1.0 - 0.25 * max(0.0, (0.45 - t)) / 0.45))
        bend = 0.08 * h * math.sin(t * 3.0 + seed)
        for j in range(NS):
            a = 2 * math.pi * j / NS
            jit = 1.0 + rnd.uniform(-0.18, 0.18)
            verts.append((x + (rnd.uniform(-1, 1) * length * ragged * 0.04 if i == 0 else 0.0),
                          math.cos(a) * w * 0.5 * taper * jit, math.sin(a) * h * 0.5 * taper * jit + bend))
    for i in range(NR - 1):
        for j in range(NS):
            j2 = (j + 1) % NS
            faces.append((i * NS + j, i * NS + j2, (i + 1) * NS + j2, (i + 1) * NS + j))
    faces.append(tuple(range(NS - 1, -1, -1)))
    faces.append(tuple((NR - 1) * NS + j for j in range(NS)))
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    return o

# ======================================================================
# 1) HOVLI (kunduzi): o't, devor, ish stoli, eski taxtalar uyumi, Megan
# ======================================================================
gar_objs = []
def G_(o): gar_objs.append(o); return o
grass_m = pbr("grass", "leafy_grass", 0.6)
G_(plane("ground", (40, 40), (0, 0, 0), grass_m))
fence_m = pbr("fence", "old_planks_02", 0.9, tint=(0.95, 0.9, 0.85))
plank_m = pbr("plank", "brown_planks_04", 1.4, tint=(0.95, 0.88, 0.8))
oldw_m = pbr("oldwood", "old_planks_02", 1.6)
# taxta devor (orqa fon)
for i in range(30):
    x = -6 + i * 0.4
    G_(box(f"fence_{i}", (0.38, 0.025, 1.9 + random.uniform(-0.05, 0.05)), (x, 3.2, 0.95), fence_m, rot=(0, 0, random.uniform(-1, 1))))
for z in (0.4, 1.5):
    G_(box(f"rail_{z}", (12, 0.06, 0.09), (0, 3.15, z), fence_m))
# ish stoli va asboblar
G_(import_gltf(PH + "WoodenTable_02/WoodenTable_02.gltf", (1.5, 1.6, 0), 10, 1.0))
G_(import_gltf(PH + "handsaw_wood/handsaw_wood.gltf", (1.4, 1.55, 0.8), 30, 1.0))
G_(import_gltf(PH + "garden_gloves_01/garden_gloves_01.gltf", (1.85, 1.5, 0.8), -20, 1.0))
# o't tuplari
rg = random.Random(5)
grass_src = import_gltf(PH + "grass_medium_01/grass_medium_01.gltf", (0, 0, -50), 0, 1.0)
src_meshes = [o for o in grass_src.children_recursive if o.type == "MESH"]
for i in range(140):
    a = rg.uniform(0, 2 * math.pi); d = rg.uniform(0.55, 6.0)
    p = V(math.cos(a) * d, math.sin(a) * d * 0.9 + 0.6, 0)
    if abs(p.x) < 0.5 and -1.3 < p.y < 0.4: continue
    g = empty(f"grass_{i}", tuple(p)); g.rotation_euler.z = rg.uniform(0, 6.28); g.scale = (rg.uniform(0.5, 1.0),) * 3
    for s in src_meshes:
        c = s.copy(); sc.collection.objects.link(c); c.parent = g; c.matrix_parent_inverse = Matrix.Identity(4)
        c.location = (0, 0, 0)
    G_(g)
# kameraga yaqin o't (ilgak kadri, oldingi plan)
for i, (x, y) in enumerate(((0.35, -1.45), (0.75, -1.55), (0.1, -1.7), (0.55, -1.9))):
    g = empty(f"grass_fg_{i}", (x, y, 0)); g.scale = (0.55,) * 3; g.rotation_euler.z = i * 1.3
    for s in src_meshes:
        c = s.copy(); sc.collection.objects.link(c); c.parent = g; c.location = (0, 0, 0)
    G_(g)
# eski taxtalar uyumi (Megan oldida)
PILE = V(0.06, -0.52, 0.0)
brick_m = mat("brick", (0.45, 0.2, 0.14), 0.85)
for bx_ in (-0.18, 0.22):
    G_(box(f"brick_{bx_}", (0.1, 0.2, 0.05), tuple(PILE + V(bx_, 0, 0.025)), brick_m, rot=(0, 0, 4), bevel=0.003))
for i, (dx, dz, rz) in enumerate(((0.0, 0.062, 2), (0.03, 0.086, -4), (-0.02, 0.11, 3))):
    G_(box(f"pile_{i}", (0.62, 0.12, 0.024), tuple(PILE + V(dx, 0, dz)), oldw_m, rot=(0, 0, rz), bevel=0.004))
G_(box("pile_far", (1.2, 0.14, 0.025), (-0.9, -0.2, 0.0125), oldw_m, rot=(0, 0, 20), bevel=0.004))

# Megan
mroot, meg, mmeshes = mc.load_character("meg", "Megan.fbx"); sc.render.fps = 24
for o in mmeshes:
    for s in o.material_slots:
        if s.material and "Principled BSDF" in s.material.node_tree.nodes:
            b_ = s.material.node_tree.nodes["Principled BSDF"]
            b_.inputs["Metallic"].default_value = 0.0            # FBX importi 0.5 beradi: kiyim lateksdek yaltiraydi
def A_(f, inplace=True):
    a = mc.load_action(f, inplace); sc.render.fps = 24; return a
LIFT = A_("Lifting.fbx")
LOFF = -15                                 # harakatning 37-kadri (qo'l yerda) -> sahna 22-kadri
s_ = mc.add_strip(meg, LIFT, LOFF, blend=0, hold=True)
mroot.location = (0, 0, 0)
for o in mmeshes: vis(o, GAR, recursive=False)
F_GRAB = 37 + LOFF

# qo'ldagi taxta: qo'l (RightHand) ga bog'langan, ushlagan kadridan ko'rinadi
handE = child_of_bone("meg_rhand", meg, "RightHand")
top = bpy.data.objects["pile_2"]
sc.frame_set(F_GRAB); bpy.context.view_layer.update()
Mh = handE.matrix_world.copy(); Mp = top.matrix_world.copy()
hp_ = box("plank_hand", (0.62, 0.12, 0.024), (0, 0, 0), oldw_m, bevel=0.004)
hp_.parent = handE; hp_.matrix_parent_inverse = Matrix.Identity(4); hp_.matrix_basis = Mh.inverted() @ Mp
vis(hp_, [(F_GRAB, S["hook"][1])])
headE = child_of_bone("meg_head", meg, "Head")
faceT = empty("faceT", (0.0, 0.075, 0.11), headE)
idxE = child_of_bone("meg_ridx", meg, "RightHandIndex3")

# ======================================================================
# 2) MAKRO: barmoq + g'adir-budur taxta (real o'lcham), zirapcha
# ======================================================================
MAC = V(0.0, 60.0, 1.0)
mac_objs = []
def MC_(o): mac_objs.append(o); return o
mwood = wood_mat("mac_wood", scale=140.0, dark=0.2)
board = MC_(box("mac_board", (0.08, 0.06, 0.01), tuple(MAC + V(0, 0, -0.005)), mwood))
bm_ = board.modifiers.new("sub", "SUBSURF"); bm_.subdivision_type = "SIMPLE"; bm_.levels = bm_.render_levels = 6
tx = bpy.data.textures.new("boardN", "CLOUDS"); tx.noise_scale = 0.0012; tx.noise_depth = 2
dm = board.modifiers.new("disp", "DISPLACE"); dm.texture = tx; dm.strength = 0.00035; dm.texture_coords = "GLOBAL"
# yog'ochdan ko'tarilgan tolalar (zirapchalar)
spl_m = wood_mat("spl_m", scale=900.0, dark=0.0, fiber=0.5)
for i in range(7):
    o = splinter_mesh(f"mac_fib{i}", random.uniform(0.004, 0.009), 0.0005, 0.0003, seed=i + 3)
    o.data.materials.append(spl_m)
    o.location = MAC + V(random.uniform(-0.02, 0.02), random.uniform(-0.02, 0.025), 0.0002)
    o.rotation_euler = (0, R(random.uniform(-14, -4)), R(90 + random.uniform(-12, 12)))
    MC_(o)
# asosiy zirapcha: barmoq tomonga (+Y) qiyalab ko'tarilgan
SPL = splinter_mesh("mac_spl", 0.008, 0.0007, 0.00045, seed=2)
SPL.data.materials.append(spl_m)
SPL.location = MAC + V(0.0, 0.0005, 0.0012); SPL.rotation_euler = (0, R(-14), R(90))
MC_(SPL)
# barmoq: uchi (0,0,0), tanasi +Y, tirnoq +Z
skin = P.skin_material("fing_skin", base=(0.78, 0.52, 0.42))
N = skin.node_tree.nodes; L = skin.node_tree.links; sb = N["Principled BSDF"]
infl = value_node(skin, "infl", 0.0)                       # qizarish + yiring boshchasi (shot "days")
tcF = N.new("ShaderNodeTexCoord")
BUMPC = (0.0015, 0.011, -0.0075)                          # barmoq yostig'idagi zirapcha joyi (mahalliy)
dv = N.new("ShaderNodeVectorMath"); dv.operation = "DISTANCE"; L.new(tcF.outputs["Object"], dv.inputs[0]); dv.inputs[1].default_value = BUMPC
dd = dv.outputs["Value"]
red = M_(N, L, "MULTIPLY", M_(N, L, "SUBTRACT", 1.0, M_(N, L, "DIVIDE", dd, 0.0048), clamp=True), infl)
head_ = M_(N, L, "MULTIPLY", M_(N, L, "SUBTRACT", 1.0, M_(N, L, "DIVIDE", M_(N, L, "SUBTRACT", dd, 0.0011), 0.0008), clamp=True), infl)
sepF = N.new("ShaderNodeSeparateXYZ"); L.new(tcF.outputs["Object"], sepF.inputs[0])
lx = M_(N, L, "SUBTRACT", sepF.outputs[0], BUMPC[0]); ly = M_(N, L, "SUBTRACT", sepF.outputs[1], BUMPC[1])
line_d = M_(N, L, "ABSOLUTE", M_(N, L, "SUBTRACT", ly, M_(N, L, "MULTIPLY", lx, 0.35)))
line = M_(N, L, "MULTIPLY", M_(N, L, "MULTIPLY", M_(N, L, "LESS_THAN", line_d, 0.00018),
                               M_(N, L, "LESS_THAN", M_(N, L, "ABSOLUTE", lx), 0.0024)), infl)
base_link = next(l for l in L if l.to_socket == sb.inputs["Base Color"]); src = base_link.from_socket
c1 = N.new("ShaderNodeMix"); c1.data_type = "RGBA"; L.new(M_(N, L, "POWER", red, 0.7), c1.inputs["Factor"])
L.new(src, c1.inputs[6]); c1.inputs[7].default_value = (0.72, 0.22, 0.18, 1)
c2 = N.new("ShaderNodeMix"); c2.data_type = "RGBA"; L.new(M_(N, L, "MULTIPLY", line, 0.85), c2.inputs["Factor"])
L.new(c1.outputs[2], c2.inputs[6]); c2.inputs[7].default_value = (0.25, 0.1, 0.06, 1)
c3 = N.new("ShaderNodeMix"); c3.data_type = "RGBA"; L.new(head_, c3.inputs["Factor"])
L.new(c2.outputs[2], c3.inputs[6]); c3.inputs[7].default_value = (0.95, 0.85, 0.55, 1)
L.new(c3.outputs[2], sb.inputs["Base Color"])
fing = P.build_finger("finger", r=0.0078, length=0.06, skin=skin, strength=0.0)
fingR = MC_(empty("fingR", tuple(MAC)))
fing.parent = fingR
# shish (shape key): yostiqchadagi do'mboq
fing.shape_key_add(name="Basis", from_mix=False)
kb = fing.shape_key_add(name="bump", from_mix=False); kb.value = 0.0
bc = Vector(BUMPC)
for v, sv in zip(fing.data.vertices, kb.data):
    d = (v.co - bc).length
    if d < 0.012:
        sv.co = v.co + v.normal * 0.0022 * math.exp(-(d / 0.0038) ** 2)
mac_objs.append(fing)
# "grab": barmoq yostig'i taxta ustida -Y tomonga siljiydi (uchi oldinda), zirapcha yostiqqa kiradi
G0, G1 = S["grab"]; D0, D1 = S["days"]
def pad_min(rx):
    Mr = Euler((R(rx), 0, 0)).to_matrix()
    return min((Mr @ v.co).z for v in fing.data.vertices)
for f, y, dz, rx in ((G0, 0.014, 0.0007, 7), (F_IN - 6, 0.002, 0.0002, 7), (F_IN, -0.004, -0.0001, 8),
                     (F_IN + 3, -0.0055, 0.0002, 9), (G1, -0.008, 0.0009, 12)):
    key(fingR, f, loc=tuple(MAC + V(0.0, y, -pad_min(rx) + dz)), rot=(rx, 0, 0))
# "days": barmoq havoda, yostig'i kameraga (-Y) qaragan
key(fingR, D0, loc=tuple(MAC + V(0.0, 0.0, 0.02)), rot=(-80, 0, 8))
key(fingR, D1, loc=tuple(MAC + V(0.0, 0.0, 0.02)), rot=(-84, 0, 2))
ckey(fingR, "CONSTANT")
for fc in fcurves(fingR):
    for k in fc.keyframe_points:
        if G0 <= k.co.x < G1: k.interpolation = "BEZIER"
val_key(skin, "infl", 1, 0.0); val_key(skin, "infl", D0, 0.6); val_key(skin, "infl", D1, 1.0)
kb.value = 0.0; kb.keyframe_insert("value", frame=D0 - 1); kb.value = 0.55; kb.keyframe_insert("value", frame=D0)
kb.value = 1.0; kb.keyframe_insert("value", frame=D1)
ckey(skin.node_tree, "LINEAR")
for o in mac_objs: vis(o, MACR)
for o in (board, SPL) + tuple(o for o in mac_objs if o.name.startswith("mac_fib")): vis(o, [S["grab"]])

# ======================================================================
# 3) TERI KESIMI (10x+): epidermis, derma, yog' qatlami, kapillyarlar, zirapcha, hujayralar, yiring, qobiq
# ======================================================================
CUT = V(60.0, 0.0, 0.0)
YC = -0.8                                     # kesim yuzasi (kameraga qaragan)
cut_objs = []
def C_(o): cut_objs.append(o); return o
croot = C_(empty("cut_root", tuple(CUT)))
epi_m, der_m, fat_m = P.section_mats()
N = fat_m.node_tree.nodes; L = fat_m.node_tree.links; fb_ = N["Principled BSDF"]
tcf = N.new("ShaderNodeTexCoord"); vf = N.new("ShaderNodeTexVoronoi"); vf.feature = "DISTANCE_TO_EDGE"; vf.inputs["Scale"].default_value = 7.0
L.new(tcf.outputs["Object"], vf.inputs["Vector"])
crf = N.new("ShaderNodeValToRGB"); L.new(vf.outputs["Distance"], crf.inputs[0])
crf.color_ramp.elements[0].color = (0.75, 0.38, 0.12, 1); crf.color_ramp.elements[0].position = 0.02
crf.color_ramp.elements[1].color = (1.0, 0.82, 0.38, 1); crf.color_ramp.elements[1].position = 0.12
L.new(crf.outputs[0], fb_.inputs["Base Color"])
bpf = N.new("ShaderNodeBump"); bpf.inputs["Strength"].default_value = 0.9; bpf.inputs["Distance"].default_value = 0.05
L.new(M_(N, L, "POWER", M_(N, L, "MULTIPLY", vf.outputs["Distance"], 8.0, clamp=True), 0.5), bpf.inputs["Height"]); L.new(bpf.outputs[0], fb_.inputs["Normal"])
for m_ in (epi_m, der_m, fat_m):
    b_ = m_.node_tree.nodes["Principled BSDF"]; b_.inputs["Subsurface Scale"].default_value = 0.01
BX = 1.8
SPC = V(0.0, YC, 0.74)                          # sayoz zirapcha markazi (mahalliy)
def bump_amp(x, y): return math.exp(-((x - SPC.x) / 0.55) ** 2 - ((y - YC) / 0.9) ** 2)
layers = {}
def layer_block(nm, z0, z1, m_, a_top, a_bot, NX=200, NY=60):
    """yopiq qatlam bloki: tepa (z1) va ost (z0) to'rlari + yon devorlar; shape key 'bump' ikkalasini alohida ko'taradi"""
    verts, faces = [], []
    def vid(i, j, top): return (0 if top else (NX + 1) * (NY + 1)) + j * (NX + 1) + i
    for top, z in ((True, z1), (False, z0)):
        for j in range(NY + 1):
            for i in range(NX + 1):
                verts.append((-BX + 2 * BX * i / NX, -0.8 + 1.6 * j / NY, z))
    for j in range(NY):
        for i in range(NX):
            faces.append((vid(i, j, 1), vid(i + 1, j, 1), vid(i + 1, j + 1, 1), vid(i, j + 1, 1)))
            faces.append((vid(i, j, 0), vid(i, j + 1, 0), vid(i + 1, j + 1, 0), vid(i + 1, j, 0)))
    ring = [(i, 0) for i in range(NX)] + [(NX, j) for j in range(NY)] + [(i, NY) for i in range(NX, 0, -1)] + [(0, j) for j in range(NY, 0, -1)]
    for k in range(len(ring)):
        (i0, j0), (i1, j1) = ring[k], ring[(k + 1) % len(ring)]
        faces.append((vid(i0, j0, 1), vid(i0, j0, 0), vid(i1, j1, 0), vid(i1, j1, 1)))
    me = bpy.data.meshes.new("cut_" + nm); me.from_pydata(verts, [], faces); me.update()
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("cut_" + nm, me); sc.collection.objects.link(o)
    o.shape_key_add(name="Basis", from_mix=False)
    k_ = o.shape_key_add(name="bump", from_mix=False); k_.value = 0.0
    nt = (NX + 1) * (NY + 1)
    for idx, (v, sv) in enumerate(zip(o.data.vertices, k_.data)):
        a_ = a_top if idx < nt else a_bot
        sv.co = v.co + Vector((0, 0, a_ * bump_amp(v.co.x, v.co.y)))
    o.data.materials.append(m_); o.parent = croot
    for p in o.data.polygons: p.use_smooth = True
    layers[nm] = (o, k_); C_(o)
    return o
layer_block("fat", 0.0, 0.42, fat_m, 0.05, 0.0)
layer_block("derm", 0.42, 0.9, der_m, 0.22, 0.05)
layer_block("epi", 0.9, 1.0, epi_m, 0.24, 0.22, NX=260)
def bump_key(f, v):
    for o, k_ in layers.values(): k_.value = v; k_.keyframe_insert("value", frame=f)
# epidermis yuzasida burmalar (teri naqshi)
# kapillyarlar (kesim yuzasida, yarmi botgan)
cap_m = P.pulse_material("capil", (0.55, 0.04, 0.05), base_emit=0.15, pulse_col=(1.0, 0.1, 0.05), width=0.08)
caps = []
rc = random.Random(4)
CAPZ = (0.55, 0.68)
for ci, zb in enumerate(CAPZ):
    pts = []
    for i in range(16):
        x = -BX + 2 * BX * i / 15
        pts.append((x, YC + 0.005, zb + 0.05 * math.sin(i * 1.7 + ci) + rc.uniform(-0.02, 0.02)))
    caps.append(P.tube(f"cap{ci}", pts, 0.032 - ci * 0.006, cap_m, parent=croot))
# papillar halqalar (derma tepasida)
for i in range(9):
    x = -BX + 0.2 + i * 0.42 + rc.uniform(-0.05, 0.05)
    pts = [(x - 0.05, YC + 0.004, 0.7), (x - 0.06, YC + 0.004, 0.82), (x, YC + 0.004, 0.875), (x + 0.06, YC + 0.004, 0.82), (x + 0.05, YC + 0.004, 0.7)]
    caps.append(P.tube(f"loop{i}", pts, 0.014, cap_m, parent=croot))
for c in caps: C_(c)
# asab tolasi va soch ildizi (bezak)
nerve_m = mat("nerve", (0.95, 0.85, 0.5), 0.4, sss=0.3, emit=0.1)
C_(P.tube("nerve", [(-BX, YC + 0.004, 0.3), (-0.8, YC + 0.004, 0.36), (0.2, YC + 0.004, 0.33), (BX, YC + 0.004, 0.4)], 0.02, nerve_m, parent=croot))
hair_m = mat("hair", (0.08, 0.05, 0.03), 0.35)
for i, x in enumerate((-1.35, 1.3)):
    C_(P.tube(f"hair{i}", [(x - 0.12, YC + 0.01, 0.45), (x - 0.05, YC + 0.01, 0.75), (x + 0.05, YC + 0.01, 1.05), (x + 0.2, YC + 0.01, 1.45)], 0.018, hair_m, parent=croot))
    C_(uvs(f"bulb{i}", 0.055, (x - 0.13, YC + 0.01, 0.42), mat(f"bulbm{i}", (0.85, 0.55, 0.45), 0.4, sss=0.6), scale=(0.8, 0.5, 1.2), parent=croot))
# zirapcha (sayoz): kesim yuzasida yarmi botgan
cwood = wood_mat("cut_wood", scale=6.0, dark=0.0, fiber=1.0)
SPLC = splinter_mesh("cut_spl", 1.6, 0.24, 0.15, seed=5)
SPLC.data.materials.append(cwood); SPLC.parent = croot
SPLC.location = SPC; SPLC.rotation_euler = (0, R(8), R(0)); C_(SPLC)
# yiring
pus_m = mat("pus", (0.95, 0.82, 0.38), 0.15, sss=0.15, coat=1.0)
pb = pus_m.node_tree.nodes["Principled BSDF"]; pb.inputs["Subsurface Scale"].default_value = 0.03
N = pus_m.node_tree.nodes; L = pus_m.node_tree.links
nzp = N.new("ShaderNodeTexNoise"); nzp.inputs["Scale"].default_value = 6.0; nzp.inputs["Detail"].default_value = 5
crp = N.new("ShaderNodeValToRGB"); L.new(nzp.outputs["Fac"], crp.inputs[0])
crp.color_ramp.elements[0].color = (0.62, 0.55, 0.06, 1); crp.color_ramp.elements[1].color = (0.95, 0.88, 0.45, 1)
L.new(crp.outputs[0], pb.inputs["Base Color"])
bpp = N.new("ShaderNodeBump"); bpp.inputs["Strength"].default_value = 0.5; L.new(nzp.outputs["Fac"], bpp.inputs["Height"]); L.new(bpp.outputs[0], pb.inputs["Normal"])
pus = uvs("pus", 1.0, tuple(SPC + V(0, 0, -0.02)), pus_m, scale=(0.01, 0.01, 0.01), parent=croot)
C_(pus)

# immun hujayralar
cell_m = bpy.data.materials.new("cell"); cell_m.use_nodes = True
N = cell_m.node_tree.nodes; L = cell_m.node_tree.links; cb = N["Principled BSDF"]
cb.inputs["Subsurface Weight"].default_value = 1.0; cb.inputs["Subsurface Scale"].default_value = 0.03
cb.inputs["Subsurface Radius"].default_value = (0.9, 0.85, 1.0); cb.inputs["Roughness"].default_value = 0.45
cb.inputs["Coat Weight"].default_value = 0.35; cb.inputs["Coat Roughness"].default_value = 0.15
dead = value_node(cell_m, "dead", 0.0); act_ = value_node(cell_m, "act", 0.0)
tcc = N.new("ShaderNodeTexCoord"); nzc = N.new("ShaderNodeTexNoise"); nzc.inputs["Scale"].default_value = 1.6; nzc.inputs["Detail"].default_value = 2
L.new(tcc.outputs["Object"], nzc.inputs["Vector"])
lob = M_(N, L, "POWER", M_(N, L, "MULTIPLY", M_(N, L, "SUBTRACT", nzc.outputs["Fac"], 0.48), 6.0, clamp=True), 0.7)   # yadro bo'laklari
gr_ = N.new("ShaderNodeTexVoronoi"); gr_.inputs["Scale"].default_value = 9.0; L.new(tcc.outputs["Object"], gr_.inputs["Vector"])
ca0 = N.new("ShaderNodeMix"); ca0.data_type = "RGBA"; L.new(M_(N, L, "MULTIPLY", gr_.outputs["Distance"], 0.6), ca0.inputs["Factor"])
ca0.inputs[6].default_value = (0.88, 0.86, 0.92, 1); ca0.inputs[7].default_value = (0.72, 0.7, 0.82, 1)
ca = N.new("ShaderNodeMix"); ca.data_type = "RGBA"; L.new(M_(N, L, "MULTIPLY", lob, 0.8), ca.inputs["Factor"])
L.new(ca0.outputs[2], ca.inputs[6]); ca.inputs[7].default_value = (0.42, 0.24, 0.62, 1)
cd = N.new("ShaderNodeMix"); cd.data_type = "RGBA"; L.new(dead, cd.inputs["Factor"])
L.new(ca.outputs[2], cd.inputs[6]); cd.inputs[7].default_value = (0.9, 0.72, 0.25, 1)
L.new(cd.outputs[2], cb.inputs["Base Color"])
cb.inputs["Emission Color"].default_value = (0.6, 0.8, 1.0, 1)
L.new(M_(N, L, "MULTIPLY", act_, M_(N, L, "SUBTRACT", 1.0, dead)), cb.inputs["Emission Strength"])
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=1.0); cell_src = bpy.context.object; cell_src.name = "cell_src"
ctex = bpy.data.textures.new("cellN", "CLOUDS"); ctex.noise_scale = 0.55; ctex.noise_depth = 2
cmesh = cell_src.data; cmesh.materials.append(cell_m)
for p in cmesh.polygons: p.use_smooth = True
bpy.data.objects.remove(cell_src, do_unlink=True)
C0, C1 = S["cells"]; A0, A1 = S["attack"]; F0, F1 = S["fail"]; PU0, PU1 = S["pus"]; PS0, PS1 = S["push"]
cells = []
rcl = random.Random(9)
NC = 46
ax = Vector((math.cos(R(-8)), 0, math.sin(R(-8))))            # zirapcha o'qi (Y atrofida 8° burilgan: uchi +X pastda)
for i in range(NC):
    rr = rcl.uniform(0.045, 0.06)
    o = bpy.data.objects.new(f"cell{i}", cmesh); sc.collection.objects.link(o); o.parent = croot
    dm_ = o.modifiers.new("blob", "DISPLACE"); dm_.texture = ctex; dm_.strength = 0.45; dm_.texture_coords = "LOCAL"; dm_.mid_level = 0.55
    # boshlanish: kapillyar ichida
    cap_i = rcl.randrange(2)
    sx = rcl.uniform(-1.4, 1.4)
    start = V(sx, YC + 0.01, CAPZ[cap_i] + 0.05 * math.sin((sx + BX) / (2 * BX) * 15 * 1.7 + cap_i))
    # nishon: zirapcha atrofida (ustida/ostida yoki oldida)
    t_ = rcl.uniform(-0.62, 0.55)
    on = SPC + ax * t_
    side = rcl.choice((1, 1, -1, 0))
    if side == 0: tgt = on + V(0, -0.11 - rr * 0.5, rcl.uniform(-0.04, 0.04))
    else: tgt = on + V(0, -0.03, side * (0.08 + rr * 0.8))
    t_in = rcl.randint(C0 - 4, C0 + 30); t_arr = t_in + rcl.randint(30, 48)
    o.scale = (rr,) * 3
    pts = []
    for k in range(9):
        u = k / 8; uu = ease(u)
        p = start.lerp(tgt, uu) + V(0, -0.02 * math.sin(u * math.pi), 0.06 * math.sin(u * math.pi * 2 + i) * (1 - u))
        pts.append((int(t_in + (t_arr - t_in) * u), p))
    key(o, 1, loc=tuple(start), scale=(rr * 0.3,) * 3)
    key(o, t_in, loc=tuple(start), scale=(rr * 0.3,) * 3)
    for f, p in pts: key(o, f, loc=tuple(p))
    key(o, t_in + 8, scale=(rr,) * 3)
    # hujum: pulsatsiya (tishlash)
    ph = rcl.uniform(0, 6.28)
    for f in range(max(t_arr, A0 - 2), F1 + 1, 3):
        e = 1.0 + 0.16 * math.sin(f * 0.9 + ph)
        if f > F0: e *= 1.0 - 0.25 * min(1.0, (f - F0) / (F1 - F0))           # kuchsizlanadi
        o.scale = (rr * e, rr * (2 - e), rr * e); o.keyframe_insert("scale", frame=f)
    o["tgt"] = tgt
    cells.append(o); C_(o)
val_key(cell_m, "act", 1, 0.0); val_key(cell_m, "act", F_NOW, 0.0); val_key(cell_m, "act", C0 + 10, 0.15)
val_key(cell_m, "act", A1, 0.1); val_key(cell_m, "act", F1, 0.0)
val_key(cell_m, "dead", 1, 0.0); val_key(cell_m, "dead", F0 + 12, 0.0); val_key(cell_m, "dead", F1, 0.85)
ckey(cell_m.node_tree, "LINEAR")
# yiring o'sishi va bosim; zirapchani yuqoriga itarish
key(pus, 1, scale=(0.01, 0.01, 0.01)); key(pus, PU0, scale=(0.15, 0.06, 0.06))
key(pus, PU1, scale=(0.78, 0.07, 0.2), loc=tuple(SPC + V(0, 0.0, -0.03)))
key(pus, PS0 + 8, scale=(0.8, 0.07, 0.22))
key(pus, F_OUT, scale=(0.82, 0.07, 0.2), loc=tuple(SPC + V(0.05, 0.0, 0.1)))
key(pus, PS1, scale=(0.75, 0.07, 0.16), loc=tuple(SPC + V(0.05, 0.0, 0.14)))
bump_key(1, 0.0); bump_key(PU0, 0.05); bump_key(PU1, 0.6); bump_key(PS0, 0.65); bump_key(F_OUT - 2, 1.0); bump_key(PS1, 0.85); bump_key(PS1 + 1, 0.0)
key(SPLC, 1, loc=tuple(SPC), rot=(0, 8, 0)); key(SPLC, PS0 + 6, loc=tuple(SPC), rot=(0, 8, 0))
key(SPLC, F_OUT - 4, loc=tuple(SPC + V(0.0, 0, 0.12)), rot=(0, -6, 0))
key(SPLC, F_OUT + 2, loc=tuple(SPC + V(0.05, 0, 0.22)), rot=(0, -16, 0))
key(SPLC, PS1, loc=tuple(SPC + V(0.08, 0, 0.27)), rot=(0, -19, 0))
# yiring paydo bo'lganda hujayralar ichida "yo'qoladi"
for o in cells:
    key(o, PU0 + 30, scale=tuple(o.scale)); key(o, PU0 + 60, scale=(0.001,) * 3)
for o in (SPLC, pus) + tuple(cells): vis(o, SHALLOW)

# chuqur zirapcha (yog' qatlamida) + qobiq
DPC = V(0.0, YC, 0.22)
SPD = splinter_mesh("deep_spl", 1.4, 0.22, 0.15, seed=8)
SPD.data.materials.append(cwood); SPD.parent = croot; SPD.location = DPC; SPD.rotation_euler = (0, R(-6), 0); C_(SPD)
cap2_m = bpy.data.materials.new("capsule"); cap2_m.use_nodes = True
N = cap2_m.node_tree.nodes; L = cap2_m.node_tree.links; kb2 = N["Principled BSDF"]; out_ = N["Material Output"]
kb2.inputs["Roughness"].default_value = 0.35; kb2.inputs["Coat Weight"].default_value = 0.8; kb2.inputs["Coat Roughness"].default_value = 0.08
kb2.inputs["Subsurface Weight"].default_value = 0.5; kb2.inputs["Subsurface Scale"].default_value = 0.02
tc2 = N.new("ShaderNodeTexCoord"); wv2 = N.new("ShaderNodeTexWave"); wv2.wave_type = "BANDS"; wv2.bands_direction = "Z"
wv2.inputs["Scale"].default_value = 4.0; wv2.inputs["Distortion"].default_value = 5.0; wv2.inputs["Detail"].default_value = 6
L.new(tc2.outputs["Object"], wv2.inputs["Vector"])
cr2 = N.new("ShaderNodeValToRGB"); L.new(wv2.outputs["Fac"], cr2.inputs[0])
cr2.color_ramp.elements[0].color = (0.62, 0.52, 0.5, 1); cr2.color_ramp.elements[1].color = (0.95, 0.9, 0.86, 1)
L.new(cr2.outputs[0], kb2.inputs["Base Color"])
bp2 = N.new("ShaderNodeBump"); bp2.inputs["Strength"].default_value = 0.5; L.new(wv2.outputs["Fac"], bp2.inputs["Height"]); L.new(bp2.outputs[0], kb2.inputs["Normal"])
wrap = value_node(cap2_m, "wrap", -1.2)
sep2 = N.new("ShaderNodeSeparateXYZ"); L.new(tc2.outputs["Object"], sep2.inputs[0])
nz2 = N.new("ShaderNodeTexNoise"); nz2.inputs["Scale"].default_value = 3.0; L.new(tc2.outputs["Object"], nz2.inputs["Vector"])
edge = M_(N, L, "ADD", sep2.outputs[0], M_(N, L, "MULTIPLY", M_(N, L, "SUBTRACT", nz2.outputs["Fac"], 0.5), 0.35))
# ikki uchidan markazga qarab o'raladi: |x| > 1 - wrap
covered = M_(N, L, "GREATER_THAN", M_(N, L, "ABSOLUTE", edge), M_(N, L, "SUBTRACT", 1.0, wrap))
rim = M_(N, L, "MULTIPLY", M_(N, L, "LESS_THAN", M_(N, L, "ABSOLUTE", M_(N, L, "SUBTRACT", M_(N, L, "ABSOLUTE", edge), M_(N, L, "SUBTRACT", 1.0, wrap))), 0.06), 1.0)
kb2.inputs["Emission Color"].default_value = (1.0, 0.75, 0.5, 1)
L.new(M_(N, L, "MULTIPLY", rim, 3.0), kb2.inputs["Emission Strength"])
tr2 = N.new("ShaderNodeBsdfTransparent"); mx2 = N.new("ShaderNodeMixShader")
L.new(M_(N, L, "MULTIPLY", covered, 0.9), mx2.inputs[0]); L.new(tr2.outputs[0], mx2.inputs[1]); L.new(kb2.outputs[0], mx2.inputs[2]); L.new(mx2.outputs[0], out_.inputs[0])
capsule = uvs("capsule", 1.0, tuple(DPC), cap2_m, scale=(0.86, 0.16, 0.17), seg=64, rings=32, parent=croot)
capsule.rotation_euler = (0, R(-6), 0); C_(capsule)
K0, K1 = S["capsule"]
val_key(cap2_m, "wrap", 1, -0.2); val_key(cap2_m, "wrap", K0 + 6, -0.2); val_key(cap2_m, "wrap", K1 - 18, 1.6)
ckey(cap2_m.node_tree, "LINEAR")
# fibroblastlar (qobiqni to'qiydigan hujayralar) — qobiq atrofida
fib_m = mat("fibro", (0.85, 0.6, 0.62), 0.35, sss=0.6, coat=0.5)
fibs = []
for i in range(14):
    a = i / 14 * 2 * math.pi
    p = DPC + V(0.95 * math.cos(a), -0.06, 0.24 * math.sin(a))
    o = uvs(f"fib{i}", 0.035, tuple(p), fib_m, scale=(2.2, 0.8, 0.8), seg=16, rings=8, parent=croot)
    o.rotation_euler = (0, -a + math.pi / 2, 0)
    q = DPC + V(0.82 * math.cos(a), -0.12, 0.19 * math.sin(a))
    key(o, K0, loc=tuple(p)); key(o, K0 + 40 + i * 2, loc=tuple(q)); key(o, K1, loc=tuple(q + V(0, 0.03, 0)))
    fibs.append(C_(o))
for o in (SPD, capsule) + tuple(fibs): vis(o, DEEPR)
vis(capsule, [S["capsule"]])
for o in fibs: vis(o, [S["capsule"]])
for o in cut_objs:
    if o not in (SPLC, pus, SPD, capsule) and o not in cells and o not in fibs: vis(o, CUTR, recursive=False)
val_key(cap_m, "pos", 1, -0.5); val_key(cap_m, "pos", F_NOW - 2, -0.2); val_key(cap_m, "pos", F_NOW + 30, 1.3)
val_key(cap_m, "pos", C0 + 20, -0.2); val_key(cap_m, "pos", C1, 1.3)
val_key(cap_m, "glow", 1, 0.15); val_key(cap_m, "glow", F_NOW - 1, 0.15); val_key(cap_m, "glow", F_NOW, 2.5); val_key(cap_m, "glow", F_NOW + 24, 0.6)
val_key(cap_m, "glow", C1, 0.3)
ckey(cap_m.node_tree, "LINEAR")

# ======================================================================
# 4) KAMERALAR (har kadr — o'z kamerasi, hech qachon bir joyda turmaydi)
# ======================================================================
def W(p): return CUT + p          # kesim mahalliy -> dunyo
H0, H1 = S["hook"]
# 1 ilgak: o't ichidan, 14 mm, tez push-in + biroz ko'tarilish
tH = empty("tH", (0.0, -0.3, 0.75))
c = shot_cam("hook", (0.55, -2.2, 0.1), tH, 14, fstop=2.8, focus=empty("fH", (0.03, -0.45, 0.4)))
path_keys(c, [(H0, V(0.6, -2.3, 0.1)), (H1, V(0.32, -1.35, 0.2))])
path_keys(tH, [(H0, V(0.0, -0.2, 0.95)), (H1, V(0.02, -0.45, 0.45))])
# 2 makro: barmoq yondan, crash zoom kirishda
tG = empty("tG", tuple(MAC + V(0, 0.002, 0.004)))
c = shot_cam("grab", tuple(MAC + V(-0.085, -0.06, 0.03)), tG, 32, fstop=16, focus=tG, clip=0.001)
path_keys(c, [(G0, MAC + V(-0.085, -0.062, 0.034)), (F_IN - 1, MAC + V(-0.07, -0.052, 0.026)), (F_IN + 2, MAC + V(-0.05, -0.036, 0.017)), (G1, MAC + V(-0.047, -0.034, 0.016))])
path_keys(tG, [(G0, MAC + V(0, 0.004, 0.005)), (F_IN, MAC + V(0, 0.002, 0.003)), (G1, MAC + V(0, 0.0015, 0.003))])
lens_keys(c, [(G0, 30), (F_IN - 1, 34), (F_IN + 2, 48), (G1, 50)])
shake(c, F_IN, F_IN + 8, 0.0008, seed=3)
# 3 yuz: yonlama siljish, oldinda qo'l
L0, L1 = S["look"]
FACE = wpos(faceT, (L0 + L1) // 2); IDX = wpos(idxE, (L0 + L1) // 2)
tL = empty("tL", tuple(FACE.lerp(IDX, 0.5)))
c = shot_cam("look", tuple(FACE + V(-0.5, -0.65, -0.05)), tL, 35, fstop=2.2, focus=idxE)
path_keys(c, [(L0, FACE + V(-0.6, -0.68, -0.18)), (L1, FACE + V(-0.3, -0.78, -0.12))])
# kesim kameralari (dunyo = CUT + mahalliy)
def ccam(name, pts, tpts, lens, fstop=None, focus=None, lens_pts=None):
    t = empty("t_" + name, tuple(W(tpts[0][1])))
    c = shot_cam(name, tuple(W(pts[0][1])), t, lens, fstop=fstop, focus=focus or t, clip=0.005)
    path_keys(c, [(f, W(p)) for f, p in pts]); path_keys(t, [(f, W(p)) for f, p in tpts])
    if lens_pts: lens_keys(c, lens_pts)
    return c
AL0, AL1 = S["alarm"]
c = ccam("alarm", [(AL0, V(-1.6, YC - 2.6, 1.9)), (F_NOW, V(-0.9, YC - 1.9, 1.4)), (AL1, V(-0.4, YC - 1.25, 1.0))],
         [(AL0, V(0.0, YC, 0.75)), (AL1, SPC + V(0.1, 0, 0))], 24, fstop=8)
shake(c, F_NOW, F_NOW + 12, 0.04, seed=4)
# 5 hujayralar: aylanma
tC = empty("t_cells", tuple(W(SPC + V(0, 0, -0.05))))
c = shot_cam("cells", tuple(W(V(0, YC - 1.6, 0.8))), tC, 28, fstop=6, focus=tC, clip=0.005)
orbit(c, C0, C1, W(SPC + V(0, 0, 0)) + V(0, 0, 0), 1.75, 1.35, -35, 20, 0.35, 0.15)
# 6 hujum: yaqin, qo'l kamerasi
c = ccam("attack", [(A0, SPC + V(-0.75, -1.05, 0.3)), (A1, SPC + V(-0.4, -0.9, 0.22))],
         [(A0, SPC + V(-0.2, 0, 0)), (A1, SPC + V(0.05, 0, 0))], 35, fstop=3.5)
shake(c, A0, A1, 0.012, seed=6, decay=False)
# 7 yog'och tolalari: makro push-in
c = ccam("fail", [(F0, SPC + V(1.05, -0.75, 0.2)), (F1, SPC + V(0.85, -0.55, 0.1))],
         [(F0, SPC + V(0.55, -0.05, -0.06)), (F1, SPC + V(0.5, -0.05, -0.06))], 40, fstop=4)
# 8 yiring: keng, sekin aylanma
tP = empty("t_pus", tuple(W(SPC + V(0, 0, 0.0))))
c = shot_cam("pus", tuple(W(V(0, YC - 2.2, 1.2))), tP, 26, fstop=8, focus=tP, clip=0.005)
orbit(c, PU0, PU1, W(SPC), 2.3, 1.9, 25, -15, 0.55, 0.35)
# 9 makro barmoq (kunlar o'tadi)
bumpE = empty("bumpE", BUMPC, fing)
BW = wpos(bumpE, (D0 + D1) // 2)
tD = empty("tD", tuple(BW))
c = shot_cam("days", tuple(BW + V(-0.06, -0.055, 0.012)), tD, 50, fstop=16, focus=tD, clip=0.001)
path_keys(c, [(D0, BW + V(-0.065, -0.06, 0.014)), (D1, BW + V(-0.05, -0.045, 0.008))])
# 10 itarish: o'rta plan, "chiqaradi" da crash zoom
c = ccam("push", [(PS0, SPC + V(-0.4, -2.3, 0.9)), (F_OUT - 3, SPC + V(-0.1, -2.0, 0.85)), (F_OUT + 2, SPC + V(0.1, -1.6, 0.75)), (PS1, SPC + V(0.15, -1.55, 0.75))],
         [(PS0, SPC + V(0.05, 0, 0.1)), (F_OUT, SPC + V(0.2, 0, 0.25)), (PS1, SPC + V(0.25, 0, 0.27))], 26, fstop=7,
         lens_pts=[(PS0, 26), (F_OUT - 3, 28), (F_OUT + 2, 42), (PS1, 44)])
shake(c, F_OUT, F_OUT + 10, 0.03, seed=10)
# 11 chuqurga sho'ng'ish
DE0, DE1 = S["deep"]
c = ccam("deep", [(DE0, V(-0.3, YC - 0.9, 1.6)), (F_DEEP, V(-0.2, YC - 1.2, 0.75)), (DE1, V(-0.1, YC - 1.3, 0.35))],
         [(DE0, V(0.0, YC, 1.0)), (F_DEEP, V(0, YC, 0.35)), (DE1, DPC)], 22, fstop=6)
shake(c, F_DEEP, F_DEEP + 10, 0.03, seed=12)
# 12 qobiq: yaqin aylanma, keyin orqaga tortilish
tK = empty("t_cap", tuple(W(DPC)))
c = shot_cam("capsule", tuple(W(DPC + V(0, -1.4, 0.3))), tK, 30, fstop=5, focus=tK, clip=0.005)
orbit(c, K0, K1 - 20, W(DPC), 1.25, 1.45, -30, 15, 0.35, 0.3)
key(c, K1, loc=tuple(W(DPC + V(0.35, -2.4, 0.55))))

for f, n in SHOTS:
    sc.timeline_markers.new(n, frame=f).camera = CAMS[n]
sc.camera = CAMS["hook"]

# ======================================================================
# 5) YORUG'LIK VA FON
# ======================================================================
w = bpy.data.worlds.new("world"); sc.world = w; w.use_nodes = True
N = w.node_tree.nodes; L = w.node_tree.links
out = N["World Output"]; N.remove(N["Background"])
env = N.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(PH + "garden_nook.hdr")
mp = N.new("ShaderNodeMapping"); tc = N.new("ShaderNodeTexCoord"); mp.inputs["Rotation"].default_value = (0, 0, R(160))
L.new(tc.outputs["Generated"], mp.inputs[0]); L.new(mp.outputs[0], env.inputs[0])
bg_env = N.new("ShaderNodeBackground"); L.new(env.outputs[0], bg_env.inputs[0])
bg_col = N.new("ShaderNodeBackground")
a1 = N.new("ShaderNodeAddShader"); L.new(bg_env.outputs[0], a1.inputs[0]); L.new(bg_col.outputs[0], a1.inputs[1]); L.new(a1.outputs[0], out.inputs["Surface"])
WORLD = {"gar": (1.0, (0, 0, 0), 0.0), "mac": (0.8, (0, 0, 0), 0.0), "cut": (0.0, (0.008, 0.012, 0.03), 1.0)}
def world_of(n): return "gar" if n in GARN else "mac" if n in MACN else "cut"
for f, n in SHOTS:
    es, col, cs = WORLD[world_of(n)]
    bg_env.inputs[1].default_value = es; bg_env.inputs[1].keyframe_insert("default_value", frame=f)
    bg_col.inputs[0].default_value = (*col, 1); bg_col.inputs[0].keyframe_insert("default_value", frame=f)
    bg_col.inputs[1].default_value = cs; bg_col.inputs[1].keyframe_insert("default_value", frame=f)
# "days" timelapse: HDRI kuchi kun -> kech -> tun -> tong
for f, e in ((D0, 0.9), (D0 + 18, 0.25), (D0 + 32, 0.04), (D0 + 46, 0.5), (D1, 0.9)):
    bg_env.inputs[1].default_value = e; bg_env.inputs[1].keyframe_insert("default_value", frame=f)
ckey(w.node_tree, "CONSTANT")
for fc in fcurves(w.node_tree):
    for k in fc.keyframe_points:
        if D0 <= k.co.x < D1: k.interpolation = "LINEAR"
# quyosh (hovli)
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sc.collection.objects.link(sun)
sun.rotation_euler = (R(50), 0, R(-35)); sun.data.angle = R(2)
for f, e in lights_for(GAR, 4.0): sun.data.energy = e; sun.data.keyframe_insert("energy", frame=f)
ckey(sun.data)
FT = empty("faceKeyT"); cl_ = FT.constraints.new("COPY_LOCATION"); cl_.target = faceT
area("G_face", (-0.9, -1.6, 1.9), 1.0, (1.0, 0.95, 0.9), lights_for([S["look"]], 30.0), target=FT)
# makro
MT = empty("macT", tuple(MAC))
area("M_key", tuple(MAC + V(-0.08, -0.06, 0.12)), 0.08, (1.0, 0.95, 0.88), lights_for([S["grab"]], 1.6), target=MT)
area("M_rim", tuple(MAC + V(0.06, 0.08, 0.06)), 0.06, (0.75, 0.85, 1.0), lights_for([S["grab"]], 1.0), target=MT)
DT = empty("dayT", tuple(MAC + V(0, 0, 0.02)))
dk = area("D_key", tuple(MAC + V(-0.07, -0.08, 0.09)), 0.07, (1.0, 0.95, 0.88), lights_for([S["days"]], 1.5), target=DT, const=False)
for f, e, col in ((D0, 1.5, (1.0, 0.95, 0.88)), (D0 + 18, 0.9, (1.0, 0.55, 0.3)), (D0 + 32, 0.25, (0.35, 0.45, 1.0)), (D0 + 46, 1.0, (1.0, 0.8, 0.6)), (D1, 1.5, (1.0, 0.95, 0.88))):
    dk.data.energy = e; dk.data.keyframe_insert("energy", frame=f); dk.data.color = col; dk.data.keyframe_insert("color", frame=f)
dk.data.energy = 0; dk.data.keyframe_insert("energy", frame=D0 - 1); dk.data.keyframe_insert("energy", frame=D1 + 1)
for fc in fcurves(dk.data):
    for k in fc.keyframe_points:
        if k.co.x in (D0 - 1, D1, D1 + 1): k.interpolation = "CONSTANT"
area("D_rim", tuple(MAC + V(0.05, 0.05, 0.05)), 0.05, (0.8, 0.88, 1.0), lights_for([S["days"]], 0.6), target=DT)
# kesim
CT = empty("cutT", tuple(W(V(0, YC, 0.6))))
area("C_key", tuple(W(V(1.6, YC - 2.0, 2.6))), 2.0, (1.0, 0.95, 0.9), lights_for(CUTR, 260.0), target=CT)
area("C_fill", tuple(W(V(-2.4, YC - 1.6, 0.6))), 1.6, (1.0, 0.85, 0.75), lights_for(CUTR, 90.0), target=CT)
area("C_rim", tuple(W(V(0.0, 1.2, 2.6))), 2.0, (0.4, 0.6, 1.0), lights_for(CUTR, 220.0), target=CT)
alarm_l = point("C_alarm", tuple(W(SPC + V(0, -0.6, 0.3))), 0.3, (1.0, 0.1, 0.05),
                [(1, 0), (F_NOW, 60.0), (F_NOW + 6, 15.0), (F_NOW + 12, 50.0), (F_NOW + 20, 8.0), (AL1 + 1, 0)], const=False)
point("C_capglow", tuple(W(DPC + V(0, -0.5, 0.2))), 0.3, (1.0, 0.8, 0.55), lights_for([S["capsule"]], 15.0))

r = sc.render
r.engine = "CYCLES"; sc.cycles.device = "CPU"
sc.cycles.samples = int(os.environ.get("SAMPLES", 8)); sc.cycles.use_adaptive_sampling = True
sc.cycles.use_denoising = True; sc.cycles.max_bounces = 6; sc.cycles.transparent_max_bounces = 16; sc.cycles.transmission_bounces = 4
sc.cycles.volume_bounces = 0
sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
r.use_motion_blur = True; r.motion_blur_shutter = 0.5; r.motion_blur_position = "START"
r.resolution_x, r.resolution_y = 1080, 1920; r.resolution_percentage = int(os.environ.get("PCT", 40))
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Punchy"; sc.view_settings.exposure = float(os.environ.get("EXPO", 0.0))
r.image_settings.file_format = "PNG"; r.filepath = OUT
r.use_persistent_data = False
r.use_overwrite = False; r.use_placeholder = True
for o in gar_objs:
    if o is not top: vis(o, GAR)
vis(top, [(1, F_GRAB - 1), S["look"]])
for o in [grass_src] + list(grass_src.children_recursive): o.hide_render = True

if os.environ.get("PROBE"): exec(open(os.environ["PROBE"]).read())
if os.environ.get("SAVE"):
    bpy.ops.wm.save_as_mainfile(filepath=os.environ["SAVE"])
if "--render" in sys.argv:
    fs = os.environ.get("FRAMES")
    if fs:
        for f in map(int, fs.split(",")):
            sc.frame_set(f); r.filepath = f"{OUT}test_{f:04d}.png"; r.use_overwrite = True; bpy.ops.render.render(write_still=True)
    else:
        a, b = map(int, os.environ.get("RANGE", f"1,{END}").split(","))
        sc.frame_start, sc.frame_end = a, b
        bpy.ops.render.render(animation=True)
