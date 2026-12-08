# Ko'z qatig'i (ertalabki sariq qobiq) — Zack D. Films uslubida 27.9 s video (669 kadr, 24 fps, 9:16).
# Asos: zack_test/scene3.py + mixchar.py; yotoqxona va Megan (yopiq ko'zlar) solak/solak.py dan,
# makro ko'z (qovoq, kipriklar, shape key) yelim/eye.py dan. Kadr rejasi: STORYBOARD.md
# Assetlar: zack_test/tools/get_solak.sh
# Render: OUT=/tmp/claude-0/frames/ SAMPLES=8 PCT=40 /tmp/claude-0/bvenv/bin/python -I zack_test/qatiq/qatiq.py --render
# Sinov:  FRAMES=20,100,330,540,640 PCT=35 OUT=/tmp/claude-0/test/ ... --render
import bpy, bmesh, math, sys, os, random
HERE = os.path.dirname(os.path.abspath(__file__))
ZT = os.path.dirname(HERE)
sys.path.insert(0, ZT); sys.path.insert(0, os.path.join(ZT, "burish")); sys.path.insert(0, os.path.join(ZT, "yelim"))
from mathutils import Vector, Matrix, Euler, Quaternion
import mixchar as mc

R = math.radians
V = lambda *a: Vector(a)
OUT = os.environ.get("OUT", "/tmp/claude-0/frames/")
PH = os.environ.get("PH_DIR", "/tmp/claude-0/assets/ph/")
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
import parts as P
import eye as EY
P.VIEWPORT_OFF = True
sc = bpy.context.scene
sc.render.fps = 24
END = 669
sc.frame_start, sc.frame_end = 1, END

# ---------------- kadrlar (Whisper so'z vaqtlari, STORYBOARD.md) ----------------
SHOTS = [(1, "hook"), (48, "crust"), (130, "night"), (212, "desk"), (263, "blink"), (292, "wash"),
         (382, "sleep"), (454, "stuck"), (512, "mix"), (586, "dry"), (648, "end")]
S = {}
for i, (f, n) in enumerate(SHOTS):
    S[n] = (f, (SHOTS[i + 1][0] - 1) if i + 1 < len(SHOTS) else END)
def rng(*names): return [S[n] for n in names]
DAY = rng("hook", "desk")
NIGHT = rng("night", "sleep")
REAL = DAY + NIGHT
MACR = rng("crust", "blink", "wash", "stuck", "mix", "dry", "end")
F_WAKE = 27            # "uyg'on..." (1.08 s): boshini ko'taradi
F_SARIQ = 87           # "sariq" (3.6 s)
F_CHANG = 312          # "chang" (12.96 s)
F_HUJ = 329            # "o'lik hujayralar" (13.68 s)
F_BAKT = 349           # "bakteriyalarni" (14.52 s)
F_YUV = 367            # "yuvib" (15.28 s)
F_YUVILM = 488         # "yuvilmaydi" (20.3 s)
F_YOSH = 532           # "ko'z yoshi" (22.14 s)
F_YOG = 541            # "yog'" (22.5 s)
F_BURCH = 574          # "burchagida" (23.86 s)
F_QUR = 617            # "qurib" (25.66 s)
F_USH = 624            # "ushoq" (25.94 s)
F_QAT = 637            # "qattiq" (26.48 s)

# ---------------- yordamchilar ----------------
empty = P.empty
def key(o, f, loc=None, rot=None, scale=None):
    if loc is not None: o.location = loc; o.keyframe_insert("location", frame=f)
    if rot is not None: o.rotation_euler = [R(a) for a in rot]; o.keyframe_insert("rotation_euler", frame=f)
    if scale is not None: o.scale = scale if isinstance(scale, (tuple, list, Vector)) else (scale,) * 3; o.keyframe_insert("scale", frame=f)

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

def mat(name, col, rough=0.5, metal=0.0, emit=0.0, alpha=1.0, coat=0.0, trans=0.0, sss=0.0, emit_col=None, sss_scale=None, ior=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal; b.inputs["Alpha"].default_value = alpha
    b.inputs["Coat Weight"].default_value = coat; b.inputs["Transmission Weight"].default_value = trans
    b.inputs["Subsurface Weight"].default_value = sss
    if sss_scale: b.inputs["Subsurface Scale"].default_value = sss_scale
    if ior: b.inputs["IOR"].default_value = ior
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
    o.data.materials.append(m); o.location = loc; o.rotation_euler = [R(a) for a in rot]
    if bevel:
        bv = o.modifiers.new("bv", "BEVEL"); bv.width = bevel; bv.segments = 3
        for p in o.data.polygons: p.use_smooth = True
    if parent: o.parent = parent
    return o

def sphere(name, r, loc, m, scale=(1, 1, 1), sub=3, parent=None):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r, location=(0, 0, 0))
    o = bpy.context.object; o.name = name; o.scale = scale; o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = True
    if parent: o.parent = parent
    o.location = loc
    return o

def plane(name, size, loc, m, rot=(0, 0, 0), parent=None):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0)); o = bpy.context.object
    o.name = name; o.scale = (size[0], size[1], 1); bpy.ops.object.transform_apply(scale=True); o.data.materials.append(m)
    o.location = loc; o.rotation_euler = [R(a) for a in rot]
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

def noisy(o, strength=0.05, scale=0.5, sub=0):
    t = bpy.data.textures.new(o.name + "_n", "CLOUDS"); t.noise_scale = scale
    if sub:
        s = o.modifiers.new("s", "SUBSURF"); s.levels = sub; s.render_levels = sub; s.show_viewport = False
    d = o.modifiers.new("d", "DISPLACE"); d.texture = t; d.strength = strength; d.texture_coords = "LOCAL"
    d.show_viewport = False
    return o

CAMS = {}
def camera(name, loc, target, lens, fstop=None, focus=None, clip=0.005):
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

def shake(cam, f0, f1, amp, seed=1, decay=True, step=1):
    rnd = random.Random(seed); base = {}
    for f in range(f0, f1 + 1, step):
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
        key(cam, f, loc=tuple(Vector(center) + Vector((rr * math.cos(a), rr * math.sin(a), z0 + (z1 - z0) * t))))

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

def point(name, loc, r, col, keys, const=True, parent=None):
    l = bpy.data.objects.new(name, bpy.data.lights.new(name, "POINT")); sc.collection.objects.link(l)
    l.data.shadow_soft_size = r; l.data.color = col; l.location = loc; l.visible_camera = False
    if parent: l.parent = parent
    for f, e in keys: l.data.energy = e; l.data.keyframe_insert("energy", frame=f)
    if const: interp(l.data, "CONSTANT")
    return l

def lights_for(ranges, energy):
    keys = [(1, 0)]
    for a, b in ranges: keys += [(a, energy), (b + 1, 0)]
    return keys

def ease(t): return t * t * (3 - 2 * t)

def child_of_bone(name, arm, bone):
    e = empty(name)
    c = e.constraints.new("CHILD_OF"); c.target = arm; c.subtarget = "mixamorig:" + bone
    c.use_scale_x = c.use_scale_y = c.use_scale_z = False; c.inverse_matrix = Matrix.Identity(4)
    return e

def value_node(m, name, v):
    n = m.node_tree.nodes.new("ShaderNodeValue"); n.name = name; n.outputs[0].default_value = v; return n.outputs[0]
val_key = P.mat_value
def at(name, p): return empty(name, tuple(p))

# ======================================================================
# 1) YOTOQXONA (falaj.py dan)
# ======================================================================
room_objs = []
def R_(o): room_objs.append(o); return o
floor_m = pbr("floor", "laminate_floor_02", 0.5)
wall_m = pbr("wall", "painted_plaster_wall", 0.6, tint=(0.86, 0.8, 0.72))
X0, X1, Y0, Y1, HZ_ = -2.4, 2.0, -1.75, 1.6, 2.6
R_(plane("floor", (X1 - X0, Y1 - Y0), ((X0 + X1) / 2, (Y0 + Y1) / 2, 0), floor_m))
R_(box("ceil", (X1 - X0, Y1 - Y0, 0.05), ((X0 + X1) / 2, (Y0 + Y1) / 2, HZ_ + 0.025), mat("ceil_m", (0.85, 0.85, 0.85), 0.8)))
R_(box("wall_L", (0.1, Y1 - Y0, HZ_), (X0 - 0.05, (Y0 + Y1) / 2, HZ_ / 2), wall_m))
R_(box("wall_R", (0.1, Y1 - Y0, HZ_), (X1 + 0.05, (Y0 + Y1) / 2, HZ_ / 2), wall_m))
R_(box("wall_F", (X1 - X0, 0.1, HZ_), ((X0 + X1) / 2, Y1 + 0.05, HZ_ / 2), wall_m))
WX0, WX1, WZ0, WZ1 = 0.0, 1.2, 1.0, 2.1
R_(box("wall_B1", (WX0 - X0, 0.1, HZ_), ((X0 + WX0) / 2, Y0 - 0.05, HZ_ / 2), wall_m))
R_(box("wall_B2", (X1 - WX1, 0.1, HZ_), ((WX1 + X1) / 2, Y0 - 0.05, HZ_ / 2), wall_m))
R_(box("wall_B3", (WX1 - WX0, 0.1, WZ0), ((WX0 + WX1) / 2, Y0 - 0.05, WZ0 / 2), wall_m))
R_(box("wall_B4", (WX1 - WX0, 0.1, HZ_ - WZ1), ((WX0 + WX1) / 2, Y0 - 0.05, (WZ1 + HZ_) / 2), wall_m))
frame_m = mat("win_frame", (0.92, 0.92, 0.9), 0.4)
WC = Vector(((WX0 + WX1) / 2, Y0 - 0.05, (WZ0 + WZ1) / 2))
for nm, sz, off in (("wf_t", (1.24, 0.12, 0.05), (0, 0, 0.55)), ("wf_b", (1.24, 0.16, 0.06), (0, 0.03, -0.55)),
                    ("wf_l", (0.05, 0.12, 1.1), (-0.6, 0, 0)), ("wf_r", (0.05, 0.12, 1.1), (0.6, 0, 0)),
                    ("wf_m", (0.04, 0.08, 1.1), (0, 0, 0)), ("wf_h", (1.2, 0.08, 0.04), (0, 0, 0.12))):
    R_(box(nm, sz, tuple(WC + Vector(off)), frame_m))
# derazadan tashqari osmon: "day" 1 = tong, 0 = tun
sky_m = bpy.data.materials.new("sky"); sky_m.use_nodes = True
N = sky_m.node_tree.nodes; L = sky_m.node_tree.links; N.remove(N["Principled BSDF"])
dayv = value_node(sky_m, "day", 1.0)
tcs = N.new("ShaderNodeTexCoord"); grad = N.new("ShaderNodeSeparateXYZ"); L.new(tcs.outputs["Generated"], grad.inputs[0])
cn = N.new("ShaderNodeMix"); cn.data_type = "RGBA"; cn.inputs[6].default_value = (0.008, 0.015, 0.05, 1); cn.inputs[7].default_value = (1.0, 0.78, 0.5, 1)
L.new(dayv, cn.inputs["Factor"])
hor = N.new("ShaderNodeMix"); hor.data_type = "RGBA"; hor.inputs[7].default_value = (0.5, 0.7, 1.0, 1)
L.new(P.math_n(N, L, "MULTIPLY", grad.outputs["Y"], P.math_n(N, L, "MULTIPLY", dayv, 0.8)), hor.inputs["Factor"])
L.new(cn.outputs[2], hor.inputs[6])
em = N.new("ShaderNodeEmission"); L.new(hor.outputs[2], em.inputs["Color"])
L.new(P.math_n(N, L, "ADD", P.math_n(N, L, "MULTIPLY", dayv, 6.0), 0.6), em.inputs["Strength"])
L.new(em.outputs[0], N["Material Output"].inputs["Surface"])
R_(plane("sky", (6, 4), (0.6, Y0 - 1.2, 1.6), sky_m, rot=(90, 0, 0)))
for f, n in SHOTS:
    val_key(sky_m, "day", f, 1.0 if S[n] in DAY else 0.0)
interp(sky_m.node_tree, "CONSTANT")
star_m = mat("star", (1, 1, 1), emit=6.0)
stars = []
for i in range(30):
    stars.append(R_(sphere(f"star{i}", random.uniform(0.004, 0.009), (random.uniform(-1.4, 2.6), Y0 - 1.15, random.uniform(1.0, 3.4)), star_m, sub=1)))
moon = R_(sphere("moon", 0.11, (1.05, Y0 - 1.1, 2.55), mat("moon_m", (0.9, 0.93, 1.0), emit=8.0), sub=3))
for o in stars + [moon]: vis(o, NIGHT, recursive=False)
# parda (deraza yonida)
cur_m = mat("curtain", (0.82, 0.78, 0.68), 0.9, sss=0.1)
for sx in (-0.85, 0.85):
    c_ = R_(box(f"curtain{sx}", (0.42, 0.05, 1.6), (WC.x + sx, Y0 + 0.12, 1.55), cur_m))
    wv_ = c_.modifiers.new("wave", "WAVE"); wv_.height = 0.03; wv_.width = 0.12; wv_.use_y = False; wv_.speed = 0

# --- stol, stul, noutbuk ---
DESK = Vector((0.6, -1.3, 0)); DESK_TOP = 0.715
R_(import_gltf(PH + "WoodenTable_01/WoodenTable_01.gltf", tuple(DESK), 0, (1.0, 1.1, 1.3)))
R_(import_gltf(PH + "modern_arm_chair_01/modern_arm_chair_01.gltf", (0.6, -0.5, 0), 0, 1.0))
R_(import_gltf(PH + "desk_lamp_arm_01/desk_lamp_arm_01.gltf", (1.25, -1.45, DESK_TOP), 200, 1.0))
R_(import_gltf(PH + "potted_plant_01/potted_plant_01.gltf", (1.65, -1.35, 0), 30, 0.9))
R_(import_gltf(PH + "Shelf_01/Shelf_01.gltf", (X1 - 0.02, 0.55, 0), -90, 1.0))
R_(import_gltf(PH + "book_encyclopedia_set_01/book_encyclopedia_set_01.gltf", (X1 - 0.15, 0.82, 1.03), -90, 1.0))
R_(import_gltf(PH + "fancy_picture_frame_01/fancy_picture_frame_01.gltf", (X0 + 0.03, 0.35, 1.45), 90, 1.0))
lap_m = mat("lap_alu", (0.55, 0.56, 0.6), 0.3, metal=0.9)
key_m = mat("lap_keys", (0.03, 0.03, 0.035), 0.6)
LAP = Vector((0.6, -1.17, DESK_TOP))
R_(box("lap_base", (0.33, 0.23, 0.014), tuple(LAP + Vector((0, 0, 0.007))), lap_m, bevel=0.004))
R_(box("lap_kb", (0.28, 0.1, 0.002), tuple(LAP + Vector((0, -0.04, 0.0145))), key_m))
HINGE = LAP + Vector((0, -0.115, 0.014))
scr_par = R_(empty("scr_par", tuple(HINGE))); scr_par.rotation_euler = (R(-12), 0, 0)
box("lap_lid", (0.33, 0.008, 0.22), (0, -0.004, 0.11), lap_m, parent=scr_par, bevel=0.003)
scr_m = mat("screen", (0.05, 0.08, 0.15), 0.2, emit=2.5, emit_col=(0.55, 0.7, 1.0))
scr = plane("lap_screen", (0.30, 0.19), (0, 0.0005, 0.115), scr_m, parent=scr_par); scr.rotation_euler = (R(90), 0, R(180))

# --- karavot ---
BEDC = Vector((-1.6, 0.2, 0)); MT = 0.55
wood_m = mat("bed_wood", (0.33, 0.2, 0.12), 0.45, coat=0.2)
sheet_m = mat("sheet", (0.88, 0.9, 0.95), 0.75, sss=0.05)
duvet_m = bpy.data.materials.new("duvet"); duvet_m.use_nodes = True
N = duvet_m.node_tree.nodes; L = duvet_m.node_tree.links; b = N["Principled BSDF"]
tcd = N.new("ShaderNodeTexCoord"); wv = N.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = 6.0
L.new(tcd.outputs["Object"], wv.inputs["Vector"])
dmx = N.new("ShaderNodeMix"); dmx.data_type = "RGBA"; dmx.inputs[6].default_value = (0.5, 0.22, 0.16, 1); dmx.inputs[7].default_value = (0.7, 0.36, 0.25, 1)
L.new(P.math_n(N, L, "GREATER_THAN", wv.outputs["Fac"], 0.5), dmx.inputs["Factor"]); L.new(dmx.outputs[2], b.inputs["Base Color"])
b.inputs["Roughness"].default_value = 0.85; b.inputs["Sheen Weight"].default_value = 0.6
bed_core = []
bed_core.append(R_(box("bed_frame", (1.5, 2.1, 0.22), tuple(BEDC + Vector((0, 0, 0.22))), wood_m, bevel=0.02)))
bed_core.append(R_(box("bed_head", (1.55, 0.08, 1.05), tuple(BEDC + Vector((0, 1.09, 0.525))), wood_m, bevel=0.02)))
bed_core.append(R_(box("mattress", (1.42, 2.0, 0.22), tuple(BEDC + Vector((0, 0.0, MT - 0.11))), sheet_m, bevel=0.06)))
duv = R_(box("duvet", (1.56, 1.22, 0.3), tuple(BEDC + Vector((0, -0.43, MT + 0.15))), duvet_m, bevel=0.08))
_bm = bmesh.new(); _bm.from_mesh(duv.data)
bmesh.ops.subdivide_edges(_bm, edges=_bm.edges[:], cuts=10, use_grid_fill=True); _bm.to_mesh(duv.data); _bm.free()
for v in duv.data.vertices:
    if abs(v.co.x) > 0.7: v.co.z -= 0.16
    if v.co.y < -0.5: v.co.z -= 0.08
    if v.co.y > 0.5: v.co.z -= 0.05
sub = duv.modifiers.new("s", "SUBSURF"); sub.levels = 1; sub.render_levels = 2; sub.show_viewport = False
noisy(duv, 0.06, 0.25)
NS = BEDC + Vector((1.05, 0.85, 0))
R_(box("nightstand", (0.45, 0.4, 0.5), tuple(NS + Vector((0, 0, 0.25))), wood_m, bevel=0.01))
clock = R_(import_gltf(PH + "alarm_clock_01/alarm_clock_01.gltf", tuple(NS + Vector((0.0, 0.0, 0.5))), -35, 1.3))
rug = R_(plane("rug", (1.4, 1.0), (-0.3, -0.3, 0.004), mat("rug", (0.45, 0.14, 0.12), 0.95)))
R_(box("wall_door", (0.9, 0.04, 2.05), (-0.6, Y1 - 0.01, 1.025), mat("door", (0.5, 0.36, 0.25), 0.5, coat=0.2), bevel=0.01))
# budilnik silkinadi (ilgak)
for f in range(1, F_WAKE + 6, 1):
    a = 4.0 if f <= F_WAKE else 4.0 * (F_WAKE + 6 - f) / 6
    key(clock, f, rot=(random.uniform(-a, a), random.uniform(-a, a), -35 + random.uniform(-a, a) * 1.5))
key(clock, F_WAKE + 7, rot=(0, 0, -35))
interp(clock, "LINEAR")
# ======================================================================
# 2) MEGAN
# ======================================================================
mroot, meg, mmeshes = mc.load_character("meg", "Megan.fbx"); sc.render.fps = 24
body = next(o for o in mmeshes if o.name.endswith("Body"))
def soften(meshes):
    for o in meshes:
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
soften(mmeshes)

# --- dam holatida (T-poza): Head fazosi, og'iz ochilishi shape key, yopiq ko'z qopqoqlari ---
bpy.context.view_layer.update()
def head_mat(f=None):
    if f is not None: sc.frame_set(f)
    bpy.context.view_layer.update()
    M_ = meg.matrix_world @ meg.pose.bones["mixamorig:Head"].matrix
    l_, r_, s_ = M_.decompose(); return Matrix.LocRotScale(l_, r_, Vector((1, 1, 1)))
HM0 = head_mat(); HM0i = HM0.inverted()
Wb = body.matrix_world.copy(); Wbi3 = Wb.inverted().to_3x3()
MOUTH_Y = float(os.environ.get("MOUTH_Y", 0.026))     # og'iz yorig'i (Head fazosi, mesh'dan o'lchangan)
HINGE_H = Vector((0, 0.05, 0.035))                     # jag' bo'g'imi o'qi
JAW_DEG = float(os.environ.get("JAW_DEG", 6.0))
LIPC = Vector((0.0, MOUTH_Y, 0.157))                   # lab o'rtasi
CORNER = Vector((0.023, MOUTH_Y - 0.001, 0.146))       # chap og'iz burchagi (yotganda pastki)
def sstep(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
for o in (body,):
    o.shape_key_add(name="Basis", from_mix=False)
    kb = o.shape_key_add(name="jaw", from_mix=False); kb.value = 0.0
    rot = Matrix.Rotation(R(JAW_DEG), 3, "X")
    for i, v in enumerate(o.data.vertices):
        p = HM0i @ (Wb @ v.co)
        if p.y > MOUTH_Y + 0.001 or p.y < -0.09 or p.z < 0.0 or abs(p.x) > 0.085: continue
        w = sstep(MOUTH_Y + 0.001, MOUTH_Y - 0.003, p.y) * sstep(0.0, 0.05, p.z) * sstep(-0.09, -0.03, p.y) * (1 - sstep(0.06, 0.085, abs(p.x)))
        if w <= 0: continue
        q = HINGE_H + rot @ (p - HINGE_H)
        d = HM0.to_3x3() @ ((q - p) * w)
        kb.data[i].co = v.co + Wbi3 @ d
JAWK = body.data.shape_keys.key_blocks["jaw"]
def jaw_key(f, v): JAWK.value = v; JAWK.keyframe_insert("value", frame=f)
# og'iz ichi (qorong'i), ochilganda ko'rinadi
# yopiq ko'zlar: ko'z soqqasi orollarining teri nusxasi (yelim.py usuli, ikkala ko'z)
sys.path.insert(0, os.path.join(ZT, "qovoq")); import twitch as TW
_seen, _n = TW._islands(body.data)
_cnt = {}
for i in _seen: _cnt[i] = _cnt.get(i, 0) + 1
_big = max(_cnt, key=_cnt.get)
Wbi = Wb.inverted()
lid_skin = mat("lidcap_skin", (0.5, 0.27, 0.22), 0.5, sss=0.1, sss_scale=0.002)
lidcaps = []
for sx in (1, -1):
    EC = Vector((0.0324 * sx, -0.1185, 1.6211)); EW = Vector((0.033 * sx, -0.133, 1.624))
    near = {}
    for i, v in enumerate(body.data.vertices):
        if _seen[i] != _big and ((Wb @ v.co) - EW).length < 0.03: near[_seen[i]] = near.get(_seen[i], 0) + 1
    isl = max(near, key=near.get)
    lc = body.copy(); lc.data = body.data.copy(); lc.name = f"meg_lidcap{sx}"; sc.collection.objects.link(lc)
    if lc.data.shape_keys: lc.shape_key_clear()
    bm = bmesh.new(); bm.from_mesh(lc.data); bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if _seen[v.index] != isl], context="VERTS")
    for v in bm.verts:
        p = Wb @ v.co; v.co = Wbi @ (EC + (p - EC) * 1.14)
    bm.to_mesh(lc.data); bm.free()
    lc.data.materials.clear(); lc.data.materials.append(lid_skin)
    lidcaps.append(lc)

def A_(f, inplace=True):
    a = mc.load_action(f, inplace); sc.render.fps = 24; return a
MEG_BED = BEDC + Vector((0.05, 0.25, MT - 0.95))
MEG_DESK = Vector((0.6, -0.6, 0.0))
def place(root, f, loc, rot=0.0):
    root.location = loc; root.rotation_euler = (0, 0, R(rot))
    for p in ("location", "rotation_euler"): root.keyframe_insert(p, frame=f)
place(mroot, 1, tuple(MEG_BED)); place(mroot, S["desk"][0], tuple(MEG_DESK)); place(mroot, S["desk"][1] + 1, tuple(MEG_BED))
interp(mroot, "CONSTANT")
def strip(arm, act, start, repeat=1.0, speed=1.0):
    s = mc.add_strip(arm, act, start, repeat=repeat, speed=speed, blend=0, hold=False)
    s.blend_in = s.blend_out = 0; s.use_auto_blend = False
    return s
def span(act, n, speed=1.0): return n * speed / ((act.frame_range[1] - act.frame_range[0]) * 0.8)
SLEEP = A_("Laying_Sleeping.fbx"); TYPE = A_("Typing.fbx")
strip(meg, SLEEP, 1, repeat=span(SLEEP, S["desk"][0] + 1, 0.7), speed=0.7)
strip(meg, TYPE, S["desk"][0], repeat=span(TYPE, S["desk"][1] - S["desk"][0] + 2))
strip(meg, SLEEP, S["desk"][1] + 1, repeat=span(SLEEP, END - S["desk"][1] + 3, 0.6), speed=0.6)

def pq(arm, bone, f, rot):
    o = arm.pose.bones["mixamorig:" + bone]; o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = Euler([R(a) for a in rot]).to_quaternion(); o.keyframe_insert("rotation_quaternion", frame=f)
def overlay(arm, name):
    ov = arm.animation_data.action; ov.name = name; ov.use_fake_user = True
    arm.animation_data.action = None
    tr = arm.animation_data.nla_tracks.new(); tr.name = name
    st = tr.strips.new(name, 1, ov)
    if hasattr(st, "action_slot") and ov.slots: st.action_slot = ov.slots[0]
    st.blend_type = "COMBINE"; st.extrapolation = "HOLD"; st.blend_in = st.blend_out = 0
# boshni yostiqdan ko'tarish: Neck mahalliy X +25° -> bosh ~3.5 sm tepaga (o'lchangan)
for b_ in ("Neck", "Head"): pq(meg, b_, 1, (0, 0, 0))
pq(meg, "Neck", F_WAKE - 1, (0, 0, 0)); pq(meg, "Head", F_WAKE - 1, (0, 0, 0))
pq(meg, "Neck", F_WAKE + 10, (26, 0, 0)); pq(meg, "Head", F_WAKE + 10, (12, 0, 0))
pq(meg, "Neck", S["hook"][1], (28, 0, 0)); pq(meg, "Head", S["hook"][1], (14, 0, 0))
pq(meg, "Neck", S["night"][0], (0, 0, 0)); pq(meg, "Head", S["night"][0], (0, 0, 0))
overlay(meg, "meg_overlay")
for fc in mc._fcurves(bpy.data.actions["meg_overlay"]):
    for k in fc.keyframe_points:
        if k.co.x == S["night"][0]: k.interpolation = "CONSTANT"
for fc in mc._fcurves(bpy.data.actions["meg_overlay"]):
    pts = fc.keyframe_points
    for i in range(len(pts) - 1):
        if pts[i + 1].co.x == S["night"][0]: pts[i].interpolation = "CONSTANT"

headE = child_of_bone("meg_head", meg, "Head")
lipT = empty("lipT", tuple(LIPC), headE)
faceT = empty("faceT", (0, 0.06, 0.13), headE)
cornT = empty("cornT", tuple(CORNER), headE)
REF_BED, REF_DESK = 420, 240
HB = head_mat(REF_BED); HD = head_mat(REF_DESK)
def hp(v, M=None): return (M or HB) @ Vector(v)
G_H = (HB.to_3x3().inverted() @ Vector((0, 0, -1))).normalized()     # gravitatsiya Head fazosida (yotganda)
print("G_H", G_H, "HEAD_BED", HB.translation, "HEAD_DESK", HD.translation, "CORNER_W", hp(CORNER))
FACE_B = hp((0, 0.06, 0.13))

# --- yostiq: ho'l dog' shader'i ("wet" radiusi) ---
CW = hp(CORNER)
PT = float(os.environ.get("PT", 0.595))               # yostiq usti
BUMP = float(os.environ.get("BUMP", 0.045))            # yuz oldidagi bo'rtiq
pil_m = bpy.data.materials.new("pillow"); pil_m.use_nodes = True
N = pil_m.node_tree.nodes; L = pil_m.node_tree.links; b = N["Principled BSDF"]
wet_r = value_node(pil_m, "wet", 0.0)
geo = N.new("ShaderNodeNewGeometry")
WETC = Vector((CW.x + 0.005, CW.y, PT + BUMP))
dvec = P.math_n(N, L, "SUBTRACT", geo.outputs["Position"], tuple(WETC), vec=True)
dsep = N.new("ShaderNodeSeparateXYZ"); L.new(dvec, dsep.inputs[0])
dxy = P.math_n(N, L, "SQRT", P.math_n(N, L, "ADD", P.math_n(N, L, "MULTIPLY", dsep.outputs["X"], dsep.outputs["X"]),
                                       P.math_n(N, L, "MULTIPLY", P.math_n(N, L, "MULTIPLY", dsep.outputs["Y"], dsep.outputs["Y"]), 1.6)))
wn = N.new("ShaderNodeTexNoise"); wn.inputs["Scale"].default_value = 45.0; wn.inputs["Detail"].default_value = 3
L.new(geo.outputs["Position"], wn.inputs["Vector"])
dxy = P.math_n(N, L, "ADD", dxy, P.math_n(N, L, "MULTIPLY", P.math_n(N, L, "SUBTRACT", wn.outputs["Fac"], 0.5), 0.03))
wetf = P.math_n(N, L, "SUBTRACT", 1.0, P.math_n(N, L, "DIVIDE", P.math_n(N, L, "SUBTRACT", dxy, wet_r), 0.006), clamp=True)
wetf = P.math_n(N, L, "MULTIPLY", wetf, P.math_n(N, L, "GREATER_THAN", wet_r, 0.001))
fab = N.new("ShaderNodeTexWave"); fab.inputs["Scale"].default_value = 260.0; fab.wave_type = "BANDS"
L.new(geo.outputs["Position"], fab.inputs["Vector"])
cdry = N.new("ShaderNodeMix"); cdry.data_type = "RGBA"; cdry.inputs[6].default_value = (0.86, 0.88, 0.93, 1); cdry.inputs[7].default_value = (0.8, 0.82, 0.88, 1)
L.new(fab.outputs["Fac"], cdry.inputs["Factor"])
cw_ = N.new("ShaderNodeMix"); cw_.data_type = "RGBA"; L.new(cdry.outputs[2], cw_.inputs[6]); cw_.inputs[7].default_value = (0.2, 0.26, 0.38, 1)
L.new(wetf, cw_.inputs["Factor"]); L.new(cw_.outputs[2], b.inputs["Base Color"])
L.new(P.math_n(N, L, "SUBTRACT", 0.8, P.math_n(N, L, "MULTIPLY", wetf, 0.68)), b.inputs["Roughness"])
L.new(wetf, b.inputs["Coat Weight"]); b.inputs["Coat Roughness"].default_value = 0.03
b.inputs["Sheen Weight"].default_value = 0.4
wb_ = N.new("ShaderNodeBump"); wb_.inputs["Strength"].default_value = 0.25; wb_.inputs["Distance"].default_value = 0.002
wn2 = N.new("ShaderNodeTexNoise"); wn2.inputs["Scale"].default_value = 160.0; L.new(geo.outputs["Position"], wn2.inputs["Vector"])
L.new(P.math_n(N, L, "MULTIPLY", wn2.outputs["Fac"], wetf), wb_.inputs["Height"]); L.new(wb_.outputs[0], b.inputs["Coat Normal"])
pillow = R_(box("pillow", (0.72, 0.42, 0.13), (CW.x - 0.08, BEDC.y + 0.8, PT - 0.065), pil_m, bevel=0.06))
_bm = bmesh.new(); _bm.from_mesh(pillow.data)
bmesh.ops.subdivide_edges(_bm, edges=_bm.edges[:], cuts=22, use_grid_fill=True); _bm.to_mesh(pillow.data); _bm.free()
WL = WETC - pillow.location                  # dog' markazi (yostiq mahalliy)
for v in pillow.data.vertices:              # bosh ostida botgan, yuz oldida bo'rtib turadi
    if v.co.z > 0:
        v.co.z -= 0.02 * math.exp(-((v.co.x - (WL.x - 0.14)) / 0.12) ** 2 - (v.co.y / 0.14) ** 2)
        v.co.z += BUMP * math.exp(-((v.co.x - WL.x - 0.01) / 0.065) ** 2 - ((v.co.y - WL.y) / 0.1) ** 2)
sp_ = pillow.modifiers.new("s", "SUBSURF"); sp_.levels = 1; sp_.render_levels = 2; sp_.show_viewport = False
bed_core.append(pillow)

# ---------------- ko'rinish: Megan va yopiq ko'z qopqoqlari ----------------
for o in mmeshes: vis(o, REAL, recursive=False)
for lc in lidcaps: vis(lc, [(1, F_WAKE)] + rng("night", "sleep"), recursive=False)

# ======================================================================
# 3) MAKRO KO'Z (real o'lcham): qovoqlar, ko'z yoshi, zarralar, yog', qobiq
# ======================================================================
MAC = V(0.0, 30.0, 1.2)
eye = EY.build_eye("meye", tuple(MAC), states={"blink": (0.0, 1.0), "shut": (0.0, 0.32)})
LS = eye["shape"]; eroot = eye["root"]; W_ = LS.W
bskin = mat("macro_skin", (0.5, 0.29, 0.21), 0.5, sss=0.3, sss_scale=0.002)
mback = plane("macro_back", (0.5, 0.5), tuple(MAC + V(0, -0.0045, 0)), bskin, rot=(90, 0, 0))
def EL(p): return MAC + Vector(p)       # ko'z mahalliy -> dunyo (ildiz burilmagan)
def lidline(x, closed=True, off=0.0006):
    """qovoq cheti nuqtasi (mahalliy): yopiq ko'zda ikki qovoq tutashgan chiziq"""
    z = LS.margin(x, True, 0.0, 0.32) if closed else LS.margin(x, False, 1.0, 1.0)
    return Vector((x, LS.depth(x, z) - off, z))

# --- qovoq: pirpiratish, uyqu (yopiq), ertalab ochilish ---
def lid(k, f, v): EY.set_key(eye, k, f, v)
lid("blink", 1, 0.0); lid("shut", 1, 0.0)
B0, B1 = S["blink"]
for a in (B0 + 5, B0 + 18):
    lid("blink", a, 0.0); lid("blink", a + 3, 1.0); lid("blink", a + 5, 1.0); lid("blink", a + 9, 0.0)
lid("blink", F_YUV - 4, 0.0); lid("blink", F_YUV, 1.0); lid("blink", F_YUV + 6, 1.0); lid("blink", F_YUV + 12, 0.0)
SH0 = S["stuck"][0]; EN0 = S["end"][0]
lid("shut", SH0 - 1, 0.0); lid("shut", SH0, 1.0); lid("shut", EN0 - 1, 1.0); lid("shut", EN0, 0.55); lid("shut", EN0 + 8, 0.0)
for kb in eye["keys"]["shut"]:
    for fc in mc._fcurves(kb.id_data.animation_data.action):
        for k in fc.keyframe_points:
            if k.co.x in (SH0 - 1, EN0 - 1): k.interpolation = "CONSTANT"
for f, v in ((1, 0.15), (S["stuck"][0], 0.3), (S["end"][0], 0.2)):
    eye["red"].outputs[0].default_value = v; eye["red"].outputs[0].keyframe_insert("default_value", frame=f)

# --- ko'z yoshi chizig'i (pastki qovoq ustida yaltiroq yosh) ---
tear_m = mat("tear", (0.75, 0.9, 1.0), 0.02, trans=0.85, coat=1.0, ior=1.34, emit=0.0, emit_col=(0.4, 0.75, 1.0))
tear_e = tear_m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
for f, v in ((1, 0.0), (S["wash"][0], 0.2), (S["wash"][0] + 6, 2.5), (S["wash"][0] + 20, 0.6), (F_YUV, 2.0), (F_YUV + 14, 0.4)):
    tear_e.default_value = v; tear_e.keyframe_insert("default_value", frame=f)
mpts = [tuple(lidline(x, closed=False, off=0.00035) + V(0, 0, 0.0003)) for x in [(-0.9 + 1.8 * k / 16) * W_ for k in range(17)]]
menis = P.tube("tear_meniscus", mpts, 0.00028, tear_m, eroot)
vis(menis, rng("blink", "wash"))

# --- zarralar materiallari ---
dust_m = mat("dust", (0.28, 0.25, 0.22), 0.9)
cell_m = mat("deadcell", (0.92, 0.85, 0.72), 0.35, alpha=0.8, sss=0.3, sss_scale=0.0003, emit=0.15, emit_col=(1, 0.95, 0.85))
bact_m = mat("bacteria", (0.25, 0.85, 0.3), 0.3, coat=0.6, emit=1.4, emit_col=(0.2, 1.0, 0.3))
oil_m = mat("oil", (1.0, 0.78, 0.2), 0.05, coat=1.0, trans=0.4, ior=1.47, emit=0.6, emit_col=(1.0, 0.7, 0.15))
blue_m = mat("teardrop", (0.6, 0.85, 1.0), 0.02, coat=1.0, trans=0.6, ior=1.34, emit=1.2, emit_col=(0.3, 0.7, 1.0))
def particle(kind, name, loc, rnd, parent=eroot):
    if kind == "dust":
        o = sphere(name, rnd.uniform(0.00018, 0.0003), loc, dust_m, scale=(1, 0.7, rnd.uniform(0.7, 1.2)), sub=1, parent=parent)
        noisy(o, 0.00008, 0.00012)
    elif kind == "cell":
        o = sphere(name, rnd.uniform(0.00028, 0.00045), loc, cell_m, scale=(1, 0.22, rnd.uniform(0.6, 0.9)), sub=2, parent=parent)
        noisy(o, 0.00005, 0.0002)
    else:
        o = sphere(name, 0.00011, loc, bact_m, scale=(2.6, 1, 1), sub=2, parent=parent)
        o.rotation_euler = (0, rnd.uniform(0, 6.28), 0)
    return o
IC = Vector((-W_ + 0.0016, 0, -0.0007)); IC.y = LS.depth(IC.x, IC.z) - 0.0005        # ichki burchak (qobiq joyi)

# --- 6) yuvish: shox parda ustidagi zarralar so'z bilan paydo bo'ladi, "yuvib" da burchakka suriladi ---
rd = random.Random(5)
WA0, WA1 = S["wash"]
washp = []
for kind, n, f0 in (("dust", 7, F_CHANG), ("cell", 6, F_HUJ), ("bact", 9, F_BAKT)):
    for i in range(n):
        x = rd.uniform(-0.0075, 0.0075); z = rd.uniform(-0.0035, 0.004)
        p = EY.on_eye(eye, x, z, lift=0.0003)
        o = particle(kind, f"w_{kind}{i}", tuple(p), rd)
        fa = f0 + rd.randint(0, 6)
        key(o, 1, loc=tuple(p), scale=0.001); key(o, fa, scale=0.001); key(o, fa + 3, scale=1.0)
        wig = V(rd.uniform(-1, 1), 0, rd.uniform(-1, 1)) * 0.0002 if kind == "bact" else V(0, 0, 0)
        key(o, F_YUV - 3, loc=tuple(p + wig), scale=1.0)
        q = EY.on_eye(eye, -0.0085 + rd.uniform(-0.0006, 0.0006), rd.uniform(-0.0012, 0.0004), lift=0.0003)
        key(o, F_YUV + 6, loc=tuple(q)); key(o, F_YUV + 10, loc=tuple(IC), scale=0.001)
        washp.append(o)
for o in washp: vis(o, [S["wash"]], recursive=False)

# --- 8–9) yopiq ko'z: qovoq chizig'ida qolgan chiqindilar; yosh + yog' bilan burchakka oqadi ---
rd = random.Random(9)
MX0, MX1 = S["mix"]
gunk = []
for i in range(22):
    kind = ("dust", "cell", "bact")[i % 3]
    x = rd.uniform(-0.85, 0.85) * W_
    p = lidline(x, off=0.0006 + rd.uniform(0, 0.0004)) + V(0, 0, rd.uniform(-0.0004, 0.0004))
    o = particle(kind, f"g_{kind}{i}", tuple(p), rd)
    fm = MX0 + 8 + int((x / W_ + 0.85) / 1.7 * 30) + rd.randint(0, 8)      # yaqinlari oldin ketadi
    key(o, 1, loc=tuple(p), scale=1.0); key(o, fm, loc=tuple(p), scale=1.0)
    mid = lidline(x * 0.5 + IC.x * 0.5, off=0.0008)
    key(o, fm + 14, loc=tuple(mid), scale=0.9); key(o, fm + 26, loc=tuple(IC), scale=0.25); key(o, fm + 28, scale=0.001)
    gunk.append(o)
for o in gunk: vis(o, rng("stuck", "mix"), recursive=False)
# yog' bezlari (meybomiy) teshikchalari: pastki qovoq cheti bo'ylab nuqtalar, "yog'" da yonadi
gland_m = mat("meibom", (0.55, 0.38, 0.1), 0.4, emit=0.0, emit_col=(1.0, 0.65, 0.1))
gl_e = gland_m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
for f, v in ((1, 0.0), (F_YOG - 3, 0.0), (F_YOG + 2, 4.0), (F_YOG + 20, 1.2), (MX1, 0.8)):
    gl_e.default_value = v; gl_e.keyframe_insert("default_value", frame=f)
pores = []
for k in range(20):
    x = (-0.8 + 1.6 * k / 19) * W_
    p = lidline(x, off=0.0004) + V(0, 0, -0.00045)
    pores.append(sphere(f"meibom{k}", 0.00011, tuple(p), gland_m, sub=2, parent=eroot))
for o in pores: vis(o, rng("mix"), recursive=False)
drops = []
for i in range(24):
    oil = i % 2 == 1
    x = rd.uniform(-0.75, 0.8) * W_
    p0 = lidline(x, off=0.0005) + V(0, 0, -0.00045 if oil else 0.0)
    f0 = (F_YOG if oil else F_YOSH) + rd.randint(0, 14)
    o = sphere(f"{'oil' if oil else 'tear'}{i}", 0.00042 if oil else 0.0005, tuple(p0), oil_m if oil else blue_m, scale=(1.2, 0.8, 1.0), sub=3, parent=eroot)
    key(o, 1, loc=tuple(p0), scale=0.001); key(o, f0, loc=tuple(p0), scale=0.001); key(o, f0 + 4, scale=1.0)
    dur = 16 + int(abs(x - IC.x) / (2 * W_) * 26)
    mid = lidline(x * 0.4 + IC.x * 0.6, off=0.0008)
    key(o, f0 + 6, loc=tuple(p0)); key(o, f0 + 6 + dur // 2, loc=tuple(mid), scale=1.0)
    key(o, f0 + 6 + dur, loc=tuple(IC), scale=0.5); key(o, f0 + 8 + dur, scale=0.001)
    drops.append(o)
for o in drops: vis(o, rng("mix"), recursive=False)

# --- qobiq: ho'l yaltiroq to'p -> quruq, xira, yorilgan sariq qobiq ("dry") ---
crust_m = bpy.data.materials.new("crust"); crust_m.use_nodes = True
N = crust_m.node_tree.nodes; L = crust_m.node_tree.links; b = N["Principled BSDF"]
dry = value_node(crust_m, "dry", 0.0)
tcc = N.new("ShaderNodeTexCoord")
wnz = N.new("ShaderNodeTexNoise"); wnz.inputs["Scale"].default_value = 1500.0; wnz.inputs["Detail"].default_value = 4
L.new(tcc.outputs["Object"], wnz.inputs["Vector"])
vs_ = N.new("ShaderNodeVectorMath"); vs_.operation = "SCALE"; vs_.inputs[3].default_value = 0.00025; L.new(wnz.outputs["Color"], vs_.inputs[0])
va_ = N.new("ShaderNodeVectorMath"); va_.operation = "ADD"; L.new(tcc.outputs["Object"], va_.inputs[0]); L.new(vs_.outputs[0], va_.inputs[1])
vor = N.new("ShaderNodeTexVoronoi"); vor.feature = "DISTANCE_TO_EDGE"; vor.inputs["Scale"].default_value = 5200.0
L.new(va_.outputs[0], vor.inputs["Vector"])
crack = P.math_n(N, L, "SUBTRACT", 1.0, P.math_n(N, L, "DIVIDE", vor.outputs["Distance"], 0.05), clamp=True)
nzc = N.new("ShaderNodeTexNoise"); nzc.inputs["Scale"].default_value = 4000.0; nzc.inputs["Detail"].default_value = 6
L.new(tcc.outputs["Object"], nzc.inputs["Vector"])
cm1 = N.new("ShaderNodeMix"); cm1.data_type = "RGBA"; cm1.inputs[6].default_value = (0.95, 0.88, 0.62, 1); cm1.inputs[7].default_value = (0.86, 0.6, 0.14, 1)
L.new(dry, cm1.inputs["Factor"])
cm2 = N.new("ShaderNodeMix"); cm2.data_type = "RGBA"; cm2.blend_type = "MULTIPLY"
L.new(P.math_n(N, L, "MULTIPLY", P.math_n(N, L, "ADD", P.math_n(N, L, "MULTIPLY", crack, 0.8), P.math_n(N, L, "MULTIPLY", nzc.outputs["Fac"], 0.45)), dry), cm2.inputs["Factor"])
L.new(cm1.outputs[2], cm2.inputs[6]); cm2.inputs[7].default_value = (0.35, 0.2, 0.05, 1)
L.new(cm2.outputs[2], b.inputs["Base Color"])
L.new(P.math_n(N, L, "ADD", 0.04, P.math_n(N, L, "MULTIPLY", dry, 0.8)), b.inputs["Roughness"])
L.new(P.math_n(N, L, "MULTIPLY", P.math_n(N, L, "SUBTRACT", 1.0, dry), 0.55), b.inputs["Transmission Weight"])
L.new(P.math_n(N, L, "SUBTRACT", 1.0, dry), b.inputs["Coat Weight"])
b.inputs["IOR"].default_value = 1.4; b.inputs["Subsurface Weight"].default_value = 0.2; b.inputs["Subsurface Scale"].default_value = 0.0003
bpc = N.new("ShaderNodeBump"); bpc.inputs["Strength"].default_value = 1.0; bpc.inputs["Distance"].default_value = 0.0001
L.new(P.math_n(N, L, "MULTIPLY", P.math_n(N, L, "SUBTRACT", P.math_n(N, L, "MULTIPLY", nzc.outputs["Fac"], 0.5), crack), dry), bpc.inputs["Height"])
L.new(bpc.outputs[0], b.inputs["Normal"])
crust = sphere("crust", 0.0011, tuple(IC), crust_m, scale=(1.6, 0.75, 1.0), sub=4, parent=eroot)
noisy(crust, 0.00025, 0.0005)
crust.rotation_euler = (0, R(-15), 0)
CS = 1.0
def crust_k(f, s, d):
    key(crust, f, scale=(1.6 * s, 0.75 * s, 1.0 * s)); val_key(crust_m, "dry", f, d)
crust_k(1, 0.85, 1.0); crust_k(S["crust"][1], 0.85, 1.0)
crust_k(S["stuck"][0], 0.3, 0.0); crust_k(F_YOSH, 0.3, 0.0); crust_k(MX1, 1.05, 0.0)
crust_k(S["dry"][0], 1.05, 0.0); crust_k(F_QUR, 1.0, 0.25); crust_k(F_QAT + 4, 0.86, 1.0); crust_k(END, 0.85, 1.0)
interp(crust, "LINEAR"); interp(crust_m.node_tree, "LINEAR")
# ushoqlar (mayda quruq bo'laklar) pastki qovoq cheti bo'ylab
crumbs = []
for i in range(9):
    x = IC.x + 0.0008 + rd.uniform(0, 0.0035)
    p = lidline(x, closed=False, off=0.0005) + V(0, 0, rd.uniform(-0.0002, 0.0003))
    if i < 3: p = IC + V(rd.uniform(-0.0012, 0.0012), -0.0002, rd.uniform(-0.0009, 0.0007))
    o = sphere(f"crumb{i}", rd.uniform(0.00012, 0.00026), tuple(p), crust_m, scale=(1.3, 0.8, 1.0), sub=1, parent=eroot)
    noisy(o, 0.00006, 0.0001)
    key(o, 1, scale=1.0); key(o, S["crust"][1], scale=1.0); key(o, S["dry"][0], scale=0.001); key(o, F_USH + i, scale=0.001)
    key(o, F_USH + i + 3, scale=1.0)
    crumbs.append(o)
for o in [crust] + crumbs: vis(o, rng("crust", "stuck", "mix", "dry", "end"), recursive=False)
for o in crumbs: vis(o, rng("crust", "dry", "end"), recursive=False)
vis(eroot, MACR)
for o in [crust, menis] + crumbs + washp + gunk + pores + drops:
    pass
vis(mback, MACR)
# vis(eroot) bolalarni ham qayta yozadi: bolalarga alohida vis ni qayta chaqiramiz (CLAUDE.md tuzog'i)
vis(menis, rng("blink", "wash"))
for o in washp: vis(o, [S["wash"]], recursive=False)
for o in gunk: vis(o, rng("stuck", "mix"), recursive=False)
for o in pores + drops: vis(o, rng("mix"), recursive=False)
vis(crust, rng("crust", "stuck", "mix", "dry", "end"), recursive=False)
for o in crumbs: vis(o, rng("crust", "dry", "end"), recursive=False)

# ======================================================================
# 4) KAMERALAR
# ======================================================================
HEADB = HB.translation.copy()
def dirB(v): return HB.to_3x3() @ Vector(v)
def abs_cam(name, pts, tgt_pts, lens, fstop, clip=0.002):
    t = empty(name + "_t"); path_keys(t, tgt_pts)
    c = shot_cam(name, (0, 0, 0), t, lens, fstop, focus=t, clip=clip); path_keys(c, pts)
    return c
# 1 ILGAK: budilnik oldingi planda, Megan uyg'onadi — past burchak, tez oldinga
H0, H1 = S["hook"]
hkT = empty("hookT"); path_keys(hkT, [(H0, HEADB + V(0.1, 0, 0.0)), (H1, FACE_B + V(0, 0, 0.04))])
c = shot_cam("hook", (0, 0, 0), hkT, 16, 2.8, focus=hkT)
path_keys(c, [(H0, V(-0.2, 1.18, 0.86)), (F_WAKE, V(-0.5, 1.08, 0.86)), (H1, V(-0.86, 1.0, 0.86))])
lens_keys(c, [(H0, 18), (H1, 26)])
shake(c, H0, F_WAKE + 4, 0.006, seed=1, decay=True)
# 2 qobiq: makro ko'zga crash zoom -> ichki burchak
CR0, CR1 = S["crust"]; ICW = EL(IC)
c = abs_cam("crust", [(CR0, EL((0.012, -0.17, 0.03))), (CR0 + 7, EL((0.008, -0.058, 0.008))), (F_SARIQ, ICW + V(0.012, -0.038, 0.006)), (CR1, ICW + V(-0.006, -0.032, 0.004))],
            [(CR0, EL((0, -0.012, 0))), (CR0 + 7, EL((-0.002, -0.012, 0))), (F_SARIQ, ICW), (CR1, ICW)], 35, 16.0)
lens_keys(c, [(CR0, 30), (CR0 + 7, 48), (CR1, 55)]); shake(c, CR0 + 6, CR0 + 14, 0.002, seed=2)
# 3 tun: tepadan aylanib tushuvchi kran
DE0, DE1 = S["night"]
dT = at("deepT", HEADB + V(0.25, -0.35, -0.05))
c = shot_cam("night", (0, 0, 0), dT, 15, 4.0, focus=at("deepF", HEADB))
orbit(c, DE0, DE1, HEADB + V(0.25, -0.35, 0), 0.5, 0.35, -40, 50, 1.8, 1.3)  # shift ~2.6 m: z0 <= 1.85 (aks holda kamera shiftdan tepada)
lens_keys(c, [(DE0, 15), (DE1, 19)])
# 4 kunduz: stolda, past burchakdan yoy
AK0, AK1 = S["desk"]
HDK = HD.translation.copy()
akT = at("awakeT", HDK + V(0, -0.15, -0.25))
c = shot_cam("desk", (0, 0, 0), akT, 16, 4.0, focus=at("awakeF", HDK))
orbit(c, AK0, AK1, V(HDK.x, HDK.y - 0.2, 0), 1.1, 0.85, 40, 5, 0.32, 0.55)
# 5 pirpiratish: yon tomondan push-in
c = abs_cam("blink", [(B0, EL((0.034, -0.075, 0.012))), (B1, EL((0.016, -0.056, 0.004)))], [(B0, EL((0, -0.012, 0)))], 50, 16.0)
# 6 yuvish: shox parda yaqin, yonlama siljish
c = abs_cam("wash", [(WA0, EL((0.007, -0.062, 0.008))), (F_YUV, EL((-0.002, -0.055, 0.004))), (WA1, EL((-0.006, -0.052, 0.002)))],
            [(WA0, EL((0.0, -0.012, 0.0))), (F_YUV, EL((-0.003, -0.012, 0.0))), (WA1, EL((-0.006, -0.012, -0.0005)))], 48, 18.0)
lens_keys(c, [(WA0, 46), (WA1, 54)])
# 7 tun, uxlayotgan yuz: past burchakdan push-in
FA0, FA1 = S["sleep"]
c = shot_cam("sleep", (0, 0, 0), faceT, 40, 1.8, focus=faceT)
path_keys(c, [(FA0, FACE_B + dirB((0.05, -0.04, 0.42))), (FA1, FACE_B + dirB((0.03, -0.02, 0.25)))])
lens_keys(c, [(FA0, 38), (FA1, 50)])
# 8 yuvilmaydi: yopiq ko'zga crash zoom
ST0, ST1 = S["stuck"]
c = abs_cam("stuck", [(ST0, EL((0.02, -0.16, 0.035))), (ST0 + 7, EL((0.005, -0.058, 0.014))), (ST1, EL((-0.003, -0.05, 0.012)))],
            [(ST0, EL((0, -0.01, 0.0))), (ST1, EL((-0.002, -0.01, -0.0008)))], 30, 16.0)
lens_keys(c, [(ST0, 28), (ST0 + 7, 48), (ST1, 52)]); shake(c, F_YUVILM, F_YUVILM + 10, 0.0025, seed=8)
# 9 aralashish: burchak tomon yoy
c = abs_cam("mix", [(MX0, EL((0.022, -0.055, 0.018))), (F_BURCH, ICW + V(0.006, -0.038, 0.012)), (MX1, ICW + V(-0.004, -0.033, 0.009))],
            [(MX0, EL((0.0, -0.01, -0.0008))), (F_BURCH, ICW + V(0.001, 0, 0)), (MX1, ICW)], 50, 18.0)
lens_keys(c, [(MX0, 48), (MX1, 54)])
# 10 qurish: ekstremal makro, sekin aylanma (timelapse)
DR0, DR1 = S["dry"]
c = abs_cam("dry", [(DR0, ICW + V(0.006, -0.027, -0.004)), (F_QAT, ICW + V(0.0, -0.023, -0.005)), (DR1, ICW + V(-0.002, -0.02, -0.005))],
            [(DR0, ICW + V(0, 0, 0.0004)), (DR1, ICW + V(0, 0, 0.0004))], 55, 22.0)
shake(c, F_QAT, F_QAT + 6, 0.0008, seed=10)
# 11 yakun: ochilgan ko'z, tez orqaga
c = abs_cam("end", [(EN0, ICW + V(0.01, -0.04, 0.005)), (EN0 + 8, EL((0.004, -0.06, 0.006))), (END, EL((0.012, -0.12, 0.025)))],
            [(EN0, ICW), (EN0 + 8, EL((-0.003, -0.012, 0))), (END, EL((0, -0.012, 0)))], 50, 16.0)
lens_keys(c, [(EN0, 52), (END, 40)])
for n, cam in CAMS.items():
    for fc in fcurves(cam):
        for k in fc.keyframe_points:
            if k.interpolation == "BEZIER": k.interpolation = "LINEAR"
    for fc in fcurves(cam.data):
        for k in fc.keyframe_points: k.interpolation = "LINEAR"
for o in bpy.data.objects:
    if o.name.endswith("_t"):
        for fc in fcurves(o):
            for k in fc.keyframe_points: k.interpolation = "LINEAR"
for f, n in SHOTS:
    sc.timeline_markers.new(n, frame=f).camera = CAMS[n]
sc.camera = CAMS["hook"]
for o in room_objs: vis(o, REAL)

# ======================================================================
# 5) YORUG'LIK
# ======================================================================
w = bpy.data.worlds.new("world"); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes["Background"]
for f, n in SHOTS:
    rr_ = S[n]
    col, st = ((0.55, 0.7, 1.0), 0.35) if rr_ in DAY else (((0.01, 0.02, 0.05), 0.4) if rr_ in NIGHT else ((0.05, 0.04, 0.035), 0.3))
    bg.inputs[0].default_value = (*col, 1); bg.inputs[1].default_value = st
    bg.inputs[0].keyframe_insert("default_value", frame=f); bg.inputs[1].keyframe_insert("default_value", frame=f)
interp(w.node_tree, "CONSTANT")
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sc.collection.objects.link(sun)
sun.data.angle = R(1.5); sun.data.color = (1.0, 0.82, 0.6)
sun.rotation_mode = "QUATERNION"; sun.rotation_quaternion = V(-0.55, 0.75, -0.45).normalized().to_track_quat("-Z", "Y")
for f, e in lights_for(DAY, 6.0): sun.data.energy = e; sun.data.keyframe_insert("energy", frame=f)
interp(sun.data, "CONSTANT")
roomC = at("roomC", (-0.8, 0.2, 0.6))
area("day_window", (WC.x, Y0 + 0.25, 1.55), 1.2, (1.0, 0.9, 0.78), lights_for(DAY, 140.0), target=roomC, shape=(1.2, 1.1))
area("day_fill", (0.6, 1.2, 2.4), 2.0, (1.0, 0.92, 0.85), lights_for(DAY, 60.0), target=roomC)
area("face_day", tuple(FACE_B + V(0.7, -0.5, 0.6)), 0.5, (1.0, 0.9, 0.8), lights_for(rng("hook"), 12.0), target=faceT)
area("desk_key", tuple(HDK + V(0.6, -0.9, 0.7)), 0.8, (1.0, 0.9, 0.8), lights_for(rng("desk"), 45.0), target=akT)
SP2 = at("bedT", HEADB + V(0.3, -0.5, -0.1))
area("moon_key", (0.6, Y0 + 0.15, 2.0), 1.0, (0.5, 0.62, 1.0), lights_for(NIGHT, 55.0), target=SP2)
area("night_fill", (-0.4, 0.0, 2.5), 2.0, (0.35, 0.45, 0.85), lights_for(NIGHT, 2.5), target=at("nfT", (-0.6, -0.2, 0.4)))
area("face_night", tuple(FACE_B + V(0.5, -0.45, 0.45)), 0.4, (0.45, 0.6, 1.0), lights_for(rng("sleep"), 4.0), target=faceT)
# makro: tong (iliq), kunduz (neytral), tun (ko'k); "dry" da tundan tongga o'tadi
MT = empty("macroT", tuple(EL((0, -0.012, 0))))
MORN = rng("crust", "end"); MDAY = rng("blink", "wash"); MNIGHT = rng("stuck", "mix")
DRY0, DRY1 = S["dry"]
def mkeys(ranges, e, ramp=None):
    k = lights_for(ranges, e)
    if ramp: k = sorted(k + ramp)
    return k
lw = area("M_key_warm", tuple(EL((-0.12, -0.2, 0.16))), 0.18, (1.0, 0.86, 0.68),
          mkeys(MORN, 3.2, [(DRY0, 0.0), (F_QUR, 0.0), (DRY1, 3.2), (DRY1 + 1, 0.0)]), target=MT)
area("M_fill", tuple(EL((0.16, -0.18, -0.06))), 0.2, (0.95, 0.95, 1.0), lights_for(MORN + MDAY, 1.1), target=MT)
area("M_top", tuple(EL((0.02, -0.1, 0.2))), 0.1, (1.0, 0.97, 0.92), lights_for(MORN + MDAY, 1.4), target=MT)
area("M_key_day", tuple(EL((-0.1, -0.2, 0.14))), 0.18, (1.0, 0.97, 0.94), lights_for(MDAY, 3.2), target=MT)
lb = area("M_key_moon", tuple(EL((0.1, -0.2, 0.15))), 0.25, (0.3, 0.48, 1.0),
          mkeys(MNIGHT, 2.6, [(DRY0, 2.6), (F_QUR - 10, 2.6), (DRY1, 0.2), (DRY1 + 1, 0.0)]), target=MT)
area("M_rim_moon", tuple(EL((-0.08, 0.05, 0.12))), 0.15, (0.3, 0.5, 1.0), lights_for(MNIGHT + rng("dry"), 2.5), target=MT)
area("M_corner", tuple(ICW + V(0.03, -0.05, 0.04)), 0.05, (1.0, 0.95, 0.85), lights_for(rng("crust", "dry", "end"), 0.35), target=at("icT", ICW))
for l in (lw, lb):
    for fc in fcurves(l.data):
        for k in fc.keyframe_points:
            if DRY0 <= k.co.x < DRY1: k.interpolation = "LINEAR"

# ======================================================================
# 6) RENDER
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
