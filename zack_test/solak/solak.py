# Uyquda so'lak oqishi (ho'l yostiq) — Zack D. Films uslubida 27.8 s video (667 kadr, 24 fps, 9:16).
# Asos: zack_test/scene3.py + mixchar.py; yotoqxona falaj.py dan, rentgen tana/og'iz muzlash.py va falaj.py dan.
# Procedural yordamchilar: zack_test/burish/parts.py (quvur, impuls, rentgen)
# Assetlar: zack_test/tools/get_solak.sh ; kadr rejasi: STORYBOARD.md
# Render: OUT=/tmp/claude-0/frames/ SAMPLES=8 PCT=40 /tmp/claude-0/bvenv/bin/python -I zack_test/solak/solak.py --render
# Sinov:  FRAMES=20,60,300,420,640 PCT=35 OUT=/tmp/claude-0/test/ ... --render
import bpy, bmesh, math, sys, os, random
HERE = os.path.dirname(os.path.abspath(__file__))
ZT = os.path.dirname(HERE)
sys.path.insert(0, ZT); sys.path.insert(0, os.path.join(ZT, "burish"))
from mathutils import Vector, Matrix, Euler, Quaternion
import mixchar as mc

R = math.radians
V = lambda *a: Vector(a)
OUT = os.environ.get("OUT", "/tmp/claude-0/frames/")
PH = os.environ.get("PH_DIR", "/tmp/claude-0/assets/ph/")
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
import parts as P
P.VIEWPORT_OFF = True
sc = bpy.context.scene
sc.render.fps = 24
END = 667
sc.frame_start, sc.frame_end = 1, END

# ---------------- kadrlar (Whisper so'z vaqtlari, STORYBOARD.md) ----------------
SHOTS = [(1, "hook"), (32, "wet"), (72, "awk"), (106, "deep"), (167, "face"), (213, "awake"), (269, "xswal"),
         (322, "xsleep"), (374, "muscle"), (438, "mouth"), (487, "reflex"), (558, "gravity"), (619, "drip")]
S = {}
for i, (f, n) in enumerate(SHOTS):
    S[n] = (f, (SHOTS[i + 1][0] - 1) if i + 1 < len(SHOTS) else END)
def rng(*names): return [S[n] for n in names]
DAY = rng("hook", "wet", "awk", "awake")
NIGHT = rng("deep", "face", "mouth", "drip")
XDESK = rng("xswal")
XBED = rng("xsleep", "muscle", "reflex", "gravity")
XR = XDESK + XBED
REAL = DAY + NIGHT
DESK_R = rng("awake", "xswal")
F_WAKE = 16            # "uyg'on..." (0.42 s): boshini ko'taradi
F_SHAKE = 82           # "noqulay": boshini chayqaydi
F_YUT = 301            # "yutib"
F_RELAX = 423          # "bo'shashib"
F_OPEN = 461           # "ochilib"
F_IN = 568             # "ichkariga"
F_EMAS = 584           # "emas"
F_TORT = 595           # "tortishish"
F_DROP = 634           # tomchi uziladi
F_HIT = 641            # yostiqqa tegadi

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
mouth_in = sphere("mouth_dark", 0.02, (0, 0, 0), mat("mouth_dark_m", (0.09, 0.02, 0.02), 0.5), scale=(1.1, 0.55, 1.2), sub=3)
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
place(mroot, 1, tuple(MEG_BED)); place(mroot, S["awake"][0], tuple(MEG_DESK)); place(mroot, S["xsleep"][0], tuple(MEG_BED))
interp(mroot, "CONSTANT")
def strip(arm, act, start, repeat=1.0, speed=1.0):
    s = mc.add_strip(arm, act, start, repeat=repeat, speed=speed, blend=0, hold=False)
    s.blend_in = s.blend_out = 0; s.use_auto_blend = False
    return s
def span(act, n, speed=1.0): return n * speed / ((act.frame_range[1] - act.frame_range[0]) * 0.8)
SLEEP = A_("Laying_Sleeping.fbx"); TYPE = A_("Typing.fbx")
strip(meg, SLEEP, 1, repeat=span(SLEEP, S["awake"][0] + 1, 0.7), speed=0.7)
strip(meg, TYPE, S["awake"][0], repeat=span(TYPE, S["xsleep"][0] - S["awake"][0] + 1))
strip(meg, SLEEP, S["xsleep"][0], repeat=span(SLEEP, END - S["xsleep"][0] + 3, 0.6), speed=0.6)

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
pq(meg, "Neck", S["awk"][0], (28, 0, 0)); pq(meg, "Head", S["awk"][0], (14, 0, 0))
for i, f in enumerate(range(F_SHAKE, S["awk"][1] - 2, 5)):
    pq(meg, "Head", f, (14, (12 if i % 2 else -12) * (1 - i * 0.12), 0))
pq(meg, "Neck", S["awk"][1], (28, 0, 0)); pq(meg, "Head", S["awk"][1], (14, 0, 0))
pq(meg, "Neck", S["deep"][0], (0, 0, 0)); pq(meg, "Head", S["deep"][0], (0, 0, 0))
overlay(meg, "meg_overlay")
for fc in mc._fcurves(bpy.data.actions["meg_overlay"]):
    for k in fc.keyframe_points:
        if k.co.x == S["deep"][0]: k.interpolation = "CONSTANT"
for fc in mc._fcurves(bpy.data.actions["meg_overlay"]):
    pts = fc.keyframe_points
    for i in range(len(pts) - 1):
        if pts[i + 1].co.x == S["deep"][0]: pts[i].interpolation = "CONSTANT"

headE = child_of_bone("meg_head", meg, "Head")
mouth_in.parent = headE; mouth_in.location = (0, MOUTH_Y - 0.002, 0.122)
lipT = empty("lipT", tuple(LIPC), headE)
faceT = empty("faceT", (0, 0.06, 0.13), headE)
cornT = empty("cornT", tuple(CORNER), headE)
REF_BED, REF_DESK = 420, 290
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
val_key(pil_m, "wet", 1, float(os.environ.get("WET_R", 0.07))); val_key(pil_m, "wet", S["deep"][0], 0.0)
val_key(pil_m, "wet", F_HIT - 1, 0.0); val_key(pil_m, "wet", F_HIT + 1, 0.012); val_key(pil_m, "wet", END, 0.034)
for fc in mc._fcurves(pil_m.node_tree.animation_data.action):
    for k in fc.keyframe_points: k.interpolation = "CONSTANT" if k.co.x in (1, S["deep"][0]) else "LINEAR"

# --- haqiqiy so'lak (ip + tomchi), Head fazosida, gravitatsiya bo'ylab ---
sal_m = mat("saliva", (0.85, 0.92, 1.0), 0.02, trans=0.9, coat=1.0, ior=1.34, emit=0.15, emit_col=(0.7, 0.85, 1.0))
GDROP = (CW.z - PT - BUMP) + 0.004                              # burchakdan yostiqqa masofa (m)
salR = empty("salR", tuple(CORNER + Vector((0, 0, 0.004))), headE)
salR.rotation_mode = "QUATERNION"; salR.rotation_quaternion = (-G_H).to_track_quat("Z", "Y")   # mahalliy -Z = pastga
bead = sphere("sal_bead", 0.0035, (0, 0, 0), sal_m, scale=(1, 1, 1), sub=3, parent=salR)
bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.0011, depth=1.0, location=(0, 0, 0))
strand = bpy.context.object; strand.name = "sal_strand"; strand.data.materials.append(sal_m)
for v in strand.data.vertices: v.co.z -= 0.5                 # boshi 0 da, -Z ga cho'ziladi
for p_ in strand.data.polygons: p_.use_smooth = True
strand.parent = salR
drop = sphere("sal_drop", 0.003, (0, 0, 0), sal_m, scale=(1, 1, 1.3), sub=3, parent=salR)
MO0 = S["mouth"][0]; DR0 = S["drip"][0]
key(bead, 1, scale=0.01); key(bead, MO0, scale=0.3); key(bead, F_OPEN + 10, scale=0.7); key(bead, DR0, scale=1.0); key(bead, F_DROP, scale=1.15); key(bead, F_DROP + 3, scale=0.6)
key(strand, 1, scale=(1, 1, 0.0005)); key(strand, DR0, scale=(1, 1, 0.003)); key(strand, F_DROP, scale=(1, 1, GDROP * 0.55))
key(strand, F_DROP + 4, scale=(0.6, 0.6, GDROP * 0.7)); key(strand, F_HIT + 2, scale=(0.5, 0.5, GDROP)); key(strand, END, scale=(0.5, 0.5, GDROP))
key(drop, 1, loc=(0, 0, -0.002), scale=0.2); key(drop, DR0, loc=(0, 0, -0.003), scale=0.6)
key(drop, F_DROP, loc=(0, 0, -GDROP * 0.55), scale=1.0); key(drop, F_HIT, loc=(0, 0, -GDROP + 0.002), scale=1.0)
key(drop, F_HIT + 2, loc=(0, 0, -GDROP + 0.001), scale=(1.8, 1.8, 0.35)); key(drop, END, loc=(0, 0, -GDROP + 0.001), scale=(2.6, 2.6, 0.25))
for o in (bead, strand, drop): interp(o, "LINEAR")
jaw_key(1, 0.0); jaw_key(MO0, 0.35); jaw_key(F_OPEN - 2, 0.4); jaw_key(F_OPEN + 10, 1.0); jaw_key(END, 1.0)
REALDROOL = rng("mouth", "drip")
vis(salR, REALDROOL)

# ======================================================================
# 3) RENTGEN: shaffof Megan + og'iz ichi (Head fazosida: X chap, Y tepa, Z old; metr)
# ======================================================================
def xr_mat(name, col=(0.35, 0.75, 1.0), gl=1.1):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    out = N["Material Output"]; N.remove(N["Principled BSDF"])
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.35
    fac = P.math_n(N, L, "POWER", lw.outputs["Facing"], 1.6)
    em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*col, 1)
    L.new(P.math_n(N, L, "ADD", P.math_n(N, L, "MULTIPLY", fac, gl), 0.012), em.inputs["Strength"])
    tr = N.new("ShaderNodeBsdfTransparent")
    mx = N.new("ShaderNodeMixShader"); L.new(P.math_n(N, L, "ADD", P.math_n(N, L, "MULTIPLY", fac, 0.55), 0.04, clamp=True), mx.inputs[0])
    L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0])
    return m
xbody = xr_mat("xr_body")
ghosts = []
for o in mmeshes:
    if "Eyelash" in o.name or "Hair" in o.name: continue
    g = o.copy(); g.name = o.name + "_xray"; sc.collection.objects.link(g); g.animation_data_clear()
    for slot in g.material_slots: slot.link = "OBJECT"; slot.material = xbody
    ghosts.append(g)
for g in ghosts: vis(g, XR, recursive=False)
for o in mmeshes: vis(o, REAL, recursive=False)
SLEEPY = [(1, F_WAKE)] + rng("deep", "face", "mouth", "drip")
for lc in lidcaps: vis(lc, SLEEPY, recursive=False)
vis(mouth_in, REAL, recursive=False)

xin = empty("xin", (0, 0, 0), headE)                  # rentgen ichki qismlar ildizi
bone_m = mat("bone", (0.92, 0.9, 0.82), 0.4, emit=0.5, emit_col=(0.95, 0.95, 1.0), sss=0.2, sss_scale=0.002)
tooth_m = mat("tooth", (0.97, 0.96, 0.9), 0.15, coat=0.6, emit=0.6, emit_col=(1, 1, 1))
gum_m = mat("gum", (0.85, 0.32, 0.36), 0.35, sss=0.3, sss_scale=0.002, emit=0.3, emit_col=(1.0, 0.4, 0.45))
tng_m = mat("tongue", (0.9, 0.4, 0.45), 0.3, sss=0.4, sss_scale=0.003, coat=0.4, emit=0.4, emit_col=(1.0, 0.45, 0.5))
throat_m = mat("throat", (0.95, 0.5, 0.55), 0.3, alpha=0.45, emit=0.6, emit_col=(1.0, 0.45, 0.5))
# chaynov mushagi: "tense" 1 = qizil yonadi, 0 = bo'shashgan (oqish-pushti)
mus_m = bpy.data.materials.new("masseter"); mus_m.use_nodes = True
N = mus_m.node_tree.nodes; L = mus_m.node_tree.links; b = N["Principled BSDF"]
tense = value_node(mus_m, "tense", 0.0)
tcm = N.new("ShaderNodeTexCoord"); wm_ = N.new("ShaderNodeTexWave"); wm_.inputs["Scale"].default_value = 9.0; wm_.bands_direction = "Y"
wm_.inputs["Distortion"].default_value = 2.0; L.new(tcm.outputs["Object"], wm_.inputs["Vector"])
mc1 = N.new("ShaderNodeMix"); mc1.data_type = "RGBA"; mc1.inputs[6].default_value = (0.85, 0.55, 0.55, 1); mc1.inputs[7].default_value = (0.75, 0.05, 0.04, 1)
L.new(tense, mc1.inputs["Factor"])
mc2 = N.new("ShaderNodeMix"); mc2.data_type = "RGBA"; mc2.blend_type = "MULTIPLY"; L.new(P.math_n(N, L, "MULTIPLY", wm_.outputs["Fac"], 0.35), mc2.inputs["Factor"])
L.new(mc1.outputs[2], mc2.inputs[6]); mc2.inputs[7].default_value = (0.5, 0.3, 0.3, 1); L.new(mc2.outputs[2], b.inputs["Base Color"])
b.inputs["Emission Color"].default_value = (1.0, 0.08, 0.04, 1)
L.new(P.math_n(N, L, "ADD", P.math_n(N, L, "MULTIPLY", tense, 1.8), 0.25), b.inputs["Emission Strength"])
b.inputs["Roughness"].default_value = 0.4; b.inputs["Alpha"].default_value = 0.55
gland_m = mat("gland", (0.9, 0.6, 0.12), 0.4, sss=0.3, sss_scale=0.002, emit=0.0, emit_col=(1.0, 0.75, 0.2))
gl_n = gland_m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
def gland_glow(f, v): gl_n.default_value = v; gl_n.keyframe_insert("default_value", frame=f)
salx_m = mat("saliva_x", (0.3, 0.75, 1.0), 0.05, emit=2.2, emit_col=(0.25, 0.75, 1.0), coat=1.0)
gate_m = mat("gate", (0.2, 1.0, 0.5), 0.3, emit=0.0, emit_col=(0.15, 1.0, 0.45))
gate_n = gate_m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
def gate_glow(f, v): gate_n.default_value = v; gate_n.keyframe_insert("default_value", frame=f)

# jag' guruhi (bo'g'im atrofida aylanadi): pastki jag' suyagi, pastki tishlar, til
jaw = empty("jawR", tuple(HINGE_H), xin)
def JL(p): return tuple(Vector(p) - HINGE_H)          # Head fazosi -> jaw mahalliy
for sx in (1, -1):
    P.tube(f"mandible{sx}", [JL((0.056 * sx, 0.052, 0.035)), JL((0.054 * sx, 0.02, 0.04)), JL((0.05 * sx, -0.004, 0.05)),
                             JL((0.036 * sx, -0.009, 0.1)), JL((0.016 * sx, -0.011, 0.14)), JL((0.0, -0.012, 0.152))], 0.0042, bone_m, jaw)
def arch_teeth(prefix, y, parent, conv, down):
    for k in range(14):
        ang = math.radians(10 + (k + 0.5) / 14 * 160)
        x = 0.022 * math.cos(ang); z = 0.098 + 0.047 * math.sin(ang)
        front = math.sin(ang) > 0.93
        w, h = (0.0055, 0.009) if front else (0.0068, 0.0065)
        t = sphere(f"{prefix}{k}", 1.0, conv((x, y + (-h / 2 if down else h / 2), z)), tooth_m, scale=(w / 2, h / 2, 0.003 if front else 0.0045), sub=3, parent=parent)
        t.rotation_euler = (0, math.atan2(x, z - 0.098) , 0)
arch_teeth("utooth", MOUTH_Y + 0.004, xin, lambda p: p, True)
arch_teeth("ltooth", MOUTH_Y - 0.004, jaw, JL, False)
for nm_, y_, par_, conv_ in (("ugum", MOUTH_Y + 0.006, xin, lambda p: p), ("lgum", MOUTH_Y - 0.006, jaw, JL)):
    bpy.ops.mesh.primitive_torus_add(major_radius=1, minor_radius=0.12, major_segments=64, location=(0, 0, 0))
    g = bpy.context.object; g.name = nm_; g.scale = (0.023, 0.047, 0.03); g.rotation_euler = (R(90), 0, 0)
    g.data.materials.append(gum_m); g.data.shade_smooth(); g.parent = par_; g.location = conv_((0, y_, 0.098))
    bm = bmesh.new(); bm.from_mesh(g.data)          # faqat old yarmi (orqasi ochiq)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y < 0.1], context="VERTS"); bm.to_mesh(g.data); bm.free()
tngR = empty("tongueR", JL((0, MOUTH_Y - 0.012, 0.092)), jaw)
tng = sphere("tongue", 1.0, (0, 0, 0), tng_m, scale=(0.019, 0.0085, 0.038), sub=4, parent=tngR)
# chaynov mushaklari (ikki tomonda)
masseters = []
for sx in (1, -1):
    ms = sphere(f"masseter{sx}", 1.0, (0.06 * sx, 0.03, 0.058), mus_m, scale=(0.0065, 0.026, 0.015), sub=4, parent=xin)
    ms.rotation_euler = (R(-12), 0, 0); masseters.append(ms)
# so'lak bezlari: quloq oldi, jag' osti, til osti + yo'llari
glands = []
GL = [((0.068, 0.05, 0.042), 0.01), ((0.03, -0.008, 0.085), 0.0075), ((0.012, 0.007, 0.124), 0.0045)]
DUCT_END = [(0.024, MOUTH_Y + 0.004, 0.112), (0.005, MOUTH_Y - 0.01, 0.136), (0.007, MOUTH_Y - 0.009, 0.13)]
tex_g = bpy.data.textures.new("glandlump", "VORONOI"); tex_g.noise_scale = 0.004
ducts = []
duct_m = P.pulse_material("duct_m", (0.9, 0.75, 0.3), base_emit=0.3, pulse_col=(0.3, 0.8, 1.0), width=0.12)
for sx in (1, -1):
    for gi, ((gx, gy, gz), r_) in enumerate(GL):
        g = sphere(f"gland{sx}_{gi}", r_, (gx * sx, gy, gz), gland_m, scale=(0.8, 1.1, 1.0), sub=4, parent=xin)
        d = g.modifiers.new("lump", "DISPLACE"); d.texture = tex_g; d.strength = r_ * 0.35; d.show_viewport = False
        glands.append(g)
        e = DUCT_END[gi]; e = (e[0] * sx, e[1], e[2])
        mid = ((gx * sx + e[0]) / 2 + 0.004 * sx, (gy + e[1]) / 2, (gz + e[2]) / 2)
        ducts.append(P.tube(f"duct{sx}_{gi}", [(gx * sx, gy, gz), mid, e], 0.0012, duct_m, xin))
# tomoq (halqum -> qizilo'ngach) va yutish halqasi
THROAT = [(0, MOUTH_Y - 0.004, 0.07), (0, MOUTH_Y - 0.008, 0.04), (0, -0.01, 0.026), (0, -0.05, 0.02), (0, -0.1, 0.016), (0, -0.16, 0.012)]
throat = P.tube("throat", THROAT, 0.0085, throat_m, xin)
bpy.ops.mesh.primitive_torus_add(major_radius=0.0105, minor_radius=0.0016, location=(0, 0, 0))
gate = bpy.context.object; gate.name = "swallow_ring"; gate.data.materials.append(gate_m); gate.parent = xin
gate.location = (0, -0.006, 0.027); gate.rotation_euler = (R(80), 0, 0)
for p_ in gate.data.polygons: p_.use_smooth = True
# so'lak ko'lmagi (og'iz tubida, til oldida) — hajmi kalitlanadi
pool = sphere("sal_pool", 1.0, (0.0, MOUTH_Y - 0.008, 0.128), salx_m, scale=(0.012, 0.003, 0.01), sub=4, parent=xin)
xparts = [xin]
vis(xin, XR)

# ---- tomchilar: Head fazosidagi yo'llar ----
drops = []
def drop_path(o, pts):
    for f, p in pts: key(o, f, loc=tuple(p))
    interp(o, "LINEAR", "location")
def mkdrop(i, r=0.0022):
    d = sphere(f"xdrop{i}", r, (0, 0, 0), salx_m, sub=2, parent=xin); drops.append(d); return d
rd = random.Random(3)
POOL = Vector((0.0, MOUTH_Y - 0.007, 0.126))
TONGUE_BACK = Vector((0.0, MOUTH_Y - 0.002, 0.068))
TH = [Vector(p) for p in THROAT]
def ductp(k, sx, t):
    gi = k; (gx, gy, gz), _ = GL[gi]; e = DUCT_END[gi]
    a = Vector((gx * sx, gy, gz)); c = Vector((e[0] * sx, e[1], e[2])); m_ = (a + c) / 2 + Vector((0.004 * sx, 0, 0))
    return a.lerp(m_, t * 2) if t < 0.5 else m_.lerp(c, (t - 0.5) * 2)
XS0, XS1 = S["xswal"]
# uyg'oq: bezlardan og'izga -> "yutib" da til orqasiga -> tomoqdan pastga
for i in range(14):
    d = mkdrop(i); gi = i % 3; sx = 1 if i % 2 else -1
    f0 = XS0 + rd.randint(0, 16)
    pts = [(1, ductp(gi, sx, 0.0)), (f0, ductp(gi, sx, 0.0)), (f0 + 8, ductp(gi, sx, 1.0)),
           (f0 + 14, POOL + Vector((rd.uniform(-0.008, 0.008), rd.uniform(0, 0.003), rd.uniform(-0.006, 0.004))))]
    t0 = F_YUT + rd.randint(0, 3)
    pts += [(t0, pts[-1][1]), (t0 + 5, TONGUE_BACK + Vector((rd.uniform(-0.004, 0.004), 0, 0))), (t0 + 8, TH[1]), (t0 + 11, TH[2]),
            (t0 + 15, TH[3]), (t0 + 19, TH[4] + Vector((0, 0, rd.uniform(-0.003, 0.003)))), (XS1, TH[5])]
    drop_path(d, pts)
    key(d, 1, scale=0.01); key(d, f0, scale=0.01); key(d, f0 + 2, scale=1.0); key(d, XS1, scale=1.0); key(d, XS1 + 1, scale=0.01)
    interp(d, "CONSTANT", "scale")
# uxlaganda: bezlar sekin tomizadi -> ko'lmak -> "ichkariga" -> "emas" -> og'iz burchagi -> gravitatsiya bo'ylab tashqariga
RF0, RF1 = S["reflex"]; GV0, GV1 = S["gravity"]
OUTC = Vector(CORNER) + Vector((0.004, 0, 0.004))
for i in range(16):
    d = mkdrop(100 + i, 0.0024); gi = i % 3; sx = 1 if i % 2 else -1
    f0 = RF0 + 4 + rd.randint(0, 50)
    pp = POOL + Vector((rd.uniform(-0.009, 0.009), rd.uniform(0, 0.003), rd.uniform(-0.006, 0.004)))
    pts = [(1, ductp(gi, sx, 0.0)), (f0, ductp(gi, sx, 0.0)), (f0 + 12, ductp(gi, sx, 1.0)), (f0 + 20, pp)]
    if pts[-1][0] >= F_IN: pts = [(p0, p1) for p0, p1 in pts if p0 < F_IN - 1]; pts.append((F_IN - 1, pp))
    pts.append((F_IN + rd.randint(0, 3), pp))
    mid = TONGUE_BACK.lerp(pp, 0.4) + Vector((rd.uniform(-0.004, 0.004), 0, 0))
    pts.append((F_EMAS - 2, mid))
    pts.append((F_EMAS + 8, pp + Vector((0, 0.001, 0))))
    f_out = F_TORT + rd.randint(0, 14)
    pts.append((f_out, pp)); pts.append((f_out + 6, OUTC.lerp(pp, 0.4)))
    pts.append((f_out + 10, OUTC))
    pts.append((f_out + 22, OUTC + G_H * 0.05))
    drop_path(d, sorted(pts, key=lambda x: x[0]))
    key(d, 1, scale=0.01); key(d, f0, scale=0.01); key(d, f0 + 2, scale=1.0); key(d, f_out + 22, scale=0.9); key(d, f_out + 23, scale=0.01)
    interp(d, "CONSTANT", "scale")
for d in drops: vis(d, XR, recursive=False)
# ko'lmak hajmi
key(pool, 1, scale=(0.012, 0.003, 0.01)); key(pool, XS0, scale=(0.004, 0.0015, 0.004)); key(pool, F_YUT, scale=(0.011, 0.003, 0.009))
key(pool, F_YUT + 6, scale=(0.002, 0.001, 0.002)); key(pool, XS1, scale=(0.002, 0.001, 0.002))
key(pool, S["xsleep"][0], scale=(0.006, 0.002, 0.006)); key(pool, RF0, scale=(0.008, 0.0025, 0.008)); key(pool, F_IN, scale=(0.014, 0.004, 0.012))
key(pool, F_TORT, scale=(0.015, 0.0042, 0.013)); key(pool, GV1, scale=(0.009, 0.003, 0.009)); key(pool, END, scale=(0.009, 0.003, 0.009))
interp(pool, "LINEAR")
# til: "yutib" da tepaga va orqaga itaradi
key(tngR, 1, loc=JL((0, MOUTH_Y - 0.012, 0.092)), rot=(0, 0, 0)); key(tngR, F_YUT - 1, loc=JL((0, MOUTH_Y - 0.012, 0.092)), rot=(0, 0, 0))
key(tngR, F_YUT + 4, loc=JL((0, MOUTH_Y - 0.006, 0.088)), rot=(-14, 0, 0)); key(tngR, F_YUT + 12, loc=JL((0, MOUTH_Y - 0.012, 0.092)), rot=(0, 0, 0))
key(tngR, F_RELAX, loc=JL((0, MOUTH_Y - 0.012, 0.092)), rot=(0, 0, 0)); key(tngR, F_RELAX + 14, loc=JL((0, MOUTH_Y - 0.016, 0.086)), rot=(6, 0, 0))
# jag' ochiladi (rentgen), mushaklar bo'shashadi
MU0, MU1 = S["muscle"]
key(jaw, 1, rot=(0, 0, 0)); key(jaw, F_RELAX, rot=(0, 0, 0)); key(jaw, MU1, rot=(JAW_DEG, 0, 0)); key(jaw, END, rot=(JAW_DEG, 0, 0))
val_key(mus_m, "tense", 1, 0.25); val_key(mus_m, "tense", MU0, 0.35)
for k_, f in enumerate(range(MU0 + 4, F_RELAX - 2, 8)):
    val_key(mus_m, "tense", f, 1.0); val_key(mus_m, "tense", f + 4, 0.7)
val_key(mus_m, "tense", F_RELAX, 0.9); val_key(mus_m, "tense", MU1 - 2, 0.0); val_key(mus_m, "tense", END, 0.0)
for ms in masseters:
    key(ms, 1, scale=(0.0065, 0.026, 0.015)); key(ms, F_RELAX, scale=(0.0072, 0.025, 0.015)); key(ms, MU1, scale=(0.0055, 0.029, 0.014))
# bezlar yonadi, yutish halqasi: uyg'oq — kuchli, uxlaganda — sekin va xira
gland_glow(1, 0.3); gland_glow(XS0, 0.6); gland_glow(XS0 + 6, 3.0); gland_glow(XS1, 1.2)
gland_glow(RF0, 0.5); gland_glow(RF0 + 6, 2.2); gland_glow(RF1, 1.2); gland_glow(END, 0.6)
gate_glow(1, 0.3); gate_glow(F_YUT + 6, 0.5); gate_glow(F_YUT + 9, 6.0); gate_glow(F_YUT + 18, 0.6)
gate_glow(S["xsleep"][0], 0.15); gate_glow(RF0 + 2, 0.15); gate_glow(RF0 + 14, 1.6); gate_glow(RF0 + 34, 0.1); gate_glow(RF1 - 6, 0.6); gate_glow(RF1, 0.1)
gate_glow(F_EMAS - 1, 0.1); gate_glow(F_EMAS, 0.0); gate_glow(END, 0.0)
interp(gate_m.node_tree, "LINEAR"); interp(gland_m.node_tree, "LINEAR")
# "emas": halqa qizil chaqnaydi (alohida qizil halqa)
gate_r_m = mat("gate_red", (1, 0.03, 0.02), 0.3, emit=0.0, emit_col=(1.0, 0.03, 0.02))
gate_red = gate.copy(); gate_red.data = gate.data.copy(); gate_red.data.materials.clear(); gate_red.data.materials.append(gate_r_m)
sc.collection.objects.link(gate_red); gate_red.parent = xin; gate_red.scale = (1.15, 1.15, 1.15)
grn = gate_r_m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
for f, v_ in ((1, 0), (F_EMAS - 1, 0), (F_EMAS, 8.0), (F_EMAS + 4, 3.0), (F_EMAS + 8, 6.0), (F_TORT, 1.0), (GV1, 0.6)):
    grn.default_value = v_; grn.keyframe_insert("default_value", frame=f)
vis(gate_red, rng("gravity"), recursive=False)
# duktlar bo'ylab impuls (so'lak oqimi)
val_key(duct_m, "pos", 1, -0.2)
for a_, b_, step in ((XS0, XS1, 9), (RF0, GV1, 16)):
    f = a_
    while f < b_: val_key(duct_m, "pos", f, -0.15); val_key(duct_m, "pos", f + 8, 1.15); f += step
interp(duct_m.node_tree, "LINEAR")

# ======================================================================
# 4) KAMERALAR
# ======================================================================
HEADB = HB.translation.copy()
def dirB(v): return HB.to_3x3() @ Vector(v)          # Head fazosi yo'nalishi -> dunyo (yotganda)
# 1 ILGAK: budilnik oldingi planda, Megan uyg'onadi — past burchak, tez oldinga
H0, H1 = S["hook"]
hkT = empty("hookT"); path_keys(hkT, [(H0, HEADB + V(0.1, 0, 0.0)), (H1, FACE_B + V(0, 0, 0.04))])
c = shot_cam("hook", (0, 0, 0), hkT, 16, 2.8, focus=hkT)
path_keys(c, [(H0, V(-0.2, 1.18, 0.86)), (F_WAKE, V(-0.5, 1.08, 0.86)), (H1, V(-0.86, 1.0, 0.86))])
lens_keys(c, [(H0, 18), (H1, 26)])
shake(c, H0, F_WAKE + 4, 0.006, seed=1, decay=True)
# 2 ho'l dog': tepadan crash zoom
WE0, WE1 = S["wet"]
wT = at("wetT", WETC + V(0.02, 0, 0.0))
c = shot_cam("wet", (0, 0, 0), wT, 18, 2.4, focus=wT)
path_keys(c, [(WE0, WETC + V(0.45, -0.2, 1.1)), (WE0 + 6, WETC + V(0.16, -0.06, 0.42)), (WE1, WETC + V(0.12, -0.04, 0.32))])
lens_keys(c, [(WE0, 18), (WE0 + 6, 28), (WE1, 34)])
shake(c, WE0 + 5, WE0 + 14, 0.008, seed=2)
# 3 noqulay: yuzga yaqin plan
AW0, AW1 = S["awk"]
c = shot_cam("awk", (0, 0, 0), faceT, 45, 2.0, focus=faceT)
path_keys(c, [(AW0, FACE_B + V(0.42, -0.22, 0.12)), (AW1, FACE_B + V(0.34, -0.12, 0.16))])
shake(c, AW0, AW1, 0.004, seed=3, decay=False, step=2)
# 4 tun: tepadan aylanib tushuvchi kran
DE0, DE1 = S["deep"]
dT = at("deepT", HEADB + V(0.25, -0.35, -0.05))
c = shot_cam("deep", (0, 0, 0), dT, 15, 4.0, focus=at("deepF", HEADB))
orbit(c, DE0, DE1, HEADB + V(0.25, -0.35, 0), 0.5, 0.35, -40, 50, 2.3, 1.35)
lens_keys(c, [(DE0, 15), (DE1, 19)])
# 5 yumuq ko'zlar: past burchakdan push-in
FA0, FA1 = S["face"]
c = shot_cam("face", (0, 0, 0), faceT, 40, 1.8, focus=faceT)
path_keys(c, [(FA0, FACE_B + dirB((0.05, -0.04, 0.42))), (FA1, FACE_B + dirB((0.03, -0.02, 0.25)))])
lens_keys(c, [(FA0, 40), (FA1, 48)])
# 6 uyg'oq: stolda, past burchakdan yoy
AK0, AK1 = S["awake"]
HDK = HD.translation.copy()
akT = at("awakeT", HDK + V(0, -0.15, -0.25))
c = shot_cam("awake", (0, 0, 0), akT, 16, 4.0, focus=at("awakeF", HDK))
orbit(c, AK0, AK1, V(HDK.x, HDK.y - 0.2, 0), 1.1, 0.9, 35, 0, 0.32, 0.5)
# 7 rentgen yutish: yondan, push-in
xmT = empty("xmouthT", (0.0, -0.01, 0.075), headE)
c = shot_cam("xswal", (0, 0, 0), xmT, 32, 3.5, focus=xmT)
path_keys(c, [(XS0, hp((0.7, 0.02, 0.14), HD)), (F_YUT - 2, hp((0.55, 0.0, 0.1), HD)), (XS1, hp((0.5, -0.04, 0.08), HD))])
lens_keys(c, [(XS0, 30), (F_YUT - 2, 34), (XS1, 36)])
shake(c, F_YUT + 8, F_YUT + 20, 0.004, seed=7)
# 8 tun, rentgen karavotda: bosh atrofida aylanma
XL0, XL1 = S["xsleep"]
xhT = at("xheadT", hp((0, 0.02, 0.06)))
c = shot_cam("xsleep", (0, 0, 0), xhT, 24, 4.0, focus=xhT)
pts = []
for k in range(0, 9):
    t = k / 8; a = R(-60 + 120 * ease(t)); rr = 0.75 - 0.25 * t
    pts.append((int(XL0 + (XL1 - XL0) * t), hp((0, 0.02, 0.06)) + V(rr * math.cos(a) * 0.6, rr * math.sin(a) * 0.6 - 0.15, 0.55 - 0.15 * t)))
path_keys(c, pts)
# 9 mushaklar: yuqoridagi (o'ng) chaynov mushagiga yaqin
msT = empty("musT", (-0.03, 0.03, 0.065), headE)
c = shot_cam("muscle", (0, 0, 0), msT, 30, 3.2, focus=msT)
path_keys(c, [(MU0, hp((-0.62, 0.1, 0.3))), (F_RELAX, hp((-0.46, 0.06, 0.24))), (MU1, hp((-0.42, 0.04, 0.22)))])
lens_keys(c, [(MU0, 30), (F_RELAX, 34), (MU1, 36)])
# 10 og'iz ochiladi: makro, yon-pastdan
c = shot_cam("mouth", (0, 0, 0), lipT, 55, 2.8, focus=lipT)
path_keys(c, [(MO0, hp((0.09, -0.01, 0.75))), (S["mouth"][1], hp((0.07, 0.0, 0.58)))])
# 11 refleks sekinlashadi: profil (tepadan), tomoq va og'iz
xrT = empty("xrefT", (0, 0.005, 0.075), headE)
c = shot_cam("reflex", (0, 0, 0), xrT, 30, 4.0, focus=xrT)
path_keys(c, [(RF0, hp((-0.7, 0.02, 0.1))), (RF1, hp((-0.55, 0.03, 0.12)))])
lens_keys(c, [(RF0, 28), (RF1, 32)])
# 12a gravitatsiya: crash zoom og'izga
gvT = empty("gravT", (0.0, MOUTH_Y - 0.004, 0.11), headE)
c = shot_cam("gravity", (0, 0, 0), gvT, 30, 3.5, focus=gvT)
path_keys(c, [(GV0, hp((-0.7, 0.08, 0.35))), (F_IN, hp((-0.45, 0.05, 0.26))), (F_EMAS, hp((-0.4, 0.04, 0.24))),
              (F_TORT, hp((-0.36, 0.0, 0.26))), (GV1, hp((-0.3, -0.03, 0.3)))])
lens_keys(c, [(GV0, 28), (F_IN, 34), (GV1, 38)])
shake(c, F_EMAS, F_EMAS + 10, 0.006, seed=12)
# 12b tomchi yostiqqa: makro, keyin tez orqaga
drT = at("dripT", CW.lerp(V(CW.x, CW.y, PT + BUMP), 0.5))
c = shot_cam("drip", (0, 0, 0), drT, 60, 3.2, focus=drT)
path_keys(c, [(DR0, drT.location + V(0.42, -0.3, 0.06)), (F_HIT + 6, drT.location + V(0.36, -0.25, 0.07)),
              (END - 8, drT.location + V(0.4, -0.45, 0.35)), (END, drT.location + V(0.75, -0.85, 0.7))])
lens_keys(c, [(DR0, 50), (F_HIT + 6, 54), (END - 8, 40), (END, 24)])
for n, cam in CAMS.items():
    for fc in fcurves(cam):
        for k in fc.keyframe_points:
            if k.interpolation == "BEZIER": k.interpolation = "LINEAR"
    for fc in fcurves(cam.data):
        for k in fc.keyframe_points: k.interpolation = "LINEAR"
for f, n in SHOTS:
    sc.timeline_markers.new(n, frame=f).camera = CAMS[n]
sc.camera = CAMS["hook"]

# ---------------- ko'rinish: rentgen kadrlarida xona yo'q ----------------
for o in room_objs:
    vis(o, REAL)

# ======================================================================
# 5) YORUG'LIK
# ======================================================================
w = bpy.data.worlds.new("world"); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes["Background"]
for f, n in SHOTS:
    rr_ = S[n]
    col, st = ((0.55, 0.7, 1.0), 0.35) if rr_ in DAY else (((0.01, 0.02, 0.05), 0.4) if rr_ in NIGHT else ((0.003, 0.01, 0.03), 1.0))
    bg.inputs[0].default_value = (*col, 1); bg.inputs[1].default_value = st
    bg.inputs[0].keyframe_insert("default_value", frame=f); bg.inputs[1].keyframe_insert("default_value", frame=f)
interp(w.node_tree, "CONSTANT")
# tong: deraza orqali quyosh + iliq to'ldiruvchi
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sc.collection.objects.link(sun)
sun.data.angle = R(1.5); sun.data.color = (1.0, 0.82, 0.6)
sun.rotation_mode = "QUATERNION"; sun.rotation_quaternion = V(-0.55, 0.75, -0.45).normalized().to_track_quat("-Z", "Y")
for f, e in lights_for(DAY, 6.0): sun.data.energy = e; sun.data.keyframe_insert("energy", frame=f)
interp(sun.data, "CONSTANT")
roomC = at("roomC", (-0.8, 0.2, 0.6))
area("day_window", (WC.x, Y0 + 0.25, 1.55), 1.2, (1.0, 0.9, 0.78), lights_for(DAY, 140.0), target=roomC, shape=(1.2, 1.1))
area("day_fill", (0.6, 1.2, 2.4), 2.0, (1.0, 0.92, 0.85), lights_for(DAY, 60.0), target=roomC)
area("face_day", tuple(FACE_B + V(0.7, -0.5, 0.6)), 0.5, (1.0, 0.9, 0.8), lights_for(rng("hook", "wet", "awk"), 12.0), target=faceT)
area("desk_key", tuple(HDK + V(0.6, -0.9, 0.7)), 0.8, (1.0, 0.9, 0.8), lights_for(rng("awake"), 45.0), target=akT)
# tun: oy nuri, yuzga xira ko'k
SP2 = at("bedT", HEADB + V(0.3, -0.5, -0.1))
area("moon_key", (0.6, Y0 + 0.15, 2.0), 1.0, (0.5, 0.62, 1.0), lights_for(NIGHT, 55.0), target=SP2)
area("night_fill", (-0.4, 0.0, 2.5), 2.0, (0.35, 0.45, 0.85), lights_for(NIGHT, 2.5), target=at("nfT", (-0.6, -0.2, 0.4)))
area("face_night", tuple(FACE_B + V(0.5, -0.45, 0.45)), 0.4, (0.45, 0.6, 1.0), lights_for(rng("face", "mouth", "drip"), 4.0), target=faceT)
area("drip_rim", tuple(CW + V(-0.25, 0.3, 0.25)), 0.3, (0.7, 0.85, 1.0), lights_for(rng("mouth", "drip"), 6.0), target=drT)
area("wet_glint", tuple(WETC + V(-0.13, 0.03, 0.34)), 0.18, (1.0, 0.97, 0.92), lights_for(rng("wet"), 25.0), target=at("wgT", WETC))
area("wet_glint2", tuple(WETC + V(-0.35, 0.2, 0.25)), 0.25, (0.8, 0.9, 1.0), lights_for(rng("drip"), 8.0), target=at("wgT2", WETC))
# rentgen
area("X_rim", tuple(HEADB + V(-0.5, 0.5, 0.8)), 0.8, (0.3, 0.6, 1.0), lights_for(XBED, 12.0), target=headE)
area("X_rimD", tuple(HDK + V(-0.5, 0.5, 0.6)), 0.8, (0.3, 0.6, 1.0), lights_for(XDESK, 12.0), target=headE)
area("X_key", tuple(HEADB + V(0.6, -0.3, 0.9)), 0.6, (1.0, 0.92, 0.9), lights_for(XBED, 6.0), target=headE)
area("X_keyD", tuple(HDK + V(0.6, -0.5, 0.3)), 0.6, (1.0, 0.92, 0.9), lights_for(XDESK, 6.0), target=headE)
point("mouth_glow", (0, MOUTH_Y, 0.1), 0.01, (0.4, 0.8, 1.0), lights_for(XR, 0.08), parent=headE)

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
