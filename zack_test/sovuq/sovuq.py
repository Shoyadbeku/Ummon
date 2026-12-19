# Sovuq shok refleksi — Zack D. Films uslubida 32.2 s video (772 kadr, 24 fps, 9:16).
# Asos: zack_test/scene3.py + mixchar.py, zack_test/nafas/nafas.py (rentgen ko'krak, tomir ichi, suv osti, yordamchilar),
# og'iz ochilishi: zack_test/tishlar/tishlar.py ("jaw" shape key), egri chiziqlar/miya: zack_test/burish/parts.py
# Assetlar: zack_test/tools/get_sovuq.sh ; kadr rejasi: STORYBOARD.md
# Render: OUT=/tmp/claude-0/frames/ SAMPLES=8 PCT=40 /tmp/claude-0/bvenv/bin/python -I zack_test/sovuq/sovuq.py --render
# Sinov:  FRAMES=30,80,130,300,480 PCT=30 OUT=/tmp/claude-0/test/ ... --render
import bpy, math, sys, os, random, bmesh
HERE = os.path.dirname(os.path.abspath(__file__))
ZT = os.path.dirname(HERE)
sys.path.insert(0, ZT); sys.path.insert(0, os.path.join(ZT, "burish")); sys.path.insert(0, os.path.join(ZT, "qovoq"))
sys.path.insert(0, HERE)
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
P.VIEWPORT_OFF = True
sc = bpy.context.scene
sc.render.fps = 24
END = 772
sc.frame_start, sc.frame_end = 1, END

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

# ---------------- kadrlar (ovoz so'zlariga bog'langan, STORYBOARD.md; kadr = round(t*24)+1) ----------------
SHOTS = [(1, "hook"), (57, "splash"), (103, "plunge"), (151, "gasp"), (210, "xr"), (270, "skin"), (353, "alarm"),
         (406, "heart"), (454, "vessel"), (503, "lungs"), (547, "bigair"), (592, "drone"), (647, "swallow"), (692, "steps")]
S = {}
for i, (f, n) in enumerate(SHOTS):
    S[n] = (f, (SHOTS[i + 1][0] - 1) if i + 1 < len(SHOTS) else END)
def rng(*names): return [S[n] for n in names]
LAKEN = ("hook", "splash", "gasp", "bigair", "drone", "steps")
UWN = ("plunge", "swallow")
XRN = ("xr", "alarm", "heart", "lungs")
SKN = ("skin",)
MICN = ("vessel",)
LAKE = rng(*LAKEN); UWR = rng(*UWN); XR = rng(*XRN); SKR = rng(*SKN); MICR = rng(*MICN)
SPL = 67            # suvga urilish (sachrash)
F_COLD = 310        # "muzdek" — retseptorlar yonadi
F_SENSE = 331       # "sezishi" — impulslar yuguradi
F_ALARM = 369       # "trevoga"
F_FAST = 435        # "tez"
F_SQZ = 476         # "keskin" (torayadi)
F_BIG = 540         # "katta"
F_SWAL = 672        # "suv" (yutadi)
WL = -0.15          # ko'l suv sathi (muz usti z = 0)
HX, HY = 1.1, 1.0   # prorub yarim o'lchamlari
UWP = Vector((0.0, 60.0, 0.0))     # suv osti dunyosi
PD = 3.6                           # suv osti: muz shifti balandligi
SKP = Vector((60.0, 0.0, 0.0))     # teri kesimi (makro)
MIC = Vector((0.0, -60.0, 1.5))    # qon tomiri ichi

# ======================================================================
# 1) MUZLAGAN KO'L: qor bilan qoplangan muz, prorub (to'rtburchak teshik), qorong'i suv, muz bo'laklari, yog'och zinapoya
# ======================================================================
lake_objs = []
def K_(o): lake_objs.append(o); return o
def snow_ice_mat(name):
    """tepasi qor (Poly Haven snow_02), yon tomonlari ko'kimtir yaltiroq muz"""
    m = pbr(name, "snow_02", 0.5, tint=(0.97, 0.99, 1.04))
    N = m.node_tree.nodes; L = m.node_tree.links; out = N["Material Output"]; b = N["Principled BSDF"]
    b.inputs["Subsurface Weight"].default_value = 0.25; b.inputs["Subsurface Scale"].default_value = 0.02
    ice = N.new("ShaderNodeBsdfPrincipled"); ice.inputs["Base Color"].default_value = (0.35, 0.62, 0.72, 1)
    ice.inputs["Roughness"].default_value = 0.08; ice.inputs["Coat Weight"].default_value = 1.0
    ice.inputs["Transmission Weight"].default_value = 0.35
    ice.inputs["Emission Color"].default_value = (0.3, 0.75, 1.0, 1); ice.inputs["Emission Strength"].default_value = 0.08
    geo = N.new("ShaderNodeNewGeometry"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Normal"], sep.inputs[0])
    fac = P.math_n(N, L, "GREATER_THAN", sep.outputs["Z"], 0.6)
    mx = N.new("ShaderNodeMixShader"); L.new(fac, mx.inputs[0]); L.new(ice.outputs[0], mx.inputs[1]); L.new(b.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], out.inputs["Surface"])
    return m
ice_m = snow_ice_mat("snow_ice")
ICE_T = 0.32
ice = K_(box("ice", (320, 320, ICE_T), (0, 0, -ICE_T / 2), ice_m))
cut_ = box("ice_cut", (2 * HX, 2 * HY, ICE_T + 1.0), (0, 0, 0), ice_m)
bo_ = ice.modifiers.new("hole", "BOOLEAN"); bo_.object = cut_; bo_.operation = "DIFFERENCE"; bo_.solver = "EXACT"
bpy.context.view_layer.objects.active = ice; bpy.ops.object.modifier_apply(modifier="hole")
bpy.data.objects.remove(cut_, do_unlink=True)
bv_ = ice.modifiers.new("bv", "BEVEL"); bv_.width = 0.035; bv_.segments = 3; bv_.limit_method = "ANGLE"
# uzoqda yumshoq qor tepaliklari (dron kadri uchun relyef)
snow_m = pbr("snow_lump", "snow_02", 0.5, tint=(0.97, 0.99, 1.04))
rs_ = random.Random(11)
for i in range(14):
    a_ = rs_.uniform(0, 2 * math.pi); d_ = rs_.uniform(7, 26); r_ = rs_.uniform(2.0, 6.0)
    K_(sphere(f"drift{i}", r_, (d_ * math.cos(a_), d_ * math.sin(a_), -r_ * 0.02), snow_m, scale=(1.5, 1.0, 0.07), sub=4))
# suv sathi (prorub ichida): qorong'i, yaltiroq; sachrashda to'lqin (Wave modifikatori)
water_m = bpy.data.materials.new("lake_water"); water_m.use_nodes = True
N = water_m.node_tree.nodes; L = water_m.node_tree.links; b = N["Principled BSDF"]
b.inputs["Base Color"].default_value = (0.004, 0.018, 0.022, 1); b.inputs["Roughness"].default_value = 0.03
b.inputs["IOR"].default_value = 1.33; b.inputs["Specular IOR Level"].default_value = 0.7
nz_ = N.new("ShaderNodeTexNoise"); nz_.inputs["Scale"].default_value = 6.0; nz_.noise_dimensions = "4D"
tcw = N.new("ShaderNodeTexCoord"); L.new(tcw.outputs["Object"], nz_.inputs["Vector"])
ww = value_node(water_m, "w", 0.0); L.new(ww, nz_.inputs["W"])
bpw = N.new("ShaderNodeBump"); bpw.inputs["Strength"].default_value = 0.08; L.new(nz_.outputs["Fac"], bpw.inputs["Height"]); L.new(bpw.outputs[0], b.inputs["Normal"])
val_key(water_m, "w", 1, 0.0); val_key(water_m, "w", END, 8.0)
for fc in mc._fcurves(water_m.node_tree.animation_data.action):
    for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
bpy.ops.mesh.primitive_grid_add(x_subdivisions=120, y_subdivisions=110, size=1.0, location=(0, 0, 0))
wsurf = bpy.context.object; wsurf.name = "lake_water"; wsurf.scale = (2 * HX + 0.1, 2 * HY + 0.1, 1)
bpy.ops.object.transform_apply(scale=True); wsurf.location = (0, 0, WL); wsurf.data.materials.append(water_m)
for p in wsurf.data.polygons: p.use_smooth = True
SPC = Vector((0.0, 0.42, WL))                                       # sachrash markazi
wv = wsurf.modifiers.new("ripple", "WAVE"); wv.use_normal = False; wv.height = 0.05; wv.width = 0.28; wv.narrowness = 1.2
wv.speed = 0.035; wv.time_offset = SPL; wv.start_position_x = SPC.x; wv.start_position_y = SPC.y
wv.use_x = wv.use_y = True; wv.damping_time = 70; wv.falloff_radius = 2.4
K_(wsurf)
# suzib yurgan muz bo'laklari
chunk_ms = [mat("chunk_m", (0.75, 0.88, 0.95), 0.15, coat=1.0, trans=0.25, sss=0.2)]
rc_ = random.Random(5)
chunks = []
for i in range(11):
    side = rc_.choice((1, -1)); x = side * rc_.uniform(0.55, HX - 0.12); y = rc_.uniform(-HY + 0.12, HY - 0.12)
    if abs(x) < 0.5 and y < -0.2: continue
    s = rc_.uniform(0.06, 0.16)
    o = box(f"chunk{i}", (s * rc_.uniform(1, 1.8), s * rc_.uniform(0.8, 1.5), 0.05), (x, y, WL + 0.005), chunk_ms[0],
            rot=(0, 0, rc_.uniform(0, 90)), bevel=0.012)
    for f in range(1, END + 1, 12):
        dz = 0.008 * math.sin(f * 0.21 + i); bump = 0.04 if SPL <= f <= SPL + 30 else 0.0
        key(o, f, loc=(x, y, WL + 0.005 + dz + bump * math.sin((f - SPL) * 0.4)))
    K_(o); chunks.append(o)
# yog'och zinapoya (prorubga tushish): muz ustidagi taxta yo'lak + suvga tushuvchi zinalar + tutqichlar
wood_m = mat("wood", (0.33, 0.2, 0.11), 0.6)
Nw = wood_m.node_tree.nodes; Lw = wood_m.node_tree.links; bw = Nw["Principled BSDF"]
wtx = Nw.new("ShaderNodeTexWave"); wtx.inputs["Scale"].default_value = 3.0; wtx.inputs["Distortion"].default_value = 6.0
wtc = Nw.new("ShaderNodeTexCoord"); Lw.new(wtc.outputs["Object"], wtx.inputs["Vector"])
wcr = Nw.new("ShaderNodeMix"); wcr.data_type = "RGBA"; wcr.inputs[6].default_value = (0.22, 0.12, 0.06, 1); wcr.inputs[7].default_value = (0.42, 0.27, 0.15, 1)
Lw.new(wtx.outputs["Fac"], wcr.inputs["Factor"]); Lw.new(wcr.outputs[2], bw.inputs["Base Color"])
STEP_R, STEP_RUN, NSTEP = 0.16, 0.28, 5
def ramp_z(y):
    if y < -HY: return 0.06
    return max(-0.78, 0.06 - (y + HY) * (STEP_R / STEP_RUN))
for i in range(7):                                                   # muz ustidagi taxta yo'lak (y -3.0 .. -1.0)
    K_(box(f"deck{i}", (0.85, 0.26, 0.04), (0, -HY - 0.15 - i * 0.29, 0.025), wood_m, bevel=0.006))
for i in range(NSTEP):
    yc = -HY + STEP_RUN * (i + 0.5); zt = -STEP_R * (i + 1) + 0.06
    K_(box(f"step{i}", (0.8, STEP_RUN - 0.02, 0.05), (0, yc, zt - 0.025), wood_m, bevel=0.006))
for sx in (1, -1):
    y0, y1 = -HY - 0.05, -HY + STEP_RUN * NSTEP; z0, z1 = 0.06, 0.06 - STEP_R * NSTEP
    L_ = math.hypot(y1 - y0, z1 - z0); ang = math.degrees(math.atan2(z1 - z0, y1 - y0))
    K_(box(f"stringer{sx}", (0.05, L_, 0.18), (sx * 0.43, (y0 + y1) / 2, (z0 + z1) / 2 - 0.06), wood_m, rot=(ang, 0, 0)))
    for k, (yy, zz) in enumerate(((-HY - 0.6, 0.0), (-HY - 0.05, 0.0), (-HY + 0.7, -0.4), (-HY + 1.35, -0.78))):
        K_(cyl(f"post{sx}_{k}", 0.025, 1.0, (sx * 0.45, yy, zz + 0.45), wood_m))
    for (ya, za), (yb, zb) in (((-HY - 0.6, 0.95), (-HY - 0.05, 0.95)), ((-HY - 0.05, 0.95), (-HY + 1.35, 0.17))):
        Lr = math.hypot(yb - ya, zb - za); ar = math.degrees(math.atan2(zb - za, yb - ya))
        K_(box(f"rail{sx}_{ya:.1f}", (0.05, Lr, 0.05), (sx * 0.45, (ya + yb) / 2, (za + zb) / 2), wood_m, rot=(ar, 0, 0), bevel=0.01))
# qizil sochiq tutqichda
towel_m = mat("towel", (0.55, 0.04, 0.05), 0.95, sss=0.05)
tw = K_(box("towel", (0.06, 0.42, 0.5), (0.47, -HY - 0.32, 0.72), towel_m, bevel=0.02))
twm = tw.modifiers.new("wave", "WAVE"); twm.height = 0.01; twm.width = 0.08; twm.speed = 0

# ======================================================================
# 2) MEGAN: sakrash (Forward_Jump, vaqti qayta xaritalangan slow-mo), suv ostida (Floating),
#    suv sathida (Treading_Water), zinadan sekin tushish (Female_Walk)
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
body = next(o for o in mmeshes if o.name.endswith("Body"))
bpy.context.view_layer.update()
# --- og'iz ochilishi (tishlar.py dan): dam holatida "jaw" shape key ---
Wb = body.matrix_world.copy(); Wbi = Wb.inverted()
LIPZ = 1.5584; JAW_PIV = Vector((0.0, -0.045, 1.592)); JAW_DEG = float(os.environ.get("JAW", 11.0))
def sstep(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
bm = bmesh.new(); bm.from_mesh(body.data); bm.verts.ensure_lookup_table()
wpos_ = [Wb @ v.co for v in bm.verts]
weights = []
def _inbox(p): return abs(p.x) < 0.021 and abs(p.z - LIPZ) < 0.012 and p.y < -0.128
box_ids = {v.index for v in bm.verts if _inbox(wpos_[v.index])}
seed_ = min(box_ids, key=lambda i: wpos_[i].z)
lower = {seed_}; stack = [seed_]
while stack:
    vv = bm.verts[stack.pop()]
    for e in vv.link_edges:
        j = e.other_vert(vv).index
        if j in box_ids and j not in lower: lower.add(j); stack.append(j)
for v in bm.verts:
    p = wpos_[v.index]
    if v.index in box_ids: t = 1.0 if v.index in lower else 0.0
    elif abs(p.x) < 0.024 and -0.152 < p.y < -0.08 and 1.53 < p.z < 1.585: t = 1.0 if p.z < LIPZ - 0.0005 else 0.0
    else: t = 1.0 - sstep(LIPZ - 0.012, LIPZ + 0.004, p.z)
    weights.append(t * sstep(-0.02, -0.07, p.y) * sstep(1.455, 1.495, p.z) * (1.0 - sstep(0.06, 0.085, abs(p.x))))
corner = [v.index for v in bm.verts if 0.012 < abs(wpos_[v.index].x) < 0.055 and abs(wpos_[v.index].z - LIPZ) < 0.02 and wpos_[v.index].y < -0.08]
nbr = {i: [e.other_vert(bm.verts[i]).index for e in bm.verts[i].link_edges] for i in corner}
for _ in range(40):
    nw = {i: 0.4 * weights[i] + 0.6 * sum(weights[j] for j in nbr[i]) / max(1, len(nbr[i])) for i in corner}
    for i, x in nw.items(): weights[i] = x
bm.free()
inner_m = mat("mouth_inner", (0.08, 0.012, 0.012), 0.6)
body.data.materials.append(inner_m); _ii = len(body.data.materials) - 1
for pg in body.data.polygons:
    c = Wb @ pg.center; nrm = (Wb.to_3x3() @ pg.normal).normalized()
    if abs(c.x) < 0.026 and abs(c.z - LIPZ) < 0.012 and -0.150 < c.y < -0.09 and nrm.y > -0.6: pg.material_index = _ii
body.shape_key_add(name="Basis", from_mix=False)
JK = body.shape_key_add(name="jaw", from_mix=False); JK.value = 0.0
for i, w_ in enumerate(weights):
    if w_ <= 0: continue
    q = Matrix.Rotation(R(JAW_DEG) * w_, 4, "X")
    JK.data[i].co = Wbi @ (JAW_PIV + (q @ (wpos_[i] - JAW_PIV).to_4d()).to_3d())
def jaw_key(f, v): JK.value = v; JK.keyframe_insert("value", frame=f)
for f, v in ((1, 0.45), (56, 0.6), (57, 0.6), (SPL, 0.9), (102, 0.3),
             (151, 0.2), (154, 1.0), (160, 0.9), (164, 0.3), (168, 1.0), (174, 0.8), (178, 0.25), (183, 1.0), (190, 0.7),
             (195, 0.2), (199, 0.95), (206, 0.5), (209, 0.3), (546, 0.15), (552, 0.4), (558, 1.0), (576, 1.0), (583, 0.35),
             (591, 0.25), (646, 0.2), (647, 0.0), (F_SWAL - 3, 0.0), (F_SWAL + 1, 1.0), (691, 0.9), (692, 0.0)):
    jaw_key(f, v)

def A_(f, inplace=True):
    a = mc.load_action(f, inplace); sc.render.fps = 24; return a
def strip(arm, act, start, repeat=1.0, speed=1.0, src=None):
    s = mc.add_strip(arm, act, start, repeat=repeat, speed=speed, blend=0, hold=True, src=src)
    s.use_auto_blend = False; s.blend_in = 0; s.blend_out = 0
    return s
JUMP = A_("Forward_Jump.fbx", inplace=False)
TRD = A_("Treading_Water.fbx")
FLT = A_("Floating.fbx")
WLK = A_("Female_Walk.fbx")
# 1..104: sakrash — harakat vaqti kalitlar bilan (slow-motion havoda, keyin tez sho'ng'ish)
sj = strip(meg, JUMP, 1, src=(13, 45), speed=0.8 * 32 / 104.0)
sj.extrapolation = "NOTHING"          # inplace harakatlarda Hips X/Z kanallari yo'q: pastki trekdan sakrash siljishi "sizib" chiqmasin
sj.use_animated_time = True
for f, af in ((1, 21.5), (56, 31.0), (57, 31.0), (74, 38.5), (104, 44.0)):
    sj.strip_time = af; sj.keyframe_insert("strip_time", frame=f)
# 103..152: suv ostida qo'l-oyoq siltash
strip(meg, FLT, 103, src=(1, 1 + 50 * 0.7 / 0.8), speed=0.7)
# 151..648: suv sathida
strip(meg, TRD, 151, repeat=(648 - 151) / 90.0, speed=0.8)
# 647..693: suv ostida (suv yutish)
strip(meg, FLT, 647, src=(40, 40 + 47 * 0.6 / 0.8), speed=0.6)
# 692..772: zinadan sekin tushish
WSPD = 0.62
strip(meg, WLK, 692, repeat=(END - 692 + 3) / (35 * 0.8 / WSPD), speed=WSPD)
WALK_V = 1.41 / (35 * 0.8 / WSPD)                                  # m/kadr
# --- root: har kadr uchun joy (dunyolar orasida "sakrash" — oldingi kalit CONSTANT) ---
ZJ = [(1, 0.0), (60, 0.0), (63, -0.05), (68, -0.35), (74, -0.9), (80, -1.5), (90, -2.2), (104, -2.6)]
ZU = [(103, 2.55), (112, 2.0), (124, 1.6), (138, 1.38), (152, 1.25)]
def pw(pts, f):
    if f <= pts[0][0]: return pts[0][1]
    for (a, va), (b_, vb) in zip(pts, pts[1:]):
        if a <= f <= b_: return va + (vb - va) * (f - a) / (b_ - a)
    return pts[-1][1]
TREAD_Z = WL - 1.33
WALK_Y0 = -2.65
def root_at(f):
    if f <= 102: return (0.0, 1.35, pw(ZJ, f)), (0, 0, 0)
    if f <= 150: return tuple(UWP + V(0.0, 0.3, pw(ZU, f))), (8, 0, 0)
    if f <= 646: return (0.0, 0.2, TREAD_Z + 0.025 * math.sin(f * 0.23)), (0, 0, 0)
    if f <= 691: return tuple(UWP + V(0.0, 0.3, 1.55 - 0.004 * (f - 647))), (10, 0, 0)
    y = WALK_Y0 + WALK_V * (f - 692)
    return (0.0, y, ramp_z(y)), (0, 0, 180)
CUTS = {102, 150, 646, 691}
for f in range(1, END + 2):
    loc, rot = root_at(f)
    mroot.location = loc; mroot.rotation_euler = [R(a) for a in rot]
    mroot.keyframe_insert("location", frame=f); mroot.keyframe_insert("rotation_euler", frame=f)
for fc in fcurves(mroot):
    for kp in fc.keyframe_points:
        kp.interpolation = "CONSTANT" if int(round(kp.co.x)) in CUTS else "LINEAR"
# qo'shimcha (COMBINE): titrash, havo yutishda boshni orqaga tashlash
def pose_action(name, keys):
    act = bpy.data.actions.new(name); act.use_fake_user = True
    meg.animation_data.action = act
    if hasattr(meg.animation_data, "action_slot") and act.slots: meg.animation_data.action_slot = act.slots[0]
    for bn, ks in keys.items():
        pb = meg.pose.bones["mixamorig:" + bn]; pb.rotation_mode = "QUATERNION"
        for f, e in ks:
            pb.rotation_quaternion = Euler([R(a) for a in e]).to_quaternion(); pb.keyframe_insert("rotation_quaternion", frame=f)
        pb.rotation_quaternion = (1, 0, 0, 0)
    meg.animation_data.action = None
    return act
BACK = [(1, 0), (151, 0), (153, 0.5), (158, 0.2), (167, 0.6), (172, 0.2), (182, 0.6), (188, 0.2), (198, 0.5), (205, 0.1),
        (546, 0), (552, 0.4), (560, 1.6), (576, 1.6), (586, 0.3), (600, 0)]
rsh = random.Random(4)
SHIV = [(f, rsh.uniform(-1.6, 1.6)) for f in range(151, 646, 2)]
spk = {"Spine2": [(f, (-6 * k, 0, 0)) for f, k in BACK], "Neck": [(f, (-7 * k, 0, 0)) for f, k in BACK]}
# Head: boshni orqaga + titrash (oraliq kalitlar uchun BACK ni chiziqli interpolyatsiya qilamiz)
def back_k(f): return pw(BACK, f)
spk["Head"] = sorted([(f, (-9 * back_k(f), 0, s_)) for f, s_ in SHIV] + [(f, (-9 * k, 0, 0)) for f, k in BACK if f < 151 or f > 646])
gact = pose_action("gasp_add", spk)
tr_ = meg.animation_data.nla_tracks.new(); tr_.name = "gasp_add"
st_ = tr_.strips.new("gasp_add", 1, gact)
if hasattr(st_, "action_slot") and gact.slots: st_.action_slot = gact.slots[0]
st_.blend_type = "COMBINE"; st_.extrapolation = "NOTHING"
for o in mmeshes: vis(o, LAKE + UWR, recursive=False)

headE = child_of_bone("meg_head", meg, "Head")
faceT = empty("faceT", (0.0, 0.075, 0.11), headE)
mouthT = empty("mouthT", (0.0, 0.004, 0.15), headE)
chestE = child_of_bone("meg_chest", meg, "Spine2")      # Spine2 fazosi: X chap, Y tepa, Z old
chestT = empty("chestT", (0.0, -0.04, 0.08), chestE)
hipsE = child_of_bone("meg_hips", meg, "Hips")
def wpos(o, f):
    sc.frame_set(f); bpy.context.view_layer.update(); return o.matrix_world.translation.copy()
FACE = {n: wpos(faceT, (a + b) // 2) for n, (a, b) in S.items()}
CHEST = {n: wpos(chestT, (a + b) // 2) for n, (a, b) in S.items()}
print("FACE", {k: tuple(round(x, 3) for x in v) for k, v in FACE.items()})
# sovuqdan teri biroz oqaradi/ko'karadi, labi ko'karadi
for m in body.data.materials:
    if not m or not m.use_nodes or m is inner_m: continue
    N = m.node_tree.nodes; L = m.node_tree.links
    b = next((n for n in N if n.type == "BSDF_PRINCIPLED"), None)
    if not b: continue
    src_ = b.inputs["Base Color"].links[0].from_socket if b.inputs["Base Color"].links else None
    bl = value_node(m, "blue", 0.0)
    m2 = N.new("ShaderNodeMix"); m2.data_type = "RGBA"; m2.blend_type = "MULTIPLY"; L.new(bl, m2.inputs["Factor"])
    if src_: L.new(src_, m2.inputs[6])
    else: m2.inputs[6].default_value = b.inputs["Base Color"].default_value
    m2.inputs[7].default_value = (0.78, 0.86, 1.0, 1); L.new(m2.outputs[2], b.inputs["Base Color"])
    for f, v in ((1, 0.0), (102, 0.0), (151, 0.55), (700, 0.55), (END, 0.4)): val_key(m, "blue", f, v)

# ---- og'izdan bug' (sovuq havoda nafas) ----
steam_m = bpy.data.materials.new("steam"); steam_m.use_nodes = True
N = steam_m.node_tree.nodes; L = steam_m.node_tree.links; N.remove(N["Principled BSDF"])
pv_ = N.new("ShaderNodeVolumePrincipled"); pv_.inputs["Color"].default_value = (0.95, 0.97, 1.0, 1)
tcs = N.new("ShaderNodeTexCoord"); nzs_ = N.new("ShaderNodeTexNoise"); nzs_.inputs["Scale"].default_value = 3.5; nzs_.inputs["Detail"].default_value = 5
L.new(tcs.outputs["Object"], nzs_.inputs["Vector"])
grad = N.new("ShaderNodeTexGradient"); grad.gradient_type = "SPHERICAL"; L.new(tcs.outputs["Object"], grad.inputs["Vector"])
dens = value_node(steam_m, "dens", 0.0)
dd = P.math_n(N, L, "MULTIPLY", P.math_n(N, L, "MULTIPLY", P.math_n(N, L, "SUBTRACT", nzs_.outputs["Fac"], 0.35, clamp=True), grad.outputs["Fac"]), dens)
L.new(dd, pv_.inputs["Density"]); L.new(pv_.outputs[0], N["Material Output"].inputs["Volume"])
steam_objs = []
def steam(f0, life=30, size=0.16, strength=14.0, fwd=0.35):
    p0 = wpos(mouthT, f0); hd = wpos(headE, f0)
    d = (p0 - hd); d.z = 0; d = d.normalized() if d.length > 1e-4 else V(0, -1, 0)
    m = steam_m.copy(); m.name = f"steam_{f0}"
    o = sphere(f"steam_{f0}", 1.0, tuple(p0), m, sub=3); o.data.materials.clear(); o.data.materials.append(m)
    for f, t in ((f0 - 1, 0.0), (f0, 0.05), (f0 + life // 3, 0.5), (f0 + life, 1.0)):
        key(o, f, loc=tuple(p0 + d * fwd * t + V(0, 0, 0.12 * t)), scale=0.02 + size * (0.25 + t))
    for f, v in ((f0 - 1, 0.0), (f0 + 2, strength), (f0 + life // 2, strength * 0.6), (f0 + life, 0.0)): val_key(m, "dens", f, v)
    end_ = next(b_ for a_, b_ in S.values() if a_ <= f0 <= b_)
    vis(o, [(f0, min(f0 + life, end_))], recursive=False); steam_objs.append(o)
for f0 in (163, 177, 194, 207, 582, 600, 615, 630):
    steam(f0, life=34 if f0 < 580 else 42, size=0.2 if f0 < 580 else 0.3)
for f0 in (8, 30):
    steam(f0, life=28, size=0.12, strength=9.0, fwd=0.2)

# ---- sachrash: tomchilar (ballistik), toj (halqa devor), ko'pik ----
drop_m = P.water_material("splash_drop", tint=(0.9, 0.97, 1.0), rough=0.03)
foam_m = mat("foam", (0.92, 0.96, 1.0), 0.6, sss=0.3)
fN = foam_m.node_tree.nodes; fL = foam_m.node_tree.links
fa = value_node(foam_m, "alpha", 0.0); fnz = fN.new("ShaderNodeTexNoise"); fnz.inputs["Scale"].default_value = 9.0; fnz.inputs["Detail"].default_value = 6
fL.new(P.math_n(fN, fL, "MULTIPLY", P.math_n(fN, fL, "SUBTRACT", fnz.outputs["Fac"], 0.42, clamp=True), P.math_n(fN, fL, "MULTIPLY", fa, 4.0)), fN["Principled BSDF"].inputs["Alpha"])
rd_ = random.Random(77)
splash_objs = []
for i in range(170):
    a = rd_.uniform(0, 2 * math.pi); vh = rd_.uniform(0.4, 2.2); vz = rd_.uniform(1.8, 5.2) * (1.0 if vh < 1.6 else 0.7)
    r_ = rd_.uniform(0.006, 0.03) * (1.6 if rd_.random() < 0.12 else 1.0)
    p0 = SPC + V(0.25 * math.cos(a), 0.25 * math.sin(a), 0.0)
    f0 = SPL + rd_.randint(0, 5)
    o = sphere(f"sdrop{i}", r_, tuple(p0), drop_m, scale=(1, 1, 1.35), sub=2)
    last = f0
    for f in range(f0, f0 + 60, 2):
        t = (f - f0) / 24.0; z = p0.z + vz * t - 4.9 * t * t
        if z < WL - 0.05: break
        key(o, f, loc=(p0.x + vh * math.cos(a) * t, p0.y + vh * math.sin(a) * t, z)); last = f
    interp(o, "LINEAR", "location")
    vis(o, [(f0, last)], recursive=False); splash_objs.append(o)
# toj: ochiq silindr devor (kengayadi, ko'tarilib, qulaydi)
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=1.0, depth=1.0, end_fill_type="NOTHING", location=(0, 0, 0))
crown = bpy.context.object; crown.name = "crown"
for v in crown.data.vertices:
    if v.co.z > 0: v.co.x *= 1.25; v.co.y *= 1.25
    v.co.z += 0.5
    if v.co.z > 0.5: v.co.z *= 1.0 + 0.35 * math.sin(math.atan2(v.co.y, v.co.x) * 7) ** 2
for p in crown.data.polygons: p.use_smooth = True
crown.data.materials.append(drop_m); crown.location = tuple(SPC)
for f, r_, h in ((SPL, 0.18, 0.05), (SPL + 4, 0.42, 0.55), (SPL + 10, 0.62, 0.75), (SPL + 18, 0.78, 0.35), (SPL + 26, 0.85, 0.02)):
    key(crown, f, scale=(r_, r_, h))
vis(crown, [(SPL, SPL + 26)], recursive=False); splash_objs.append(crown)
foam = plane("foam", (1.0, 1.0), tuple(SPC + V(0, 0, 0.012)), foam_m)
for f, s_ in ((SPL, 0.3), (SPL + 12, 1.6), (SPL + 60, 2.0)): key(foam, f, scale=s_)
for f, v in ((SPL - 1, 0.0), (SPL + 2, 1.0), (SPL + 30, 0.7), (S["gasp"][0], 0.35), (S["gasp"][1], 0.15), (S["bigair"][0], 0.0)):
    val_key(foam_m, "alpha", f, v)
vis(foam, [(SPL, S["gasp"][1])], recursive=False); splash_objs.append(foam)
for o in lake_objs: vis(o, LAKE)

# ======================================================================
# 3) RENTGEN: shaffof Megan prorubda; teri retseptorlari, nervlar, orqa miya, miya (trevoga), yurak, o'pkalar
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
for o in mmeshes: vis(o, LAKE + UWR, recursive=False)
val_key(xbody, "glow", 1, 1.2); val_key(xbody, "glow", S["xr"][0], 3.0); val_key(xbody, "glow", S["xr"][0] + 14, 1.3)
# suv sathi va prorub chegarasi (rentgen ko'rinishida chiziqlar)
xw_m = bpy.data.materials.new("xr_water"); xw_m.use_nodes = True
N = xw_m.node_tree.nodes; L = xw_m.node_tree.links; N.remove(N["Principled BSDF"])
tcx = N.new("ShaderNodeTexCoord"); wvx = N.new("ShaderNodeTexWave"); wvx.inputs["Scale"].default_value = 5.0; wvx.wave_type = "RINGS"
L.new(tcx.outputs["Object"], wvx.inputs["Vector"])
emx = N.new("ShaderNodeEmission"); emx.inputs["Color"].default_value = (0.25, 0.7, 1.0, 1)
rr_ = P.math_n(N, L, "POWER", wvx.outputs["Fac"], 8.0)
L.new(P.math_n(N, L, "ADD", P.math_n(N, L, "MULTIPLY", rr_, 0.25), 0.1), emx.inputs["Strength"])
trx = N.new("ShaderNodeBsdfTransparent"); mxx = N.new("ShaderNodeMixShader")
L.new(P.math_n(N, L, "ADD", P.math_n(N, L, "MULTIPLY", rr_, 0.06), 0.04), mxx.inputs[0]); L.new(trx.outputs[0], mxx.inputs[1]); L.new(emx.outputs[0], mxx.inputs[2])
L.new(mxx.outputs[0], N["Material Output"].inputs[0])
xr_objs = [plane("xr_water", (2 * HX, 2 * HY), (0, 0, WL), xw_m)]
edge_m = mat("xr_edge", (0.4, 0.8, 1.0), 0.5, emit=1.2, emit_col=(0.35, 0.8, 1.0))
for nm, sz, p in (("xe1", (2 * HX + 0.04, 0.02, 0.02), (0, HY, 0)), ("xe2", (2 * HX + 0.04, 0.02, 0.02), (0, -HY, 0)),
                  ("xe3", (0.02, 2 * HY, 0.02), (HX, 0, 0)), ("xe4", (0.02, 2 * HY, 0.02), (-HX, 0, 0))):
    xr_objs.append(box(nm, sz, p, edge_m))
for o in xr_objs: vis(o, XR, recursive=False)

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
skm = bone_mat("xr_bone")
skullE = empty("skullE", (0, -0.012, 0.034), headE); skullE.rotation_euler = (R(-90), 0, 0); skullE.scale = (0.8,) * 3
_before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=BK + "49c13194_u.glb")
for o in [o for o in bpy.data.objects if o not in _before]:
    if o.type == "MESH" and o.name.startswith("Text"): bpy.data.objects.remove(o, do_unlink=True)
for o in [o for o in bpy.data.objects if o not in _before]:
    if o.parent is None: o.parent = skullE
    if o.type == "MESH": o.data.materials.clear(); o.data.materials.append(skm)
vis(skullE, XR)
xb_m = brain_mat2("xbrain_m", 0.7)
xbrain, _ = P.build_brain("xbrain", headE, size=0.074)
xbrain.location = (0, 0.11, 0.03); xbrain.rotation_euler = (R(-90), 0, 0)
for o in xbrain.children_recursive:
    if o.type == "MESH": o.data.materials.clear(); o.data.materials.append(xb_m)
vis(xbrain, XR)
stem_m = brain_mat2("stem_m", 0.5)
stem = P.tube("bstem", [(0, 0.085, 0.02), (0, 0.05, 0.0), (0, 0.0, -0.012), (0, -0.05, -0.015)], 0.011, stem_m, headE, taper=[1.0, 0.85, 0.7, 0.6])
vis(stem, XR, recursive=False)
# trevoga: miya qizil chaqnaydi, signal halqalari
AL0, AL1 = S["alarm"]
val_key(xb_m, "glow", 1, 0.7); val_key(xb_m, "red", 1, 0.0); val_key(xb_m, "glow", F_ALARM - 6, 0.9)
for f in range(F_ALARM - 4, S["heart"][1] + 1, 5):
    val_key(xb_m, "glow", f, 6.0); val_key(xb_m, "glow", f + 2, 1.6)
val_key(xb_m, "red", F_ALARM - 5, 0.0); val_key(xb_m, "red", F_ALARM - 4, 1.0)
for fc in mc._fcurves(xb_m.node_tree.animation_data.action):
    for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"
for i in range(3):
    m = mat(f"aring{i}", (1, 0.1, 0.05), 0.5, emit=2.2, emit_col=(1.0, 0.1, 0.04))
    bpy.ops.mesh.primitive_torus_add(major_radius=0.02, minor_radius=0.0016, major_segments=64, minor_segments=8)
    rg = bpy.context.object; rg.name = f"aring{i}"; rg.data.materials.append(m); rg.parent = headE
    rg.location = (0, 0.11, 0.03); rg.rotation_euler = (R(90), 0, 0)
    on = []
    for f0 in range(F_ALARM - 2 + i * 6, AL1 - 6, 18):
        key(rg, f0, scale=0.5); key(rg, f0 + 15, scale=7.0); on += list(range(f0, f0 + 15))
    interp(rg, "LINEAR", "scale")
    frames_vis(rg, [f for f in on if any(a <= f <= b for a, b in XR)])
# ---- ko'krak qafasi (Spine2 fazosi) ----
CZ = 0.068
lung_m = brain_mat2("lung_m", 0.45)
lung_m.node_tree.nodes["Principled BSDF"].inputs["Subsurface Scale"].default_value = 0.01
lungs = []
for sx in (1, -1):
    le = empty(f"lungE{sx}", (sx * 0.062, -0.0, CZ), chestE)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=32, radius=1.0)
    lo = bpy.context.object; lo.name = f"lung{sx}"
    for v in lo.data.vertices:
        x, y, z = v.co.x, v.co.z, v.co.y
        if y > 0: x *= 1 - 0.5 * y; z *= 1 - 0.4 * y
        if y < -0.55: y = -0.55 + (y + 0.55) * 0.25
        y += 0.12 * max(0.0, 1 - x * x - z * z) * (1 if y < 0 else 0)
        if x * sx < -0.35: x = -sx * 0.35 + (x + sx * 0.35) * 0.3
        v.co = Vector((x * 0.062, y * 0.13, z * 0.08))
    for p in lo.data.polygons: p.use_smooth = True
    lo.data.materials.append(lung_m); lo.parent = le
    lungs.append(le); vis(le, XR)
LU0, LU1 = S["lungs"]
SMALL, BIG = (0.8, 0.88, 0.78), (1.3, 1.16, 1.36)
for le in lungs:
    key(le, 1, scale=SMALL); key(le, LU0 + 4, scale=SMALL); key(le, LU0 + 26, scale=(1.08, 1.03, 1.1)); key(le, F_BIG - 2, scale=(1.12, 1.05, 1.14))
    key(le, F_BIG + 4, scale=BIG); key(le, LU1 + 1, scale=BIG)
val_key(lung_m, "glow", 1, 0.45); val_key(lung_m, "red", 1, 0.0)
val_key(lung_m, "glow", LU0 + 4, 0.45); val_key(lung_m, "glow", LU0 + 30, 1.4); val_key(lung_m, "glow", F_BIG + 3, 3.2)
air_m = train_mat("air", col=(0.5, 0.75, 1.0), pcol=(0.4, 0.8, 1.0))
TRA = [(0, 0.2, CZ - 0.005), (0, 0.12, CZ + 0.0), (0, 0.04, CZ + 0.0)]
br_objs = [P.tube("trachea", TRA, 0.008, air_m, chestE)]
rb = random.Random(5)
for sx in (1, -1):
    main = [(0, 0.04, CZ), (sx * 0.025, 0.02, CZ), (sx * 0.048, -0.01, CZ + 0.005)]
    br_objs.append(P.tube(f"bronch{sx}", main, 0.0055, air_m, chestE))
    for k in range(7):
        a = R(rb.uniform(-150, 150)); L_ = rb.uniform(0.04, 0.075)
        p0 = Vector((sx * 0.048, -0.01, CZ + 0.005))
        d = Vector((sx * abs(math.sin(a)) * 0.7, math.cos(a), rb.uniform(-0.5, 0.5))).normalized()
        p1 = p0 + d * L_ * 0.5 + Vector((0, 0, rb.uniform(-0.01, 0.01))); p2 = p0 + d * L_
        br_objs.append(P.tube(f"bron{sx}_{k}", [tuple(p0), tuple(p1), tuple(p2)], 0.0028, air_m, chestE, taper=[1, 0.7, 0.35]))
for o in br_objs: vis(o, XR, recursive=False)
val_key(air_m, "count", 1, 3.0); val_key(air_m, "amp", 1, 0.0); val_key(air_m, "glow", 1, 0.5); val_key(air_m, "phase", 1, 0.0)
val_key(air_m, "amp", LU0, 0.0); val_key(air_m, "amp", LU0 + 4, 30.0); val_key(air_m, "amp", LU1, 40.0)
val_key(air_m, "phase", LU0, 0.0); val_key(air_m, "phase", LU1 + 1, 9.0)
for fc in mc._fcurves(air_m.node_tree.animation_data.action):
    for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
rib_objs = []
for i in range(9):
    y = 0.15 - i * 0.03; ax_ = 0.07 + 0.085 * min(1.0, (i + 1) / 4); az = 0.112
    th1 = math.pi - (0.3 if i < 7 else 0.95 + 0.2 * (i - 7))
    for sx in (1, -1):
        pts = []
        for k in range(10):
            th = 0.2 + (th1 - 0.2) * k / 9
            pts.append((sx * ax_ * math.sin(th) * (1 - 0.12 * math.sin(th) ** 8), y - 0.08 * (th / math.pi) ** 1.6, CZ - az * math.cos(th) - 0.015))
        rib_objs.append(P.tube(f"rib{i}_{sx}", pts, 0.0036, skm, chestE))
rib_objs.append(P.tube("spine", [(0, 0.24, -0.03), (0, 0.1, -0.035), (0, -0.05, -0.03), (0, -0.2, -0.02)], 0.011, skm, chestE))
rib_objs.append(box("sternum", (0.022, 0.15, 0.01), (0, 0.06, CZ + 0.093), skm, rot=(-12, 0, 0), parent=chestE))
for o in rib_objs: vis(o, XR, recursive=False)
# ---- yurak (yurak shaklida), aorta, kovak vena; juda tez uradi ----
heart_m = mat("heart", (0.55, 0.04, 0.05), 0.35, emit=1.5, emit_col=(1.0, 0.1, 0.08), sss=0.3)
hN = heart_m.node_tree.nodes; hL = heart_m.node_tree.links
hg = value_node(heart_m, "glow", 1.5); hL.new(hg, hN["Principled BSDF"].inputs["Emission Strength"])
heartE = empty("heartE", (0.02, -0.055, CZ + 0.035), chestE); heartE.rotation_euler = (R(-15), 0, R(-28))
bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=32, radius=1.0)
hm = bpy.context.object; hm.name = "heart"
for v in hm.data.vertices:
    x, y, z = v.co.x, v.co.z, v.co.y                   # y = tepa
    f_ = 1.0 + 0.55 * y if y < 0 else 1.0               # pastda uchli (apex)
    x *= f_; z *= f_
    if y > 0.2: x *= 1 + 0.25 * (y - 0.2); y += 0.18 * abs(math.sin(x * 2.2)) * (y - 0.2)   # tepada ikki bo'lak
    v.co = Vector((x * 0.04, y * 0.05, z * 0.034))
for p in hm.data.polygons: p.use_smooth = True
hm.data.materials.append(heart_m); hm.parent = heartE
aorta_m = mat("aorta", (0.6, 0.03, 0.04), 0.3, emit=1.2, emit_col=(1.0, 0.1, 0.06), sss=0.2)
vena_m = mat("vena", (0.06, 0.1, 0.5), 0.3, emit=1.0, emit_col=(0.2, 0.35, 1.0), sss=0.2)
hv = [P.tube("aorta", [(0.0, 0.04, 0.0), (0.0, 0.085, 0.0), (-0.025, 0.105, -0.01), (-0.04, 0.085, -0.03), (-0.04, 0.0, -0.035)], 0.009, aorta_m, heartE),
      P.tube("pulm", [(0.01, 0.035, 0.012), (0.02, 0.07, 0.015), (0.045, 0.08, 0.0)], 0.007, aorta_m, heartE),
      P.tube("vcava", [(0.03, 0.03, -0.01), (0.035, 0.09, -0.015), (0.035, 0.15, -0.02)], 0.008, vena_m, heartE)]
vis(heartE, XR)
f = 1
while f < END:
    per = 5 if S["heart"][0] - 6 <= f <= S["bigair"][1] else 9
    key(heartE, f, scale=1.0); key(heartE, f + 2, scale=1.16)
    val_key(heart_m, "glow", f, 1.2); val_key(heart_m, "glow", f + 2, 5.0 if per == 5 else 2.5)
    f += per
BEATS = [f for f in range(S["heart"][0], S["heart"][1], 5)]
# ---- teri retseptorlari (ko'krak/qorin terisida) va ulardan orqa miyaga nervlar; orqa miya bo'ylab miyaga impulslar ----
XM = (S["xr"][0] + S["heart"][1]) // 2
sc.frame_set(XM); bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
CI = chestE.matrix_world.inverted()
cand = []
for o in mmeshes:
    nm_ = o.name.lower()
    if any(k in nm_ for k in ("eye", "hair", "lash", "sneaker", "brow")): continue
    oe = o.evaluated_get(dg); me = oe.to_mesh()
    for v in list(me.vertices)[::7]:
        p = CI @ (o.matrix_world @ v.co)
        if -0.34 < p.y < 0.17 and p.z > 0.06 and abs(p.x) < 0.15: cand.append(p.copy())
    oe.to_mesh_clear()
rr2 = random.Random(9); rr2.shuffle(cand)
rec_m = mat("receptor", (0.3, 0.7, 1.0), 0.3, emit=1.0, emit_col=(0.3, 0.75, 1.0))
rN = rec_m.node_tree.nodes; rg_ = value_node(rec_m, "glow", 0.0); rec_m.node_tree.links.new(rg_, rN["Principled BSDF"].inputs["Emission Strength"])
nerve_ms = []; rec_objs = []
headL = CI @ wpos(headE, XM)
CORD = [(0, -0.3, -0.045), (0, -0.12, -0.05), (0, 0.05, -0.045), (0, 0.2, -0.035), tuple(headL + V(0, 0.02, -0.01))]
cord_m = train_mat("cord", col=(0.95, 0.8, 0.45), pcol=(0.5, 0.85, 1.0))
cord = P.tube("cord", CORD, 0.0055, cord_m, chestE); rec_objs.append(cord)
used = []
for p in cand:
    if len(used) >= 22: break
    if any((p - q).length < 0.045 for q in used): continue
    used.append(p)
for i, p in enumerate(used):
    s_ = sphere(f"rec{i}", 0.0055, tuple(p), rec_m, sub=2, parent=chestE); rec_objs.append(s_)
    sp = Vector((0, p.y * 0.9 + 0.02, -0.045)); mid_ = (p + sp) * 0.5 + V(0, 0.015, 0.03)
    m = train_mat(f"nerve{i}", col=(0.9, 0.75, 0.4), pcol=(0.4, 0.8, 1.0)); nerve_ms.append(m)
    rec_objs.append(P.tube(f"nerve{i}", [tuple(p), tuple(mid_), tuple(sp)], 0.0016, m, chestE))
for o in rec_objs: vis(o, rng("xr", "alarm"), recursive=False)
X0_, X1_ = S["xr"]
for f, v in ((1, 0.3), (X0_, 0.3), (X0_ + 20, 4.0), (X0_ + 24, 1.5), (AL0, 2.0), (AL0 + 3, 6.0), (S["heart"][0], 1.0)): val_key(rec_m, "glow", f, v)
for m in nerve_ms + [cord_m]:
    val_key(m, "count", 1, 2.0 if m is not cord_m else 5.0); val_key(m, "amp", 1, 0.0); val_key(m, "glow", 1, 0.35); val_key(m, "phase", 1, 0.0)
    val_key(m, "amp", AL0 - 2, 0.0); val_key(m, "amp", AL0, 22.0 if m is not cord_m else 30.0)
    val_key(m, "phase", AL0, 0.0); val_key(m, "phase", AL1 + 1, (AL1 + 1 - AL0) / (7.0 if m is not cord_m else 4.0))
    for fc in mc._fcurves(m.node_tree.animation_data.action):
        if "phase" in fc.data_path:
            for kp in fc.keyframe_points: kp.interpolation = "LINEAR"

# ======================================================================
# 4) TERI KESIMI (makro, SKP): muzdek suv, epidermis, derma, yog'; harorat retseptorlari (nerv uchlari) va nerv tolalari
#    kesim yuzasi y = -0.15 (kamera -Y tomonda); tuzilmalar shu yuzada yarim bo'rtib turadi
# ======================================================================
sk_objs = []
def S_(o): sk_objs.append(o); return o
def layer_mat(name, c0, c1, scale, kind="noise", sss=0.3, bump=0.3):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; b = N["Principled BSDF"]
    b.inputs["Subsurface Weight"].default_value = sss; b.inputs["Subsurface Scale"].default_value = 0.02; b.inputs["Roughness"].default_value = 0.45
    b.inputs["Coat Weight"].default_value = 0.3
    tc = N.new("ShaderNodeTexCoord")
    if kind == "wave":
        t = N.new("ShaderNodeTexWave"); t.inputs["Scale"].default_value = scale; t.inputs["Distortion"].default_value = 9.0; t.inputs["Detail"].default_value = 4
        fac = t.outputs["Fac"]
    elif kind == "vor":
        t = N.new("ShaderNodeTexVoronoi"); t.inputs["Scale"].default_value = scale; fac = t.outputs["Distance"]
    else:
        t = N.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = scale; t.inputs["Detail"].default_value = 6; fac = t.outputs["Fac"]
    L.new(tc.outputs["Object"], t.inputs["Vector"])
    cr = N.new("ShaderNodeMix"); cr.data_type = "RGBA"; cr.inputs[6].default_value = (*c0, 1); cr.inputs[7].default_value = (*c1, 1)
    L.new(fac, cr.inputs["Factor"]); L.new(cr.outputs[2], b.inputs["Base Color"])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; L.new(fac, bp.inputs["Height"]); L.new(bp.outputs[0], b.inputs["Normal"])
    return m
SKX = 0.95; SKY0, SKY1 = -0.15, 0.7
def skbox(name, z0, z1, m):
    return S_(box(name, (2 * SKX, SKY1 - SKY0, z1 - z0), tuple(SKP + V(0, (SKY0 + SKY1) / 2, (z0 + z1) / 2)), m))
epi_m = layer_mat("epi", (0.86, 0.6, 0.5), (0.72, 0.45, 0.38), 40.0, sss=0.4, bump=0.4)
derm_m = layer_mat("derm", (0.82, 0.45, 0.45), (0.95, 0.62, 0.58), 12.0, kind="wave", bump=0.2)
fat_m = layer_mat("fat", (0.98, 0.84, 0.42), (0.85, 0.62, 0.22), 9.0, kind="vor", sss=0.5, bump=0.6)
skbox("sk_fat", -0.8, -0.4, fat_m); skbox("sk_derm", -0.4, -0.06, derm_m)
epi = skbox("sk_epi", -0.06, 0.0, epi_m)
# epidermis ustini to'lqinli qilish (teri chiziqlari)
sub_ = epi.modifiers.new("sub", "SUBSURF"); sub_.subdivision_type = "SIMPLE"; sub_.levels = sub_.render_levels = 5
dsp = epi.modifiers.new("disp", "DISPLACE"); dtx = bpy.data.textures.new("skin_dtx", "CLOUDS"); dtx.noise_scale = 0.08
dsp.texture = dtx; dsp.strength = 0.012; dsp.direction = "Z"
# muzdek suv (ustida): faqat hajm, ichida muz kristallari va pufakchalar
cw_m = bpy.data.materials.new("cold_water"); cw_m.use_nodes = True
N = cw_m.node_tree.nodes; L = cw_m.node_tree.links; N.remove(N["Principled BSDF"])
pvw = N.new("ShaderNodeVolumePrincipled"); pvw.inputs["Color"].default_value = (0.35, 0.7, 0.95, 1); pvw.inputs["Density"].default_value = 1.2
pvw.inputs["Absorption Color"].default_value = (0.2, 0.55, 0.85, 1); L.new(pvw.outputs[0], N["Material Output"].inputs["Volume"])
S_(box("sk_water", (2 * SKX, SKY1 - SKY0, 0.5), tuple(SKP + V(0, (SKY0 + SKY1) / 2, 0.25 + 0.004)), cw_m))
cry_m = mat("ice_cry", (0.85, 0.95, 1.0), 0.05, coat=1.0, trans=0.6, emit=0.4, emit_col=(0.6, 0.9, 1.0))
rk_ = random.Random(14)
for i in range(26):
    p = SKP + V(rk_.uniform(-SKX + 0.05, SKX - 0.05), rk_.uniform(-0.12, 0.3), rk_.uniform(0.06, 0.42))
    o = S_(box(f"cry{i}", (rk_.uniform(0.015, 0.04),) * 2 + (0.006,), tuple(p), cry_m, rot=(rk_.uniform(0, 90), rk_.uniform(0, 90), rk_.uniform(0, 90))))
    for f in (S["skin"][0], S["skin"][1] + 1):
        key(o, f, loc=tuple(p + V(0.04 * (f - S["skin"][0]) / 80, 0, -0.03 * (f - S["skin"][0]) / 80)),
            rot=(rk_.uniform(0, 360), rk_.uniform(0, 360), rk_.uniform(0, 360)))
    interp(o, "LINEAR")
# qirov: teri ustida olti qirrali muz parchalari o'sadi
frost_objs = []
for i in range(60):
    p = SKP + V(rk_.uniform(-SKX + 0.03, SKX - 0.03), rk_.uniform(-0.14, 0.4), 0.004)
    bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=rk_.uniform(0.01, 0.028), depth=0.002, location=tuple(p))
    o = bpy.context.object; o.name = f"frost{i}"; o.data.materials.append(cry_m); S_(o)
    f0 = F_COLD - 14 + rk_.randint(0, 24)
    key(o, 1, scale=0.0); key(o, f0, scale=0.0); key(o, f0 + 10, scale=1.0)
# retseptorlar (nerv uchlari: yonadigan "piyozcha") va nerv tolalari -> pastdagi nerv tutami (o'ngga chiqib ketadi)
srec_m = bpy.data.materials.new("sk_rec"); srec_m.use_nodes = True
N = srec_m.node_tree.nodes; L = srec_m.node_tree.links; b = N["Principled BSDF"]
b.inputs["Base Color"].default_value = (0.2, 0.45, 0.95, 1); b.inputs["Subsurface Weight"].default_value = 0.4
b.inputs["Emission Color"].default_value = (0.05, 0.4, 1.0, 1); b.inputs["Coat Weight"].default_value = 0.8
sgl = value_node(srec_m, "glow", 0.3); L.new(sgl, b.inputs["Emission Strength"])
for f, v in ((1, 0.2), (F_COLD - 3, 0.2), (F_COLD, 3.5), (F_COLD + 3, 1.2), (F_COLD + 6, 3.0), (F_COLD + 9, 1.4)):
    val_key(srec_m, "glow", f, v)
for f in range(F_COLD + 12, S["skin"][1], 6): val_key(srec_m, "glow", f, 2.6); val_key(srec_m, "glow", f + 3, 1.1)
TRZ = -0.55
trunk_m = train_mat("trunk", col=(0.95, 0.82, 0.45), pcol=(0.4, 0.85, 1.0))
S_(P.tube("trunk", [tuple(SKP + V(-SKX - 0.05, SKY0, TRZ)), tuple(SKP + V(0, SKY0, TRZ - 0.02)), tuple(SKP + V(SKX + 0.05, SKY0, TRZ + 0.03))], 0.03, trunk_m))
fib_ms = []
RX = [-0.7, -0.38, -0.05, 0.27, 0.6]
for i, x in enumerate(RX):
    top = SKP + V(x, SKY0, -0.085)
    S_(sphere(f"skrec{i}", 0.028, tuple(top), srec_m, scale=(1, 1, 1.25), sub=3))
    for k in range(5):                                         # mayda "ildizchalar" (erkin nerv uchlari)
        a = R(-70 + 35 * k)
        S_(P.tube(f"skrt{i}_{k}", [tuple(top), tuple(top + V(0.045 * math.sin(a), 0, 0.03 + 0.012 * math.cos(a)))], 0.004, srec_m, taper=[1, 0.4]))
    m = train_mat(f"fib{i}", col=(0.95, 0.82, 0.45), pcol=(0.4, 0.85, 1.0)); fib_ms.append(m)
    xt = x * 0.6 + 0.12
    S_(P.tube(f"fib{i}", [tuple(top + V(0, 0, -0.02)), tuple(SKP + V(x + 0.05, SKY0, -0.24)), tuple(SKP + V(x * 0.8 + 0.04, SKY0, -0.42)),
                          tuple(SKP + V(xt, SKY0, TRZ + 0.02))], 0.011, m))
for m in fib_ms + [trunk_m]:
    val_key(m, "count", 1, 2.0 if m is not trunk_m else 4.0); val_key(m, "amp", 1, 0.0); val_key(m, "glow", 1, 0.3); val_key(m, "phase", 1, 0.0)
    val_key(m, "amp", F_SENSE - 3, 0.0); val_key(m, "amp", F_SENSE, 22.0)
    val_key(m, "phase", F_SENSE - 3, 0.0); val_key(m, "phase", S["skin"][1] + 1, (S["skin"][1] + 4 - F_SENSE) / 10.0)
    for fc in mc._fcurves(m.node_tree.animation_data.action):
        if "phase" in fc.data_path:
            for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
# qon tomirlari (dermada qizil/ko'k), soch xaltasi
art_m = mat("sk_art", (0.7, 0.04, 0.05), 0.3, coat=0.6, sss=0.3, emit=0.3, emit_col=(1, 0.1, 0.05))
ven_m = mat("sk_ven", (0.12, 0.14, 0.5), 0.3, coat=0.6, sss=0.3)
for i, (m, z) in enumerate(((art_m, -0.3), (ven_m, -0.34))):
    pts = [tuple(SKP + V(-SKX - 0.05 + k * 0.4, SKY0 - 0.005, z + 0.04 * math.sin(k * 1.7 + i))) for k in range(6)]
    S_(P.tube(f"skves{i}", pts, 0.022, m))
    for k in range(5):
        xk = -0.8 + k * 0.4 + 0.1 * i
        S_(P.tube(f"skcap{i}_{k}", [tuple(SKP + V(xk, SKY0 - 0.004, z)), tuple(SKP + V(xk + 0.06, SKY0 - 0.004, -0.15)), tuple(SKP + V(xk + 0.02, SKY0 - 0.004, -0.075))], 0.007, m, taper=[1, 0.7, 0.4]))
hair_m = mat("sk_hair", (0.05, 0.03, 0.02), 0.35, coat=0.5)
fol_m = mat("sk_fol", (0.75, 0.5, 0.42), 0.5, sss=0.4)
S_(P.tube("sk_hair", [tuple(SKP + V(0.45, SKY0, -0.42)), tuple(SKP + V(0.47, SKY0, -0.05)), tuple(SKP + V(0.52, SKY0, 0.18)), tuple(SKP + V(0.62, SKY0, 0.38))], 0.012, hair_m))
S_(sphere("sk_bulb", 0.045, tuple(SKP + V(0.45, SKY0, -0.42)), fol_m, scale=(1, 1, 1.4)))
S_(P.tube("sk_folsheath", [tuple(SKP + V(0.45, SKY0, -0.4)), tuple(SKP + V(0.47, SKY0, -0.05))], 0.026, fol_m))
for o in sk_objs: vis(o, SKR)

# ======================================================================
# 5) QON TOMIRI ICHI (nafas.py dan): eritrotsitlar oqadi, "keskin" da devorlar siqiladi
# ======================================================================
RV = 1.0
M0 = S["vessel"][0]
VC, VB = 0.05, 0.065
def carrier_x(f): return VC * (f - M0)
vesE = empty("vessel", tuple(MIC))
bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=RV, depth=70, location=(0, 0, 0), rotation=(0, R(90), 0), end_fill_type="NOTHING")
ves = bpy.context.object; ves.name = "vessel_wall"; bpy.ops.object.transform_apply(rotation=True)
bm = bmesh.new(); bm.from_mesh(ves.data); bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if abs(e.verts[0].co.x - e.verts[1].co.x) > 1], cuts=140)
bm.to_mesh(ves.data); bm.free()
for p in ves.data.polygons: p.use_smooth = True
ves.location = (17.5, 0, 0); ves.parent = vesE
vw_m = bpy.data.materials.new("vessel_m"); vw_m.use_nodes = True
N = vw_m.node_tree.nodes; L = vw_m.node_tree.links; b = N["Principled BSDF"]
b.inputs["Roughness"].default_value = 0.25; b.inputs["Coat Weight"].default_value = 0.8; b.inputs["Coat Roughness"].default_value = 0.1
b.inputs["Subsurface Weight"].default_value = 0.6; b.inputs["Subsurface Scale"].default_value = 0.1
tc = N.new("ShaderNodeTexCoord"); vo = N.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 3.0
mpv = N.new("ShaderNodeMapping"); mpv.inputs["Scale"].default_value = (0.35, 1.0, 1.0); L.new(tc.outputs["Object"], mpv.inputs[0]); L.new(mpv.outputs[0], vo.inputs["Vector"])
nzv = N.new("ShaderNodeTexNoise"); nzv.inputs["Scale"].default_value = 2.5; nzv.inputs["Detail"].default_value = 6; L.new(tc.outputs["Object"], nzv.inputs["Vector"])
cr = N.new("ShaderNodeMix"); cr.data_type = "RGBA"; cr.inputs[6].default_value = (0.32, 0.02, 0.03, 1); cr.inputs[7].default_value = (0.75, 0.12, 0.1, 1)
L.new(nzv.outputs["Fac"], cr.inputs["Factor"]); L.new(cr.outputs[2], b.inputs["Base Color"])
bmp = N.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = 0.4; L.new(vo.outputs["Distance"], bmp.inputs["Height"]); L.new(bmp.outputs[0], b.inputs["Normal"])
b.inputs["Emission Color"].default_value = (1.0, 0.15, 0.1, 1)
vw_glow = value_node(vw_m, "glow", 0.0); L.new(P.math_n(N, L, "MULTIPLY", nzv.outputs["Fac"], vw_glow), b.inputs["Emission Strength"])
ves.data.materials.append(vw_m)
squeeze = empty("squeeze", (0, 0, 0), vesE)
VS0, VS1 = S["vessel"]
SQ = [(1, 1.0), (F_SQZ - 2, 1.0), (F_SQZ + 3, 0.52), (F_SQZ + 7, 0.6), (F_SQZ + 11, 0.5), (VS1 + 1, 0.47)]
for f, s_ in SQ:
    key(ves, f, scale=(1, s_, s_)); key(squeeze, f, scale=(1, s_, s_))
val_key(vw_m, "glow", 1, 0.0); val_key(vw_m, "glow", F_SQZ - 1, 0.0); val_key(vw_m, "glow", F_SQZ + 2, 2.2); val_key(vw_m, "glow", F_SQZ + 10, 0.6)
bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=32, radius=1.0)
rbc0 = bpy.context.object; rbc0.name = "rbc_proto"
for v in rbc0.data.vertices:
    r = min(1.0, math.hypot(v.co.x, v.co.y)); sgn = 1 if v.co.z >= 0 else -1
    h = 0.5 * math.sqrt(max(0.0, 1 - r * r)) * (0.24 + 2.0 * r * r - 1.12 * r ** 4)
    v.co = Vector((v.co.x * 0.18, v.co.y * 0.18, sgn * max(0.012, h) * 0.18))
for p in rbc0.data.polygons: p.use_smooth = True
rbc_m = mat("rbc_m", (0.62, 0.03, 0.03), 0.3, sss=0.5, coat=0.4)
rbc_m.node_tree.nodes["Principled BSDF"].inputs["Subsurface Scale"].default_value = 0.03
rbc_m.node_tree.nodes["Principled BSDF"].inputs["Subsurface Radius"].default_value = (1.0, 0.2, 0.1)
rbc0.data.materials.append(rbc_m); rbc0.modifiers.new("s", "SUBSURF").levels = 1; rbc0.hide_render = True
def inst(proto, name):
    o = bpy.data.objects.new(name, proto.data); sc.collection.objects.link(o)
    for md in proto.modifiers:
        n_ = o.modifiers.new(md.name, md.type)
        if md.type == "SUBSURF": n_.levels = md.levels; n_.render_levels = md.render_levels
    return o
rr = random.Random(21)
def flow_keys(o, x0, y, z, spin):
    for f in (1, END):
        o.location = (x0 + VB * (f - M0), y, z); o.keyframe_insert("location", frame=f)
    o.rotation_euler = spin[0]; o.keyframe_insert("rotation_euler", frame=1)
    o.rotation_euler = spin[1]; o.keyframe_insert("rotation_euler", frame=END)
    interp(o, "LINEAR")
mic_objs = []
for i in range(int(os.environ.get("NRBC", 170))):
    o = inst(rbc0, f"rbc{i}"); o.parent = squeeze; mic_objs.append(o)
    a = rr.uniform(0, 2 * math.pi); r_ = 0.75 * math.sqrt(rr.random())
    e0 = Euler((rr.uniform(0, 6.3), rr.uniform(0, 6.3), rr.uniform(0, 6.3)))
    e1 = Euler((e0.x + rr.uniform(-6, 6), e0.y + rr.uniform(-6, 6), e0.z + rr.uniform(-3, 3)))
    flow_keys(o, rr.uniform(-3, 9) - VB * 0 + (VC - VB) * 0, r_ * math.cos(a), r_ * math.sin(a), (e0, e1))
carr = empty("carrier", (0, 0, 0), vesE)
for f in (1, END):
    carr.location = (carrier_x(f), 0, 0); carr.keyframe_insert("location", frame=f)
interp(carr, "LINEAR")
dust_m = mat("plasma_dust", (0.9, 0.6, 0.4), 0.5, emit=0.8, emit_col=(1.0, 0.55, 0.35))
for i in range(110):
    a = rr.uniform(0, 2 * math.pi); r_ = 0.85 * math.sqrt(rr.random())
    d_ = sphere(f"pdust{i}", rr.uniform(0.004, 0.012), (0, 0, 0), dust_m, sub=1, parent=squeeze); mic_objs.append(d_)
    flow_keys(d_, rr.uniform(-3, 9), r_ * math.cos(a), r_ * math.sin(a), (Euler(), Euler()))
vis(vesE, MICR)

# ======================================================================
# 6) SUV OSTI (UWP): qum/tosh tub, muz shifti (o'rtada prorub: yorug' to'lqinli sirt), ko'kish suv hajmi, nur ustuni, pufakchalar
# ======================================================================
uw_objs = []
def U_(o): uw_objs.append(o); return o
bed_m = layer_mat("lakebed", (0.05, 0.06, 0.045), (0.12, 0.11, 0.08), 3.0, sss=0.0, bump=0.5)
U_(plane("lakebed", (40, 40), tuple(UWP), bed_m))
rock_m = layer_mat("rock", (0.06, 0.07, 0.07), (0.15, 0.15, 0.14), 6.0, sss=0.0, bump=0.8)
ru_ = random.Random(8)
for i in range(30):
    x, y = ru_.uniform(-6, 6), ru_.uniform(-6, 6)
    if math.hypot(x, y) < 1.0: continue
    s_ = ru_.uniform(0.1, 0.5)
    U_(sphere(f"rock{i}", 1.0, tuple(UWP + V(x, y, 0)), rock_m, scale=(s_ * ru_.uniform(0.8, 1.6), s_, s_ * 0.6), sub=2))
uice_m = bpy.data.materials.new("under_ice"); uice_m.use_nodes = True
N = uice_m.node_tree.nodes; L = uice_m.node_tree.links; b = N["Principled BSDF"]
b.inputs["Base Color"].default_value = (0.5, 0.72, 0.82, 1); b.inputs["Roughness"].default_value = 0.25
tci = N.new("ShaderNodeTexCoord"); vci = N.new("ShaderNodeTexVoronoi"); vci.feature = "DISTANCE_TO_EDGE"; vci.inputs["Scale"].default_value = 0.7
L.new(tci.outputs["Object"], vci.inputs["Vector"])
crk = P.math_n(N, L, "POWER", P.math_n(N, L, "SUBTRACT", 1.0, P.math_n(N, L, "MULTIPLY", vci.outputs["Distance"], 60.0), clamp=True), 2.0)
b.inputs["Emission Color"].default_value = (0.4, 0.85, 1.0, 1)
L.new(P.math_n(N, L, "ADD", P.math_n(N, L, "MULTIPLY", crk, 0.35), 0.12), b.inputs["Emission Strength"])
for nm, x0, x1, y0, y1 in (("uice_N", -20, 20, HY, 20), ("uice_S", -20, 20, -20, -HY), ("uice_W", -20, -HX, -HY, HY), ("uice_E", HX, 20, -HY, HY)):
    U_(box(nm, (x1 - x0, y1 - y0, 0.35), tuple(UWP + V((x0 + x1) / 2, (y0 + y1) / 2, PD + 0.175)), uice_m))
surf_m = bpy.data.materials.new("surface"); surf_m.use_nodes = True
N = surf_m.node_tree.nodes; L = surf_m.node_tree.links; N.remove(N["Principled BSDF"])
tcs_ = N.new("ShaderNodeTexCoord"); vs = N.new("ShaderNodeTexVoronoi"); vs.voronoi_dimensions = "4D"; vs.feature = "DISTANCE_TO_EDGE"
vs.inputs["Scale"].default_value = 2.2; L.new(tcs_.outputs["Object"], vs.inputs["Vector"])
sw = value_node(surf_m, "w", 0.0); L.new(sw, vs.inputs["W"])
nzs = N.new("ShaderNodeTexNoise"); nzs.noise_dimensions = "4D"; nzs.inputs["Scale"].default_value = 1.6; nzs.inputs["Detail"].default_value = 3.0
nzs.inputs["Distortion"].default_value = 1.5; L.new(tcs_.outputs["Object"], nzs.inputs["Vector"]); L.new(sw, nzs.inputs["W"])
ridge = P.math_n(N, L, "ADD", P.math_n(N, L, "POWER", nzs.outputs["Fac"], 4.0),
                 P.math_n(N, L, "MULTIPLY", P.math_n(N, L, "POWER", P.math_n(N, L, "SUBTRACT", 1.0, P.math_n(N, L, "MULTIPLY", vs.outputs["Distance"], 10.0), clamp=True), 4.0), 0.25))
ems = N.new("ShaderNodeEmission"); ems.inputs["Color"].default_value = (0.75, 0.94, 1.0, 1)
L.new(P.math_n(N, L, "ADD", P.math_n(N, L, "MULTIPLY", ridge, 9.0), 1.2), ems.inputs["Strength"])
L.new(ems.outputs[0], N["Material Output"].inputs["Surface"])
val_key(surf_m, "w", 1, 0.0); val_key(surf_m, "w", END, 9.0)
for fc in mc._fcurves(surf_m.node_tree.animation_data.action):
    for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
U_(plane("uw_hole", (2 * HX + 0.05, 2 * HY + 0.05), tuple(UWP + V(0, 0, PD + 0.02)), surf_m, rot=(180, 0, 0)))
vol_m = bpy.data.materials.new("water_vol"); vol_m.use_nodes = True
N = vol_m.node_tree.nodes; L = vol_m.node_tree.links; N.remove(N["Principled BSDF"])
pv = N.new("ShaderNodeVolumePrincipled"); pv.inputs["Color"].default_value = (0.03, 0.25, 0.33, 1)
pv.inputs["Density"].default_value = float(os.environ.get("UW_DENS", 0.32)); pv.inputs["Absorption Color"].default_value = (0.0, 0.3, 0.42, 1)
L.new(pv.outputs[0], N["Material Output"].inputs["Volume"])
U_(box("water_volume", (16, 16, PD - 0.01), tuple(UWP + V(0, 0, PD / 2)), vol_m))
for i in range(90):                                          # muallaq zarralar
    p = UWP + V(ru_.uniform(-3, 3), ru_.uniform(-3, 3), ru_.uniform(0.2, PD - 0.2))
    o = U_(sphere(f"speck{i}", ru_.uniform(0.002, 0.006), tuple(p), dust_m if i % 3 else chunk_ms[0], sub=1))
    key(o, 1, loc=tuple(p)); key(o, END, loc=tuple(p + V(ru_.uniform(-0.3, 0.3), ru_.uniform(-0.3, 0.3), 0.4))); interp(o, "LINEAR")
for o in uw_objs: vis(o, UWR)
bub_m = P.bubble_material()
def bubbles(n, f0, f1, rmin, rmax, seed, src, spread=0.01, life=70, vmul=1.0):
    rb_ = random.Random(seed)
    for i in range(n):
        s = rb_.randint(f0, f1); p0 = wpos(src, s) + Vector((rb_.uniform(-spread, spread), rb_.uniform(-spread, spread), rb_.uniform(-spread, spread)))
        r_ = rb_.uniform(rmin, rmax)
        o = sphere(f"bub{seed}_{i}", r_, tuple(p0), bub_m, scale=(1, 1, 0.85), sub=3)
        vz = (0.006 + r_ * 0.35) * vmul; ph = rb_.uniform(0, 6)
        e = min(s + life, S["plunge"][1] if s <= S["plunge"][1] else END)
        for f in range(s, e + 1, 3):
            t = f - s
            key(o, f, loc=tuple(p0 + Vector((0.012 * math.sin(t * 0.3 + ph), 0.012 * math.cos(t * 0.25 + ph), min(vz * t, UWP.z + PD - 0.05 - p0.z)))))
        interp(o, "LINEAR", "location")
        vis(o, [(s, e)], recursive=False)
PL0, PL1 = S["plunge"]
bubbles(70, PL0, PL0 + 18, 0.006, 0.03, 1, chestT, spread=0.25, life=60, vmul=1.6)      # sho'ng'ish buluti
bubbles(40, PL0, PL1 - 5, 0.004, 0.02, 2, hipsE, spread=0.25, life=50, vmul=1.4)
bubbles(14, PL0 + 15, PL1 - 4, 0.003, 0.009, 3, mouthT, spread=0.015)
bubbles(60, F_SWAL, F_SWAL + 12, 0.005, 0.022, 4, mouthT, spread=0.02, life=40, vmul=1.3)  # suv yutish: havo otilib chiqadi
bubbles(8, S["swallow"][0], F_SWAL - 6, 0.002, 0.006, 5, mouthT, spread=0.01)
# suv og'izga kiradi: zarralar og'izga tortiladi
inflow_m = mat("inflow", (0.7, 0.9, 1.0), 0.2, emit=1.5, emit_col=(0.5, 0.85, 1.0))
rfl = random.Random(15)
for i in range(40):
    f0 = F_SWAL + rfl.randint(0, 10); f1 = f0 + rfl.randint(6, 12)
    tgt = wpos(mouthT, f1); d = V(rfl.uniform(-1, 1), rfl.uniform(-1.2, -0.3), rfl.uniform(-0.6, 0.6)).normalized()
    o = sphere(f"inflow{i}", rfl.uniform(0.0015, 0.004), tuple(tgt + d * 0.25), inflow_m, scale=(1, 1, 3), sub=1)
    key(o, f0, loc=tuple(tgt + d * rfl.uniform(0.18, 0.32))); key(o, f1, loc=tuple(tgt))
    interp(o, "LINEAR"); vis(o, [(f0, f1)], recursive=False)

# ======================================================================
# 7) KAMERALAR
# ======================================================================
def rig(name, target):
    e = empty(name + "_rig"); c = e.constraints.new("COPY_LOCATION"); c.target = target; return e
def rel_cam(name, target, lens, fstop, offsets, track=None, clip=0.003):
    r_ = rig(name, target)
    c = shot_cam(name, (0, 0, 0), track or target, lens, fstop, focus=track or target, clip=clip)
    c.parent = r_; path_keys(c, offsets)
    return c
def abs_cam(name, pts, tgt_pts, lens, fstop, clip=0.002, parent=None):
    t = empty(name + "_t", (0, 0, 0), parent); path_keys(t, tgt_pts)
    c = shot_cam(name, (0, 0, 0), t, lens, fstop, focus=t, clip=clip)
    if parent: c.parent = parent
    path_keys(c, pts)
    return c
def mid(n): a, b = S[n]; return (a + b) // 2
HEADW = {n: wpos(headE, mid(n)) for n in S}
# 1 ILGAK: muz ustidan (prorubning narigi chetida), 15 mm, Megan kameraga qarab uchadi
H0, H1 = S["hook"]
CH1 = wpos(chestT, H0); CH2 = wpos(chestT, H1)
c = abs_cam("hook", [(H0, V(1.0, 0.12, 0.02)), (H1, V(0.9, 0.0, 0.04))], [(H0, CH1 + V(0, 0, 0.1)), (H1, CH2 + V(0, 0, 0.1))], 14, 2.8)
lens_keys(c, [(H0, 14), (H1, 17)])
# 2 sachrash: suv sathidan yondan
SP0, SP1 = S["splash"]
c = abs_cam("splash", [(SP0, V(2.4, -0.9, 0.22)), (SPL, V(2.1, -0.75, 0.2)), (SP1, V(1.75, -0.6, 0.12))],
            [(SP0, wpos(chestT, SP0)), (SPL, SPC + V(0, 0, 0.35)), (SP1, SPC + V(0, 0, 0.12))], 20, 4.0)
lens_keys(c, [(SP0, 20), (SPL, 22), (SP1, 26)]); shake(c, SPL, SPL + 18, 0.035, seed=2)
# 3 suv osti: pastdan-yondan, sho'ng'iyotgan qizga ergashish
c = abs_cam("plunge", [(PL0, UWP + V(1.3, -1.7, 1.2)), (PL1, UWP + V(0.95, -1.3, 1.05))],
            [(PL0, wpos(chestT, PL0)), (PL0 + 16, wpos(chestT, PL0 + 16)), (PL1, wpos(chestT, PL1))], 17, 4.0)
shake(c, PL0, PL0 + 12, 0.03, seed=3)
# 4 yuzga yaqin: keskin havo yutish, titrash
G0, G1 = S["gasp"]
c = rel_cam("gasp", faceT, 48, 2.0, [(G0, V(0.16, -0.46, 0.0)), (G1, V(0.1, -0.34, 0.01))])
shake(c, G0, G1, 0.004, seed=4, decay=False)
# 5 rentgen: past burchakdan aylanma
X0, X1 = S["xr"]; CX = CHEST["xr"]
c = abs_cam("xr", [(X0, CX + V(1.0, -1.05, -0.05)), (X0 + 30, CX + V(0.1, -1.25, 0.0)), (X1, CX + V(-0.85, -0.85, 0.05))],
            [(X0, CX + V(0, 0, 0.1)), (X1, CX + V(0, 0, 0.12))], 18, 5.6)
# 6 teri kesimi: yonlama siljish va retseptorga yaqinlashish, "sezishi" da impulsga ergashib pastga
K0, K1 = S["skin"]
c = abs_cam("skin", [(K0, SKP + V(-0.55, -1.55, 0.18)), (F_COLD, SKP + V(-0.12, -1.05, 0.05)), (F_SENSE, SKP + V(0.02, -0.95, -0.05)), (K1, SKP + V(0.32, -1.1, -0.3))],
            [(K0, SKP + V(-0.25, SKY0, 0.02)), (F_COLD, SKP + V(-0.05, SKY0, -0.06)), (F_SENSE, SKP + V(0.0, SKY0, -0.15)), (K1, SKP + V(0.35, SKY0, -0.5))], 30, 5.6, clip=0.01)
lens_keys(c, [(K0, 26), (F_COLD, 32), (K1, 30)]); shake(c, F_COLD, F_COLD + 10, 0.01, seed=6)
# 7 trevoga: ko'krakdan boshga kran
A0, A1 = S["alarm"]; CA = CHEST["alarm"]; HA = HEADW["alarm"]
c = abs_cam("alarm", [(A0, CA + V(0.45, -0.75, -0.05)), (F_ALARM, HA + V(0.38, -0.7, 0.0)), (A1, HA + V(0.28, -0.55, 0.08))],
            [(A0, CA + V(0, 0, 0.05)), (F_ALARM, HA + V(0, 0, 0.06)), (A1, HA + V(0, 0, 0.08))], 26, 5.6)
shake(c, F_ALARM, F_ALARM + 14, 0.012, seed=7)
# 8 yurak: crash zoom, har zarbda silkinish
HR0, HR1 = S["heart"]; HTW = wpos(heartE, mid("heart"))
c = abs_cam("heart", [(HR0, HTW + V(0.2, -1.1, 0.08)), (HR0 + 6, HTW + V(0.12, -0.62, 0.04)), (HR1, HTW + V(0.08, -0.52, 0.03))],
            [(HR0, HTW), (HR1, HTW)], 26, 5.6)
lens_keys(c, [(HR0, 22), (HR0 + 6, 32), (HR1, 34)]); shake(c, HR0 + 6, HR1, 0.006, seed=8, decay=False)
# 9 tomir: oqim bilan, "keskin" da silkinish
c = abs_cam("vessel", [(VS0, (-0.4, 0.18, 0.12)), (VS1, (0.6, 0.06, 0.04))], [(VS0, (3.0, 0.05, 0.0))], 17, 8.0, parent=carr)
shake(c, F_SQZ, F_SQZ + 16, 0.04, seed=9)
# 10 o'pkalar: aylanma, "katta" da crash zoom
CL = CHEST["lungs"]
c = abs_cam("lungs", [(LU0, CL + V(0.6, -0.62, 0.1)), (F_BIG - 2, CL + V(0.0, -0.85, 0.06)), (F_BIG + 2, CL + V(-0.05, -0.6, 0.04)), (LU1, CL + V(-0.12, -0.56, 0.04))],
            [(LU0, CL + V(0, 0, 0.03)), (LU1, CL + V(0, 0, 0.02))], 28, 5.6)
lens_keys(c, [(LU0, 26), (F_BIG - 2, 28), (F_BIG + 2, 36), (LU1, 38)]); shake(c, F_BIG, F_BIG + 10, 0.012, seed=10)
# 11 katta havo yutish: suv sathidan past burchak, push-in
B0, B1 = S["bigair"]; FB = FACE["bigair"]
c = abs_cam("bigair", [(B0, V(0.95, -0.85, WL + 0.06)), (B1, V(0.7, -0.62, WL + 0.08))], [(B0, FB + V(0, 0, -0.05)), (B1, FB + V(0, 0.03, 0.02))], 17, 2.8)
shake(c, 556, 572, 0.012, seed=11)
# 12 dron: ko'l ustidan aylanib prorubga sho'ng'ish
D0, D1 = S["drone"]
pts = []
for f in range(D0, D1 + 1, 3):
    t = (f - D0) / (D1 - D0); t2 = 1 - (1 - t) ** 2
    a = R(-150 + 95 * t2); r_ = 9.0 - 6.8 * t2; z = 8.5 - 6.7 * t2
    pts.append((f, V(r_ * math.sin(a), r_ * math.cos(a), z)))
c = abs_cam("drone", pts, [(D0, V(0, 0.0, -0.2)), (D1, FACE["drone"] + V(0, 0, -0.1))], 20, 8.0)
lens_keys(c, [(D0, 18), (D1, 24)])
# 13 suv osti: yuzga yaqin, "suv" da silkinish
SW0, SW1 = S["swallow"]
c = rel_cam("swallow", faceT, 36, 2.8, [(SW0, V(0.22, -0.42, 0.03)), (F_SWAL, V(0.14, -0.33, 0.01)), (SW1, V(0.1, -0.3, 0.0))])
shake(c, F_SWAL, F_SWAL + 14, 0.012, seed=13)
# 14 zinapoya: suv sathidan old tomondan, sekin chekinish
ST0, ST1 = S["steps"]
c = abs_cam("steps", [(ST0, V(0.72, 0.85, WL + 0.1)), (ST1, V(0.85, 0.62, WL + 0.08))],
            [(ST0, wpos(chestT, ST0) + V(0, 0, 0.1)), (ST1, wpos(chestT, ST1) + V(0, 0, 0.05))], 21, 4.0)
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
env = N.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(PH + "winter_lake_01.hdr")
mp = N.new("ShaderNodeMapping"); tc = N.new("ShaderNodeTexCoord"); mp.inputs["Rotation"].default_value = (0, 0, R(float(os.environ.get("HDRI_ROT", 0))))
L.new(tc.outputs["Generated"], mp.inputs[0]); L.new(mp.outputs[0], env.inputs[0])
bg_env = N.new("ShaderNodeBackground"); L.new(env.outputs[0], bg_env.inputs[0])
bg_col = N.new("ShaderNodeBackground")
a1 = N.new("ShaderNodeAddShader"); L.new(bg_env.outputs[0], a1.inputs[0]); L.new(bg_col.outputs[0], a1.inputs[1]); L.new(a1.outputs[0], out.inputs["Surface"])
WORLD = {"lake": (float(os.environ.get("ENV", 1.0)), (0, 0, 0), 1.0), "xr": (0.0, (0.004, 0.01, 0.028), 1.0),
         "skin": (0.0, (0.01, 0.025, 0.045), 1.0), "mic": (0.0, (0.03, 0.002, 0.002), 1.0), "uw": (0.0, (0.004, 0.03, 0.045), 1.0)}
def world_of(n):
    return "lake" if n in LAKEN else "xr" if n in XRN else "skin" if n in SKN else "mic" if n in MICN else "uw"
for f, n in SHOTS:
    es, col, cs = WORLD[world_of(n)]
    bg_env.inputs[1].default_value = es; bg_env.inputs[1].keyframe_insert("default_value", frame=f)
    bg_col.inputs[0].default_value = (*col, 1); bg_col.inputs[0].keyframe_insert("default_value", frame=f)
    bg_col.inputs[1].default_value = cs; bg_col.inputs[1].keyframe_insert("default_value", frame=f)
interp(w.node_tree, "CONSTANT")
# ko'l: past qish quyoshi (iliq), yuz uchun yumshoq to'ldiruvchi
lsun = bpy.data.objects.new("lake_sun", bpy.data.lights.new("lake_sun", "SUN")); sc.collection.objects.link(lsun)
lsun.rotation_euler = (R(72), 0, R(float(os.environ.get("SUN_Z", 200)))); lsun.data.angle = R(1.5); lsun.data.color = (1.0, 0.88, 0.72)
for f, e in lights_for(LAKE, float(os.environ.get("SUN_E", 3.0))): lsun.data.energy = e; lsun.data.keyframe_insert("energy", frame=f)
interp(lsun.data, "CONSTANT")
FT = empty("faceKeyT"); cl_ = FT.constraints.new("COPY_LOCATION"); cl_.target = faceT
fl_ = area("face_fill", (0.9, -1.6, 0.9), 0.8, (0.85, 0.92, 1.0), lights_for(rng("gasp", "bigair", "hook"), 25.0), target=FT)
fl_.constraints.new("COPY_LOCATION").target = faceT; fl_.constraints[-1].use_offset = True
fl_.location = (0.6, -0.9, 0.35); fl_.constraints.move(1, 0)
# rentgen
HT = empty("xrT"); clh = HT.constraints.new("COPY_LOCATION"); clh.target = chestT
MEGX = V(0, 0.2, 0)
area("X_key", tuple(MEGX + V(1.2, -1.2, 1.6)), 1.0, (0.8, 0.9, 1.0), lights_for(XR, 25.0), target=HT)
area("X_rim", tuple(MEGX + V(-1.0, 0.8, 1.4)), 1.0, (0.3, 0.55, 1.0), lights_for(XR, 30.0), target=HT)
# teri kesimi
SKT = empty("skT", tuple(SKP + V(0, SKY0, -0.2)))
area("SK_key", tuple(SKP + V(-0.9, -1.4, 0.9)), 1.2, (1.0, 0.92, 0.85), lights_for(SKR, 70.0), target=SKT)
area("SK_fill", tuple(SKP + V(1.2, -1.2, -0.4)), 1.0, (0.6, 0.75, 1.0), lights_for(SKR, 30.0), target=SKT)
area("SK_top", tuple(SKP + V(0, 0.2, 1.4)), 2.0, (0.6, 0.85, 1.0), lights_for(SKR, 90.0), target=empty("skT2", tuple(SKP)))
# tomir ichi
for i, (p, e, col) in enumerate((((0.0, 0.3, 0.45), 60.0, (1.0, 0.8, 0.7)), ((2.5, -0.3, -0.4), 45.0, (1.0, 0.55, 0.45)), ((5.0, 0.2, 0.3), 35.0, (1.0, 0.5, 0.4)))):
    l_ = point(f"mic_l{i}", p, 0.3, col, lights_for(MICR, e)); l_.parent = carr
# suv osti: tepadan quyosh (prorub orqali nur ustuni), muz ostidan yumshoq yorug'lik
usun = bpy.data.objects.new("uw_sun", bpy.data.lights.new("uw_sun", "SUN")); sc.collection.objects.link(usun)
usun.rotation_euler = (R(12), R(6), 0); usun.data.angle = R(1.5); usun.data.color = (0.9, 0.97, 1.0)
for f, e in lights_for(UWR, 6.0): usun.data.energy = e; usun.data.keyframe_insert("energy", frame=f)
interp(usun.data, "CONSTANT")
UT = empty("uwT"); clu = UT.constraints.new("COPY_LOCATION"); clu.target = faceT
area("UW_fill", tuple(UWP + V(1.5, -2.0, 0.8)), 1.5, (0.4, 0.75, 1.0), lights_for(UWR, 45.0), target=UT)
area("UW_face", tuple(UWP + V(0.6, -1.2, 2.6)), 0.8, (0.7, 0.9, 1.0), lights_for(UWR, 25.0), target=UT)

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
