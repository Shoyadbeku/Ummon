# Yolg'iz qarsak — Zack D. Films uslubida 39.45 s video (947 kadr, 24 fps, 9:16) + logo kartasi (montaj.sh).
# Ovoz: foydalanuvchining o'zbekcha ovozi (Whisper bilan matnga o'girilgan, STORYBOARD.md).
# Asos: zack_test/kino/kino.py (kinozal, ko'cha/uy, yotoqxona) + mixchar.py.
# Assetlar: zack_test/tools/get_qarsak.sh
# Render: OUT=/tmp/claude-0/frames/ SAMPLES=8 PCT=40 /tmp/claude-0/bvenv/bin/python -I zack_test/qarsak/qarsak.py --render
# Sinov:  FRAMES=20,80,230,700,860 PCT=35 OUT=/tmp/claude-0/test/ ... --render
# Qarsak kadrlari (tovush uchun): EVENTS=/tmp/claude-0/qarsak_events.json
#
# Joylar (dunyo koordinatasi):
#   KINOZAL   — (0,0,0) atrofi; ekran -Y da, qatorlar +Y ga ko'tariladi, tomoshabinlar -Y ga qaraydi.
#   KO'CHA    — yo'l x=60 bo'ylab (Y o'qi); uy fasadi x=66 (eshik y=0).
#   YOTOQXONA — uy ichida, x 66.2..71, y -6..-1.8 (karavot boshi +X da).
#   OSHXONA   — alohida xona, x 98..104, y -3..3.
import bpy, math, sys, os, random, json
HERE = os.path.dirname(os.path.abspath(__file__))
ZT = os.path.dirname(HERE)
sys.path.insert(0, ZT)
from mathutils import Vector, Matrix, Euler
import mixchar as mc

R = math.radians
OUT = os.environ.get("OUT", "/tmp/claude-0/frames/")
PH = os.environ.get("PH_DIR", "/tmp/claude-0/assets/ph/")
BK = os.environ.get("BK_DIR", "/tmp/claude-0/assets/bk/")
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = 24
END = 947
sc.frame_start, sc.frame_end = 1, END

# ---------------- kadrlar (ovoz so'zlariga bog'langan, STORYBOARD.md) ----------------
SHOTS = [(1, "hook"), (55, "alone"), (107, "rub"), (151, "rubhands"), (188, "xato"), (209, "wave"), (291, "three"),
         (333, "step1"), (421, "eyes"), (453, "stare"), (492, "follow"), (561, "every"), (630, "park"), (657, "eat"),
         (694, "sleep"), (719, "night"), (790, "ear"), (869, "wait"), (897, "answer")]
S = {}
for i, (f, n) in enumerate(SHOTS):
    S[n] = (f, (SHOTS[i + 1][0] - 1) if i + 1 < len(SHOTS) else END)
def rng(*names): return [S[n] for n in names]
CINEMA = rng("hook", "alone", "rub", "rubhands", "xato", "wave", "three", "step1", "eyes", "stare")
STREET = rng("follow", "every", "park")
KITCHEN = rng("eat")
BEDROOM = rng("sleep", "night", "ear", "wait", "answer")
EAR_CLAP = 854                                   # "qarsak" so'zi 35.52 s

# ---------------- yordamchilar (kino.py dan) ----------------
def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None); sc.collection.objects.link(o); o.location = loc; o.parent = parent; return o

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

def mat(name, col, rough=0.5, metal=0.0, emit=0.0, alpha=1.0, coat=0.0, sheen=0.0, emit_col=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal; b.inputs["Alpha"].default_value = alpha
    b.inputs["Coat Weight"].default_value = coat; b.inputs["Sheen Weight"].default_value = sheen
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
        bv = o.modifiers.new("bv", "BEVEL"); bv.width = bevel; bv.segments = 3
        for p in o.data.polygons: p.use_smooth = True
        o.modifiers.new("wn", "WEIGHTED_NORMAL")
    if parent: o.parent = parent
    return o

def cyl(name, r, depth, loc, m, rot=(0, 0, 0), parent=None, verts=32):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=(0, 0, 0))
    o = bpy.context.object; o.name = name; o.data.materials.append(m)
    o.location = loc; o.rotation_euler = [R(a) for a in rot]
    for p in o.data.polygons: p.use_smooth = True
    if parent: o.parent = parent
    return o

def plane(name, size, loc, m, rot=(0, 0, 0), parent=None):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0)); o = bpy.context.object
    o.name = name; o.scale = (size[0], size[1], 1); bpy.ops.object.transform_apply(scale=True)
    o.location = loc; o.rotation_euler = [R(a) for a in rot]; o.data.materials.append(m)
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

def noisy(o, strength=0.05, scale=0.5):
    t = bpy.data.textures.new(o.name + "_n", "CLOUDS"); t.noise_scale = scale
    d = o.modifiers.new("d", "DISPLACE"); d.texture = t; d.strength = strength; d.texture_coords = "LOCAL"
    d.show_viewport = False
    return o

def area(name, loc, size, col, keys, target=None, shape=None, cam_vis=False, linear=False):
    l = bpy.data.objects.new(name, bpy.data.lights.new(name, "AREA")); sc.collection.objects.link(l)
    l.data.size = size; l.data.color = col; l.location = loc
    if shape: l.data.shape = "RECTANGLE"; l.data.size, l.data.size_y = shape
    for f, e in keys: l.data.energy = e; l.data.keyframe_insert("energy", frame=f)
    interp(l.data, "LINEAR" if linear else "CONSTANT")
    l.visible_camera = cam_vis
    if target is not None:
        t = l.constraints.new("TRACK_TO"); t.target = target; t.track_axis = "TRACK_NEGATIVE_Z"; t.up_axis = "UP_Y"
    return l

def point(name, loc, r, col, keys):
    l = bpy.data.objects.new(name, bpy.data.lights.new(name, "POINT")); sc.collection.objects.link(l)
    l.data.shadow_soft_size = r; l.data.color = col; l.location = loc; l.visible_camera = False
    for f, e in keys: l.data.energy = e; l.data.keyframe_insert("energy", frame=f)
    interp(l.data, "CONSTANT")
    return l

def spot(name, loc, target, col, keys, angle=50, blend=0.6, r=0.05):
    l = bpy.data.objects.new(name, bpy.data.lights.new(name, "SPOT")); sc.collection.objects.link(l)
    l.data.spot_size = R(angle); l.data.spot_blend = blend; l.data.color = col; l.location = loc
    l.data.shadow_soft_size = r; l.visible_camera = False
    for f, e in keys: l.data.energy = e; l.data.keyframe_insert("energy", frame=f)
    interp(l.data, "CONSTANT")
    t = l.constraints.new("TRACK_TO"); t.target = target; t.track_axis = "TRACK_NEGATIVE_Z"; t.up_axis = "UP_Y"
    return l

def lights_for(ranges, energy):
    keys = [(1, 0)]
    for a, b in ranges: keys += [(a, energy), (b + 1, 0)]
    return keys

def ease(t): return t * t * (3 - 2 * t)
def V(*a): return Vector(a)
def lerp(a, b, t): return a + (b - a) * t
def join(parts, name):
    for p in parts:
        bpy.context.view_layer.objects.active = p
        for m in list(p.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.ops.object.select_all(action="DESELECT")
    for p in parts: p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    o = bpy.context.object; o.name = name
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return o

# ======================================================================
# 1) KINOZAL (film tugagan: zal chiroqlari yoniq, ekranda titrlar)
# ======================================================================
cin = []
def C_(o): cin.append(o); return o
ROW_D, ROW_H = 1.0, 0.3
NROW = 7
SEAT_X = [round(-5.58 + 0.62 * i, 2) for i in range(14)]
AISLE_X0, AISLE_X1 = 2.85, 4.6
HALL_X0, HALL_X1, HALL_Y0, HALL_Y1, HALL_Z = -6.4, 4.6, -10.0, 7.6, 7.5
def row_y(r): return r * ROW_D
def row_z(r): return r * ROW_H

wall_c = pbr("cin_wall", "painted_plaster_wall", 0.5, tint=(0.07, 0.12, 0.32))
carpet = mat("carpet", (0.035, 0.035, 0.045), 0.95)
noise_t = carpet.node_tree.nodes.new("ShaderNodeTexNoise"); noise_t.inputs["Scale"].default_value = 300
bmp = carpet.node_tree.nodes.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = 0.3
carpet.node_tree.links.new(noise_t.outputs["Fac"], bmp.inputs["Height"])
carpet.node_tree.links.new(bmp.outputs[0], carpet.node_tree.nodes["Principled BSDF"].inputs["Normal"])
C_(box("cin_floor0", (HALL_X1 - HALL_X0, 10.0 + ROW_D * 0.5, 0.1), ((HALL_X0 + HALL_X1) / 2, HALL_Y0 + (10 + 0.5) / 2, -0.05), carpet))
for r in range(1, NROW):
    C_(box(f"cin_step{r}", (HALL_X1 - HALL_X0, ROW_D, row_z(r)), ((HALL_X0 + HALL_X1) / 2, row_y(r), row_z(r) / 2), carpet))
C_(box("cin_stepTop", (HALL_X1 - HALL_X0, HALL_Y1 - row_y(NROW - 1) - 0.5, row_z(NROW - 1)),
       ((HALL_X0 + HALL_X1) / 2, (row_y(NROW - 1) + 0.5 + HALL_Y1) / 2, row_z(NROW - 1) / 2), carpet))
led = mat("led", (1.0, 0.86, 0.6), emit=12.0)
for r in range(1, NROW):
    C_(box(f"led{r}", (AISLE_X1 - AISLE_X0 - 0.1, 0.025, 0.02), ((AISLE_X0 + AISLE_X1) / 2, row_y(r) - 0.5 + 0.015, row_z(r) + 0.005), led))
    C_(box(f"ledS{r}", (0.025, ROW_D, 0.015), (AISLE_X0 + 0.05, row_y(r), row_z(r) + 0.008), led))
C_(box("cin_wallL", (0.2, HALL_Y1 - HALL_Y0, HALL_Z), (HALL_X0 - 0.1, (HALL_Y0 + HALL_Y1) / 2, HALL_Z / 2), wall_c))
C_(box("cin_wallR", (0.2, HALL_Y1 - HALL_Y0, HALL_Z), (HALL_X1 + 0.1, (HALL_Y0 + HALL_Y1) / 2, HALL_Z / 2), wall_c))
C_(box("cin_wallB", (HALL_X1 - HALL_X0, 0.2, HALL_Z), ((HALL_X0 + HALL_X1) / 2, HALL_Y1 + 0.1, HALL_Z / 2), wall_c))
C_(box("cin_wallF", (HALL_X1 - HALL_X0, 0.2, HALL_Z), ((HALL_X0 + HALL_X1) / 2, HALL_Y0 - 0.1, HALL_Z / 2), mat("blackwall", (0.01, 0.01, 0.012), 0.9)))
C_(box("cin_ceil", (HALL_X1 - HALL_X0, HALL_Y1 - HALL_Y0, 0.2), ((HALL_X0 + HALL_X1) / 2, (HALL_Y0 + HALL_Y1) / 2, HALL_Z + 0.1), mat("cin_ceil_m", (0.02, 0.025, 0.05), 0.9)))
panel_m = mat("panel", (0.05, 0.08, 0.22), 0.8)
for y in [HALL_Y0 + 1.5 + 1.6 * i for i in range(10)]:
    for x in (HALL_X0 + 0.02, HALL_X1 - 0.02):
        C_(box("panel", (0.06, 1.2, 4.2), (x, y, 3.6), panel_m, bevel=0.02))
# ekran: titrlar (qora fonda oq chiziqlar sekin tepaga suriladi)
scr = bpy.data.materials.new("screen"); scr.use_nodes = True
N = scr.node_tree.nodes; L = scr.node_tree.links; N.remove(N["Principled BSDF"])
tcs = N.new("ShaderNodeTexCoord"); mpp = N.new("ShaderNodeMapping")
L.new(tcs.outputs["Generated"], mpp.inputs[0])
brick = N.new("ShaderNodeTexBrick"); brick.inputs["Scale"].default_value = 9.0
brick.inputs["Mortar Size"].default_value = 0.0; brick.inputs["Brick Width"].default_value = 0.5; brick.inputs["Row Height"].default_value = 0.16
brick.inputs["Color1"].default_value = (1, 1, 1, 1); brick.inputs["Color2"].default_value = (0.6, 0.6, 0.6, 1)
L.new(mpp.outputs[0], brick.inputs["Vector"])
# faqat markazdagi ustun va har qatorda ingichka chiziq ko'rinsin
sep = N.new("ShaderNodeSeparateXYZ"); L.new(tcs.outputs["Generated"], sep.inputs[0])
colmask = N.new("ShaderNodeMath"); colmask.operation = "COMPARE"; colmask.inputs[1].default_value = 0.5; colmask.inputs[2].default_value = 0.16
L.new(sep.outputs[0], colmask.inputs[0])
wv = N.new("ShaderNodeTexWave"); wv.wave_type = "BANDS"; wv.bands_direction = "Y"; wv.inputs["Scale"].default_value = 14
wv.inputs["Distortion"].default_value = 0; L.new(mpp.outputs[0], wv.inputs["Vector"])
lines = N.new("ShaderNodeMath"); lines.operation = "GREATER_THAN"; lines.inputs[1].default_value = 0.88
L.new(wv.outputs["Fac"], lines.inputs[0])
nz2 = N.new("ShaderNodeTexNoise"); nz2.inputs["Scale"].default_value = 40; L.new(mpp.outputs[0], nz2.inputs["Vector"])
m1 = N.new("ShaderNodeMath"); m1.operation = "MULTIPLY"; L.new(colmask.outputs[0], m1.inputs[0]); L.new(lines.outputs[0], m1.inputs[1])
m2 = N.new("ShaderNodeMath"); m2.operation = "MULTIPLY"; L.new(m1.outputs[0], m2.inputs[0]); L.new(nz2.outputs["Fac"], m2.inputs[1])
em = N.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 5.0; L.new(m2.outputs[0], em.inputs["Strength"])
L.new(em.outputs[0], N["Material Output"].inputs["Surface"])
for f in (1, END):
    mpp.inputs["Location"].default_value = (0, -0.02 * (f - 1) / 24.0, 0); mpp.inputs["Location"].keyframe_insert("default_value", frame=f)
SCREEN_W = 10.0
C_(plane("screen", (SCREEN_W, SCREEN_W * 0.42), (-1.2, HALL_Y0 + 0.05, 3.6), scr, rot=(90, 0, 0)))
dl_m = mat("downlight", (1.0, 0.8, 0.55), emit=8.0)
for y in (-6, -2, 2, 6):
    for x in (HALL_X0 + 0.8, HALL_X1 - 0.8):
        C_(cyl("dl", 0.08, 0.02, (x, y, HALL_Z - 0.01), dl_m))
# devor bra-chiroqlari (zal yorug'i yoqilgan)
sconce_m = mat("sconce", (1.0, 0.75, 0.45), emit=14.0)
for y in (-7, -3.5, 0, 3.5):
    for x in (HALL_X0 + 0.08, HALL_X1 - 0.08):
        C_(box("sconce", (0.08, 0.35, 0.5), (x, y, 2.6), sconce_m, bevel=0.02))

velvet = mat("velvet", (0.36, 0.015, 0.03), 0.85, sheen=1.0)
vn = velvet.node_tree.nodes; vb = vn["Principled BSDF"]; vb.inputs["Sheen Tint"].default_value = (1.0, 0.4, 0.45, 1)
vnz = vn.new("ShaderNodeTexNoise"); vnz.inputs["Scale"].default_value = 400; vbp = vn.new("ShaderNodeBump"); vbp.inputs["Strength"].default_value = 0.15
velvet.node_tree.links.new(vnz.outputs["Fac"], vbp.inputs["Height"]); velvet.node_tree.links.new(vbp.outputs[0], vb.inputs["Normal"])
plastic = mat("seat_plastic", (0.015, 0.015, 0.018), 0.45)
def build_seat(with_cushion=True):
    parts = []
    if with_cushion: parts.append(box("s_cush", (0.5, 0.5, 0.13), (0, -0.07, 0.42), velvet, bevel=0.04))
    parts.append(box("s_back", (0.52, 0.12, 0.66), (0, 0.21, 0.83), velvet, rot=(-8, 0, 0), bevel=0.05))
    parts.append(box("s_shell", (0.55, 0.04, 0.7), (0, 0.29, 0.82), plastic, rot=(-8, 0, 0), bevel=0.015))
    parts.append(box("s_arm", (0.07, 0.52, 0.06), (0.31, -0.02, 0.66), plastic, bevel=0.02))
    parts.append(box("s_leg", (0.07, 0.12, 0.62), (0.31, 0.12, 0.31), plastic, bevel=0.01))
    parts.append(box("s_base", (0.4, 0.3, 0.3), (0, 0.06, 0.15), plastic, bevel=0.01))
    return join(parts, "seat_proto" if with_cushion else "seat_nocush")
SEAT = build_seat(True)
SEAT_NC = build_seat(False)
MEG_ROW, MEG_X = 3, 0.0
def seat_pos(r, x): return V(x, row_y(r), row_z(r))
seats = {}
for r in range(NROW):
    for x in SEAT_X:
        src = SEAT_NC if (r, x) == (MEG_ROW, MEG_X) else SEAT
        o = src.copy(); sc.collection.objects.link(o); o.location = (x, row_y(r), row_z(r)); seats[(r, x)] = C_(o)
SEAT.location = (0, 0, -50); SEAT.hide_render = True; SEAT_NC.location = (0, 0, -50); SEAT_NC.hide_render = True
# Megan o'rindig'ining yig'iladigan o'tirg'ichi (orqa chetidagi sharnir atrofida tepaga buriladi)
MS = seat_pos(MEG_ROW, MEG_X)
cush_h = C_(empty("cush_hinge", tuple(MS + V(0, 0.16, 0.42))))
cush = C_(box("meg_cush", (0.5, 0.5, 0.13), (0, -0.23, 0), velvet, bevel=0.04, parent=cush_h))
key(cush_h, 1, rot=(0, 0, 0)); key(cush_h, 6, rot=(0, 0, 0)); key(cush_h, 12, rot=(-84, 0, 0))
C_(import_gltf(PH + "potted_plant_01/potted_plant_01.gltf", (AISLE_X1 - 0.35, row_y(NROW - 1) + 1.0, row_z(NROW - 1)), 30, 1.3))

# ======================================================================
# 2) KO'CHA VA UY (kino.py dan)
# ======================================================================
strt = []
def S_(o): strt.append(o); return o
RX = 60.0
asph = pbr("asphalt", "asphalt_02", 0.25)
pave = pbr("pavement", "concrete_pavement", 0.5)
grass = mat("grass", (0.03, 0.07, 0.02), 0.95)
S_(plane("road", (8, 140), (RX, -10, 0), asph))
lane = mat("lane", (0.8, 0.78, 0.7), 0.6)
for y in range(-75, 60, 6): S_(box("lane", (0.12, 3.0, 0.004), (RX, y, 0.002), lane))
for sx in (-1, 1):
    S_(box("curb", (0.2, 140, 0.14), (RX + sx * 4.1, -10, 0.07), pave))
S_(box("walk", (2.2, 140, 0.14), (RX - 5.3, -10, 0.07), pave))
S_(box("walkR", (1.8, 140, 0.14), (RX + 5.1, -10, 0.07), pave))
S_(plane("lawnL", (14, 140), (RX - 13.4, -10, 0.12), grass))
S_(plane("lawnR1", (14, 60), (RX + 13.0, -45, 0.12), grass))
S_(plane("lawnR2", (14, 40), (RX + 13.0, 30, 0.12), grass))
S_(plane("lawnR3", (14, 16), (79.0, -1.0, 0.12), grass))
siding = pbr("siding", "painted_plaster_wall", 0.8, tint=(0.95, 0.85, 0.55))
siding2 = pbr("siding2", "painted_plaster_wall", 0.8, tint=(0.55, 0.75, 0.6))
roof_m = mat("roof", (0.08, 0.07, 0.07), 0.8)
winlit = mat("winlit", (1.0, 0.78, 0.45), emit=4.0)
trim = mat("trim", (0.9, 0.9, 0.88), 0.4)
def fake_house(cx, cy, w, d, h, side, m):
    S_(box("fh", (w, d, h), (cx, cy, h / 2 + 0.12), m))
    S_(box("fh_roof", (w * 0.75, d + 0.4, 0.12), (cx - side * w * 0.18, cy, h + 0.55), roof_m, rot=(0, side * 32, 0)))
    S_(box("fh_roof2", (w * 0.75, d + 0.4, 0.12), (cx + side * w * 0.18, cy, h + 0.55), roof_m, rot=(0, -side * 32, 0)))
    fx = cx - side * (w / 2 + 0.01)
    for i, dy in enumerate((-d * 0.3, d * 0.3)):
        lit = random.random() < 0.7
        S_(box("fh_win", (0.02, 1.0, 1.0), (fx, cy + dy, 1.5), winlit if lit else mat("dark", (0.02, 0.02, 0.03), 0.1)))
for y in range(-70, 50, 14):
    if abs(y - 0) > 8: fake_house(RX + 11.0, y + random.uniform(-1, 1), 6, 9, 2.8, +1, random.choice([siding, siding2]))
    fake_house(RX - 11.0, y + 7 + random.uniform(-1, 1), 6, 9, 2.8, -1, random.choice([siding, siding2]))
pole_m = mat("pole", (0.1, 0.1, 0.11), 0.4, metal=0.8)
lamp_m = mat("lamp", (1.0, 0.75, 0.45), emit=25.0)
LAMPS = []
for y in range(-66, 50, 16):
    for sx in (-1, 1):
        x = RX + sx * 4.6; yy = y + (8 if sx > 0 else 0)
        S_(cyl("pole", 0.06, 6.0, (x, yy, 3.0), pole_m))
        S_(box("arm", (1.2, 0.08, 0.08), (x - sx * 0.6, yy, 5.95), pole_m))
        S_(box("lamphead", (0.5, 0.25, 0.08), (x - sx * 1.1, yy, 5.9), lamp_m))
        LAMPS.append((x - sx * 1.1, yy, 5.75))
HX0, HX1, HY0, HY1, HH = 66.0, 72.0, -6.2, 4.0, 2.8
WT = 0.2
fac_m = pbr("facade", "painted_plaster_wall", 0.7, tint=(0.95, 0.88, 0.62))
int_m = pbr("bedwall", "painted_plaster_wall", 0.6, tint=(0.12, 0.42, 0.45))
def wall_with_holes(name, x, y0, y1, z1, holes, m):
    ys = sorted({y0, y1} | {h[0] for h in holes} | {h[1] for h in holes})
    for a, b in zip(ys[:-1], ys[1:]):
        hs = [h for h in holes if h[0] <= a and h[1] >= b]
        if not hs:
            S_(box(name, (WT, b - a, z1), (x + WT / 2, (a + b) / 2, z1 / 2), m)); continue
        za, zb = hs[0][2], hs[0][3]
        if za > 0: S_(box(name, (WT, b - a, za), (x + WT / 2, (a + b) / 2, za / 2), m))
        S_(box(name, (WT, b - a, z1 - zb), (x + WT / 2, (a + b) / 2, (zb + z1) / 2), m))
DOOR = (-0.5, 0.5, 0.0, 2.15)
WIN = (-4.6, -3.4, 1.0, 2.1)
wall_with_holes("facade", HX0 - 0.02, HY0, HY1, HH, [DOOR, WIN], fac_m)
S_(box("house_back", (WT, HY1 - HY0, HH), (HX1, (HY0 + HY1) / 2, HH / 2), fac_m))
S_(box("house_s1", (HX1 - HX0, WT, HH), ((HX0 + HX1) / 2, HY0, HH / 2), fac_m))
S_(box("house_s2", (HX1 - HX0, WT, HH), ((HX0 + HX1) / 2, HY1, HH / 2), fac_m))
S_(box("roof1", (3.9, HY1 - HY0 + 0.6, 0.15), (HX0 + 1.45, (HY0 + HY1) / 2, HH + 0.9), roof_m, rot=(0, -33, 0)))
S_(box("roof2", (3.9, HY1 - HY0 + 0.6, 0.15), (HX1 - 1.45, (HY0 + HY1) / 2, HH + 0.9), roof_m, rot=(0, 33, 0)))
S_(box("ceil_h", (HX1 - HX0, HY1 - HY0, 0.1), ((HX0 + HX1) / 2, (HY0 + HY1) / 2, HH + 0.05), mat("ceil_m", (0.8, 0.8, 0.78), 0.8)))
door_m = mat("door_m", (0.35, 0.12, 0.06), 0.4, coat=0.3)
dh = empty("door_hinge", (HX0 + 0.1, DOOR[0], 0))
S_(box("door", (0.05, 0.98, 2.12), (0.0, 0.49, 1.06), door_m, bevel=0.01, parent=dh)); S_(dh)
dh.rotation_euler.z = R(-75)
for y in (DOOR[0] - 0.05, DOOR[1] + 0.05): S_(box("dframe", (0.26, 0.1, 2.25), (HX0, y, 1.12), trim))
S_(box("dframe_t", (0.26, 1.2, 0.1), (HX0, 0, 2.2), trim))
S_(box("hall_glow", (0.05, 2.0, 2.6), (HX0 + 2.5, 0, 1.3), mat("hall_glow_m", (1.0, 0.78, 0.5), emit=6.0)))
S_(box("hall_floor", (3.0, 3.0, 0.02), (HX0 + 1.5, 0, 0.01), mat("hall_f", (0.3, 0.2, 0.12), 0.5)))
S_(box("hall_wl", (2.6, 0.1, HH), (HX0 + 1.4, -1.6, HH / 2), mat("hall_w", (0.85, 0.7, 0.5), 0.8)))
S_(box("hall_wr", (2.6, 0.1, HH), (HX0 + 1.4, 1.6, HH / 2), mat("hall_w2", (0.85, 0.7, 0.5), 0.8)))
porch = mat("porch", (1.0, 0.85, 0.6), emit=20.0)
S_(box("porch_lamp", (0.08, 0.14, 0.2), (HX0 - 0.06, 0.8, 2.25), porch))
S_(box("step", (0.6, 1.4, 0.15), (HX0 - 0.3, 0, 0.075), pave))
S_(box("path", (1.0, 1.2, 0.14), (HX0 - 0.6 - 0.5, 0, 0.07), pave))
WC = V(HX0, (WIN[0] + WIN[1]) / 2, (WIN[2] + WIN[3]) / 2)
for nm, sz, off in (("wf_t", (0.3, 1.3, 0.06), (0, 0, 0.58)), ("wf_b", (0.36, 1.4, 0.07), (-0.04, 0, -0.58)),
                    ("wf_l", (0.3, 0.06, 1.16), (0, -0.62, 0)), ("wf_r", (0.3, 0.06, 1.16), (0, 0.62, 0)),
                    ("wf_m", (0.24, 0.04, 1.1), (0, 0, 0))):
    S_(box(nm, sz, tuple(WC + V(*off)), trim))

# --- yotoqxona (uy ichida), oddiy balandlikdagi karavot ---
BX0, BX1, BY0, BY1 = HX0 + WT, 71.0, -6.0, -1.8
bed_objs = []
def B_(o): bed_objs.append(o); return o
B_(plane("bed_floor", (BX1 - BX0, BY1 - BY0), ((BX0 + BX1) / 2, (BY0 + BY1) / 2, 0.005), pbr("floor", "laminate_floor_02", 0.5)))
def inner_face():
    x = BX0 + 0.005
    B_(box("in1", (0.01, WIN[0] - BY0, HH), (x, (BY0 + WIN[0]) / 2, HH / 2), int_m))
    B_(box("in2", (0.01, BY1 - WIN[1], HH), (x, (WIN[1] + BY1) / 2, HH / 2), int_m))
    B_(box("in3", (0.01, WIN[1] - WIN[0], WIN[2]), (x, WC.y, WIN[2] / 2), int_m))
    B_(box("in4", (0.01, WIN[1] - WIN[0], HH - WIN[3]), (x, WC.y, (WIN[3] + HH) / 2), int_m))
inner_face()
B_(box("bw_back", (0.1, BY1 - BY0, HH), (BX1 + 0.05, (BY0 + BY1) / 2, HH / 2), int_m))
B_(box("bw_s0", (BX1 - BX0, 0.1, HH), ((BX0 + BX1) / 2, BY0 - 0.05, HH / 2), int_m))
B_(box("bw_s1", (BX1 - BX0, 0.1, HH), ((BX0 + BX1) / 2, BY1 + 0.05, HH / 2), int_m))
B_(box("baseboard", (BX1 - BX0, 0.02, 0.1), ((BX0 + BX1) / 2, BY0 + 0.01, 0.05), trim))
B_(import_gltf(PH + "fancy_picture_frame_01/fancy_picture_frame_01.gltf", (BX1 - 0.03, -4.9, 1.55), 90, 1.2))
BEDC = V(69.4, -3.85, 0)
BL, BW_ = 2.1, 1.75
FB, FT, MT = 0.22, 0.38, 0.58
wood = mat("bed_wood", (0.22, 0.12, 0.07), 0.4, coat=0.2)
sheet = mat("sheet", (0.92, 0.93, 0.96), 0.75)
blanket = mat("blanket", (0.25, 0.32, 0.55), 0.85, sheen=0.5)
for dx in (-BL / 2 + 0.06, BL / 2 - 0.06):
    for dy in (-BW_ / 2 + 0.06, BW_ / 2 - 0.06):
        B_(box("bed_leg", (0.09, 0.09, FB), tuple(BEDC + V(dx, dy, FB / 2)), wood))
B_(box("bed_frame", (BL, BW_, FT - FB), tuple(BEDC + V(0, 0, (FB + FT) / 2)), wood, bevel=0.01))
B_(box("bed_head", (0.09, BW_ + 0.06, 1.15), tuple(BEDC + V(BL / 2 + 0.03, 0, 0.57)), wood, bevel=0.02))
B_(box("mattress", (BL - 0.06, BW_ - 0.06, MT - FT), tuple(BEDC + V(0, 0, (FT + MT) / 2)), sheet, bevel=0.05))
for sy in (-0.42, 0.42):
    pl = B_(box(f"pillow{sy}", (0.42, 0.62, 0.13), tuple(BEDC + V(BL / 2 - 0.3, sy, MT + 0.05)), sheet, bevel=0.06))
    noisy(pl, 0.015, 0.2)
# ko'rpa: oyoq tomonda (qahramon tanasini yarim yopadi)
quilt = B_(box("quilt", (1.05, BW_ - 0.02, 0.08), tuple(BEDC + V(-0.5, 0, MT + 0.05)), blanket, bevel=0.035))
noisy(quilt, 0.02, 0.3)
NS = BEDC + V(BL / 2 - 0.25, -BW_ / 2 - 0.4, 0)
B_(box("nightstand", (0.42, 0.4, 0.55), tuple(NS + V(0, 0, 0.275)), wood, bevel=0.01))
B_(cyl("nlamp_base", 0.06, 0.3, tuple(NS + V(0, 0, 0.7)), mat("ceramic", (0.85, 0.85, 0.8), 0.3)))
shade_m = mat("shade", (1.0, 0.85, 0.6), 0.6, emit=2.5)
B_(cyl("nlamp_shade", 0.14, 0.2, tuple(NS + V(0, 0, 0.95)), shade_m))
sh_e = shade_m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
for f, e in ((1, 2.5), (S["night"][0], 0.0)): sh_e.default_value = e; sh_e.keyframe_insert("default_value", frame=f)
B_(import_gltf(PH + "alarm_clock_01/alarm_clock_01.gltf", tuple(NS + V(0.1, 0.1, 0.55)), 120, 1.3))
B_(plane("rug", (1.6, 1.0), (BEDC.x - 0.4, BEDC.y + BW_ / 2 + 0.55, 0.01), mat("rug", (0.4, 0.12, 0.1), 0.95)))

# ======================================================================
# 3) OSHXONA (alohida xona)
# ======================================================================
kit = []
def K_(o): kit.append(o); return o
KC = V(101.0, 0.0, 0.0)
K_(plane("k_floor", (6, 6), tuple(KC), pbr("k_floor_m", "laminate_floor_02", 0.5)))
kwall = pbr("k_wall", "painted_plaster_wall", 0.6, tint=(0.85, 0.72, 0.55))
K_(box("k_wb", (6, 0.1, 2.8), tuple(KC + V(0, 3.0, 1.4)), kwall))
K_(box("k_wl", (0.1, 6, 2.8), tuple(KC + V(-3.0, 0, 1.4)), kwall))
K_(box("k_wr", (0.1, 6, 2.8), tuple(KC + V(3.0, 0, 1.4)), kwall))
K_(box("k_ceil", (6, 6, 0.1), tuple(KC + V(0, 0, 2.85)), mat("k_ceil_m", (0.85, 0.85, 0.82), 0.8)))
# oshxona shkaflari (orqa devorda)
cab_m = mat("cab", (0.18, 0.28, 0.24), 0.4, coat=0.2)
top_m = mat("worktop", (0.75, 0.74, 0.7), 0.25)
K_(box("k_cab", (3.4, 0.6, 0.88), tuple(KC + V(-0.6, 2.65, 0.44)), cab_m, bevel=0.01))
K_(box("k_top", (3.45, 0.64, 0.04), tuple(KC + V(-0.6, 2.65, 0.9)), top_m, bevel=0.005))
K_(box("k_upper", (3.4, 0.35, 0.7), tuple(KC + V(-0.6, 2.8, 1.85)), cab_m, bevel=0.01))
K_(box("k_fridge", (0.75, 0.7, 1.9), tuple(KC + V(1.65, 2.6, 0.95)), mat("fridge", (0.8, 0.8, 0.82), 0.2, metal=0.6), bevel=0.03))
TABLE = KC + V(0.0, -0.55, 0)
K_(import_gltf(PH + "WoodenTable_01/WoodenTable_01.gltf", tuple(TABLE), 90, (1.0, 1.0, 1.3)))
chair_m = mat("chair", (0.3, 0.18, 0.1), 0.45)
CHAIR = KC + V(0.0, 0.0, 0)
K_(box("ch_seat", (0.45, 0.45, 0.05), tuple(CHAIR + V(0, 0.02, 0.45)), chair_m, bevel=0.01))
K_(box("ch_back", (0.45, 0.04, 0.5), tuple(CHAIR + V(0, 0.24, 0.72)), chair_m, bevel=0.01))
for dx in (-0.19, 0.19):
    for dy in (-0.17, 0.21):
        K_(box("ch_leg", (0.04, 0.04, 0.45), tuple(CHAIR + V(dx, dy, 0.225)), chair_m))
plate_m = mat("plate", (0.95, 0.95, 0.93), 0.15, coat=0.6)
food_m = mat("food", (0.65, 0.33, 0.08), 0.6)
food2_m = mat("food2", (0.2, 0.45, 0.1), 0.7)
TOPZ = 0.72
K_(cyl("plate", 0.13, 0.015, tuple(TABLE + V(0, 0.18, TOPZ + 0.01)), plate_m, verts=48))
K_(cyl("food", 0.08, 0.03, tuple(TABLE + V(0.02, 0.18, TOPZ + 0.03)), food_m, verts=24))
K_(cyl("food2", 0.035, 0.03, tuple(TABLE + V(-0.06, 0.13, TOPZ + 0.035)), food2_m, verts=16))
K_(cyl("glass", 0.035, 0.12, tuple(TABLE + V(0.2, 0.1, TOPZ + 0.06)), mat("kglass", (0.8, 0.85, 0.9), 0.05, alpha=0.25)))
K_(box("fork", (0.012, 0.18, 0.005), tuple(TABLE + V(-0.17, 0.17, TOPZ + 0.005)), mat("steel", (0.8, 0.8, 0.82), 0.2, metal=1.0)))
lampk = K_(cyl("pendant", 0.18, 0.18, tuple(TABLE + V(0, 0.1, 2.15)), mat("pendant_m", (1.0, 0.8, 0.55), 0.5, emit=4.0)))
K_(cyl("pend_cord", 0.005, 0.6, tuple(TABLE + V(0, 0.1, 2.55)), pole_m))
K_(import_gltf(PH + "potted_plant_01/potted_plant_01.gltf", tuple(KC + V(-2.5, 2.4, 0)), 0, 1.2))
K_(import_gltf(PH + "fancy_picture_frame_01/fancy_picture_frame_01.gltf", tuple(KC + V(-2.94, -0.6, 1.6)), -90, 1.2))

# ======================================================================
# 4) MASHINA (BlenderKit Audi e-tron GT, old tomoni -Y): "park" kadrida yo'l chetiga to'xtaydi
# ======================================================================
car = import_gltf(BK + "c3c28d91_u.glb", (0, 0, 0), 0, 1.0)
car.name = "CAR"
for o in car.children_recursive:
    if o.type == "MESH":
        for m in o.data.materials:
            if m and m.name.split("_unique")[0] in ("Material.007", "Material.008", "Material.009", "Material.010"):
                b = m.node_tree.nodes.get("Principled BSDF")
                if b:
                    b.inputs["Emission Color"].default_value = (1.0, 0.02, 0.01, 1); b.inputs["Emission Strength"].default_value = 2.5
PARK = V(RX + 2.75, -2.2, 0.0)
p0, p1 = S["park"]
for f in range(p0, p1 + 1):
    t = min(1.0, (f - p0) / 20.0)
    y = PARK.y + 7.5 * (1 - t) ** 2.2                      # sekinlashib to'xtaydi
    x = PARK.x - 0.9 * (1 - t) ** 1.5                      # yo'ldan chetga buriladi
    rz = -7 * math.sin(math.pi * min(1, t * 1.1)) * (1 - t)
    key(car, f, loc=(x, y, 0), rot=(0, 0, rz))
key(car, 1, loc=tuple(PARK), rot=(0, 0, 0)); key(car, p1 + 1, loc=tuple(PARK), rot=(0, 0, 0))
interp(car, "LINEAR")
vis(car, rng("follow", "every", "park"))

# ======================================================================
# 5) QAHRAMONLAR
# ======================================================================
def A_(f, inplace=True):
    a = mc.load_action(f, inplace); sc.render.fps = 24; return a
def strip(arm, act, start, end, speed=1.0, src=None):
    s = mc.add_strip(arm, act, start, speed=speed, blend=0, hold=False, src=src)
    n = end - start + 1
    ln = ((s.action_frame_end - s.action_frame_start) * s.scale)
    s.repeat = max(0.05, n / ln)
    s.blend_in = s.blend_out = 0; s.use_auto_blend = False
    return s
def strip_once(arm, act, start, speed, src):
    """bir marta o'ynaydi va oxirgi pozani ushlab qoladi (keyingi strip'lar yuqoriroq trekda)"""
    s = mc.add_strip(arm, act, start, speed=speed, blend=0, hold=True, src=src)
    s.blend_in = s.blend_out = 0; s.use_auto_blend = False
    return s
def load(name, file, scale=1.0):
    root, arm, ms = mc.load_character(name, file); sc.render.fps = 24
    root.scale = (scale,) * 3
    return root, arm, ms
def W(arm, b, f):
    sc.frame_set(f); return arm.matrix_world @ arm.pose.bones["mixamorig:" + b].head
def HP(arm, f, off, bone="Head"):
    """Head fazosidagi nuqta (X chap, Y tepa, Z old; metr) -> dunyo"""
    sc.frame_set(f)
    M = arm.matrix_world @ arm.pose.bones["mixamorig:" + bone].matrix
    o = M.translation; x = M.col[0].xyz.normalized(); y = M.col[1].xyz.normalized(); z = M.col[2].xyz.normalized()
    return o + x * off[0] + y * off[1] + z * off[2]
def place(root, f, loc, rz=0.0, rx=0.0):
    key(root, f, loc=tuple(loc), rot=(rx, 0, rz))
def tint_shirt(mesh, col):
    for i, m in enumerate(mesh.data.materials):
        m2 = m.copy(); m2.name = m.name + "_tint"; mesh.data.materials[i] = m2
        N = m2.node_tree.nodes; L = m2.node_tree.links; b = N.get("Principled BSDF")
        if not b or not b.inputs["Base Color"].links: b.inputs["Base Color"].default_value = (*col, 1); continue
        src = b.inputs["Base Color"].links[0].from_socket
        mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs["Factor"].default_value = 1.0
        L.new(src, mx.inputs[6]); mx.inputs[7].default_value = (*col, 1); L.new(mx.outputs[2], b.inputs["Base Color"])
def face(a, b):
    """a -> b yo'nalishiga qaratish uchun root z burilishi (gradus); qahramon rot 0 da -Y ga qaraydi."""
    d = Vector(b) - Vector(a); return math.degrees(math.atan2(d.x, -d.y))
def additive(arm, name, bone, keys):
    """keys: [(f, (rx, ry, rz) gradus)] — bone ga qo'shimcha burilish (quaternion, NLA COMBINE)."""
    ad = arm.animation_data; act = bpy.data.actions.new(name)
    prev = ad.action
    ad.action = act
    pb = arm.pose.bones["mixamorig:" + bone]; pb.rotation_mode = "QUATERNION"
    for f, e in keys:
        pb.rotation_quaternion = Euler([R(a) for a in e]).to_quaternion(); pb.keyframe_insert("rotation_quaternion", frame=f)
    ad.action = prev
    tr = ad.nla_tracks.new(); tr.name = name; st = tr.strips.new(name, int(keys[0][0]), act)
    if hasattr(st, "action_slot") and act.slots: st.action_slot = act.slots[0]
    st.blend_type = "COMBINE"; st.extrapolation = "NOTHING"
    return st
UPPER = ("Shoulder", "Arm", "ForeArm", "Hand")
def upper_only(act, name):
    """faqat qo'l/yelka kanallari (yurish ustiga qarsak)"""
    a2 = act.copy(); a2.name = name
    for fc in list(mc._fcurves(a2)):
        bn = fc.data_path.split('"')[1] if '"' in fc.data_path else ""
        if not any(k in bn for k in UPPER): mc._channelbag_remove(a2, fc)
    return a2

IP = dict(inplace=False)
SIT5 = A_("Sitting_Idle_5.fbx", **IP); SIT4 = A_("Sitting_Idle_4.fbx", **IP); SIT3 = A_("Sitting_Idle_3.fbx", **IP)
SIT_TALK = A_("Sitting_Talking.fbx", **IP)
STAND_CLAP = A_("Standing_Clap_2.fbx", **IP); CLAP = A_("Clapping.fbx"); SIT_CLAP = A_("Sitting_Clap_3.fbx", **IP)
SEATED = A_("Seated_Idle.fbx", **IP); LAYS = A_("Laying_Sleeping.fbx", **IP)
WALK = A_("Walking.fbx"); FWALK = A_("Female_Walk.fbx"); LOOK = A_("Look_Around.fbx"); IDLE = A_("Standing_Idle.fbx")
CLAP_UP = upper_only(CLAP, "Clapping_upper")

# --- Megan ("siz") ---
mroot, megan, mms = load("megan", "Megan.fbx")
MEG = seat_pos(MEG_ROW, MEG_X)
place(mroot, 1, MEG, 0)
c = S
strip_once(megan, STAND_CLAP, 1, 1.0, (17, 82))                       # o'rindiqdan turib qarsak (f1..~53)
strip(megan, CLAP, 54, 106, 1.0)                                       # alone
strip(megan, CLAP, 107, 150, 0.62)                                     # rub: sekinlashadi
strip(megan, CLAP, 151, 208, 1.0, src=(9.0, 9.6))                      # rubhands + xato: qo'llar birga (ushlab)
strip(megan, CLAP, 209, 290, 0.3, src=(7, 43))                         # wave: slow-motion
strip(megan, CLAP, 291, 332, 1.0)                                      # three
strip(megan, CLAP, 333, 420, 0.45)                                     # step1: sekin-asta
strip(megan, CLAP, 421, 491, 1.0)                                      # eyes, stare
# ko'chada: yurib qarsak (oyoq Female_Walk, qo'l Clapping)
f0, f1 = S["follow"]
strip(megan, FWALK, f0, f1, 1.0)
strip(megan, CLAP_UP, f0, f1, 1.0)
strip(megan, CLAP, S["every"][0], S["sleep"][1], 1.0)                  # every, park, eat, sleep
strip(megan, IDLE, S["night"][0], S["ear"][0] - 1 + 30, 0.8)           # night: qimirlamay turadi
strip_once(megan, CLAP, 820, 1.0, (5.0, 5.2))                          # ear: qo'llar ochiq, tayyor
strip_once(megan, CLAP, EAR_CLAP - 6, 0.55, (5.0, 14.0))               # bitta sekin qarsak (5->9 = urilish)
strip(megan, IDLE, S["wait"][0], S["wait"][1], 0.6)
strip(megan, CLAP, S["answer"][0], END, 1.0)
# joylashuvlar
WALK_SPEED = 1.25                                                      # m/s
MW0 = V(RX + 5.1, -14.5, 0.14); MW1 = MW0 + V(0, WALK_SPEED * (f1 - f0) / 24.0, 0)
place(mroot, f0, MW0, 180); place(mroot, f1, MW1, 180)
M_EVERY = V(HX0 - 3.3, -0.45, 0.14)
B_EVERY = V(HX0 - 0.95, 0.05, 0.14)
place(mroot, S["every"][0], M_EVERY, face(M_EVERY, B_EVERY))
M_PARK = V(RX + 5.2, -4.4, 0.14)
place(mroot, S["park"][0], M_PARK, face(M_PARK, PARK + V(0, 0.5, 0)))
M_EAT = CHAIR + V(0.35, 0.95, 0)
place(mroot, S["eat"][0], M_EAT, face(M_EAT, TABLE + V(0.3, -0.5, 0)))
M_BED = BEDC + V(0.55, BW_ / 2 + 0.38, 0)                               # karavotning +Y tomonida, -Y ga qaraydi
place(mroot, S["sleep"][0], M_BED + V(-0.5, 0.1, 0), 0)
place(mroot, S["night"][0], M_BED, 0)
M_ANS = BEDC + V(-0.45, BW_ / 2 + 1.42, 0)
place(mroot, S["answer"][0], M_ANS, 180 + face(M_ANS, BEDC + V(0.2, BW_ / 2, 0)) - 180)
interp(mroot, "CONSTANT")
for fc in fcurves(mroot):
    for k in fc.keyframe_points:
        if k.co.x == f0: k.interpolation = "LINEAR"
# tunda karavot tepasida engashadi (night/ear): umurtqa oldinga
additive(megan, "meg_lean", "Spine", [(S["night"][0], (0, 0, 0)), (S["night"][0] + 40, (14, 0, 0)), (S["ear"][0], (22, 0, 0)), (S["wait"][1], (22, 0, 0))])
additive(megan, "meg_lean2", "Spine2", [(S["night"][0], (0, 0, 0)), (S["night"][0] + 40, (8, 0, 0)), (S["ear"][0], (14, 0, 0)), (S["wait"][1], (14, 0, 0))])
# rubhands: qo'llar bir-biriga ishqalanadi (bilaklar qarama-qarshi tebranadi)
rh0, rh1 = S["rubhands"]
rk = []; rk2 = []
for i, f in enumerate(range(rh0, S["xato"][0] + 1, 3)):
    s_ = 1 if i % 2 else -1
    amp = 0 if f < rh0 + 4 else 11
    rk.append((f, (0, s_ * amp, s_ * 0.4 * amp))); rk2.append((f, (0, -s_ * amp, -s_ * 0.4 * amp)))
rk.append((S["xato"][0] + 2, (0, 0, 0))); rk2.append((S["xato"][0] + 2, (0, 0, 0)))
additive(megan, "rubL", "LeftForeArm", rk); additive(megan, "rubR", "RightForeArm", rk2)
# ko'z urishtirish: bosh chapga-o'ngga (eyes, stare)
e0 = S["eyes"][0]
additive(megan, "meg_look", "Neck", [(e0, (0, 0, 0)), (e0 + 6, (4, 32, 0)), (e0 + 16, (4, 32, 0)), (e0 + 22, (3, -30, 0)),
                                     (e0 + 34, (3, -30, 0)), (e0 + 44, (6, 24, 0)), (S["stare"][1], (6, 24, 0))])
# "Bu xato": qotib, boshi biroz orqaga
additive(megan, "meg_xato", "Head", [(S["xato"][0], (0, 0, 0)), (S["xato"][0] + 3, (-8, 0, 0)), (S["xato"][1], (-8, 0, 0)), (S["xato"][1] + 1, (0, 0, 0))])

# --- Brian (u ortidan ergashiladigan odam) ---
broot, brian, bms = load("brian", "Brian.fbx")
tint_shirt(next(m for m in bms if m.name.endswith("Shirt")), (0.28, 0.42, 0.16))
BR_SEAT = seat_pos(2, -0.62)
place(broot, 1, BR_SEAT, 0)
strip(brian, SIT5, 1, S["stare"][1], 0.8)
strip(brian, WALK, f0, f1, 1.0)
BW0 = MW0 + V(-0.15, 2.6, 0); BW1 = BW0 + V(0, WALK_SPEED * (f1 - f0) / 24.0, 0)
place(broot, f0, BW0, 180); place(broot, f1, BW1, 180)
strip(brian, LOOK, S["every"][0], S["every"][1], 1.0, src=(20, 135))
place(broot, S["every"][0], B_EVERY, face(B_EVERY, M_EVERY) + 25)
strip(brian, SEATED, S["eat"][0], S["eat"][1], 1.0)
place(broot, S["eat"][0], CHAIR + V(0, 0.0, 0.0), 0)
strip(brian, LAYS, S["sleep"][0], S["wait"][1], 0.7)
B_LAY = BEDC + V(0.22, 0.28, MT - 0.95)
place(broot, S["sleep"][0], B_LAY, -90)
strip(brian, SIT_CLAP, S["answer"][0], END, 1.0, src=(1, 126))
B_SIT = BEDC + V(0.2, BW_ / 2 - 0.16, MT + 0.08 - 0.6)
place(broot, S["answer"][0], B_SIT, 180)
interp(broot, "CONSTANT")
for fc in fcurves(broot):
    for k in fc.keyframe_points:
        if k.co.x == f0: k.interpolation = "LINEAR"
vis(broot, CINEMA + rng("follow", "every", "eat") + BEDROOM)
vis(mroot, CINEMA + STREET + KITCHEN + BEDROOM)

# --- fon tomoshabinlari: hammasi o'tiradi, qarsak chalmaydi, boshlarini burib Megan'ga qaraydi ---
TURN0 = 18                                                             # Megan turgach, boshlar buriladi
fill = [("kate", "Kate.fbx", 2, 1.24, SIT4), ("joe", "Joe.fbx", 1, 0.0, SIT3), ("lewis", "Lewis.fbx", 1, -1.86, SIT5),
        ("jody", "Jody.fbx", 4, -1.24, SIT3), ("david", "David.fbx", 5, 0.62, SIT4), ("bryce", "Bryce.fbx", 2, 2.48, SIT5)]
FILL = {}
def turn_head(arm, P, f_on, sgn=None):
    d = MEG + V(0, 0, 1.6) - (P + V(0, 0, 1.2))
    yaw = math.degrees(math.atan2(d.x, -d.y))                         # qahramon -Y ga qaraydi
    if sgn is None: sgn = 1 if yaw >= 0 else -1
    tot = min(150, abs(yaw)) * sgn * YAW_SIGN
    pitch = -math.degrees(math.atan2(d.z, math.hypot(d.x, d.y)))
    sp, nk, hd = tot * 0.3, tot * 0.35, tot * 0.35
    additive(arm, arm.name + "_sp2", "Spine2", [(f_on, (0, 0, 0)), (f_on + 14, (0, sp, 0)), (S["stare"][1], (0, sp, 0))])
    additive(arm, arm.name + "_nk", "Neck", [(f_on, (0, 0, 0)), (f_on + 10, (pitch * 0.15, nk, 0)), (S["stare"][1], (pitch * 0.15, nk, 0))])
    additive(arm, arm.name + "_hd", "Head", [(f_on, (0, 0, 0)), (f_on + 8, (pitch * 0.2, hd, 0)), (S["stare"][1], (pitch * 0.2, hd, 0))])
YAW_SIGN = float(os.environ.get("YAW_SIGN", 1))
for i, (nm, fl, r, x, act) in enumerate(fill):
    rt, ar, ms_ = load(nm, fl, 0.75 if nm == "bryce" else 1.0)
    P = seat_pos(r, x) + (V(0, -0.1, 0) if nm == "bryce" else V(0, 0, 0))
    rt.location = P; strip(ar, act, 1, S["stare"][1], 0.7 + 0.1 * i)
    turn_head(ar, P, TURN0 + 3 * i)
    vis(rt, CINEMA); FILL[nm] = (rt, ar, P)
turn_head(brian, BR_SEAT, TURN0 + 8)

# ======================================================================
# 6) ZARB TO'LQINI (tovush to'lqini: shaffof yorqin qobiq kengayadi)
# ======================================================================
def wave_mat(name, col=(0.55, 0.8, 1.0), strength=6.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links; N.remove(N["Principled BSDF"])
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.35
    pw = N.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 2.5; L.new(lw.outputs["Facing"], pw.inputs[0])
    av = N.new("ShaderNodeValue"); av.name = "A"; av.outputs[0].default_value = 0.0
    mul = N.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; L.new(pw.outputs[0], mul.inputs[0]); L.new(av.outputs[0], mul.inputs[1])
    em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*col, 1); em.inputs["Strength"].default_value = strength
    tr = N.new("ShaderNodeBsdfTransparent")
    mx = N.new("ShaderNodeMixShader"); L.new(mul.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], N["Material Output"].inputs["Surface"])
    return m, av
WAVES = []
def ring_mat(name, col=(0.6, 0.85, 1.0), strength=8.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links; N.remove(N["Principled BSDF"])
    av = N.new("ShaderNodeValue"); av.outputs[0].default_value = 0.0
    em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*col, 1); em.inputs["Strength"].default_value = strength
    tr = N.new("ShaderNodeBsdfTransparent")
    mx = N.new("ShaderNodeMixShader"); L.new(av.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], N["Material Output"].inputs["Surface"])
    return m, av
def key_alpha(av, f0, dur, alpha):
    for f, v in ((f0 - 1, 0.0), (f0 + 1, alpha), (f0 + int(dur * 0.6), alpha * 0.6), (f0 + dur, 0.0)):
        av.outputs[0].default_value = v; av.outputs[0].keyframe_insert("default_value", frame=f)
def shockwave(center, f0, dur, rmax, ranges, strength=6.0, alpha=1.0, r0=0.03, ring=True, pw=2.2, tilt=0.0):
    if ring:
        rm, rav = ring_mat(f"ring{f0}")
        bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.012, major_segments=96, minor_segments=8, location=(0, 0, 0))
        to = bpy.context.object; to.name = f"ring{f0}"; to.data.materials.append(rm); to.location = center; to.visible_shadow = False; to.rotation_euler.x = R(tilt)
        for k in range(0, dur + 1):
            t = k / dur; key(to, f0 + k, scale=r0 + (rmax - r0) * (1 - (1 - t) ** pw))
        key_alpha(rav, f0, dur, alpha * 0.8)
        vis(to, [(max(a, f0), min(b, f0 + dur)) for a, b in ranges if b >= f0 and a <= f0 + dur])
    m, av = wave_mat(f"wave{f0}", strength=strength)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=1.0, location=(0, 0, 0))
    o = bpy.context.object; o.name = f"wave{f0}"; o.data.materials.append(m); o.location = center
    for p in o.data.polygons: p.use_smooth = True
    o.visible_shadow = False
    for k in range(0, dur + 1, 1):
        t = k / dur; r = r0 + (rmax - r0) * (1 - (1 - t) ** pw)
        key(o, f0 + k, scale=r)
    av.outputs[0].default_value = 0.0; av.outputs[0].keyframe_insert("default_value", frame=f0 - 1)
    av.outputs[0].default_value = alpha; av.outputs[0].keyframe_insert("default_value", frame=f0 + 1)
    av.outputs[0].default_value = alpha * 0.6; av.outputs[0].keyframe_insert("default_value", frame=f0 + int(dur * 0.6))
    av.outputs[0].default_value = 0.0; av.outputs[0].keyframe_insert("default_value", frame=f0 + dur)
    vis(o, [(max(a, f0), min(b, f0 + dur)) for a, b in ranges if b >= f0 and a <= f0 + dur])
    WAVES.append(o); return o

# qarsak kadrlarini hisoblash (qo'llar orasidagi masofaning mahalliy minimumlari)
def clap_frames(arm, a, b, drop=0.07, win=4):
    d = []
    for f in range(a - win, b + win + 1):
        sc.frame_set(f)
        P = lambda n: arm.matrix_world @ arm.pose.bones["mixamorig:" + n].head
        d.append((f, (P("LeftHand") - P("RightHand")).length))
    out = []
    for i in range(win, len(d) - win):
        f, v = d[i]
        if not (a <= f <= b): continue
        if v <= min(x for _, x in d[i - 1:i + 2]) and max(x for _, x in d[i - win:i + win + 1]) - v > drop:
            if out and f - out[-1] < 4: continue
            out.append(f)
    return out
MEG_CLAPS = {}
for nm in ("hook", "alone", "rub", "wave", "three", "step1", "eyes", "stare", "follow", "every", "park", "eat", "sleep", "answer"):
    MEG_CLAPS[nm] = clap_frames(megan, *S[nm], win={"wave": 13, "step1": 9, "rub": 6}.get(nm, 4))
MEG_CLAPS["ear"] = [EAR_CLAP]
BR_CLAPS = clap_frames(brian, *S["answer"])
print("MEG_CLAPS", MEG_CLAPS); print("BR_CLAPS", BR_CLAPS)
def hands_mid(arm, f):
    return (W(arm, "LeftHand", f) + W(arm, "RightHand", f)) / 2 + V(0, -0.04, 0.02)
# wave: slow-motion qarsaklardan zarb to'lqinlari
wv0, wv1 = S["wave"]
for i, f in enumerate(MEG_CLAPS["wave"]):
    shockwave(hands_mid(megan, f), f, 80 if i == 0 else 60, 6.5 if i == 0 else 4.5, rng("wave"), strength=6.0, alpha=1.0 if i == 0 else 0.6, pw=1.4, tilt=-14)
for f in MEG_CLAPS["hook"][:3]:
    shockwave(hands_mid(megan, f), f, 14, 3.0, rng("hook"), strength=4.0, alpha=0.3)
# quloq oldidagi qarsak
shockwave(hands_mid(megan, EAR_CLAP), EAR_CLAP, 22, 2.2, rng("ear"), strength=7.0, alpha=1.0, r0=0.01)
shockwave(hands_mid(megan, EAR_CLAP), EAR_CLAP + 3, 22, 1.4, rng("ear"), strength=5.0, alpha=0.6, r0=0.01)
# javob qarsagi
for f in BR_CLAPS[:4]:
    shockwave(hands_mid(brian, f), f, 14, 1.6, rng("answer"), strength=4.0, alpha=0.45)

# ======================================================================
# 7) KAMERALAR
# ======================================================================
CAMS = {}
def camera(name, lens, fstop=None, clip=0.02):
    d = bpy.data.cameras.new(name); d.lens = lens; d.sensor_fit = "VERTICAL"; d.sensor_height = 24; d.clip_start = clip
    d.clip_end = 300
    c = bpy.data.objects.new(name, d); sc.collection.objects.link(c)
    if fstop: d.dof.use_dof = True; d.dof.aperture_fstop = fstop
    return c
_prev = {}
def look(c, f, pos, tgt, roll=0.0, focus=None):
    pos = Vector(pos); tgt = Vector(tgt)
    q = (tgt - pos).to_track_quat("-Z", "Y")
    if roll: q = q @ Euler((0, 0, R(roll))).to_quaternion()
    e = q.to_euler("XYZ", _prev[c.name]) if c.name in _prev else q.to_euler()
    _prev[c.name] = e.copy()
    c.location = pos; c.rotation_euler = e
    c.keyframe_insert("location", frame=f); c.keyframe_insert("rotation_euler", frame=f)
    if focus is not None and c.data.dof.use_dof:
        c.data.dof.focus_distance = (Vector(focus) - pos).length; c.data.keyframe_insert("dof.focus_distance", frame=f)
def shot(name, lens, fn, fstop=None, clip=0.02, lens_keys=None, shake=0.0, shake_frames=(), seed=1, roll=None):
    """fn(f, t) -> (pos, tgt, focus) — har kadr uchun (t 0..1)."""
    a, b = S[name]; c = camera("cam_" + name, lens, fstop, clip); CAMS[name] = c
    rnd = random.Random(seed)
    for f in range(a, b + 1):
        t = (f - a) / max(1, b - a)
        pos, tgt, foc = fn(f, t)
        amp = 0.0
        for kf in shake_frames:
            if 0 <= f - kf < 9: amp = max(amp, shake * (1 - (f - kf) / 9) ** 2)
        if amp: pos = pos + V(rnd.uniform(-amp, amp), rnd.uniform(-amp, amp), rnd.uniform(-amp, amp))
        look(c, f, pos, tgt, roll=(roll(t) if roll else 0.0), focus=foc)
    if lens_keys:
        for t, l in lens_keys: c.data.lens = l; c.data.keyframe_insert("lens", frame=int(a + t * (b - a)))
    return c
def eo(t, k=3.0): return 1 - (1 - t) ** k                              # ease-out
def ei(t, k=3.0): return t ** k                                        # ease-in

sc.frame_set(60)
MH = HP(megan, 60, (0, 0.08, 0.1))                                     # Megan yuzi (tik turgan, kinozal)
EYES = lambda f: HP(megan, f, (0, 0.088, 0.135))
print("MEG FACE", MH)
# 1 hook: qo'llar oldidan crash zoom-out (kran yuqoriga-orqaga)
def f_hook(f, t):
    h = hands_mid(megan, f)
    u = eo(min(1, t * 1.25), 3.2)
    dirv = V(0.32, -1.0, 0.42).normalized()
    pos = h + dirv * (0.32 + 7.2 * u) + V(0, 0, 0.3 * u)
    tgt = lerp(h, MEG + V(0, -0.6, 1.0), u)
    return pos, tgt, lerp(h, MH, u)
shot("hook", 22, f_hook, fstop=2.8, shake=0.02, shake_frames=MEG_CLAPS["hook"][:3], seed=2)
# 2 alone: ekran tomondan, boshlar ortidan push-in (Megan markazda)
def f_alone(f, t):
    pos = lerp(V(0.55, -2.4, 1.75), V(0.25, -0.75, 1.95), eo(t, 2))
    return pos, MH + V(0, 0, -0.35), MH
shot("alone", 32, f_alone, fstop=2.8, seed=3)
# 3 rub: yuzga yaqin, orbit
def f_rub(f, t):
    ang = R(-35 + 50 * t)
    pos = MH + V(math.sin(ang) * 0.95, -math.cos(ang) * 0.95, -0.12)
    return pos, MH + V(0, 0, -0.22), MH
shot("rub", 60, f_rub, fstop=2.0, seed=4)
# 4 rubhands: qo'llar makro
HANDS_R = hands_mid(megan, 160)
def f_rubhands(f, t):
    h = hands_mid(megan, f)
    pos = h + V(0.3 - 0.12 * t, -0.72 + 0.1 * t, 0.1)
    return pos, h, h
shot("rubhands", 55, f_rubhands, fstop=4.0, seed=5, clip=0.005)
# 5 xato: yuzga crash zoom-in
def f_xato(f, t):
    u = eo(min(1, t * 2.2), 4)
    pos = MH + V(0.05, -1.7 + 1.25 * u, 0.05)
    return pos, MH + V(0, 0, -0.03), MH
shot("xato", 45, f_xato, fstop=2.0, seed=6, lens_keys=[(0, 35), (0.45, 70), (1, 74)])
# 6 wave: zarb to'lqini ortidan uchish (qo'llar yonidan -> oldingi qatorlar ustiga)
W0 = hands_mid(megan, MEG_CLAPS["wave"][0]) if MEG_CLAPS["wave"] else MH + V(0, -0.3, -0.35)
def f_wave(f, t):
    u = ease(t)
    pos = lerp(V(1.3, -1.9, 1.6), V(0.7, -0.4, 1.85), u)
    return pos, W0 + V(0, 0, 0.15), W0
shot("wave", 24, f_wave, fstop=4.0, seed=7, shake=0.015, shake_frames=MEG_CLAPS["wave"], roll=lambda t: -8 + 10 * t)
# 7 three: shiftdan kran pastga
def f_three(f, t):
    pos = lerp(V(2.2, -3.5, 6.6), V(1.6, -2.2, 4.4), eo(t, 2))
    return pos, MEG + V(-0.3, -1.2, 0.8), MH
shot("three", 18, f_three, fstop=5.6, seed=8)
# 8 step1: polga yaqin past burchak, sekin dolly
def f_step1(f, t):
    pos = lerp(MEG + V(0.62, -0.45, 0.3), MEG + V(0.52, -0.42, 0.34), ease(t))   # o'rindiqlar orasida (ray_cast bilan tekshirilgan)
    return pos, MH + V(0, 0, -0.45), MH
shot("step1", 16, f_step1, fstop=3.2, seed=9, roll=lambda t: 6 - 4 * t)
# 9 eyes: ko'zlar ekstremal yaqin plan
def f_eyes(f, t):
    e = EYES(f)
    return e + V(0.03, -0.42 + 0.06 * t, 0.0), e, e
shot("eyes", 95, f_eyes, fstop=2.2, seed=10, clip=0.005)
# 10 stare: yuzlar bo'ylab yon dolly (oxiri Brian)
FACES = {nm: HP(FILL[nm][1], 470, (0, 0.08, 0.1)) for nm in FILL}
BRF = HP(brian, 470, (0, 0.08, 0.1))
KATE_P = {f: HP(FILL["kate"][1], f, (0, 0.08, 0.1)) for f in range(S["stare"][0], S["stare"][1] + 1)}
def f_stare(f, t):
    # o'rtadagi yo'l o'rindiq/Megan ichidan o'tardi (qora kadrlar): Kate -> Brian jump cut
    if t < 0.3:
        u = t / 0.3
        tg = KATE_P[f]
        return tg + lerp(V(0.35, 0.95, 0.1), V(0.3, 0.9, 0.08), u), tg, tg
    u = ease((t - 0.3) / 0.7)
    return BRF + lerp(V(0.3, 0.9, 0.1), V(0.38, 0.88, 0.12), u), BRF, BRF
shot("stare", 50, f_stare, fstop=2.4, seed=11)
# 11 follow: ko'cha, oldidan orqaga yuruvchi past kamera
def f_follow(f, t):
    bp = lerp(BW0, BW1, t)
    pos = bp + V(-0.9, 2.6 - 0.4 * t, 0.45)
    tgt = lerp(bp, lerp(MW0, MW1, t), 0.45) + V(0, 0, 1.15)
    return pos, tgt, bp + V(0, 0, 1.4)
shot("follow", 22, f_follow, fstop=3.5, seed=12, roll=lambda t: -4 + 3 * t)
# 12 every: uy oldida orbit
MID_E = (M_EVERY + B_EVERY) / 2
def f_every(f, t):
    ang = R(200 + 40 * t)
    pos = MID_E + V(math.cos(ang) * 3.0, math.sin(ang) * 3.0, 0.7 - 0.25 * t)
    return pos, MID_E + V(0, 0, 1.2), M_EVERY + V(0, 0, 1.5)
shot("every", 24, f_every, fstop=4.0, seed=13)
# 13 park: trotuar darajasidan, mashina va Megan
def f_park(f, t):
    pos = M_PARK + V(-0.25 + 0.15 * t, -2.2 + 0.3 * t, 0.35)
    return pos, PARK + V(0.6, 2.0 - 0.8 * t, 0.65), M_PARK + V(0, 0, 1.3)
shot("park", 18, f_park, fstop=4.0, seed=14)
# 14 eat: oshxona push-in
def f_eat(f, t):
    pos = lerp(TABLE + V(0.9, -1.9, 1.45), TABLE + V(0.6, -1.35, 1.35), eo(t, 2))
    return pos, (CHAIR + M_EAT) / 2 + V(0, 0, 1.2), CHAIR + V(0, 0, 1.15)
shot("eat", 26, f_eat, fstop=3.2, seed=15)
# 15 sleep: oyoq tomondan tez dolly
def f_sleep(f, t):
    pos = lerp(BEDC + V(-2.0, 1.9, 1.7), BEDC + V(-1.55, 1.6, 1.5), eo(t))
    return pos, BEDC + V(0.15, 0.45, 0.85), M_BED + V(-0.5, 0, 1.3)
shot("sleep", 24, f_sleep, fstop=3.5, seed=16)
# 16 night: karavot darajasidan past burchak, Megan siluet
BH_L = HP(brian, 740, (0, 0.08, 0.0))
def f_night(f, t):
    pos = lerp(BEDC + V(0.95, -0.75, MT + 0.18), BEDC + V(0.9, -0.5, MT + 0.22), ease(t))
    return pos, M_BED + V(-0.1, 0, 1.15), M_BED + V(0, 0, 1.4)
shot("night", 20, f_night, fstop=2.8, seed=17)
# 17 ear: quloq makro, qo'llar tepada
def ear_pt(f):
    sc.frame_set(f)
    M = brian.matrix_world @ brian.pose.bones["mixamorig:Head"].matrix
    x = M.col[0].xyz.normalized()
    s_ = 1 if x.z > 0 else -1
    return HP(brian, f, (s_ * 0.078, 0.07, -0.01))
EAR = ear_pt(830)
HM_E = hands_mid(megan, EAR_CLAP)
print("EAR", EAR, "HANDS at clap", HM_E)
def f_ear(f, t):
    pos = EAR + V(0.13 - 0.03 * t, -0.24 + 0.03 * t, 0.16)
    tgt = lerp(EAR, HM_E, 0.4)
    return pos, tgt, EAR
shot("ear", 16, f_ear, fstop=5.6, seed=18, clip=0.003, shake=0.03, shake_frames=[EAR_CLAP])
# 18 wait: qorong'ida orqa tomondan sekin push-in
def f_wait(f, t):
    pos = lerp(BH_L + V(-0.55, 0.75, 0.45), BH_L + V(-0.35, 0.5, 0.32), ease(t))
    return pos, BH_L, BH_L
shot("wait", 40, f_wait, fstop=2.8, seed=19)
# 19 answer: past burchak keng plan, orbit
ANS_MID = (B_SIT + M_ANS) / 2
def f_answer(f, t):
    ang = R(-25 + 22 * t)
    base = ANS_MID + V(-1.9, 0, 0)
    pos = ANS_MID + V(-math.cos(ang) * 1.9, math.sin(ang) * 1.9, 0.38)
    return pos, ANS_MID + V(0.15, 0, 1.0), B_SIT + V(0, 0, 1.1)
shot("answer", 18, f_answer, fstop=4.0, seed=20, shake=0.006, shake_frames=BR_CLAPS)
for f, n in SHOTS:
    m = sc.timeline_markers.new(n, frame=f); m.camera = CAMS[n]
sc.camera = CAMS["hook"]

# ======================================================================
# 8) YORUG'LIK
# ======================================================================
w = bpy.data.worlds.new("world"); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes["Background"]
for f, n in SHOTS:
    col = (0.02, 0.025, 0.05)
    if n in ("follow", "every", "park"): col = (0.015, 0.025, 0.06)
    if n in ("night", "ear", "wait", "answer"): col = (0.004, 0.006, 0.012)
    bg.inputs[0].default_value = (*col, 1); bg.inputs[0].keyframe_insert("default_value", frame=f)
interp(w.node_tree, "CONSTANT")
# --- kinozal: zal chiroqlari yoniq (film tugagan) ---
for y in (-6, -2, 2, 6):
    for x in (HALL_X0 + 0.8, HALL_X1 - 0.8):
        spot(f"dl{x}{y}", (x, y, HALL_Z - 0.05), empty("dlT", (x, y, 0)), (1.0, 0.75, 0.5), lights_for(CINEMA, 650), angle=70)
area("cin_fill", (0.5, -3.0, 5.5), 4.0, (0.55, 0.62, 1.0), lights_for(CINEMA, 380), target=empty("cfT", (0, 2.5, 1.2)))
area("cin_back", (0.0, 7.0, 5.5), 3.0, (1.0, 0.7, 0.45), lights_for(CINEMA, 300), target=empty("cbT", (0, 2.0, 1.2)))
area("scr_glow", (-1.2, HALL_Y0 + 1.0, 3.6), 1.0, (0.7, 0.8, 1.0), lights_for(CINEMA, 250), shape=(9.0, 4.0)).rotation_euler = (R(90), 0, 0)
mhT = empty("mhT", tuple(MH))
area("stare_key", (1.6, 0.2, 3.6), 1.5, (1.0, 0.85, 0.7), lights_for(rng("stare", "alone"), 160), target=empty("stT", (0.2, 1.5, 1.3)))
area("meg_key", tuple(MH + V(0.8, -1.1, 0.5)), 0.6, (1.0, 0.9, 0.8), lights_for(rng("rub", "rubhands", "xato", "eyes", "step1", "alone"), 30), target=mhT)
area("meg_rim", tuple(MH + V(-0.8, 0.9, 0.6)), 0.5, (1.0, 0.62, 0.35), lights_for(rng("rub", "xato", "eyes", "hook", "step1"), 22), target=mhT)
hT = empty("hT", tuple(HANDS_R))
area("hands_key", tuple(HANDS_R + V(0.4, -0.5, 0.4)), 0.3, (1.0, 0.9, 0.8), lights_for(rng("rubhands", "wave"), 10), target=hT)
# --- ko'cha: oy (ko'k), chiroqlar (iliq) ---
moon = bpy.data.objects.new("moon", bpy.data.lights.new("moon", "SUN")); sc.collection.objects.link(moon)
moon.rotation_euler = (R(50), 0, R(-60)); moon.data.color = (0.55, 0.65, 1.0); moon.data.angle = R(1)
for f, e in lights_for(STREET, 0.4): moon.data.energy = e; moon.data.keyframe_insert("energy", frame=f)
interp(moon.data, "CONSTANT")
for i, (x, y, z) in enumerate(LAMPS):
    if -30 < y < 25:
        point(f"slamp{i}", (x, y, z), 0.3, (1.0, 0.7, 0.4), lights_for(STREET, 900))
point("porch_l", (HX0 - 0.4, 0.8, 2.1), 0.15, (1.0, 0.8, 0.5), lights_for(rng("every", "park"), 140))
area("door_spill", (HX0 + 1.2, 0, 1.6), 1.2, (1.0, 0.78, 0.5), lights_for(rng("every"), 250), target=empty("dsT", (HX0 - 3, 0, 0)))
area("street_key", (RX + 3.5, -10.0, 3.0), 2.0, (0.75, 0.82, 1.0), lights_for(rng("follow"), 260), target=empty("skT", (RX + 5.1, -12, 1.2)))
area("every_key", tuple(MID_E + V(-1.5, -2.0, 2.4)), 1.5, (0.8, 0.85, 1.0), lights_for(rng("every"), 140), target=empty("ekT", tuple(MID_E + V(0, 0, 1.2))))
area("park_key", tuple(M_PARK + V(-1.0, -2.0, 2.5)), 1.5, (0.8, 0.85, 1.0), lights_for(rng("park"), 150), target=empty("pkT", tuple(M_PARK + V(0, 0, 1.2))))
tail = point("taillight", (0, 2.7, 0.75), 0.4, (1.0, 0.05, 0.02), lights_for(rng("park"), 60)); tail.parent = car
hl = spot("headlights", (0, -2.8, 0.7), empty("hlT", (0, -12, 0.0), car), (1.0, 0.95, 0.85), lights_for(rng("park"), 1500), angle=60)
hl.parent = car
# --- oshxona: osma chiroq (iliq), deraza tomondan sovuq to'ldiruvchi ---
point("pend_l", tuple(TABLE + V(0, 0.1, 1.95)), 0.15, (1.0, 0.75, 0.45), lights_for(KITCHEN, 260))
area("k_fill", tuple(KC + V(1.5, -2.4, 2.2)), 2.0, (0.75, 0.85, 1.0), lights_for(KITCHEN, 220), target=empty("kfT", tuple(CHAIR + V(0, 0, 1.0))))
area("k_rim", tuple(KC + V(-1.5, 2.0, 2.3)), 1.5, (1.0, 0.7, 0.45), lights_for(KITCHEN, 150), target=empty("krT", tuple(CHAIR + V(0, 0.5, 1.2))))
# --- yotoqxona: sleep — tungi chiroq; night/ear/wait/answer — faqat oy nuri ---
point("nlamp", tuple(NS + V(0, 0, 0.95)), 0.12, (1.0, 0.72, 0.4), lights_for(rng("sleep"), 70))
area("room_warm", tuple(BEDC + V(-0.5, 0.6, 2.5)), 1.5, (1.0, 0.8, 0.55), lights_for(rng("sleep"), 120), target=empty("rwT", tuple(BEDC + V(0, 0.5, 0.7))))
area("moon_win", tuple(WC + V(0.8, 0, 0.5)), 1.0, (0.45, 0.6, 1.0), lights_for(rng("night", "ear", "wait", "answer"), 170),
     target=empty("mwT", tuple(BEDC + V(0.3, 0.6, 0.9))))
area("moon_rim", tuple(BEDC + V(1.1, 1.6, 2.2)), 0.8, (0.5, 0.62, 1.0), lights_for(rng("night", "answer"), 45), target=empty("mrT", tuple(M_BED + V(0, 0, 1.3))))
area("ear_fill", tuple(EAR + V(-0.4, 0.3, 0.5)), 0.3, (0.6, 0.7, 1.0), lights_for(rng("ear", "wait"), 6), target=empty("efT", tuple(EAR)))
area("ans_fill", tuple(ANS_MID + V(-1.5, -0.4, 1.8)), 1.0, (0.55, 0.65, 1.0), lights_for(rng("answer"), 60), target=empty("afT", tuple(ANS_MID + V(0, 0, 1.0))))
# quloq oldidagi qarsak: qisqa oq chaqnash nuri
fl = point("ear_flash", tuple(HM_E), 0.05, (0.7, 0.85, 1.0), [(1, 0), (EAR_CLAP, 0), (EAR_CLAP + 1, 25), (EAR_CLAP + 4, 4), (EAR_CLAP + 8, 0)])
interp(fl.data, "LINEAR")

# ======================================================================
# 9) RENDER
# ======================================================================
for o in cin: vis(o, CINEMA)
for o in strt: vis(o, STREET + rng("sleep", "night", "ear", "wait", "answer"))   # uy devorlari yotoqxonani o'rab turadi
for o in kit: vis(o, KITCHEN)
for o in bed_objs:
    if o.type != "EMPTY": vis(o, BEDROOM, recursive=False)
ev = os.environ.get("EVENTS")
if ev:
    json.dump({"shots": SHOTS, "meg": MEG_CLAPS, "brian": BR_CLAPS, "ear": EAR_CLAP, "end": END}, open(ev, "w"))
r = sc.render
r.engine = "CYCLES"; sc.cycles.device = "CPU"
sc.cycles.samples = int(os.environ.get("SAMPLES", 8)); sc.cycles.use_adaptive_sampling = True
sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5; sc.cycles.transparent_max_bounces = 16
sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
sc.cycles.light_sampling_threshold = 0.02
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
if os.environ.get("DEBUG"):
    for f in map(int, os.environ["DEBUG"].split(",")):
        sc.frame_set(f); cam = sc.camera
        print("DBG", f, cam.name, tuple(round(x, 3) for x in cam.matrix_world.translation), "fwd", tuple(round(x, 3) for x in (cam.matrix_world.to_3x3() @ V(0, 0, -1))),
              "brian hide", broot.hide_render, brian.hide_render, "megan hide", megan.hide_render)
        dg = bpy.context.evaluated_depsgraph_get()
        hit = sc.ray_cast(dg, cam.matrix_world.translation, cam.matrix_world.to_3x3() @ V(0, 0, -1))
        print("  hit", hit[0], hit[4].name if hit[4] else None, (hit[1] - cam.matrix_world.translation).length if hit[0] else None)
