# Bosh urilganda ko'z oldida uchqunlar — Zack D. Films uslubida 31.3 s video (751 kadr, 24 fps, 9:16) + logo (montaj.sh).
# Asos: zack_test/ishqalash/ishqalash.py (xona, rentgen bosh, bosh suyagi, ko'z olmalari, ko'rish nervlari, POV shader'i),
# zack_test/uyqusizlik/uyqusizlik.py (neyronlar), zack_test/scene3.py + mixchar.py; egri chiziqlar/miya: zack_test/burish/parts.py
# Assetlar: zack_test/tools/get_uchqun.sh
# Render: OUT=/tmp/claude-0/frames/ SAMPLES=8 PCT=40 python -I zack_test/uchqun/uchqun.py --render
# Sinov:  FRAMES=36,90,300,467,575 PCT=35 OUT=/tmp/claude-0/test/ ... --render
import bpy, math, sys, os, random, bmesh
HERE = os.path.dirname(os.path.abspath(__file__))
ZT = os.path.dirname(HERE)
sys.path.insert(0, ZT); sys.path.insert(0, os.path.join(ZT, "burish")); sys.path.insert(0, os.path.join(ZT, "qovoq"))
sys.path.insert(0, os.path.join(ZT, "yelim")); sys.path.insert(0, HERE)
from mathutils import Vector, Matrix, Euler, Quaternion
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
END = 751
sc.frame_start, sc.frame_end = 1, END

# ---------------- kadrlar (ovoz so'zlariga bog'langan, STORYBOARD.md) ----------------
SHOTS = [(1, "hook"), (62, "stars"), (121, "pov"), (164, "xeyes"), (207, "back"), (276, "cortex"), (326, "path"),
         (380, "replay"), (449, "slam"), (484, "neurons"), (555, "fire"), (606, "sparkbrain"), (658, "light"), (697, "final")]
S = {}
for i, (f, n) in enumerate(SHOTS):
    S[n] = (f, (SHOTS[i + 1][0] - 1) if i + 1 < len(SHOTS) else END)
def rng(*names): return [S[n] for n in names]
ROOMN = ("hook", "stars", "pov", "final")
XRN = ("xeyes", "back", "cortex", "path", "replay", "slam", "sparkbrain")
NEUN = ("neurons", "fire")
POVN = ("light",)
ROOM = rng(*ROOMN); XR = rng(*XRN); NEU = rng(*NEUN); POVR = rng(*POVN)
F_HIT = 36          # "urib" — peshona eshikka tegadi
F_SEE = 304         # "ko'rish" — ko'rish markazi yonadi
F_RHIT = 391        # "urilganda" — sekin takrordagi zarba
F_SLAM = 467        # "uriladi" — miya ensa devoriga uriladi
F_FIRE = 575        # "qo'zg'atib" — hamma neyron birdan yonadi
F_LIGHT = 668       # "yorug'lik"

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
R_(import_gltf(PH + "modern_arm_chair_01/modern_arm_chair_01.gltf", tuple(CHAIR0), 0, 1.0))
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
def mug(name, loc, m, parent=None):
    g = empty(name, loc, parent)
    cyl(name + "_b", 0.041, 0.095, (0, 0, 0.0475), m, parent=g)
    cyl(name + "_c", 0.037, 0.003, (0, 0, 0.085), coffee_m, parent=g)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.026, minor_radius=0.007, location=(0.045, 0, 0.05), rotation=(R(90), 0, 0))
    h = bpy.context.object; h.name = name + "_h"; h.data.materials.append(m); h.parent = g
    return g
for i, (x, y) in enumerate(((0.15, -1.25), (0.25, -1.42), (1.0, -1.2))):
    R_(mug(f"mug{i}", (x, y, DESK_TOP), cer[i]))
paper_m = mat("paper", (0.92, 0.91, 0.87), 0.8)
for i in range(4):
    R_(box(f"paper{i}", (0.21, 0.297, 0.002), (0.98 + 0.02 * i, -1.0 - 0.01 * i, DESK_TOP + 0.001 + 0.002 * i), paper_m, rot=(0, 0, -8 + 7 * i)))
R_(import_gltf(PH + "Sofa_01/Sofa_01.gltf", (-0.9, 2.15, 0), 0, 1.0))
R_(import_gltf(PH + "modern_coffee_table_01/modern_coffee_table_01.gltf", (-0.9, 1.2, 0), 0, 1.0))
R_(import_gltf(PH + "potted_plant_01/potted_plant_01.gltf", (-2.0, 2.2, 0), 20, 1.25))
R_(import_gltf(PH + "potted_plant_01/potted_plant_01.gltf", (1.95, -1.4, 0), 70, 1.0))
R_(import_gltf(PH + "fancy_picture_frame_01/fancy_picture_frame_01.gltf", (-0.9, Y1 - 0.03, 1.45), 0, 1.3))
R_(import_gltf(PH + "Shelf_01/Shelf_01.gltf", (X0 + 0.02, 0.2, 0), 90, 1.0))
R_(import_gltf(PH + "book_encyclopedia_set_01/book_encyclopedia_set_01.gltf", (X0 + 0.15, 0.0, 1.03), 90, 1.0))
R_(plane("rug", (2.2, 1.6), (-0.8, 1.3, 0.004), mat("rug", (0.55, 0.42, 0.3), 0.95)))
R_(import_gltf(PH + "potted_plant_01/potted_plant_01.gltf", (2.05, 2.25, 0), 140, 1.3))
R_(import_gltf(PH + "fancy_picture_frame_01/fancy_picture_frame_01.gltf", (X1 - 0.03, 1.75, 1.35), -90, 1.0))
R_(plane("rug2", (0.8, 2.2), (1.72, 1.4, 0.004), mat("rug2", (0.25, 0.3, 0.38), 0.95)))

# ---------------- devor shkafi: eshigi ochiq qolgan (Megan peshonasi shunga uriladi) ----------------
cab_m = mat("cab_white", (0.88, 0.87, 0.84), 0.25, coat=0.4)
cab_in = mat("cab_inner", (0.7, 0.66, 0.6), 0.6)
CX0, CX1, CY0, CY1, CZ0, CZ1 = 2.05, X1, 0.5, 1.1, 1.50, 2.12
DOOR_Y = CY0                                   # eshikning Megan tomondagi yuzi (y)
cab_parts = []
def CB(o): cab_parts.append(o); return R_(o)
CB(box("cab_top", (CX1 - CX0, CY1 - CY0, 0.02), ((CX0 + CX1) / 2, (CY0 + CY1) / 2, CZ1 - 0.01), cab_m))
CB(box("cab_bot", (CX1 - CX0, CY1 - CY0, 0.02), ((CX0 + CX1) / 2, (CY0 + CY1) / 2, CZ0 + 0.01), cab_m))
CB(box("cab_back", (0.02, CY1 - CY0, CZ1 - CZ0), (CX1 - 0.01, (CY0 + CY1) / 2, (CZ0 + CZ1) / 2), cab_in))
for y_ in (CY0 + 0.01, CY1 - 0.01):
    CB(box(f"cab_side{y_:.2f}", (CX1 - CX0, 0.02, CZ1 - CZ0), ((CX0 + CX1) / 2, y_, (CZ0 + CZ1) / 2), cab_m))
CB(box("cab_shelf", (CX1 - CX0 - 0.03, CY1 - CY0 - 0.03, 0.015), ((CX0 + CX1) / 2 + 0.01, (CY0 + CY1) / 2, CZ0 + 0.3), cab_m))
for i, y_ in enumerate((0.66, 0.9)):
    CB(mug(f"cmug{i}", (2.2, y_, CZ0 + 0.31), cer[i]))
for i in range(5):
    CB(cyl(f"cplate{i}", 0.11, 0.012, (2.22, 0.78, CZ0 + 0.03 + 0.014 * i), cer[0], verts=48))
hinge = CB(empty("cab_hinge", (CX0, CY0, CZ0)))
door = box("cab_door", (0.02, CY1 - CY0, CZ1 - CZ0), (-0.01, (CY1 - CY0) / 2, (CZ1 - CZ0) / 2), cab_m, parent=hinge, bevel=0.003)
cyl("cab_handle", 0.007, 0.12, (-0.035, (CY1 - CY0) - 0.06, 0.08), mat("chrome", (0.8, 0.8, 0.82), 0.15, metal=1.0), parent=hinge)
cab_parts += [door]
def door_rot(f, a): hinge.rotation_euler = (0, 0, R(a)); hinge.keyframe_insert("rotation_euler", frame=f)
door_rot(1, 90)
for f_, a in ((F_HIT, 90), (F_HIT + 2, 97), (F_HIT + 5, 87), (F_HIT + 8, 92), (F_HIT + 12, 89), (F_HIT + 16, 90)):
    door_rot(f_, a)
for f_, a in ((F_RHIT, 90), (F_RHIT + 6, 97), (F_RHIT + 16, 87), (F_RHIT + 26, 92), (F_RHIT + 38, 89), (F_RHIT + 50, 90)):
    door_rot(f_, a)

# ======================================================================
# 2) MEGAN: yon tomonga qarab yuradi -> eshikka peshonasi bilan uriladi -> boshini ushlaydi (Focus) -> gangib turadi (Dizzy)
#    15.8 s dan: sekin takror (0.3x)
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
soften(mmeshes, 0.48)
def A_(f, inplace=True):
    a = mc.load_action(f, inplace); sc.render.fps = 24; return a
def strip(arm, act, start, repeat=1.0, speed=1.0, src=None, bi=0, bo=0):
    s = mc.add_strip(arm, act, start, repeat=repeat, speed=speed, blend=0, hold=False, src=src)
    s.use_auto_blend = False; s.blend_in = bi; s.blend_out = bo
    return s
def span(act, n, src=None, speed=1.0):
    a, b = src or act.frame_range
    return n / ((b - a) * 0.8 / speed)
def additive(arm, name, bones):
    """bones: {bone: [(f, (rx, ry, rz) gradus)]} — qo'shimcha burilish (quaternion, NLA COMBINE)."""
    ad = arm.animation_data; act = bpy.data.actions.new(name); ad.action = act
    f0 = min(k[0] for ks in bones.values() for k in ks)
    for bone, keys in bones.items():
        pb = arm.pose.bones["mixamorig:" + bone]; pb.rotation_mode = "QUATERNION"
        for f, e in keys:
            pb.rotation_quaternion = Euler([R(a) for a in e]).to_quaternion(); pb.keyframe_insert("rotation_quaternion", frame=f)
        pb.rotation_quaternion = (1, 0, 0, 0)
    ad.action = None
    tr = ad.nla_tracks.new(); tr.name = name; st = tr.strips.new(name, int(f0), act)
    if hasattr(st, "action_slot") and act.slots: st.action_slot = act.slots[0]
    st.blend_type = "COMBINE"; st.extrapolation = "NOTHING"
    return st

MX = 1.72
WALK = A_("Female_Walk.fbx"); FOC = A_("Focus.fbx"); DIZ = A_("Dizzy_Idle.fbx")
V_WALK = 0.0493                                     # m / sahna kadri (Female_Walk, 24 fps)
SLOW = 0.3
# --- birinchi zarba (real vaqt)
WS = -14
strip(meg, WALK, WS, repeat=span(WALK, F_HIT + 6 - WS))
strip(meg, FOC, F_HIT + 1, src=(1, 120), bi=3)
strip(meg, DIZ, 128, repeat=span(DIZ, 380 - 128 + 2), bi=8)
# --- sekin takror
strip(meg, WALK, 380, speed=SLOW, src=(8, 36), repeat=1.0)
strip(meg, FOC, F_RHIT + 1, src=(1, 70), speed=SLOW, bi=8)
strip(meg, DIZ, 520, repeat=span(DIZ, 680 - 520), bi=10)
# --- oxirgi kadr: yana boshini ushlaydi
strip(meg, FOC, 668, src=(12, 120), bi=6)
def jolt(f0, k=1.0):
    """zarbada bosh orqaga silkinadi (k: vaqt cho'zilishi)"""
    return {"Head": [(f0 - 1, (0, 0, 0)), (f0 + 1 * k, (-24, 0, 4)), (f0 + 4 * k, (-9, 0, 2)), (f0 + 9 * k, (-2, 0, 0)), (f0 + 14 * k, (0, 0, 0))],
            "Neck": [(f0 - 1, (0, 0, 0)), (f0 + 1 * k, (-12, 0, 0)), (f0 + 5 * k, (-4, 0, 0)), (f0 + 12 * k, (0, 0, 0))],
            "Spine2": [(f0 - 1, (0, 0, 0)), (f0 + 2 * k, (-7, 0, 0)), (f0 + 8 * k, (-1, 0, 0)), (f0 + 14 * k, (0, 0, 0))]}
# yurganda o'ngga (divan tomonga) qaraydi, zarbadan biroz oldin oldinga buriladi
LOOK = {"Head": [(1, (8, -30, 0)), (F_HIT - 9, (8, -30, 0)), (F_HIT - 3, (4, -4, 0)), (F_HIT - 1, (0, 0, 0))],
        "Neck": [(1, (4, -18, 0)), (F_HIT - 9, (4, -18, 0)), (F_HIT - 3, (2, -2, 0)), (F_HIT - 1, (0, 0, 0))]}
additive(meg, "look1", LOOK)
additive(meg, "jolt1", jolt(F_HIT))
LOOK2 = {"Head": [(380, (5, -12, 0)), (F_RHIT - 7, (4, -4, 0)), (F_RHIT - 1, (0, 0, 0))],
         "Neck": [(380, (3, -7, 0)), (F_RHIT - 7, (2, -2, 0)), (F_RHIT - 1, (0, 0, 0))]}
additive(meg, "look2", LOOK2)
additive(meg, "jolt2", jolt(F_RHIT, 1 / SLOW))
headE = child_of_bone("meg_head", meg, "Head")
browT = empty("browT", (0.0, 0.115, 0.148), headE)        # peshona (Head: X chap, Y tepa, Z old)
faceT = empty("faceT", (0.0, 0.075, 0.11), headE)
eyeE = empty("eyeE", (0.0, 0.085, 0.16), headE)            # ko'zlar orasi, biroz oldinda (POV)
backT = empty("backT", (0.0, 0.1, -0.03), headE)           # ensa
midT = empty("midT", (0.0, 0.095, 0.04), headE)
def wpos(o, f):
    sc.frame_set(f); bpy.context.view_layer.update(); return o.matrix_world.translation.copy()
# root yo'li: peshona F_HIT da eshik yuziga tegadi
mroot.location = (MX, 0, 0); mroot.rotation_euler = (0, 0, 0)
dy_hit = wpos(browT, F_HIT).y - 0.0
dy_rhit = wpos(browT, F_RHIT).y - 0.0
YH = DOOR_Y + 0.004 - dy_hit
YRH = DOOR_Y + 0.004 - dy_rhit
def rk(f, y, const=False):
    mroot.location = (MX, y, 0); mroot.keyframe_insert("location", frame=f)
rk(WS, YH + V_WALK * (F_HIT - WS)); rk(F_HIT, YH); rk(F_HIT + 3, YH + 0.06); rk(F_HIT + 10, YH + 0.075)
rk(379, YH + 0.075)
rk(380, YRH + V_WALK * SLOW * (F_RHIT - 380)); rk(F_RHIT, YRH); rk(F_RHIT + 10, YRH + 0.06); rk(F_RHIT + 33, YRH + 0.075)
rk(END, YRH + 0.075)
mroot.keyframe_insert("rotation_euler", frame=1)
for fc in fcurves(mroot):
    for kp in fc.keyframe_points:
        kp.interpolation = "CONSTANT" if int(round(kp.co[0])) == 379 else "LINEAR"
for o in mmeshes: vis(o, rng("hook", "stars", "final"), recursive=False)
HIT_W = wpos(browT, F_HIT)
print("HIT_W", tuple(round(x, 3) for x in HIT_W), "YH", round(YH, 3), "YRH", round(YRH, 3))
FACE = {n: wpos(faceT, (a + b) // 2) for n, (a, b) in S.items()}
HEADW = {n: wpos(headE, (a + b) // 2) for n, (a, b) in S.items()}
print("FACE", {k: tuple(round(x, 3) for x in v) for k, v in FACE.items()})

# ======================================================================
# 3) RENTGEN: shaffof Megan, bosh suyagi, ko'z olmalari, ko'rish nervlari, miya + ko'rish markazi (ensa)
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
for o in mmeshes: vis(o, rng("hook", "stars", "final"), recursive=False)
def bone_mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    out = N["Material Output"]; N.remove(N["Principled BSDF"])
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.5
    fac = P.math_n(N, L, "POWER", lw.outputs["Facing"], 1.2)
    gl = value_node(m, "glow", 1.6)
    em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.82, 0.92, 1.0, 1)
    L.new(P.math_n(N, L, "ADD", P.math_n(N, L, "MULTIPLY", fac, gl), 0.08), em.inputs["Strength"])
    tr = N.new("ShaderNodeBsdfTransparent")
    mx = N.new("ShaderNodeMixShader"); L.new(P.math_n(N, L, "ADD", P.math_n(N, L, "MULTIPLY", fac, 0.75), 0.12, clamp=True), mx.inputs[0])
    L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0])
    return m
SK_S = float(os.environ.get("SK_S", 0.80))
SK_OFF = tuple(float(x) for x in os.environ.get("SK_OFF", "0,-0.012,0.034").split(","))
skullE = empty("skullE", SK_OFF, headE); skullE.rotation_euler = (R(-90), 0, 0); skullE.scale = (SK_S,) * 3
_before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=BK + "49c13194_u.glb")
_sk_new = [o for o in bpy.data.objects if o not in _before]
skm = bone_mat("xr_bone")
for o in _sk_new:
    if o.type == "MESH" and o.name.startswith("Text"): bpy.data.objects.remove(o, do_unlink=True); continue
for o in [o for o in bpy.data.objects if o not in _before]:
    if o.parent is None: o.parent = skullE
    if o.type == "MESH": o.data.materials.clear(); o.data.materials.append(skm)
skull_objs = [o for o in bpy.data.objects if o not in _before]
vis(skullE, XR)
# bosh suyagi chegaralari (Head fazosida, dam holatida) — ensa qismini topish uchun
sc.frame_set(F_SEE); bpy.context.view_layer.update()
_hinv = headE.matrix_world.inverted()
_pts = [_hinv @ (o.matrix_world @ Vector(c)) for o in skull_objs if o.type == "MESH" for c in o.bound_box]
SKB = [(min(p[i] for p in _pts), max(p[i] for p in _pts)) for i in range(3)]
print("SKULL_BOUNDS_HEAD", [tuple(round(v, 3) for v in b) for b in SKB])
# ko'z olmalari (Head fazosida)
EYEB = []
for sx_, nm in ((1, "L"), (-1, "R")):
    c = empty(f"xeye{nm}", (sx_ * TW.EYE_H[0], TW.EYE_H[1], TW.EYE_H[2] - 0.0125), headE)
    b_, red_ = EY.build_eyeball(f"xeyeball{nm}", 0.0122, "human", c)
    b_.rotation_euler = (R(-90), 0, 0)
    EYEB.append((c, b_))
xeye_m = EYEB[0][1].data.materials[0]
for c, b_ in EYEB:
    b_.data.materials.clear(); b_.data.materials.append(xeye_m)
    _bb = xeye_m.node_tree.nodes.get("Principled BSDF")
    if _bb: _bb.inputs["Emission Color"].default_value = (1, 1, 1, 1); _bb.inputs["Emission Strength"].default_value = 0.6
for c, b_ in EYEB: vis(c, XR)

# --- miya: ko'rish markazi (ensa) alohida yonadi; "vc" yorqinlik, "spk" tartibsiz elektr chaqnashlari, "t" vaqt, "red" zarba
def cortex_mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    b = N["Principled BSDF"]; b.inputs["Subsurface Weight"].default_value = 0.5; b.inputs["Subsurface Scale"].default_value = 0.004
    b.inputs["Coat Weight"].default_value = 0.6; b.inputs["Coat Roughness"].default_value = 0.15; b.inputs["Roughness"].default_value = 0.4
    gl = value_node(m, "glow", 0.7); vc = value_node(m, "vc", 0.0); spk = value_node(m, "spk", 0.0); t = value_node(m, "t", 0.0)
    red = value_node(m, "red", 0.0)
    tc = N.new("ShaderNodeTexCoord"); sx = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sx.inputs[0])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 30.0; nz.inputs["Detail"].default_value = 4
    L.new(tc.outputs["Object"], nz.inputs["Vector"])
    base = N.new("ShaderNodeMix"); base.data_type = "RGBA"; base.inputs[6].default_value = (0.78, 0.42, 0.45, 1); base.inputs[7].default_value = (0.92, 0.6, 0.6, 1)
    L.new(nz.outputs["Fac"], base.inputs["Factor"]); L.new(base.outputs[2], b.inputs["Base Color"])
    # ensa niqobi: mahalliy +Y = orqa
    occ = N.new("ShaderNodeMapRange"); occ.interpolation_type = "SMOOTHSTEP"; L.new(sx.outputs["Y"], occ.inputs[0])
    occ.inputs[1].default_value = 0.25; occ.inputs[2].default_value = 0.72
    fl = P.math_n(N, L, "POWER", nz.outputs["Fac"], 4.0)
    base_e = P.math_n(N, L, "MULTIPLY", P.math_n(N, L, "ADD", fl, 0.15), gl)
    # ko'rish markazi: to'q sariq, yuzada mayda "neyron" naqshi bilan
    vo = N.new("ShaderNodeTexVoronoi"); vo.voronoi_dimensions = "4D"; vo.inputs["Scale"].default_value = 22.0
    L.new(tc.outputs["Object"], vo.inputs["Vector"]); L.new(t, vo.inputs["W"])
    cell = P.math_n(N, L, "POWER", P.math_n(N, L, "SUBTRACT", 1.0, P.math_n(N, L, "MULTIPLY", vo.outputs["Distance"], 2.2), clamp=True), 3.0)
    vc_e = P.math_n(N, L, "MULTIPLY", P.math_n(N, L, "MULTIPLY", occ.outputs[0], vc), P.math_n(N, L, "ADD", P.math_n(N, L, "MULTIPLY", cell, 3.0), 0.6))
    # elektr chaqnashlari: 4D Voronoi qirralari (vaqt bilan sakraydi)
    v2 = N.new("ShaderNodeTexVoronoi"); v2.voronoi_dimensions = "4D"; v2.feature = "DISTANCE_TO_EDGE"; v2.inputs["Scale"].default_value = 7.0
    L.new(tc.outputs["Object"], v2.inputs["Vector"]); L.new(P.math_n(N, L, "MULTIPLY", t, 3.1), v2.inputs["W"])
    gate = N.new("ShaderNodeTexNoise"); gate.noise_dimensions = "4D"; gate.inputs["Scale"].default_value = 3.0
    L.new(tc.outputs["Object"], gate.inputs["Vector"]); L.new(P.math_n(N, L, "MULTIPLY", t, 5.0), gate.inputs["W"])
    arc = P.math_n(N, L, "MULTIPLY", P.math_n(N, L, "LESS_THAN", v2.outputs["Distance"], 0.035), P.math_n(N, L, "GREATER_THAN", gate.outputs["Fac"], 0.55))
    sp_e = P.math_n(N, L, "MULTIPLY", P.math_n(N, L, "MULTIPLY", arc, P.math_n(N, L, "ADD", P.math_n(N, L, "MULTIPLY", occ.outputs[0], 1.0), 0.15)), P.math_n(N, L, "MULTIPLY", spk, 14.0))
    red_e = P.math_n(N, L, "MULTIPLY", P.math_n(N, L, "MULTIPLY", occ.outputs[0], red), 5.0)
    em_s = P.math_n(N, L, "ADD", P.math_n(N, L, "ADD", base_e, vc_e), P.math_n(N, L, "ADD", sp_e, red_e))
    L.new(em_s, b.inputs["Emission Strength"])
    # rang: oddiy pushti -> ko'rish markazi to'q sariq -> uchqun oq-ko'k -> zarba qizil
    c1 = N.new("ShaderNodeMix"); c1.data_type = "RGBA"; c1.inputs[6].default_value = (1.0, 0.55, 0.65, 1); c1.inputs[7].default_value = (1.0, 0.45, 0.06, 1)
    L.new(P.math_n(N, L, "MULTIPLY", occ.outputs[0], P.math_n(N, L, "MINIMUM", vc, 1.0)), c1.inputs["Factor"])
    c2 = N.new("ShaderNodeMix"); c2.data_type = "RGBA"; L.new(c1.outputs[2], c2.inputs[6]); c2.inputs[7].default_value = (0.75, 0.88, 1.0, 1)
    L.new(P.math_n(N, L, "MINIMUM", P.math_n(N, L, "MULTIPLY", arc, spk), 1.0), c2.inputs["Factor"])
    c3 = N.new("ShaderNodeMix"); c3.data_type = "RGBA"; L.new(c2.outputs[2], c3.inputs[6]); c3.inputs[7].default_value = (1.0, 0.05, 0.02, 1)
    L.new(P.math_n(N, L, "MULTIPLY", occ.outputs[0], P.math_n(N, L, "MINIMUM", red, 1.0)), c3.inputs["Factor"])
    L.new(c3.outputs[2], b.inputs["Emission Color"])
    return m
cx_m = cortex_mat("xbrain_cortex")
cb_m = brain_mat2("xbrain_cereb", 0.7)
BR_S = float(os.environ.get("BR_S", 0.09))
BR0 = Vector(tuple(float(x) for x in os.environ.get("BR0", "0,0.15,0.045").split(",")))
xbrain, _ = P.build_brain("xbrain", headE, size=BR_S)
xbrain.location = BR0; xbrain.rotation_euler = (R(-90), 0, 0)
for o in xbrain.children_recursive:
    if o.type == "MESH":
        o.data.materials.clear(); o.data.materials.append(cb_m if "cereb" in o.name else cx_m)
vis(xbrain, XR)
# miya harakati (sekin takror): zarbada bosh to'xtaydi, miya oldinga siljiydi, keyin orqaga qaytib ensaga uriladi
def bkey(f, dz, sq=0.0):
    xbrain.location = BR0 + Vector((0, 0, dz)); xbrain.keyframe_insert("location", frame=f)
    xbrain.scale = (BR_S * (1 + 0.05 * sq), BR_S * (1 - 0.1 * sq), BR_S * (1 + 0.04 * sq)); xbrain.keyframe_insert("scale", frame=f)
bkey(1, 0.0)
bkey(F_RHIT, 0.0); bkey(F_RHIT + 10, 0.006, -0.3); bkey(F_RHIT + 22, 0.008, 0.5); bkey(F_RHIT + 34, 0.004, 0.0)
bkey(F_RHIT + 46, 0.0055, 0.1); bkey(F_SLAM - 8, 0.003, 0.0); bkey(F_SLAM - 2, -0.004, -0.1)
bkey(F_SLAM, -0.009, 1.0); bkey(F_SLAM + 3, -0.006, 0.4); bkey(F_SLAM + 7, -0.0075, 0.7); bkey(F_SLAM + 12, -0.003, 0.1); bkey(F_SLAM + 18, 0.0, 0.0)
for fc in fcurves(xbrain):
    for kp in fc.keyframe_points: kp.interpolation = "BEZIER"
# ko'rish markazi materiali kalitlari
def ck(name, f, v): val_key(cx_m, name, f, v)
ck("vc", 1, 0.0); ck("vc", S["back"][1] - 6, 0.0); ck("vc", S["cortex"][0], 0.3); ck("vc", F_SEE - 2, 0.4); ck("vc", F_SEE + 4, 2.6)
ck("vc", S["path"][1], 1.6); ck("vc", S["replay"][0], 0.6); ck("vc", F_SLAM - 1, 0.6); ck("vc", F_SLAM + 2, 3.0); ck("vc", S["slam"][1], 1.6)
ck("vc", S["sparkbrain"][0], 1.4); ck("vc", END, 1.4)
ck("red", 1, 0.0); ck("red", F_SLAM - 1, 0.0); ck("red", F_SLAM, 1.6); ck("red", F_SLAM + 10, 0.4); ck("red", S["slam"][1], 0.15); ck("red", S["slam"][1] + 1, 0.0)
ck("spk", 1, 0.0); ck("spk", F_SLAM, 0.0); ck("spk", F_SLAM + 2, 0.8); ck("spk", S["slam"][1], 0.5); ck("spk", S["sparkbrain"][0], 1.0); ck("spk", END, 1.3)
ck("t", 1, 0.0); ck("t", END, 60.0)
for fc in mc._fcurves(cx_m.node_tree.animation_data.action):
    for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
# bosh suyagining ensa qismi (qopqoq): "back" kadrida to'q sariq yonadi, zarbada qizil
def cap_mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    out = N["Material Output"]; N.remove(N["Principled BSDF"])
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.45
    fac = P.math_n(N, L, "POWER", lw.outputs["Facing"], 1.3)
    gl = value_node(m, "glow", 0.0); red = value_node(m, "red", 0.0)
    em = N.new("ShaderNodeEmission")
    cc = N.new("ShaderNodeMix"); cc.data_type = "RGBA"; cc.inputs[6].default_value = (1.0, 0.5, 0.08, 1); cc.inputs[7].default_value = (1.0, 0.04, 0.02, 1)
    L.new(P.math_n(N, L, "MINIMUM", red, 1.0), cc.inputs["Factor"]); L.new(cc.outputs[2], em.inputs["Color"])
    amt = P.math_n(N, L, "ADD", gl, red)
    L.new(P.math_n(N, L, "MULTIPLY", P.math_n(N, L, "ADD", fac, 0.25), P.math_n(N, L, "MULTIPLY", amt, 3.0)), em.inputs["Strength"])
    tr = N.new("ShaderNodeBsdfTransparent")
    mx = N.new("ShaderNodeMixShader"); L.new(P.math_n(N, L, "MULTIPLY", P.math_n(N, L, "ADD", fac, 0.2), P.math_n(N, L, "MINIMUM", amt, 1.0), clamp=True), mx.inputs[0])
    L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0])
    return m
capm = cap_mat("occ_cap")
SKZ0 = SKB[2][0]; SKC = Vector(((SKB[0][0] + SKB[0][1]) / 2, (SKB[1][0] + SKB[1][1]) / 2, (SKB[2][0] + SKB[2][1]) / 2))
bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=1.0, location=(0, 0, 0))
cap = bpy.context.object; cap.name = "occ_cap"
bm = bmesh.new(); bm.from_mesh(cap.data)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z > -0.45 or v.co.y < -0.55], context="VERTS"); bm.to_mesh(cap.data); bm.free()
for p_ in cap.data.polygons: p_.use_smooth = True
cap.data.materials.append(capm); cap.parent = headE
_hx, _hy, _hz = (SKB[0][1] - SKB[0][0]) / 2, (SKB[1][1] - SKB[1][0]) / 2, (SKB[2][1] - SKB[2][0]) / 2
cap.location = (SKC.x, SKC.y + 0.01, SKC.z + 0.004); cap.scale = (_hx * 0.97, _hy * 0.8, _hz * 1.01)
vis(cap, XR)
def capk(name, f, v): val_key(capm, name, f, v)
B0_, B1_ = S["back"]
capk("glow", 1, 0.0); capk("glow", B0_ + 30, 0.0); capk("glow", B0_ + 42, 1.0); capk("glow", B1_, 0.9); capk("glow", B1_ + 1, 0.15)
capk("glow", F_SLAM - 1, 0.15); capk("glow", S["slam"][1] + 1, 0.0)
capk("red", 1, 0.0); capk("red", F_SLAM - 1, 0.0); capk("red", F_SLAM, 1.5); capk("red", F_SLAM + 8, 0.4); capk("red", S["slam"][1], 0.1); capk("red", S["slam"][1] + 1, 0.0)
for fc in mc._fcurves(capm.node_tree.animation_data.action):
    for kp in fc.keyframe_points: kp.interpolation = "LINEAR"

# --- ko'rish yo'li: ko'z -> kesishma (xiazma) -> ensadagi ko'rish markazi, impulslar poyezdi
BZ = BR0.z - 0.82 * BR_S                                   # miyaning orqa uchi (Head z)
nerve_ms = []; nerves = []
for sx_ in (1, -1):
    pts = [(sx_ * 0.033, 0.088, 0.106), (sx_ * 0.024, 0.084, 0.088), (sx_ * 0.007, 0.08, 0.07), (sx_ * 0.014, 0.084, 0.05),
           (sx_ * 0.026, 0.092, 0.02), (sx_ * 0.032, 0.1, BZ + 0.035), (sx_ * 0.024, 0.11, BZ + 0.012), (sx_ * 0.016, 0.115, BZ + 0.004)]
    m = train_mat(f"onerve{sx_}", col=(0.9, 0.75, 0.4), pcol=(1.0, 0.6, 0.25)); nerve_ms.append(m)
    t_ = P.tube(f"onerve{sx_}", pts, 0.003, m, headE, taper=[1.0] * (len(pts) - 1) + [0.6]); nerves.append(t_)
for t_ in nerves: vis(t_, XR, recursive=False)
PA0, PA1 = S["path"]
for m in nerve_ms:
    val_key(m, "count", 1, 3.0); val_key(m, "amp", 1, 0.0); val_key(m, "phase", 1, 0.0); val_key(m, "glow", 1, 0.5)
    val_key(m, "amp", PA0 + 2, 0.0); val_key(m, "amp", PA0 + 8, 40.0); val_key(m, "phase", PA0 + 2, 0.0)
    val_key(m, "phase", PA1 + 1, (PA1 + 1 - PA0 - 2) / 8.0); val_key(m, "amp", PA1 + 1, 0.0)
    for fc in mc._fcurves(m.node_tree.animation_data.action):
        for kp in fc.keyframe_points: kp.interpolation = "CONSTANT" if "amp" in fc.data_path else "LINEAR"

# ======================================================================
# 4) UCHQUNLAR VA YULDUZCHALAR (xona va POV kadrlarida)
# ======================================================================
def star_mesh(name, n=4, r_in=0.16):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    c = bm.verts.new((0, 0, 0)); ring = []
    for i in range(2 * n):
        a = math.pi * i / n; rr = 1.0 if i % 2 == 0 else r_in
        ring.append(bm.verts.new((rr * math.cos(a), rr * math.sin(a), 0)))
    for i in range(2 * n): bm.faces.new((c, ring[i], ring[(i + 1) % (2 * n)]))
    bm.to_mesh(me); bm.free(); return me
def glow_mat(name, col, strength):
    """markazi oq, chetiga qarab rangli va shaffof (yulduzcha/uchqun)"""
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    out = N["Material Output"]; N.remove(N["Principled BSDF"])
    tc = N.new("ShaderNodeTexCoord"); sx = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sx.inputs[0])
    r = P.math_n(N, L, "SQRT", P.math_n(N, L, "ADD", P.math_n(N, L, "MULTIPLY", sx.outputs["X"], sx.outputs["X"]), P.math_n(N, L, "MULTIPLY", sx.outputs["Y"], sx.outputs["Y"])))
    k = P.math_n(N, L, "POWER", P.math_n(N, L, "SUBTRACT", 1.0, r, clamp=True), 1.6)
    cc = N.new("ShaderNodeMix"); cc.data_type = "RGBA"; cc.inputs[6].default_value = (*col, 1); cc.inputs[7].default_value = (1, 1, 0.95, 1)
    L.new(P.math_n(N, L, "POWER", k, 3.0), cc.inputs["Factor"])
    em = N.new("ShaderNodeEmission"); L.new(cc.outputs[2], em.inputs["Color"]); L.new(P.math_n(N, L, "MULTIPLY", k, strength), em.inputs["Strength"])
    tr = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader")
    L.new(P.math_n(N, L, "MULTIPLY", k, 3.0, clamp=True), mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], out.inputs[0])
    return m
STAR_COLS = ((1.0, 0.7, 0.1), (1.0, 0.85, 0.35), (0.25, 0.6, 1.0), (1.0, 0.4, 0.08))
star_ms = [glow_mat(f"star{i}", c, 5.0) for i, c in enumerate(STAR_COLS)]
spark_m = mat("spark_hot", (1.0, 0.55, 0.12), 0.5, emit=10.0)
spark_w = mat("spark_white", (0.9, 0.95, 1.0), 0.5, emit=14.0)
STARME = star_mesh("starme"); STARME6 = star_mesh("starme6", 5, 0.38)
def star_cloud(name, center, cam, f0, f1, n, spread, size, seed, parent=None, depth=None):
    """kamera tomonga qaragan miltillovchi yulduzchalar to'plami (center: mahalliy, parent fazosida)"""
    rnd = random.Random(seed); g = empty(name, tuple(center), parent); objs = []
    for k in range(n):
        o = bpy.data.objects.new(f"{name}{k}", STARME if rnd.random() < 0.7 else STARME6); sc.collection.objects.link(o); o.parent = g
        o.data.materials.append(rnd.choice(star_ms)) if not o.data.materials else None
        o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = rnd.choice(star_ms)
        d = depth or spread
        p = Vector((rnd.uniform(-spread[0], spread[0]), rnd.uniform(-d[1], d[1]), rnd.uniform(-spread[2], spread[2])))
        o.location = p
        t = o.constraints.new("TRACK_TO"); t.target = cam; t.track_axis = "TRACK_Z"; t.up_axis = "UP_Y"
        s0 = size * rnd.uniform(0.5, 1.3)
        # miltillash: tez kattalashib, kichrayib, qayta chaqnaydi
        f = f0 + rnd.randint(0, 8); o.scale = (0.0001,) * 3; o.keyframe_insert("scale", frame=f0 - 1)
        drift = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.5, 1))).normalized() * size * 3
        while f < f1:
            life = rnd.randint(6, 14)
            o.scale = (0.0001,) * 3; o.keyframe_insert("scale", frame=f)
            o.scale = (s0,) * 3; o.keyframe_insert("scale", frame=f + 2)
            o.scale = (s0 * 0.5,) * 3; o.keyframe_insert("scale", frame=f + life - 2)
            o.scale = (0.0001,) * 3; o.keyframe_insert("scale", frame=f + life)
            f += life + rnd.randint(0, 6)
        o.rotation_euler = (0, 0, 0)
        key(o, f0, loc=tuple(p)); key(o, f1, loc=tuple(p + drift))
        objs.append(o)
    vis(g, [(f0, f1)])
    return g
_UNIT = {}
def fast_sphere(name, r, loc, m, parent=None, sub=1):
    if sub not in _UNIT:
        bm_ = bmesh.new(); bmesh.ops.create_icosphere(bm_, subdivisions=sub, radius=1.0)
        me_ = bpy.data.meshes.new(f"unit_ico{sub}"); bm_.to_mesh(me_); bm_.free()
        for p_ in me_.polygons: p_.use_smooth = True
        me_.materials.append(m); _UNIT[sub] = me_
    o = bpy.data.objects.new(name, _UNIT[sub]); sc.collection.objects.link(o)
    o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = m
    o.location = loc; o.scale = (r,) * 3
    if parent: o.parent = parent
    return o
def spark_burst(name, origin, f0, n, speed, seed, dirn=None, spread=1.0, life=(5, 10), mats=None, size=(0.0015, 0.003), parent=None):
    """uchqunlar: nuqtadan otilib chiqadi (motion blur iz beradi), tortishish bilan tushadi, so'nadi"""
    rnd = random.Random(seed); g = empty(name, tuple(origin), parent)
    for k in range(n):
        rr_ = rnd.uniform(*size)
        o = fast_sphere(f"{name}{k}", rr_, (0, 0, 0), rnd.choice(mats or (spark_m, spark_w)), parent=g)
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)))
        if dirn is not None: d = (Vector(dirn).normalized() + d * spread)
        v = d.normalized() * speed * rnd.uniform(0.4, 1.2)
        fs = f0 + rnd.randint(0, 3); L_ = rnd.randint(*life)
        key(o, f0 - 1, loc=(0, 0, 0), scale=0.0001); key(o, fs, loc=(0, 0, 0), scale=rr_)
        for j in range(1, L_ + 1):
            p = v * j + Vector((0, 0, -0.0012 * j * j)); key(o, fs + j, loc=tuple(p), scale=max(0.0001, rr_ * (1 - j / L_)))
        interp(o, "LINEAR", "location")
    return g

# ======================================================================
# 5) NEYRONLAR (mikro dunyo, uyqusizlik.py dan): tinch impulslar -> hamma birdan yonadi
# ======================================================================
NEP = V(0.0, 80.0, 0.0)
neu_g = empty("neu_grp", (0, 0, 0))            # bolalar dunyo koordinatasida (ota (0,0,0) da)
def noisy(o, strength=0.05, scale=0.5):
    t = bpy.data.textures.new(o.name + "_n", "CLOUDS"); t.noise_scale = scale
    d = o.modifiers.new("n", "DISPLACE"); d.texture = t; d.strength = strength
dend_ms = []
for i in range(4):
    m = train_mat(f"dend{i}", col=(0.06, 0.16, 0.75), pcol=(0.2, 0.55, 1.0))
    bb = m.node_tree.nodes["Principled BSDF"]; bb.inputs["Subsurface Weight"].default_value = 0.5; bb.inputs["Subsurface Scale"].default_value = 0.05
    bb.inputs["Coat Weight"].default_value = 0.5
    dend_ms.append(m)
soma_m = mat("soma", (0.1, 0.25, 0.9), 0.35, sss=0.7, emit=1.2, emit_col=(0.15, 0.4, 1.0), coat=0.5)
soma_m.node_tree.nodes["Principled BSDF"].inputs["Subsurface Scale"].default_value = 0.1
sglow = soma_m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
def wander(p0, d, steps, step, rnd, wig=0.55):
    pts = [p0.copy()]; p = p0.copy(); d = d.normalized()
    for _ in range(steps):
        d = (d + Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))) * wig).normalized()
        p = p + d * step; pts.append(p.copy())
    return pts
def taper(n, a=1.0, b=0.15): return [a + (b - a) * i / (n - 1) for i in range(n)]
def neuron(name, c, parent, seed, n_dend=6, axon=None, r=0.38):
    rnd = random.Random(seed); c = Vector(c)
    so = sphere(name + "_soma", r, tuple(c), soma_m, scale=(1.0, 0.85, 1.1), sub=4, parent=parent)
    so.rotation_euler = (rnd.uniform(0, 3), rnd.uniform(0, 3), rnd.uniform(0, 3)); noisy(so, 0.08, 0.35)
    for k in range(n_dend):
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.8, 0.8))).normalized()
        pts = wander(c + d * r * 0.8, d, rnd.randint(4, 6), 0.5, rnd)
        P.tube(f"{name}_d{k}", [tuple(p) for p in pts], 0.075, rnd.choice(dend_ms), parent, taper=taper(len(pts), 1.0, 0.2))
        if len(pts) > 3:
            bd = (pts[3] - pts[2]).normalized() + Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)))
            bp = wander(pts[2], bd, rnd.randint(2, 4), 0.4, rnd)
            P.tube(f"{name}_b{k}", [tuple(p) for p in bp], 0.04, rnd.choice(dend_ms), parent, taper=taper(len(bp), 1.0, 0.25))
    if axon:
        pts = wander(c + Vector(axon).normalized() * r * 0.8, Vector(axon), 12, 0.7, rnd, wig=0.25)
        P.tube(f"{name}_ax", [tuple(p) for p in pts], 0.06, rnd.choice(dend_ms), parent, taper=taper(len(pts), 1.0, 0.6))
    return so
rn = random.Random(31)
SOMAS = [Vector((0, 0, 0))]
neuron("N0", NEP, neu_g, 1, n_dend=7, axon=(1, 0.3, -0.2))
for i in range(22):
    for _ in range(50):
        p = Vector((rn.uniform(-6, 6), rn.uniform(-3, 9), rn.uniform(-3.5, 3.5)))
        if all((p - q).length > 2.0 for q in SOMAS): break
    SOMAS.append(p)
    neuron(f"N{i + 1}", NEP + p, neu_g, 10 + i, n_dend=5, axon=Vector((rn.uniform(-1, 1), rn.uniform(-1, 1), rn.uniform(-0.4, 0.4))))
spm = mat("neu_speck", (0.5, 0.7, 1.0), emit=4.0)
for i in range(140):
    p = NEP + Vector((rn.uniform(-8, 8), rn.uniform(-5, 11), rn.uniform(-4.5, 4.5)))
    fast_sphere(f"nspeck{i}", rn.uniform(0.01, 0.03), tuple(p), spm, parent=neu_g)
NE0, NE1 = S["neurons"]; FI0, FI1 = S["fire"]
for i, m in enumerate(dend_ms):
    val_key(m, "count", 1, 1.0 + i * 0.5); val_key(m, "glow", 1, 0.12); val_key(m, "amp", 1, 4.0); val_key(m, "phase", 1, 0.0)
    val_key(m, "phase", F_FIRE, (F_FIRE - NE0) / (40.0 + 9 * i))
    val_key(m, "count", F_FIRE - 1, 1.0 + i * 0.5); val_key(m, "count", F_FIRE, 6.0)
    val_key(m, "amp", F_FIRE - 1, 4.0); val_key(m, "amp", F_FIRE, 16.0); val_key(m, "glow", F_FIRE - 1, 0.12); val_key(m, "glow", F_FIRE, 1.0)
    val_key(m, "glow", FI1, 0.6); val_key(m, "phase", FI1 + 1, (F_FIRE - NE0) / (40.0 + 9 * i) + (FI1 + 1 - F_FIRE) / 5.0)
    for fc in mc._fcurves(m.node_tree.animation_data.action):
        for kp in fc.keyframe_points: kp.interpolation = "CONSTANT" if ("count" in fc.data_path) else "LINEAR"
sglow.default_value = 1.2; sglow.keyframe_insert("default_value", frame=1); sglow.keyframe_insert("default_value", frame=F_FIRE - 1)
for f_ in range(F_FIRE, FI1 + 1, 3):
    sglow.default_value = 5.0 if (f_ - F_FIRE) % 6 == 0 else 2.5; sglow.keyframe_insert("default_value", frame=f_)
interp(soma_m.node_tree, "CONSTANT")
# elektr chaqmoqlari: somalar orasida zigzag
bolt_m = mat("bolt", (0.6, 0.85, 1.0), 0.5, emit=30.0)
rb = random.Random(44); BOLTS = []
def zigzag(a, b, n, jit, rnd):
    pts = []
    for i in range(n + 1):
        t = i / n; p = a.lerp(b, t)
        if 0 < i < n: p = p + Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))) * jit
        pts.append(tuple(p))
    return pts
for k in range(26):
    i, j = rb.sample(range(len(SOMAS)), 2)
    a, b = SOMAS[i], SOMAS[j]
    if (a - b).length > 6.5: continue
    o = P.tube(f"bolt{k}", zigzag(NEP + a, NEP + b, 10, 0.35, rb), 0.025, bolt_m, neu_g, res=6)
    on = []; f_ = F_FIRE + rb.randint(0, 3)
    while f_ < FI1:
        on += list(range(f_, f_ + rb.randint(1, 3))); f_ += rb.randint(3, 8)
    BOLTS.append((o, on))
vis(neu_g, NEU)
for o, on in BOLTS: frames_vis(o, on)

# ======================================================================
# 6) POV: qorong'ilikdagi chaqnashlar -> yorug'lik ("light" kadri), ishqalash.py shader'i
# ======================================================================
POVP = V(0.0, -40.0, 1.5)
pov_m = bpy.data.materials.new("pov"); pov_m.use_nodes = True
N = pov_m.node_tree.nodes; L = pov_m.node_tree.links; N.remove(N["Principled BSDF"])
tc = N.new("ShaderNodeTexCoord")
T_ = value_node(pov_m, "t", 0.0); FL_ = value_node(pov_m, "flash", 0.0); DO_ = value_node(pov_m, "dots", 0.0); WH_ = value_node(pov_m, "white", 0.0)
def n4(scale, detail=4.0, dist=0.0, wmul=1.0):
    n = N.new("ShaderNodeTexNoise"); n.noise_dimensions = "4D"; n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = detail
    n.inputs["Distortion"].default_value = dist; L.new(tc.outputs["Object"], n.inputs["Vector"]); L.new(P.math_n(N, L, "MULTIPLY", T_, wmul), n.inputs["W"]); return n
base = n4(2.0, 3.0, 0.5, 0.3)
basec = N.new("ShaderNodeMix"); basec.data_type = "RGBA"; L.new(base.outputs["Fac"], basec.inputs["Factor"])
basec.inputs[6].default_value = (0.0, 0.0, 0.0, 1); basec.inputs[7].default_value = (0.03, 0.02, 0.05, 1)
fl_n = n4(1.6, 2.0, 1.5, 2.2)
flash = P.math_n(N, L, "MULTIPLY", P.math_n(N, L, "POWER", fl_n.outputs["Fac"], 12.0), P.math_n(N, L, "MULTIPLY", FL_, 30.0))
vor = N.new("ShaderNodeTexVoronoi"); vor.voronoi_dimensions = "4D"; vor.inputs["Scale"].default_value = 7.0
L.new(tc.outputs["Object"], vor.inputs["Vector"]); L.new(P.math_n(N, L, "MULTIPLY", T_, 1.3), vor.inputs["W"])
dot = P.math_n(N, L, "MULTIPLY", P.math_n(N, L, "POWER", P.math_n(N, L, "SUBTRACT", 1.0, P.math_n(N, L, "MULTIPLY", vor.outputs["Distance"], 16.0), clamp=True), 2.0), DO_)
e1 = N.new("ShaderNodeEmission"); L.new(basec.outputs[2], e1.inputs["Color"]); e1.inputs["Strength"].default_value = 1.0
e2 = N.new("ShaderNodeEmission"); e2.inputs["Color"].default_value = (1.0, 0.55, 0.2, 1); L.new(P.math_n(N, L, "ADD", flash, P.math_n(N, L, "MULTIPLY", WH_, 3.0)), e2.inputs["Strength"])
e4 = N.new("ShaderNodeEmission"); e4.inputs["Color"].default_value = (1.0, 0.85, 0.45, 1); L.new(P.math_n(N, L, "MULTIPLY", dot, 20.0), e4.inputs["Strength"])
a1 = N.new("ShaderNodeAddShader"); L.new(e1.outputs[0], a1.inputs[0]); L.new(e2.outputs[0], a1.inputs[1])
a3 = N.new("ShaderNodeAddShader"); L.new(a1.outputs[0], a3.inputs[0]); L.new(e4.outputs[0], a3.inputs[1])
L.new(a3.outputs[0], N["Material Output"].inputs["Surface"])
povpl = plane("pov_plane", (2.0, 2.0), tuple(POVP), pov_m, rot=(90, 0, 0))
LI0, LI1 = S["light"]
val_key(pov_m, "t", 1, 0.0); val_key(pov_m, "t", LI0, 0.0); val_key(pov_m, "t", LI1 + 1, 6.0)
for fc in mc._fcurves(pov_m.node_tree.animation_data.action):
    for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
for f_, fv, dv, wv in ((LI0, 0.0, 0.0, 0.0), (LI0 + 2, 0.7, 0.0, 0.0), (LI0 + 4, 0.15, 0.0, 0.0), (LI0 + 7, 1.0, 0.1, 0.0),
                       (F_LIGHT - 1, 0.6, 0.3, 0.0), (F_LIGHT + 1, 1.6, 0.6, 0.12), (F_LIGHT + 4, 1.0, 0.9, 0.0), (F_LIGHT + 12, 1.3, 1.0, 0.0),
                       (LI1, 0.9, 1.0, 0.0)):
    val_key(pov_m, "flash", f_, fv); val_key(pov_m, "dots", f_, dv); val_key(pov_m, "white", f_, wv)
vis(povpl, POVR)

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
# 1 ILGAK: poldan, keng ob'ektiv; Megan kameraga qarab yurib keladi, eshikka uriladi
H0, H1 = S["hook"]
c = abs_cam("hook", [(H0, V(MX - 1.3, DOOR_Y - 0.55, 0.55)), (F_HIT, V(MX - 1.1, DOOR_Y - 0.42, 0.62)), (H1, V(MX - 0.95, DOOR_Y - 0.36, 0.7))],
            [(H0, V(MX, DOOR_Y + 1.0, 1.1)), (F_HIT, V(MX, DOOR_Y + 0.25, 1.38)), (H1, V(MX, DOOR_Y + 0.2, 1.4))], 18, 2.8)
lens_keys(c, [(H0, 17), (F_HIT, 19), (F_HIT + 3, 24), (H1, 25)]); shake(c, F_HIT, F_HIT + 14, 0.03, seed=1)
# 2 yulduzchalar: yuzga yaqin, sekin push-in
ST0, ST1 = S["stars"]
c = rel_cam("stars", faceT, 38, 2.0, [(ST0, V(0.22, -0.48, -0.2)), (ST1, V(0.14, -0.34, -0.14))])
shake(c, ST0, ST0 + 10, 0.006, seed=2)
# 3 POV: ko'zdan, chayqalib turadi, xona xira
PV0, PV1 = S["pov"]
povc = shot_cam("pov", (0, 0, 0), None, 22, 1.4, focus=0.35)
povc.parent = rig("pov", eyeE)
for f_, rx, ry, rz in ((PV0, 80, 0, -8), (PV0 + 10, 76, 7, 4), (PV0 + 22, 82, -5, -6), (PV0 + 33, 78, 4, 8), (PV1, 81, -3, 2)):
    povc.rotation_euler = (R(rx), R(ry), R(125 + rz))      # eshik oldida: xona tomonga (-X) qaraydi; povc.keyframe_insert("rotation_euler", frame=f_)
# 4 rentgen ko'zlar: oldidan, ko'zlar yonidan ichkariga
XE0, XE1 = S["xeyes"]
c = rel_cam("xeyes", faceT, 26, 4.0, [(XE0, V(0.08, -0.36, 0.03)), (XE1, V(0.05, -0.17, 0.025))], track=midT)
lens_keys(c, [(XE0, 26), (XE1, 20)])
# 5 orqa: bosh atrofida aylanib, ensa tomonga
BA0, BA1 = S["back"]
c = rel_cam("back", headE, 30, 4.5, [(BA0, V(0.42, -0.3, 0.14)), (BA0 + 23, V(0.5, 0.05, 0.14)), (BA0 + 46, V(0.32, 0.38, 0.14)), (BA1, V(0.12, 0.42, 0.13))], track=midT)
# 6 ko'rish markazi: ensadan push-in
CO0, CO1 = S["cortex"]
c = rel_cam("cortex", headE, 34, 4.0, [(CO0, V(0.16, 0.42, 0.16)), (CO1, V(0.08, 0.26, 0.12))], track=backT)
# 7 ko'rish yo'li: yondan, yonlama siljish
c = rel_cam("path", headE, 32, 5.0, [(PA0, V(0.46, -0.12, 0.14)), (PA1, V(0.44, 0.12, 0.13))], track=midT)
# 8 sekin takror: yondan (−X), bosh va eshik
RP0, RP1 = S["replay"]; HR = HIT_W
c = rel_cam("replay", headE, 30, 6.0, [(RP0, V(-1.15, 0.3, 0.12)), (RP1, V(-0.95, 0.12, 0.1))], track=midT)
shake(c, F_RHIT, F_RHIT + 20, 0.012, seed=8)
# 9 zarba: yondan yaqin, crash zoom + silkinish
SL0, SL1 = S["slam"]
c = rel_cam("slam", headE, 30, 8.0, [(SL0, V(-0.75, 0.14, 0.12)), (F_SLAM - 1, V(-0.62, 0.12, 0.11)), (F_SLAM + 2, V(-0.48, 0.1, 0.1)), (SL1, V(-0.46, 0.1, 0.1))], track=midT)
lens_keys(c, [(SL0, 26), (F_SLAM - 1, 30), (F_SLAM + 2, 38), (SL1, 40)]); shake(c, F_SLAM, F_SLAM + 12, 0.014, seed=9)
# 10 neyronlar: tarmoq ichidan uchib o'tish
c = abs_cam("neurons", [(NE0, NEP + V(1.5, -7.5, 1.2)), (NE1, NEP + V(0.6, -3.4, 0.5))], [(NE0, NEP + V(0, 1.0, 0)), (NE1, NEP + V(0, 0.5, 0))], 24, 2.8)
# 11 yonish: crash zoom + silkinish
c = abs_cam("fire", [(FI0, NEP + V(-2.4, -4.6, 1.0)), (F_FIRE - 1, NEP + V(-2.0, -3.9, 0.8)), (F_FIRE + 2, NEP + V(-1.8, -3.6, 0.65)), (FI1, NEP + V(-1.65, -3.35, 0.6))],
            [(FI0, NEP), (FI1, NEP + V(0, 0.2, 0))], 22, 2.8)
lens_keys(c, [(FI0, 20), (F_FIRE - 1, 22), (F_FIRE + 2, 30), (FI1, 32)]); shake(c, F_FIRE, F_FIRE + 14, 0.12, seed=11)
# 12 chaqnashlar: ensa atrofida aylanma
SB0, SB1 = S["sparkbrain"]
c = rel_cam("sparkbrain", headE, 32, 4.0, [(SB0, V(-0.34, 0.24, 0.2)), (SB0 + 26, V(-0.1, 0.38, 0.18)), (SB1, V(0.2, 0.32, 0.17))], track=backT)
# 13 POV yorug'lik
c = shot_cam("light", tuple(POVP + V(0, -0.55, 0)), None, 30)
for f_, rz, y in ((LI0, 0, -0.55), (LI1, -12, -0.42)):
    c.rotation_euler = (R(90), R(rz), 0); c.keyframe_insert("rotation_euler", frame=f_)
    c.location = tuple(POVP + V(0, y, 0)); c.keyframe_insert("location", frame=f_)
shake(c, F_LIGHT, F_LIGHT + 6, 0.01, seed=13)
# 14 oxiri: past burchakdan yuzga, orqaga tortilish
FN0, FN1 = S["final"]
c = rel_cam("final", faceT, 30, 2.2, [(FN0, V(0.12, -0.3, -0.22)), (FN1, V(0.26, -0.58, -0.36))])
for n, cam in CAMS.items():
    for fc in fcurves(cam):
        for k in fc.keyframe_points:
            if k.interpolation == "BEZIER": k.interpolation = "LINEAR"
    for fc in fcurves(cam.data):
        for k in fc.keyframe_points: k.interpolation = "LINEAR"
for f, n in SHOTS:
    sc.timeline_markers.new(n, frame=f).camera = CAMS[n]
sc.camera = CAMS["hook"]

# --- uchqun/yulduzcha joylari (kameralar tayyor bo'lgach)
spark_burst("hit_sp", HIT_W + V(0, 0.01, 0.01), F_HIT, 36, 0.035, 5, dirn=(0, 1, 0.6), spread=0.9, life=(5, 11))
vis(bpy.data.objects["hit_sp"], [(H0, H1)])
star_cloud("st_face", (0.0, 0.01, 0.14), CAMS["stars"], ST0, ST1, 22, (0.14, 0.08, 0.05), 0.016, 21, parent=headE)
for i, f_ in enumerate(range(ST0 + 2, ST1 - 6, 11)):
    g = spark_burst(f"st_sp{i}", (0.0, 0.08, 0.16), f_, 12, 0.012, 60 + i, life=(4, 8), size=(0.0008, 0.0016), parent=headE)
    vis(g, [(ST0, ST1)])
star_cloud("st_pov", (0.0, 0.0, -0.45), povc, PV0, PV1, 22, (0.32, 0.5, 0.15), 0.03, 22, parent=povc, depth=(0, 0.5, 0))
for i, f_ in enumerate(range(PV0, PV1 - 4, 8)):
    g = spark_burst(f"pov_sp{i}", (0.0, 0.0, -0.5), f_, 14, 0.03, 80 + i, life=(4, 8), size=(0.002, 0.004), parent=povc)
    vis(g, [(PV0, PV1)])
star_cloud("st_final", (0.0, 0.01, 0.15), CAMS["final"], FN0, FN1 + 2, 24, (0.15, 0.09, 0.06), 0.016, 23, parent=headE)
for i, f_ in enumerate(range(FN0, FN1 - 4, 9)):
    g = spark_burst(f"fn_sp{i}", (0.0, 0.08, 0.17), f_, 12, 0.012, 90 + i, life=(4, 8), size=(0.0008, 0.0016), parent=headE)
    vis(g, [(FN0, FN1)])
LC = CAMS["light"]
star_cloud("st_light", (0.0, 0.0, -0.4), LC, LI0 + 4, LI1 + 2, 26, (0.3, 0.5, 0.12), 0.026, 24, parent=LC, depth=(0, 0.5, 0))
for i, f_ in enumerate(range(LI0 + 2, LI1 - 3, 7)):
    g = spark_burst(f"li_sp{i}", (0.0, 0.0, -0.5), f_, 16, 0.03, 120 + i, life=(4, 8), size=(0.002, 0.004), parent=LC)
    vis(g, [(LI0, LI1)])
for o in room_objs: vis(o, ROOM)
for o in cab_parts:                              # POV da kamera eshikka juda yaqin (ichiga kirib qoladi): yashiriladi
    vis(o, rng("hook", "stars", "final", "replay"))
door.hide_render = False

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
WORLD = {"room": (0.05, (0.004, 0.008, 0.02), 1.0), "xr": (0.0, (0.004, 0.01, 0.028), 1.0), "neu": (0.0, (0.004, 0.012, 0.05), 1.0),
         "pov": (0.0, (0, 0, 0), 0.0)}
def world_of(n):
    return "room" if n in ROOMN else "xr" if n in XRN else "neu" if n in NEUN else "pov"
for f, n in SHOTS:
    es, col, cs = WORLD[world_of(n)]
    bg_env.inputs[1].default_value = es; bg_env.inputs[1].keyframe_insert("default_value", frame=f)
    bg_col.inputs[0].default_value = (*col, 1); bg_col.inputs[0].keyframe_insert("default_value", frame=f)
    bg_col.inputs[1].default_value = cs; bg_col.inputs[1].keyframe_insert("default_value", frame=f)
interp(w.node_tree, "CONSTANT")
FT = empty("faceKeyT"); cl_ = FT.constraints.new("COPY_LOCATION"); cl_.target = faceT
# xona (kechqurun): stol lampasi, noutbuk, shift, shkaf ustidan iliq kalit, orqadan sovuq kontur
area("lamp_key", (1.2, -1.35, 1.3), 0.25, (1.0, 0.68, 0.38), lights_for(ROOM, 40.0), target=FT)
area("lap_glow", tuple(LAP + V(0, -0.05, 0.25)), 0.3, (0.6, 0.75, 1.0), lights_for(ROOM, 6.0), target=FT)
area("ceil_fill", (0.6, 1.0, 2.6), 2.0, (1.0, 0.85, 0.7), lights_for(ROOM, 30.0), target=empty("cfT", (0.8, 1.0, 0)))
area("hall_key", (0.7, -0.2, 2.3), 0.8, (1.0, 0.82, 0.62), lights_for(ROOM, 55.0), target=FT)
area("back_rim", (1.2, 2.3, 2.2), 1.0, (0.55, 0.7, 1.0), lights_for(ROOM, 60.0), target=FT)
area("face_fill", (1.0, -0.6, 1.5), 0.5, (1.0, 0.9, 0.82), lights_for(rng("stars", "final"), 12.0), target=FT)
point("lamp_bulb", (1.22, -1.38, 1.18), 0.02, (1.0, 0.7, 0.4), lights_for(ROOM, 6.0))
# sekin takrorda eshik va shkaf ko'rinadi (rentgen fonida)
area("rp_door", (MX - 0.6, DOOR_Y + 0.9, 2.4), 0.8, (0.8, 0.9, 1.0), lights_for([S["replay"]], 30.0), target=empty("rpT", (MX, DOOR_Y, 1.8)))
# rentgen
HT = empty("xrT"); clh = HT.constraints.new("COPY_LOCATION"); clh.target = headE
XRP = V(MX, YH, 0)
area("X_key", tuple(XRP + V(1.2, -1.2, 2.0)), 1.0, (0.8, 0.9, 1.0), lights_for(XR, 25.0), target=HT)
area("X_rim", tuple(XRP + V(-1.0, 0.8, 1.8)), 1.0, (0.3, 0.55, 1.0), lights_for(XR, 30.0), target=HT)
point("X_back", tuple(XRP + V(0.0, 0.6, 1.6)), 0.2, (1.0, 0.6, 0.3), lights_for(rng("cortex", "sparkbrain"), 6.0))
# neyronlar
NT = empty("neuT", tuple(NEP))
area("N_key", tuple(NEP + V(4, -6, 6)), 4.0, (0.6, 0.75, 1.0), lights_for(NEU, 110.0), target=NT)
area("N_rim", tuple(NEP + V(-6, 8, 3)), 4.0, (0.4, 0.5, 1.0), lights_for(NEU, 100.0), target=NT)

# ======================================================================
# 9) RENDER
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
if os.environ.get("THREADS"): r.threads_mode = "FIXED"; r.threads = int(os.environ["THREADS"])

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
