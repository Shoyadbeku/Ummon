# Tirnoqdagi oq dog'lar — Zack D. Films uslubida 30.5 s video (732 kadr, 24 fps, 9:16). Kadr rejasi: STORYBOARD.md
# Asos: zack_test/scene3.py + mixchar.py; yordamchilar tishlar/tishlar.py dan, barmoq/teri burish/parts.py dan.
# Assetlar: zack_test/tools/get_tirnoq.sh
# Render: OUT=/tmp/claude-0/frames/ SAMPLES=8 PCT=40 /tmp/claude-0/bvenv/bin/python -I zack_test/tirnoq/tirnoq.py --render
# Sinov:  FRAMES=30,100,230,330,450 PCT=35 OUT=/tmp/claude-0/test/ ... --render
import bpy, math, sys, os, random, bmesh
HERE = os.path.dirname(os.path.abspath(__file__))
ZT = os.path.dirname(HERE)
sys.path.insert(0, ZT); sys.path.insert(0, os.path.join(ZT, "burish"))
from mathutils import Vector, Matrix, Euler
import mixchar as mc

R = math.radians
V = Vector
OUT = os.environ.get("OUT", "/tmp/claude-0/frames/")
PH = os.environ.get("PH_DIR", "/tmp/claude-0/assets/ph/")
random.seed(5)
bpy.ops.wm.read_factory_settings(use_empty=True)
import parts as P
P.VIEWPORT_OFF = True
sc = bpy.context.scene
sc.render.fps = 24
END = 732
sc.frame_start, sc.frame_end = 1, END

# ---------------- kadrlar (ovoz so'zlariga bog'langan) ----------------
SHOTS = [(1, "hook"), (55, "milk"), (119, "look"), (182, "xray"), (277, "slap"), (318, "hit"), (343, "cells"),
         (413, "bubbles"), (505, "grow"), (591, "notice"), (631, "laugh"), (676, "clip")]
S = {}
for i, (f, n) in enumerate(SHOTS):
    S[n] = (f, (SHOTS[i + 1][0] - 1) if i + 1 < len(SHOTS) else END)
def rng(*names): return [S[n] for n in names]
ROOMS = rng("milk", "look", "slap", "notice", "laugh")
MACRO = rng("hook", "xray", "hit", "grow", "clip")
MICRO = rng("cells", "bubbles")
F_ZARBA = 239          # "zarbalarning"
F_SLAP = 317           # "urib" — keng kadrda zarba
F_HIT = 326            # makro kadrda zarba
F_SHIK = 394           # "shikastlanadi"
F_PUF = 471            # "pufakchalari"
F_CUT = 716            # "kesilib"

# ---------------- yordamchilar (tishlar.py dan) ----------------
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

def mat(name, col, rough=0.5, metal=0.0, emit=0.0, alpha=1.0, coat=0.0, trans=0.0, sss=0.0, emit_col=None, sss_scale=None, ior=1.45):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal; b.inputs["Alpha"].default_value = alpha
    b.inputs["Coat Weight"].default_value = coat; b.inputs["Transmission Weight"].default_value = trans
    b.inputs["Subsurface Weight"].default_value = sss; b.inputs["IOR"].default_value = ior
    if sss_scale: b.inputs["Subsurface Scale"].default_value = sss_scale
    if emit:
        b.inputs["Emission Color"].default_value = (*(emit_col or col), 1); b.inputs["Emission Strength"].default_value = emit
    return m

def pbr(name, folder, scale=1.0, tint=None, proj="BOX", coord="Object"):
    m = bpy.data.materials.new(name); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links; b = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale,) * 3
    L.new(tc.outputs[coord], mp.inputs[0])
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
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=[R(a) for a in rot]); o = bpy.context.object
    o.name = name; o.scale = [s / 2 for s in size]; bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(m)
    if bevel:
        bv = o.modifiers.new("bv", "BEVEL"); bv.width = bevel; bv.segments = 3
        for p in o.data.polygons: p.use_smooth = True
    if parent: o.parent = parent
    return o

def cyl(name, r, depth, loc, m, rot=(0, 0, 0), parent=None, verts=32):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=[R(a) for a in rot])
    o = bpy.context.object; o.name = name; o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = True
    if parent: o.parent = parent
    return o

def sphere(name, r, loc, m, scale=(1, 1, 1), sub=3, parent=None):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r, location=loc)
    o = bpy.context.object; o.name = name; o.scale = scale; o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = True
    if parent: o.parent = parent
    return o

def plane(name, size, loc, m, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0)); o = bpy.context.object
    o.name = name; o.scale = (size[0], size[1], 1); bpy.ops.object.transform_apply(scale=True); o.data.materials.append(m)
    o.location = loc; o.rotation_euler = [R(a) for a in rot]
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

CAMS = {}
def camera(name, loc, target, lens, fstop=None, focus=None, clip=0.01):
    d = bpy.data.cameras.new(name); d.lens = lens; d.sensor_fit = "VERTICAL"; d.sensor_height = 24; d.clip_start = clip
    d.clip_end = 200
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

def area(name, loc, size, col, keys, target=None, shape=None, cam_vis=False):
    l = bpy.data.objects.new(name, bpy.data.lights.new(name, "AREA")); sc.collection.objects.link(l)
    l.data.size = size; l.data.color = col; l.location = loc
    if shape: l.data.shape = "RECTANGLE"; l.data.size, l.data.size_y = shape
    for f, e in keys: l.data.energy = e; l.data.keyframe_insert("energy", frame=f)
    interp(l.data, "CONSTANT")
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
def value_node(m, name, v):
    n = m.node_tree.nodes.new("ShaderNodeValue"); n.name = name; n.outputs[0].default_value = v; return n.outputs[0]
val_key = P.mat_value
M_ = P.math_n
def at(name, p, parent=None): return empty(name, tuple(p), parent)

# ======================================================================
# 1) MEHMONXONA (dunyo markazi). Divan old tomoni -Y.
# ======================================================================
room = empty("ROOM")
def RO(o): o.parent = room if o.parent is None else o.parent; return o
floor_m = pbr("floor", "laminate_floor_02", 0.6)
wall_m = pbr("wall", "painted_plaster_wall", 0.6, tint=(0.86, 0.78, 0.68))
X0, X1, Y0, Y1, HZ = -2.6, 2.6, -3.6, 0.75, 2.7
RO(plane("floor", (X1 - X0, Y1 - Y0), ((X0 + X1) / 2, (Y0 + Y1) / 2, 0), floor_m))
RO(box("ceil", (X1 - X0, Y1 - Y0, 0.05), ((X0 + X1) / 2, (Y0 + Y1) / 2, HZ + 0.025), mat("ceil_m", (0.85, 0.85, 0.85), 0.8)))
RO(box("wall_B", (X1 - X0, 0.1, HZ), (0, Y1 + 0.05, HZ / 2), wall_m))
RO(box("wall_F", (X1 - X0, 0.1, HZ), (0, Y0 - 0.05, HZ / 2), wall_m))
RO(box("wall_R", (0.1, Y1 - Y0, HZ), (X1 + 0.05, (Y0 + Y1) / 2, HZ / 2), wall_m))
# chap devor: deraza (yorug'lik manbai)
WY0, WY1, WZ0, WZ1 = -2.2, -0.9, 0.9, 2.2
RO(box("wall_L1", (0.1, WY0 - Y0, HZ), (X0 - 0.05, (Y0 + WY0) / 2, HZ / 2), wall_m))
RO(box("wall_L2", (0.1, Y1 - WY1, HZ), (X0 - 0.05, (WY1 + Y1) / 2, HZ / 2), wall_m))
RO(box("wall_L3", (0.1, WY1 - WY0, WZ0), (X0 - 0.05, (WY0 + WY1) / 2, WZ0 / 2), wall_m))
RO(box("wall_L4", (0.1, WY1 - WY0, HZ - WZ1), (X0 - 0.05, (WY0 + WY1) / 2, (WZ1 + HZ) / 2), wall_m))
sky_m = mat("win_sky", (0.75, 0.88, 1.0), emit=4.0)
RO(plane("win_sky", (WY1 - WY0 + 0.4, WZ1 - WZ0 + 0.4), (X0 - 0.6, (WY0 + WY1) / 2, (WZ0 + WZ1) / 2), sky_m, rot=(90, 0, 90)))
fr_m = mat("win_frame", (0.93, 0.93, 0.9), 0.4)
for nm, sz, off in (("wf_t", (0.12, 1.34, 0.05), (0, 0, 0.65)), ("wf_b", (0.18, 1.34, 0.06), (0.03, 0, -0.65)),
                    ("wf_l", (0.12, 0.05, 1.3), (0, -0.65, 0)), ("wf_r", (0.12, 0.05, 1.3), (0, 0.65, 0)),
                    ("wf_m", (0.08, 0.04, 1.3), (0, 0, 0))):
    RO(box(nm, sz, (X0 - 0.05 + off[0], (WY0 + WY1) / 2 + off[1], (WZ0 + WZ1) / 2 + off[2]), fr_m))
# plintus
skirt_m = mat("skirt", (0.95, 0.95, 0.93), 0.4)
RO(box("skirt_B", (X1 - X0, 0.02, 0.08), (0, Y1 - 0.01, 0.04), skirt_m))
RO(box("skirt_R", (0.02, Y1 - Y0, 0.08), (X1 - 0.01, (Y0 + Y1) / 2, 0.04), skirt_m))

SOFA = V((0.0, 0.33, 0.0))
TABLE = V((0.0, -0.62, 0.0))          # stol markazi (90° burilgan: x ±0.6, y ±0.3), usti z=0.39
TTOP = 0.39
RO(import_gltf(PH + "Sofa_01/Sofa_01.gltf", tuple(SOFA), 0, 1.0))
RO(import_gltf(PH + "modern_coffee_table_01/modern_coffee_table_01.gltf", tuple(TABLE), 90, 1.0))
RO(import_gltf(PH + "potted_plant_01/potted_plant_01.gltf", (1.25, 0.35, 0), 30, 1.1))
RO(import_gltf(PH + "fancy_picture_frame_01/fancy_picture_frame_01.gltf", (0.0, Y1 - 0.02, 1.45), 0, 1.6))
rug = RO(plane("rug", (2.4, 1.7), (0, -0.55, 0.004), mat("rug", (0.55, 0.47, 0.4), 0.95)))
# yon tomonda tokcha + chiroq
side_m = mat("side_wood", (0.32, 0.2, 0.12), 0.45, coat=0.2)
RO(box("sidetable", (0.45, 0.45, 0.55), (-1.15, 0.35, 0.275), side_m, bevel=0.01))
lamp_shade = RO(cyl("lamp_shade", 0.16, 0.22, (-1.15, 0.35, 0.98), mat("shade", (1.0, 0.92, 0.78), 0.8, emit=1.5, emit_col=(1.0, 0.75, 0.45))))
RO(cyl("lamp_stem", 0.012, 0.32, (-1.15, 0.35, 0.71), mat("stem", (0.7, 0.6, 0.4), 0.3, metal=1.0)))
# stol ustida: sut idishi yo'q, vitamin idishi + tabletkalar
vit_m = mat("vit_bottle", (0.9, 0.42, 0.05), 0.25, trans=0.4, coat=0.5)
cap_m = mat("vit_cap", (0.95, 0.95, 0.95), 0.4)
VB = TABLE + V((0.22, -0.08, TTOP))
RO(cyl("vit", 0.028, 0.09, tuple(VB + V((0, 0, 0.045))), vit_m))
RO(cyl("vit_cap", 0.03, 0.022, tuple(VB + V((0, 0, 0.1))), cap_m))
lab_m = mat("vit_label", (0.97, 0.96, 0.92), 0.6)
RO(cyl("vit_lab", 0.0285, 0.05, tuple(VB + V((0, 0, 0.045))), lab_m))
bpy.ops.object.text_add(location=tuple(VB + V((0, -0.0292, 0.045)))); tx = bpy.context.object
tx.data.body = "VITAMIN D"; tx.data.size = 0.011; tx.data.align_x = "CENTER"; tx.data.align_y = "CENTER"; tx.data.extrude = 0.0003
tx.rotation_euler = (R(90), 0, 0); tx.data.materials.append(mat("vit_txt", (0.8, 0.1, 0.05), 0.5)); RO(tx)
pill_m = mat("pill", (0.95, 0.9, 0.7), 0.4, coat=0.3)
for i in range(4):
    RO(sphere(f"pill{i}", 0.008, tuple(VB + V((random.uniform(-0.09, -0.03), random.uniform(-0.05, 0.03), 0.004))), pill_m, scale=(1.6, 1, 0.55), sub=2))
book_m = mat("book", (0.12, 0.22, 0.4), 0.6)
RO(box("book", (0.22, 0.16, 0.03), tuple(TABLE + V((-0.32, 0.05, TTOP + 0.015))), book_m, rot=(0, 0, 12), bevel=0.003))

# ======================================================================
# 2) MEGAN: divanda o'tiradi
# ======================================================================
mroot, meg, mmeshes = mc.load_character("meg", "Megan.fbx"); sc.render.fps = 24
for o in mmeshes:
    for m in o.data.materials:
        if not m or not m.use_nodes: continue
        for n in m.node_tree.nodes:
            if n.type == "BSDF_PRINCIPLED":
                for l in list(n.inputs["Specular IOR Level"].links): m.node_tree.links.remove(l)
                n.inputs["Specular IOR Level"].default_value = 0.35
                if "hair" not in m.name.lower():
                    for l in list(n.inputs["Roughness"].links): m.node_tree.links.remove(l)
                    n.inputs["Roughness"].default_value = 0.45
                n.inputs["Coat Weight"].default_value = 0.0
SEAT = SOFA + V((0.0, -0.28, -0.12))          # idle: Hips (0,-0.03,0.60) -> o'rindiqqa
A_idle = mc.load_action("Sitting_Idle_5.fbx", inplace=False); sc.render.fps = 24
A_drink = mc.load_action("Sitting_Drinking.fbx", inplace=False); sc.render.fps = 24
A_laugh = mc.load_action("Sitting_Laughing.fbx", inplace=False); sc.render.fps = 24
A_dis = mc.load_action("Sitting_Disbelief_2.fbx", inplace=False); sc.render.fps = 24
mc.add_strip(meg, A_idle, 1, repeat=END / 150.0 + 1, src=(1, 190))
MI0, MI1 = S["milk"]
mc.add_strip(meg, A_drink, MI0 - 30, src=(215, 330), speed=1.0, hold=False).blend_in = 0
LA0, LA1 = S["laugh"]
mc.add_strip(meg, A_laugh, LA0 - 3, src=(40, 110), speed=1.0, hold=False).blend_in = 0
NO0, NO1 = S["notice"]
# root: ichish strip'ida qahramon 180° burilgan va (−0.33, −2.79) da o'tiradi
DR_OFF = V((0.33, 2.79, 0.0))
key(mroot, 1, loc=tuple(SEAT), rot=(0, 0, 0))
# hisob: R180 @ (-0.33,-2.79) = (0.33, 2.79) -> o'rindiq markazi SEAT+(0,-0.03): root = SEAT + (0,-0.03) - (0.33, 2.79)
key(mroot, MI0 - 30, loc=tuple(SEAT + V((-0.33, -2.82, 0.09))), rot=(0, 0, 180))
key(mroot, MI1 + 1, loc=tuple(SEAT), rot=(0, 0, 0))
interp(mroot, "CONSTANT")
# --- qo'l IK: tirnoqqa qarash (look/notice) va stolga urish (slap) ---
pb = meg.pose.bones
HT = empty("hand_tgt"); HP = empty("hand_pole"); HY = empty("hand_y"); HZ_ = empty("hand_z")
ik = pb["mixamorig:RightForeArm"].constraints.new("IK"); ik.target = HT; ik.chain_count = 2; ik.use_tail = True
ik.pole_target = HP; ik.pole_angle = R(-90)
dt = pb["mixamorig:RightHand"].constraints.new("DAMPED_TRACK"); dt.target = HY; dt.track_axis = "TRACK_Y"
lt = pb["mixamorig:RightHand"].constraints.new("LOCKED_TRACK"); lt.target = HZ_; lt.track_axis = "TRACK_Z"; lt.lock_axis = "LOCK_Y"
hd = pb["mixamorig:Head"].constraints.new("DAMPED_TRACK"); hd.target = HT; hd.track_axis = "TRACK_Z"
CURL = []
for fn in ("Index", "Middle", "Ring", "Pinky"):
    for j in (1, 2, 3):
        b = pb.get(f"mixamorig:RightHand{fn}{j}")
        if not b: continue
        c = b.constraints.new("TRANSFORM"); c.target = meg; c.subtarget = "mixamorig:RightHand"
        c.map_from = "LOCATION"; c.from_min_x = -1.0; c.from_max_x = 0.0; c.map_to = "ROTATION"; c.to_max_x_rot = R(70); c.owner_space = "LOCAL"
        c.target_space = "LOCAL"; c.mix_mode_rot = "ADD"
        c.map_to_x_from = "X"; c.influence = 0.0; CURL.append(c)
def infl(cons, f, v):
    for c in cons: c.influence = v; c.keyframe_insert("influence", frame=f)
# rentgen yo'q; hamma qo'l constraint'lari sukutda o'chiq
infl([ik, dt, lt, hd] + CURL, 1, 0.0)
SEATW = lambda p: SEAT + V(p)                       # idle pozadagi dunyo nuqtasi (root burilmagan)
HEAD0 = SEATW((0.01, -0.09, 1.13))
LOOK_T = HEAD0 + V((-0.06, -0.33, -0.2))
def look_rig(f0, f1, ramp=8):
    for f in (f0 - ramp, f1):
        HT.location = LOOK_T; HT.keyframe_insert("location", frame=f)
        HY.location = LOOK_T + V((0.05, 0.02, 0.25)); HY.keyframe_insert("location", frame=f)
        HZ_.location = HEAD0 + V((0, 0.2, 0)); HZ_.keyframe_insert("location", frame=f)
        HP.location = SEATW((-0.6, 0.3, 0.6)); HP.keyframe_insert("location", frame=f)
    infl([ik, dt, lt], f0 - ramp, 0.0); infl([ik, dt, lt], f0, 1.0); infl([ik, dt, lt], f1, 1.0); infl([ik, dt, lt], f1 + 1, 0.0)
    infl([hd], f0 - ramp, 0.0); infl([hd], f0, 0.65); infl([hd], f1, 0.65); infl([hd], f1 + 1, 0.0)
    infl(CURL, f0 - ramp, 0.0); infl(CURL, f0, 1.0); infl(CURL, f1, 1.0); infl(CURL, f1 + 1, 0.0)
LO0, LO1 = S["look"]
look_rig(LO0, LO1)
look_rig(NO0, NO1)
# stolga urish: qo'l ko'tariladi (295-308), pastga zarb bilan tushadi (317), yuqoriga sapchiydi
SL0, SL1 = S["slap"]
SLAP_P = TABLE + V((-0.2, 0.22, TTOP + 0.025))
for f in (SL0, SL1): HP.location = SEATW((-0.7, 0.2, 0.4)); HP.keyframe_insert("location", frame=f)
for f, p in ((SL0, SEATW((-0.2, -0.3, 0.62))), (300, SEATW((-0.25, -0.25, 0.95))), (308, SEATW((-0.27, -0.33, 1.02))),
             (F_SLAP, SLAP_P), (F_SLAP + 3, SLAP_P + V((0, 0, 0.012))), (SL1, SLAP_P + V((0, 0, 0.004)))):
    HT.location = p; HT.keyframe_insert("location", frame=f)
    HY.location = p + V((0, -0.25, -0.05)); HY.keyframe_insert("location", frame=f)
    HZ_.location = p + V((0, 0, -0.3)); HZ_.keyframe_insert("location", frame=f)
infl([ik, dt, lt], SL0, 1.0); infl([ik, dt, lt], SL1, 1.0); infl([ik, dt, lt], SL1 + 1, 0.0)
infl([hd], SL0, 0.0); infl([hd], 305, 0.5); infl([hd], SL1, 0.5); infl([hd], SL1 + 1, 0.0)
# zarbda oldinga egilish (qo'shimcha harakat, COMBINE)
IACT = meg.animation_data.action          # constraint influence kalitlari shu harakatda (aktiv, REPLACE)
lean = bpy.data.actions.new("lean")
tr = meg.animation_data.nla_tracks.new(); tr.name = "lean"
meg.animation_data.action = lean
for bn, amt in (("Spine", 12), ("Spine1", 12), ("Spine2", 8)):
    b = pb["mixamorig:" + bn]; b.rotation_mode = "QUATERNION"
    for f, a in ((1, 0), (SL0, 0), (305, -4), (F_SLAP - 1, amt), (SL1, amt * 0.8), (SL1 + 1, 0)):
        b.rotation_quaternion = Euler((R(a), 0, 0)).to_quaternion(); b.keyframe_insert("rotation_quaternion", frame=f)
meg.animation_data.action = IACT
if IACT.slots: meg.animation_data.action_slot = IACT.slots[0]
st = tr.strips.new("lean", 1, lean)
if hasattr(st, "action_slot") and lean.slots: st.action_slot = lean.slots[0]
st.blend_type = "COMBINE"; st.extrapolation = "HOLD"
interp(HT, "LINEAR")
# sut stakani o'ng qo'lda (ichish kadrida)
glass_m = mat("glass", (0.95, 0.97, 1.0), 0.02, trans=1.0, ior=1.5)
milk_m = mat("milk", (0.95, 0.95, 0.93), 0.25, sss=0.6, sss_scale=0.01)
hand_e = empty("hand_e")
co = hand_e.constraints.new("CHILD_OF"); co.target = meg; co.subtarget = "mixamorig:RightHand"
co.use_scale_x = co.use_scale_y = co.use_scale_z = False; co.inverse_matrix = Matrix.Identity(4)
GL_OFF = [float(x) for x in os.environ.get("GLOFF", "0.0,0.075,0.035").split(",")]
gl = empty("glass_e", tuple(GL_OFF), hand_e); gl.rotation_euler = (0, R(90), 0)
g1 = cyl("glass", 0.033, 0.11, (0, 0, 0), glass_m, parent=gl)
sol = g1.modifiers.new("s", "SOLIDIFY"); sol.thickness = 0.003
g2 = cyl("milk", 0.03, 0.07, (0, 0, -0.018), milk_m, parent=gl)
vis(gl, [(MI0, MI1)])
MEG_ON = rng("milk", "look", "slap", "notice", "laugh")
for o in mmeshes: vis(o, MEG_ON, recursive=False)

# ======================================================================
# 3) MAKRO BARMOQ (haqiqiy o'lcham) — kofe stoli ustida, orqa fonda xira xona
# ======================================================================
MAC = TABLE + V((-0.18, 0.12, TTOP))          # stol ustidagi nuqta
fing_root = empty("FING", tuple(MAC))
fing_root.rotation_euler = (0, 0, R(-25))
FR = 0.0085
skin = P.skin_material("fskin", base=(0.78, 0.53, 0.43))
f1 = P.build_finger("finger1", parent=None, r=FR, length=0.07, skin=skin)
f2 = P.build_finger("finger2", parent=None, r=FR * 0.97, length=0.07, skin=skin, seed=0.3)
# build_finger ichidagi oddiy tirnoqni olib tashlaymiz (o'rniga UV li tirnoq)
for o in list(bpy.data.objects):
    if o.name.endswith("_nail"): bpy.data.objects.remove(o, do_unlink=True)
# barmoq pivoti (bo'g'im) — urish uchun
piv1 = empty("piv1", (0, 0.065, 0.0095), fing_root); f1.parent = piv1; f1.location = (0, -0.065, 0)
piv2 = empty("piv2", (0.0185, 0.075, 0.0093), fing_root); f2.parent = piv2; f2.location = (0, -0.065, 0)
piv1.rotation_euler = (R(-4), 0, 0); piv2.rotation_euler = (R(-6), 0, R(4))
bpy.context.view_layer.update()

# --- tirnoq: barmoq yuzasiga ray_cast bilan yotqizilgan parametrik plastinka (UV: u -1..1, v 0 asos .. 1 uchi) ---
NAIL_YB, NAIL_YT, NAIL_W = 0.0135, -0.0026, 0.0058
def surf_z(fo, x, y):
    hit, loc, nor, idx = fo.ray_cast(V((x, y, 0.05)), V((0, 0, -1)))
    return loc.z if hit else None
def nail_patch(fo, name, m, v0, v1, NU=36, NV=40, lift=0.00028, thick=0.00045, yb=NAIL_YB, yt=NAIL_YT, w=NAIL_W):
    verts, uvs = [], []
    Y_STIFF = 0.0035                                  # bundan uchiga qarab tirnoq tekis davom etadi (qattiq plastinka)
    z_st = surf_z(fo, 0.0, Y_STIFF); z_st2 = surf_z(fo, 0.0, Y_STIFF + 0.001)
    slope = (z_st2 - z_st) / 0.001
    def zc(y):                                        # markaz chizig'i balandligi
        if y >= Y_STIFF:
            z = surf_z(fo, 0.0, y); return z if z is not None else z_st
        return z_st - (Y_STIFF - y) * max(slope, 0.12)
    for j in range(NV + 1):
        v = v0 + (v1 - v0) * j / NV
        for i in range(NU + 1):
            u = -1 + 2 * i / NU
            y_end = yt + 0.0024 * u * u
            y = yb + (y_end - yb) * v
            x = u * w * (0.93 + 0.07 * v)
            z = zc(y) - 32.0 * x * x                       # ko'ndalang egrilik
            zs = surf_z(fo, x, y) if y > 0.0008 else None
            if zs is not None and lift > 0: z = max(z, zs + 0.00008)
            verts.append((x, y, z + lift)); uvs.append((u * 0.5 + 0.5, v))
    faces = []
    for j in range(NV):
        for i in range(NU):
            a = j * (NU + 1) + i
            faces.append((a, a + NU + 1, a + NU + 2, a + 1))
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    uvl = me.uv_layers.new(name="UVMap")
    for p in me.polygons:
        for li in p.loop_indices: uvl.data[li].uv = uvs[me.loops[li].vertex_index]
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.parent = fo
    for p in me.polygons: p.use_smooth = True
    if any(n.z < 0 for n in [p.normal for p in me.polygons[:1]]):
        me.flip_normals()
    sl = o.modifiers.new("t", "SOLIDIFY"); sl.thickness = thick; sl.offset = -1.0
    sb = o.modifiers.new("s", "SUBSURF"); sb.levels = 0; sb.render_levels = 1
    o.data.materials.append(m)
    return o

def nail_material(name, spots=4):
    m = bpy.data.materials.new(name); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links; b = N["Principled BSDF"]; out = N["Material Output"]
    uvn = N.new("ShaderNodeUVMap"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(uvn.outputs[0], sep.inputs[0])
    u = M_(N, L, "SUBTRACT", M_(N, L, "MULTIPLY", sep.outputs[0], 2.0), 1.0); v = sep.outputs[1]
    # tirnoq osti (pushti), lunula (asosda oqish yarim oy), erkin qirra (krem, shaffofroq)
    bed = (0.72, 0.4, 0.38); lun = (0.93, 0.80, 0.78); edge = (0.93, 0.87, 0.74)
    lunm = M_(N, L, "LESS_THAN", M_(N, L, "ADD", M_(N, L, "POWER", M_(N, L, "MULTIPLY", u, 0.95), 2.0),
                                     M_(N, L, "POWER", M_(N, L, "DIVIDE", M_(N, L, "SUBTRACT", v, 0.0), 0.2), 2.0)), 1.0)
    c1 = N.new("ShaderNodeMix"); c1.data_type = "RGBA"; c1.inputs[6].default_value = (*bed, 1); c1.inputs[7].default_value = (*lun, 1)
    L.new(M_(N, L, "MULTIPLY", lunm, 0.85), c1.inputs["Factor"])
    # yo'llar (uzunasiga mayda chiziqlar)
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.0; nz.inputs["Detail"].default_value = 4
    cmb = N.new("ShaderNodeCombineXYZ"); L.new(M_(N, L, "MULTIPLY", u, 60.0), cmb.inputs[0]); L.new(M_(N, L, "MULTIPLY", v, 3.0), cmb.inputs[1])
    L.new(cmb.outputs[0], nz.inputs["Vector"])
    # erkin qirra: v > ~0.87 (barmoq uchidan tashqari) — chegara yo'lakchasi qizg'ish
    edgef = N.new("ShaderNodeMapRange"); L.new(v, edgef.inputs["Value"]); edgef.inputs["From Min"].default_value = 0.865
    edgef.inputs["From Max"].default_value = 0.885; edgef.interpolation_type = "SMOOTHSTEP"
    c2 = N.new("ShaderNodeMix"); c2.data_type = "RGBA"; L.new(edgef.outputs[0], c2.inputs["Factor"])
    L.new(c1.outputs[2], c2.inputs[6]); c2.inputs[7].default_value = (*edge, 1)
    # oq dog'lar
    spot_sum = None
    for i in range(spots):
        su = value_node(m, f"s{i}u", 0.0); sv = value_node(m, f"s{i}v", 0.5); sr = value_node(m, f"s{i}r", 0.0)
        du = M_(N, L, "SUBTRACT", u, su); dv = M_(N, L, "MULTIPLY", M_(N, L, "SUBTRACT", v, sv), 3.6)
        n2 = N.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 9.0 + i; n2.inputs["Detail"].default_value = 3
        L.new(uvn.outputs[0], n2.inputs["Vector"])
        d = M_(N, L, "ADD", M_(N, L, "SQRT", M_(N, L, "ADD", M_(N, L, "POWER", du, 2.0), M_(N, L, "POWER", dv, 2.0))),
               M_(N, L, "MULTIPLY", M_(N, L, "SUBTRACT", n2.outputs["Fac"], 0.5), M_(N, L, "MULTIPLY", sr, 0.9)))
        mr = N.new("ShaderNodeMapRange"); L.new(d, mr.inputs["Value"])
        L.new(M_(N, L, "MULTIPLY", sr, 0.45), mr.inputs["From Min"]); L.new(sr, mr.inputs["From Max"])
        mr.inputs["To Min"].default_value = 1.0; mr.inputs["To Max"].default_value = 0.0; mr.interpolation_type = "SMOOTHSTEP"
        mk = M_(N, L, "MULTIPLY", mr.outputs[0], M_(N, L, "GREATER_THAN", sr, 0.001))
        spot_sum = mk if spot_sum is None else M_(N, L, "MAXIMUM", spot_sum, mk)
    c3 = N.new("ShaderNodeMix"); c3.data_type = "RGBA"; L.new(spot_sum, c3.inputs["Factor"])
    L.new(c2.outputs[2], c3.inputs[6]); c3.inputs[7].default_value = (0.98, 0.98, 1.0, 1)
    L.new(c3.outputs[2], b.inputs["Base Color"])
    L.new(M_(N, L, "ADD", 0.16, M_(N, L, "MULTIPLY", spot_sum, 0.3)), b.inputs["Roughness"])
    b.inputs["Coat Weight"].default_value = 1.0; b.inputs["Coat Roughness"].default_value = 0.06
    b.inputs["Subsurface Weight"].default_value = 0.35; b.inputs["Subsurface Scale"].default_value = 0.0006
    L.new(M_(N, L, "MULTIPLY", edgef.outputs[0], 0.25), b.inputs["Transmission Weight"])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.12; bp.inputs["Distance"].default_value = 0.00003
    L.new(nz.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs[0], b.inputs["Normal"])
    return m

def set_spots(m, f, spots, mode="CONSTANT"):
    """spots: [(u, v, r), ...] — qolganlari r=0."""
    for i in range(4):
        u, v, r = spots[i] if i < len(spots) else (0, 0.5, 0)
        val_key(m, f"s{i}u", f, u); val_key(m, f"s{i}v", f, v); val_key(m, f"s{i}r", f, r)

nail1_m = nail_material("nail1"); nail2_m = nail_material("nail2")
V_CUT = 0.94
nail1 = nail_patch(f1, "nail1", nail1_m, 0.0, V_CUT)
nail1t = nail_patch(f1, "nail1_tip", nail1_m, V_CUT, 1.0, NV=6)
nail2 = nail_patch(f2, "nail2", nail2_m, 0.0, 1.0)
# kesilgan uch bo'lagi uchun alohida ota (tushib ketadi)
ZC = sum(v.co.z for v in nail1t.data.vertices) / len(nail1t.data.vertices)
YC = NAIL_YB + (NAIL_YT - NAIL_YB) * V_CUT
tip_e = empty("tip_e", (0, NAIL_YT, 0.007), f1)
bpy.context.view_layer.update()
mw = nail1t.matrix_world.copy(); nail1t.parent = tip_e; nail1t.matrix_world = mw
# kutikula (teri burmasi): asos va yon chetlari bo'ylab naycha
def cuticle(fo, name, w=NAIL_W, yb=NAIL_YB, yt=NAIL_YT):
    pts = []
    for v in [0.55, 0.4, 0.25, 0.12, 0.04]:
        u = -1.04; y = yb + (yt - yb) * v; x = u * w * (0.93 + 0.07 * v); pts.append((x, y, v))
    for i in range(1, 20):
        u = -1 + 2 * i / 20; pts.append((u * w * 0.95, yb - 0.0006 + 0.0012 * u * u, 0.0))
    for v in [0.04, 0.12, 0.25, 0.4, 0.55]:
        u = 1.04; y = yb + (yt - yb) * v; x = u * w * (0.93 + 0.07 * v); pts.append((x, y, v))
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.0007; cu.bevel_resolution = 4
    sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for k, (x, y, v) in enumerate(pts):
        z = surf_z(fo, x, y) or 0.006
        sp.points[k].co = (x, y, z + 0.00005, 1)
        sp.points[k].radius = 1.0 if v < 0.05 else max(0.35, 1.0 - v * 1.2)
    o = bpy.data.objects.new(name, cu); sc.collection.objects.link(o); o.parent = fo
    o.data.materials.append(skin)
    return o
cuticle(f1, "cut1"); cuticle(f2, "cut2")
# --- ichki tuzilma (rentgen): suyak va tirnoq ildizi (matrix) ---
bone_m = mat("bone_x", (0.85, 0.9, 1.0), 0.4, emit=0.15, emit_col=(0.6, 0.8, 1.0), alpha=0.55)
bone = sphere("phalanx", 1.0, (0, 0.016, 0.0005), bone_m, scale=(0.0036, 0.013, 0.0028), sub=4, parent=f1)
bone2 = cyl("phalanx_b", 0.0028, 0.03, (0, 0.046, 0.0005), bone_m, rot=(90, 0, 0), parent=f1)
matrix_m = bpy.data.materials.new("matrix"); matrix_m.use_nodes = True
N = matrix_m.node_tree.nodes; L = matrix_m.node_tree.links; N.remove(N["Principled BSDF"])
redv = value_node(matrix_m, "red", 0.0); glowv = value_node(matrix_m, "glow", 1.5)
mcol = N.new("ShaderNodeMix"); mcol.data_type = "RGBA"; mcol.inputs[6].default_value = (0.05, 0.55, 1.0, 1); mcol.inputs[7].default_value = (1.0, 0.08, 0.03, 1)
L.new(redv, mcol.inputs["Factor"])
em = N.new("ShaderNodeEmission"); L.new(mcol.outputs[2], em.inputs["Color"]); L.new(glowv, em.inputs["Strength"])
L.new(em.outputs[0], N["Material Output"].inputs["Surface"])
_zm = surf_z(f1, 0.0, NAIL_YB) - 0.0012
mtx = sphere("matrix", 1.0, (0, NAIL_YB + 0.0005, _zm), matrix_m, scale=(0.0048, 0.0028, 0.0005), sub=4, parent=f1)
# teri va tirnoq uchun rentgen aralashmasi (xr: 0 oddiy .. 1 to'liq shaffof)
XR_MATS = []
def add_xray(m, col=(0.35, 0.75, 1.0), strength=1.0):
    N = m.node_tree.nodes; L = m.node_tree.links; out = N["Material Output"]
    src = out.inputs["Surface"].links[0].from_socket
    xv = value_node(m, "xr", 0.0)
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.35
    fac = M_(N, L, "POWER", lw.outputs["Facing"], 1.6)
    emn = N.new("ShaderNodeEmission"); emn.inputs["Color"].default_value = (*col, 1)
    L.new(M_(N, L, "ADD", M_(N, L, "MULTIPLY", fac, strength), 0.02), emn.inputs["Strength"])
    trn = N.new("ShaderNodeBsdfTransparent")
    mx = N.new("ShaderNodeMixShader"); L.new(M_(N, L, "ADD", M_(N, L, "MULTIPLY", fac, 0.6), 0.05, clamp=True), mx.inputs[0])
    L.new(trn.outputs[0], mx.inputs[1]); L.new(emn.outputs[0], mx.inputs[2])
    mx2 = N.new("ShaderNodeMixShader"); L.new(xv, mx2.inputs[0]); L.new(src, mx2.inputs[1]); L.new(mx.outputs[0], mx2.inputs[2])
    L.new(mx2.outputs[0], out.inputs["Surface"])
    XR_MATS.append(m)
# terida zarba to'lqini (qizil halqa barmoq bo'ylab yuguradi): wy = to'lqin y holati
def add_wave(m):
    N = m.node_tree.nodes; L = m.node_tree.links; out = N["Material Output"]
    src = out.inputs["Surface"].links[0].from_socket
    wy = value_node(m, "wy", -1.0)
    tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sp.inputs[0])
    band = M_(N, L, "MAXIMUM", M_(N, L, "SUBTRACT", 1.0, M_(N, L, "DIVIDE", M_(N, L, "ABSOLUTE", M_(N, L, "SUBTRACT", sp.outputs[1], wy)), 0.0025)), 0.0)
    emn = N.new("ShaderNodeEmission"); emn.inputs["Color"].default_value = (1.0, 0.12, 0.05, 1); emn.inputs["Strength"].default_value = 6.0
    ad = N.new("ShaderNodeAddShader"); L.new(src, ad.inputs[0])
    mxw = N.new("ShaderNodeMixShader"); L.new(band, mxw.inputs[0])
    L.new(emn.outputs[0], mxw.inputs[2]); L.new(mxw.outputs[0], ad.inputs[1])
    L.new(ad.outputs[0], out.inputs["Surface"])
add_wave(skin)
add_xray(skin)
add_xray(nail1_m, strength=0.8)
def xr_key(f, v):
    for m in XR_MATS: val_key(m, "xr", f, v)
# makro stol yuzasi (yog'och, real masshtab) — kofe stoli ustiga yupqa taxta
board_m = pbr("board", "wood_table_001", 4.0, coord="Object")
board = box("board", (0.42, 0.3, 0.012), tuple(MAC + V((0.03, 0.02, -0.006 + 0.0005))), board_m, rot=(0, 0, -25), bevel=0.002)
# nuqta: barmoq tagining eng past z ni taxtaga tekkizamiz
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
def lowest(o):
    ev = o.evaluated_get(dg); me = ev.to_mesh(); z = min((ev.matrix_world @ v.co).z for v in me.vertices); ev.to_mesh_clear(); return z
dz = lowest(f1) - (MAC.z + 0.0005)
fing_root.location.z -= dz
bpy.context.view_layer.update()
dz2 = lowest(f2) - (MAC.z + 0.0005)
piv2.location.z -= dz2
vis(fing_root, MACRO)
# --- tirnoq olgich (kesish kadri) ---
steel = mat("steel", (0.85, 0.86, 0.88), 0.18, metal=1.0)
CLY = YC - 0.0157 - 0.0195 + 0.002
clip_e = empty("clipper", (0, CLY, ZC), f1)
def jaw(name, up):
    j = empty(name + "_piv", (0, -0.002, 0), clip_e)
    bpy.ops.mesh.primitive_cube_add(location=(0, 0, 0)); o = bpy.context.object; o.name = name
    o.scale = (0.0085, 0.014, 0.0009); bpy.ops.object.transform_apply(scale=True)
    for v in o.data.vertices:                         # old qirrasi yoy shaklida
        if v.co.y > 0: v.co.y += 0.0026 * (v.co.x / 0.0085) ** 2
    bv = o.modifiers.new("bv", "BEVEL"); bv.width = 0.0005; bv.segments = 3
    o.data.materials.append(steel); o.parent = j; o.location = (0, 0.0195, 0.0011 * up)
    for p in o.data.polygons: p.use_smooth = True
    return j
jaw_u = jaw("jaw_u", 1); jaw_l = jaw("jaw_l", -1)
lever = box("lever", (0.012, 0.055, 0.0012), (0, -0.012, 0.0045), steel, rot=(-6, 0, 0), parent=clip_e, bevel=0.0004)
pin = cyl("pin", 0.0016, 0.012, (0, 0.012, 0.002), steel, parent=clip_e)
CL0, CL1 = S["clip"]
for f, ang in ((CL0, 9), (F_CUT - 4, 8), (F_CUT, 0.3), (F_CUT + 6, 0.3), (CL1, 5)):
    key(jaw_u, f, rot=(ang, 0, 0)); key(jaw_l, f, rot=(-ang, 0, 0))
key(clip_e, CL0, loc=(0, CLY - 0.012, ZC)); key(clip_e, F_CUT - 6, loc=(0, CLY, ZC))
key(clip_e, CL1, loc=(0, CLY, ZC))
vis(clip_e, [(CL0, CL1)])
# uch bo'lagi tushadi
key(tip_e, 1, loc=(0, NAIL_YT, 0.007), rot=(0, 0, 0))
key(tip_e, F_CUT + 1, loc=(0, NAIL_YT, 0.007), rot=(0, 0, 0))
key(tip_e, F_CUT + 5, loc=(0.0005, NAIL_YT - 0.003, 0.004), rot=(-35, 10, 15))
key(tip_e, F_CUT + 10, loc=(0.001, NAIL_YT - 0.008, -0.0125), rot=(-85, 20, 40))
key(tip_e, CL1, loc=(0.0012, NAIL_YT - 0.0095, -0.0128), rot=(-92, 22, 44))
# --- barmoq urishi (hit kadri): ko'tarilgan barmoq stolga zarb bilan tushadi ---
HI0, HI1 = S["hit"]
for f, a in ((1, -4), (HI0, -4), (HI0 + 1, -24), (F_HIT - 1, -2), (F_HIT, -4), (F_HIT + 2, -6.5), (F_HIT + 5, -4), (HI1, -4)):
    key(piv1, f, rot=(a, 0, 0))
for f, a in ((1, -6), (HI0, -6), (HI0 + 1, -22), (F_HIT - 1, -4), (F_HIT, -6), (F_HIT + 2, -8), (F_HIT + 5, -6), (HI1, -6)):
    key(piv2, f, rot=(a, 0, R(4) * 180 / math.pi))
for fc in fcurves(piv1) + fcurves(piv2):
    for k in fc.keyframe_points: k.interpolation = "LINEAR"
for fc in fcurves(piv1) + fcurves(piv2):
    for k in fc.keyframe_points:
        if k.co.x in (HI0 + 1, F_HIT - 1): k.interpolation = "CUBIC"
# to'lqin: uchidan (y=0) ildizgacha (y=0.03), keyin matrix qizaradi
val_key(skin, "wy", 1, -1.0); val_key(skin, "wy", F_HIT, -0.002); val_key(skin, "wy", F_HIT + 9, 0.032); val_key(skin, "wy", F_HIT + 10, -1.0)
interp(skin.node_tree, "LINEAR")
# rentgen / matrix kalitlari
XR0, XR1 = S["xray"]
xr_key(1, 0.0); xr_key(XR0, 0.0); xr_key(XR0 + 14, 1.0); xr_key(XR1, 1.0); xr_key(XR1 + 1, 0.0)
xr_key(F_HIT + 4, 0.0); xr_key(F_HIT + 9, 0.7); xr_key(HI1, 0.7); xr_key(HI1 + 1, 0.0)
val_key(matrix_m, "red", 1, 0.0); val_key(matrix_m, "red", F_ZARBA, 0.0); val_key(matrix_m, "red", F_ZARBA + 4, 1.0)
val_key(matrix_m, "red", XR1, 1.0); val_key(matrix_m, "red", HI0, 1.0)
val_key(matrix_m, "glow", 1, 1.5); val_key(matrix_m, "glow", F_ZARBA, 1.5); val_key(matrix_m, "glow", F_ZARBA + 3, 5.0)
val_key(matrix_m, "glow", F_ZARBA + 14, 2.2); val_key(matrix_m, "glow", F_HIT + 7, 1.0); val_key(matrix_m, "glow", F_HIT + 10, 5.0)
val_key(matrix_m, "glow", HI1, 2.5)
INSIDE = [(XR0, XR1), (F_HIT + 5, HI1)]
for o in (bone, bone2, mtx): vis(o, INSIDE, recursive=False)
# dog'lar: ilgak (4 ta), urishdan oldin yo'q, o'sish (biri ildizdan chiqadi), kesishda uchida
GR0, GR1 = S["grow"]
HOOK_SPOTS = [(0.32, 0.4, 0.26), (-0.4, 0.62, 0.2), (0.05, 0.74, 0.18), (-0.15, 0.25, 0.17)]
set_spots(nail1_m, 1, HOOK_SPOTS)
set_spots(nail1_m, XR0, [])
set_spots(nail1_m, GR0, [(0.1, -0.2, 0.28)], "LINEAR")
set_spots(nail1_m, GR1, [(0.1, 0.55, 0.28)])
set_spots(nail1_m, GR1 + 1, [])
set_spots(nail1_m, CL0, [(0.05, 0.965, 0.3)])
interp(nail1_m.node_tree, "CONSTANT")
for fc in fcurves(nail1_m.node_tree):
    for k in fc.keyframe_points:
        if k.co.x == GR0: k.interpolation = "LINEAR"
set_spots(nail2_m, 1, [(-0.2, 0.5, 0.2)])
set_spots(nail2_m, XR0, [])
interp(nail2_m.node_tree, "CONSTANT")
vis(board, MACRO, recursive=False)

# ======================================================================
# 4) MIKRO DUNYO: tirnoq ildizidagi hujayralar va havo pufakchalari (alohida joy)
# ======================================================================
MIC = V((30.0, 0.0, 0.0))
micro = empty("MICRO", tuple(MIC)); bpy.context.view_layer.update()
cell_m = bpy.data.materials.new("cell"); cell_m.use_nodes = True
N = cell_m.node_tree.nodes; L = cell_m.node_tree.links; b = N["Principled BSDF"]
wr = value_node(cell_m, "wave_r", -1.0)
oi = N.new("ShaderNodeObjectInfo")
dist = M_(N, L, "DISTANCE", oi.outputs["Location"], tuple(MIC + V((0.0, -0.9, 0.0))), vec=True)
ring = M_(N, L, "MAXIMUM", M_(N, L, "SUBTRACT", 1.0, M_(N, L, "DIVIDE", M_(N, L, "ABSOLUTE", M_(N, L, "SUBTRACT", dist, wr)), 0.15)), 0.0)
dmg = M_(N, L, "MULTIPLY", M_(N, L, "LESS_THAN", dist, M_(N, L, "MINIMUM", wr, 1.1)), M_(N, L, "GREATER_THAN", oi.outputs["Random"], 0.8))
ccol = N.new("ShaderNodeMix"); ccol.data_type = "RGBA"; ccol.inputs[6].default_value = (0.8, 0.62, 0.56, 1); ccol.inputs[7].default_value = (0.32, 0.04, 0.05, 1)
L.new(dmg, ccol.inputs["Factor"])
nzc = N.new("ShaderNodeTexNoise"); nzc.inputs["Scale"].default_value = 18.0
cvar = N.new("ShaderNodeMix"); cvar.data_type = "RGBA"; cvar.blend_type = "MULTIPLY"; cvar.inputs["Factor"].default_value = 0.35
L.new(ccol.outputs[2], cvar.inputs[6]); L.new(nzc.outputs["Color"], cvar.inputs[7])
L.new(cvar.outputs[2], b.inputs["Base Color"])
b.inputs["Subsurface Weight"].default_value = 0.8; b.inputs["Subsurface Scale"].default_value = 0.05
b.inputs["Roughness"].default_value = 0.5; b.inputs["Coat Weight"].default_value = 0.1
b.inputs["Emission Color"].default_value = (1.0, 0.15, 0.05, 1)
L.new(M_(N, L, "ADD", M_(N, L, "MULTIPLY", ring, 2.0), M_(N, L, "MULTIPLY", dmg, 0.3)), b.inputs["Emission Strength"])
nuc_m = mat("nucleus", (0.35, 0.12, 0.25), 0.4, sss=0.4)
CE0, CE1 = S["cells"]; BU0, BU1 = S["bubbles"]
cells = []
rnd = random.Random(11)
CELL_TEX = bpy.data.textures.new("cellnz", "CLOUDS"); CELL_TEX.noise_scale = 0.08
# tirnoq ildizi: egilgan qatlam (3 qavat hujayra), ustida yassilangan keratin plastinkalar
for layer in range(3):
    for ix in range(-7, 8):
        for iy in range(-6, 9):
            x = ix * 0.21 + rnd.uniform(-0.03, 0.03) + (0.1 if layer % 2 else 0)
            y = iy * 0.21 + rnd.uniform(-0.03, 0.03)
            z = -layer * 0.17 + 0.012 * (x * x) * 0 + rnd.uniform(-0.02, 0.02)
            if x * x / 2.4 + (y - 0.4) ** 2 / 3.2 > 1.0: continue
            r = rnd.uniform(0.1, 0.12)
            c = sphere(f"cell_{layer}_{ix}_{iy}", r, tuple(MIC + V((x, y, z))), cell_m, scale=(1, 1, 0.8), sub=3)
            dsp = c.modifiers.new("d", "DISPLACE"); dsp.texture = CELL_TEX; dsp.strength = 0.025; dsp.texture_coords = "GLOBAL"
            c.parent = micro; c.matrix_parent_inverse = micro.matrix_world.inverted()
            cells.append(c)
            if layer == 0 and rnd.random() < 0.5:
                n_ = sphere(c.name + "_n", r * 0.38, tuple(MIC + V((x, y, z + r * 0.45))), nuc_m, sub=2)
                n_.parent = c; n_.matrix_parent_inverse = c.matrix_world.inverted()
# zarba to'lqini: hujayralar to'lqin o'tganda siqiladi va titraydi
HIT_C = MIC + V((0.0, -0.9, 0.0))
F_W0 = CE0 + 6; WSPEED = 0.06            # birlik / kadr
val_key(cell_m, "wave_r", 1, -1.0); val_key(cell_m, "wave_r", F_W0, 0.0); val_key(cell_m, "wave_r", F_W0 + 50, 3.0)
interp(cell_m.node_tree, "LINEAR")
for c in cells:
    d = (c.matrix_world.translation - HIT_C).length
    fh = int(F_W0 + d / WSPEED)
    s0 = c.scale.copy()
    key(c, CE0, scale=tuple(s0)); key(c, fh - 1, scale=tuple(s0))
    sq = 0.62 if rnd.random() < 0.45 else 0.85
    key(c, fh + 1, scale=(s0.x * 1.12, s0.y * 1.12, s0.z * sq)); key(c, fh + 5, scale=(s0.x * 1.03, s0.y * 1.03, s0.z * (sq + 0.1)))
    key(c, fh + 10, scale=tuple(s0 * (0.95 if sq < 0.7 else 1.0)))
vis(micro, [(CE0, CE1)])
# keratin plastinkalar + havo pufakchalari (bubbles kadri)
plates = empty("PLATES", tuple(MIC + V((0, 8.0, 0)))); bpy.context.view_layer.update()
ker_m = mat("keratin", (0.95, 0.72, 0.55), 0.35, sss=0.8, sss_scale=0.1, coat=0.3)
bub_m = bpy.data.materials.new("airbub"); bub_m.use_nodes = True
N = bub_m.node_tree.nodes; L = bub_m.node_tree.links; b = N["Principled BSDF"]
b.inputs["Base Color"].default_value = (0.97, 0.98, 1.0, 1); b.inputs["Roughness"].default_value = 0.05
b.inputs["Coat Weight"].default_value = 1.0; b.inputs["Transmission Weight"].default_value = 0.6; b.inputs["IOR"].default_value = 1.0 / 1.5
lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.3
b.inputs["Emission Color"].default_value = (0.85, 0.92, 1.0, 1)
L.new(M_(N, L, "ADD", M_(N, L, "MULTIPLY", lw.outputs["Facing"], 4.0), 0.6), b.inputs["Emission Strength"])
rnd = random.Random(21)
bubbles = []
for k in range(5):                         # 5 qavat
    for ix in range(-4, 5):
        for iy in range(-3, 12):
            x = ix * 0.36 + (0.18 if (iy + k) % 2 else 0) + rnd.uniform(-0.02, 0.02)
            y = iy * 0.5 + rnd.uniform(-0.03, 0.03)
            z = k * 0.17
            p_ = box(f"plate_{k}_{ix}_{iy}", (0.34, 0.48, 0.06), tuple(MIC + V((0, 8.0, 0)) + V((x, y, z))), ker_m,
                     rot=(rnd.uniform(-2, 2), rnd.uniform(-2, 2), rnd.uniform(-4, 4)), bevel=0.025)
            p_.parent = plates; p_.matrix_parent_inverse = plates.matrix_world.inverted()
    if k < 4:
        for q in range(60):
            x = rnd.uniform(-0.6, 1.65); y = rnd.uniform(-1.6, 5.5); r = rnd.uniform(0.03, 0.06) if rnd.random() < 0.8 else rnd.uniform(0.065, 0.085)
            # zarba ta'sir qilgan qism (y < 2.2) da pufakchalar ko'p, qolganida kam
            if y > 2.2 and rnd.random() < 0.8: continue
            bb = sphere(f"bub_{k}_{q}", r, tuple(MIC + V((0, 8.0, 0)) + V((x, y, k * 0.17 + 0.085))), bub_m, scale=(1.2, 1.0, 0.75), sub=3)
            bb.parent = plates; bb.matrix_parent_inverse = plates.matrix_world.inverted(); bubbles.append(bb)
# plastinkalar sekin oldinga suriladi (tirnoq o'sishi)
key(plates, BU0, loc=tuple(MIC + V((0, 8.0, 0)))); key(plates, BU1, loc=tuple(MIC + V((0, 8.6, 0))))
interp(plates, "LINEAR")
# pufakchalar paydo bo'ladi (kattalashadi): "pufakchalari" so'zida
for i, bb in enumerate(bubbles):
    s0 = bb.scale.copy(); f0 = F_PUF - 18 + (i % 23)
    key(bb, BU0, scale=tuple(s0 * 0.01)); key(bb, f0, scale=tuple(s0 * 0.01)); key(bb, f0 + 8, scale=tuple(s0 * 1.1)); key(bb, f0 + 12, scale=tuple(s0))
vis(plates, [(BU0, BU1)])

# ======================================================================
# 5) KAMERALAR
# ======================================================================
def finger_pt(o, p):
    bpy.context.view_layer.update(); return o.matrix_world @ V(p)
sc.frame_set(1)
NAILC = finger_pt(f1, (0, 0.011, 0.0072))
HO0, HO1 = S["hook"]
# 1 ILGAK: makro tirnoq, tez push-in + yoy
nT_o = empty("nailT_o", (0, 0.011, 0.0072), f1)
c = shot_cam("hook", (0, 0, 0), nT_o, 60, 9.0, focus=nT_o, clip=0.001)
fw = fing_root.matrix_world.to_3x3()
def FW(x, y, z): return NAILC + fw @ V((x, y, z))
path_keys(c, [(HO0, FW(0.11, -0.17, 0.07)), (HO0 + 14, FW(0.05, -0.075, 0.035)), (HO1, FW(0.026, -0.04, 0.022))])
lens_keys(c, [(HO0, 40), (HO1, 70)])
# 2 sut: past burchak, keng
SEATF = SEAT + V((0, -0.03, 0.6))
c = shot_cam("milk", (0, 0, 0), at("milkT", SEATF + V((0, -0.05, 0.38))), 16, 2.8, focus=at("milkF", SEATF + V((0.0, -0.2, 0.45))))
path_keys(c, [(MI0, SEATF + V((1.15, -0.8, -0.08))), (MI1, SEATF + V((0.95, -0.68, -0.12)))])
# 3 qarash: yuzga yaqin, DOF, yoy
faceT = at("faceT", HEAD0 + V((0, -0.06, 0.04)))
c = shot_cam("look", (0, 0, 0), at("lookT", HEAD0 + V((-0.04, -0.14, 0.0))), 50, 2.0, focus=faceT)
path_keys(c, [(LO0, HEAD0 + V((0.45, -0.75, -0.02))), (LO1, HEAD0 + V((0.12, -0.62, -0.05)))])
lens_keys(c, [(LO0, 36), (LO1, 44)])
# 4 rentgen barmoq: orbit, "zarbalar" da crash zoom
c = shot_cam("xray", (0, 0, 0), at("xrT_o", (0, 0.018, 0.004), f1), 50, 11.0, clip=0.001)
MTXC = finger_pt(f1, (0, 0.022, 0.005))
for f in range(XR0, XR1 + 1, 2):
    t = ease((f - XR0) / (XR1 - XR0)); a = R(-60 + 110 * t); rr = 0.12 - 0.03 * t
    p = MTXC + fw @ V((rr * math.sin(a), -rr * math.cos(a) * 0.6, 0.05 + 0.03 * t))
    key(c, f, loc=tuple(p))
lens_keys(c, [(XR0, 45), (F_ZARBA - 1, 52), (F_ZARBA + 3, 95), (XR1, 100)])
shake(c, F_ZARBA, F_ZARBA + 10, 0.002, 3)
# 5a stolga urish: keng, past burchak, zarbda silkinish
c = shot_cam("slap", (0, 0, 0), at("slapT", SEAT + V((-0.1, -0.45, 0.62))), 18, 4.0, focus=at("slapF", SLAP_P))
path_keys(c, [(SL0, SEAT + V((-1.25, -1.05, 0.8))), (SL1, SEAT + V((-1.0, -1.0, 0.72)))])
shake(c, F_SLAP, F_SLAP + 12, 0.03, 5)
# 5b makro zarba
c = shot_cam("hit", (0, 0, 0), at("hitT_o", (0, 0.012, 0.0), f1), 45, 13.0, clip=0.001)
path_keys(c, [(HI0, FW(0.09, -0.05, 0.03)), (HI1, FW(0.075, -0.035, 0.026))])
shake(c, F_HIT, F_HIT + 10, 0.003, 6)
# 6 hujayralar: dolly ichkariga
c = shot_cam("cells", (0, 0, 0), at("cellT", MIC + V((0, 0.0, -0.1))), 28, 4.0, focus=at("cellF", MIC + V((0, -0.3, 0.05))))
path_keys(c, [(CE0, MIC + V((1.8, -2.9, 1.6))), (CE1, MIC + V((0.8, -1.7, 0.7)))])
shake(c, F_W0, F_W0 + 14, 0.04, 7)
shake(c, F_SHIK, F_SHIK + 8, 0.02, 17)
# 7 pufakchalar: past, plastinkalar bo'ylab
PL = MIC + V((0, 8.0, 0))
c = shot_cam("bubbles", (0, 0, 0), at("bubT", PL + V((1.2, 0.6, 0.26))), 30, 3.2, focus=at("bubF", PL + V((1.55, 0.3, 0.26))))
path_keys(c, [(BU0, PL + V((2.9, -1.0, 0.75))), (BU1, PL + V((2.35, -0.2, 0.45)))])
# 8a timelapse: tepa-yondan sekin push
c = shot_cam("grow", (0, 0, 0), at("growT_o", (0, 0.009, 0.007), f1), 70, 13.0, clip=0.001)
path_keys(c, [(GR0, FW(-0.06, -0.1, 0.11)), (GR1, FW(-0.035, -0.06, 0.07))])
# 8b hayron: yuzga push-in
c = shot_cam("notice", (0, 0, 0), at("noticeT", HEAD0 + V((-0.02, -0.12, -0.04))), 40, 2.0, focus=faceT)
path_keys(c, [(NO0, HEAD0 + V((-0.35, -0.7, 0.05))), (NO1, HEAD0 + V((-0.18, -0.48, 0.02)))])
lens_keys(c, [(NO0, 40), (NO0 + 6, 40), (NO0 + 10, 60), (NO1, 62)])
# 9 kulgi: past burchak, yoy
c = shot_cam("laugh", (0, 0, 0), at("laughT", SEATF + V((0, -0.1, 0.35))), 22, 2.8, focus=faceT)
path_keys(c, [(LA0, SEATF + V((1.05, -0.6, 0.0))), (LA1, SEATF + V((0.8, -0.85, -0.05)))])
# 10 kesish: yaqin, kesishda silkinish
c = shot_cam("clip", (0, 0, 0), at("clipT_o", (0, -0.002, 0.006), f1), 50, 13.0, clip=0.001)
path_keys(c, [(CL0, FW(0.07, -0.075, 0.038)), (CL1, FW(0.055, -0.058, 0.03))])
shake(c, F_CUT, F_CUT + 8, 0.0015, 9)
for n, cam in CAMS.items():
    for fc in fcurves(cam) + fcurves(cam.data):
        for k in fc.keyframe_points:
            if k.interpolation == "BEZIER": k.interpolation = "LINEAR"
for f, n in SHOTS:
    sc.timeline_markers.new(n, frame=f).camera = CAMS[n]
sc.camera = CAMS["hook"]
if os.environ.get("DBGCAM"):
    for m_ in list(sc.timeline_markers): sc.timeline_markers.remove(m_)
    sc.camera = camera("dbg", tuple(SEAT + V((-1.3, -1.9, 1.0))), at("dbgT", SEAT + V((0, -0.35, 0.6))), 24)

# ======================================================================
# 6) YORUG'LIK
# ======================================================================
w = bpy.data.worlds.new("world"); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes["Background"]
for f, n in SHOTS:
    col, stv = {"cells": ((0.02, 0.005, 0.01), 1.0), "bubbles": ((0.01, 0.015, 0.03), 1.0), "xray": ((0.0, 0.01, 0.02), 1.0)}.get(n, ((0.6, 0.65, 0.75), 0.25))
    bg.inputs[0].default_value = (*col, 1); bg.inputs[1].default_value = stv
    bg.inputs[0].keyframe_insert("default_value", frame=f); bg.inputs[1].keyframe_insert("default_value", frame=f)
interp(w.node_tree, "CONSTANT")
ROOMLIT = rng("hook", "milk", "look", "slap", "hit", "grow", "notice", "laugh", "clip")
area("win_key", (X0 + 0.3, (WY0 + WY1) / 2, 1.6), 1.6, (0.85, 0.92, 1.0), lights_for(ROOMLIT, 260.0), target=at("wkT", SEAT + V((0, -0.3, 0.6))))
area("ceil_fill", (0.0, -1.2, HZ - 0.1), 2.5, (1.0, 0.9, 0.78), lights_for(ROOMLIT, 160.0), target=at("cfT", (0, -0.8, 0)))
point("lamp_bulb", (-1.15, 0.35, 0.98), 0.08, (1.0, 0.72, 0.42), lights_for(ROOMLIT, 25.0))
area("face_key", tuple(HEAD0 + V((-0.6, -0.8, 0.35))), 0.6, (1.0, 0.93, 0.85), lights_for(rng("look", "notice", "laugh", "milk"), 30.0), target=faceT)
area("rim", tuple(HEAD0 + V((0.7, 0.5, 0.5))), 0.5, (0.9, 0.95, 1.0), lights_for(rng("look", "notice", "laugh", "milk", "slap"), 25.0), target=faceT)
# makro: yumshoq yorug'lik + tirnoqda yaltiroq aks
MACL = rng("hook", "hit", "grow", "clip")
area("mac_key", tuple(NAILC + V((-0.12, -0.1, 0.18))), 0.12, (1.0, 0.95, 0.88), lights_for(MACL, 0.7), target=at("mkT", NAILC))
area("mac_rim", tuple(NAILC + V((0.1, 0.12, 0.08))), 0.08, (0.85, 0.92, 1.0), lights_for(MACL, 0.4), target=at("mrT", NAILC))
# timelapse: kun/tun almashinuvi (tez miltillash)
tl = area("mac_tl", tuple(NAILC + V((0.05, -0.15, 0.12))), 0.15, (1.0, 0.85, 0.6), [(1, 0)], target=at("tlT", NAILC))
for f in range(GR0, GR1 + 1, 6):
    tl.data.energy = 1.2; tl.data.keyframe_insert("energy", frame=f); tl.data.energy = 0.05; tl.data.keyframe_insert("energy", frame=f + 3)
tl.data.energy = 0; tl.data.keyframe_insert("energy", frame=GR1 + 1)
interp(tl.data, "LINEAR")
# rentgen
area("xr_rim", tuple(NAILC + V((-0.08, 0.1, 0.1))), 0.1, (0.3, 0.6, 1.0), lights_for(rng("xray"), 0.3), target=at("xrT2", NAILC))
# mikro
area("mic_key", tuple(MIC + V((-2.0, -2.5, 3.0))), 2.5, (1.0, 0.9, 0.85), lights_for(rng("cells"), 300.0), target=micro)
area("mic_rim", tuple(MIC + V((2.5, 3.0, 2.0))), 2.0, (0.4, 0.6, 1.0), lights_for(rng("cells"), 400.0), target=micro)
area("pl_key", tuple(PL + V((3.0, -1.5, 2.0))), 2.0, (1.0, 0.95, 0.9), lights_for(rng("bubbles"), 350.0), target=at("plT", PL + V((0, 1, 0.3))))
area("pl_rim", tuple(PL + V((1.5, 4.0, 1.2))), 2.0, (0.5, 0.75, 1.0), lights_for(rng("bubbles"), 450.0), target=at("plT2", PL + V((0, 1, 0.3))))

# ======================================================================
# 7) RENDER
# ======================================================================
r = sc.render
r.engine = "CYCLES"; sc.cycles.device = "CPU"
sc.cycles.samples = int(os.environ.get("SAMPLES", 8)); sc.cycles.use_adaptive_sampling = True
sc.cycles.use_denoising = True; sc.cycles.max_bounces = 6; sc.cycles.transparent_max_bounces = 24; sc.cycles.transmission_bounces = 6
sc.cycles.volume_bounces = 0
sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
r.use_motion_blur = True; r.motion_blur_shutter = 0.5; r.motion_blur_position = "START"
r.resolution_x, r.resolution_y = 1080, 1920; r.resolution_percentage = int(os.environ.get("PCT", 40))
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Punchy"; sc.view_settings.exposure = float(os.environ.get("EXPO", 0.0))
r.image_settings.file_format = "PNG"; r.filepath = OUT
r.use_persistent_data = False
r.use_overwrite = False; r.use_placeholder = True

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
