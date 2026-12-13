# Suvga bo'g'ilib yo'talish (hiqildoq usti qopqoqchasi — epiglottis) — Zack D. Films uslubida 34.8 s video
# (835 kadr, 24 fps, 9:16). Asos: zack_test/hiqichoq (xona, rentgen, studiya, traxeya ichi), aksirish (yo'tal, IK),
# scene3.py + mixchar.py, burish/parts.py. Kadr rejasi: STORYBOARD.md. Assetlar: zack_test/tools/get_yotal.sh
# Render: OUT=/tmp/claude-0/frames/ SAMPLES=8 PCT=40 /tmp/claude-0/bvenv/bin/python -I zack_test/yotal/yotal.py --render
# Sinov:  FRAMES=20,70,200,300,420 PCT=30 OUT=/tmp/claude-0/test/ ... --render
import bpy, bmesh, math, sys, os, random
HERE = os.path.dirname(os.path.abspath(__file__))
ZT = os.path.dirname(HERE)
sys.path.insert(0, ZT); sys.path.insert(0, os.path.join(ZT, "burish"))
from mathutils import Vector, Matrix, Euler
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
END = 835
sc.frame_start, sc.frame_end = 1, END

# ---------------- kadrlar (ovoz so'zlariga bog'langan, Whisper: kadr = round(t*24)+1) ----------------
SHOTS = [(1, "hook"), (54, "choke"), (90, "cough"), (122, "xneck"), (144, "epi"), (185, "open"), (237, "swallow"),
         (272, "close"), (315, "esoph"), (361, "drop"), (397, "trach"), (431, "xlungs"), (465, "sense"), (503, "alarm"),
         (542, "blast"), (611, "eject"), (659, "coughwide"), (717, "mute"), (776, "folds")]
S = {}
for i, (f, n) in enumerate(SHOTS):
    S[n] = (f, (SHOTS[i + 1][0] - 1) if i + 1 < len(SHOTS) else END)
def rng(*names): return [S[n] for n in names]
ROOM_N = ("hook", "choke", "cough", "swallow", "coughwide", "mute")
XRAY_N = ("xneck", "xlungs", "alarm")
CUT_N = ("epi", "open", "close", "esoph", "drop")
STUDIO_N = ("blast",)
THROAT_N = ("trach", "sense", "eject", "folds")
ROOM_SHOTS = rng(*ROOM_N); XRAY_SHOTS = rng(*XRAY_N); CUT_SHOTS = rng(*CUT_N)
STUDIO_SHOTS = rng(*STUDIO_N); THROAT_SHOTS = rng(*THROAT_N)
CHOKE = 62             # "qattiq bo'g'ilib" — birinchi silkinish
EPI_CLOSE = 290        # qopqoqcha yopiladi ("berkitib")
DROP_SPLIT = 375       # tomchi ajraladi ("adashib")
DROP_IN = 412          # tomchi paychalar orasidan o'tadi
TOUCH = 474            # tomchi devorga tegadi ("sezgir")
BLAST = 556            # o'pkadan havo otiladi ("soatiga")
EJECT = 636            # tomchi paychalardan tepaga uchib chiqadi
FCLOSE = 792           # paychalar yopiladi ("yopib")


# ---------------- yordamchilar (muzlash.py dan) ----------------
empty = P.empty
def key(o, f, loc=None, rot=None, scale=None):
    if loc is not None: o.location = loc; o.keyframe_insert("location", frame=f)
    if rot is not None: o.rotation_euler = [R(a) for a in rot]; o.keyframe_insert("rotation_euler", frame=f)
    if scale is not None: o.scale = scale; o.keyframe_insert("scale", frame=f)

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

def mat(name, col, rough=0.5, metal=0.0, emit=0.0, alpha=1.0, coat=0.0, trans=0.0, sss=0.0, sss_scale=None, ecol=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal; b.inputs["Alpha"].default_value = alpha
    b.inputs["Coat Weight"].default_value = coat; b.inputs["Transmission Weight"].default_value = trans
    b.inputs["Subsurface Weight"].default_value = sss
    if sss_scale is not None: b.inputs["Subsurface Scale"].default_value = sss_scale
    if emit or ecol:
        b.inputs["Emission Color"].default_value = (*(ecol or col), 1); b.inputs["Emission Strength"].default_value = emit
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

WORLD_PARENTS = {"room", "throat"}
def _par(o, parent):
    o.parent = parent
    if parent.name in WORLD_PARENTS:
        bpy.context.view_layer.update(); o.matrix_parent_inverse = parent.matrix_world.inverted()

def box(name, size, loc, m, rot=(0, 0, 0), parent=None):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=[R(a) for a in rot]); o = bpy.context.object
    o.name = name; o.scale = [s / 2 for s in size]; bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(m)
    if parent: _par(o, parent)
    return o

def cyl(name, r, depth, loc, m, rot=(0, 0, 0), parent=None, verts=32):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=[R(a) for a in rot])
    o = bpy.context.object; o.name = name; o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = True
    if parent: _par(o, parent)
    return o

def sphere(name, r, loc, m, scale=(1, 1, 1), sub=3, parent=None):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r, location=loc)
    o = bpy.context.object; o.name = name; o.scale = scale; o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = True
    if parent: _par(o, parent)
    return o

def plane(name, size, loc, m, rot=(0, 0, 0), parent=None):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=[R(a) for a in rot]); o = bpy.context.object
    o.name = name; o.scale = (size[0], size[1], 1); bpy.ops.object.transform_apply(scale=True); o.data.materials.append(m)
    if parent: _par(o, parent)
    return o

def import_gltf(path, parent):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    for o in new:
        if o.parent is None: o.parent = parent
    return new

def bbox(objs):
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in objs if o.type == "MESH" for c in o.bound_box]
    return Vector([min(p[i] for p in pts) for i in range(3)]), Vector([max(p[i] for p in pts) for i in range(3)])

CAMS = {}
def camera(name, loc, target, lens, fstop=None, focus=None, clip=0.005):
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
    for f in range(f0, f1):
        k = amp * ((1 - (f - f0) / (f1 - f0)) ** 2 if decay else 1.0)
        cam.delta_location = Vector((rnd.uniform(-k, k), rnd.uniform(-k, k), rnd.uniform(-k, k)))
        cam.keyframe_insert("delta_location", frame=f)
    cam.delta_location = (0, 0, 0); cam.keyframe_insert("delta_location", frame=f1)

def lens_keys(cam, pairs):
    for f, l in pairs: cam.data.lens = l; cam.data.keyframe_insert("lens", frame=f)

def path_keys(cam, pts):
    for f, p in pts: key(cam, f, loc=p)

def lights_for(ranges, energy):
    keys = [(1, 0)]
    for a, b in ranges: keys += [(a, energy), (b + 1, 0)]
    return keys

def area(name, loc, size, col, keys, target=None, parent=None, shape=None):
    l = bpy.data.objects.new(name, bpy.data.lights.new(name, "AREA")); sc.collection.objects.link(l)
    l.data.size = size; l.data.color = col; l.location = loc
    if shape: l.data.shape = "RECTANGLE"; l.data.size, l.data.size_y = shape
    if parent: l.parent = parent
    for f, e in keys: l.data.energy = e; l.data.keyframe_insert("energy", frame=f)
    interp(l.data, "CONSTANT")
    if target is not None:
        t = l.constraints.new("TRACK_TO"); t.target = target; t.track_axis = "TRACK_NEGATIVE_Z"; t.up_axis = "UP_Y"
    return l

def point(name, loc, r, col, keys, parent=None, const=True):
    l = bpy.data.objects.new(name, bpy.data.lights.new(name, "POINT")); sc.collection.objects.link(l)
    l.data.shadow_soft_size = r; l.data.color = col; l.location = loc
    if parent: l.parent = parent
    for f, e in keys: l.data.energy = e; l.data.keyframe_insert("energy", frame=f)
    if const: interp(l.data, "CONSTANT")
    return l

def child_of_bone(name, arm, bone, loc=(0, 0, 0)):
    e = empty(name)
    c = e.constraints.new("CHILD_OF"); c.target = arm; c.subtarget = "mixamorig:" + bone
    c.use_scale_x = c.use_scale_y = c.use_scale_z = False; c.inverse_matrix = Matrix.Identity(4)
    if any(loc): return empty(name + "_o", loc, e)
    return e

val_key = P.mat_value
def value_node(m, name, v):
    n = m.node_tree.nodes.new("ShaderNodeValue"); n.name = name; n.outputs[0].default_value = v; return n.outputs[0]

def glow_mat(name, col, ecol, rough=0.4, sss=0.0, base_glow=0.0, coat=0.3, bump=0.0, bscale=30.0, vor=False):
    """Organ materiali: 'glow' qiymati (keyframe) emissiya kuchini boshqaradi."""
    m = mat(name, col, rough, sss=sss, sss_scale=0.01, coat=coat, ecol=ecol)
    N = m.node_tree.nodes; L = m.node_tree.links; b = N["Principled BSDF"]
    L.new(value_node(m, "glow", base_glow), b.inputs["Emission Strength"])
    if bump:
        tc = N.new("ShaderNodeTexCoord")
        t = N.new("ShaderNodeTexVoronoi" if vor else "ShaderNodeTexNoise"); t.inputs["Scale"].default_value = bscale
        L.new(tc.outputs["Object"], t.inputs[0])
        bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.002
        L.new(t.outputs["Distance" if vor else "Fac"], bp.inputs["Height"]); L.new(bp.outputs[0], b.inputs["Normal"])
    return m

def scale_vis(o, f0, f1):
    """kichik ob'ektlar uchun: f0..f1 da ko'rinadi (masshtab 0 <-> 1, CONSTANT)"""
    s0 = o.scale.copy()
    o.scale = (0.0001,) * 3; o.keyframe_insert("scale", frame=1); o.keyframe_insert("scale", frame=f1 + 1)
    o.scale = s0; o.keyframe_insert("scale", frame=f0)
    interp(o, "CONSTANT", "scale")

def polyline(pts, t):
    """pts bo'ylab t (0..1) dagi nuqta (uzunlik bo'yicha)"""
    seg = [(pts[i + 1] - pts[i]).length for i in range(len(pts) - 1)]; tot = sum(seg); d = t * tot
    for i, s in enumerate(seg):
        if d <= s or i == len(seg) - 1:
            return pts[i].lerp(pts[i + 1], min(1.0, d / s if s else 0))
        d -= s

def flow(name, paths, n, f0, f1, dur, m, parent, r, seed=1, jitter=0.0):
    """havo zarralari: har biri tasodifiy yo'l bo'ylab 'dur' kadrda o'tadi"""
    rp = random.Random(seed); out = []
    for i in range(n):
        pts = [Vector(p) for p in rp.choice(paths)]
        off = Vector((rp.uniform(-1, 1), rp.uniform(-1, 1), rp.uniform(-1, 1))) * jitter
        s = sphere(f"{name}{i}", r * rp.uniform(0.6, 1.2), tuple(pts[0]), m, scale=(1, 1, 1.8), sub=1)
        s.parent = parent
        a = f0 + int((f1 - f0 - dur) * i / max(1, n - 1)) if f1 - f0 > dur else f0
        a += rp.randint(-2, 2); b = a + dur
        for f in range(a, b + 1, 2):
            p = polyline(pts, (f - a) / dur) + off * min(1.0, (f - a) / 6)
            s.location = p; s.keyframe_insert("location", frame=f)
        nxt = polyline(pts, min(1, 0.05 + (1 / dur)))
        s.rotation_euler = Vector((0, 0, 1)).rotation_difference(pts[0] - pts[-1]).to_euler(); s.keyframe_insert("rotation_euler", frame=a)
        scale_vis(s, max(1, a), b)
        out.append(s)
    return out

# ======================================================================
# 1) MEHMONXONA (0,0,0)
# ======================================================================
room = empty("room", (0, 0, 0))
floor_m = pbr("floor", "laminate_floor_02", 0.5)
wall_m = pbr("wall", "painted_plaster_wall", 0.5, tint=(0.93, 0.86, 0.76))
plane("floor", (9, 9), (0, 0, 0), floor_m, parent=room)
WY = 2.55                                                 # orqa devor
# orqa devor deraza bilan (deraza x 0.55..2.05, z 0.85..2.3)
box("wb_l", (4.0, 0.12, 2.9), (-1.45, WY, 1.45), wall_m, parent=room)
box("wb_r", (1.4, 0.12, 2.9), (2.75, WY, 1.45), wall_m, parent=room)
box("wb_b", (1.5, 0.12, 0.85), (1.3, WY, 0.425), wall_m, parent=room)
box("wb_t", (1.5, 0.12, 0.6), (1.3, WY, 2.6), wall_m, parent=room)
frame_m = mat("winframe", (0.92, 0.92, 0.9), 0.35)
for (sx, sz, x, z) in ((1.56, 0.07, 1.3, 0.85), (1.56, 0.07, 1.3, 2.3), (0.07, 1.5, 0.55, 1.575), (0.07, 1.5, 2.05, 1.575),
                       (0.05, 1.5, 1.3, 1.575), (1.56, 0.05, 1.3, 1.6)):
    box("wframe", (sx, 0.09, sz), (x, WY - 0.02, z), frame_m, parent=room)
box("sill", (1.7, 0.25, 0.05), (1.3, WY - 0.1, 0.83), frame_m, parent=room)
glass = mat("glass", (0.9, 0.95, 1.0), 0.02, trans=1.0)
box("glass", (1.5, 0.01, 1.45), (1.3, WY, 1.575), glass, parent=room)
box("w_left", (0.12, 7, 2.9), (-3.4, -0.9, 1.45), wall_m, parent=room)
box("w_right", (0.12, 7, 2.9), (3.4, -0.9, 1.45), wall_m, parent=room)
plane("ceiling", (7, 7), (0, -0.9, 2.9), mat("ceil", (0.92, 0.9, 0.86), 0.8), rot=(180, 0, 0), parent=room)
box("skirting", (6.8, 0.03, 0.09), (0, WY - 0.07, 0.045), frame_m, parent=room)
# gilam
rug = bpy.data.materials.new("rug"); rug.use_nodes = True
N = rug.node_tree.nodes; L = rug.node_tree.links; rb = N["Principled BSDF"]
tc = N.new("ShaderNodeTexCoord"); wv = N.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = 3.0; L.new(tc.outputs["Object"], wv.inputs[0])
cr = N.new("ShaderNodeValToRGB"); L.new(wv.outputs["Fac"], cr.inputs[0])
cr.color_ramp.elements[0].color = (0.55, 0.16, 0.1, 1); cr.color_ramp.elements[1].color = (0.85, 0.7, 0.5, 1)
L.new(cr.outputs[0], rb.inputs["Base Color"]); rb.inputs["Roughness"].default_value = 0.95
nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 400; L.new(tc.outputs["Object"], nz.inputs[0])
bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.3; L.new(nz.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs[0], rb.inputs["Normal"])
box("rug", (2.6, 1.8, 0.012), (0.1, -0.2, 0.006), rug, parent=room)
# Poly Haven mebel
def ph_model(name, loc, rotz=0, scale=1.0):
    e = empty(name, loc, room); e.rotation_euler = (0, 0, R(rotz)); e.scale = (scale,) * 3
    objs = import_gltf(PH + f"{name}/{name}.gltf", e)
    lo, hi = bbox(objs); print("BBOX", name, tuple(round(v, 2) for v in lo), tuple(round(v, 2) for v in hi))
    return e, objs
sofa, _ = ph_model("Sofa_01", (-0.25, 1.95, 0), 0)
table, tobjs = ph_model("modern_coffee_table_01", (-0.95, -0.75, 0), 90)
TT = bbox(tobjs)[1].z                                    # stol usti balandligi
ph_model("potted_plant_01", (-2.6, 2.0, 0), 0, 1.5)
ph_model("potted_plant_01", (2.7, 1.9, 0), 40, 1.2)
pic, _ = ph_model("fancy_picture_frame_01", (-1.2, WY - 0.07, 1.55), 0, 1.4)
pic.rotation_euler = (R(90), 0, 0)


# stol ustida suv to'la ko'za (procedural)
glass_m = mat("glass_thin", (0.95, 0.97, 1.0), 0.02, trans=1.0)
glass_m.node_tree.nodes["Principled BSDF"].inputs["IOR"].default_value = 1.06       # yupqa shisha (CLAUDE.md)
water_m = mat("water_in", (0.75, 0.9, 1.0), 0.02, trans=1.0)
water_m.node_tree.nodes["Principled BSDF"].inputs["IOR"].default_value = 1.2
JUG = Vector((-0.75, -0.85, TT))
jug = cyl("jug", 0.06, 0.24, tuple(JUG + Vector((0, 0, 0.12))), glass_m, parent=room, verts=48)
cyl("jug_water", 0.056, 0.17, tuple(JUG + Vector((0, 0, 0.088))), water_m, parent=room, verts=48)
cyl("jug_surf", 0.0565, 0.002, tuple(JUG + Vector((0, 0, 0.174))), mat("wsurf", (0.6, 0.8, 0.95), 0.05, coat=1.0, alpha=0.6), parent=room, verts=48)

# ======================================================================
# 2) MEGAN: shoshib ichish, bo'g'ilish, yo'tal, tomoqni ushlash
# ======================================================================
def A_(f, inplace=True):
    a = mc.load_action(f, inplace); sc.render.fps = 24; return a
mroot, meg, mmeshes = mc.load_character("meg", "Megan.fbx"); sc.render.fps = 24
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
mroot.location = (0, 0, 0); mroot.rotation_euler = (0, 0, 0)       # -Y ga (kameraga) qaraydi
mc.add_strip(meg, A_("Breathing_Idle.fbx"), -40, blend=0, repeat=4.0)
def strip(act, start, src=None, speed=1.0, blend=6, bout=6, repeat=1.0):
    s = mc.add_strip(meg, act, start, src=src, speed=speed, blend=blend, hold=False, repeat=repeat)
    s.blend_out = bout; s.use_auto_blend = False
    return s
DRINK = A_("Drinking.fbx")
# Drinking (30 fps): qo'l og'izda va bosh orqada — harakat kadrlari ~95..150
strip(DRINK, -6, src=(92, 150), speed=0.72, blend=0, bout=5)          # ilgak: shoshib ichadi, 62-kadrda uziladi
strip(DRINK, 222, src=(80, 150), speed=0.85, blend=8, bout=8)          # "odatda yutganingizda": xotirjam qultum
# bo'g'ilish silkinishi (root)
for j in (CHOKE,):
    key(mroot, j - 1, loc=(0, 0, 0), rot=(0, 0, 0))
    key(mroot, j + 2, loc=(0, 0.02, 0.025), rot=(-6.0, 0, 0))
    key(mroot, j + 6, loc=(0, -0.01, 0.0), rot=(4.0, 0, 0))
    key(mroot, j + 14, loc=(0, 0, 0), rot=(0, 0, 0))

# ---- yo'tal: qo'shimcha (COMBINE) umurtqa/bo'yin burilishi, aksirish.py: bend ----
def pq(o, f, rot):
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = Euler([R(a) for a in rot]).to_quaternion(); o.keyframe_insert("rotation_quaternion", frame=f)
B = {n: meg.pose.bones["mixamorig:" + n] for n in ("Spine", "Spine1", "Spine2", "Neck", "Head")}
SX = float(os.environ.get("COUGH_SIGN", 1.0))          # +X = oldinga egilish
def bend(f, sp, nk, hd):
    pq(B["Spine"], f, (SX * sp * 0.3, 0, 0)); pq(B["Spine1"], f, (SX * sp * 0.4, 0, 0)); pq(B["Spine2"], f, (SX * sp * 0.4, 0, 0))
    pq(B["Neck"], f, (SX * nk, 0, 0)); pq(B["Head"], f, (SX * hd, 0, 0))
COUGHS = []
def coughs(f0, f1, period, amp, base=0.0):
    """f0..f1 oralig'ida takroriy yo'tal: keskin oldinga (2 kadr), sekin qaytish; 'base' = doimiy egilish"""
    f = f0
    bend(f0 - 6, base * 0.5, base * 0.3, base * 0.4)
    while f + period <= f1 + 2:
        a = amp * random.uniform(0.8, 1.15)
        bend(f - 1, base - 3, base * 0.4 - 2, base * 0.5 - 4)                  # nafas olish (orqaga)
        bend(f + 2, base + a, base * 0.4 + a * 0.7, base * 0.5 + a * 1.1)      # yo'tal
        bend(f + 5, base + a * 0.55, base * 0.4 + a * 0.4, base * 0.5 + a * 0.6)
        COUGHS.append(f + 1); f += period + random.randint(-1, 1)
    bend(f1 + 8, 0, 0, 0)
bend(1, 0, 0, 0)
bend(CHOKE - 3, -4, -3, -6); bend(CHOKE + 2, 16, 12, 18); bend(CHOKE + 7, 9, 6, 9)
coughs(CHOKE + 12, S["xneck"][1], 9, 20, base=14)
bend(S["epi"][0] + 4, 0, 0, 0)
coughs(S["coughwide"][0] + 3, S["coughwide"][1], 9, 22, base=18)
coughs(S["mute"][0] + 10, S["mute"][1] - 6, 16, 7, base=10)
ov = meg.animation_data.action; ov.name = "cough_overlay"; ov.use_fake_user = True
meg.animation_data.action = None
_tr = meg.animation_data.nla_tracks.new(); _tr.name = "cough_overlay"
_st = _tr.strips.new("cough_overlay", 1, ov)
if hasattr(_st, "action_slot") and ov.slots: _st.action_slot = ov.slots[0]
_st.blend_type = "COMBINE"; _st.extrapolation = "HOLD"; _st.blend_in = _st.blend_out = 0
if os.environ.get("EVENTS"):                             # tovush uchun yo'tal kadrlari (sfx.py)
    import json; json.dump({"coughs": COUGHS}, open(os.environ["EVENTS"], "w"))

headE = child_of_bone("meg_head", meg, "Head")
neckE = child_of_bone("meg_neck", meg, "Neck")
faceT = empty("faceT", (0, 0.07, 0.08), headE)          # yuz markazi (Head: X chap, Y tepa, Z old)
mouthE = empty("mouthE", (0, 0.025, 0.125), headE)
chestB = child_of_bone("meg_chest", meg, "Spine2")
chest = empty("chest", (0, 0, 0), chestB); chest.rotation_euler = (R(-90), 0, 0)   # ichida: Z tepa, -Y old (sahna o'qlari)

# ---- o'ng qo'l tomoqqa (IK, aksirish.py dan) ----
def arm_ik(side):
    tgt = empty(f"meg_{side}_ik")
    c = meg.pose.bones[f"mixamorig:{side}ForeArm"].constraints.new("IK")
    c.target = tgt; c.use_tail = True; c.chain_count = 2; c.influence = 0.0
    return tgt, c
HXN = float(os.environ.get("HX", 1.0))
throatR = empty("throatR", (-0.05 * HXN, -0.03, 0.115), neckE)
taimR = empty("taimR", (0.03 * HXN, 0.05, 0.085), neckE); palmN = empty("palmN", (0, 0.05, 0.0), neckE)
RT_, RIK = arm_ik("Right")
rcl = RT_.constraints.new("COPY_LOCATION"); rcl.target = throatR
hb = meg.pose.bones["mixamorig:RightHand"]
rd = hb.constraints.new("DAMPED_TRACK"); rd.target = taimR; rd.track_axis = "TRACK_Y"; rd.influence = 0.0
rl = hb.constraints.new("LOCKED_TRACK"); rl.target = palmN; rl.track_axis = "TRACK_Z"; rl.lock_axis = "LOCK_Y"; rl.influence = 0.0
def key_inf(pairs):
    for c in (RIK, rd, rl):
        for f, v in pairs: c.influence = v; c.keyframe_insert("influence", frame=f)
key_inf([(1, 0), (CHOKE + 4, 0), (CHOKE + 14, 1), (S["xneck"][1] + 6, 1), (S["epi"][0] + 14, 0),
         (S["coughwide"][0] + 30, 0), (S["coughwide"][0] + 44, 1), (END, 1)])

# ---- stakan (chap qo'lda) ----
palmE = child_of_bone("meg_palm", meg, "LeftHand")
glR = empty("glassR", (0, 0.075, 0.035), palmE)        # kaft ichida (Hand: Y barmoqlar, Z kaft)
GF = float(os.environ.get("GLASS_FLIP", 1.0))
glass = empty("glass", (0, 0, 0), glR); glass.rotation_euler = (0, R(90 * GF), 0)
# ichish paytida: chap qo'l og'iz oldiga (IK), stakan tepasi og'izga qaraydi (DAMPED_TRACK)
DRINK_T = tuple(float(v) for v in os.environ.get("DRINK_T", "0.0,-0.03,0.15").split(","))
drinkL = empty("drinkL", DRINK_T, headE)
LT_, LIK = arm_ik("Left")
lcl = LT_.constraints.new("COPY_LOCATION"); lcl.target = drinkL
gtr = glass.constraints.new("DAMPED_TRACK"); gtr.target = mouthE; gtr.track_axis = "TRACK_Z"
DRINK_ON = [(1, 1), (CHOKE - 1, 1), (CHOKE + 5, 0), (S["swallow"][0] - 8, 0), (S["swallow"][0] + 2, 1), (S["swallow"][1] - 2, 1),
            (S["swallow"][1] + 8, 0)]
for c_ in (LIK, gtr):
    for f, v in DRINK_ON: c_.influence = v; c_.keyframe_insert("influence", frame=f)
cup = cyl("cup", 0.042, 0.13, (0, 0, 0), glass_m, verts=48); cup.parent = glass
bm = bmesh.new(); bm.from_mesh(cup.data)                   # tepa qopqog'ini olib tashlaymiz (ochiq stakan)
for fc in [f for f in bm.faces if f.calc_center_median().z > 0.06 and abs(f.normal.z) > 0.9]: bm.faces.remove(fc)
for v in bm.verts:
    if v.co.z < 0: v.co.x *= 0.86; v.co.y *= 0.86
bm.to_mesh(cup.data); bm.free()
cw = cyl("cup_water", 0.037, 0.075, (0, 0, -0.025), water_m, verts=48); cw.parent = glass
vis(glR, rng("hook", "choke", "cough", "swallow", "coughwide", "mute"))

# ---- suv sachrashi (og'izdan) ----
def wpos(o, f, local=(0, 0, 0)):
    sc.frame_set(f); return o.matrix_world @ Vector(local)
def spray(name, f0, n, speed, spread, m, life=30, rmin=0.002, rmax=0.006, grav=0.0009, seed=1, ranges=None):
    rnd = random.Random(seed); root = empty(name, (0, 0, 0)); out = []
    origin = wpos(mouthE, f0)
    d0 = (wpos(mouthE, f0, (0, -0.25, 1.0)) - origin).normalized()
    for i in range(n):
        s_ = sphere(f"{name}{i}", rnd.uniform(rmin, rmax), (0, 0, 0), m, sub=2); s_.parent = root
        v = (d0 + Vector((rnd.uniform(-spread, spread), rnd.uniform(-spread, spread), rnd.uniform(-spread, spread) * 0.7))).normalized()
        v *= speed * rnd.uniform(0.45, 1.25)
        t0 = f0 + rnd.randint(0, 3)
        key(s_, 1, loc=tuple(origin), scale=(0.001,) * 3); key(s_, t0 - 1, loc=tuple(origin), scale=(0.001,) * 3)
        for k in range(0, life, 2):
            p = origin + v * k * (1.0 - 0.012 * k) + Vector((0, 0, -grav * k * k))
            sc_ = min(1.0, k / 3.0) * (1.0 if k < life * 0.6 else max(0.001, 1 - (k - life * 0.6) / (life * 0.4)))
            key(s_, t0 + k, loc=tuple(p), scale=(max(sc_, 0.001),) * 3)
        interp(s_, "LINEAR"); out.append(s_)
    if ranges: vis(root, ranges)
    return root
spray_m = mat("spray", (0.8, 0.92, 1.0), 0.02, trans=0.6, coat=1.0, emit=0.8, ecol=(0.6, 0.85, 1.0))
spray_m.node_tree.nodes["Principled BSDF"].inputs["IOR"].default_value = 1.33
spray("spr_choke", CHOKE, 90, 0.05, 0.45, spray_m, rmin=0.003, rmax=0.008, seed=2, ranges=rng("choke", "cough"))
for i, cf in enumerate([c for c in COUGHS if S["coughwide"][0] <= c <= S["coughwide"][1]][::2]):
    spray(f"spr_c{i}", cf, 26, 0.035, 0.5, spray_m, life=24, rmin=0.0015, rmax=0.004, seed=10 + i, ranges=rng("coughwide"))

# ======================================================================
# 3) RENTGEN: shaffof Megan + tomoq, o'pka, miya (hiqichoq.py: build_chest)
# ======================================================================
xray_body = P.xray_material("xray_body", col=(0.35, 0.75, 1.0), strength=1.3, base=0.012)
ghosts = []
for o in mmeshes:
    g = o.copy(); g.name = o.name + "_xray"; sc.collection.objects.link(g)
    g.animation_data_clear()                                         # CLAUDE.md: nusxa asl harakatni ulashmasin
    for slot in g.material_slots: slot.link = "OBJECT"; slot.material = xray_body
    ghosts.append(g)
for g in ghosts: vis(g, XRAY_SHOTS, recursive=False)
for o in mmeshes: vis(o, ROOM_SHOTS, recursive=False)

def dome_mesh(name, a, b, h, m, parent, res=48):
    bm = bmesh.new(); rings = res // 2
    verts = [[None] * res for _ in range(rings + 1)]
    top = bm.verts.new((0, 0, h * 0.78))
    for i in range(1, rings + 1):
        r = i / rings
        for j in range(res):
            t = 2 * math.pi * j / res; x, y = r * math.cos(t), r * math.sin(t)
            z = h * (1 - r * r) ** 0.55 * (1 - 0.22 * math.exp(-(x / 0.28) ** 2)) * (1.0 + 0.08 * x)
            verts[i][j] = bm.verts.new((x * a, y * b, z))
    for j in range(res): bm.faces.new((top, verts[1][j], verts[1][(j + 1) % res]))
    for i in range(1, rings):
        for j in range(res):
            bm.faces.new((verts[i][j], verts[i + 1][j], verts[i + 1][(j + 1) % res], verts[i][(j + 1) % res]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.parent = parent
    for p in me.polygons: p.use_smooth = True
    me.materials.append(m)
    so = o.modifiers.new("sol", "SOLIDIFY"); so.thickness = a * 0.04; so.offset = 0
    return o

def build_chest(tag, parent, xr):
    """O'pkalar, yurak, diafragma, traxeya, bronxlar, qizilo'ngach — real o'lchamda (m), chest koordinatasida."""
    g = 1.6 if xr else 0.0
    lung_m = glow_mat(tag + "lung", (0.72, 0.22, 0.27), (1.0, 0.35, 0.45), 0.4, sss=0.35, base_glow=g, coat=0.5, bump=0.4, bscale=60.0)
    heart_m = glow_mat(tag + "heart", (0.5, 0.05, 0.06), (1.0, 0.15, 0.15), 0.3, sss=0.5, base_glow=g * 0.6, coat=0.7, bump=0.3)
    tr_m = glow_mat(tag + "trachea", (0.88, 0.75, 0.72), (0.8, 0.9, 1.0), 0.35, sss=0.3, base_glow=g * 0.5, coat=0.5)
    tr_m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.4
    es_m = glow_mat(tag + "esoph", (0.7, 0.25, 0.22), (1.0, 0.5, 0.35), 0.35, sss=0.3, base_glow=g * 0.4, coat=0.5)
    dia_m = glow_mat(tag + "dia", (0.55, 0.06, 0.06), (1.0, 0.12, 0.08), 0.35, sss=0.4, coat=0.6, bump=0.3)
    lungs = []
    lt = bpy.data.textures.new(tag + "lung_t", "CLOUDS"); lt.noise_scale = 0.05
    for sx in (-1, 1):
        o = sphere(f"{tag}lung{sx}", 1.0, (sx * 0.068, -0.045, 0.0), lung_m, scale=(0.058, 0.06, 0.115), sub=4)
        o.parent = parent
        d = o.modifiers.new("d", "DISPLACE"); d.texture = lt; d.strength = 0.08; d.texture_coords = "LOCAL"
        lungs.append(o)
    heart = sphere(tag + "heart", 1.0, (0.018, -0.088, -0.06), heart_m, scale=(0.042, 0.036, 0.048), sub=4); heart.parent = parent
    heart.rotation_euler = (0, R(-25), R(20))
    diaR = empty(tag + "diaR", (0, -0.045, -0.168), parent)
    dia = dome_mesh(tag + "dia", 0.145, 0.098, 0.06, dia_m, diaR)
    trach = P.tube(tag + "trachea", [(0, -0.07, 0.205), (0, -0.066, 0.13), (0, -0.06, 0.05)], 0.0085, tr_m, parent)
    for sx in (-1, 1):
        P.tube(f"{tag}bronch{sx}", [(0, -0.06, 0.052), (sx * 0.03, -0.058, 0.03), (sx * 0.058, -0.05, 0.005)], 0.0058, tr_m, parent)
    for k in range(9):
        z = 0.19 - k * 0.016
        bpy.ops.mesh.primitive_torus_add(major_radius=0.0088, minor_radius=0.0016, location=(0, -0.069 + 0.004 * k / 8, z))
        t_ = bpy.context.object; t_.name = f"{tag}ring{k}"; t_.data.materials.append(tr_m); t_.parent = parent
    larynx = cyl(tag + "larynx", 0.014, 0.03, (0, -0.074, 0.215), tr_m); larynx.parent = parent
    esoph = P.tube(tag + "esoph", [(0, -0.05, 0.25), (0, -0.045, 0.12), (0.006, -0.05, -0.05), (0.02, -0.07, -0.17)], 0.007, es_m, parent)
    return dict(lungs=lungs, heart=heart, diaR=diaR, dia=dia, lung_m=lung_m, dia_m=dia_m, tr_m=tr_m, es_m=es_m, trach=trach)

XC = build_chest("x_", chest, True)
# bo'yin: halqum + qopqoqcha (rentgenda yonadi)
ph_m = glow_mat("x_phar", (0.85, 0.5, 0.45), (1.0, 0.75, 0.4), 0.35, sss=0.3, base_glow=0.6, coat=0.5)
P.tube("x_phar", [(0, -0.075, 0.34), (0, -0.06, 0.3), (0, -0.055, 0.26), (0, -0.05, 0.245)], 0.012, ph_m, chest)
epi_x = sphere("x_epi", 1.0, (0, -0.072, 0.245), ph_m, scale=(0.009, 0.002, 0.014), sub=3); epi_x.parent = chest
epi_x.rotation_euler = (R(-15), 0, 0)
hbrain, hbrain_m = P.build_brain("hbrain", headE, size=0.074)
hbrain.location = (0, 0.11, 0.03); hbrain.rotation_euler = (R(-90), 0, 0)
vis(hbrain, XRAY_SHOTS)
XN0, XN1 = S["xneck"]; XL0, XL1 = S["xlungs"]; AL0, AL1 = S["alarm"]
val_key(ph_m, "glow", 1, 0.6); val_key(ph_m, "glow", XN0 + 4, 0.6); val_key(ph_m, "glow", XN0 + 12, 5.0); val_key(ph_m, "glow", XN1, 3.0)
val_key(XC["lung_m"], "glow", 1, 0.6); val_key(XC["lung_m"], "glow", XL0, 0.4); val_key(XC["lung_m"], "glow", XL0 + 12, 2.6)
val_key(XC["lung_m"], "glow", XL1, 1.6)
val_key(hbrain_m, "glow", 1, 0.3)
# trevoga: tomoqdan miyaga qizil impulslar, miya va o'pka qizil miltillaydi
alarm_m = P.pulse_material("alarm", (0.9, 0.15, 0.1), base_emit=0.6, pulse_col=(1.0, 0.1, 0.05), width=0.12)
_ak = (AL0 + AL1) // 2
_a = wpos(chest, _ak, (0.006, -0.07, 0.2)); _b = wpos(neckE, _ak, (0.012, 0.03, 0.04)); _c = wpos(headE, _ak, (0.01, 0.08, 0.03))
alarm_t = P.tube("alarm_nerve", [tuple(_a), tuple(_a.lerp(_b, 0.5) + Vector((0.01, 0.0, 0))), tuple(_b), tuple(_c)], 0.0018, alarm_m, None)
vis(alarm_t, [S["alarm"]])
for k in range(3):
    s0 = AL0 + 2 + k * 11
    val_key(alarm_m, "pos", s0, -0.1); val_key(alarm_m, "pos", s0 + 10, 1.15)
for f in range(AL0 + 10, AL1, 8):
    val_key(hbrain_m, "glow", f, 6.0); val_key(hbrain_m, "glow", f + 4, 1.0)
for f in range(AL0 + 14, AL1, 8):
    val_key(XC["lung_m"], "glow", f, 6.0); val_key(XC["lung_m"], "glow", f + 4, 1.5)
for m_ in (hbrain_m, XC["lung_m"]):
    em = m_.node_tree.nodes["Principled BSDF"].inputs["Emission Color"]
    base = tuple(em.default_value)
    for f, c_ in ((1, base), (AL0, base), (AL0 + 1, (1.0, 0.08, 0.04, 1)), (AL1 + 1, base)):
        em.default_value = c_; em.keyframe_insert("default_value", frame=f)
    interp(m_.node_tree, "CONSTANT", 'nodes["Principled BSDF"]')
vis(chestB, XRAY_SHOTS)

# ======================================================================
# 4) TOMOQ KESIMI (60,0,0): katta yon kesim (x = old, z = tepa, kesim tekisligi y = 0, kamera -Y da)
# ======================================================================
G0 = Vector((60, 0, 0))
cut = empty("cut", (0, 0, 0))
def gv(x, z, y=0.0): return G0 + Vector((x, y, z))
def flesh_mat(name, c0, c1, scale=6.0, glow_col=(1.0, 0.6, 0.3)):
    m = bpy.data.materials.new(name); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links; b = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord"); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = 6; L.new(tc.outputs["Object"], nz.inputs[0])
    cr = N.new("ShaderNodeValToRGB"); L.new(nz.outputs["Fac"], cr.inputs[0])
    cr.color_ramp.elements[0].color = (*c0, 1); cr.color_ramp.elements[1].color = (*c1, 1)
    L.new(cr.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.22; b.inputs["Coat Weight"].default_value = 0.8; b.inputs["Coat Roughness"].default_value = 0.08
    b.inputs["Subsurface Weight"].default_value = 0.35; b.inputs["Subsurface Scale"].default_value = 0.02
    b.inputs["Subsurface Radius"].default_value = (1.0, 0.3, 0.2)
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.35; bp.inputs["Distance"].default_value = 0.01
    L.new(nz.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs[0], b.inputs["Normal"])
    L.new(value_node(m, "glow", 0.0), b.inputs["Emission Strength"]); b.inputs["Emission Color"].default_value = (*glow_col, 1)
    return m
muc_m = flesh_mat("mucosa", (0.55, 0.12, 0.14), (0.85, 0.38, 0.38))
rim_m = flesh_mat("cut_rim", (0.42, 0.05, 0.06), (0.7, 0.18, 0.16), scale=14.0)
eso_m = flesh_mat("esoph_wall", (0.5, 0.1, 0.1), (0.78, 0.28, 0.25), scale=9.0)
tra_m = flesh_mat("trach_wall", (0.75, 0.55, 0.52), (0.95, 0.8, 0.75), scale=8.0, glow_col=(1.0, 0.25, 0.1))
cart_m = mat("cartilage", (0.93, 0.9, 0.85), 0.3, sss=0.4, sss_scale=0.01, coat=0.6)
tongue_m = flesh_mat("tongue", (0.6, 0.15, 0.17), (0.88, 0.42, 0.42), scale=40.0)
bone_c = mat("vert_bone", (0.92, 0.86, 0.74), 0.4, sss=0.2, sss_scale=0.01, coat=0.2)

def resample(pts, n):
    pts = [Vector(p) for p in pts]
    return [polyline(pts, i / (n - 1)) for i in range(n)]
def halfpipe(name, pts, radii, m, rim, n=60, ring=32, flat=1.0, thick=0.035):
    """XZ tekisligidagi yo'l bo'ylab yarim quvur (y >= 0 yarmi), kamera -Y dan ichini ko'radi"""
    P2 = resample([gv(x, z) for x, z in pts], n)
    rads = [polyline([Vector((r, 0, 0)) for r in radii], i / (n - 1)).x for i in range(n)]
    bm = bmesh.new(); rows = []
    for i, c in enumerate(P2):
        t = (P2[min(i + 1, n - 1)] - P2[max(i - 1, 0)]).normalized()
        nn = t.cross(Vector((0, 1, 0))).normalized()
        row = []
        for j in range(ring + 1):
            a = math.pi * j / ring
            row.append(bm.verts.new(c + nn * math.cos(a) * rads[i] + Vector((0, 1, 0)) * math.sin(a) * rads[i] * flat))
        rows.append(row)
    for i in range(n - 1):
        for j in range(ring):
            bm.faces.new((rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.parent = cut
    for p in me.polygons: p.use_smooth = True
    me.materials.append(m); me.materials.append(rim)
    so = o.modifiers.new("sol", "SOLIDIFY"); so.thickness = thick; so.offset = 1.0; so.material_offset_rim = 1
    so.use_rim = True
    o.modifiers.new("sub", "SUBSURF").levels = 1
    return o
# og'iz -> halqum (tepada tanglay), keyin ikkiga bo'linadi
halfpipe("oral_phar", [(0.62, 0.74), (0.35, 0.78), (0.12, 0.76), (-0.04, 0.66), (-0.05, 0.5), (-0.02, 0.4)],
         [0.13, 0.13, 0.12, 0.11, 0.1, 0.1], muc_m, rim_m, n=70)
halfpipe("nasal", [(0.5, 0.98), (0.2, 0.97), (0.02, 0.9), (-0.04, 0.8)], [0.06, 0.07, 0.07, 0.075], muc_m, rim_m, n=40)
TRA = [(0.075, 0.4), (0.09, 0.26), (0.095, 0.0), (0.09, -0.4), (0.085, -0.8)]
ESO = [(-0.07, 0.38), (-0.12, 0.22), (-0.13, -0.2), (-0.13, -0.8)]
halfpipe("trachea_cut", TRA, [0.068, 0.07, 0.07, 0.07, 0.07], tra_m, rim_m, n=60)
halfpipe("esoph_cut", ESO, [0.058, 0.055, 0.052, 0.052], eso_m, rim_m, n=60, flat=0.8)
# traxeya halqalari (yarim)
for k in range(11):
    z = 0.2 - k * 0.09; cx = polyline([Vector((x, 0, zz)) for x, zz in TRA], (0.4 - z) / 1.2).x
    arc = [tuple(gv(cx + math.cos(math.pi * j / 10) * 0.074, z, math.sin(math.pi * j / 10) * 0.074)) for j in range(11)]
    P.tube(f"tring{k}", arc, 0.012, cart_m, cut)
# hiqildoq (qalqonsimon tog'ay) va ovoz paychalari (yon kesimda)
P.tube("thyroid", [tuple(gv(0.16, 0.42)), tuple(gv(0.17, 0.33)), tuple(gv(0.15, 0.24))], 0.022, cart_m, cut)
sphere("vfold_cut", 1.0, tuple(gv(0.075, 0.3, 0.03)), mat("vfold_c", (0.92, 0.75, 0.7), 0.2, sss=0.6, sss_scale=0.01, coat=1.0),
       scale=(0.06, 0.03, 0.012), parent=None).parent = cut
# til
tongue = sphere("tongue", 1.0, tuple(gv(0.33, 0.665, 0.045)), tongue_m, scale=(0.27, 0.075, 0.085), sub=5); tongue.parent = cut
tongue.rotation_euler = (0, R(12), 0)
tb_ = sphere("tongue_base", 1.0, tuple(gv(0.13, 0.56, 0.045)), tongue_m, scale=(0.09, 0.075, 0.12), sub=4); tb_.parent = cut
# tishlar va lab (old tomonda)
tooth_m = mat("tooth", (0.95, 0.93, 0.86), 0.2, coat=0.8)
for z, rz in ((0.84, 180), (0.645, 0)):
    box(f"tooth{z}", (0.035, 0.05, 0.07), tuple(gv(0.62, z, 0.03)), tooth_m).parent = cut
lip_m = flesh_mat("lip", (0.62, 0.22, 0.24), (0.8, 0.36, 0.38))
for z in (0.88, 0.6):
    sphere(f"lip{z}", 1.0, tuple(gv(0.69, z, 0.03)), lip_m, scale=(0.05, 0.05, 0.045), sub=4).parent = cut
# umurtqalar (orqada)
for k in range(10):
    z = 0.62 - k * 0.15
    box(f"vert{k}", (0.17, 0.12, 0.11), tuple(gv(-0.33, z, 0.06)), bone_c).parent = cut
    box(f"disc{k}", (0.15, 0.1, 0.03), tuple(gv(-0.33, z - 0.075, 0.06)), mat(f"disc_m{k}", (0.7, 0.75, 0.85), 0.4, sss=0.4)).parent = cut
# orqa fon: kesilgan to'qima (qorong'i)
back = plane("cut_back", (6, 6), (0, 0, 0), mat("back_dk", (0.012, 0.014, 0.025), 0.5))
back.location = gv(0.1, 0.3, 0.6); back.rotation_euler = (R(90), 0, 0); back.parent = cut
# bosh va bo'yin kesimi (yon profil, yuz o'ngda): teri chegarasi + ichi mushak
PROF = [(-0.42, -0.9), (-0.4, -0.2), (-0.38, 0.3), (-0.48, 0.55), (-0.56, 0.9), (-0.53, 1.25), (-0.36, 1.5), (-0.05, 1.63),
        (0.3, 1.59), (0.55, 1.43), (0.68, 1.23), (0.72, 1.12), (0.86, 1.0), (0.77, 0.95), (0.78, 0.86), (0.74, 0.78),
        (0.76, 0.62), (0.7, 0.56), (0.73, 0.46), (0.62, 0.35), (0.36, 0.3), (0.26, 0.2), (0.25, -0.9)]
skin_c = flesh_mat("skin_cut", (0.78, 0.5, 0.4), (0.9, 0.62, 0.5), scale=20.0)
mus_c = flesh_mat("muscle_cut", (0.32, 0.05, 0.06), (0.55, 0.13, 0.13), scale=10.0)
bmp = bmesh.new()
fv = bmp.faces.new([bmp.verts.new(tuple(gv(x, z, 0.075))) for x, z in reversed(PROF)])
res_ = bmesh.ops.inset_individual(bmp, faces=[fv], thickness=0.035, depth=0.0)
fv.material_index = 1
ext = bmesh.ops.extrude_face_region(bmp, geom=list(bmp.faces))
for v in [g for g in ext["geom"] if isinstance(g, bmesh.types.BMVert)]: v.co.y += 0.25
slab_me = bpy.data.meshes.new("head_slab"); bmp.to_mesh(slab_me); bmp.free()
slab = bpy.data.objects.new("head_slab", slab_me); sc.collection.objects.link(slab); slab.parent = cut
slab_me.materials.append(skin_c); slab_me.materials.append(mus_c)
# ko'krak ostidagi kesim cheti (pastda qora fonga so'nadi)
# qopqoqcha (epiglottis): asosi til ildizida, ochiq = tik, yopiq = orqaga yotib traxeya kirishini berkitadi
EPI_P = gv(0.135, 0.43, 0.02)
epiP = empty("epiP", tuple(EPI_P)); epiP.parent = cut
epi_m = flesh_mat("epi_m", (0.8, 0.5, 0.45), (0.98, 0.72, 0.62), scale=12.0, glow_col=(1.0, 0.8, 0.2))
epi = sphere("epiglottis", 1.0, (-0.014, 0, 0.085), epi_m, scale=(0.02, 0.065, 0.1), sub=4); epi.parent = epiP
bme = bmesh.new(); bme.from_mesh(epi.data)              # barg shakli: uchi biroz orqaga egilgan
for v in bme.verts:
    v.co.x += -0.5 * max(0.0, v.co.z) ** 2
bme.to_mesh(epi.data); bme.free()
EPI_OPEN, EPI_SHUT = -8.0, -112.0
def epi_key(f, a): key(epiP, f, rot=(0, a, 0))
epi_key(1, EPI_OPEN)
EP0, EP1 = S["epi"]; OP0, OP1 = S["open"]; CL0, CL1 = S["close"]; ES0, ES1 = S["esoph"]; DR0, DR1 = S["drop"]
epi_key(CL0, EPI_OPEN); epi_key(EPI_CLOSE - 8, EPI_OPEN); epi_key(EPI_CLOSE + 2, EPI_SHUT - 4); epi_key(EPI_CLOSE + 5, EPI_SHUT)
epi_key(ES1 - 8, EPI_SHUT); epi_key(ES1 + 1, EPI_OPEN); epi_key(END, EPI_OPEN)
for fc in fcurves(epiP):
    for k in fc.keyframe_points: k.interpolation = "BEZIER"
# qopqoqcha yonishi: "qopqoqcha" da sariq, "yopilmay" da qizil miltillash, "berkitib" da yashil
val_key(epi_m, "glow", 1, 0.0); val_key(epi_m, "glow", EP0 + 6, 0.0); val_key(epi_m, "glow", EP0 + 16, 2.5); val_key(epi_m, "glow", EP1, 1.2)
for f in range(OP0 + 8, OP1 - 4, 12):
    val_key(epi_m, "glow", f, 3.5); val_key(epi_m, "glow", f + 6, 0.6)
val_key(epi_m, "glow", OP1, 0.0); val_key(epi_m, "glow", EPI_CLOSE, 0.0); val_key(epi_m, "glow", EPI_CLOSE + 6, 2.5)
val_key(epi_m, "glow", ES1, 0.4); val_key(epi_m, "glow", DR0, 0.0)
emc = epi_m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"]
for f, c_ in ((1, (1.0, 0.8, 0.2, 1)), (OP0, (1.0, 0.1, 0.04, 1)), (CL0, (0.2, 1.0, 0.3, 1))):
    emc.default_value = c_; emc.keyframe_insert("default_value", frame=f)
interp(epi_m.node_tree, "CONSTANT", 'nodes["Principled BSDF"]')
# traxeya kirishi: "yopilmay" va "traxeyaga" da qizil yonadi
val_key(tra_m, "glow", 1, 0.0); val_key(tra_m, "glow", OP0 + 10, 0.0); val_key(tra_m, "glow", OP0 + 20, 0.8); val_key(tra_m, "glow", OP1, 0.0)
val_key(tra_m, "glow", DR0 + 16, 0.0); val_key(tra_m, "glow", DR1 - 4, 1.2)
# suv (yutum): til ustidan halqumga, so'ng qizilo'ngachga
bolus_m = mat("bolus", (0.5, 0.78, 1.0), 0.05, trans=0.5, coat=1.0, emit=1.2, ecol=(0.35, 0.7, 1.0))
bolus_m.node_tree.nodes["Principled BSDF"].inputs["IOR"].default_value = 1.33
SWALLOW = [(0.5, 0.74), (0.3, 0.75), (0.13, 0.7), (0.01, 0.6), (-0.03, 0.47), (-0.07, 0.36), (-0.12, 0.2), (-0.13, -0.2), (-0.13, -0.8)]
TO_TRACH = [(0.5, 0.74), (0.3, 0.75), (0.13, 0.7), (0.04, 0.58), (0.06, 0.46), (0.08, 0.3)]
def bolus_obj(name, r=0.055):
    o = sphere(name, r, (0, 0, 0), bolus_m, sub=4); o.parent = cut
    d = o.modifiers.new("w", "DISPLACE"); tx = bpy.data.textures.new(name + "_t", "CLOUDS"); tx.noise_scale = 0.4
    d.texture = tx; d.strength = 0.015
    return o
def along(o, path, f0, f1, t0=0.0, t1=1.0, stretch=1.6, step=1):
    pts = [gv(x, z, 0.03) for x, z in path]
    for f in range(f0, f1 + 1, step):
        u = t0 + (t1 - t0) * ease((f - f0) / max(1, f1 - f0))
        p = polyline(pts, u); p2 = polyline(pts, min(1, u + 0.01))
        o.location = p; o.keyframe_insert("location", frame=f)
        d = (p2 - p)
        if d.length > 1e-6:
            o.rotation_euler = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_euler(); o.keyframe_insert("rotation_euler", frame=f)
def ease(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
bA = bolus_obj("bolusA")                                  # "yopilmay qolishi": suv ochiq yo'lga yaqinlashadi
along(bA, TO_TRACH, OP0, OP1, 0.0, 0.62)
key(bA, OP0, scale=(1, 1, 1.25)); key(bA, OP1, scale=(0.9, 0.9, 1.5))
vis(bA, [S["open"]])
bB = bolus_obj("bolusB")                                  # oddiy yutish: qopqoqcha ustidan qizilo'ngachga
along(bB, SWALLOW, CL0, ES1, 0.0, 1.0)
key(bB, CL0, scale=(1, 1, 1.2)); key(bB, EPI_CLOSE + 6, scale=(0.85, 0.85, 1.9)); key(bB, ES1, scale=(0.75, 0.75, 2.2))
vis(bB, rng("close", "esoph"))
bC = bolus_obj("bolusC", 0.05)                            # "adashib": asosiy suv qizilo'ngachga
along(bC, SWALLOW, DR0, DR1 + 2, 0.15, 0.62)
vis(bC, [S["drop"]])
dropC = sphere("dropC", 0.017, (0, 0, 0), bolus_m, sub=3); dropC.parent = cut      # bitta tomchi traxeyaga
DROP_PATH = [(0.02, 0.6), (0.04, 0.53), (0.065, 0.45), (0.08, 0.36), (0.09, 0.22)]
dp = [gv(x, z, 0.03) for x, z in DROP_PATH]
for f in range(DR0, DR1 + 2):
    u = 0.0 if f < DROP_SPLIT else ease((f - DROP_SPLIT) / (DR1 + 1 - DROP_SPLIT))
    if f < DROP_SPLIT:
        p = polyline([gv(x, z, 0.03) for x, z in SWALLOW], 0.15 + (0.62 - 0.15) * ease((f - DR0) / (DR1 + 2 - DR0)) - 0.02)
    else:
        p = polyline(dp, u)
    dropC.location = p; dropC.keyframe_insert("location", frame=f)
scale_vis(dropC, DROP_SPLIT - 2, DR1)
vis(cut, CUT_SHOTS)

# ======================================================================
# 5) ANATOMIYA STUDIYASI (0,60,1): katta o'pka + diafragma (x5) — havo otilishi
# ======================================================================
B0 = Vector((0, 60, 1.0))
studio = empty("studio", tuple(B0)); studio.scale = (5, 5, 5)
SC_ = build_chest("s_", studio, False)
bone_m = mat("rib", (0.92, 0.88, 0.78), 0.35, sss=0.2, sss_scale=0.005, coat=0.3)
for k in range(7):
    z = 0.12 - k * 0.04; w = 0.12 + 0.025 * math.sin(math.pi * (k + 1) / 8)
    for sx in (-1, 1):
        pts = [(sx * 0.02, 0.035, z + 0.01), (sx * w * 0.8, 0.02, z), (sx * w, -0.05, z - 0.02), (sx * w * 0.8, -0.12, z - 0.04),
               (sx * 0.035, -0.14, z - 0.035 - 0.004 * k)]
        P.tube(f"rib{k}{sx}", pts, 0.0035, bone_m, studio)
for k in range(14):
    cyl(f"vert{k}", 0.014, 0.014, (0, 0.045, 0.2 - k * 0.022), bone_m).parent = studio
BL0, BL1 = S["blast"]
dR = SC_["diaR"]; d0 = dR.location.copy()
def dia_key(f, dz, sz, lung):
    key(dR, f, loc=tuple(d0 + Vector((0, 0, dz))), scale=(1, 1, sz))
    for o in SC_["lungs"]:
        o.scale = (0.058 * (1 + 0.5 * (lung - 1)), 0.06 * (1 + 0.5 * (lung - 1)), 0.115 * lung)
        o.location.z = 0.0 + (lung - 1) * -0.05; o.keyframe_insert("scale", frame=f); o.keyframe_insert("location", frame=f)
dia_key(1, -0.03, 0.55, 1.12); dia_key(BLAST - 3, -0.03, 0.55, 1.14)                 # chuqur nafas olingan
dia_key(BLAST + 2, 0.035, 1.35, 0.84); dia_key(BLAST + 6, 0.03, 1.3, 0.86)             # keskin siqilish
dia_key(BLAST + 22, -0.02, 0.7, 1.06); dia_key(BLAST + 27, 0.035, 1.35, 0.84)          # ikkinchi zarba
dia_key(BLAST + 44, -0.02, 0.7, 1.06); dia_key(BLAST + 49, 0.035, 1.35, 0.84); dia_key(BL1, 0.03, 1.3, 0.86)
for b_ in (BLAST, BLAST + 25, BLAST + 47):
    val_key(SC_["dia_m"], "glow", b_ - 1, 0.3); val_key(SC_["dia_m"], "glow", b_ + 1, 7.0); val_key(SC_["dia_m"], "glow", b_ + 10, 0.8)
    val_key(SC_["lung_m"], "glow", b_ - 1, 0.0); val_key(SC_["lung_m"], "glow", b_ + 1, 2.5); val_key(SC_["lung_m"], "glow", b_ + 10, 0.2)
air_s = mat("air_s", (0.45, 0.8, 1.0), emit=14.0)
paths = []
for sx in (-1, 1):
    for k in range(4):
        st = (sx * (0.05 + 0.02 * k / 3), -0.045 + 0.01 * (k % 2), 0.03 - 0.03 * k)
        paths.append([st, (sx * 0.03, -0.058, 0.03), (0, -0.06, 0.052), (0, -0.064, 0.11), (0, -0.07, 0.2), (0, -0.075, 0.27), (0, -0.09, 0.36)])
for i, b_ in enumerate((BLAST, BLAST + 25, BLAST + 47)):
    flow(f"blast{i}", paths, 34, b_ - 1, b_ + 14, 7, air_s, studio, 0.006, seed=20 + i, jitter=0.002)
plane("sfloor", (14, 14), tuple(B0 + Vector((0, 0, -1.25))), mat("sfloor_m", (0.01, 0.012, 0.02), 0.4, coat=0.3))
vis(studio, STUDIO_SHOTS)
vis(bpy.data.objects["sfloor"], STUDIO_SHOTS)

# ======================================================================
# 6) TRAXEYA ICHI (30,0,0) — makro: ovoz paychalari, tomchi, sezgir nervlar (hiqichoq.py dan)
# ======================================================================
M0 = Vector((30, 0, 0))
throat = empty("throat", (0, 0, 0))
wall_t = bpy.data.materials.new("throat_wall"); wall_t.use_nodes = True
N = wall_t.node_tree.nodes; L = wall_t.node_tree.links; tb = N["Principled BSDF"]
tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sep.inputs[0])
rm = N.new("ShaderNodeMath"); rm.operation = "MULTIPLY"; rm.inputs[1].default_value = 55.0; L.new(sep.outputs["Z"], rm.inputs[0])
rsn = N.new("ShaderNodeMath"); rsn.operation = "SINE"; L.new(rm.outputs[0], rsn.inputs[0])
nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 14; L.new(tc.outputs["Object"], nz.inputs[0])
crt = N.new("ShaderNodeValToRGB"); L.new(nz.outputs["Fac"], crt.inputs[0])
crt.color_ramp.elements[0].color = (0.4, 0.06, 0.08, 1); crt.color_ramp.elements[1].color = (0.75, 0.28, 0.3, 1)
L.new(crt.outputs[0], tb.inputs["Base Color"])
tb.inputs["Roughness"].default_value = 0.25; tb.inputs["Coat Weight"].default_value = 1.0; tb.inputs["Coat Roughness"].default_value = 0.04
tb.inputs["Subsurface Weight"].default_value = 0.5; tb.inputs["Subsurface Scale"].default_value = 0.01
tb.inputs["Subsurface Radius"].default_value = (1.0, 0.3, 0.2)
bpt = N.new("ShaderNodeBump"); bpt.inputs["Strength"].default_value = 0.5; bpt.inputs["Distance"].default_value = 0.006
L.new(rsn.outputs[0], bpt.inputs["Height"]); L.new(bpt.outputs[0], tb.inputs["Normal"])
L.new(value_node(wall_t, "glow", 0.0), tb.inputs["Emission Strength"]); tb.inputs["Emission Color"].default_value = (1.0, 0.1, 0.05, 1)
bm = bmesh.new(); RES, ROWS = 48, 44; rows = []
for i in range(ROWS + 1):
    z = -0.6 + 1.5 * i / ROWS
    rr = 0.13 if z < 0.42 else 0.13 + 0.12 * min(1, (z - 0.42) / 0.2)
    row = []
    for j in range(RES):
        t = 2 * math.pi * j / RES
        flat = 0.82 if math.sin(t) > 0.6 else 1.0
        row.append(bm.verts.new(tuple(M0 + Vector((rr * math.cos(t), rr * math.sin(t) * (0.9 + 0.1 * flat), z)))))
    rows.append(row)
for i in range(ROWS):
    for j in range(RES):
        bm.faces.new((rows[i][j], rows[i][(j + 1) % RES], rows[i + 1][(j + 1) % RES], rows[i + 1][j]))
me = bpy.data.meshes.new("trachea_in"); bm.to_mesh(me); bm.free()
tin = bpy.data.objects.new("trachea_in", me); sc.collection.objects.link(tin); tin.parent = throat
for p in me.polygons: p.use_smooth = True
me.materials.append(wall_t)
fold_m = mat("vfold", (0.9, 0.72, 0.68), 0.2, sss=0.8, sss_scale=0.01, coat=1.0)
FZ = 0.5; FOLD_L = 0.21
folds = []
for sx in (-1, 1):
    piv = empty(f"fpiv{sx}", tuple(M0 + Vector((0, 0.11, FZ)))); piv.parent = throat
    f_ = sphere(f"vfold{sx}", 1.0, (sx * 0.026, -FOLD_L / 2, 0), fold_m, scale=(0.028, FOLD_L / 2, 0.014), sub=4); f_.parent = piv
    sphere(f"aryt{sx}", 0.03, (sx * 0.045, -FOLD_L - 0.01, 0.01), fold_m, scale=(1, 1, 1.3), sub=3).parent = piv
    sphere(f"vband{sx}", 1.0, (sx * 0.09, -FOLD_L / 2 + 0.01, 0.06), mat(f"vband_m{sx}", (0.75, 0.3, 0.32), 0.25, sss=0.5, sss_scale=0.01, coat=0.9),
           scale=(0.05, FOLD_L / 2 + 0.03, 0.04), sub=4).parent = piv
    folds.append((sx, piv))
OPEN = 17.0
TR0, TR1 = S["trach"]; SE0, SE1 = S["sense"]; EJ0, EJ1 = S["eject"]; FO0, FO1 = S["folds"]
for sx, piv in folds:
    def fk(f, a): key(piv, f, rot=(0, 0, sx * a))
    fk(1, OPEN); fk(EJ0, OPEN); fk(EJECT - 6, OPEN + 6); fk(EJECT + 8, OPEN + 6); fk(EJ1, OPEN)        # yo'talda keng ochiladi
    fk(FO0, OPEN); fk(FCLOSE - 1, OPEN); fk(FCLOSE + 2, -0.8); fk(FCLOSE + 4, 0.5); fk(FCLOSE + 6, 0.0)
    for f in range(FCLOSE + 8, END, 3): fk(f, 0.35 * (1 if (f // 3) % 2 else -1))                   # yopiq, qaltiraydi
    fk(END, 0.0)
    key(piv, FCLOSE + 10, loc=tuple(M0 + Vector((0, 0.11, FZ)))); key(piv, FCLOSE + 30, loc=tuple(M0 + Vector((0, 0.11, FZ + 0.01))))
    key(piv, END, loc=tuple(M0 + Vector((0, 0.11, FZ + 0.008))))
# tomchi: tepadan paychalar orasidan tushadi -> devorga yopishadi -> havo bilan tepaga uloqtiriladi
drop_m2 = mat("drop_t", (0.55, 0.8, 1.0), 0.02, trans=0.75, coat=1.0, emit=0.6, ecol=(0.4, 0.75, 1.0))
drop_m2.node_tree.nodes["Principled BSDF"].inputs["IOR"].default_value = 1.33
tdrop = sphere("tdrop", 0.03, (0, 0, 0), drop_m2, sub=4); tdrop.parent = throat
def dk(f, p, s=(1, 1, 1)): key(tdrop, f, loc=tuple(M0 + Vector(p)), scale=s)
dk(TR0, (0.0, -0.02, 0.95), (0.9, 0.9, 1.3)); dk(DROP_IN - 6, (0.0, -0.01, 0.62), (0.85, 0.85, 1.5))
dk(DROP_IN, (0.0, 0.0, 0.5), (0.7, 0.7, 1.8)); dk(TR1, (0.0, -0.02, 0.0), (0.85, 0.85, 1.5))
WALLP = (0.0, -0.106, 0.22)
dk(SE0, (0.0, -0.08, 0.3), (1, 1, 1.3)); dk(TOUCH, WALLP, (1.25, 0.6, 1.0)); dk(TOUCH + 3, WALLP, (1.1, 0.7, 1.05)); dk(SE1, WALLP, (1.15, 0.65, 1.0))
dk(EJ0, WALLP, (1.15, 0.65, 1.0)); dk(EJECT - 8, WALLP, (1.15, 0.65, 1.0)); dk(EJECT - 4, (0.0, -0.06, 0.32), (0.8, 0.8, 1.6))
dk(EJECT, (0.0, -0.01, 0.5), (0.7, 0.7, 1.9)); dk(EJECT + 8, (0.0, 0.0, 0.95), (0.7, 0.7, 1.9)); dk(EJ1, (0.0, 0.0, 1.3))
interp(tdrop, "LINEAR", "location")
vis(tdrop, rng("trach", "sense", "eject"))
# sezgir nervlar: devor ostida sariq tolalar, tomchi tekkanda impuls
nerve_m = P.pulse_material("t_nerve", (0.95, 0.8, 0.25), base_emit=0.25, pulse_col=(1.0, 0.85, 0.3), width=0.1)
rs = random.Random(4); nerves = []
A_W = math.atan2(WALLP[1] / 0.95, WALLP[0])           # tomchi turgan joy (devor burchagi)
def on_wall(a, z, rr=0.122): return tuple(M0 + Vector((rr * math.cos(a), rr * math.sin(a) * 0.95, z)))
for k in range(14):                                     # tomchidan har tomonga tarqaluvchi tarmoq (devor sirtida)
    th = 2 * math.pi * k / 14 + rs.uniform(-0.2, 0.2); L_ = rs.uniform(0.12, 0.22)
    pts = []
    for s_i in range(7):
        t = s_i / 6; wig = math.sin(t * 7 + k) * 0.012
        da = (math.cos(th) * L_ * t + wig * math.sin(th)) / 0.122; dz = math.sin(th) * L_ * t - wig * math.cos(th)
        pts.append(on_wall(A_W + da, WALLP[2] + dz))
    nerves.append(P.tube(f"tnerve{k}", pts, 0.0016, nerve_m, throat))
    if k % 2 == 0:                                      # shoxcha
        m_ = rs.randint(2, 4); th2 = th + rs.choice((-1, 1)) * 0.7
        p0 = pts[m_]; a0_ = math.atan2((p0[1] - M0.y) / 0.95, p0[0] - M0.x); z0_ = p0[2]
        br = [on_wall(a0_ + math.cos(th2) * 0.06 * t / 0.122, z0_ + math.sin(th2) * 0.06 * t) for t in (0, 0.5, 1.0)]
        nerves.append(P.tube(f"tnerveb{k}", br, 0.0011, nerve_m, throat))
val_key(nerve_m, "pos", 1, -0.2); val_key(nerve_m, "glow", 1, 0.25)
for k, f in enumerate((TOUCH, TOUCH + 9, TOUCH + 18)):
    val_key(nerve_m, "pos", f, -0.05); val_key(nerve_m, "pos", f + 9, 1.2)
val_key(nerve_m, "glow", TOUCH, 0.25); val_key(nerve_m, "glow", TOUCH + 4, 3.0); val_key(nerve_m, "glow", SE1, 2.0)
for n_ in nerves: vis(n_, [S["sense"]])
val_key(wall_t, "glow", 1, 0.0); val_key(wall_t, "glow", DROP_IN, 0.0); val_key(wall_t, "glow", DROP_IN + 2, 0.6); val_key(wall_t, "glow", TR1, 0.1)
val_key(wall_t, "glow", SE0, 0.0); val_key(wall_t, "glow", TOUCH + 6, 0.0); val_key(wall_t, "glow", SE1, 0.35); val_key(wall_t, "glow", EJ0, 0.0)
# havo oqimi (yo'tal): pastdan tepaga, tomchini olib ketadi; paychalar yopiq bo'lganda ularga bosim
air_t = mat("air_t", (0.5, 0.85, 1.0), emit=6.0)
up = []
for k in range(12):
    a = 2 * math.pi * k / 12; rr = 0.08
    up.append([tuple(M0 + Vector((rr * math.cos(a), rr * math.sin(a), -0.5))), tuple(M0 + Vector((rr * 0.3 * math.cos(a), rr * 0.3 * math.sin(a), FZ))),
               tuple(M0 + Vector((rr * 1.4 * math.cos(a), rr * 1.4 * math.sin(a), 1.0)))])
flow("tair", up, 70, EJECT - 22, EJ1, 10, air_t, throat, 0.009, seed=11, jitter=0.02)
press = []
for k in range(10):
    a = 2 * math.pi * k / 10; rr = 0.07
    press.append([tuple(M0 + Vector((rr * math.cos(a), rr * math.sin(a), -0.3))), tuple(M0 + Vector((rr * 0.6 * math.cos(a), rr * 0.6 * math.sin(a), FZ - 0.03)))])
flow("tpress", press, 30, FCLOSE + 6, END, 14, air_t, throat, 0.008, seed=12, jitter=0.02)
bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.04, location=tuple(M0 + Vector((0, 0, FZ + 0.02))))
ring = bpy.context.object; ring.name = "shock"; ring.data.materials.append(mat("shock_m", (0.6, 0.9, 1.0), emit=12.0)); ring.parent = throat
for f, s in ((EJECT, 0.02), (EJECT + 10, 0.2)): key(ring, f, scale=(s, s, s * 0.6))
vis(throat, THROAT_SHOTS)
vis(ring, [(EJECT, EJECT + 9)])
vis(room, ROOM_SHOTS)

# bola ob'ektlar uchun alohida ko'rinish: otasidan KEYIN (CLAUDE.md: vis recursive bolalarni qayta yozadi)
vis(bA, [S["open"]]); vis(bB, rng("close", "esoph")); vis(bC, [S["drop"]]); scale_vis(dropC, DROP_SPLIT - 2, DR1)
vis(tdrop, rng("trach", "sense", "eject"))
for n_ in nerves: vis(n_, [S["sense"]])
vis(ring, [(EJECT, EJECT + 9)])

# ======================================================================
# 7) KAMERALAR
# ======================================================================
HO0, HO1 = S["hook"]; CH0, CH1 = S["choke"]; CO0, CO1 = S["cough"]; SW0, SW1 = S["swallow"]
CW0, CW1 = S["coughwide"]; MU0, MU1 = S["mute"]
chestT = empty("chestT", (0, 0, 1.12))
# 1 ilgak: poldan keng plan, push-in
hookT = empty("hookT", (0, 0, 1.2))
c = shot_cam("hook", (0, 0, 0), hookT, 16, 3.5, focus=faceT)
path_keys(c, ((HO0, (0.75, -2.0, 0.28)), (HO1, (0.42, -1.45, 0.42))))
# 2 bo'g'ilish: yuzga crash zoom
c = shot_cam("choke", (0, 0, 0), faceT, 20, 2.2, focus=faceT)
lens_keys(c, ((CH0, 22), (CHOKE - 2, 26), (CHOKE + 2, 55), (CH1, 62)))
path_keys(c, ((CH0, (0.3, -1.4, 1.38)), (CH1, (0.2, -1.2, 1.45))))
shake(c, CHOKE, CHOKE + 14, 0.03, 2)
# 3 yo'tal: keng, past burchak
c = shot_cam("cough", (0, 0, 0), chestT, 18, 3.5, focus=faceT)
path_keys(c, ((CO0, (0.95, -1.6, 0.45)), (CO1, (0.75, -1.35, 0.55))))
for k, cf in enumerate([x for x in COUGHS if CO0 <= x <= CO1]): shake(c, cf, cf + 6, 0.02, 30 + k)
# 4 rentgen bo'yin: tez aylanma
neckT = empty("neckT", (0, -0.065, 0.25), chest)
c = shot_cam("xneck", (0, 0, 0), neckT, 34, 4.0, focus=neckT)
for f in range(XN0, XN1 + 1, 2):
    t = (f - XN0) / (XN1 - XN0); a = R(-40 + 40 * t); rr = 1.0 - 0.2 * t
    p0 = wpos(neckT, f); key(c, f, loc=tuple(p0 + Vector((rr * math.sin(a), -rr * math.cos(a), 0.05))))
interp(c, "LINEAR", "location")
# 5 kesim: qopqoqchaga crash zoom
epiT = empty("epiT", tuple(EPI_P + Vector((0, 0, 0.05))))
c = shot_cam("epi", (0, 0, 0), epiT, 24, 4.0, focus=epiT)
lens_keys(c, ((EP0, 16), (EP0 + 5, 18), (EP0 + 9, 30), (EP1, 34)))
path_keys(c, ((EP0, tuple(gv(0.45, 0.65, -1.9))), (EP1, tuple(gv(0.35, 0.58, -1.7)))))
shake(c, EP0 + 9, EP0 + 18, 0.02, 5)
# 6 ochiq qoladi: sekin push-in, biroz yon tomondan
opT = empty("opT", tuple(gv(0.08, 0.48, 0.03)))
c = shot_cam("open", (0, 0, 0), opT, 30, 4.0, focus=opT)
path_keys(c, ((OP0, tuple(gv(0.5, 0.75, -1.3))), (OP1, tuple(gv(0.38, 0.62, -0.95)))))
# 7 xotirjam qultum: bo'yin va yuzga yaqin
neckF = empty("neckF", (0, -0.03, 0.1), headE)          # iyak va tomoq
c = shot_cam("swallow", (0, 0, 0), neckF, 55, 2.0, focus=neckF)
path_keys(c, ((SW0, (-0.6, -0.95, 1.38)), (SW1, (-0.45, -0.8, 1.42))))
# 8 qopqoqcha yopiladi
clT = empty("clT", tuple(gv(0.04, 0.47, 0.03)))
c = shot_cam("close", (0, 0, 0), clT, 30, 4.5, focus=clT)
path_keys(c, ((CL0, tuple(gv(-0.15, 0.65, -1.35))), (CL1, tuple(gv(-0.05, 0.55, -1.2)))))
shake(c, EPI_CLOSE + 2, EPI_CLOSE + 10, 0.012, 8)
# 9 qizilo'ngach bo'ylab pastga ergashish
esT = empty("esT", (0, 0, 0))
for f in range(ES0, ES1 + 1, 2):
    sc.frame_set(f); key(esT, f, loc=tuple(bB.matrix_world.translation + Vector((0.06, 0, 0.05))))
c = shot_cam("esoph", (0, 0, 0), esT, 28, 4.0, focus=esT)
for f in range(ES0, ES1 + 1, 4):
    sc.frame_set(f); p = esT.location.copy(); key(c, f, loc=tuple(p + Vector((0.55, -1.25, 0.25))))
# 10 tomchi ajraladi: sekin, yaqin
drT = empty("drT", tuple(gv(0.05, 0.5, 0.03)))
c = shot_cam("drop", (0, 0, 0), drT, 34, 3.5, focus=drT)
path_keys(c, ((DR0, tuple(gv(0.3, 0.65, -1.15))), (DR1, tuple(gv(0.22, 0.52, -0.95)))))
# 11 traxeya ichi: tepadan pastga — tomchi paychalar orasidan tushadi
tT = empty("tT", tuple(M0 + Vector((0, 0, FZ - 0.05))))
c = shot_cam("trach", (0, 0, 0), tT, 18, 8.0, focus=tT, clip=0.001)
path_keys(c, ((TR0, tuple(M0 + Vector((0.02, -0.04, 0.88)))), (TR1, tuple(M0 + Vector((0.0, -0.02, 0.74))))))
shake(c, DROP_IN, DROP_IN + 10, 0.01, 11)
# 12 rentgen ko'krak: o'pka atrofida aylanma
lungT = empty("lungT", (0, -0.05, 0.02), chest)
c = shot_cam("xlungs", (0, 0, 0), lungT, 32, 5.6, focus=lungT)
for f in range(XL0, XL1 + 1, 2):
    a = R(40 - 40 * (f - XL0) / (XL1 - XL0)); rr = 0.9 - 0.12 * (f - XL0) / (XL1 - XL0)
    key(c, f, loc=(rr * math.sin(a), -rr * math.cos(a), 1.32))
interp(c, "LINEAR", "location")
# 13 sezgir nervlar: traxeya ichida, devorga qarab
nvT = empty("nvT", tuple(M0 + Vector(WALLP) + Vector((0, 0, -0.06))))
c = shot_cam("sense", (0, 0, 0), nvT, 20, 6.0, focus=nvT, clip=0.001)
path_keys(c, ((SE0, tuple(M0 + Vector((0.04, 0.06, 0.38)))), (SE1, tuple(M0 + Vector((0.03, 0.04, 0.3))))))
shake(c, TOUCH, TOUCH + 8, 0.006, 13)
# 14 trevoga: rentgen, bo'yin-bosh yonidan
alT = empty("alT", (0, 0, 0)); key(alT, AL0, loc=tuple(_a.lerp(_c, 0.35))); key(alT, AL1, loc=tuple(_a.lerp(_c, 0.65)))
c = shot_cam("alarm", (0, 0, 0), alT, 30, 5.0, focus=alT)
path_keys(c, ((AL0, tuple(_a.lerp(_c, 0.35) + Vector((0.62, -0.5, -0.05)))), (AL1, tuple(_a.lerp(_c, 0.65) + Vector((0.48, -0.42, 0.02))))))
for f in range(AL0 + 10, AL1, 8): shake(c, f, f + 4, 0.006, 140 + f)
# 15 studiya: havo otiladi — pastdan oldindan, kuchli silkinish
blT = empty("blT", tuple(B0 + Vector((0, -0.3, 0.2))))
c = shot_cam("blast", (0, 0, 0), blT, 24, 5.6, focus=blT)
path_keys(c, ((BL0, tuple(B0 + Vector((1.9, -2.7, -0.4)))), (BL1, tuple(B0 + Vector((1.2, -2.2, 0.1))))))
lens_keys(c, ((BL0, 22), (BLAST - 1, 24), (BLAST + 3, 30), (BL1, 32)))
for b_ in (BLAST, BLAST + 25, BLAST + 47): shake(c, b_, b_ + 12, 0.07, b_)
# 16 traxeya ichi: pastdan tepaga — tomchi uloqtiriladi
ejT = empty("ejT", tuple(M0 + Vector((0, 0, FZ + 0.05))))
c = shot_cam("eject", (0, 0, 0), ejT, 18, 8.0, focus=ejT, clip=0.001)
path_keys(c, ((EJ0, tuple(M0 + Vector((0.05, -0.06, 0.02)))), (EJ1, tuple(M0 + Vector((0.03, -0.03, 0.16))))))
shake(c, EJECT, EJECT + 14, 0.015, 16)
# 17 qattiq yo'tal: past burchak 16 mm
c = shot_cam("coughwide", (0, 0, 0), hookT, 16, 3.5, focus=faceT)
path_keys(c, ((CW0, (-0.55, -1.75, 0.3)), (CW1, (-0.35, -1.35, 0.4))))
for k, cf in enumerate([x for x in COUGHS if CW0 <= x <= CW1]): shake(c, cf, cf + 7, 0.03, 170 + k)
# 18 gapira olmaydi: yuzga yaqin, sekin push-in
c = shot_cam("mute", (0, 0, 0), faceT, 45, 2.0, focus=faceT)
path_keys(c, ((MU0, (0.4, -1.1, 1.42)), (MU1, (0.26, -0.82, 1.46))))
for k, cf in enumerate([x for x in COUGHS if MU0 <= x <= MU1]): shake(c, cf, cf + 6, 0.012, 180 + k)
# 19 paychalar yopiladi: tepadan
foT = empty("foT", tuple(M0 + Vector((0, -0.02, FZ))))
c = shot_cam("folds", (0, 0, 0), foT, 20, 8.0, focus=foT, clip=0.001)
path_keys(c, ((FO0, tuple(M0 + Vector((0.03, -0.06, 0.82)))), (FO1, tuple(M0 + Vector((0.01, -0.03, 0.7))))))
shake(c, FCLOSE, FCLOSE + 12, 0.012, 19)
for f, n in SHOTS:
    sc.timeline_markers.new(n, frame=f).camera = CAMS[n]
sc.camera = CAMS["hook"]

# ======================================================================
# 8) YORUG'LIK
# ======================================================================
w = bpy.data.worlds.new("world"); sc.world = w; w.use_nodes = True
N = w.node_tree.nodes; L = w.node_tree.links
out = N["World Output"]; N.remove(N["Background"])
tcw = N.new("ShaderNodeTexCoord")
mpw = N.new("ShaderNodeMapping"); mpw.inputs["Rotation"].default_value = (0, 0, R(200)); L.new(tcw.outputs["Generated"], mpw.inputs[0])
env = N.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(PH + "kloofendal_48d_partly_cloudy_puresky.hdr"); L.new(mpw.outputs[0], env.inputs[0])
bg_sky = N.new("ShaderNodeBackground"); L.new(env.outputs[0], bg_sky.inputs[0])
bg_dk = N.new("ShaderNodeBackground"); bg_dk.inputs[0].default_value = (0.003, 0.008, 0.02, 1)
a1 = N.new("ShaderNodeAddShader"); L.new(bg_sky.outputs[0], a1.inputs[0]); L.new(bg_dk.outputs[0], a1.inputs[1]); L.new(a1.outputs[0], out.inputs["Surface"])
for f, n in SHOTS:
    s1, s2 = (1.0, 0.0) if n in ROOM_N else (0.0, 1.0)
    for bgn, v in ((bg_sky, s1), (bg_dk, s2)):
        bgn.inputs[1].default_value = v; bgn.inputs[1].keyframe_insert("default_value", frame=f)
interp(w.node_tree, "CONSTANT")
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sc.collection.objects.link(sun)
sun.data.angle = R(2.0); sun.data.color = (1.0, 0.9, 0.78); sun.rotation_euler = (R(62), 0, R(160))
for f, e in lights_for(ROOM_SHOTS, 4.5): sun.data.energy = e; sun.data.keyframe_insert("energy", frame=f)
interp(sun.data, "CONSTANT")
area("win_key", (1.3, WY - 0.3, 1.6), 1.4, (0.92, 0.96, 1.0), lights_for(ROOM_SHOTS, 260.0), target=faceT, shape=(1.4, 1.4))
area("face_fill", (-0.9, -1.5, 1.8), 0.9, (1.0, 0.9, 0.8), lights_for(ROOM_SHOTS, 70.0), target=faceT)
area("face_rim", (-0.8, 1.2, 2.1), 0.6, (1.0, 0.82, 0.62), lights_for(ROOM_SHOTS, 90.0), target=faceT)
area("ceil_bounce", (0, -0.6, 2.75), 2.5, (1.0, 0.93, 0.85), lights_for(ROOM_SHOTS, 120.0), target=chestT)
# rentgen
area("x_rim", (-0.8, 0.4, 2.0), 0.8, (0.3, 0.6, 1.0), lights_for(XRAY_SHOTS, 40.0), target=faceT)
area("x_key", (0.6, -0.9, 1.6), 0.5, (1.0, 0.9, 0.9), lights_for(XRAY_SHOTS, 12.0), target=chestT)
# tomoq kesimi
cutT = empty("cutT", tuple(gv(0.1, 0.35, 0.05)))
area("c_key", tuple(gv(1.2, 1.4, -1.6)), 1.2, (1.0, 0.92, 0.86), lights_for(CUT_SHOTS, 220.0), target=cutT)
area("c_fill", tuple(gv(-1.4, 0.0, -1.4)), 1.2, (0.55, 0.7, 1.0), lights_for(CUT_SHOTS, 90.0), target=cutT)
area("c_rim", tuple(gv(-0.6, 1.6, 0.9)), 1.0, (1.0, 0.55, 0.45), lights_for(CUT_SHOTS, 160.0), target=cutT)
# studiya
area("s_key", tuple(B0 + Vector((-1.8, -2.0, 1.6))), 1.4, (1.0, 0.92, 0.88), lights_for(STUDIO_SHOTS, 260.0), target=blT)
area("s_rim", tuple(B0 + Vector((1.8, 1.6, 1.2))), 1.4, (0.3, 0.6, 1.0), lights_for(STUDIO_SHOTS, 600.0), target=blT)
area("s_rim2", tuple(B0 + Vector((-1.6, 1.4, -0.4))), 1.0, (1.0, 0.45, 0.4), lights_for(STUDIO_SHOTS, 300.0), target=blT)
area("s_low", tuple(B0 + Vector((0.6, -2.2, -1.1))), 1.0, (1.0, 0.9, 0.85), lights_for(STUDIO_SHOTS, 160.0), target=blT)
# traxeya ichi: kamera yonidagi "endoskop" chirog'i
for n_, (a_, b_) in zip(THROAT_N, THROAT_SHOTS):
    cam = CAMS[n_]
    l = area(f"t_scope_{n_}", (0, 0, 0), 0.06, (1.0, 0.88, 0.8), [(1, 0), (a_, 2.0), (b_ + 1, 0)])
    cl_ = l.constraints.new("COPY_TRANSFORMS"); cl_.target = cam
    l.visible_camera = False
point("t_top", tuple(M0 + Vector((0, 0, 1.2))), 0.1, (1.0, 0.7, 0.6), lights_for(THROAT_SHOTS, 4.0)).visible_camera = False
point("t_low", tuple(M0 + Vector((0, 0, -0.45))), 0.1, (0.6, 0.8, 1.0), lights_for(THROAT_SHOTS, 2.0)).visible_camera = False
point("t_shock", tuple(M0 + Vector((0, 0, FZ))), 0.05, (0.5, 0.85, 1.0), [(1, 0), (EJECT, 5.0), (EJECT + 3, 1.5), (EJECT + 10, 0)], const=False).visible_camera = False

# ======================================================================
# 9) RENDER
# ======================================================================
r = sc.render
r.engine = "CYCLES"; sc.cycles.device = "CPU"
sc.cycles.samples = int(os.environ.get("SAMPLES", 8)); sc.cycles.use_adaptive_sampling = True
sc.cycles.use_denoising = True; sc.cycles.max_bounces = 6; sc.cycles.transparent_max_bounces = 16; sc.cycles.transmission_bounces = 6
sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
r.use_motion_blur = True; r.motion_blur_shutter = 0.5; r.motion_blur_position = "START"
r.resolution_x, r.resolution_y = 1080, 1920; r.resolution_percentage = int(os.environ.get("PCT", 40))
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Punchy"; sc.view_settings.exposure = -0.1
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
