# Tunda oyoq tomir tortishi (boldir krampi) — Zack D. Films uslubida 29 s video (702 kadr, 24 fps, 9:16).
# Asos: zack_test/scene3.py + mixchar.py; yotoqxona falaj/falaj.py dan, rentgen/impulslar/kamera yordamchilari qorongi/qorongi.py dan,
# egri chiziqlar/miya: zack_test/burish/parts.py. Kadr rejasi: STORYBOARD.md. Assetlar: zack_test/tools/get_tomir.sh
# Render: OUT=/tmp/claude-0/frames/ SAMPLES=8 PCT=40 /tmp/claude-0/bvenv/bin/python -I zack_test/tomir/tomir.py --render
# Sinov:  FRAMES=30,140,280,390,580 PCT=30 OUT=/tmp/claude-0/test/ ... --render
import bpy, math, sys, os, random, bmesh
HERE = os.path.dirname(os.path.abspath(__file__))
ZT = os.path.dirname(HERE)
sys.path.insert(0, ZT); sys.path.insert(0, os.path.join(ZT, "burish"))
from mathutils import Vector, Matrix, Euler, Quaternion
import mixchar as mc

R = math.radians
OUT = os.environ.get("OUT", "/tmp/claude-0/frames/")
PH = os.environ.get("PH_DIR", "/tmp/claude-0/assets/ph/")
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
import parts as P
P.VIEWPORT_OFF = True
sc = bpy.context.scene
sc.render.fps = 24
END = 702
sc.frame_start, sc.frame_end = 1, END

# ---------------- kadrlar (ovoz so'zlariga bog'langan, Whisper; STORYBOARD.md) ----------------
SHOTS = [(1, "hook"), (49, "jolt"), (79, "pain"), (123, "stone"), (168, "xbrain"), (206, "xsignal"), (255, "xcontract"),
         (296, "fibers"), (338, "water"), (372, "ions"), (417, "walk"), (455, "tired"), (499, "stop"), (555, "stretch"),
         (602, "stretch2"), (640, "xrelax"), (680, "end")]
S = {}
for i, (f, n) in enumerate(SHOTS):
    S[n] = (f, (SHOTS[i + 1][0] - 1) if i + 1 < len(SHOTS) else END)
def rng(*names): return [S[n] for n in names]
ROOMN = ("hook", "jolt", "pain", "stone", "water", "stop", "stretch", "stretch2", "end")
XRN = ("xbrain", "xsignal", "xcontract", "xrelax")
MICN = ("fibers", "ions")
STRN = ("walk", "tired")
ROOM = rng(*ROOMN); XR = rng(*XRN); MICR = rng(*MICN); STREET = rng(*STRN)
F_CRAMP = 52        # "to'satdan" — boldir tortishadi
F_MOAN = 74         # to'lg'anish boshlanadi
F_ION = 397         # "yetishmasligi" — ionlar yo'qoladi
F_REACH = 560       # qo'llar oyoq uchiga cho'ziladi
F_PULL = 594        # "o'zingizga qarab" — panja tortiladi
F_RELAX = 652       # "cho'zilib" — mushak bo'shashadi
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
    """yonma-yon oraliqlar birlashtiriladi: aks holda (b+1, 0) kaliti keyingi oraliqning (a, E) kalitini bosib qo'yadi"""
    mg = []
    for a, b in sorted(ranges):
        if mg and a <= mg[-1][1] + 1: mg[-1][1] = max(mg[-1][1], b)
        else: mg.append([a, b])
    keys = [(1, 0)]
    for a, b in mg: keys += [(a, energy), (b + 1, 0)]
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
def noisy(o, strength=0.05, scale=0.5, sub=0, seed=0):
    t = bpy.data.textures.new(o.name + "_n", "CLOUDS"); t.noise_scale = scale
    if sub:
        s = o.modifiers.new("s", "SUBSURF"); s.levels = sub; s.render_levels = sub; s.show_viewport = False
    d = o.modifiers.new("d", "DISPLACE"); d.texture = t; d.strength = strength; d.texture_coords = "LOCAL"
    d.show_viewport = False
    return o
def lin(m, path_part="phase"):
    for fc in mc._fcurves(m.node_tree.animation_data.action):
        if path_part in fc.data_path:
            for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
def wpos(o, f):
    sc.frame_set(f); bpy.context.view_layer.update(); return o.matrix_world.translation.copy()
def mid(n): a, b = S[n]; return (a + b) // 2

# ======================================================================
# 1) YOTOQXONA (tun, oy nuri) — falaj.py dan
# ======================================================================
room_objs = []
def R_(o): room_objs.append(o); return o
floor_m = pbr("floor", "laminate_floor_02", 0.5)
wall_m = pbr("wall", "painted_plaster_wall", 0.6, tint=(0.62, 0.72, 0.82))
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
sky_m = mat("night_sky", (0, 0, 0), 1.0, emit=0.5, emit_col=(0.02, 0.04, 0.12))
R_(plane("sky", (6, 4), (0.6, Y0 - 1.2, 1.6), sky_m, rot=(90, 0, 0)))
star_m = mat("star", (1, 1, 1), emit=6.0)
for i in range(30):
    R_(sphere(f"star{i}", random.uniform(0.004, 0.009), (random.uniform(-1.4, 2.6), Y0 - 1.15, random.uniform(1.0, 3.4)), star_m, sub=1))
R_(sphere("moon", 0.11, (1.05, Y0 - 1.1, 2.55), mat("moon_m", (0.9, 0.93, 1.0), emit=8.0), sub=3))
for x in (WX0 - 0.22, WX1 + 0.22):
    c_ = R_(box("curtain", (0.4, 0.06, 2.4), (x, Y0 + 0.08, 1.3), mat("curtain_m", (0.55, 0.6, 0.72), 0.9, sss=0.1)))
    d_ = c_.modifiers.new("wave", "WAVE"); d_.height = 0.04; d_.width = 0.12; d_.narrowness = 1; d_.use_y = False; d_.speed = 0
DESK = Vector((0.6, -1.3, 0)); DESK_TOP = 0.715
R_(import_gltf(PH + "WoodenTable_01/WoodenTable_01.gltf", tuple(DESK), 0, (1.0, 1.1, 1.3)))
R_(import_gltf(PH + "modern_arm_chair_01/modern_arm_chair_01.gltf", (0.6, -0.5, 0), 0, 1.0))
R_(import_gltf(PH + "desk_lamp_arm_01/desk_lamp_arm_01.gltf", (1.25, -1.45, DESK_TOP), 200, 1.0))
R_(import_gltf(PH + "potted_plant_01/potted_plant_01.gltf", (1.65, -1.35, 0), 30, 0.9))
R_(import_gltf(PH + "Shelf_01/Shelf_01.gltf", (X1 - 0.02, 0.55, 0), -90, 1.0))
R_(import_gltf(PH + "book_encyclopedia_set_01/book_encyclopedia_set_01.gltf", (X1 - 0.15, 0.82, 1.03), -90, 1.0))
R_(import_gltf(PH + "fancy_picture_frame_01/fancy_picture_frame_01.gltf", (X0 + 0.03, 0.35, 1.45), 90, 1.0))
# --- karavot (bosh tomoni +Y, devor -X tomonda) ---
BEDC = Vector((-1.55, 0.25, 0))
MT = 0.55                                          # matras usti
wood_m = mat("bed_wood", (0.33, 0.2, 0.12), 0.45, coat=0.2)
sheet_m = mat("sheet", (0.86, 0.88, 0.93), 0.75, sss=0.05)
duvet_m = bpy.data.materials.new("duvet"); duvet_m.use_nodes = True
N = duvet_m.node_tree.nodes; L = duvet_m.node_tree.links; b = N["Principled BSDF"]
tcd = N.new("ShaderNodeTexCoord"); wv = N.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = 6.0
L.new(tcd.outputs["Object"], wv.inputs["Vector"])
dmx = N.new("ShaderNodeMix"); dmx.data_type = "RGBA"; dmx.inputs[6].default_value = (0.12, 0.2, 0.45, 1); dmx.inputs[7].default_value = (0.2, 0.32, 0.6, 1)
L.new(P.math_n(N, L, "GREATER_THAN", wv.outputs["Fac"], 0.5), dmx.inputs["Factor"]); L.new(dmx.outputs[2], b.inputs["Base Color"])
b.inputs["Roughness"].default_value = 0.85; b.inputs["Sheen Weight"].default_value = 0.6
R_(box("bed_frame", (1.5, 2.1, 0.22), tuple(BEDC + Vector((0, 0, 0.22))), wood_m, bevel=0.02))
R_(box("bed_head", (1.55, 0.08, 1.05), tuple(BEDC + Vector((0, 1.09, 0.525))), wood_m, bevel=0.02))
R_(box("bed_foot", (1.55, 0.06, 0.5), tuple(BEDC + Vector((0, -1.06, 0.25))), wood_m, bevel=0.02))
R_(box("mattress", (1.42, 2.0, 0.22), tuple(BEDC + Vector((0, 0.0, MT - 0.11))), sheet_m, bevel=0.06))
for sx in (-0.33, 0.33):
    pl = R_(box(f"pillow{sx}", (0.6, 0.38, 0.12), tuple(BEDC + Vector((sx, 0.86, MT + 0.02))), sheet_m, bevel=0.06))
    noisy(pl, 0.02, 0.2)
# ko'rpa chetga surilgan (devor tomonda, uzun o'ram)
bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.13, depth=1.5, location=(0, 0, 0), rotation=(R(90), 0, 0))
duv = bpy.context.object; duv.name = "duvet"; bpy.ops.object.transform_apply(rotation=True)
for v in duv.data.vertices: v.co.x *= 1.5; v.co.z *= 0.75
duv.location = tuple(BEDC + Vector((-0.5, -0.25, MT + 0.07))); duv.data.materials.append(duvet_m); R_(duv)
for p in duv.data.polygons: p.use_smooth = True
noisy(duv, 0.06, 0.18, sub=2)
NS = BEDC + Vector((1.05, 0.85, 0))
R_(box("nightstand", (0.45, 0.4, 0.5), tuple(NS + Vector((0, 0, 0.25))), wood_m, bevel=0.01))
R_(import_gltf(PH + "alarm_clock_01/alarm_clock_01.gltf", tuple(NS + Vector((0.1, 0.08, 0.5))), -35, 1.3))
R_(plane("rug", (1.4, 1.0), (-0.3, -0.3, 0.004), mat("rug", (0.45, 0.14, 0.12), 0.95)))
R_(box("wall_door", (0.9, 0.04, 2.05), (-0.6, Y1 - 0.01, 1.025), mat("door", (0.5, 0.36, 0.25), 0.5, coat=0.2), bevel=0.01))
# stakan suv (tumbochkada): suv silindrining origin'i tubida — "lvl" masshtabi bilan kamayadi
GL = NS + Vector((-0.08, -0.07, 0.5))
glass_m = mat("glass", (0.95, 0.98, 1.0), 0.02, trans=1.0, coat=0.3)
glass_m.node_tree.nodes["Principled BSDF"].inputs["IOR"].default_value = 1.5
water_m = mat("water", (0.82, 0.93, 1.0), 0.0, trans=1.0)
water_m.node_tree.nodes["Principled BSDF"].inputs["IOR"].default_value = 1.33
bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.0315, depth=0.009, location=(0, 0, 0))
gb = bpy.context.object; gb.name = "glass_base"; gb.data.materials.append(glass_m); gb.location = tuple(GL + V(0, 0, 0.0045)); R_(gb)
for p in gb.data.polygons: p.use_smooth = abs(p.normal.z) < 0.5
bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.03, depth=0.1, location=(0, 0, 0))
wat = bpy.context.object; wat.name = "glass_water"
for v in wat.data.vertices:
    v.co.z += 0.05
    if v.co.z > 0.05: v.co.x *= 1.1; v.co.y *= 1.1
for p in wat.data.polygons: p.use_smooth = abs(p.normal.z) < 0.5
wat.data.materials.append(water_m); wat.location = tuple(GL + V(0, 0, 0.009)); R_(wat)
# shisha devor: yupqa ichi bo'sh silindr (tashqi + ichki sirt), suv kamayganda ham ko'rinadi
bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.0335, depth=0.104, location=(0, 0, 0), end_fill_type="NOTHING")
gw = bpy.context.object; gw.name = "glass_wall"
for v in gw.data.vertices:
    if v.co.z > 0: v.co.x *= 1.1; v.co.y *= 1.1
sol = gw.modifiers.new("sol", "SOLIDIFY"); sol.thickness = 0.0012; sol.offset = 1.0
for p in gw.data.polygons: p.use_smooth = True
gw.data.materials.append(glass_m); gw.location = tuple(GL + V(0, 0, 0.061)); R_(gw)
WA0, WA1 = S["water"]
key(wat, 1, scale=1.0); key(wat, WA0 + 3, scale=1.0)
key(wat, WA0 + 16, scale=(1, 1, 0.45)); key(wat, WA1 - 4, scale=(1, 1, 0.08)); key(wat, WA1 + 1, scale=1.0)
interp(wat, "LINEAR", "scale")
for fc in fcurves(wat):
    for kp in fc.keyframe_points:
        if kp.co[0] in (WA1 - 4, 1): kp.interpolation = "CONSTANT"

# ======================================================================
# 2) MEGAN: pijama shorti (Pants mesh'ining tizzadan pasti = teri), yalang oyoq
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
MM = {o.name.split("_", 1)[1]: o for o in mmeshes}
pants = MM["Pants"]
SKIN = tuple(float(x) for x in os.environ.get("SKIN", "0.62,0.38,0.29").split(","))
skin_m = bpy.data.materials.new("leg_skin"); skin_m.use_nodes = True
N = skin_m.node_tree.nodes; L = skin_m.node_tree.links; b = N["Principled BSDF"]
b.inputs["Base Color"].default_value = (*SKIN, 1); b.inputs["Roughness"].default_value = 0.5
b.inputs["Subsurface Weight"].default_value = 0.25; b.inputs["Subsurface Scale"].default_value = 0.004
b.inputs["Subsurface Radius"].default_value = (1.0, 0.35, 0.2); b.inputs["Specular IOR Level"].default_value = 0.35
tcs = N.new("ShaderNodeTexCoord"); nzs = N.new("ShaderNodeTexNoise"); nzs.inputs["Scale"].default_value = 400.0
L.new(tcs.outputs["Object"], nzs.inputs["Vector"]); bps = N.new("ShaderNodeBump"); bps.inputs["Strength"].default_value = 0.08
L.new(nzs.outputs["Fac"], bps.inputs["Height"]); L.new(bps.outputs[0], b.inputs["Normal"])
red_ = value_node(skin_m, "red", 0.0)                   # krampda boldir qizaradi
cmx = N.new("ShaderNodeMix"); cmx.data_type = "RGBA"; cmx.inputs[6].default_value = (*SKIN, 1); cmx.inputs[7].default_value = (0.7, 0.25, 0.2, 1)
L.new(red_, cmx.inputs["Factor"]); L.new(cmx.outputs[2], b.inputs["Base Color"])
pj_m = bpy.data.materials.new("pajama"); pj_m.use_nodes = True
N = pj_m.node_tree.nodes; L = pj_m.node_tree.links; b = N["Principled BSDF"]
tcp = N.new("ShaderNodeTexCoord"); ck = N.new("ShaderNodeTexChecker"); ck.inputs["Scale"].default_value = 28.0
ck.inputs["Color1"].default_value = (0.55, 0.62, 0.8, 1); ck.inputs["Color2"].default_value = (0.82, 0.84, 0.9, 1)
L.new(tcp.outputs["Object"], ck.inputs["Vector"]); L.new(ck.outputs["Color"], b.inputs["Base Color"])
b.inputs["Roughness"].default_value = 0.85; b.inputs["Sheen Weight"].default_value = 0.5
pants.data.materials.clear(); pants.data.materials.append(pj_m); pants.data.materials.append(skin_m)
pw = pants.matrix_world.copy()               # matrix_world "jonli": keyin root siljisa o'zgaradi
KNEE_Z = 0.6
for p in pants.data.polygons:
    p.material_index = 1 if (pw @ p.center).z < KNEE_Z else 0
# shim pochasi keng: tizzadan pastni oyoq o'qi tomon toraytiramiz (boldir 9.5 sm, to'piq 6 sm)
def leg_axis(z):
    t = max(0.0, min(1.0, (z - 0.1) / 0.42)); return 0.145 - 0.025 * t, 0.043 - 0.04 * t
inv = pw.inverted()
calf_w = {}
for v in pants.data.vertices:
    w = pw @ v.co
    if w.z > KNEE_Z + 0.02: continue
    sx = 1 if w.x > 0 else -1
    ax, ay = leg_axis(w.z); ax *= sx
    k = 0.66 if w.z < 0.14 else 0.66 + 0.26 * min(1.0, (w.z - 0.14) / 0.16) if w.z < 0.3 else 0.92 if w.z < 0.5 else 0.92 + 0.08 * (w.z - 0.5) / 0.12
    w2 = Vector((ax + (w.x - ax) * k, ay + (w.y - ay) * k, w.z))
    v.co = inv @ w2
    if sx > 0: calf_w[v.index] = w2
# shape key "cramp": chap boldir orqasi (+Y) toshdek bo'rtadi, pastroq to'piq tortiladi
pants.shape_key_add(name="Basis", from_mix=False)
ck_ = pants.shape_key_add(name="cramp", from_mix=False); ck_.value = 0.0
for i, w in calf_w.items():
    ax, ay = leg_axis(w.z)
    dy = w.y - ay
    if dy <= 0: continue
    g = math.exp(-((w.z - 0.33) / 0.075) ** 2)
    knot = math.exp(-((w.z - 0.36) / 0.03) ** 2) * math.exp(-((w.x - ax - 0.012) / 0.02) ** 2)
    d = Vector((0.25 * (w.x - ax), 1.0, 0.0)) * (0.016 * g * min(1.0, dy / 0.04)) + Vector((0, 0.006 * knot, 0))
    ck_.data[i].co = inv @ (w + d)
CRAMP = pants.data.shape_keys.key_blocks["cramp"]
def ckv(f, v): CRAMP.value = v; CRAMP.keyframe_insert("value", frame=f)
ckv(1, 0.0); ckv(F_CRAMP - 1, 0.0); ckv(F_CRAMP + 3, 1.0)
rj = random.Random(5)
for f_ in range(F_CRAMP + 5, 630, 3): ckv(f_, 0.86 + 0.14 * rj.random())          # titrash
ckv(F_PULL + 30, 0.8); ckv(F_RELAX, 0.25); ckv(F_RELAX + 18, 0.0)
interp(pants.data.shape_keys, "LINEAR")
for f_, v in ((1, 0.0), (F_CRAMP, 0.0), (F_CRAMP + 6, 0.55), (F_PULL, 0.55), (F_RELAX + 10, 0.0)):
    red_.default_value = v; red_.keyframe_insert("default_value", frame=f_)

def A_(f, inplace=True):
    a = mc.load_action(f, inplace); sc.render.fps = 24; return a
def strip(arm, act, start, repeat=1.0, speed=1.0, src=None, bi=0, bo=0):
    s = mc.add_strip(arm, act, start, repeat=repeat, speed=speed, blend=0, hold=False, src=src)
    s.use_auto_blend = False; s.blend_in = bi; s.blend_out = bo
    return s
def span(act, n, src=None):
    a, b = src or act.frame_range
    return n / ((b - a) * 0.8)
def place(root, f, loc, rot=0.0):
    root.location = loc; root.rotation_euler = (0, 0, R(rot))
    for p in ("location", "rotation_euler"): root.keyframe_insert(p, frame=f)

BED_LAY = BEDC + V(0.12, 0.27, MT - 0.95)             # Laying_*: Hips root'dan ~1.07 m baland
BED_SIT = BEDC + V(0.12, 0.22, MT - 0.09)             # Sitting_Idle_2 / Male_Sitting_Pose_15: Hips ~0.12–0.16
STRT = V(300.0, 0.0, 0.14)                             # ko'cha (trotuar 0.14 m)
W0, W1 = S["walk"]; T0, T1 = S["tired"]
WALK_V = 1.25 / 24                                     # m/kadr
place(mroot, 1, tuple(BED_LAY))
place(mroot, W0, tuple(STRT + V(0, 0, 0)))
place(mroot, W1, tuple(STRT + V(0, -WALK_V * (W1 - W0), 0)))
place(mroot, T0, tuple(STRT + V(0.0, -6.0, 0)))
place(mroot, S["stop"][0], tuple(BED_SIT))
place(mroot, S["end"][0], tuple(BED_LAY))
for fc in fcurves(mroot):
    for k in fc.keyframe_points:
        k.interpolation = "LINEAR" if (k.co.x == W0 and fc.data_path == "location") else "CONSTANT"
SLEEP = A_("Laying_Sleeping.fbx", inplace=False)
strip(meg, SLEEP, 1, repeat=span(SLEEP, F_MOAN + 12))
MOAN = A_("Laying_Moaning.fbx", inplace=False)
strip(meg, MOAN, F_MOAN, repeat=span(MOAN, W0 - F_MOAN), bi=6)
WALK = A_("Female_Walk.fbx")
strip(meg, WALK, W0 - 6, repeat=span(WALK, W1 - W0 + 8))
RUNT = A_("Running_Tired.fbx", inplace=False)
strip(meg, RUNT, T0, speed=1.0, src=(20, 20 + (T1 - T0 + 2) / 0.8))
SIT = A_("Sitting_Idle_2.fbx", inplace=False)
strip(meg, SIT, S["stop"][0], repeat=span(SIT, F_REACH + 25 - S["stop"][0]))
REACH = A_("Male_Sitting_Pose_15.fbx", inplace=False)
rs_ = strip(meg, REACH, F_REACH, bi=18); rs_.action_frame_start, rs_.action_frame_end = 1, 2
rs_.frame_end = S["end"][0]; rs_.extrapolation = "NOTHING"
strip(meg, SLEEP, S["end"][0], repeat=span(SLEEP, END - S["end"][0] + 3))
for o in mmeshes: vis(o, ROOM + STREET, recursive=False)
vis(MM["Sneakers"], STREET, recursive=False)
# Body'dagi panjalar (krossovka ostida) teksturasi teri emas: oyoq terisi materialini beramiz
sock_m = bpy.data.materials.new("sock"); sock_m.use_nodes = True
_N = sock_m.node_tree.nodes; _b = _N["Principled BSDF"]; _b.inputs["Base Color"].default_value = (0.72, 0.74, 0.8, 1)
_b.inputs["Roughness"].default_value = 0.95; _b.inputs["Sheen Weight"].default_value = 0.8
_nz = _N.new("ShaderNodeTexNoise"); _nz.inputs["Scale"].default_value = 900.0; _bp = _N.new("ShaderNodeBump"); _bp.inputs["Strength"].default_value = 0.3
sock_m.node_tree.links.new(_nz.outputs["Fac"], _bp.inputs["Height"]); sock_m.node_tree.links.new(_bp.outputs[0], _b.inputs["Normal"])
body = MM["Body"]; body.data.materials.append(sock_m); _bw = mroot.matrix_world.inverted() @ body.matrix_world
pants.data.materials.append(sock_m)
for p in pants.data.polygons:
    if (pw @ p.center).z < 0.135: p.material_index = 2
for p in body.data.polygons:
    if (_bw @ p.center).z < 0.14: p.material_index = len(body.data.materials) - 1

# --- qo'shimcha suyak burilishlari (NLA COMBINE): chap panja cho'ziladi (krampi), keyin o'ziga tortiladi ---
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
PLANT = float(os.environ.get("PLANT", -38))            # mahalliy X manfiy = panja pastga (plantar)
for bn in ("LeftFoot", "LeftToeBase", "LeftLeg"): pq(meg, bn, 1, (0, 0, 0)); pq(meg, bn, F_CRAMP - 1, (0, 0, 0))
pq(meg, "LeftFoot", F_CRAMP + 3, (PLANT, 0, 0)); pq(meg, "LeftToeBase", F_CRAMP + 3, (-30, 0, 0))
pq(meg, "LeftLeg", F_CRAMP + 2, (8, 0, 0)); pq(meg, "LeftLeg", F_CRAMP + 7, (0, 0, 0))
pq(meg, "LeftFoot", W0 - 1, (PLANT, 0, 0)); pq(meg, "LeftToeBase", W0 - 1, (-30, 0, 0))
pq(meg, "LeftFoot", W0, (0, 0, 0)); pq(meg, "LeftToeBase", W0, (0, 0, 0))
pq(meg, "LeftFoot", T1, (0, 0, 0)); pq(meg, "LeftToeBase", T1, (0, 0, 0))
pq(meg, "LeftFoot", T1 + 1, (PLANT, 0, 0)); pq(meg, "LeftToeBase", T1 + 1, (-30, 0, 0))
pq(meg, "LeftFoot", F_PULL - 6, (PLANT, 0, 0)); pq(meg, "LeftToeBase", F_PULL - 6, (-30, 0, 0))
pq(meg, "LeftFoot", F_PULL + 24, (30, 0, 0)); pq(meg, "LeftToeBase", F_PULL + 24, (25, 0, 0))
pq(meg, "LeftFoot", S["end"][0] - 1, (30, 0, 0)); pq(meg, "LeftToeBase", S["end"][0] - 1, (25, 0, 0))
pq(meg, "LeftFoot", S["end"][0], (0, 0, 0)); pq(meg, "LeftToeBase", S["end"][0], (0, 0, 0))
for bn in ("Head", "Neck"): pq(meg, bn, 1, (0, 0, 0))
overlay(meg, "meg_overlay")
for fc in mc._fcurves(bpy.data.actions["meg_overlay"]):
    for kp in fc.keyframe_points:
        if kp.co.x in (W0 - 1, T1, S["end"][0] - 1): kp.interpolation = "CONSTANT"

# --- o'tirib cho'zish: chap oyoq tizzadan biroz bukiladi (IK), ikki qo'l oyoq uchini ushlaydi (IK) ---
def ik(bone, target, chain=2):
    c = meg.pose.bones["mixamorig:" + bone].constraints.new("IK"); c.target = target; c.chain_count = chain; c.use_tail = True
    c.influence = 0.0; return c
FOOT_T = empty("footT", tuple(BED_SIT + V(0.13, -0.6, 0.13)))
for f_, d in ((1, 0), (F_REACH, 0), (F_PULL, 0.04)):
    FOOT_T.location = tuple(BED_SIT + V(0.13, -0.6 + d, 0.13 + d * 0.5)); FOOT_T.keyframe_insert("location", frame=f_)
toeE = child_of_bone("toeL", meg, "LeftToeBase")
handTL = empty("handTL", (-0.03, 0.03, 0.02), toeE); handTR = empty("handTR", (0.035, 0.03, 0.02), toeE)
c_leg = ik("LeftLeg", FOOT_T); c_hl = ik("LeftHand", handTL, 3); c_hr = ik("RightHand", handTR, 3)
def ikey(c, pts):
    for f_, v in pts: c.influence = v; c.keyframe_insert("influence", frame=f_)
E0 = S["end"][0]
ikey(c_leg, [(1, 0), (F_REACH, 0), (F_REACH + 16, 1.0), (E0 - 1, 1.0), (E0, 0)])
ikey(c_hl, [(1, 0), (F_REACH + 4, 0), (F_REACH + 24, 1.0), (E0 - 1, 1.0), (E0, 0)])
ikey(c_hr, [(1, 0), (F_REACH + 2, 0), (F_REACH + 20, 1.0), (E0 - 1, 1.0), (E0, 0)])
for fc in mc._fcurves(meg.animation_data.action):
    for kp in fc.keyframe_points:
        if kp.co.x == E0 - 1: kp.interpolation = "CONSTANT"

headE = child_of_bone("meg_head", meg, "Head")
faceT = empty("faceT", (0.0, 0.075, 0.11), headE)      # Head fazosi: X chap, Y tepa, Z old
legE = child_of_bone("meg_lleg", meg, "LeftLeg")        # LeftLeg fazosi: Y suyak bo'ylab (pastga), Z old, -Z boldir orqasi
calfT = empty("calfT", (0.0, 0.17, -0.02), legE)
footE = child_of_bone("meg_lfoot", meg, "LeftFoot")
hipsE = child_of_bone("meg_hips", meg, "Hips")
chestE = child_of_bone("meg_chest", meg, "Spine2")
chestT = empty("chestT", (0.0, -0.04, 0.08), chestE)
BE = {}
for bn in ("Hips", "Spine", "Spine1", "Spine2", "Neck", "LeftUpLeg", "LeftLeg", "LeftFoot", "RightUpLeg", "RightLeg", "RightFoot"):
    BE[bn] = child_of_bone("E_" + bn, meg, bn)
def blen(bn):
    b = meg.data.bones["mixamorig:" + bn]
    return (meg.matrix_world @ b.tail_local - meg.matrix_world @ b.head_local).length
BLEN = {bn: blen(bn) for bn in BE}
FACE = {n: wpos(faceT, mid(n)) for n in S}
CALF = {n: wpos(calfT, mid(n)) for n in S}
print("BLEN", {k: round(v, 3) for k, v in BLEN.items()})

# ======================================================================
# 3) RENTGEN: shaffof Megan; miya, umurtqa, orqa miya + quymich nervi (sariq impulslar), oyoq suyaklari,
#    chap boldir mushagi (qizil; qisqaradi -> cho'ziladi va ko'k-tinch rangga o'tadi), uchqunlar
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
for o in mmeshes: vis(o, ROOM + STREET, recursive=False)
vis(MM["Sneakers"], STREET, recursive=False)
def bone_mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    out = N["Material Output"]; N.remove(N["Principled BSDF"])
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.5
    fac = P.math_n(N, L, "POWER", lw.outputs["Facing"], 1.2)
    gl = value_node(m, "glow", 1.2)
    em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.82, 0.92, 1.0, 1)
    L.new(P.math_n(N, L, "ADD", P.math_n(N, L, "MULTIPLY", fac, gl), 0.06), em.inputs["Strength"])
    tr = N.new("ShaderNodeBsdfTransparent")
    mx = N.new("ShaderNodeMixShader"); L.new(P.math_n(N, L, "ADD", P.math_n(N, L, "MULTIPLY", fac, 0.6), 0.08, clamp=True), mx.inputs[0])
    L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0])
    return m
skm = bone_mat("xr_bone")
xparts = []
def X_(o): xparts.append(o); return o
# ---- miya + bosh suyagi qobig'i ----
xb_m = brain_mat2("xbrain_m", 0.7)
xbrain, _ = P.build_brain("xbrain", headE, size=0.074)
xbrain.location = (0, 0.11, 0.03); xbrain.rotation_euler = (R(-90), 0, 0)
for o in xbrain.children_recursive:
    if o.type == "MESH": o.data.materials.clear(); o.data.materials.append(xb_m)
X_(xbrain)
X_(sphere("cranium", 1.0, (0, 0.1, 0.015), skm, scale=(0.072, 0.098, 0.092), sub=4, parent=headE))
brainT = empty("brainT", (0, 0.1, 0.03), headE)
# ---- suyaklar: umurtqa (har suyak fazosida orqa tomonda), son, katta/kichik boldir, panja ----
def seg(name, bn, a, b, r, m, off=(0, 0, 0), taper=None):
    L_ = BLEN[bn]; ox, oy, oz = off
    return X_(P.tube(name, [(ox, a * L_ + oy, oz), (ox, (a + b) / 2 * L_ + oy, oz), (ox, b * L_ + oy, oz)], r, m, BE[bn], taper=taper))
for bn in ("Hips", "Spine", "Spine1", "Spine2", "Neck"):
    seg("vert_" + bn, bn, 0.0, 1.0, 0.012, skm, (0, 0, -0.045))
    for k in range(3 if bn != "Hips" else 2):
        t = (k + 0.5) / 3
        X_(cyl(f"disc_{bn}{k}", 0.017, 0.012, (0, t * BLEN[bn], -0.045), skm, rot=(90, 0, 0), parent=BE[bn], verts=16))
for sd, sx in (("Left", -1), ("Right", 1)):                 # mahalliy X = qahramonning o'ngi: lateral tomon chap oyoqda -X
    seg(f"femur{sd}", sd + "UpLeg", 0.04, 0.96, 0.013, skm)
    X_(sphere(f"fhead{sd}", 0.022, (0, 0.0, 0), skm, sub=3, parent=BE[sd + "UpLeg"]))
    X_(sphere(f"patella{sd}", 0.016, (0, 0.0, 0.045), skm, scale=(1, 1.2, 0.6), sub=3, parent=BE[sd + "Leg"]))
    seg(f"tibia{sd}", sd + "Leg", 0.03, 0.97, 0.011, skm, (0, 0, 0.014))
    seg(f"fibula{sd}", sd + "Leg", 0.06, 0.98, 0.006, skm, ((-sx if sd == "Left" else sx) * 0.022, 0, -0.004))
    seg(f"foot{sd}", sd + "Foot", 0.0, 1.0, 0.012, skm, taper=[1.4, 1.0, 0.7])
X_(P.tube("pelvis", [(-0.13, 0.05, 0.02), (-0.09, -0.04, -0.03), (0, 0.0, -0.05), (0.09, -0.04, -0.03), (0.13, 0.05, 0.02)], 0.02, skm, BE["Hips"]))
# ---- asablar: orqa miya + chap quymich nervi -> boldir (impuls poyezdi, sariq) ----
nerve_m = train_mat("nerve", col=(0.55, 0.42, 0.08), pcol=(1.0, 0.78, 0.22))
nerves = []
nerves.append(X_(P.tube("stem", [(0, 0.06, -0.01), (0, 0.02, -0.03), (0, -0.02, -0.04)], 0.004, nerve_m, headE)))
for bn in ("Neck", "Spine2", "Spine1", "Spine"):
    nerves.append(seg("cord_" + bn, bn, 1.0, 0.0, 0.0042, nerve_m, (0, 0, -0.045)))
nerves.append(X_(P.tube("cord_hips", [(0, 0.098, -0.045), (0.01, 0.03, -0.05), (0.06, -0.03, -0.05), (0.089, -0.06, -0.035)], 0.0042, nerve_m, BE["Hips"])))
nerves.append(seg("sciatic", "LeftUpLeg", 0.0, 1.0, 0.004, nerve_m, (0, 0, -0.035)))
nerves.append(seg("tibialN", "LeftLeg", 0.0, 0.9, 0.0034, nerve_m, (0, 0, -0.018)))
rn = random.Random(17)
for k in range(9):                                          # boldir mushagiga tarmoqlar
    t = rn.uniform(0.08, 0.4); dx = rn.uniform(-0.03, 0.03)
    nerves.append(X_(P.tube(f"calfN{k}", [(0, t * BLEN["LeftLeg"], -0.018), (dx * 0.5, t * BLEN["LeftLeg"] + 0.03, -0.03),
                                           (dx, t * BLEN["LeftLeg"] + rn.uniform(0.05, 0.1), -0.042)], 0.0022, nerve_m, BE["LeftLeg"], taper=[1, 0.7, 0.4])))
# ---- boldir mushagi (LeftLeg fazosi: Y pastga, -Z orqa) ----
musc_m = bpy.data.materials.new("calf_muscle"); musc_m.use_nodes = True
N = musc_m.node_tree.nodes; L = musc_m.node_tree.links; b = N["Principled BSDF"]
b.inputs["Roughness"].default_value = 0.35; b.inputs["Coat Weight"].default_value = 0.6; b.inputs["Coat Roughness"].default_value = 0.2
b.inputs["Subsurface Weight"].default_value = 0.4; b.inputs["Subsurface Scale"].default_value = 0.003
tcm = N.new("ShaderNodeTexCoord"); wvm = N.new("ShaderNodeTexWave"); wvm.wave_type = "BANDS"; wvm.bands_direction = "X"
wvm.inputs["Scale"].default_value = 3.0; wvm.inputs["Distortion"].default_value = 2.0; wvm.inputs["Detail"].default_value = 3
L.new(tcm.outputs["Object"], wvm.inputs["Vector"])
calm = value_node(musc_m, "calm", 0.0); mg_ = value_node(musc_m, "glow", 0.3)
c1 = N.new("ShaderNodeMix"); c1.data_type = "RGBA"; c1.inputs[6].default_value = (0.4, 0.02, 0.03, 1); c1.inputs[7].default_value = (0.75, 0.1, 0.08, 1)
L.new(wvm.outputs["Fac"], c1.inputs["Factor"])
c2 = N.new("ShaderNodeMix"); c2.data_type = "RGBA"; L.new(calm, c2.inputs["Factor"]); L.new(c1.outputs[2], c2.inputs[6])
c2.inputs[7].default_value = (0.25, 0.45, 0.85, 1); L.new(c2.outputs[2], b.inputs["Base Color"])
ce = N.new("ShaderNodeMix"); ce.data_type = "RGBA"; L.new(calm, ce.inputs["Factor"])
ce.inputs[6].default_value = (1.0, 0.1, 0.05, 1); ce.inputs[7].default_value = (0.3, 0.6, 1.0, 1); L.new(ce.outputs[2], b.inputs["Emission Color"])
L.new(P.math_n(N, L, "MULTIPLY", P.math_n(N, L, "ADD", wvm.outputs["Fac"], 0.4), mg_), b.inputs["Emission Strength"])
bmp_ = N.new("ShaderNodeBump"); bmp_.inputs["Strength"].default_value = 0.3; L.new(wvm.outputs["Fac"], bmp_.inputs["Height"]); L.new(bmp_.outputs[0], b.inputs["Normal"])
muscE = X_(empty("muscE", (0, 0.03, 0), BE["LeftLeg"]))
for nm, c, s in (("gastroM", (0.014, 0.1, -0.022), (0.02, 0.095, 0.022)), ("gastroL", (-0.015, 0.09, -0.02), (0.018, 0.085, 0.02)),
                 ("soleus", (0, 0.19, -0.016), (0.028, 0.09, 0.016))):
    X_(sphere(nm, 1.0, c, musc_m, scale=s, sub=4, parent=muscE))
achil_m = mat("achilles", (0.85, 0.8, 0.7), 0.4, emit=0.3, emit_col=(1.0, 0.9, 0.8))
X_(P.tube("achilles", [(0, 0.26, -0.022), (0, 0.33, -0.028), (0, 0.41, -0.034)], 0.006, achil_m, BE["LeftLeg"], taper=[1.6, 1.0, 1.2]))
# qisqarish / cho'zilish (muscE masshtabi), titrash
XB0, XB1 = S["xbrain"]; XS0, XS1 = S["xsignal"]; XC0, XC1 = S["xcontract"]; XR0, XR1 = S["xrelax"]
key(muscE, 1, scale=(1, 1, 1)); key(muscE, F_CRAMP, scale=(1, 1, 1)); key(muscE, F_CRAMP + 4, scale=(1.25, 0.88, 1.25))
key(muscE, XC0 + 2, scale=(1.25, 0.88, 1.25)); key(muscE, XC0 + 10, scale=(1.45, 0.76, 1.5)); key(muscE, F_RELAX - 4, scale=(1.4, 0.78, 1.45))
key(muscE, F_RELAX + 20, scale=(0.9, 1.12, 0.9)); key(muscE, END, scale=(0.95, 1.06, 0.95))
interp(muscE, "LINEAR", "scale")
rt = random.Random(3)
for f_ in range(XS0, F_RELAX, 2):
    a = 0.003 if f_ < XC0 else 0.005
    key(muscE, f_, loc=(rt.uniform(-a, a), 0.03 + rt.uniform(-a, a), rt.uniform(-a, a)))
key(muscE, F_RELAX + 6, loc=(0, 0.03, 0))
for f_, v in ((1, 0.3), (XB0, 0.3), (XS0 + 10, 1.0), (XC0 + 6, 2.2), (XC1, 2.0), (F_RELAX - 6, 1.8), (F_RELAX + 20, 0.5)):
    val_key(musc_m, "glow", f_, v)
for f_ in range(XC0 + 8, XC1, 6): val_key(musc_m, "glow", f_, 2.6); val_key(musc_m, "glow", f_ + 3, 1.7)
for f_, v in ((1, 0.0), (F_RELAX, 0.0), (F_RELAX + 22, 1.0)): val_key(musc_m, "calm", f_, v)
lin(musc_m, "")
# ---- uchqunlar (boldir atrofida, miltillaydi) ----
spark_m = mat("spark", (1.0, 0.9, 0.5), 0.3, emit=2.6, emit_col=(1.0, 0.82, 0.35))
rsp = random.Random(9)
sparks = []
for k in range(14):
    t = rsp.uniform(0.05, 0.38) * BLEN["LeftLeg"]; a = rsp.uniform(-1.9, 1.9)
    p0 = Vector((0.045 * math.sin(a), t, -0.045 * math.cos(a)))
    pts = [tuple(p0)]
    for j in range(4):
        p0 = p0 + Vector((rsp.uniform(-0.015, 0.015), rsp.uniform(-0.02, 0.02), rsp.uniform(-0.01, 0.006)))
        pts.append(tuple(p0))
    sp_ = P.tube(f"spark{k}", pts, 0.0011, spark_m, BE["LeftLeg"], res=1)
    fr = [f_ for f_ in range(XS0 + 6, XC1 + 1) if rsp.random() < 0.22] + [f_ for f_ in range(XR0, XR0 + 14) if rsp.random() < 0.15]
    frames_vis(sp_, fr)
    sparks.append(sp_)
# ---- impulslar: miyadan pastga, "nazoratsiz" — tez va tartibsiz; cho'zilganda so'nadi ----
val_key(nerve_m, "count", 1, 5.0); val_key(nerve_m, "count", XS0, 9.0)
for f_, v in ((1, 0.0), (XB0, 0.0), (XB1, 2.5), (XS1, 9.0), (XC1, 14.0), (XR0, 15.0), (XR1, 16.5)): val_key(nerve_m, "phase", f_, v)
for f_, v in ((1, 0.0), (XB0 + 4, 0.0), (XB0 + 14, 16.0), (F_RELAX, 16.0), (F_RELAX + 22, 0.0)): val_key(nerve_m, "amp", f_, v)
for f_, v in ((1, 0.25), (XB0, 0.25), (XS0, 0.9), (F_RELAX, 0.9), (F_RELAX + 22, 0.15)): val_key(nerve_m, "glow", f_, v)
for f_ in range(XS0 + 3, XC1, 5): val_key(nerve_m, "glow", f_, 2.0); val_key(nerve_m, "glow", f_ + 2, 0.7)
lin(nerve_m, "")
for f_, v in ((1, 0.7), (XB0, 0.7), (XB0 + 4, 2.6), (XB0 + 8, 1.2), (XB0 + 13, 2.4), (XB0 + 18, 1.3), (XS0, 1.5), (XR0, 1.0)):
    val_key(xb_m, "glow", f_, v)
xb_m.node_tree.nodes["red"].outputs[0].default_value = 0.0
val_key(xb_m, "red", 1, 0.0); val_key(xb_m, "red", XB0 + 4, 0.7); val_key(xb_m, "red", XR0, 0.0)
lin(xb_m, "")
for o in xparts + nerves: vis(o, XR)
for o in room_objs: vis(o, ROOM)

# ======================================================================
# 4) MIKRO DUNYO: mushak tolalari to'plami (X o'qi bo'ylab), ko'ndalang chiziqlar ("dens" = qisqarish), Mg/K ionlari
# ======================================================================
MIC = V(0.0, -80.0, 1.5)
micE = empty("micro", tuple(MIC))
mic_objs = []
fib_m = bpy.data.materials.new("fiber"); fib_m.use_nodes = True
N = fib_m.node_tree.nodes; L = fib_m.node_tree.links; b = N["Principled BSDF"]
b.inputs["Roughness"].default_value = 0.3; b.inputs["Coat Weight"].default_value = 0.8; b.inputs["Coat Roughness"].default_value = 0.1
b.inputs["Subsurface Weight"].default_value = 0.5; b.inputs["Subsurface Scale"].default_value = 0.05
b.inputs["Subsurface Radius"].default_value = (1.0, 0.2, 0.1)
tcf = N.new("ShaderNodeTexCoord"); dens = value_node(fib_m, "dens", 1.0)
spx = N.new("ShaderNodeSeparateXYZ"); L.new(tcf.outputs["Object"], spx.inputs[0])
xx = P.math_n(N, L, "MULTIPLY", spx.outputs["X"], dens)
band = P.math_n(N, L, "SINE", P.math_n(N, L, "MULTIPLY", xx, 38.0))
band = P.math_n(N, L, "MULTIPLY", P.math_n(N, L, "ADD", band, 1.0), 0.5)
nzf = N.new("ShaderNodeTexNoise"); nzf.inputs["Scale"].default_value = 6.0; nzf.inputs["Detail"].default_value = 5; L.new(tcf.outputs["Object"], nzf.inputs["Vector"])
cf = N.new("ShaderNodeMix"); cf.data_type = "RGBA"; cf.inputs[6].default_value = (0.3, 0.015, 0.02, 1); cf.inputs[7].default_value = (0.78, 0.2, 0.16, 1)
L.new(P.math_n(N, L, "ADD", P.math_n(N, L, "MULTIPLY", band, 0.75), P.math_n(N, L, "MULTIPLY", nzf.outputs["Fac"], 0.25)), cf.inputs["Factor"])
L.new(cf.outputs[2], b.inputs["Base Color"])
bpf = N.new("ShaderNodeBump"); bpf.inputs["Strength"].default_value = 0.35; L.new(band, bpf.inputs["Height"]); L.new(bpf.outputs[0], b.inputs["Normal"])
fglow = value_node(fib_m, "glow", 0.0)
b.inputs["Emission Color"].default_value = (1.0, 0.12, 0.06, 1)
L.new(P.math_n(N, L, "MULTIPLY", band, fglow), b.inputs["Emission Strength"])
bundle = empty("bundle", (0, 0, 0), micE)
rf = random.Random(31)
FR_ = 0.11; FL = 22.0
centers = []
for i in range(-6, 7):
    for j in range(-6, 7):
        y = (i + 0.5 * (j % 2)) * 0.245; z = j * 0.212
        if y * y + z * z < 1.05 ** 2: centers.append((y + rf.uniform(-0.01, 0.01), z + rf.uniform(-0.01, 0.01)))
for k, (y, z) in enumerate(centers):
    o = cyl(f"fib{k}", FR_ * rf.uniform(0.92, 1.05), FL, (rf.uniform(-0.6, 0.6), y, z), fib_m, rot=(0, 90, 0), parent=bundle, verts=24)
    noisy(o, 0.012, 0.6)
    mic_objs.append(o)
sheath_m = mat("perimysium", (0.85, 0.7, 0.6), 0.3, alpha=0.18, coat=0.5)
sheath = cyl("sheath", 1.22, FL, (0, 0, 0), sheath_m, rot=(0, 90, 0), parent=bundle, verts=64)
for p in sheath.data.polygons: p.use_smooth = True
mic_objs.append(sheath)
FB0, FB1 = S["fibers"]; IO0, IO1 = S["ions"]
# qisqarish: chiziqlar zichlashadi, bo'shashmoqchi bo'ladi-yu qayta qisiladi; titraydi
for f_, v in ((1, 1.6), (FB0, 1.6), (FB0 + 14, 1.35), (FB0 + 18, 1.75), (FB0 + 28, 1.45), (FB0 + 31, 1.8), (FB1, 1.8),
              (IO0, 1.5), (F_ION + 4, 1.5), (F_ION + 10, 1.85), (IO1, 1.85)):
    val_key(fib_m, "dens", f_, v)
for f_, v in ((1, 0.3), (FB0, 0.6), (FB0 + 14, 0.2), (FB0 + 18, 1.6), (FB0 + 24, 0.6), (FB0 + 31, 1.8), (FB1, 0.8),
              (IO0, 0.2), (F_ION + 4, 0.2), (F_ION + 10, 1.6), (F_ION + 16, 0.7), (IO1, 0.9)):
    val_key(fib_m, "glow", f_, v)
lin(fib_m, "")
rb = random.Random(8)
for f_ in range(FB0, FB1 + 1, 2):
    a = 0.012 if (FB0 + 16 <= f_ <= FB0 + 20 or f_ >= FB0 + 30) else 0.005
    key(bundle, f_, loc=(rb.uniform(-a, a), rb.uniform(-a, a), rb.uniform(-a, a)))
key(bundle, FB1 + 1, loc=(0, 0, 0))
# elektr uchqunlari tola sirtida
for k in range(18):
    y, z = rb.choice(centers); a = rb.uniform(0, 6.28); x0 = rb.uniform(-6.0, 1.0)
    pts = [(x0 + j * 0.06, y + (FR_ + 0.01) * math.cos(a + j * 0.4), z + (FR_ + 0.01) * math.sin(a + j * 0.4)) for j in range(5)]
    s_ = P.tube(f"fspark{k}", pts, 0.004, spark_m, bundle, res=1)
    frames_vis(s_, [f_ for f_ in range(FB0, FB1 + 1) if rb.random() < 0.18]); mic_objs.append(s_)
# ionlar: Mg (yashil) va K (binafsha), "yetishmasligi" da birin-ketin yo'qoladi
mg_m = mat("ion_mg", (0.1, 0.9, 0.3), 0.2, emit=1.6, emit_col=(0.15, 1.0, 0.35), coat=0.8)
k_m = mat("ion_k", (0.55, 0.25, 1.0), 0.2, emit=1.6, emit_col=(0.6, 0.3, 1.0), coat=0.8)
lbl_m = mat("ion_lbl", (1, 1, 1), 0.5, emit=1.5)
ION_C = V(6.0, 0.0, 1.35)                       # to'plam ustida (mahalliy)
ions = []
ri = random.Random(12)
for k in range(16):
    is_mg = k % 2 == 0
    p = ION_C + V(ri.uniform(-1.0, 1.0), ri.uniform(-0.5, 0.5), ri.uniform(-0.1, 0.3))
    io = sphere(f"ion{k}", 0.085 if is_mg else 0.11, tuple(p), mg_m if is_mg else k_m, sub=3, parent=micE)
    lb = text_obj(f"ionL{k}", "Mg" if is_mg else "K", (0, 0, 0), (0, 0, 0), 0.13, lbl_m, parent=io)
    ions.append((io, lb, p))
    for f_ in range(1, END + 1, 12):
        key(io, f_, loc=tuple(p + V(0.06 * math.sin(f_ * 0.07 + k), 0.05 * math.cos(f_ * 0.05 + k * 2), 0.04 * math.sin(f_ * 0.09 + k * 3))))
    interp(io, "LINEAR", "location")
    fp = F_ION + 1 + int(k * 1.1)
    key(io, 1, scale=1.0); key(io, fp, scale=1.0); key(io, fp + 2, scale=1.3); key(io, fp + 5, scale=0.0)
    vis(io, [(IO0, fp + 5)])
for o in mic_objs: vis(o, MICR, recursive=False)
vis(bundle, MICR)

# ======================================================================
# 5) KO'CHA (kunduz): asfalt, trotuar, binolar, daraxtlar — Megan -Y tomonga yuradi/yuguradi
# ======================================================================
str_objs = []
def T_(o): str_objs.append(o); return o
SX = STRT.x
T_(plane("road", (8.0, 90), (SX - 5.5, -10, 0.0), pbr("asphalt", "asphalt_02", 0.25)))
T_(box("sidewalk", (3.0, 90, 0.14), (SX, -10, 0.07), pbr("pave", "concrete_pavement", 0.5)))
T_(box("curb", (0.18, 90, 0.16), (SX - 1.55, -10, 0.08), mat("curb_m", (0.6, 0.6, 0.58), 0.7)))
lane_m = mat("lane", (0.9, 0.9, 0.85), 0.6)
for k in range(12): T_(box(f"lane{k}", (0.12, 2.5, 0.005), (SX - 5.5, 20 - k * 6, 0.003), lane_m))
rbld = random.Random(41)
for k in range(9):
    h = rbld.uniform(7, 16); y = 18 - k * 7.5
    bm_ = pbr(f"bld{k}", "painted_plaster_wall", 0.4, tint=rbld.choice(((0.95, 0.85, 0.7), (0.8, 0.85, 0.95), (0.95, 0.75, 0.65), (0.85, 0.9, 0.8))))
    T_(box(f"bld{k}", (5.0, 7.2, h), (SX + 4.2, y, h / 2), bm_))
    win_m = mat(f"bwin{k}", (0.08, 0.12, 0.18), 0.05, metal=0.3)
    for r_ in range(1, int(h / 3)):
        for c_ in range(3):
            T_(box(f"bw{k}_{r_}_{c_}", (0.06, 1.2, 1.4), (SX + 1.68, y - 2.3 + c_ * 2.3, r_ * 3.0), win_m))
leaf_m = mat("leaf", (0.12, 0.3, 0.06), 0.7, sss=0.2)
bark_m = mat("bark", (0.2, 0.13, 0.08), 0.9)
for k in range(8):
    y = 15 - k * 6.5
    T_(cyl(f"trunk{k}", 0.09, 3.0, (SX - 1.1, y, 1.5), bark_m))
    for j in range(3):
        lf = T_(sphere(f"leaf{k}_{j}", rbld.uniform(0.9, 1.3), (SX - 1.1 + rbld.uniform(-0.4, 0.4), y + rbld.uniform(-0.4, 0.4), 3.3 + j * 0.5), leaf_m, sub=3))
        noisy(lf, 0.35, 0.4)
for o in str_objs: vis(o, STREET)

# ======================================================================
# 6) KAMERALAR (har kadrda harakat: kran, crash zoom, siljish, aylanma, silkinish)
# ======================================================================
def rig(name, target):
    e = empty(name + "_rig"); c = e.constraints.new("COPY_LOCATION"); c.target = target; return e
def rel_cam(name, target, lens, fstop, offsets, track=None, clip=0.003):
    r_ = rig(name, target)
    c = shot_cam(name, (0, 0, 0), track or target, lens, fstop, focus=track or target, clip=clip)
    c.parent = r_
    path_keys(c, offsets)
    return c
def abs_cam(name, pts, tgt_pts, lens, fstop, clip=0.002, parent=None):
    t = empty(name + "_t", (0, 0, 0), parent); path_keys(t, tgt_pts)
    c = shot_cam(name, (0, 0, 0), t, lens, fstop, focus=t, clip=clip)
    if parent: c.parent = parent
    path_keys(c, pts)
    return c
CH = {n: wpos(chestT, mid(n)) for n in S}
HIPW = {n: wpos(hipsE, mid(n)) for n in S}
# 1 ILGAK: tepadan aylanib tushuvchi kran
H0, H1 = S["hook"]; HC = (CH["hook"] + HIPW["hook"]) / 2
c = abs_cam("hook", [(H0, HC + V(-0.25, 0.75, 1.8)), (H0 + 24, HC + V(0.35, 0.45, 1.35)), (H1, HC + V(0.7, 0.05, 1.0))],
            [(H0, HC + V(0, 0.15, 0)), (H1, FACE["hook"] + V(0, -0.15, -0.05))], 18, 4.0)
lens_keys(c, [(H0, 16), (H1, 22)])
# 2 to'satdan: oyoq tomondan, karavot sathida; kramp paytida boldirga crash zoom + silkinish
J0, J1 = S["jolt"]; CJ0 = wpos(calfT, J0); CJ1 = wpos(calfT, J1)
c = abs_cam("jolt", [(J0, CJ0 + V(0.75, -0.75, 0.32)), (F_CRAMP + 2, CJ0 + V(0.65, -0.62, 0.28)), (F_CRAMP + 6, CJ1 + V(0.42, -0.36, 0.18)), (J1, CJ1 + V(0.38, -0.3, 0.16))],
            [(J0, CJ0 + V(-0.1, 0.25, 0.0)), (F_CRAMP + 6, CJ1 + V(0, -0.12, 0)), (J1, CJ1 + V(0, -0.12, 0))], 16, 2.8)
lens_keys(c, [(J0, 16), (F_CRAMP + 2, 18), (F_CRAMP + 6, 30), (J1, 32)]); shake(c, F_CRAMP + 2, J1, 0.015, seed=2)
# 3 og'riq: yuzga yondan yaqin plan, f/2, silkinish
PA0, PA1 = S["pain"]
c = rel_cam("pain", faceT, 30, 2.0, [(PA0, V(0.55, -0.3, 0.32)), (PA1, V(0.36, -0.18, 0.2))])
lens_keys(c, [(PA0, 30), (PA1, 40)]); shake(c, PA0, PA1, 0.008, seed=3, decay=False)
# 4 tosh: makro boldir, yonlama siljish, titrash
ST0, ST1 = S["stone"]
stoneT = empty("stoneT", (0.0, 0.22, -0.02), legE)
c = rel_cam("stone", stoneT, 35, 2.8, [(ST0, V(0.45, -0.28, 0.24)), (ST1, V(0.42, 0.0, 0.2))])
shake(c, ST0, ST1, 0.003, seed=4, decay=False)
# 5 rentgen miya: tepadan push-in
c = rel_cam("xbrain", brainT, 26, 4.0, [(XB0, V(0.42, 0.55, 0.55)), (XB0 + 6, V(0.28, 0.36, 0.38)), (XB1, V(0.2, 0.26, 0.3))])
lens_keys(c, [(XB0, 24), (XB0 + 6, 30), (XB1, 32)]); shake(c, XB0, XB0 + 10, 0.01, seed=5)
# 6 signallar: umurtqadan oyoqqa tushadi (impulslar bilan birga)
CS0 = wpos(chestT, XS0); LS1 = wpos(calfT, XS1); HS = wpos(hipsE, (XS0 + XS1) // 2)
c = abs_cam("xsignal", [(XS0, CS0 + V(0.75, 0.15, 0.55)), ((XS0 + XS1) // 2, HS + V(0.7, -0.05, 0.45)), (XS1, LS1 + V(0.45, -0.12, 0.3))],
            [(XS0, CS0), ((XS0 + XS1) // 2, HS + V(0.05, -0.2, 0)), (XS1, LS1)], 20, 4.0)
# 7 qisqarish: rentgen boldir, crash zoom + silkinish
c = rel_cam("xcontract", calfT, 30, 4.0, [(XC0, V(0.7, -0.4, 0.4)), (XC0 + 5, V(0.45, -0.25, 0.26)), (XC1, V(0.38, -0.2, 0.22))])
lens_keys(c, [(XC0, 22), (XC0 + 5, 32), (XC1, 35)]); shake(c, XC0 + 4, XC1, 0.006, seed=7, decay=False)
# 8 tolalar: to'plam ustidan oqim bo'ylab uchish
M = MIC
c = abs_cam("fibers", [(FB0, M + V(-6.0, -2.0, 0.9)), (FB1, M + V(-4.3, -1.75, 0.7))], [(FB0, M + V(-4.6, 0.0, 0.2)), (FB1, M + V(-3.2, 0.0, 0.15))], 24, 5.6)
shake(c, FB0 + 15, FB1, 0.012, seed=8)
# 9 stakan: makro aylanma push-in (suv kamayadi)
GC = GL + V(0, 0, 0.05)
c = abs_cam("water", [(WA0, GC + V(-0.3, -0.36, 0.14)), (WA1, GC + V(-0.16, -0.27, 0.08))], [(WA0, GC), (WA1, GC + V(0, 0, -0.02))], 34, 4.0)
# 10 ionlar: yonlama siljish
c = abs_cam("ions", [(IO0, M + ION_C + V(-0.8, -1.5, 0.35)), (IO1, M + ION_C + V(0.4, -1.25, 0.3))], [(IO0, M + ION_C + V(-0.6, 0, 0.0)), (IO1, M + ION_C + V(0.6, 0, -0.05))], 24, 5.6)
ion_cam = c
for io, lb, p in ions:
    lb.location = (0, 0, 0.17 if "Mg" in lb.data.body else 0.2)
    t = lb.constraints.new("TRACK_TO"); t.target = ion_cam; t.track_axis = "TRACK_Z"; t.up_axis = "UP_Y"
# 11 yurish: oyoqlar sathida yonlama ergashish, quyosh time-lapse
def walk_y(f): return STRT.y - WALK_V * (f - W0)
c = abs_cam("walk", [(W0, V(SX - 0.95, walk_y(W0) - 0.55, 0.32)), (W1, V(SX - 0.8, walk_y(W1) - 0.1, 0.45))],
            [(W0, V(SX, walk_y(W0), 0.4)), (W1, V(SX, walk_y(W1), 0.55))], 18, 4.0)
# 12 charchash: old tomondan past burchak, orqaga chekinish
c = rel_cam("tired", chestT, 20, 4.0, [(T0, V(-0.35, -1.5, -0.75)), (T1, V(-0.55, -2.1, -0.85))])
shake(c, T0, T1, 0.012, seed=12, decay=False)
# 13 to'xtatish: oyoq tomondan past keng plan, push-in
SP0, SP1 = S["stop"]; BS = BED_SIT
c = abs_cam("stop", [(SP0, BS + V(0.95, -1.85, 0.62)), (SP1, BS + V(0.62, -1.35, 0.62))], [(SP0, BS + V(0.0, -0.2, 0.42)), (SP1, BS + V(0.02, -0.35, 0.38))], 18, 4.0)
# 14 cho'zish: yaqin plan yondan (panja + qo'llar)
SR0, SR1 = S["stretch"]
c = rel_cam("stretch", footE, 30, 2.8, [(SR0, V(0.7, -0.2, 0.3)), (SR1, V(0.55, 0.0, 0.22))])
# 15 cho'zish 2: 3/4 past burchak
S20, S21 = S["stretch2"]
c = abs_cam("stretch2", [(S20, BS + V(0.95, -1.3, 0.45)), (S21, BS + V(0.72, -1.05, 0.5))], [(S20, BS + V(0.05, -0.3, 0.32)), (S21, BS + V(0.08, -0.4, 0.3))], 22, 4.0)
# 16 bo'shashish: rentgen boldir atrofida aylanma
CR = wpos(calfT, (XR0 + XR1) // 2)
c = shot_cam("xrelax", (0, 0, 0), empty("xrelax_t", tuple(CR)), 32, 4.0)
orbit(c, XR0, XR1, CR, 0.5, 0.42, 55, 125, 0.22, 0.16)
# 17 oxiri: tepaga ko'tariladi
E0_, E1_ = S["end"]; HE = (CH["end"] + HIPW["end"]) / 2
c = abs_cam("end", [(E0_, HE + V(0.7, -0.15, 0.7)), (E1_, HE + V(0.45, 0.15, 1.55))], [(E0_, HE), (E1_, HE + V(0, 0.1, 0))], 20, 4.0)
for n, cam in CAMS.items():
    for fc in fcurves(cam):
        for k in fc.keyframe_points:
            if k.interpolation == "BEZIER": k.interpolation = "LINEAR"
    for fc in fcurves(cam.data):
        for k in fc.keyframe_points: k.interpolation = "LINEAR"
for f_, n in SHOTS:
    sc.timeline_markers.new(n, frame=f_).camera = CAMS[n]
sc.camera = CAMS["hook"]

# ======================================================================
# 7) YORUG'LIK VA FON
# ======================================================================
w = bpy.data.worlds.new("world"); sc.world = w; w.use_nodes = True
N = w.node_tree.nodes; L = w.node_tree.links
out = N["World Output"]; N.remove(N["Background"])
env = N.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(PH + "kloofendal_48d_partly_cloudy_puresky.hdr")
mp = N.new("ShaderNodeMapping"); tc = N.new("ShaderNodeTexCoord")
L.new(tc.outputs["Generated"], mp.inputs[0]); L.new(mp.outputs[0], env.inputs[0])
bg_env = N.new("ShaderNodeBackground"); L.new(env.outputs[0], bg_env.inputs[0])
bg_col = N.new("ShaderNodeBackground")
a1 = N.new("ShaderNodeAddShader"); L.new(bg_env.outputs[0], a1.inputs[0]); L.new(bg_col.outputs[0], a1.inputs[1]); L.new(a1.outputs[0], out.inputs["Surface"])
WORLD = {"room": (0.0, (0.004, 0.008, 0.025), 1.0), "xr": (0.0, (0.004, 0.01, 0.028), 1.0), "mic": (0.0, (0.035, 0.003, 0.003), 1.0),
         "street": (1.0, (0, 0, 0), 0.0)}
def world_of(n):
    return "room" if n in ROOMN else "xr" if n in XRN else "mic" if n in MICN else "street"
for f_, n in SHOTS:
    es, col, cs = WORLD[world_of(n)]
    bg_env.inputs[1].default_value = es; bg_env.inputs[1].keyframe_insert("default_value", frame=f_)
    bg_col.inputs[0].default_value = (*col, 1); bg_col.inputs[0].keyframe_insert("default_value", frame=f_)
    bg_col.inputs[1].default_value = cs; bg_col.inputs[1].keyframe_insert("default_value", frame=f_)
interp(w.node_tree, "CONSTANT")
# HDRI + quyosh time-lapse (yurish kadri): soyalar yuguradi
for f_, a in ((1, 150), (W0, 110), (W1, 200), (T0, 160)):
    mp.inputs["Rotation"].default_value = (0, 0, R(a)); mp.inputs["Rotation"].keyframe_insert("default_value", frame=f_)
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sc.collection.objects.link(sun)
sun.data.angle = R(1.5); sun.data.color = (1.0, 0.95, 0.88)
for f_, e in lights_for(STREET, 4.0): sun.data.energy = e; sun.data.keyframe_insert("energy", frame=f_)
interp(sun.data, "CONSTANT")
for f_, (el, az) in ((1, (45, 140)), (W0, (25, 100)), (W1, (35, 210)), (T0, (50, 160))):
    sun.rotation_euler = (R(90 - el), 0, R(az)); sun.keyframe_insert("rotation_euler", frame=f_)
interp(sun, "LINEAR"); 
for fc in fcurves(sun):
    for kp in fc.keyframe_points:
        if kp.co.x != W0: kp.interpolation = "CONSTANT"
# yotoqxona (tun): derazadan oy nuri, tumbochka lampasi (iliq), kuchsiz shift yorug'ligi, yuz/oyoq uchun yumshoq kalit
BT = empty("bedT", tuple(BEDC + V(0.1, 0.0, MT)))
area("moon_key", tuple(WC + V(0.0, 0.6, 0.2)), 1.2, (0.55, 0.7, 1.0), lights_for(ROOM, 40.0), target=BT)
area("bed_lamp", tuple(NS + V(-0.05, 0.0, 0.85)), 0.25, (1.0, 0.62, 0.32), lights_for(ROOM, 22.0), target=BT)
area("ceil_fill", (-0.5, 0.0, 2.5), 2.0, (0.6, 0.7, 1.0), lights_for(ROOM, 3.0), target=empty("cfT", (-0.5, 0, 0)))
area("side_key", tuple(BEDC + V(1.5, -0.6, 1.7)), 0.9, (0.75, 0.82, 1.0), lights_for(ROOM, 18.0), target=BT)
area("glass_back", tuple(GL + V(0.15, 0.3, 0.15)), 0.3, (1.0, 0.75, 0.45), lights_for(rng("water"), 14.0), target=empty("glT", tuple(GL + V(0, 0, 0.05))))
point("glass_key", tuple(GL + V(-0.2, -0.15, 0.25)), 0.05, (0.7, 0.8, 1.0), lights_for(rng("water"), 5.0))
# rentgen
XT = empty("xrT", tuple(BEDC + V(0.1, -0.1, MT)))
area("X_key", tuple(BEDC + V(1.3, -0.4, 2.0)), 1.0, (0.8, 0.9, 1.0), lights_for(XR, 25.0), target=XT)
area("X_rim", tuple(BEDC + V(-0.6, -1.4, 1.6)), 1.0, (0.3, 0.55, 1.0), lights_for(XR, 30.0), target=XT)
area("X_front", tuple(BEDC + V(1.4, 0.8, 1.2)), 0.8, (0.9, 0.95, 1.0), lights_for(XR, 12.0), target=XT)
# mikro dunyo
for i, x in enumerate((-7.0, -4.5, -2.0, 4.5, 6.5, 8.5)):
    point(f"mic_l{i}", tuple(M + V(x, -0.6, 2.4)), 0.4, (1.0, 0.75, 0.65), lights_for(MICR, 90.0))
    point(f"mic_r{i}", tuple(M + V(x + 0.8, 1.6, 0.3)), 0.4, (1.0, 0.45, 0.35), lights_for(MICR, 45.0))

# ======================================================================
# 8) RENDER
# ======================================================================
r = sc.render
r.engine = "CYCLES"; sc.cycles.device = "CPU"
sc.cycles.samples = int(os.environ.get("SAMPLES", 8)); sc.cycles.use_adaptive_sampling = True
sc.cycles.use_denoising = True; sc.cycles.max_bounces = 10; sc.cycles.transparent_max_bounces = 24; sc.cycles.transmission_bounces = 10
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
        for f_ in map(int, fs.split(",")):
            sc.frame_set(f_); r.filepath = f"{OUT}test_{f_:04d}.png"; r.use_overwrite = True; bpy.ops.render.render(write_still=True)
    else:
        a, b = map(int, os.environ.get("RANGE", f"1,{END}").split(","))
        sc.frame_start, sc.frame_end = a, b
        bpy.ops.render.render(animation=True)
