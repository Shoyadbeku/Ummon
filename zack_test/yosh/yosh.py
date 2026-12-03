# Yig'laganda burun nega oqadi (ko'z yoshi kanali) — Zack D. Films uslubida 33.8 s video (811 kadr, 24 fps, 9:16).
# Kadr rejasi: STORYBOARD.md
# Asos: zack_test/scene3.py + mixchar.py, zack_test/ishqalash/ishqalash.py (xona, rentgen bosh, kamera yordamchilari),
# zack_test/yelim/eye.py (makro ko'z), zack_test/burish/parts.py (egri chiziqlar, quvurlar)
# Assetlar: zack_test/tools/get_yosh.sh
# Render: OUT=/tmp/claude-0/frames/ SAMPLES=8 PCT=40 /tmp/claude-0/bvenv/bin/python -I zack_test/yosh/yosh.py --render
# Sinov:  FRAMES=20,60,120,200,560 PCT=35 OUT=/tmp/claude-0/test/ ... --render
import bpy, math, sys, os, random, bmesh
HERE = os.path.dirname(os.path.abspath(__file__))
ZT = os.path.dirname(HERE)
sys.path.insert(0, ZT); sys.path.insert(0, os.path.join(ZT, "burish")); sys.path.insert(0, os.path.join(ZT, "qovoq"))
sys.path.insert(0, os.path.join(ZT, "yelim")); sys.path.insert(0, HERE)
from mathutils import Vector, Matrix, Euler, Quaternion
from mathutils.bvhtree import BVHTree
import mixchar as mc

R = math.radians
OUT = os.environ.get("OUT", "/tmp/claude-0/frames/")
PH = os.environ.get("PH_DIR", "/tmp/claude-0/assets/ph/")
BK = os.environ.get("BK_DIR", "/tmp/claude-0/assets/bk/")
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
import parts as P
import twitch as TW
import eye as EY
P.VIEWPORT_OFF = True
sc = bpy.context.scene
sc.render.fps = 24
END = 811
sc.frame_start, sc.frame_end = 1, END

# ---------------- kadrlar (ovoz so'zlariga bog'langan, STORYBOARD.md) ----------------
SHOTS = [(1, "hook"), (31, "tears"), (78, "nose"), (147, "xin"), (241, "corner"), (329, "drain"), (369, "route"),
         (437, "sob"), (473, "gland"), (527, "tunnel"), (604, "mucus"), (644, "drip"), (669, "fall"), (750, "half"),
         (781, "final")]
S = {}
for i, (f, n) in enumerate(SHOTS):
    S[n] = (f, (SHOTS[i + 1][0] - 1) if i + 1 < len(SHOTS) else END)
def rng(*names): return [S[n] for n in names]
ROOMN = ("hook", "nose", "sob", "drip", "fall")
XRN = ("xin", "route", "gland", "final")
MACN = ("tears", "corner", "drain")
TUNN = ("tunnel", "mucus")
DRN = ("half",)
ROOM = rng(*ROOMN); XR = rng(*XRN); MACR = rng(*MACN); TUNR = rng(*TUNN); DRR = rng(*DRN)
F_CANAL = 205       # "yashirin kanal"
F_MICRO = 289       # "mikroskopik"
F_HADDAN = 474      # "haddan tashqari"
F_TUSH = 588        # "tushadi" — tunneldan bo'shliqqa otilib chiqish
F_DET = 688         # tomchi burundan uziladi (sekinlashtirilgan)
F_YARMI = 750       # "yarmi"
F_ASLI = 788        # "aslida"
# ---------------- yordamchilar (qovoq.py dan) ----------------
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

def frames_vis(o, frames, lo=1, hi=END):
    """faqat berilgan kadrlarda ko'rinadi (chaqmoq/uchqun miltillashi)"""
    fs = set(frames)
    prev = None
    for f in range(lo, hi + 2):
        on = f in fs
        if on != prev:
            o.hide_render = not on; o.keyframe_insert("hide_render", frame=f); prev = on
    interp(o, "CONSTANT", "hide_render")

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

def plane(name, size, loc, m, rot=(0, 0, 0), parent=None):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0)); o = bpy.context.object
    o.name = name; o.scale = (size[0], size[1], 1); bpy.ops.object.transform_apply(scale=True); o.data.materials.append(m)
    o.location = loc; o.rotation_euler = [R(a) for a in rot]     # transform_apply joylashuvni ham mesh'ga yozib yuboradi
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

def child_of_bone(name, arm, bone, loc=(0, 0, 0)):
    e = empty(name)
    c = e.constraints.new("CHILD_OF"); c.target = arm; c.subtarget = "mixamorig:" + bone
    c.use_scale_x = c.use_scale_y = c.use_scale_z = False; c.inverse_matrix = Matrix.Identity(4)
    if any(loc): return empty(name + "_o", loc, e)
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

def area(name, loc, size, col, keys, target=None, cam_vis=False):
    l = bpy.data.objects.new(name, bpy.data.lights.new(name, "AREA")); sc.collection.objects.link(l)
    l.data.size = size; l.data.color = col; l.location = loc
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

# ---------------- rentgen / impuls materiallari (qovoq.py dan) ----------------
def xr_mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    out = N["Material Output"]; N.remove(N["Principled BSDF"])
    gl = value_node(m, "glow", 1.2)
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.35
    fac = P.math_n(N, L, "POWER", lw.outputs["Facing"], 1.6)
    em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.35, 0.75, 1.0, 1)
    L.new(P.math_n(N, L, "ADD", P.math_n(N, L, "MULTIPLY", fac, gl), 0.015), em.inputs["Strength"])
    tr = N.new("ShaderNodeBsdfTransparent")
    mx = N.new("ShaderNodeMixShader"); L.new(P.math_n(N, L, "ADD", P.math_n(N, L, "MULTIPLY", fac, 0.6), 0.04, clamp=True), mx.inputs[0])
    L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0])
    return m
def brain_mat2(name, glow=0.6):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    b = N["Principled BSDF"]; b.inputs["Subsurface Weight"].default_value = 0.5; b.inputs["Subsurface Scale"].default_value = 0.004
    b.inputs["Coat Weight"].default_value = 0.6; b.inputs["Coat Roughness"].default_value = 0.15; b.inputs["Roughness"].default_value = 0.4
    gl = value_node(m, "glow", glow); red = value_node(m, "red", 0.0)
    tc = N.new("ShaderNodeTexCoord"); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 30.0; nz.inputs["Detail"].default_value = 4
    L.new(tc.outputs["Object"], nz.inputs["Vector"])
    base = N.new("ShaderNodeMix"); base.data_type = "RGBA"; base.inputs[6].default_value = (0.78, 0.42, 0.45, 1); base.inputs[7].default_value = (0.92, 0.6, 0.6, 1)
    L.new(nz.outputs["Fac"], base.inputs["Factor"]); L.new(base.outputs[2], b.inputs["Base Color"])
    c2 = N.new("ShaderNodeMix"); c2.data_type = "RGBA"; c2.inputs[6].default_value = (1.0, 0.55, 0.65, 1); c2.inputs[7].default_value = (1.0, 0.04, 0.02, 1)
    L.new(red, c2.inputs["Factor"]); L.new(c2.outputs[2], b.inputs["Emission Color"])
    fl = P.math_n(N, L, "POWER", nz.outputs["Fac"], 4.0)
    L.new(P.math_n(N, L, "MULTIPLY", P.math_n(N, L, "ADD", fl, 0.15), gl), b.inputs["Emission Strength"])
    return m
def assign(root, m):
    for o in root.children_recursive:
        if o.type == "MESH": o.data.materials.clear(); o.data.materials.append(m)
def train_mat(name, col=(0.25, 0.55, 1.0), pcol=(0.6, 0.85, 1.0)):
    """egri bo'ylab impulslar poyezdi: 'count' ta impuls, 'phase' oshgan sari oldinga yuradi, 'amp' yorqinlik"""
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    b = N["Principled BSDF"]; b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = 0.35
    ua = N.new("ShaderNodeAttribute"); ua.attribute_name = "u"
    cnt = value_node(m, "count", 1.0); ph = value_node(m, "phase", -1.0); amp = value_node(m, "amp", 0.0); gl = value_node(m, "glow", 0.4)
    x = P.math_n(N, L, "FRACT", P.math_n(N, L, "SUBTRACT", P.math_n(N, L, "MULTIPLY", ua.outputs["Fac"], cnt), ph))
    d = P.math_n(N, L, "ABSOLUTE", P.math_n(N, L, "SUBTRACT", x, 0.5))
    p = P.math_n(N, L, "POWER", P.math_n(N, L, "SUBTRACT", 1.0, P.math_n(N, L, "DIVIDE", d, 0.12), clamp=True), 2.0)
    L.new(P.math_n(N, L, "ADD", P.math_n(N, L, "MULTIPLY", p, amp), gl), b.inputs["Emission Strength"])
    b.inputs["Emission Color"].default_value = (*pcol, 1)
    return m

def V(*a): return Vector(a)
def text_obj(name, body, loc, rot, size, m, parent=None):
    cu = bpy.data.curves.new(name, "FONT"); cu.body = body; cu.size = size; cu.align_x = "CENTER"; cu.align_y = "CENTER"
    cu.extrude = 0.00005; cu.space_line = 0.9
    o = bpy.data.objects.new(name, cu); sc.collection.objects.link(o); o.parent = parent
    o.location = loc; o.rotation_euler = [R(a) for a in rot]; cu.materials.append(m)
    return o
def ckey(idb, mode="CONSTANT", path=None): interp(idb, mode, path)
# ======================================================================
# 1) XONA (kechqurun): stol, noutbuk, lampa, divan, deraza (yelim.py dan)
# ======================================================================
room_objs = []
def R_(o): room_objs.append(o); return o
floor_m = pbr("floor", "laminate_floor_02", 0.5)
wall_m = pbr("wall", "painted_plaster_wall", 0.6, tint=(0.93, 0.86, 0.76))
X0, X1, Y0, Y1, HZ_ = -2.4, 2.4, -1.8, 2.6, 2.7
R_(plane("floor", (X1 - X0, Y1 - Y0), ((X0 + X1) / 2, (Y0 + Y1) / 2, 0), floor_m))
R_(box("ceil", (X1 - X0, Y1 - Y0, 0.05), ((X0 + X1) / 2, (Y0 + Y1) / 2, HZ_ + 0.025), mat("ceil_m", (0.9, 0.9, 0.88), 0.8)))
R_(box("wall_L", (0.1, Y1 - Y0, HZ_), (X0 - 0.05, (Y0 + Y1) / 2, HZ_ / 2), wall_m))
R_(box("wall_R", (0.1, Y1 - Y0, HZ_), (X1 + 0.05, (Y0 + Y1) / 2, HZ_ / 2), wall_m))
R_(box("wall_F", (X1 - X0, 0.1, HZ_), ((X0 + X1) / 2, Y1 + 0.05, HZ_ / 2), wall_m))
WX0, WX1, WZ0, WZ1 = -0.3, 1.5, 0.95, 2.25
R_(box("wall_B1", (WX0 - X0, 0.1, HZ_), ((X0 + WX0) / 2, Y0 - 0.05, HZ_ / 2), wall_m))
R_(box("wall_B2", (X1 - WX1, 0.1, HZ_), ((WX1 + X1) / 2, Y0 - 0.05, HZ_ / 2), wall_m))
R_(box("wall_B3", (WX1 - WX0, 0.1, WZ0), ((WX0 + WX1) / 2, Y0 - 0.05, WZ0 / 2), wall_m))
R_(box("wall_B4", (WX1 - WX0, 0.1, HZ_ - WZ1), ((WX0 + WX1) / 2, Y0 - 0.05, (WZ1 + HZ_) / 2), wall_m))
frame_m = mat("win_frame", (0.93, 0.93, 0.9), 0.4)
WC = Vector(((WX0 + WX1) / 2, Y0 - 0.05, (WZ0 + WZ1) / 2)); WW, WH = WX1 - WX0, WZ1 - WZ0
for nm, sz, off in (("wf_t", (WW + 0.04, 0.12, 0.05), (0, 0, WH / 2)), ("wf_b", (WW + 0.04, 0.2, 0.06), (0, 0.05, -WH / 2)),
                    ("wf_l", (0.05, 0.12, WH), (-WW / 2, 0, 0)), ("wf_r", (0.05, 0.12, WH), (WW / 2, 0, 0)),
                    ("wf_m", (0.04, 0.08, WH), (0, 0, 0))):
    R_(box(nm, sz, tuple(WC + Vector(off)), frame_m))
for x in (WX0 - 0.25, WX1 + 0.25):
    c_ = R_(box("curtain", (0.45, 0.06, 2.4), (x, Y0 + 0.08, 1.3), mat("curtain_m", (0.86, 0.8, 0.68), 0.9, sss=0.1)))
    d_ = c_.modifiers.new("wave", "WAVE"); d_.height = 0.04; d_.width = 0.12; d_.narrowness = 1; d_.use_y = False; d_.speed = 0
R_(box("baseboard", (X1 - X0, 0.03, 0.1), (0, Y1 - 0.015, 0.05), frame_m))
R_(box("baseboard2", (0.03, Y1 - Y0, 0.1), (X0 + 0.015, (Y0 + Y1) / 2, 0.05), frame_m))
# tashqarida: tungi shahar chiroqlari (derazadan ko'rinadi)
R_(plane("out_ground", (40, 30), (0, Y0 - 16, -0.3), mat("out_grass", (0.03, 0.05, 0.03), 0.9)))
rw = random.Random(3)
win_ms = [mat("citylight_w", (1.0, 0.75, 0.4), 0.5, emit=3.0), mat("citylight_b", (0.6, 0.75, 1.0), 0.5, emit=2.0)]
bld_m = mat("bld", (0.02, 0.022, 0.03), 0.8)
for i in range(7):
    x = -6 + i * 2.2 + rw.uniform(-0.4, 0.4); h = rw.uniform(4, 11); y = -12 - rw.uniform(0, 6)
    R_(box(f"bld{i}", (1.8, 1.5, h), (x, y, h / 2 - 0.3), bld_m))
    for k in range(rw.randint(5, 10)):
        R_(box(f"bwin{i}_{k}", (0.25, 0.02, 0.3), (x + rw.uniform(-0.7, 0.7), y + 0.76, rw.uniform(0.5, h - 0.5)), rw.choice(win_ms)))

DESK = Vector((0.6, -1.3, 0)); DESK_TOP = 0.715
R_(import_gltf(PH + "WoodenTable_01/WoodenTable_01.gltf", tuple(DESK), 0, (1.0, 1.1, 1.3)))
CHAIR0 = Vector((0.6, -0.5, 0))
R_(import_gltf(PH + "desk_lamp_arm_01/desk_lamp_arm_01.gltf", (1.25, -1.45, DESK_TOP), 200, 1.0))
lap_m = mat("lap_alu", (0.55, 0.56, 0.6), 0.3, metal=0.9)
key_m = mat("lap_keys", (0.03, 0.03, 0.035), 0.6)
LAP = Vector((0.6, -1.17, DESK_TOP))
R_(box("lap_base", (0.33, 0.23, 0.014), tuple(LAP + Vector((0, 0, 0.007))), lap_m, bevel=0.004))
R_(box("lap_kb", (0.28, 0.1, 0.002), tuple(LAP + Vector((0, -0.04, 0.0145))), key_m))
HINGE = LAP + Vector((0, -0.115, 0.014))
scr_par = R_(empty("scr_par", tuple(HINGE))); scr_par.rotation_euler = (R(-12), 0, 0)
box("lap_lid", (0.33, 0.008, 0.22), (0, -0.004, 0.11), lap_m, parent=scr_par, bevel=0.003)
screen_m = bpy.data.materials.new("screen"); screen_m.use_nodes = True
N = screen_m.node_tree.nodes; L = screen_m.node_tree.links; N.remove(N["Principled BSDF"])
tcs = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(tcs.outputs["Object"], sep.inputs[0])
lines = P.math_n(N, L, "GREATER_THAN", P.math_n(N, L, "SINE", P.math_n(N, L, "MULTIPLY", sep.outputs["Y"], 260.0)), 0.1)
nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.0
cmb = N.new("ShaderNodeCombineXYZ"); L.new(P.math_n(N, L, "MULTIPLY", sep.outputs["X"], 18.0), cmb.inputs[0])
L.new(P.math_n(N, L, "FLOOR", P.math_n(N, L, "MULTIPLY", sep.outputs["Y"], 41.0)), cmb.inputs[1]); L.new(cmb.outputs[0], nz.inputs["Vector"])
txt = P.math_n(N, L, "MULTIPLY", lines, P.math_n(N, L, "GREATER_THAN", nz.outputs["Fac"], 0.5))
emc = N.new("ShaderNodeMix"); emc.data_type = "RGBA"; emc.inputs[6].default_value = (0.92, 0.95, 1.0, 1); emc.inputs[7].default_value = (0.15, 0.2, 0.35, 1)
L.new(txt, emc.inputs["Factor"])
em = N.new("ShaderNodeEmission"); L.new(emc.outputs[2], em.inputs["Color"])
scr_on = value_node(screen_m, "on", 2.0); L.new(scr_on, em.inputs["Strength"])
L.new(em.outputs[0], N["Material Output"].inputs["Surface"])
scr = plane("lap_screen", (0.30, 0.19), (0, 0.0005, 0.115), screen_m, rot=(90, 0, 0), parent=scr_par)
scr.rotation_euler = (R(90), 0, R(180))
val_key(screen_m, "on", 1, 2.0)
ckey(screen_m.node_tree)
cer = [mat("cer_w", (0.9, 0.9, 0.88), 0.25, coat=0.6), mat("cer_r", (0.6, 0.06, 0.05), 0.3, coat=0.6), mat("cer_k", (0.03, 0.03, 0.03), 0.3, coat=0.6)]
coffee_m = mat("coffee", (0.05, 0.02, 0.008), 0.08)

# ======================================================================
# 2) MEGAN: tik turib yig'laydi (Sad_Idle asos, Crying ustidan)
# ======================================================================
def soften(meshes, rough=0.5):
    for o in meshes:
        for m in o.data.materials:
            if not m or not m.use_nodes: continue
            for n in m.node_tree.nodes:
                if n.type == "BSDF_PRINCIPLED":
                    for l in list(n.inputs["Specular IOR Level"].links): m.node_tree.links.remove(l)
                    n.inputs["Specular IOR Level"].default_value = 0.35
                    if "hair" not in m.name.lower():
                        for l in list(n.inputs["Roughness"].links): m.node_tree.links.remove(l)
                        n.inputs["Roughness"].default_value = rough
                    n.inputs["Coat Weight"].default_value = 0.0
mroot, meg, mmeshes = mc.load_character("meg", "Megan.fbx"); sc.render.fps = 24
soften(mmeshes, 0.45)
def A_(f, inplace=True):
    a = mc.load_action(f, inplace); sc.render.fps = 24; return a
def strip(arm, act, start, repeat=1.0, speed=1.0, src=None, bi=0, bo=0, rev=False):
    s = mc.add_strip(arm, act, start, repeat=repeat, speed=speed, blend=0, hold=False, src=src)
    s.use_auto_blend = False; s.blend_in = bi; s.blend_out = bo; s.use_reverse = rev
    return s
def span(act, n, src=None):
    a, b = src or act.frame_range
    return n / ((b - a) * 0.8)
def place(root, f, loc, rot=0.0):
    root.location = loc; root.rotation_euler = (0, 0, R(rot))
    for p in ("location", "rotation_euler"): root.keyframe_insert(p, frame=f)

MEG = Vector((-1.0, 0.45, 0.0))
place(mroot, 1, tuple(MEG), 0); ckey(mroot)
SAD = A_(os.environ.get("SADA", "Sad_Idle_3") + ".fbx")
strip(meg, SAD, 1, repeat=span(SAD, END + 2))
CRY = A_("Crying.fbx")
strip(meg, CRY, -16, src=(1, 75), bi=0, bo=8)                    # ilgak: qo'llar yuzda
strip(meg, CRY, S["sob"][0] - 22, src=(1, 80), bi=8, bo=8)       # qattiqroq yig'lash
for o in mmeshes: vis(o, ROOM, recursive=False)

headE = child_of_bone("meg_head", meg, "Head")
faceT = empty("faceT", (0.0, 0.07, 0.12), headE)
def wpos(o, f):
    sc.frame_set(f); bpy.context.view_layer.update(); return o.matrix_world.translation.copy()
FACE = {n: wpos(faceT, (a + b) // 2) for n, (a, b) in S.items()}

# yuz sirti (Head fazosida) -> ko'z yoshi izlari va tomchilar teri ustida yursin
def face_bvh(f=100):
    sc.frame_set(f); bpy.context.view_layer.update()
    body = next(o for o in mmeshes if o.name.endswith("Body"))
    dg = bpy.context.evaluated_depsgraph_get(); ev = body.evaluated_get(dg); me = ev.to_mesh()
    inv = headE.matrix_world.inverted() @ ev.matrix_world
    vs = [inv @ v.co for v in me.vertices]; ps = [tuple(p.vertices) for p in me.polygons]
    ev.to_mesh_clear()
    return BVHTree.FromPolygons(vs, ps)
FB = face_bvh()
def snap(x, y, off=0.0006):
    hit, nrm, _, _ = FB.ray_cast(Vector((x, y, 0.35)), Vector((0, 0, -1)))
    if hit is None: return Vector((x, y, 0.13)), Vector((0, 0, 1))
    if nrm.z < 0: nrm = -nrm
    return hit + nrm * off, nrm

class Path:
    """silliq poliliniya (Catmull-Rom), uzunlik bo'yicha parametr u: 0..1"""
    def __init__(self, pts, sub=8):
        pts = [Vector(p) for p in pts]; d = []
        for i in range(len(pts) - 1):
            p0 = pts[max(i - 1, 0)]; p1 = pts[i]; p2 = pts[i + 1]; p3 = pts[min(i + 2, len(pts) - 1)]
            for k in range(sub):
                t = k / sub
                d.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
        d.append(pts[-1]); self.p = d
        self.c = [0.0]
        for i in range(1, len(d)): self.c.append(self.c[-1] + (d[i] - d[i - 1]).length)
        self.L = self.c[-1]
    def at(self, u):
        s = max(0.0, min(1.0, u)) * self.L
        lo, hi = 0, len(self.c) - 1
        while hi - lo > 1:
            m = (lo + hi) // 2
            if self.c[m] <= s: lo = m
            else: hi = m
        seg = self.c[hi] - self.c[lo]; t = (s - self.c[lo]) / seg if seg > 0 else 0
        return self.p[lo].lerp(self.p[hi], t)

def run(o, path, t0, dur, step=2, s=1.0, ease_in=False, scale_axes=None):
    """o ob'ektini path bo'ylab t0..t0+dur kadrlarda yurgizadi; oldin/keyin ko'rinmaydi (scale 0)"""
    sz = scale_axes or (s, s, s)
    o.scale = (0, 0, 0); o.keyframe_insert("scale", frame=t0 - 1)
    o.scale = sz; o.keyframe_insert("scale", frame=t0)
    fs = list(range(t0, t0 + dur + 1, step))
    if fs[-1] != t0 + dur: fs.append(t0 + dur)
    for f in fs:
        u = (f - t0) / dur
        if ease_in: u = u * u
        o.location = path.at(u); o.keyframe_insert("location", frame=f)
    o.scale = (0, 0, 0); o.keyframe_insert("scale", frame=t0 + dur + 1)

def fix_interp(o):
    for fc in fcurves(o):
        mode = "CONSTANT" if fc.data_path in ("scale", "hide_render") else "LINEAR"
        for k in fc.keyframe_points: k.interpolation = mode

# ko'z yoshi va burun suyuqligi materiallari
def tear_mat(name, tint=(0.9, 0.97, 1.0), emit=0.0, ecol=(0.3, 0.6, 1.0)):
    m = P.water_material(name, tint, 0.03)
    b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Coat Weight"].default_value = 0.0
    if emit:
        b.inputs["Emission Color"].default_value = (*ecol, 1); b.inputs["Emission Strength"].default_value = emit
    return m
TEAR = tear_mat("tear", emit=0.04)
WET = mat("wet_trail", (0.75, 0.5, 0.45), 0.03, coat=1.0, alpha=0.3)
WET.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 1.0
SNOT = mat("snot", (0.85, 0.78, 0.62), 0.02, coat=1.0, trans=0.55)
FDROP = mat("fdrop", (0.85, 0.7, 0.66), 0.02, coat=1.0, trans=0.85)
face_fx = empty("face_fx", (0, 0, 0), headE)
# yonoqdagi ho'l izlar + dumalab tushadigan tomchilar
rt = random.Random(4)
for sx in (1, -1):
    pts = []
    for i in range(14):
        t = i / 13
        x = sx * (0.029 + 0.011 * math.sin(t * 2.2) + 0.002 * math.sin(t * 9)); y = 0.079 - 0.064 * t
        pts.append(snap(x, y, 0.0004)[0])
    tr = P.tube(f"tear_trail{sx}", [tuple(p) for p in pts], 0.0006, WET, face_fx, taper=[0.6 + 0.4 * math.sin(math.pi * min(1, i / 3)) if i < 3 else 1.0 - 0.5 * i / 13 for i in range(14)])
    tpath = Path([snap(p.x, p.y, 0.0014)[0] for p in pts])
    for k in range(4):
        d = P.droplet(f"tear_drop{sx}_{k}", (0, 0, 0), 0.0016, face_fx, FDROP, squash=0.5)
        t0 = 60 + k * 23 + rt.randint(0, 8)
        while t0 < END:
            dur = rt.randint(22, 34)
            run(d, tpath, t0, dur, step=2, ease_in=True); t0 += dur + rt.randint(30, 70)
        fix_interp(d)
# burun teshigidan oqish (Head fazosi): teshik ostida tomchi to'planadi, cho'ziladi, uziladi
NOS = Vector((0.0072, 0.0468, 0.1615))
lip_pts = [NOS + Vector((0, 0, 0))] + [snap(0.0072 - 0.0008 * i, 0.044 - 0.003 * i, 0.0005)[0] for i in range(1, 4)]
snot_trail = P.tube("snot_trail", [tuple(p) for p in lip_pts], 0.0007, WET, face_fx, taper=[1.0, 0.9, 0.7, 0.4])
P.tube_r(snot_trail, 1, 0.0); P.tube_r(snot_trail, 96, 0.0); P.tube_r(snot_trail, 112, 0.0007)
nd = P.droplet("nose_drop", (0, 0, 0), 0.0028, face_fx, SNOT, squash=1.0)
def nose_cycle(o, t_grow, t_fall, t_end):
    """tomchi o'sadi (t_grow..t_fall), cho'ziladi, uziladi va tushadi"""
    o.scale = (0, 0, 0); o.keyframe_insert("scale", frame=t_grow - 1)
    for f, s, sy in ((t_grow, 0.15, 1.0), (t_fall - 8, 0.9, 1.15), (t_fall, 1.0, 1.6)):
        o.scale = (s, s * sy, s); o.keyframe_insert("scale", frame=f)
        o.location = NOS + Vector((0, -0.0026 * s * sy, 0.0005)); o.keyframe_insert("location", frame=f)
    for f in range(t_fall + 1, t_end + 1):
        tt = (f - t_fall) / 24.0
        o.location = NOS + Vector((0, -0.0045 - 4.9 * tt * tt, 0.0015 * tt)); o.keyframe_insert("location", frame=f)
        o.scale = (0.85, 1.25, 0.85); o.keyframe_insert("scale", frame=f)
    o.scale = (0, 0, 0); o.keyframe_insert("scale", frame=t_end + 1)
nose_cycle(nd, 92, 118, 128)
nd2 = P.droplet("nose_drop2", (0, 0, 0), 0.0028, face_fx, SNOT, squash=1.0)
nose_cycle(nd2, 124, 140, 150)
nd3 = P.droplet("nose_drop3", (0, 0, 0), 0.0028, face_fx, SNOT, squash=1.0)
nose_cycle(nd3, 636, 660, 668)
for o in (nd, nd2, nd3): fix_interp(o)
# sekinlashtirilgan tushish (dunyo fazosida): burun ostida osilgan tomchi F_DET da uziladi
hang = P.droplet("hang_drop", (0, 0, 0), 0.0028, face_fx, SNOT, squash=1.0)
FA0, FA1 = S["fall"]
hang.scale = (0, 0, 0); hang.keyframe_insert("scale", frame=FA0 - 30)
for f, s, sy in ((FA0 - 29, 0.4, 1.0), (FA0, 0.95, 1.3), (F_DET, 1.05, 1.75)):
    hang.scale = (s, s * sy, s); hang.keyframe_insert("scale", frame=f)
    hang.location = NOS + Vector((0, -0.0026 * s * sy, 0.0005)); hang.keyframe_insert("location", frame=f)
hang.scale = (0, 0, 0); hang.keyframe_insert("scale", frame=F_DET + 1); fix_interp(hang)
sc.frame_set(F_DET); bpy.context.view_layer.update()
P_DET = (face_fx.matrix_world @ (NOS + Vector((0, -0.0048, 0.0005))))
fall = P.droplet("fall_drop", tuple(P_DET), 0.0029, None, SNOT, squash=1.0)
fall.scale = (0, 0, 0); fall.keyframe_insert("scale", frame=F_DET)
G_SLOW = 9.81 / 25.0                                       # ~5x sekinlashtirish (tomchi ~1.3 m tushadi, poldan pastga tushmasin)
for f in range(F_DET + 1, FA1 + 2):
    tt = (f - F_DET) / 24.0
    fall.location = P_DET + Vector((0, -0.01 * tt, -0.5 * G_SLOW * tt * tt)); fall.keyframe_insert("location", frame=f)
    w = 0.12 * math.exp(-tt * 1.5) * math.sin(tt * 30)
    fall.scale = (1 + w, 1 + w, 1.15 - w); fall.keyframe_insert("scale", frame=f)
fix_interp(fall)
for c_ in face_fx.children: vis(c_, ROOM, recursive=False)
vis(fall, [S["fall"]], recursive=False)
# ho'l yuz: ko'z atrofi va yonoqlar biroz yaltiraydi
for o in mmeshes:
    if o.name.endswith("Body"):
        for m in o.data.materials:
            for n in m.node_tree.nodes:
                if n.type == "BSDF_PRINCIPLED": n.inputs["Coat Weight"].default_value = 0.25; n.inputs["Coat Roughness"].default_value = 0.2

# ======================================================================
# 3) RENTGEN: shaffof Megan, bosh suyagi, ko'z olmalari, ko'z yoshi yo'llari
# ======================================================================
xbody = xr_mat("xr_body")
ghosts = []
for o in mmeshes:
    if "Eyelash" in o.name or "Sneakers" in o.name: continue
    g = o.copy(); g.name = o.name + "_xray"; sc.collection.objects.link(g)
    g.animation_data_clear()        # nusxa asl tananing hide_render harakatini ulashmasin
    for slot in g.material_slots: slot.link = "OBJECT"; slot.material = xbody
    ghosts.append(g)
for g in ghosts: vis(g, XR, recursive=False)
for o in mmeshes: vis(o, ROOM, recursive=False)
def bone_mat(name, glow=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    out = N["Material Output"]; N.remove(N["Principled BSDF"])
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.5
    fac = P.math_n(N, L, "POWER", lw.outputs["Facing"], 1.2)
    gl = value_node(m, "glow", glow)
    em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.82, 0.92, 1.0, 1)
    L.new(P.math_n(N, L, "ADD", P.math_n(N, L, "MULTIPLY", fac, gl), 0.05), em.inputs["Strength"])
    tr = N.new("ShaderNodeBsdfTransparent")
    mx = N.new("ShaderNodeMixShader"); L.new(P.math_n(N, L, "ADD", P.math_n(N, L, "MULTIPLY", fac, 0.55), 0.06, clamp=True), mx.inputs[0])
    L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0])
    return m
skullE = empty("skullE", (0, -0.012, 0.034), headE); skullE.rotation_euler = (R(-90), 0, 0); skullE.scale = (0.8,) * 3
_before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=BK + "49c13194_u.glb")
skm = bone_mat("xr_bone")
for o in [o for o in bpy.data.objects if o not in _before]:
    if o.type == "MESH" and o.name.startswith("Text"): bpy.data.objects.remove(o, do_unlink=True)
for o in [o for o in bpy.data.objects if o not in _before]:
    if o.parent is None: o.parent = skullE
    if o.type == "MESH": o.data.materials.clear(); o.data.materials.append(skm)
vis(skullE, XR)
EYES = []
for sx_, nm in ((1, "L"), (-1, "R")):
    c = empty(f"xeye{nm}", (sx_ * TW.EYE_H[0], TW.EYE_H[1], TW.EYE_H[2] - 0.0125), headE)
    b_, red_ = EY.build_eyeball(f"xeyeball{nm}", 0.0122, "human", c)
    b_.rotation_euler = (R(-90), 0, 0); EYES.append(c)
xeye_m = bpy.data.objects["xeyeballL"].data.materials[0]
for c in EYES:
    b_ = c.children[0]; b_.data.materials.clear(); b_.data.materials.append(xeye_m)
_bb = xeye_m.node_tree.nodes.get("Principled BSDF")
if _bb: _bb.inputs["Emission Color"].default_value = (1, 1, 1, 1); _bb.inputs["Emission Strength"].default_value = 0.35
for c in EYES: vis(c, XR)
# ko'z yoshi yo'llari (ikkala tomonda): bez -> ko'z ustidan -> teshikchalar -> kanalchalar -> xaltacha -> kanal -> burun tubi
lac = empty("lacrimal", (0, 0, 0), headE)
gland_m = bpy.data.materials.new("gland"); gland_m.use_nodes = True
_N = gland_m.node_tree.nodes; _b = _N["Principled BSDF"]
_b.inputs["Base Color"].default_value = (0.75, 0.85, 1.0, 1); _b.inputs["Roughness"].default_value = 0.3
_b.inputs["Emission Color"].default_value = (0.35, 0.7, 1.0, 1); _b.inputs["Emission Strength"].default_value = 1.2
duct_ms = []; gl_objs = []; FLOW = []
for sx in (1, -1):
    EC = Vector((sx * 0.033, 0.088, 0.1225))
    # bez: bo'lakchali ellipsoid
    g = empty(f"gland{sx}", (sx * 0.047, 0.1, 0.117), lac); gl_objs.append(g)
    rg = random.Random(10 + sx)
    for k in range(9):
        sphere(f"gland{sx}_{k}", rg.uniform(0.0026, 0.0038), (rg.uniform(-0.005, 0.005), rg.uniform(-0.002, 0.002), rg.uniform(-0.004, 0.004)), gland_m, sub=2, parent=g)
    def surf(ax, ay):          # ko'z old sirti ustidagi nuqta (burchaklar: ax chap-o'ng, ay tepa-past)
        d = Vector((math.sin(R(ax)) * sx, math.sin(R(ay)), 1.0)).normalized()
        return EC + d * 0.0142
    eye_pts = [Vector((sx * 0.044, 0.097, 0.124)), surf(38, 22), surf(20, 4), surf(0, -14), surf(-25, -12), surf(-45, -6)]
    PU = Vector((sx * 0.0215, 0.0905, 0.1305)); PL = Vector((sx * 0.0215, 0.0835, 0.13))
    SAC0 = Vector((sx * 0.0158, 0.094, 0.1235)); SAC1 = Vector((sx * 0.0158, 0.077, 0.1225))
    duct = [SAC1, Vector((sx * 0.0153, 0.068, 0.1235)), Vector((sx * 0.0135, 0.058, 0.1265)), Vector((sx * 0.011, 0.05, 0.13))]
    floor_ = [Vector((sx * 0.009, 0.047, 0.137)), Vector((sx * 0.0078, 0.046, 0.15)), Vector((sx * NOS.x, NOS.y, NOS.z))]
    m = train_mat(f"duct{sx}", col=(0.35, 0.65, 1.0), pcol=(0.6, 0.9, 1.0)); duct_ms.append(m)
    P.tube(f"canU{sx}", [tuple(PU), (sx * 0.0195, 0.0915, 0.128), tuple(SAC0 + Vector((0, -0.004, 0.001)))], 0.0007, m, lac)
    P.tube(f"canL{sx}", [tuple(PL), (sx * 0.0195, 0.0825, 0.1275), tuple(SAC0 + Vector((0, -0.007, 0.001)))], 0.0007, m, lac)
    P.tube(f"sac{sx}", [tuple(SAC0), tuple((SAC0 + SAC1) / 2 + Vector((sx * 0.0005, 0, 0))), tuple(SAC1)], 0.0027, m, lac, taper=[0.7, 1.0, 0.8])
    P.tube(f"nld{sx}", [tuple(p) for p in duct], 0.0017, m, lac)
    for p in (PU, PL):
        sphere(f"punct{sx}_{p.y:.3f}", 0.0011, tuple(p), gland_m, sub=2, parent=lac)
    FLOW.append(Path(eye_pts + [PL + Vector((0, 0, 0.0015)), PL, Vector((sx * 0.0195, 0.0825, 0.1275)), SAC0 + Vector((0, -0.007, 0.001)),
                                SAC1, *duct[1:], *floor_]))
# burun bo'shlig'i (pushti, shaffof) va shilliq qatlami (sariq-yashil)
def glow_mat(name, col, base=0.04, fac_mul=0.6, strength=1.2, blend=0.4):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    out = N["Material Output"]; N.remove(N["Principled BSDF"])
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = blend
    fac = P.math_n(N, L, "POWER", lw.outputs["Facing"], 1.5)
    gl = value_node(m, "glow", strength)
    em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*col, 1)
    L.new(P.math_n(N, L, "ADD", P.math_n(N, L, "MULTIPLY", fac, gl), 0.1), em.inputs["Strength"])
    tr = N.new("ShaderNodeBsdfTransparent")
    mx = N.new("ShaderNodeMixShader"); L.new(P.math_n(N, L, "ADD", P.math_n(N, L, "MULTIPLY", fac, fac_mul), base, clamp=True), mx.inputs[0])
    L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0])
    return m
nas_m = glow_mat("nasal", (1.0, 0.45, 0.5), strength=0.9)
muc_m = glow_mat("mucus_x", (0.85, 0.95, 0.25), base=0.15, strength=1.6)
for sx in (1, -1):
    sphere(f"nasal{sx}", 1.0, (sx * 0.0085, 0.058, 0.128), nas_m, scale=(0.0055, 0.016, 0.03), parent=lac)
    sphere(f"mucusx{sx}", 1.0, (sx * 0.0085, 0.0475, 0.135), muc_m, scale=(0.005, 0.0028, 0.022), parent=lac)
vis(lac, XR)
# oqayotgan tomchilar (ko'k nur)
drop_x = mat("xdrop", (0.4, 0.75, 1.0), 0.2, emit=4.0, emit_col=(0.35, 0.7, 1.0))
xdrops = []
rx = random.Random(21)
for si, path in enumerate(FLOW):
    n = 14
    for k in range(n):
        d = sphere(f"xdrop{si}_{k}", 0.0011, (0, 0, 0), drop_x, sub=2, parent=lac)
        t0 = S["xin"][0] - 60 + int(k * 110 / n) + rx.randint(0, 5)
        while t0 < END:
            dur = 110 if t0 < S["gland"][0] - 20 else 70
            run(d, path, t0, dur, step=2); t0 += dur + 2
        fix_interp(d); xdrops.append(d)
    # "haddan tashqari ko'p": bezdan sel
    for k in range(18):
        d = sphere(f"xgush{si}_{k}", 0.0009 + rx.uniform(0, 0.0005), (0, 0, 0), drop_x, sub=2, parent=lac)
        t0 = F_HADDAN + rx.randint(0, 50)
        sub = Path([path.at(0), path.at(0.06) + Vector((0, rx.uniform(-0.002, 0.002), rx.uniform(0, 0.003))), path.at(0.12),
                    path.at(0.2) + Vector((0, -0.002, 0.002)), path.at(0.27) + Vector((0, -0.012, 0.004)), path.at(0.27) + Vector((0, -0.04, 0.0))])
        run(d, sub, t0, rx.randint(18, 28), step=1, ease_in=True); fix_interp(d)
for o in lac.children_recursive:
    if o.name.startswith(("xdrop", "xgush")): vis(o, XR, recursive=False)
# bez urishi va kanal impulslari
for g in gl_objs:
    for f in range(1, END + 1, 1):
        if f in (1, F_HADDAN - 1) or (F_HADDAN <= f <= S["gland"][1] + 2 and f % 3 == 0) or (f >= S["final"][0] and f % 4 == 0):
            k = 1.0 if f < F_HADDAN else 1.25 + 0.2 * math.sin(f * 1.3)
            g.scale = (k,) * 3; g.keyframe_insert("scale", frame=f)
for m in duct_ms:
    val_key(m, "count", 1, 5.0); val_key(m, "glow", 1, 0.5); val_key(m, "amp", 1, 0.0); val_key(m, "phase", 1, 0.0)
    val_key(m, "glow", F_CANAL - 1, 0.5); val_key(m, "glow", F_CANAL + 6, 2.5); val_key(m, "amp", F_CANAL, 0.0); val_key(m, "amp", F_CANAL + 10, 8.0)
    val_key(m, "phase", END, -(END - 1) / 14.0)
    val_key(m, "glow", S["final"][0], 2.5); val_key(m, "glow", F_ASLI + 4, 6.0); val_key(m, "amp", F_ASLI + 4, 20.0)
    for fc in mc._fcurves(m.node_tree.animation_data.action):
        for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
_b.inputs["Emission Strength"].keyframe_insert("default_value", frame=1)
_b.inputs["Emission Strength"].default_value = 1.2; _b.inputs["Emission Strength"].keyframe_insert("default_value", frame=F_HADDAN - 1)
_b.inputs["Emission Strength"].default_value = 4.0; _b.inputs["Emission Strength"].keyframe_insert("default_value", frame=F_HADDAN + 3)

# ======================================================================
# 4) MAKRO KO'Z (real o'lcham): yosh tomchisi, ichki burchakdagi teshikchalar (punktumlar)
#    ko'z mahalliy o'qlari: X = o'ng (kadrda), Z = tepa, -Y = kameraga; ichki burchak x = -W
# ======================================================================
MAC = V(0.0, 30.0, 1.2)
eye = EY.build_eye("meye", tuple(MAC), states={"squint": (0.8, 0.95)})
LS = eye["shape"]; eroot = eye["root"]; W_ = LS.W
EY.set_key(eye, "squint", 1, 0.0)
eye["red"].outputs[0].default_value = 0.6; eye["red"].outputs[0].keyframe_insert("default_value", frame=1)
bskin = mat("macro_skin", (0.56, 0.33, 0.25), 0.5, sss=0.3)
bskin.node_tree.nodes["Principled BSDF"].inputs["Subsurface Scale"].default_value = 0.002
mback = plane("macro_back", (0.5, 0.5), tuple(MAC + V(0, -0.0045, 0)), bskin, rot=(90, 0, 0))
def EL(p): return MAC + Vector(p)
def lowlid(x, dz=0.0, lift=0.00022):
    z = LS.margin(x, False, 1.0, 1.0) + dz
    return Vector((x, LS.depth(x, z) - lift, z))
def uplid(x, dz=0.0, lift=0.00022):
    z = LS.margin(x, True, 1.0, 1.0) + dz
    return Vector((x, LS.depth(x, z) - lift, z))
# ko'z yoshi ko'li (menisk) pastki qovoq chetida
men = P.tube("meniscus", [tuple(lowlid(-W_ * 0.92 + W_ * 1.84 * i / 15, 0.00025, 0.0003)) for i in range(16)], 0.00034, TEAR, eroot,
             taper=[0.5] + [1.0] * 14 + [0.5])
# teshikchalar (papilla + qora teshik)
pap_m = mat("papilla", (0.72, 0.36, 0.34), 0.25, sss=0.4)
hole_m = mat("punct_hole", (0.004, 0.002, 0.002), 0.6)
PX = -W_ + 0.0021
PUN = {}
for nm, fn, sgn in (("up", uplid, 1), ("lo", lowlid, -1)):
    c = fn(PX, 0.0, -0.0001)
    pp = sphere(f"papilla_{nm}", 0.00042, tuple(c), pap_m, scale=(1, 0.8, 0.75), sub=3, parent=eroot)
    h = sphere(f"punct_{nm}", 0.00015, tuple(c + Vector((0, -0.00028, sgn * -0.0001))), hole_m, scale=(1.0, 0.35, 0.75), sub=3, parent=eroot)
    PUN[nm] = c
# 2-kadr: tomchi to'lib, toshib, yonoqqa dumalaydi
TE0, TE1 = S["tears"]
bead = P.droplet("bead", (0, 0, 0), 0.0019, eroot, FDROP, squash=0.75)
BX = 0.0018
for f, s in ((TE0 - 10, 0.25), (TE0, 0.45), (TE0 + 14, 0.85), (TE0 + 20, 1.0)):
    bead.scale = (s * 1.25, s, s * 0.85); bead.keyframe_insert("scale", frame=f)
    bead.location = lowlid(BX, -0.0012 * s, 0.0011 * s); bead.keyframe_insert("location", frame=f)
for f in range(TE0 + 21, TE1 + 2):
    tt = (f - TE0 - 20) / 24.0; dz = 0.0012 + 0.016 * tt * tt + 0.002 * tt
    z = LS.margin(BX, False, 1, 1) - dz; x = BX + 0.0008 * tt
    bead.location = Vector((x, LS.depth(x, z) - 0.0011, z)); bead.keyframe_insert("location", frame=f)
    bead.scale = (1.0, 1.1, 1.0 + 0.3 * min(1, tt)); bead.keyframe_insert("scale", frame=f)
fix_interp(bead)
btrail = P.tube("bead_trail", [tuple(lowlid(BX + 0.0001 * i, -0.0004 - 0.0021 * i, 0.00025)) for i in range(8)], 0.0005, TEAR, eroot,
                taper=[1.0, 0.95, 0.9, 0.85, 0.8, 0.75, 0.7, 0.6])
P.tube_r(btrail, 1, 0.0); P.tube_r(btrail, TE0 + 24, 0.0); P.tube_r(btrail, TE0 + 40, 0.0005)
# 6-kadr: tomchilar menisk bo'ylab ichki burchakka oqib, pastki teshikka so'riladi
DR0, DR1 = S["drain"]
rd = random.Random(5)
for k in range(7):
    d = P.droplet(f"sip{k}", (0, 0, 0), 0.00042 + rd.uniform(0, 0.00012), eroot, TEAR, squash=0.7)
    x0 = -W_ * 0.2 + rd.uniform(-0.001, 0.003)
    pth = Path([lowlid(x0, 0.0002, 0.00045), lowlid(-W_ * 0.5, 0.0002, 0.00045), lowlid(PX + 0.0012, 0.0001, 0.0004), PUN["lo"] + Vector((0, 0.0001, -0.0001))])
    t0 = DR0 - 18 + k * 7
    dur = 34
    run(d, pth, t0, dur, step=1, ease_in=True)
    for f, s in ((t0 + dur - 4, 1.0), (t0 + dur, 0.1)):
        d.scale = (s,) * 3; d.keyframe_insert("scale", frame=f)
    fix_interp(d)
for o in (eroot, mback): vis(o, MACR)

# ======================================================================
# 5) KANAL ICHI (10x+ katta "uchish" dunyosi) va BURUN BO'SHLIG'I
# ======================================================================
TUN = V(0.0, -40.0, 3.0)
muco = bpy.data.materials.new("mucosa"); muco.use_nodes = True
N = muco.node_tree.nodes; L = muco.node_tree.links; b = N["Principled BSDF"]
tc = N.new("ShaderNodeTexCoord"); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 6.0; nz.inputs["Detail"].default_value = 6
L.new(tc.outputs["Object"], nz.inputs["Vector"])
cr = N.new("ShaderNodeMix"); cr.data_type = "RGBA"; cr.inputs[6].default_value = (0.55, 0.12, 0.14, 1); cr.inputs[7].default_value = (0.9, 0.38, 0.4, 1)
L.new(nz.outputs["Fac"], cr.inputs["Factor"]); L.new(cr.outputs[2], b.inputs["Base Color"])
b.inputs["Roughness"].default_value = 0.35; b.inputs["Coat Weight"].default_value = 1.0; b.inputs["Coat Roughness"].default_value = 0.04
b.inputs["Subsurface Weight"].default_value = 0.4; b.inputs["Subsurface Scale"].default_value = 0.05
vor = N.new("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 14.0; L.new(tc.outputs["Object"], vor.inputs["Vector"])
bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.35; L.new(P.math_n(N, L, "ADD", vor.outputs["Distance"], nz.outputs["Fac"]), bp.inputs["Height"])
L.new(bp.outputs[0], b.inputs["Normal"])
tun_pts = [TUN + V(0, 0, 0), TUN + V(0.25, 0.1, -1.0), TUN + V(-0.1, 0.35, -2.0), TUN + V(-0.35, 0.1, -3.0), TUN + V(0.0, -0.1, -4.0),
           TUN + V(0.1, 0.0, -4.6)]
TPATH = Path(tun_pts)
cu = bpy.data.curves.new("tunnel", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.34; cu.bevel_resolution = 10; cu.use_fill_caps = False
sp = cu.splines.new("POLY"); dense = [TPATH.at(i / 80) for i in range(81)]; sp.points.add(len(dense) - 1)
for i, p in enumerate(dense): sp.points[i].co = (*p, 1)
tun = bpy.data.objects.new("tunnel", cu); sc.collection.objects.link(tun)
bpy.context.view_layer.objects.active = tun; tun.select_set(True); bpy.ops.object.convert(target="MESH")
tun = bpy.context.object; tun.data.materials.append(muco)
for p in tun.data.polygons: p.use_smooth = True
tx = bpy.data.textures.new("tun_folds", "CLOUDS"); tx.noise_scale = 0.25
dm = tun.modifiers.new("folds", "DISPLACE"); dm.texture = tx; dm.strength = 0.08; dm.texture_coords = "GLOBAL"
# bo'shliq (burun bo'shlig'i): ichidan ko'rinadigan katta "g'or"
CAV = TUN + V(0.1, 0.0, -5.6)
bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=1.0, location=tuple(CAV))
cav = bpy.context.object; cav.name = "cavity"; cav.scale = (1.6, 2.2, 1.1); cav.data.materials.append(muco)
for p in cav.data.polygons: p.use_smooth = True
d2 = cav.modifiers.new("folds", "DISPLACE"); d2.texture = tx; d2.strength = 0.25; d2.texture_coords = "GLOBAL"
# tunnel og'zi uchun shiftda teshik
bo = cav.modifiers.new("hole", "BOOLEAN"); hole = cyl("cav_hole", 0.33, 1.0, tuple(CAV + V(0, 0, 1.05)), muco); bo.object = hole; hole.hide_render = True
# shilliq hovuzi: sariq-yashil, tomchilar tushgan joyda ko'k aralashadi ("mix" qiymati)
mucus = bpy.data.materials.new("mucus"); mucus.use_nodes = True
N = mucus.node_tree.nodes; L = mucus.node_tree.links; b = N["Principled BSDF"]
b.inputs["Roughness"].default_value = 0.08; b.inputs["Transmission Weight"].default_value = 0.35; b.inputs["IOR"].default_value = 1.36
b.inputs["Subsurface Weight"].default_value = 0.6; b.inputs["Subsurface Scale"].default_value = 0.1; b.inputs["Coat Weight"].default_value = 1.0
tc = N.new("ShaderNodeTexCoord"); wv = N.new("ShaderNodeTexNoise"); wv.inputs["Scale"].default_value = 2.5; wv.inputs["Distortion"].default_value = 6.0
L.new(tc.outputs["Object"], wv.inputs["Vector"])
mixv = value_node(mucus, "mix", 0.0)
mk = P.math_n(N, L, "MULTIPLY", P.math_n(N, L, "GREATER_THAN", wv.outputs["Fac"], 0.52), mixv)
cm_ = N.new("ShaderNodeMix"); cm_.data_type = "RGBA"; cm_.inputs[6].default_value = (0.72, 0.78, 0.18, 1); cm_.inputs[7].default_value = (0.15, 0.5, 1.0, 1)
L.new(mk, cm_.inputs["Factor"]); L.new(cm_.outputs[2], b.inputs["Base Color"])
b.inputs["Emission Color"].default_value = (0.2, 0.55, 1.0, 1); L.new(P.math_n(N, L, "MULTIPLY", mk, 1.5), b.inputs["Emission Strength"])
mb = bpy.data.metaballs.new("mucus_mb"); mb.resolution = 0.06; mb.render_resolution = 0.035
pool = bpy.data.objects.new("mucus_pool", mb); sc.collection.objects.link(pool); pool.location = tuple(CAV + V(0, 0, -0.95))
rm = random.Random(9)
for k in range(16):
    e = mb.elements.new(); e.co = (rm.uniform(-0.9, 0.9), rm.uniform(-1.2, 1.2), rm.uniform(-0.05, 0.12)); e.radius = rm.uniform(0.35, 0.6)
    e.stiffness = 2.0
mb.materials.append(mucus)
val_key(mucus, "mix", 1, 0.0); val_key(mucus, "mix", S["mucus"][0] + 6, 0.0); val_key(mucus, "mix", S["mucus"][1], 1.0)
# tunnel tomchilari (kameradan tezroq) va bo'shliqqa tushadigan oqim
TDROP = tear_mat("tdrop", tint=(0.8, 0.92, 1.0), emit=0.6, ecol=(0.3, 0.6, 1.0))
TU0, TU1 = S["tunnel"]; MU0, MU1 = S["mucus"]
rtn = random.Random(17)
for k in range(26):
    off = Vector((rtn.uniform(-0.18, 0.18), rtn.uniform(-0.18, 0.18), 0))
    d = P.droplet(f"tdrop{k}", (0, 0, 0), rtn.uniform(0.04, 0.09), None, TDROP, squash=0.8)
    pth = Path([p + off for p in tun_pts] + [CAV + V(rtn.uniform(-0.6, 0.6), rtn.uniform(-0.6, 0.6), -0.9)])
    t0 = TU0 - 40 + k * 4
    run(d, pth, t0, rtn.randint(55, 75), step=2, ease_in=False)
    fix_interp(d); vis(d, TUNR)
for k in range(22):                                   # bo'shliqda: tunnel og'zidan hovuzga tomchilar
    d = P.droplet(f"cdrop{k}", (0, 0, 0), rtn.uniform(0.05, 0.1), None, TDROP, squash=0.9)
    a_ = CAV + V(rtn.uniform(-0.15, 0.15), rtn.uniform(-0.15, 0.15), 1.0); b_ = CAV + V(rtn.uniform(-0.5, 0.5), rtn.uniform(-0.4, 0.6), -0.7)
    pth = Path([a_, (a_ + b_) / 2 + V(0, 0.1, 0), b_])
    t0 = F_TUSH - 4 + k * 3
    run(d, pth, t0, rtn.randint(14, 20), step=1, ease_in=True)
    fix_interp(d); vis(d, TUNR)
for o in (tun, cav, pool): vis(o, TUNR, recursive=False)

# ======================================================================
# 6) MAKRO TOMCHI (qorong'i studiya): yarmi ko'z yoshi (ko'k), yarmi shilliq (sariq)
# ======================================================================
DRW = V(40.0, 0.0, 1.5)
bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=0.06, location=(0, 0, 0))
big = bpy.context.object; big.name = "big_drop"
for v in big.data.vertices:
    z = v.co.z / 0.06
    if z > 0:
        k = z ** 2
        v.co.x *= (1 - 0.82 * k); v.co.y *= (1 - 0.82 * k); v.co.z *= 1 + 1.4 * k
for p in big.data.polygons: p.use_smooth = True
big.location = DRW
dm_ = bpy.data.materials.new("big_drop_m"); dm_.use_nodes = True; bb = dm_.node_tree.nodes["Principled BSDF"]
bb.inputs["Base Color"].default_value = (1, 1, 1, 1); bb.inputs["Transmission Weight"].default_value = 1.0; bb.inputs["IOR"].default_value = 1.33
bb.inputs["Roughness"].default_value = 0.0
big.data.materials.append(dm_)
halfE = empty("halves", tuple(DRW))
hb = glow_mat("half_tear", (0.25, 0.6, 1.0), base=0.35, fac_mul=0.4, strength=0.4, blend=0.3)
hy = glow_mat("half_mucus", (0.95, 0.85, 0.3), base=0.35, fac_mul=0.4, strength=0.4, blend=0.3)
for nm, m, sgn in (("hb", hb, -1), ("hy", hy, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=0.05, location=(0, 0, 0))
    h = bpy.context.object; h.name = nm
    bm = bmesh.new(); bm.from_mesh(h.data)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(sgn, 0, 0), clear_inner=True)
    bmesh.ops.contextual_create(bm, geom=[e for e in bm.edges if e.is_boundary])
    bm.to_mesh(h.data); bm.free()
    for p in h.data.polygons: p.use_smooth = True
    h.location = (sgn * 0.002, 0, 0); h.data.materials.append(m); h.parent = halfE
val_key(hb, "glow", 1, 0.4); val_key(hb, "glow", F_YARMI + 2, 0.4); val_key(hb, "glow", F_YARMI + 8, 5.0); val_key(hb, "glow", S["half"][1], 6.0)
val_key(hy, "glow", 1, 0.4); val_key(hy, "glow", F_YARMI + 8, 1.6)
halfE.rotation_euler = (0, 0, 0); halfE.keyframe_insert("rotation_euler", frame=S["half"][0])
halfE.rotation_euler = (0, 0, R(25)); halfE.keyframe_insert("rotation_euler", frame=S["half"][1])
for o in (big, halfE): vis(o, DRR)

# ======================================================================
# 7) KAMERALAR
# ======================================================================
def rig(name, target):
    e = empty(name + "_rig"); c = e.constraints.new("COPY_LOCATION"); c.target = target; return e
def rel_cam(name, target, lens, fstop, offsets, track=None, clip=0.003):
    r_ = rig(name, target)
    c = shot_cam(name, (0, 0, 0), track or target, lens, fstop, focus=track or target, clip=clip)
    c.parent = r_
    path_keys(c, offsets)
    return c
def abs_cam(name, pts, tgt_pts, lens, fstop, clip=0.002):
    t = empty(name + "_t"); path_keys(t, tgt_pts)
    c = shot_cam(name, (0, 0, 0), t, lens, fstop, focus=t, clip=clip); path_keys(c, pts)
    return c
noseT = empty("noseT", tuple(NOS + Vector((0, -0.004, 0.0))), headE)
eyeT = empty("eyeT", (0.03, 0.084, 0.13), headE)
# 1 ILGAK: poldan, keng ob'ektiv, tez push-in
H0, H1 = S["hook"]; FP = FACE["hook"]
c = abs_cam("hook", [(H0, FP + V(0.75, -1.35, -1.05)), (H1, FP + V(0.36, -0.72, -0.55))],
            [(H0, FP + V(0, 0, -0.25)), (H1, FP + V(0, 0, -0.1))], 16, 2.8)
lens_keys(c, [(H0, 15), (H1, 20)])
# 2 makro: tomchi to'lib toshadi
c = abs_cam("tears", [(TE0, EL((0.007, -0.078, -0.012))), (TE1, EL((0.004, -0.056, -0.012)))],
            [(TE0, EL((0.0015, -0.011, -0.004))), (TE0 + 22, EL((0.0018, -0.011, -0.005))), (TE1, EL((0.0025, -0.011, -0.009)))], 45, 16.0, clip=0.001)
# 3 burun: yondan-pastdan yaqin plan, yonlama siljish
NO0, NO1 = S["nose"]
c = rel_cam("nose", noseT, 55, 2.0, [(NO0, V(0.24, -0.22, -0.07)), (NO1, V(0.1, -0.28, -0.06))], track=noseT, clip=0.01)
# 4 rentgen: aylanma, "yashirin kanal" da yaqinlashadi
XI0, XI1 = S["xin"]; FX = FACE["xin"]
xinT = empty("xinT", (0.0, 0.07, 0.12), headE)
key(xinT, XI0, loc=(0.0, 0.08, 0.1)); key(xinT, F_CANAL, loc=(0.012, 0.07, 0.125)); key(xinT, XI1, loc=(0.014, 0.068, 0.13))
c = rel_cam("xin", xinT, 30, 4.0, [(XI0, V(0.5, -0.55, 0.05)), (F_CANAL, V(0.2, -0.5, 0.02)), (XI1, V(-0.08, -0.34, 0.0))])
lens_keys(c, [(XI0, 28), (F_CANAL, 32), (XI1, 40)])
# 5 ichki burchak: "mikroskopik" da crash zoom teshikchaga
CO0, CO1 = S["corner"]
c = abs_cam("corner", [(CO0, EL((0.0, -0.072, 0.006))), (F_MICRO - 1, EL((-0.004, -0.062, 0.004))), (F_MICRO + 3, EL((PX + 0.008, -0.048, -0.001))),
                       (CO1, EL((PX + 0.007, -0.044, -0.002)))],
            [(CO0, EL((-0.007, -0.011, 0.0))), (F_MICRO - 1, EL((-0.008, -0.011, 0.0))), (F_MICRO + 3, EL(PUN["lo"])), (CO1, EL(PUN["lo"] + Vector((0, 0, 0.0005))))],
            40, 18.0, clip=0.001)
lens_keys(c, [(CO0, 40), (F_MICRO - 1, 44), (F_MICRO + 3, 70), (CO1, 74)]); shake(c, F_MICRO + 3, F_MICRO + 12, 0.0006, seed=5)
# 6 so'rilish
c = abs_cam("drain", [(DR0, EL((PX + 0.012, -0.05, -0.007))), (DR1, EL((PX + 0.009, -0.042, -0.005)))],
            [(DR0, EL(PUN["lo"] + Vector((0.002, 0, -0.0003)))), (DR1, EL(PUN["lo"] + Vector((0.0008, 0, 0))))], 65, 22.0, clip=0.001)
# 7 kanal bo'ylab: kamera tomchilar bilan pastga
RO0, RO1 = S["route"]
routeT = empty("routeT", (0.024, 0.088, 0.13), headE)
key(routeT, RO0, loc=(0.024, 0.088, 0.13)); key(routeT, RO0 + 20, loc=(0.017, 0.082, 0.126)); key(routeT, RO1, loc=(0.011, 0.052, 0.135))
c = rel_cam("route", routeT, 48, 5.6, [(RO0, V(0.26, -0.16, 0.04)), (RO1, V(0.27, -0.2, -0.03))])
# 8 qattiqroq yig'lash: past burchak, qo'l kamerasi
SB0, SB1 = S["sob"]; FS_ = FACE["sob"]
c = abs_cam("sob", [(SB0, FS_ + V(-0.45, -0.8, -0.95)), (SB1, FS_ + V(-0.35, -0.62, -0.78))], [(SB0, FS_ + V(0, 0, -0.12))], 18, 2.8)
shake(c, SB0, SB1, 0.015, seed=8, decay=False)
# 9 bez: crash zoom
GA0, GA1 = S["gland"]
glandT = empty("glandT", (0.04, 0.094, 0.125), headE)
c = rel_cam("gland", glandT, 32, 4.0, [(GA0, V(0.16, -0.3, 0.05)), (F_HADDAN + 1, V(0.15, -0.28, 0.05)), (F_HADDAN + 4, V(0.08, -0.15, 0.03)), (GA1, V(0.07, -0.13, 0.02))])
lens_keys(c, [(GA0, 32), (F_HADDAN + 1, 34), (F_HADDAN + 4, 50), (GA1, 54)]); shake(c, F_HADDAN + 4, F_HADDAN + 16, 0.006, seed=9)
# 10 kanal ichi: yo'l bo'ylab uchish, "tushadi" da bo'shliqqa otilib chiqadi
c = shot_cam("tunnel", (0, 0, 0), None, 16, clip=0.01)
def look(cam, f, pos, tgt, roll=0.0):
    z = (pos - tgt).normalized(); ref = Vector((0, 1, 0))
    x = ref.cross(z).normalized(); y = z.cross(x)
    Mx = Matrix((x, y, z)).transposed().to_4x4() @ Matrix.Rotation(R(roll), 4, "Z")
    cam.location = pos; cam.keyframe_insert("location", frame=f)
    cam.rotation_euler = Mx.to_euler(); cam.keyframe_insert("rotation_euler", frame=f)
prev = None
for f in range(TU0, S["mucus"][0]):
    if f <= F_TUSH:
        u = 0.92 * ((f - TU0) / (F_TUSH - TU0)) ** 1.15
        pos = TPATH.at(u) + V(0.04 * math.sin(f * 0.2), 0.04 * math.cos(f * 0.17), 0); tgt = TPATH.at(min(1, u + 0.07))
    else:
        t = (f - F_TUSH) / (S["mucus"][0] - 1 - F_TUSH)
        pos = CAV + V(0.1, 0, 0.95).lerp(V(0.35, -0.55, 0.15), ease(t)); tgt = CAV + V(0, 0.1, -0.9)
    look(c, f, pos, tgt, roll=(f - TU0) * 1.2)
for fc in fcurves(c):
    for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
tun_light = point("tun_light", (0, 0, 0), 0.08, (1.0, 0.85, 0.75), lights_for(TUNR, 0.0) + [(TU0, 6.0), (F_TUSH + 1, 0.0)])
cl_ = tun_light.constraints.new("COPY_LOCATION"); cl_.target = c
# 11 shilliq: yonlama siljish
c = abs_cam("mucus", [(MU0, CAV + V(0.95, -1.15, -0.25)), (MU1, CAV + V(0.45, -1.35, -0.35))], [(MU0, CAV + V(0, 0.1, -0.85)), (MU1, CAV + V(-0.1, 0.1, -0.85))], 20, 5.6)
# 12 burundan oqib chiqadi: pastdan push-in
DP0, DP1 = S["drip"]
c = rel_cam("drip", noseT, 45, 2.2, [(DP0, V(0.06, -0.24, -0.14)), (DP1, V(0.04, -0.15, -0.09))], track=noseT, clip=0.01)
# 13 sekinlashtirilgan tushish: kamera tomchiga ergashadi
fallT = empty("fallT")
for f in range(FA0, FA1 + 1):
    sc.frame_set(f); bpy.context.view_layer.update()
    p = (hang.matrix_world.translation.copy() if f <= F_DET else fall.matrix_world.translation.copy())
    fallT.location = p; fallT.keyframe_insert("location", frame=f)
c = shot_cam("fall", (0, 0, 0), fallT, 70, 2.8, focus=fallT, clip=0.01)
for f in range(FA0, FA1 + 1, 2):
    sc.frame_set(f); bpy.context.view_layer.update()
    t = (f - FA0) / (FA1 - FA0)
    c.location = fallT.matrix_world.translation + V(0.13 - 0.05 * t, -0.2 + 0.04 * t, -0.07 - 0.03 * t); c.keyframe_insert("location", frame=f)
# 14 makro tomchi: aylanma
HA0, HA1 = S["half"]
c = shot_cam("half", (0, 0, 0), empty("halfT", tuple(DRW + V(0, 0, 0.01))), 60, 5.6, clip=0.01)
orbit(c, HA0, HA1, DRW, 1.0, 0.8, -35, 30, 0.08, -0.02)
lens_keys(c, [(HA0, 55), (HA1, 70)])
# 15 yakun: rentgen yuz, ko'zga crash zoom
FI0, FI1 = S["final"]
c = rel_cam("final", eyeT, 30, 4.0, [(FI0, V(0.12, -0.38, 0.0)), (F_ASLI, V(0.07, -0.25, 0.0)), (F_ASLI + 4, V(0.03, -0.1, 0.0)), (FI1, V(0.02, -0.075, 0.0))])
lens_keys(c, [(FI0, 28), (F_ASLI, 32), (F_ASLI + 4, 45), (FI1, 50)]); shake(c, F_ASLI + 4, F_ASLI + 14, 0.004, seed=15)
for n, cam in CAMS.items():
    for fc in fcurves(cam):
        for k in fc.keyframe_points:
            if k.interpolation == "BEZIER": k.interpolation = "LINEAR"
    for fc in fcurves(cam.data):
        for k in fc.keyframe_points: k.interpolation = "LINEAR"
for f, n in SHOTS:
    sc.timeline_markers.new(n, frame=f).camera = CAMS[n]
sc.camera = CAMS["hook"]

# ======================================================================
# 8) YORUG'LIK VA FON
# ======================================================================
w = bpy.data.worlds.new("world"); sc.world = w; w.use_nodes = True
N = w.node_tree.nodes; L = w.node_tree.links
out = N["World Output"]; N.remove(N["Background"])
env = N.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(PH + "kloofendal_48d_partly_cloudy_puresky.hdr")
mp = N.new("ShaderNodeMapping"); tc = N.new("ShaderNodeTexCoord"); mp.inputs["Rotation"].default_value = (0, 0, R(200))
L.new(tc.outputs["Generated"], mp.inputs[0]); L.new(mp.outputs[0], env.inputs[0])
bg_env = N.new("ShaderNodeBackground"); L.new(env.outputs[0], bg_env.inputs[0])
bg_col = N.new("ShaderNodeBackground")
a1 = N.new("ShaderNodeAddShader"); L.new(bg_env.outputs[0], a1.inputs[0]); L.new(bg_col.outputs[0], a1.inputs[1]); L.new(a1.outputs[0], out.inputs["Surface"])
WORLD = {"room": (0.035, (0.004, 0.008, 0.02), 1.0), "xr": (0.0, (0.004, 0.01, 0.028), 1.0), "mac": (0.0, (0.0, 0.0, 0.0), 0.0),
         "tun": (0.0, (0.0, 0.0, 0.0), 0.0), "drop": (0.0, (0.002, 0.004, 0.01), 1.0)}
def world_of(n):
    return "room" if n in ROOMN else "xr" if n in XRN else "mac" if n in MACN else "tun" if n in TUNN else "drop"
for f, n in SHOTS:
    es, col, cs = WORLD[world_of(n)]
    bg_env.inputs[1].default_value = es; bg_env.inputs[1].keyframe_insert("default_value", frame=f)
    bg_col.inputs[0].default_value = (*col, 1); bg_col.inputs[0].keyframe_insert("default_value", frame=f)
    bg_col.inputs[1].default_value = cs; bg_col.inputs[1].keyframe_insert("default_value", frame=f)
interp(w.node_tree, "CONSTANT")
FT = empty("faceKeyT"); cl_ = FT.constraints.new("COPY_LOCATION"); cl_.target = faceT
# xona (kechqurun): stol lampasi, noutbuk, shift, deraza, orqadan kontur
area("lamp_key", tuple(MEG + V(0.9, -0.95, 1.5)), 0.3, (1.0, 0.7, 0.42), lights_for(ROOM, 70.0), target=FT)
area("lap_glow", tuple(LAP + V(0, -0.05, 0.25)), 0.3, (0.6, 0.75, 1.0), lights_for(ROOM, 6.0), target=FT)
area("ceil_fill", tuple(MEG + V(0.3, -0.2, 2.6)), 2.0, (1.0, 0.85, 0.7), lights_for(ROOM, 20.0), target=empty("cfT", tuple(MEG)))
area("win_cool", tuple(MEG + V(0.5, -1.9, 1.8)), 1.4, (0.55, 0.7, 1.0), lights_for(ROOM, 35.0), target=FT)
area("back_rim", tuple(MEG + V(-0.7, 1.0, 2.1)), 0.8, (0.9, 0.8, 1.0), lights_for(ROOM, 45.0), target=FT)
area("face_fill", tuple(MEG + V(-0.6, -0.9, 1.5)), 0.6, (1.0, 0.9, 0.82), lights_for(rng("nose", "drip", "fall"), 10.0), target=FT)
point("lamp_bulb", (1.22, -1.38, 1.18), 0.02, (1.0, 0.7, 0.4), lights_for(ROOM, 6.0))
# rentgen
HT = empty("xrT"); clh = HT.constraints.new("COPY_LOCATION"); clh.target = headE
area("X_key", tuple(MEG + V(1.2, -1.2, 2.0)), 1.0, (0.8, 0.9, 1.0), lights_for(XR, 25.0), target=HT)
area("X_rim", tuple(MEG + V(-1.0, 0.8, 1.8)), 1.0, (0.3, 0.55, 1.0), lights_for(XR, 30.0), target=HT)
# makro
MT = empty("macroT", tuple(EL((0, -0.012, 0))))
area("M_key", tuple(EL((-0.12, -0.2, 0.16))), 0.18, (1.0, 0.95, 0.9), lights_for(MACR, 5.0), target=MT)
area("M_fill", tuple(EL((0.16, -0.18, -0.06))), 0.2, (0.9, 0.93, 1.0), lights_for(MACR, 2.0), target=MT)
area("M_top", tuple(EL((0.02, -0.1, 0.2))), 0.1, (1.0, 0.97, 0.92), lights_for(MACR, 2.5), target=MT)
# bo'shliq
CT_ = empty("cavT", tuple(CAV + V(0, 0, -0.6)))
point("cav_glow", tuple(CAV + V(0.2, -0.3, 0.3)), 0.4, (1.0, 0.75, 0.7), lights_for([S["tunnel"]], 0.0) + [(F_TUSH - 18, 250.0), (S["mucus"][1] + 1, 0.0)])
area("cav_key", tuple(CAV + V(0.6, -0.9, 0.6)), 0.6, (1.0, 0.92, 0.85), lights_for([S["mucus"]], 120.0), target=CT_)
# makro tomchi
DT = empty("dropLT", tuple(DRW))
area("D_key", tuple(DRW + V(-0.35, -0.3, 0.4)), 0.3, (1.0, 0.95, 0.9), lights_for(DRR, 25.0), target=DT)
area("D_rim1", tuple(DRW + V(0.4, 0.35, 0.1)), 0.25, (0.3, 0.6, 1.0), lights_for(DRR, 30.0), target=DT)
area("D_rim2", tuple(DRW + V(-0.4, 0.4, -0.1)), 0.25, (1.0, 0.8, 0.35), lights_for(DRR, 20.0), target=DT)
bok_ms = [mat(f"bokeh{i}", c, 0.5, emit=3.0) for i, c in enumerate(((0.3, 0.6, 1.0), (1.0, 0.8, 0.3), (0.6, 0.85, 1.0)))]
rbk = random.Random(3)
for k in range(30):
    a_ = rbk.uniform(0, 2 * math.pi); r_ = rbk.uniform(1.2, 2.5)
    o = sphere(f"bokeh{k}", rbk.uniform(0.02, 0.05), tuple(DRW + V(r_ * math.cos(a_), r_ * math.sin(a_), rbk.uniform(-0.6, 0.6))), rbk.choice(bok_ms), sub=1)
    vis(o, DRR)

# ======================================================================
# 9) RENDER
# ======================================================================
r = sc.render
r.engine = "CYCLES"; sc.cycles.device = "CPU"
sc.cycles.samples = int(os.environ.get("SAMPLES", 8)); sc.cycles.use_adaptive_sampling = True
sc.cycles.use_denoising = True; sc.cycles.max_bounces = 8; sc.cycles.transparent_max_bounces = 24; sc.cycles.transmission_bounces = 8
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
