# Aylangandan keyin bosh aylanishi (vestibulyar apparat) — Zack D. Films uslubida 34.3 s video (823 kadr, 24 fps, 9:16).
# Asos: zack_test/scene3.py + mixchar.py; yordamchilar zack_test/ishqalash/ishqalash.py dan (xona, rentgen, kamera);
# egri chiziqlar/miya: zack_test/burish/parts.py. Kadr rejasi: STORYBOARD.md
# Assetlar: zack_test/tools/get_aylanish.sh (+ bosh suyagi: bk_get.sh "female skull" 49c13194, gltf-transform copy)
# Render: OUT=/tmp/claude-0/frames/ SAMPLES=8 PCT=38 /tmp/claude-0/bvenv/bin/python -I zack_test/aylanish/aylanish.py --render
# Sinov:  FRAMES=30,200,300,480,700 PCT=35 OUT=/tmp/claude-0/test/ ... --render
import bpy, math, sys, os, random, bmesh
HERE = os.path.dirname(os.path.abspath(__file__))
ZT = os.path.dirname(HERE)
sys.path.insert(0, ZT); sys.path.insert(0, os.path.join(ZT, "burish")); sys.path.insert(0, HERE)
from mathutils import Vector, Matrix, Euler, Quaternion
import mixchar as mc

R = math.radians
OUT = os.environ.get("OUT", "/tmp/claude-0/frames/")
PH = os.environ.get("PH_DIR", "/tmp/claude-0/assets/ph/")
BK = os.environ.get("BK_DIR", "/tmp/claude-0/assets/bk/")
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
import parts as P
P.VIEWPORT_OFF = True
sc = bpy.context.scene
sc.render.fps = 24
END = 823
sc.frame_start, sc.frame_end = 1, END

# ---------------- kadrlar (ovoz so'zlariga bog'langan: kadr = round(t*24)+1, STORYBOARD.md) ----------------
SHOTS = [(1, "hook"), (46, "stop"), (68, "pov"), (118, "wobble"), (160, "xin"), (187, "ear"), (248, "canal"),
         (331, "spintop"), (373, "together"), (416, "halt"), (468, "tea"), (516, "inertia"), (591, "hairs"),
         (625, "brain"), (696, "eyes"), (751, "clash"), (792, "fall")]
S = {}
for i, (f, n) in enumerate(SHOTS):
    S[n] = (f, (SHOTS[i + 1][0] - 1) if i + 1 < len(SHOTS) else END)
def rng(*names): return [S[n] for n in names]
ROOMN = ("hook", "stop", "pov", "wobble", "spintop", "eyes", "fall")
XRN = ("xin", "ear", "brain", "clash")
CANN = ("canal", "together", "halt", "inertia", "hairs")
TEAN = ("tea",)
ROOM = rng(*ROOMN); XR = rng(*XRN); CANR = rng(*CANN); TEAR = rng(*TEAN)
F_BAL = 215         # "muvozanat"
F_TUK = 302         # "tukchalar"
F_SPIN2 = 331       # yana aylanadi
F_HALT = 439        # "to'xta(ganingizda)" — kanal devori to'xtaydi
F_TEA = 478         # istakan to'xtaydi
F_YOLG = 667        # "yolg'on"
F_CLASH = 770       # "ziddiyat"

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

def look_quat(loc, tgt, roll=0.0):
    q = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y")
    return q @ Quaternion((0, 0, 1), R(roll))
def cam_keys(cam, f0, f1, loc_fn, tgt_fn, roll_fn=lambda f: 0.0, step=1):
    """kamera joylashuvi va burilishini har kadrda hisoblab kalitlaydi (roll = gollandcha qiyshayish)"""
    cam.rotation_mode = "QUATERNION"; prev = None
    for f in list(range(f0, f1 + 1, step)) + ([f1] if (f1 - f0) % step else []):
        p = Vector(loc_fn(f)); q = look_quat(p, tgt_fn(f), roll_fn(f))
        if prev is not None and prev.dot(q) < 0: q.negate()
        prev = q
        cam.location = p; cam.keyframe_insert("location", frame=f)
        cam.rotation_quaternion = q; cam.keyframe_insert("rotation_quaternion", frame=f)
def free_cam(name, lens, fstop=None, focus=None, clip=0.01):
    c = shot_cam(name, (0, 0, 0), None, lens, fstop, focus=focus, clip=clip)
    return c
def wpos(o, f):
    sc.frame_set(f); bpy.context.view_layer.update(); return o.matrix_world.translation.copy()

# ======================================================================
# 1) XONA (kunduzi): katta deraza (Megan orqasida), divan, javon, gilam
# ======================================================================
room_objs = []
def R_(o): room_objs.append(o); return o
floor_m = pbr("floor", "laminate_floor_02", 0.5)
wall_m = pbr("wall", "painted_plaster_wall", 0.6, tint=(0.95, 0.9, 0.82))
X0, X1, Y0, Y1, HZ_ = -2.8, 2.8, -2.8, 2.6, 2.7
R_(plane("floor", (X1 - X0, Y1 - Y0), ((X0 + X1) / 2, (Y0 + Y1) / 2, 0), floor_m))
ceil = R_(box("ceil", (X1 - X0, Y1 - Y0, 0.05), ((X0 + X1) / 2, (Y0 + Y1) / 2, HZ_ + 0.025), mat("ceil_m", (0.92, 0.92, 0.9), 0.8)))
R_(box("wall_L", (0.1, Y1 - Y0, HZ_), (X0 - 0.05, (Y0 + Y1) / 2, HZ_ / 2), wall_m))
R_(box("wall_R", (0.1, Y1 - Y0, HZ_), (X1 + 0.05, (Y0 + Y1) / 2, HZ_ / 2), wall_m))
R_(box("wall_B", (X1 - X0, 0.1, HZ_), ((X0 + X1) / 2, Y0 - 0.05, HZ_ / 2), wall_m))
WX0, WX1, WZ0, WZ1 = -1.0, 1.0, 0.75, 2.3
R_(box("wall_F1", (WX0 - X0, 0.1, HZ_), ((X0 + WX0) / 2, Y1 + 0.05, HZ_ / 2), wall_m))
R_(box("wall_F2", (X1 - WX1, 0.1, HZ_), ((WX1 + X1) / 2, Y1 + 0.05, HZ_ / 2), wall_m))
R_(box("wall_F3", (WX1 - WX0, 0.1, WZ0), ((WX0 + WX1) / 2, Y1 + 0.05, WZ0 / 2), wall_m))
R_(box("wall_F4", (WX1 - WX0, 0.1, HZ_ - WZ1), ((WX0 + WX1) / 2, Y1 + 0.05, (WZ1 + HZ_) / 2), wall_m))
frame_m = mat("win_frame", (0.93, 0.93, 0.9), 0.4)
WC = Vector(((WX0 + WX1) / 2, Y1 + 0.05, (WZ0 + WZ1) / 2)); WW, WH = WX1 - WX0, WZ1 - WZ0
for nm, sz, off in (("wf_t", (WW + 0.04, 0.12, 0.05), (0, 0, WH / 2)), ("wf_b", (WW + 0.04, 0.2, 0.06), (0, -0.05, -WH / 2)),
                    ("wf_l", (0.05, 0.12, WH), (-WW / 2, 0, 0)), ("wf_r", (0.05, 0.12, WH), (WW / 2, 0, 0)),
                    ("wf_m", (0.04, 0.08, WH), (0, 0, 0)), ("wf_h", (WW, 0.08, 0.04), (0, 0, WH * 0.18))):
    R_(box(nm, sz, tuple(WC + Vector(off)), frame_m))
for x in (WX0 - 0.28, WX1 + 0.28):
    c_ = R_(box("curtain", (0.5, 0.06, 2.45), (x, Y1 - 0.1, 1.3), mat("curtain_m", (0.78, 0.84, 0.86), 0.9, sss=0.1)))
    d_ = c_.modifiers.new("wave", "WAVE"); d_.height = 0.04; d_.width = 0.12; d_.narrowness = 1; d_.use_y = False; d_.speed = 0
R_(box("baseboard", (X1 - X0, 0.03, 0.1), (0, Y0 + 0.015, 0.05), frame_m))
R_(box("baseboard2", (0.03, Y1 - Y0, 0.1), (X0 + 0.015, (Y0 + Y1) / 2, 0.05), frame_m))
R_(box("baseboard3", (0.03, Y1 - Y0, 0.1), (X1 - 0.015, (Y0 + Y1) / 2, 0.05), frame_m))
# tashqarida: maysa, daraxtlar, qarshidagi uylar (derazadan ko'rinadi)
R_(plane("out_ground", (60, 40), (0, Y1 + 20, -0.4), mat("out_grass", (0.12, 0.2, 0.06), 0.9)))
rw = random.Random(3)
leaf_ms = [mat("leaf_a", (0.08, 0.2, 0.05), 0.8), mat("leaf_b", (0.14, 0.26, 0.07), 0.8)]
trunk_m = mat("trunk", (0.12, 0.08, 0.05), 0.9)
crown_tex = bpy.data.textures.new("crown_n", "CLOUDS"); crown_tex.noise_scale = 0.5; crown_tex.noise_depth = 3
for i in range(6):
    x = -7 + i * 2.8 + rw.uniform(-0.6, 0.6); y = Y1 + rw.uniform(5, 11); h = rw.uniform(3.0, 5.5)
    R_(cyl(f"trunk{i}", 0.12, h * 0.5, (x, y, h * 0.25 - 0.4), trunk_m))
    cr_ = R_(sphere(f"crown{i}", h * 0.32, (x, y, h * 0.62), rw.choice(leaf_ms), scale=(1, 1, 1.15), sub=4))
    dsp = cr_.modifiers.new("d", "DISPLACE"); dsp.texture = crown_tex; dsp.strength = h * 0.12
bld_m = mat("bld_far", (0.75, 0.7, 0.62), 0.8)
for i in range(5):
    x = -9 + i * 4.5 + rw.uniform(-0.5, 0.5); h = rw.uniform(6, 12)
    R_(box(f"bld{i}", (3.2, 2.0, h), (x, Y1 + 18 + rw.uniform(0, 4), h / 2 - 0.4), bld_m))
# mebel
R_(import_gltf(PH + "Sofa_01/Sofa_01.gltf", (X0 + 0.5, 0.4, 0), 90, 1.0))
R_(import_gltf(PH + "modern_coffee_table_01/modern_coffee_table_01.gltf", (X0 + 1.45, 0.4, 0), 90, 1.0))
R_(import_gltf(PH + "potted_plant_01/potted_plant_01.gltf", (X1 - 0.4, Y1 - 0.4, 0), 20, 1.3))
R_(import_gltf(PH + "potted_plant_01/potted_plant_01.gltf", (X0 + 0.4, Y1 - 0.45, 0), 70, 1.1))
R_(import_gltf(PH + "fancy_picture_frame_01/fancy_picture_frame_01.gltf", (1.85, Y1 - 0.03, 1.5), 0, 1.2))
R_(import_gltf(PH + "fancy_picture_frame_01/fancy_picture_frame_01.gltf", (X0 + 0.03, 0.4, 1.55), 90, 1.4))
R_(import_gltf(PH + "Shelf_01/Shelf_01.gltf", (X1 - 0.02, -0.6, 0), -90, 1.0))
R_(import_gltf(PH + "book_encyclopedia_set_01/book_encyclopedia_set_01.gltf", (X1 - 0.15, -0.4, 1.03), -90, 1.0))
R_(import_gltf(PH + "modern_arm_chair_01/modern_arm_chair_01.gltf", (1.7, 1.5, 0), 215, 1.0))
R_(import_gltf(PH + "potted_plant_01/potted_plant_01.gltf", (X1 - 0.35, -2.3, 0), 140, 1.0))
# gilam (naqshli)
rug_m = bpy.data.materials.new("rug"); rug_m.use_nodes = True
N = rug_m.node_tree.nodes; L = rug_m.node_tree.links; _b = N["Principled BSDF"]; _b.inputs["Roughness"].default_value = 0.95
tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sep.inputs[0])
ax = P.math_n(N, L, "ABSOLUTE", sep.outputs["X"]); ay = P.math_n(N, L, "ABSOLUTE", sep.outputs["Y"])
dmd = P.math_n(N, L, "ADD", P.math_n(N, L, "MULTIPLY", ax, 0.8), ay)
band = P.math_n(N, L, "GREATER_THAN", P.math_n(N, L, "SINE", P.math_n(N, L, "MULTIPLY", dmd, 22.0)), 0.3)
border = P.math_n(N, L, "MAXIMUM", P.math_n(N, L, "GREATER_THAN", ax, 1.02), P.math_n(N, L, "GREATER_THAN", ay, 0.74))
nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 60.0; L.new(tc.outputs["Object"], nz.inputs["Vector"])
c1 = N.new("ShaderNodeMix"); c1.data_type = "RGBA"; c1.inputs[6].default_value = (0.45, 0.06, 0.05, 1); c1.inputs[7].default_value = (0.85, 0.7, 0.5, 1)
L.new(band, c1.inputs["Factor"])
c2 = N.new("ShaderNodeMix"); c2.data_type = "RGBA"; L.new(c1.outputs[2], c2.inputs[6]); c2.inputs[7].default_value = (0.08, 0.1, 0.25, 1)
L.new(border, c2.inputs["Factor"])
c3 = N.new("ShaderNodeMix"); c3.data_type = "RGBA"; c3.blend_type = "MULTIPLY"; L.new(c2.outputs[2], c3.inputs[6])
c3.inputs["Factor"].default_value = 0.35; L.new(nz.outputs["Color"], c3.inputs[7]); L.new(c3.outputs[2], _b.inputs["Base Color"])
MEG = Vector((0.0, 0.25, 0.0))
R_(plane("rug", (2.3, 1.6), (MEG.x, MEG.y + 0.35, 0.005), rug_m))
for o in room_objs: vis(o, ROOM + XR)

# ======================================================================
# 2) MEGAN: aylanish (Spin_In_Place halqasi), boshni ushlash, chayqalish (Dizzy_Idle), qoqilish, yiqilish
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
def strip(arm, act, start, repeat=1.0, speed=1.0, src=None, bi=0, bo=0, hold=False):
    s = mc.add_strip(arm, act, start, repeat=repeat, speed=speed, blend=0, hold=hold, src=src)
    s.use_auto_blend = False; s.blend_in = bi; s.blend_out = bo
    return s
def span(act, n, src=None, speed=1.0):
    a, b = src or act.frame_range
    return n * speed / ((b - a) * 0.8)
mroot.location = MEG
DIZ = A_("Dizzy_Idle.fbx"); SPIN = A_("Spin_In_Place.fbx"); STUM = A_("Drunk_Idle_Variation_2.fbx")
FALL = A_("Falling_Down.fbx", inplace=False)
strip(meg, DIZ, 1, repeat=span(DIZ, END + 10))                        # asos: chayqalish (butun vaqt)
SPS = float(os.environ.get("SPIN_SPEED", 1.6)); SRC = (7, 31)       # bitta to'liq aylanish bo'lagi
def spin_loop(f0, f1):
    return strip(meg, SPIN, f0, repeat=span(SPIN, f1 - f0, SRC, SPS), speed=SPS, src=SRC, bi=3 if f0 > 1 else 0, bo=0)
spin_loop(-6, 45)
strip(meg, SPIN, 46, src=(31, 92), speed=1.15, bi=2, bo=10)           # keskin to'xtash, qo'llar boshda
spin_loop(F_SPIN2 - 8, F_HALT)
strip(meg, SPIN, F_HALT + 1, src=(31, 92), speed=1.15, bi=2, bo=10)
strip(meg, STUM, 748, src=(7, 62), speed=1.0, bi=5, bo=0)            # muvozanatni yo'qotadi
strip(meg, FALL, 792, src=(3, 69), speed=1.0, bi=3, bo=0, hold=True)  # yiqiladi
for o in mmeshes: vis(o, rng("hook", "stop", "wobble", "spintop", "eyes", "fall"), recursive=False)

headE = child_of_bone("meg_head", meg, "Head")
hipsE = child_of_bone("meg_hips", meg, "Hips")
faceT = empty("faceT", (0.0, 0.075, 0.11), headE)             # ko'zlar oldi (Head: X chap, Y tepa, Z old)
eyesT = empty("eyesT", (0.0, 0.088, 0.13), headE)
EAR_H = (0.087, 0.076, 0.028)                                 # chap quloq (o'lchangan, Megan mesh'idan)
earT = empty("earT", (0.055, 0.072, 0.005), headE)            # ichki quloq markazi
FACE = {n: wpos(faceT, (a + b) // 2) for n, (a, b) in S.items()}
print("FACE", {k: tuple(round(x, 3) for x in v) for k, v in FACE.items()})

# ======================================================================
# 3) RENTGEN: shaffof Megan, bosh suyagi, ichki quloq labirinti, miya, nervlar
# ======================================================================
xbody = xr_mat("xr_body")
ghosts = []
for o in mmeshes:
    if "Eyelash" in o.name or "Sneakers" in o.name: continue
    g = o.copy(); g.name = o.name + "_xray"; sc.collection.objects.link(g)
    g.animation_data_clear()
    for slot in g.material_slots: slot.link = "OBJECT"; slot.material = xbody
    ghosts.append(g)
for g in ghosts: vis(g, XR, recursive=False)
for o in mmeshes: vis(o, rng("hook", "stop", "wobble", "spintop", "eyes", "fall"), recursive=False)
def bone_mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    out = N["Material Output"]; N.remove(N["Principled BSDF"])
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.5
    fac = P.math_n(N, L, "POWER", lw.outputs["Facing"], 1.2)
    gl = value_node(m, "glow", 1.3)
    em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.82, 0.92, 1.0, 1)
    L.new(P.math_n(N, L, "ADD", P.math_n(N, L, "MULTIPLY", fac, gl), 0.05), em.inputs["Strength"])
    tr = N.new("ShaderNodeBsdfTransparent")
    mx = N.new("ShaderNodeMixShader"); L.new(P.math_n(N, L, "ADD", P.math_n(N, L, "MULTIPLY", fac, 0.6), 0.06, clamp=True), mx.inputs[0])
    L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0])
    return m
SKULL = BK + "49c13194_u.glb"
if os.path.exists(SKULL) and not os.environ.get("NOSKULL"):
    skullE = empty("skullE", (0, -0.012, 0.034), headE); skullE.rotation_euler = (R(-90), 0, 0); skullE.scale = (0.8,) * 3
    _before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=SKULL)
    for o in [o for o in bpy.data.objects if o not in _before]:
        if o.type == "MESH" and o.name.startswith("Text"): bpy.data.objects.remove(o, do_unlink=True)
    skm = bone_mat("xr_bone")
    for o in [o for o in bpy.data.objects if o not in _before]:
        if o.parent is None: o.parent = skullE
        if o.type == "MESH": o.data.materials.clear(); o.data.materials.append(skm)
    vis(skullE, XR)

def glow_mat(name, col, strength=2.0, alpha=0.85):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    b = N["Principled BSDF"]; b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = 0.3
    b.inputs["Coat Weight"].default_value = 0.5; b.inputs["Emission Color"].default_value = (*col, 1)
    gl = value_node(m, "glow", strength)
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.4
    L.new(P.math_n(N, L, "MULTIPLY", P.math_n(N, L, "ADD", lw.outputs["Facing"], 0.35), gl), b.inputs["Emission Strength"])
    b.inputs["Alpha"].default_value = alpha
    return m

# ichki quloq labirinti: 3 yarim doira kanal (ampulalari bilan), dahliz, chig'anoq. Birlik: kanal radiusi = 1
def build_labyrinth(name, parent, side, m, unit):
    root = empty(name, (0, 0, 0), parent); root.scale = (unit,) * 3
    sphere(name + "_vest", 0.55, (0, 0, 0), m, scale=(1.0, 0.8, 1.25), sub=3, parent=root)
    canals = (((0, 1, 0), (side * 0.7, 0.0, -0.7)),                       # gorizontal (lateral)
              ((side * 0.7, 0, 0.7), (side * 0.5, 1.0, -0.5)),             # old (yuqori)
              ((side * 0.7, 0, -0.7), (-side * 0.5, 0.6, -0.5)))           # orqa
    for k, (n, d) in enumerate(canals):
        n = Vector(n).normalized(); d = Vector(d).normalized()
        d = (d - n * d.dot(n)).normalized()
        u = -d; w = n.cross(u)
        C = d * 1.45
        arc = [C + u * math.cos(R(a)) + w * math.sin(R(a)) for a in range(28, 333, 12)] + \
              [C + u * math.cos(R(332)) + w * math.sin(R(332))]
        pts = [tuple(arc[0] * 0.45)] + [tuple(p) for p in arc] + [tuple(arc[-1] * 0.45)]
        P.tube(f"{name}_canal{k}", pts, 0.12, m, root, taper=[1.0] * len(pts))
        a0 = C + u * math.cos(R(40)) + w * math.sin(R(40))
        amp = sphere(f"{name}_amp{k}", 0.2, tuple(a0), m, sub=2, parent=root)
    # chig'anoq (2.5 aylanish, toraygan spiral)
    ax_ = Vector((-side * 0.75, -0.25, 0.6)).normalized()
    e1 = ax_.cross(Vector((0, 1, 0))).normalized(); e2 = ax_.cross(e1)
    base = Vector((-side * 0.25, -0.55, 0.75))
    pts, tp = [(0, -0.2, 0.3), tuple(base + e1 * 0.75)], [1.0, 1.0]
    for i in range(1, 46):
        t = i / 45; a = t * 2.5 * 2 * math.pi; r = 0.75 * (1 - 0.8 * t)
        pts.append(tuple(base + ax_ * (0.55 * t) + e1 * (r * math.cos(a)) + e2 * (r * math.sin(a)))); tp.append(1.0 - 0.6 * t)
    P.tube(name + "_cochlea", pts, 0.2, m, root, taper=tp)
    return root
lab_m = glow_mat("lab_m", (1.0, 0.45, 0.08), 2.5)
LAB_U = 0.0068
labL = build_labyrinth("labL", earT, 1, lab_m, LAB_U)
earR = empty("earR", (-0.055, 0.072, 0.005), headE)
labR = build_labyrinth("labR", earR, -1, lab_m, LAB_U)
vis(labL, XR); vis(labR, XR)
val_key(lab_m, "glow", 1, 2.5); val_key(lab_m, "glow", F_BAL - 3, 2.5); val_key(lab_m, "glow", F_BAL, 14.0)
val_key(lab_m, "glow", F_BAL + 14, 5.0); val_key(lab_m, "glow", S["ear"][1], 4.5); val_key(lab_m, "glow", S["brain"][0], 3.0)

# miya: pushti, "red" = quloqning yolg'on signali (qizil), "green" = ko'zning signali (yashil)
def brain_mat3(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    b = N["Principled BSDF"]; b.inputs["Subsurface Weight"].default_value = 0.5; b.inputs["Subsurface Scale"].default_value = 0.004
    b.inputs["Coat Weight"].default_value = 0.6; b.inputs["Coat Roughness"].default_value = 0.15; b.inputs["Roughness"].default_value = 0.4
    gl = value_node(m, "glow", 0.8); red = value_node(m, "red", 0.0); grn = value_node(m, "green", 0.0)
    tc = N.new("ShaderNodeTexCoord"); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 30.0; nz.inputs["Detail"].default_value = 4
    L.new(tc.outputs["Object"], nz.inputs["Vector"])
    base = N.new("ShaderNodeMix"); base.data_type = "RGBA"; base.inputs[6].default_value = (0.78, 0.42, 0.45, 1); base.inputs[7].default_value = (0.92, 0.6, 0.6, 1)
    L.new(nz.outputs["Fac"], base.inputs["Factor"]); L.new(base.outputs[2], b.inputs["Base Color"])
    c2 = N.new("ShaderNodeMix"); c2.data_type = "RGBA"; c2.inputs[6].default_value = (1.0, 0.55, 0.65, 1); c2.inputs[7].default_value = (1.0, 0.04, 0.02, 1)
    L.new(red, c2.inputs["Factor"])
    c3 = N.new("ShaderNodeMix"); c3.data_type = "RGBA"; L.new(c2.outputs[2], c3.inputs[6]); c3.inputs[7].default_value = (0.1, 1.0, 0.2, 1)
    L.new(grn, c3.inputs["Factor"]); L.new(c3.outputs[2], b.inputs["Emission Color"])
    fl = P.math_n(N, L, "POWER", nz.outputs["Fac"], 4.0)
    L.new(P.math_n(N, L, "MULTIPLY", P.math_n(N, L, "ADD", fl, 0.15), gl), b.inputs["Emission Strength"])
    return m
xb_m = brain_mat3("xbrain_m")
xbrain, _ = P.build_brain("xbrain", headE, size=0.074)
xbrain.location = (0, 0.11, 0.03); xbrain.rotation_euler = (R(-90), 0, 0)
for o in xbrain.children_recursive:
    if o.type == "MESH": o.data.materials.clear(); o.data.materials.append(xb_m)
vis(xbrain, XR)
# vestibulyar nerv (quloqdan miya sopiga) — qizil impulslar; ko'rish nervlari — yashil impulslar
ves_ms = []; ves = []
for sx_ in (1, -1):
    pts = [(sx_ * 0.05, 0.071, 0.004), (sx_ * 0.04, 0.069, 0.0), (sx_ * 0.026, 0.071, -0.006), (sx_ * 0.012, 0.08, -0.004),
           (sx_ * 0.006, 0.095, 0.006), (sx_ * 0.004, 0.11, 0.02)]
    m = train_mat(f"vnerve{sx_}", col=(0.9, 0.5, 0.35), pcol=(1.0, 0.08, 0.04)); ves_ms.append(m)
    ves.append(P.tube(f"vnerve{sx_}", pts, 0.0022, m, headE, taper=[1.0] * len(pts)))
opt_ms = []; opt = []
for sx_ in (1, -1):
    pts = [(sx_ * 0.033, 0.088, 0.104), (sx_ * 0.026, 0.084, 0.085), (sx_ * 0.008, 0.08, 0.07), (sx_ * 0.012, 0.085, 0.045),
           (sx_ * 0.026, 0.095, 0.01), (sx_ * 0.03, 0.105, -0.03), (sx_ * 0.025, 0.115, -0.06)]
    m = train_mat(f"onerve{sx_}", col=(0.5, 0.8, 0.45), pcol=(0.15, 1.0, 0.25)); opt_ms.append(m)
    opt.append(P.tube(f"onerve{sx_}", pts, 0.0022, m, headE, taper=[1.0] * len(pts)))
    sphere(f"xeye{sx_}", 0.012, (sx_ * 0.033, 0.088, 0.122), glow_mat(f"xeye_m{sx_}", (0.55, 0.8, 1.0), 0.25, alpha=0.6), sub=3, parent=headE)
for t_ in ves + opt: vis(t_, XR, recursive=False)
for o in headE.children:
    if o.name.startswith("xeye"): vis(o, XR, recursive=False)
BR0, BR1 = S["brain"]; CL0, CL1 = S["clash"]
def train(m, f_on, f_off, count, speed, amp=25.0):
    val_key(m, "count", 1, count); val_key(m, "amp", 1, 0.0); val_key(m, "phase", 1, 0.0); val_key(m, "glow", 1, 0.5)
    for a, b in zip(f_on, f_off):
        val_key(m, "amp", a - 1, 0.0); val_key(m, "amp", a, amp); val_key(m, "amp", b, amp); val_key(m, "amp", b + 1, 0.0)
    val_key(m, "phase", f_on[0], 0.0); val_key(m, "phase", END + 1, (END + 1 - f_on[0]) * speed)
    for fc in mc._fcurves(m.node_tree.animation_data.action):
        mode = "LINEAR" if 'nodes["phase"]' in fc.data_path else "CONSTANT"
        for kp in fc.keyframe_points: kp.interpolation = mode
for m in ves_ms: train(m, [S["hairs"][0], CL0], [BR1, CL1], 4.0, 0.12)
for m in opt_ms: train(m, [CL0], [CL1], 3.0, 0.1)
val_key(xb_m, "glow", 1, 0.8); val_key(xb_m, "red", 1, 0.0); val_key(xb_m, "green", 1, 0.0)
for f in range(BR0 + 12, BR1 + 1, 5):
    strong = f >= F_YOLG
    val_key(xb_m, "glow", f, 5.0 if strong else 2.5); val_key(xb_m, "glow", f + 2, 1.2)
val_key(xb_m, "red", BR0 + 11, 0.0); val_key(xb_m, "red", BR0 + 12, 0.6); val_key(xb_m, "red", F_YOLG, 1.0)
for i, f in enumerate(range(CL0, CL1 + 1, 3 if True else 4)):
    hot = f >= F_CLASH
    r_, g_ = (1.0, 0.0) if (i % 2 == 0) else (0.0, 1.0)
    val_key(xb_m, "red", f, r_); val_key(xb_m, "green", f, g_); val_key(xb_m, "glow", f, 6.0 if hot else 3.0)
for fc in mc._fcurves(xb_m.node_tree.animation_data.action):
    for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"
# "aylanyapmiz!" — miya atrofida aylanuvchi qizil o'qlar halqasi
halo_m = mat("halo_m", (1.0, 0.06, 0.03), 0.4, emit=2.2)
haloE = empty("haloE", (0.0, 0.118, 0.02), headE)
haloS = empty("haloS", (0, 0, 0), haloE)
for k in range(5):
    a0 = k * 72
    pts = [(0.088 * math.cos(R(a0 + a)), 0.0, 0.088 * math.sin(R(a0 + a))) for a in range(0, 50, 5)]
    P.tube(f"halo{k}", pts, 0.0028, halo_m, haloS, taper=[0.3 + 0.07 * i for i in range(len(pts))])
    ang = R(a0 + 52); tip = (0.088 * math.cos(ang), 0.0, 0.088 * math.sin(ang))
    bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.0075, radius2=0, depth=0.016, location=(0, 0, 0))
    cn = bpy.context.object; cn.name = f"halo_tip{k}"; cn.data.materials.append(halo_m); cn.parent = haloS
    cn.location = tip; cn.rotation_mode = "QUATERNION"
    tang = Vector((-math.sin(ang), 0.0, math.cos(ang)))
    cn.rotation_quaternion = tang.to_track_quat("Z", "Y")
haloE.rotation_euler = (0, 0, 0)
for f in range(1, END + 2, 2):
    haloS.rotation_euler = (0, R(-14 * (f - BR0)), 0); haloS.keyframe_insert("rotation_euler", frame=f)
interp(haloS, "LINEAR")
for f, s_ in ((1, 0.001), (BR0 + 20, 0.001), (BR0 + 26, 1.15), (BR0 + 30, 1.0)):
    haloE.scale = (s_,) * 3; haloE.keyframe_insert("scale", frame=f)
vis(haloE, rng("brain", "clash"))

# ======================================================================
# 4) KANAL: yarim doira kanalning kattalashtirilgan modeli (halqa, ampula, krista, tukchalar, kupula, suyuqlik)
#    mahalliy o'qlar: halqa XY tekisligida, markaz CAN; ampula burchak 0 da (wallE ichida)
# ======================================================================
CAN = V(30.0, 0.0, 1.0)
RM, RT = 1.0, 0.17
wallE = empty("wallE", tuple(CAN)); flowE = empty("flowE", tuple(CAN))
def memb_mat(name, col=(0.95, 0.55, 0.5), base=0.12, edge=0.65, emit=0.25):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    out = N["Material Output"]; b = N["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = 0.18
    b.inputs["Subsurface Weight"].default_value = 0.4; b.inputs["Subsurface Scale"].default_value = 0.02
    b.inputs["Coat Weight"].default_value = 1.0; b.inputs["Coat Roughness"].default_value = 0.05
    b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = emit
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.45
    tr = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader")
    L.new(P.math_n(N, L, "ADD", P.math_n(N, L, "MULTIPLY", lw.outputs["Facing"], edge), base, clamp=True), mx.inputs[0])
    L.new(tr.outputs[0], mx.inputs[1]); L.new(b.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0])
    return m
memb = memb_mat("memb")
bpy.ops.mesh.primitive_torus_add(major_radius=RM, minor_radius=RT, major_segments=128, minor_segments=32, location=(0, 0, 0))
tor = bpy.context.object; tor.name = "canal_ring"
bm = bmesh.new(); bm.from_mesh(tor.data)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if abs(math.atan2(v.co.y, v.co.x)) < R(11)], context="VERTS")
bm.to_mesh(tor.data); bm.free()
for p in tor.data.polygons: p.use_smooth = True
tor.data.materials.append(memb); tor.parent = wallE
AMP_R = 0.31
amp = sphere("ampulla", AMP_R, (RM, 0, 0), memb, scale=(1.0, 1.3, 1.0), sub=4, parent=wallE)
bm = bmesh.new(); bm.from_mesh(amp.data)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if abs(v.co.y) * 1.3 > AMP_R * 0.78 and (v.co.x ** 2 + v.co.z ** 2) < (RT * 0.95) ** 2], context="VERTS")
bm.to_mesh(amp.data); bm.free()
# suyuqlik to'ldirmasi (endolimfa): xira ko'kish
fluid_m = memb_mat("endolymph", col=(0.35, 0.75, 1.0), base=0.06, edge=0.15, emit=0.6)
bpy.ops.mesh.primitive_torus_add(major_radius=RM, minor_radius=RT * 0.9, major_segments=96, minor_segments=20, location=(0, 0, 0))
ftor = bpy.context.object; ftor.name = "fluid_ring"; ftor.data.materials.append(fluid_m); ftor.parent = wallE
for p in ftor.data.polygons: p.use_smooth = True
# suyuqlik zarralari (oqim ko'rinishi uchun)
pm = [mat("pt_a", (0.55, 0.9, 1.0), 0.3, emit=4.0), mat("pt_b", (0.9, 0.97, 1.0), 0.3, emit=6.0), mat("pt_c", (0.3, 0.6, 1.0), 0.3, emit=2.5)]
rp = random.Random(21)
for k in range(320):
    a = rp.uniform(0, 2 * math.pi); rho = RT * 0.82 * math.sqrt(rp.random()); psi = rp.uniform(0, 2 * math.pi)
    rr = RM + rho * math.cos(psi)
    o = sphere(f"pt{k}", rp.uniform(0.006, 0.014), (rr * math.cos(a), rr * math.sin(a), rho * math.sin(psi)), rp.choice(pm), sub=2, parent=flowE)
# krista (tepalik) + tukchalar + kupula (jele qalpoq) — pivot atrofida egiladi
crista_m = mat("crista", (0.85, 0.42, 0.4), 0.45, sss=0.3)
cr = cyl("crista", 0.1, 0.42, (RM, 0, -0.24), crista_m, rot=(0, 90, 0), parent=wallE, verts=32)
pivot = empty("cup_pivot", (RM, 0, -0.15), wallE)
hair_m = glow_mat("hair_m", (1.0, 0.92, 0.7), 0.4, alpha=1.0)
rh = random.Random(5)
for k in range(70):
    x = rh.uniform(-0.15, 0.15); y = rh.uniform(-0.05, 0.05); h = rh.uniform(0.12, 0.22)
    if (x / 0.16) ** 2 + (y / 0.055) ** 2 > 1: continue
    lean = rh.uniform(-6, 6)
    cyl(f"hair{k}", 0.0045, h, (x, y, h / 2), hair_m, rot=(lean, 0, 0), parent=pivot, verts=8)
    sphere(f"hairtip{k}", 0.008, (x, y - math.sin(R(lean)) * h, h * math.cos(R(lean))), hair_m, sub=1, parent=pivot)
cup_m = memb_mat("cupula", col=(1.0, 0.93, 0.75), base=0.08, edge=0.45, emit=0.35)
cup = sphere("cupula", 0.27, (0, 0, 0.2), cup_m, scale=(0.95, 0.4, 1.0), sub=4, parent=pivot)
# nerv (ampuladan pastga), impulslar
cn_m = train_mat("can_nerve", col=(0.95, 0.8, 0.55), pcol=(1.0, 0.85, 0.3))
P.tube("can_nerve", [(RM, 0, -0.3), (RM + 0.05, 0, -0.55), (RM + 0.3, 0.05, -0.95), (RM + 0.8, 0.15, -1.35), (RM + 1.5, 0.25, -1.7)],
       0.04, cn_m, wallE, taper=[1.0, 1.0, 0.9, 0.8, 0.7])
HA0, HA1 = S["hairs"]
train(cn_m, [HA0], [END], 3.0, 0.1, amp=30.0)
val_key(hair_m, "glow", 1, 0.4); val_key(hair_m, "glow", HA0 - 1, 0.4)
for f in range(HA0, HA1 + 1, 4): val_key(hair_m, "glow", f, 3.5); val_key(hair_m, "glow", f + 2, 1.0)
for fc in mc._fcurves(hair_m.node_tree.animation_data.action):
    for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"
# fondagi to'qima (DOF da xira dog'lar)
bgm = [mat("bgt_a", (0.35, 0.05, 0.04), 0.5, emit=0.12), mat("bgt_b", (0.5, 0.12, 0.1), 0.5, emit=0.08)]
rb = random.Random(9); can_bg = empty("can_bg", tuple(CAN))
for k in range(26):
    a = rb.uniform(0, 2 * math.pi); d = rb.uniform(4.0, 7.5)
    sphere(f"bgt{k}", rb.uniform(0.3, 0.9), (d * math.cos(a), d * math.sin(a), rb.uniform(-2.5, 1.5)), rb.choice(bgm), sub=3, parent=can_bg)
# harakat: devor va suyuqlik burchagi (daraja), kupula egilishi
OMEGA = -210.0 / 24.0                 # daraja/kadr (soat strelkasi bo'yicha, tepadan)
TAU = 80.0
def ang_wall(f):
    if f < F_SPIN2: return 0.0
    t = min(f, F_HALT) - F_SPIN2
    acc = 10.0
    th = OMEGA * (t * t / (2 * acc)) if t < acc else OMEGA * (acc / 2 + t - acc)
    return th
TH_STOP = ang_wall(F_HALT)
def ang_flow(f):
    if f <= F_HALT: return ang_wall(f)
    return TH_STOP + OMEGA * TAU * (1 - math.exp(-(f - F_HALT) / TAU))
def bend(f):
    if F_SPIN2 <= f < F_SPIN2 + 30: return -12.0 * math.sin(math.pi * (f - F_SPIN2) / 30)
    if f > F_HALT: return 24.0 * min(1.0, (f - F_HALT) / 4.0) * math.exp(-(f - F_HALT) / (TAU * 1.6))
    return 0.0
for f in range(1, END + 1):
    if f < F_SPIN2 - 2 and f != 1: continue
    wallE.rotation_euler = (0, 0, R(ang_wall(f))); wallE.keyframe_insert("rotation_euler", frame=f)
    flowE.rotation_euler = (0, 0, R(ang_flow(f))); flowE.keyframe_insert("rotation_euler", frame=f)
    pivot.rotation_euler = (R(bend(f)), 0, 0); pivot.keyframe_insert("rotation_euler", frame=f)
for o in (wallE, flowE, pivot): interp(o, "LINEAR")
# kanal kadrida (to'xtamasdan oldin) zarralar sekin suzadi
for f, a in ((1, 0.0), (F_SPIN2 - 2, -14.0)):
    flowE.rotation_euler = (0, 0, R(a)); flowE.keyframe_insert("rotation_euler", frame=f)
interp(flowE, "LINEAR")
for o in (wallE, flowE, can_bg): vis(o, CANR)
print("TH_STOP", TH_STOP, (TH_STOP % 360))

# ======================================================================
# 5) CHOY: patnisdagi istakan aylanadi va to'xtaydi — limon va choy barglari aylanishda davom etadi
# ======================================================================
TEA = V(-30.0, 0.0, 0.0)
tea_objs = []
def T_(o): tea_objs.append(o); return o
wood_m = pbr("tea_table", "laminate_floor_02", 1.5, tint=(0.7, 0.5, 0.35))
TT = 0.74
T_(box("tea_table", (1.6, 1.2, 0.04), tuple(TEA + V(0, 0.2, TT - 0.02)), wood_m))
T_(box("tea_wall", (6, 0.1, 3), tuple(TEA + V(0, 1.6, 1.5)), wall_m))
T_(import_gltf(PH + "potted_plant_01/potted_plant_01.gltf", tuple(TEA + V(0.55, 0.9, TT)), 30, 0.8))
trayE = T_(empty("trayE", tuple(TEA + V(0, 0, TT))))
brass = mat("brass", (0.95, 0.68, 0.32), 0.28, metal=1.0)
tray = cyl("tray", 0.21, 0.012, (0, 0, 0.006), brass, parent=trayE, verts=64)
bpy.ops.mesh.primitive_torus_add(major_radius=0.21, minor_radius=0.008, major_segments=64, minor_segments=12, location=(0, 0, 0.012))
rim = bpy.context.object; rim.name = "tray_rim"; rim.data.materials.append(brass); rim.parent = trayE
sugar_m = mat("sugar", (0.97, 0.96, 0.93), 0.6, sss=0.2)
for k, (x, y) in enumerate(((0.13, 0.06), (0.15, 0.02), (0.12, 0.1), (0.14, -0.03))):
    box(f"sugar{k}", (0.016, 0.016, 0.014), (x, y, 0.02 + 0.0), sugar_m, rot=(0, 0, k * 23), parent=trayE)
cand = cyl("candy_bowl", 0.045, 0.03, (-0.13, 0.08, 0.027), mat("bowl", (0.1, 0.25, 0.55), 0.15, coat=0.8), parent=trayE)
for k in range(5):
    sphere(f"candy{k}", 0.012, (-0.13 + 0.02 * math.cos(k * 1.3), 0.08 + 0.02 * math.sin(k * 1.3), 0.045), mat(f"cdy{k}", [(0.9, 0.1, 0.1), (1, 0.8, 0.1), (0.2, 0.7, 0.2)][k % 3], 0.2, coat=1.0), sub=2, parent=trayE)
glass_m = bpy.data.materials.new("glass"); glass_m.use_nodes = True
_b = glass_m.node_tree.nodes["Principled BSDF"]; _b.inputs["Transmission Weight"].default_value = 1.0
_b.inputs["Roughness"].default_value = 0.02; _b.inputs["IOR"].default_value = 1.06; _b.inputs["Base Color"].default_value = (1, 1, 1, 1)
_b.inputs["Specular IOR Level"].default_value = 1.0     # yupqa shisha: sinish deyarli yo'q, aks bor
GH, GR0, GR1 = 0.105, 0.029, 0.036
bpy.ops.mesh.primitive_cone_add(vertices=64, radius1=GR0, radius2=GR1, depth=GH, location=(0, 0, 0))
gl_ = bpy.context.object; gl_.name = "istakan"
bm = bmesh.new(); bm.from_mesh(gl_.data)
bmesh.ops.delete(bm, geom=[f_ for f_ in bm.faces if all(v.co.z > GH / 2 - 1e-4 for v in f_.verts)], context="FACES_ONLY"); bm.to_mesh(gl_.data); bm.free()
gl_.location = (0, 0, 0.013 + GH / 2); gl_.data.materials.append(glass_m); gl_.parent = trayE
for p in gl_.data.polygons: p.use_smooth = True
# oltin hoshiya (naqshli — aylanish ko'rinsin)
gold_m = bpy.data.materials.new("gold_band"); gold_m.use_nodes = True
N = gold_m.node_tree.nodes; L = gold_m.node_tree.links; _b = N["Principled BSDF"]
_b.inputs["Metallic"].default_value = 1.0; _b.inputs["Roughness"].default_value = 0.2; _b.inputs["Base Color"].default_value = (1.0, 0.75, 0.3, 1)
tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sep.inputs[0])
at = N.new("ShaderNodeMath"); at.operation = "ARCTAN2"; L.new(sep.outputs["Y"], at.inputs[0]); L.new(sep.outputs["X"], at.inputs[1]); at = at.outputs[0]
dash = P.math_n(N, L, "GREATER_THAN", P.math_n(N, L, "SINE", P.math_n(N, L, "MULTIPLY", at, 9.0)), -0.2)
L.new(P.math_n(N, L, "ADD", P.math_n(N, L, "MULTIPLY", dash, 0.6), 0.05), _b.inputs["Alpha"])
for k, (z, r_) in enumerate(((GH * 0.88, GR0 + (GR1 - GR0) * 0.88), (GH * 0.8, GR0 + (GR1 - GR0) * 0.8))):
    gb = cyl(f"gold{k}", r_ + 0.0026, 0.004 if k == 0 else 0.0025, (0, 0, 0.013 + z), gold_m, parent=trayE, verts=64)
    bm = bmesh.new(); bm.from_mesh(gb.data)                  # qopqoqsiz halqa (aks holda istakan tepasini yopadi)
    bmesh.ops.delete(bm, geom=[f_ for f_ in bm.faces if len(f_.verts) > 4], context="FACES_ONLY"); bm.to_mesh(gb.data); bm.free()
# choy
tea_m = bpy.data.materials.new("tea"); tea_m.use_nodes = True
_b = tea_m.node_tree.nodes["Principled BSDF"]; _b.inputs["Transmission Weight"].default_value = 1.0; _b.inputs["Roughness"].default_value = 0.03
_b.inputs["IOR"].default_value = 1.33; _b.inputs["Base Color"].default_value = (0.85, 0.3, 0.05, 1)
TEA_H = GH * 0.78
bpy.ops.mesh.primitive_cone_add(vertices=64, radius1=GR0 - 0.0005, radius2=GR0 + (GR1 - GR0) * 0.78 - 0.0005, depth=TEA_H, location=(0, 0, 0))
tl = bpy.context.object; tl.name = "tea_liquid"; tl.location = (0, 0, 0.013 + TEA_H / 2 + 0.0002); tl.data.materials.append(tea_m); tl.parent = trayE
for p in tl.data.polygons: p.use_smooth = True
flowT = empty("teaflow", tuple(TEA + V(0, 0, TT + 0.013 + TEA_H + 0.0004)))
surf_m = bpy.data.materials.new("tea_surf"); surf_m.use_nodes = True
N = surf_m.node_tree.nodes; L = surf_m.node_tree.links; _b = N["Principled BSDF"]
_b.inputs["Base Color"].default_value = (0.16, 0.04, 0.005, 1); _b.inputs["Roughness"].default_value = 0.05
_b.inputs["Transmission Weight"].default_value = 0.0; _b.inputs["IOR"].default_value = 1.33
tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sep.inputs[0])
at = N.new("ShaderNodeMath"); at.operation = "ARCTAN2"; L.new(sep.outputs["Y"], at.inputs[0]); L.new(sep.outputs["X"], at.inputs[1]); at = at.outputs[0]
rad = P.math_n(N, L, "LENGTH", tc.outputs["Object"], vec=True)
sw = P.math_n(N, L, "ADD", at, P.math_n(N, L, "MULTIPLY", rad, 120.0))
bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.03
L.new(P.math_n(N, L, "MULTIPLY", P.math_n(N, L, "SINE", P.math_n(N, L, "MULTIPLY", sw, 3.0)), 0.5), bump.inputs["Height"])
L.new(bump.outputs[0], _b.inputs["Normal"])
bpy.ops.mesh.primitive_circle_add(vertices=64, radius=GR0 + (GR1 - GR0) * 0.78 - 0.0006, fill_type="NGON", location=(0, 0, 0))
ts = bpy.context.object; ts.name = "tea_surface"; ts.data.materials.append(surf_m); ts.parent = flowT
lemon_m = bpy.data.materials.new("lemon"); lemon_m.use_nodes = True
N = lemon_m.node_tree.nodes; L = lemon_m.node_tree.links; _b = N["Principled BSDF"]
_b.inputs["Roughness"].default_value = 0.35; _b.inputs["Subsurface Weight"].default_value = 0.5; _b.inputs["Subsurface Scale"].default_value = 0.002
tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sep.inputs[0])
at = N.new("ShaderNodeMath"); at.operation = "ARCTAN2"; L.new(sep.outputs["Y"], at.inputs[0]); L.new(sep.outputs["X"], at.inputs[1]); at = at.outputs[0]
rad = P.math_n(N, L, "LENGTH", tc.outputs["Object"], vec=True)
seg_ = P.math_n(N, L, "GREATER_THAN", P.math_n(N, L, "ABSOLUTE", P.math_n(N, L, "SINE", P.math_n(N, L, "MULTIPLY", at, 5.0))), 0.12)
pulp = P.math_n(N, L, "MULTIPLY", seg_, P.math_n(N, L, "LESS_THAN", rad, 0.0135))
rind = P.math_n(N, L, "GREATER_THAN", rad, 0.0148)
cm1 = N.new("ShaderNodeMix"); cm1.data_type = "RGBA"; cm1.inputs[6].default_value = (0.98, 0.95, 0.75, 1); cm1.inputs[7].default_value = (1.0, 0.82, 0.15, 1)
L.new(pulp, cm1.inputs["Factor"])
cm2 = N.new("ShaderNodeMix"); cm2.data_type = "RGBA"; L.new(cm1.outputs[2], cm2.inputs[6]); cm2.inputs[7].default_value = (0.95, 0.75, 0.05, 1)
L.new(rind, cm2.inputs["Factor"]); L.new(cm2.outputs[2], _b.inputs["Base Color"])
lem = cyl("lemon", 0.016, 0.003, (0.012, 0.004, 0.0012), lemon_m, parent=flowT, verts=48)
leaf_m2 = mat("tealeaf", (0.035, 0.025, 0.008), 0.35)
rl = random.Random(4)
for k in range(9):
    a = rl.uniform(0, 2 * math.pi); d = rl.uniform(0.012, 0.028)
    o = box(f"tleaf{k}", (rl.uniform(0.003, 0.006), rl.uniform(0.0015, 0.003), 0.0005), (d * math.cos(a), d * math.sin(a), 0.0004), leaf_m2, rot=(0, 0, rl.uniform(0, 180)), parent=flowT)
# bug' (issiq choy)
steam_m = bpy.data.materials.new("steam"); steam_m.use_nodes = True
N = steam_m.node_tree.nodes; L = steam_m.node_tree.links; N.remove(N["Principled BSDF"])
vs = N.new("ShaderNodeVolumePrincipled"); vs.inputs["Density"].default_value = 0.0
nzs = N.new("ShaderNodeTexNoise"); nzs.inputs["Scale"].default_value = 60.0; nzs.inputs["Detail"].default_value = 3
tc = N.new("ShaderNodeTexCoord"); L.new(tc.outputs["Object"], nzs.inputs["Vector"])
sepz = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sepz.inputs[0])
fade = P.math_n(N, L, "SUBTRACT", 1.0, P.math_n(N, L, "MULTIPLY", P.math_n(N, L, "ADD", sepz.outputs["Z"], 0.04), 9.0), clamp=True)
L.new(P.math_n(N, L, "MULTIPLY", P.math_n(N, L, "MULTIPLY", P.math_n(N, L, "POWER", nzs.outputs["Fac"], 4.0), fade), 40.0), vs.inputs["Density"])
vs.inputs["Color"].default_value = (1, 1, 1, 1)
L.new(vs.outputs[0], N["Material Output"].inputs["Volume"])

# harakat: patnis W_T daraja/kadr bilan aylanadi, F_TEA da keskin to'xtaydi; choy yuzasi inersiya bilan davom etadi
W_T = -320.0 / 24.0; TAU_T = 55.0
def ang_tray(f): return W_T * (min(f, F_TEA) - S["tea"][0])
def ang_tea(f):
    if f <= F_TEA: return ang_tray(f)
    return ang_tray(F_TEA) + W_T * TAU_T * (1 - math.exp(-(f - F_TEA) / TAU_T))
for f in range(S["tea"][0] - 4, S["tea"][1] + 2):
    trayE.rotation_euler = (0, 0, R(ang_tray(f))); trayE.keyframe_insert("rotation_euler", frame=f)
    flowT.rotation_euler = (0, 0, R(ang_tea(f))); flowT.keyframe_insert("rotation_euler", frame=f)
for o in (trayE, flowT): interp(o, "LINEAR")
T_(flowT)
for o in tea_objs: vis(o, TEAR)

# ======================================================================
# 6) KAMERALAR (har kadrda harakat: aylanma, crash zoom, push-in, gollandcha qiyshayish, silkinish)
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
def lerp_keys(pairs, f):
    """[(kadr, qiymat)...] bo'yicha silliq (ease) interpolatsiya"""
    if f <= pairs[0][0]: return pairs[0][1]
    for (a, va), (b, vb) in zip(pairs, pairs[1:]):
        if a <= f <= b:
            t = ease((f - a) / max(1, b - a))
            return va + (vb - va) * t if not isinstance(va, Vector) else va.lerp(vb, t)
    return pairs[-1][1]
MW = MEG + V(0, 0, 0)
# 1 ILGAK: poldan 16 mm, Megan aylanadi, kamera teskari aylanadi
H0, H1 = S["hook"]
c = free_cam("hook", 15, 2.8, focus=faceT)
def _hook_loc(f):
    t = (f - H0) / (H1 - H0); a = R(-25 + 150 * t); r_ = 1.75 - 0.45 * t
    return MW + V(r_ * math.sin(a), -r_ * math.cos(a), 0.22 + 0.1 * t)
cam_keys(c, H0, H1, _hook_loc, lambda f: MW + V(0, 0, 1.0), lambda f: -8 + 14 * (f - H0) / (H1 - H0), step=1)
lens_keys(c, [(H0, 14), (H1, 17)])
# 2 to'xtash: yuzga crash zoom
ST0, ST1 = S["stop"]
c = rel_cam("stop", faceT, 22, 2.2, [(ST0, V(0.1, -0.95, -0.08)), (ST0 + 4, V(0.06, -0.42, -0.03)), (ST1, V(0.05, -0.36, -0.02))])
lens_keys(c, [(ST0, 22), (ST0 + 4, 38), (ST1, 42)]); shake(c, ST0 + 3, ST0 + 16, 0.015, seed=2)
# 3 POV: Megan ko'zidan — xona aylanishda davom etadi
PV0, PV1 = S["pov"]
c = free_cam("pov", 17, None)
eyeW = {f: wpos(eyesT, f) for f in range(PV0, PV1 + 1)}
def _yaw(f):
    t = f - PV0; return -(26.0 * 22.0) * (1 - math.exp(-t / 22.0))
cam_keys(c, PV0, PV1, lambda f: eyeW[f] + V(0, -0.03, 0),
         lambda f: eyeW[f] + V(0, -0.03, 0) + V(math.sin(R(_yaw(f))) * 2, -math.cos(R(_yaw(f))) * 2, -0.25 + 0.12 * math.sin((f - PV0) * 0.25)),
         lambda f: 14 * math.sin((f - PV0) * 0.21) * math.exp(-(f - PV0) / 60.0))
# 4 chayqalish: keng plan, past burchak, gollandcha tebranish
WB0, WB1 = S["wobble"]
c = free_cam("wobble", 16, 4.0, focus=faceT)
cam_keys(c, WB0, WB1, lambda f: MW + lerp_keys([(WB0, V(-1.15, -1.75, 0.28)), (WB1, V(-0.7, -1.45, 0.4))], f),
         lambda f: wpos(faceT, f) + V(0, 0, -0.35), lambda f: 12 * math.sin((f - WB0) * 0.17), step=2)
# 5 rentgenga o'tish: tez aylanma
XI0, XI1 = S["xin"]; FX = FACE["xin"]
c = abs_cam("xin", [(XI0, FX + V(0.7, -0.75, -0.15)), (XI0 + 13, FX + V(0.1, -0.85, -0.08)), (XI1, FX + V(-0.45, -0.6, 0.0))],
            [(XI0, FX + V(0, 0.05, -0.3)), (XI1, FX + V(0, 0.05, -0.12))], 26, 5.6)
# 6 quloqqa crash zoom: labirint
EA0, EA1 = S["ear"]
c = rel_cam("ear", earT, 26, 4.0, [(EA0, V(0.85, -0.55, 0.08)), (EA0 + 7, V(0.32, -0.16, 0.03)), (F_BAL, V(0.17, -0.07, 0.02)), (EA1, V(0.13, -0.03, 0.025))])
lens_keys(c, [(EA0, 26), (EA0 + 7, 40), (EA1, 50)]); shake(c, EA0 + 6, EA0 + 16, 0.006, seed=6); shake(c, F_BAL, F_BAL + 10, 0.004, seed=61)
# kanal yordamchilari: ampula dunyo koordinatasi (devor to'xtagandan keyin)
def amp_frame(th):
    r_ = V(math.cos(R(th)), math.sin(R(th)), 0); t_ = V(-math.sin(R(th)), math.cos(R(th)), 0)
    return CAN + r_ * RM, r_, t_
A0, r0_, t0_ = amp_frame(0.0)
AS, rS, tS = amp_frame(TH_STOP)
# 7 kanal: halqa bo'ylab ampulaga uchib kelish ("tukchalar" da tukchalar ko'rinadi)
CA0, CA1 = S["canal"]
c = abs_cam("canal", [(CA0, CAN + V(-0.6, -2.7, 1.5)), (F_TUK - 18, A0 + V(0.25, -1.3, 0.55)), (F_TUK, A0 + V(0.55, -0.62, 0.2)), (CA1, A0 + V(0.62, -0.4, 0.12))],
            [(CA0, CAN + V(0.2, 0, 0)), (F_TUK - 18, A0 + V(-0.1, 0, 0)), (F_TUK, A0 + V(0, 0, 0.0)), (CA1, A0 + V(0, 0, 0.02))], 24, 5.6)
lens_keys(c, [(CA0, 22), (F_TUK, 34), (CA1, 38)])
# 8 tepadan: Megan yana aylanadi
SP0, SP1 = S["spintop"]
c = free_cam("spintop", 15, 5.6, focus=hipsE)
cam_keys(c, SP0, SP1, lambda f: MW + V(0.05, -0.25, 2.55), lambda f: MW + V(0, 0, 0.5), lambda f: 40 + 4.0 * (f - SP0))
# 9 birga aylanadi: tepadan-qiya, sekin aylanma
TG0, TG1 = S["together"]
c = free_cam("together", 24, 5.6, focus=None)
cam_keys(c, TG0, TG1, lambda f: CAN + V(3.1 * math.sin(R(-30 + 0.5 * (f - TG0))), -3.1 * math.cos(R(-30 + 0.5 * (f - TG0))), 2.5),
         lambda f: CAN + V(0, 0, -0.1))
c.data.dof.focus_distance = 3.9
# 10 to'xtash: devor keskin to'xtaydi (silkinish), kamera ampula tomonga
HL0, HL1 = S["halt"]
c = abs_cam("halt", [(HL0, CAN + rS * 2.2 + tS * 0.6 + V(0, 0, 1.6)), (F_HALT, AS + rS * 1.05 + tS * 0.35 + V(0, 0, 0.7)), (HL1, AS + rS * 0.85 + tS * 0.2 + V(0, 0, 0.45))],
            [(HL0, CAN), (F_HALT, AS + V(0, 0, 0)), (HL1, AS + V(0, 0, 0))], 26, 5.6)
shake(c, F_HALT, F_HALT + 12, 0.05, seed=10)
# 11 choy: istakan, DOF, sekin push-in + yon siljish
TE0, TE1 = S["tea"]; GT = TEA + V(0, 0, TT + 0.013 + TEA_H)
c = abs_cam("tea", [(TE0, GT + V(0.14, -0.3, 0.38)), (TE1, GT + V(0.06, -0.2, 0.27))], [(TE0, GT + V(0, 0.0, -0.03)), (TE1, GT + V(0, 0, -0.012))], 50, 4.0)
shake(c, F_TEA, F_TEA + 6, 0.004, seed=11)
# 12 inersiya: ampula yaqin, kupula egiladi (yonidan — oqim yo'nalishi ko'rinadi)
IN0, IN1 = S["inertia"]
c = abs_cam("inertia", [(IN0, AS + rS * 0.95 + tS * 0.25 + V(0, 0, 0.3)), (IN1, AS + rS * 0.62 + tS * 0.08 + V(0, 0, 0.12))],
            [(IN0, AS + V(0, 0, 0.02)), (IN1, AS + V(0, 0, 0.04))], 32, 6.3)
# 13 tukchalar: crash zoom, yonib-o'chadi
c = abs_cam("hairs", [(HA0, AS + rS * 1.0 + tS * 0.12 + V(0, 0, 0.2)), (HA0 + 4, AS + rS * 0.72 + tS * 0.06 + V(0, 0, 0.1)), (HA1, AS + rS * 0.66 + tS * 0.04 + V(0, 0, 0.08))],
            [(HA0, AS + V(0, 0, 0.0)), (HA1, AS + V(0, 0, 0.0))], 30, 8.0)
lens_keys(c, [(HA0, 28), (HA0 + 4, 36), (HA1, 38)]); shake(c, HA0 + 3, HA0 + 14, 0.01, seed=13)
# 14 miya: rentgen bosh, 3/4 orqadan aylanma, "yolg'on" da silkinish
FB = FACE["brain"]
c = abs_cam("brain", [(BR0, FB + V(0.55, 0.42, 0.18)), (F_YOLG, FB + V(0.5, -0.1, 0.16)), (BR1, FB + V(0.38, -0.32, 0.14))],
            [(BR0, FB + V(0, 0.1, 0.02)), (BR1, FB + V(0, 0.07, 0.02))], 30, 5.6)
lens_keys(c, [(BR0, 28), (F_YOLG - 1, 32), (F_YOLG + 2, 40), (BR1, 42)]); shake(c, F_YOLG, F_YOLG + 12, 0.012, seed=14)
# 15 ko'zlar: yaqin plan, DOF, sekin push-in
EY0, EY1 = S["eyes"]
c = rel_cam("eyes", eyesT, 50, 2.0, [(EY0, V(0.03, -0.55, 0.01)), (EY1, V(0.015, -0.26, 0.0))])
lens_keys(c, [(EY0, 50), (EY1, 62)])
# 16 ziddiyat: rentgen, oldidan, kuchli silkinish
c = rel_cam("clash", faceT, 30, 5.6, [(CL0, V(0.18, -0.62, 0.1)), (F_CLASH, V(0.1, -0.45, 0.06)), (CL1, V(0.06, -0.34, 0.05))])
lens_keys(c, [(CL0, 28), (F_CLASH, 32), (F_CLASH + 3, 40), (CL1, 42)]); shake(c, F_CLASH, CL1, 0.012, seed=16, decay=False)
# 17 yiqilish: tepadan, kamera aylanib (roll) tushadi
FA0, FA1 = S["fall"]
hipW = {f: wpos(hipsE, f) for f in range(FA0, FA1 + 1)}
c = free_cam("fall", 16, 4.0, focus=hipsE)
cam_keys(c, FA0, FA1, lambda f: hipW[f] * V(1, 1, 0) + lerp_keys([(FA0, V(0.2, -1.4, 1.9)), (FA1, V(0.05, -0.7, 2.3))], f),
         lambda f: hipW[f] + V(0, 0, 0.2), lambda f: -6 * (f - FA0) - 0.25 * (f - FA0) ** 2)
lens_keys(c, [(FA0, 18), (FA1, 15)])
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
# 7) YORUG'LIK VA FON
# ======================================================================
w = bpy.data.worlds.new("world"); sc.world = w; w.use_nodes = True
N = w.node_tree.nodes; L = w.node_tree.links
out = N["World Output"]; N.remove(N["Background"])
env = N.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(PH + "kloofendal_48d_partly_cloudy_puresky.hdr")
mp = N.new("ShaderNodeMapping"); tc = N.new("ShaderNodeTexCoord"); mp.inputs["Rotation"].default_value = (0, 0, R(110))
L.new(tc.outputs["Generated"], mp.inputs[0]); L.new(mp.outputs[0], env.inputs[0])
bg_env = N.new("ShaderNodeBackground"); L.new(env.outputs[0], bg_env.inputs[0])
bg_col = N.new("ShaderNodeBackground")
a1 = N.new("ShaderNodeAddShader"); L.new(bg_env.outputs[0], a1.inputs[0]); L.new(bg_col.outputs[0], a1.inputs[1]); L.new(a1.outputs[0], out.inputs["Surface"])
WORLD = {"room": (1.0, (0, 0, 0), 0.0), "xr": (0.0, (0.004, 0.01, 0.028), 1.0), "can": (0.0, (0.03, 0.008, 0.006), 1.0),
         "tea": (0.5, (0, 0, 0), 0.0)}
def world_of(n):
    return "room" if n in ROOMN else "xr" if n in XRN else "can" if n in CANN else "tea"
for f, n in SHOTS:
    es, col, cs = WORLD[world_of(n)]
    bg_env.inputs[1].default_value = es; bg_env.inputs[1].keyframe_insert("default_value", frame=f)
    bg_col.inputs[0].default_value = (*col, 1); bg_col.inputs[0].keyframe_insert("default_value", frame=f)
    bg_col.inputs[1].default_value = cs; bg_col.inputs[1].keyframe_insert("default_value", frame=f)
interp(w.node_tree, "CONSTANT")
FT = empty("faceKeyT"); cl_ = FT.constraints.new("COPY_LOCATION"); cl_.target = faceT
ROOMALL = ROOM
# xona (kunduzi): quyosh derazadan, deraza yorug'ligi, xona ichi to'ldiruvchi
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sc.collection.objects.link(sun)
sun.location = tuple(MEG + V(1.5, 8, 6)); sun.data.angle = R(2.5); sun.data.color = (1.0, 0.93, 0.82)
tt = sun.constraints.new("TRACK_TO"); tt.target = empty("sunT", tuple(MEG + V(0, 0.5, 0))); tt.track_axis = "TRACK_NEGATIVE_Z"; tt.up_axis = "UP_Y"
for f, e in lights_for(ROOMALL + TEAR, 4.0): sun.data.energy = e; sun.data.keyframe_insert("energy", frame=f)
interp(sun.data, "CONSTANT")
area("win_light", (0, Y1 - 0.15, 1.5), 2.0, (0.85, 0.92, 1.0), lights_for(ROOMALL, 260.0), target=empty("winT", tuple(MEG + V(0, 0, 0.9))))
area("cam_fill", tuple(MEG + V(0.6, -2.4, 2.1)), 2.0, (1.0, 0.9, 0.78), lights_for(ROOMALL, 120.0), target=FT)
area("ceil_fill", (0.0, 0.0, 2.6), 2.5, (1.0, 0.92, 0.82), lights_for(ROOMALL, 90.0), target=empty("cfT", (0, 0.2, 0)))
area("face_key", tuple(MEG + V(-1.1, -1.2, 1.9)), 0.8, (1.0, 0.92, 0.85), lights_for(rng("stop", "eyes"), 40.0), target=FT)
# rentgen
HT = empty("xrT"); clh = HT.constraints.new("COPY_LOCATION"); clh.target = headE
area("X_key", tuple(MEG + V(1.2, -1.2, 2.0)), 1.0, (0.8, 0.9, 1.0), lights_for(XR, 25.0), target=HT)
area("X_rim", tuple(MEG + V(-1.0, 0.8, 1.8)), 1.0, (0.3, 0.55, 1.0), lights_for(XR, 30.0), target=HT)
# kanal
CT_ = empty("canT", tuple(CAN))
area("C_key", tuple(CAN + V(1.2, -2.0, 2.4)), 1.5, (1.0, 0.92, 0.85), lights_for(CANR, 160.0), target=CT_)
area("C_fill", tuple(CAN + V(-2.2, 0.8, 0.6)), 1.5, (1.0, 0.7, 0.6), lights_for(CANR, 70.0), target=CT_)
area("C_rim", tuple(CAN + V(0.5, 2.4, 1.6)), 1.2, (0.4, 0.65, 1.0), lights_for(CANR, 110.0), target=CT_)
area("C_amp", tuple(AS + rS * 0.9 + V(0, 0, 0.9)), 0.4, (1.0, 0.95, 0.85), lights_for(rng("halt", "inertia", "hairs"), 18.0), target=empty("ampT", tuple(AS)))
# choy
GTT = empty("teaT", tuple(GT))
area("T_key", tuple(TEA + V(-0.6, -0.4, 1.4)), 0.6, (1.0, 0.9, 0.78), lights_for(TEAR, 45.0), target=GTT)
area("T_rim", tuple(TEA + V(0.3, 0.8, 1.2)), 0.8, (0.85, 0.92, 1.0), lights_for(TEAR, 60.0), target=GTT)
area("T_fill", tuple(TEA + V(0.5, -0.8, 1.0)), 1.0, (1.0, 0.95, 0.9), lights_for(TEAR, 18.0), target=GTT)

# ======================================================================
# 8) RENDER
# ======================================================================
r = sc.render
r.engine = "CYCLES"; sc.cycles.device = "CPU"
sc.cycles.samples = int(os.environ.get("SAMPLES", 8)); sc.cycles.use_adaptive_sampling = True
sc.cycles.use_denoising = True; sc.cycles.max_bounces = 16; sc.cycles.transparent_max_bounces = 32; sc.cycles.transmission_bounces = 16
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
