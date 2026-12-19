# Qo'l silkitish — Zack D. Films uslubida 32.5 s video (781 kadr, 24 fps, 9:16) + logo kartasi (montaj.sh).
# Ovoz: foydalanuvchining o'zbekcha ovozi (Whisper bilan matnga o'girilgan, STORYBOARD.md).
# Asos: zack_test/qarsak/qarsak.py (ko'cha, yordamchilar, kameralar) + mixchar.py.
# Assetlar: zack_test/tools/get_silkitish.sh
# Render: OUT=/tmp/claude-0/frames/ SAMPLES=8 PCT=40 /tmp/claude-0/bvenv/bin/python -I zack_test/silkitish/silkitish.py --render
# Sinov:  FRAMES=20,120,200,420,560,700 PCT=35 OUT=/tmp/claude-0/test/ ... --render
# Voqealar (tovush uchun): EVENTS=/tmp/claude-0/silkitish_events.json
#
# Joylar (dunyo koordinatasi):
#   KO'CHA   — yo'l x=0 bo'ylab (Y o'qi); Megan chap trotuarda (x=-5), Joe o'ng trotuarda (x=5.1), chiroq ustuni (-4.55,-2).
#   UY ICHI  — mehmonxona x 97..103, y -3..2.5; orqa devorda (y=2.5) 3 ta deraza, tashqarida Megan.
#   TO'Y ZALI — x -105..-95, y -9..9; yo'lak x=-100, altar +Y da.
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
random.seed(11)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = 24
END = 781
sc.frame_start, sc.frame_end = 1, END

# ---------------- kadrlar (ovoz so'zlariga bog'langan, STORYBOARD.md) ----------------
SHOTS = [(1, "hook"), (36, "back"), (83, "behind"), (153, "hair"), (228, "xato"), (251, "liar"), (309, "three"),
         (341, "wave"), (403, "climb"), (440, "top"), (479, "follow"), (525, "windows"), (587, "wedding"),
         (620, "priest"), (673, "stand"), (723, "answer")]
S = {}
for i, (f, n) in enumerate(SHOTS):
    S[n] = (f, (SHOTS[i + 1][0] - 1) if i + 1 < len(SHOTS) else END)
def rng(*names): return [S[n] for n in names]
DAY = rng("hook", "back", "behind", "hair", "xato", "liar", "three", "wave", "climb", "top")
NIGHT = rng("follow")
HOME = rng("windows")
HALL = rng("wedding", "priest", "stand", "answer")
POPS = [525, 546, 566]                                   # derazalarda paydo bo'lish kadrlari

# ---------------- yordamchilar (qarsak.py dan) ----------------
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


def tree(name, loc, h=4.0, r=1.6, seed=0, coll=None):
    """oddiy daraxt: tana + 3 ta g'ovak (displace) toj"""
    rr = random.Random(seed); out = []
    out.append(cyl(name + "_trunk", 0.13, h * 0.55, (loc[0], loc[1], loc[2] + h * 0.275), BARK, verts=12))
    for k in range(3):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=r * rr.uniform(0.65, 0.9), location=(0, 0, 0))
        o = bpy.context.object; o.name = name + f"_crown{k}"; o.data.materials.append(LEAF)
        o.location = (loc[0] + rr.uniform(-0.5, 0.5), loc[1] + rr.uniform(-0.5, 0.5), loc[2] + h * 0.62 + rr.uniform(0, 1.0))
        for p in o.data.polygons: p.use_smooth = True
        noisy(o, 0.45, 0.6); out.append(o)
    return out

def bush(name, loc, r=0.6, seed=0):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=r, location=(0, 0, 0))
    o = bpy.context.object; o.name = name; o.data.materials.append(LEAF)
    o.location = loc; o.scale = (1.3, 1.0, 0.8)
    for p in o.data.polygons: p.use_smooth = True
    noisy(o, 0.25, 0.35); return o

BARK = mat("bark", (0.12, 0.08, 0.05), 0.9)
LEAF = mat("leaf", (0.06, 0.16, 0.03), 0.8, sheen=0.4)
_ln = LEAF.node_tree.nodes; _lv = _ln.new("ShaderNodeTexVoronoi"); _lv.inputs["Scale"].default_value = 18
_lr = _ln.new("ShaderNodeValToRGB"); _lr.color_ramp.elements[0].color = (0.03, 0.09, 0.015, 1); _lr.color_ramp.elements[1].color = (0.12, 0.26, 0.05, 1)
LEAF.node_tree.links.new(_lv.outputs["Distance"], _lr.inputs[0]); LEAF.node_tree.links.new(_lr.outputs[0], _ln["Principled BSDF"].inputs["Base Color"])
_lb = _ln.new("ShaderNodeBump"); _lb.inputs["Strength"].default_value = 0.6
LEAF.node_tree.links.new(_lv.outputs["Distance"], _lb.inputs["Height"]); LEAF.node_tree.links.new(_lb.outputs[0], _ln["Principled BSDF"].inputs["Normal"])

# ======================================================================
# 1) KO'CHA (kunduz va tun; qarsak.py ko'chasi asosida)
# ======================================================================
strt = []
def S_(o):
    if isinstance(o, list): strt.extend(o); return o
    strt.append(o); return o
RX = 0.0
asph = pbr("asphalt", "asphalt_02", 0.25)
pave = pbr("pavement", "concrete_pavement", 0.5)
grass = mat("grass", (0.05, 0.12, 0.03), 0.95)
_gn = grass.node_tree.nodes; _gz = _gn.new("ShaderNodeTexNoise"); _gz.inputs["Scale"].default_value = 4
_gr = _gn.new("ShaderNodeValToRGB"); _gr.color_ramp.elements[0].color = (0.04, 0.09, 0.02, 1); _gr.color_ramp.elements[1].color = (0.11, 0.2, 0.05, 1)
grass.node_tree.links.new(_gz.outputs["Fac"], _gr.inputs[0]); grass.node_tree.links.new(_gr.outputs[0], _gn["Principled BSDF"].inputs["Base Color"])
_gz2 = _gn.new("ShaderNodeTexNoise"); _gz2.inputs["Scale"].default_value = 900
_gb = _gn.new("ShaderNodeBump"); _gb.inputs["Strength"].default_value = 0.5
grass.node_tree.links.new(_gz2.outputs["Fac"], _gb.inputs["Height"]); grass.node_tree.links.new(_gb.outputs[0], _gn["Principled BSDF"].inputs["Normal"])
S_(plane("road", (8, 140), (RX, 0, 0), asph))
lane = mat("lane", (0.85, 0.82, 0.7), 0.6)
for y in range(-66, 70, 6): S_(box("lane", (0.12, 3.0, 0.004), (RX, y, 0.002), lane))
for sx in (-1, 1):
    S_(box("curb", (0.2, 140, 0.14), (RX + sx * 4.1, 0, 0.07), pave))
S_(box("walkL", (2.2, 140, 0.14), (RX - 5.3, 0, 0.07), pave))
S_(box("walkR", (1.8, 140, 0.14), (RX + 5.1, 0, 0.07), pave))
S_(plane("lawnL", (16, 140), (RX - 14.4, 0, 0.12), grass))
S_(plane("lawnR", (16, 140), (RX + 14.0, 0, 0.12), grass))
siding = pbr("siding", "painted_plaster_wall", 0.8, tint=(0.95, 0.85, 0.6))
siding2 = pbr("siding2", "painted_plaster_wall", 0.8, tint=(0.62, 0.78, 0.68))
siding3 = pbr("siding3", "painted_plaster_wall", 0.8, tint=(0.85, 0.6, 0.5))
roof_m = mat("roof", (0.18, 0.08, 0.06), 0.75)
winlit = mat("winlit", (1.0, 0.78, 0.45), emit=3.0)
windark = mat("windark", (0.03, 0.04, 0.06), 0.05, coat=1.0)
trim = mat("trim", (0.92, 0.92, 0.9), 0.4)
for f, e in ((1, 0.0), (S["follow"][0], 3.0)):
    _we = winlit.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]; _we.default_value = e; _we.keyframe_insert("default_value", frame=f)
interp(winlit.node_tree, "CONSTANT")
def fake_house(cx, cy, w, d, h, side, m):
    S_(box("fh", (w, d, h), (cx, cy, h / 2 + 0.12), m))
    S_(box("fh_roof", (w * 0.75, d + 0.4, 0.14), (cx - side * w * 0.18, cy, h + 0.55), roof_m, rot=(0, side * 32, 0)))
    S_(box("fh_roof2", (w * 0.75, d + 0.4, 0.14), (cx + side * w * 0.18, cy, h + 0.55), roof_m, rot=(0, -side * 32, 0)))
    fx = cx - side * (w / 2 + 0.01)
    for i, dy in enumerate((-d * 0.3, d * 0.3)):
        S_(box("fh_win", (0.03, 1.1, 1.1), (fx, cy + dy, 1.6), winlit if random.random() < 0.6 else windark))
        S_(box("fh_wf", (0.06, 1.25, 0.08), (fx - side * 0.01, cy + dy, 1.0), trim))
    S_(box("fh_door", (0.04, 0.95, 2.05), (fx, cy, 1.12), mat("fdoor", (0.3, 0.12, 0.06), 0.4)))
for y in range(-62, 66, 13):
    fake_house(RX + 15.0, y + random.uniform(-1, 1), 6, 9, 3.0, +1, random.choice([siding, siding2, siding3]))
    fake_house(RX - 16.0, y + 6 + random.uniform(-1, 1), 6, 9, 3.0, -1, random.choice([siding, siding2, siding3]))
for i, y in enumerate(range(-50, 60, 9)):
    if not (-12 < y + 3 < 9): S_(tree(f"treeL{i}", (RX - 8.4 + random.uniform(-0.6, 0.6), y + 3 + random.uniform(-2, 2), 0.12), 4.2 + random.uniform(-0.5, 1), 1.5, seed=i))
    if not (-4 < y < 6): S_(tree(f"treeR{i}", (RX + 8.0 + random.uniform(-0.6, 0.6), y + random.uniform(-2, 2), 0.12), 4.0 + random.uniform(-0.5, 1), 1.4, seed=50 + i))
# chiroq ustunlari: tepasi yassi "toj" (Megan shu tojga chiqadi)
pole_m = mat("pole", (0.08, 0.09, 0.1), 0.35, metal=0.85)
lamp_m = mat("lamp", (1.0, 0.8, 0.5), emit=0.0)
_le = lamp_m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
for f, e in ((1, 0.0), (S["follow"][0], 25.0), (S["follow"][1] + 1, 0.0)): _le.default_value = e; _le.keyframe_insert("default_value", frame=f)
interp(lamp_m.node_tree, "CONSTANT")
POLE_H = 4.6
LAMPS = []
POLE = V(RX - 4.55, -2.0, 0.14)
for y in range(-50, 66, 16):
    for sx in (-1, 1):
        x = RX + sx * 4.55; yy = y + (8 if sx > 0 else 0)
        if sx < 0 and y == -2: yy = POLE.y
        S_(cyl("pole", 0.07, POLE_H, (x, yy, POLE_H / 2 + 0.14), pole_m, verts=20))
        S_(cyl("pole_base", 0.14, 0.4, (x, yy, 0.34), pole_m, verts=20))
        S_(cyl("crown", 0.32, 0.12, (x, yy, POLE_H + 0.2), pole_m, verts=32))
        S_(cyl("lampglass", 0.26, 0.04, (x, yy, POLE_H + 0.125), lamp_m, verts=32))
        LAMPS.append(V(x, yy, POLE_H))
CROWN_Z = POLE_H + 0.26
# bitta mashina (BlenderKit Audi), o'ng yo'l chetida
car = import_gltf(BK + "c3c28d91_u.glb", (RX + 2.8, -7.5, 0), 0, 1.0); car.name = "CAR"; S_(car)
# tungi ko'cha: uy oldidagi butalar (follow)
for i in range(7):
    S_(bush(f"bushF{i}", (RX + 6.9, 15.5 + i * 1.6 + random.uniform(-0.3, 0.3), 0.3), 0.55 + random.uniform(0, 0.2), seed=i))

# ======================================================================
# 2) UY ICHI (mehmonxona, orqa devorda 3 ta deraza)
# ======================================================================
home = []
def H_(o): home.append(o); return o
HC = V(100.0, 0.0, 0.0)
RX0, RX1, RY0, RY1, RH = 97.0, 103.0, -3.0, 2.5, 2.7
WINS = [98.5, 100.0, 101.5]; WW, WZ0, WZ1 = 1.0, 0.95, 2.1
wall_h = pbr("h_wall", "painted_plaster_wall", 0.6, tint=(0.75, 0.62, 0.48))
H_(plane("h_floor", (RX1 - RX0, RY1 - RY0), ((RX0 + RX1) / 2, (RY0 + RY1) / 2, 0.0), pbr("h_floor_m", "laminate_floor_02", 0.5)))
# orqa devor (teshiklar bilan): X bo'ylab bo'laklar
xs = sorted({RX0, RX1} | {w - WW / 2 for w in WINS} | {w + WW / 2 for w in WINS})
for a, b in zip(xs[:-1], xs[1:]):
    hole = any(abs((a + b) / 2 - w) < WW / 2 for w in WINS)
    if not hole:
        H_(box("h_wb", (b - a, 0.15, RH), ((a + b) / 2, RY1 + 0.075, RH / 2), wall_h)); continue
    H_(box("h_wb_lo", (b - a, 0.15, WZ0), ((a + b) / 2, RY1 + 0.075, WZ0 / 2), wall_h))
    H_(box("h_wb_hi", (b - a, 0.15, RH - WZ1), ((a + b) / 2, RY1 + 0.075, (WZ1 + RH) / 2), wall_h))
for w in WINS:
    for nm, sz, off in (("wf_t", (WW + 0.12, 0.2, 0.06), (0, 0, WZ1 + 0.03)), ("wf_b", (WW + 0.2, 0.26, 0.05), (0, -0.03, WZ0 - 0.02)),
                        ("wf_l", (0.06, 0.2, WZ1 - WZ0), (-WW / 2 - 0.03, 0, (WZ0 + WZ1) / 2 - WZ0 - (WZ1 - WZ0) / 2 + (WZ1 + WZ0) / 2 - (WZ0 + WZ1) / 2)),
                        ("wf_r", (0.06, 0.2, WZ1 - WZ0), (WW / 2 + 0.03, 0, 0))):
        z = off[2] if nm in ("wf_t", "wf_b") else (WZ0 + WZ1) / 2
        H_(box(nm, sz, (w + off[0], RY1 + 0.075 + off[1], z), trim))
    H_(box("wf_mid", (0.04, 0.1, WZ1 - WZ0), (w, RY1 + 0.09, (WZ0 + WZ1) / 2), trim))
    H_(box("wf_hz", (WW, 0.1, 0.04), (w, RY1 + 0.09, (WZ0 + WZ1) / 2 + 0.12), trim))
H_(box("h_wl", (0.15, RY1 - RY0, RH), (RX0 - 0.075, (RY0 + RY1) / 2, RH / 2), wall_h))
H_(box("h_wr", (0.15, RY1 - RY0, RH), (RX1 + 0.075, (RY0 + RY1) / 2, RH / 2), wall_h))
H_(box("h_wf", (RX1 - RX0, 0.15, RH), ((RX0 + RX1) / 2, RY0 - 0.075, RH / 2), wall_h))
H_(box("h_ceil", (RX1 - RX0, RY1 - RY0, 0.1), ((RX0 + RX1) / 2, (RY0 + RY1) / 2, RH + 0.05), mat("h_ceil_m", (0.85, 0.84, 0.8), 0.8)))
H_(box("h_base", (RX1 - RX0, 0.02, 0.1), ((RX0 + RX1) / 2, RY1 - 0.01, 0.05), trim))
SOFA = V(100.0, 1.25, 0.0)
H_(import_gltf(PH + "Sofa_01/Sofa_01.gltf", tuple(SOFA), 0, 1.0))
H_(import_gltf(PH + "modern_coffee_table_01/modern_coffee_table_01.gltf", (100.0, -0.2, 0), 0, 1.0))
H_(import_gltf(PH + "potted_plant_01/potted_plant_01.gltf", (102.5, 2.0, 0), 20, 1.3))
H_(import_gltf(PH + "fancy_picture_frame_01/fancy_picture_frame_01.gltf", (RX0 + 0.03, 0.3, 1.6), -90, 1.3))
H_(plane("h_rug", (2.6, 1.8), (100.0, 0.0, 0.006), mat("h_rug_m", (0.42, 0.16, 0.12), 0.95)))
H_(cyl("floorlamp", 0.015, 1.5, (98.3, 1.9, 0.75), pole_m)); H_(cyl("fl_shade", 0.2, 0.3, (98.3, 1.9, 1.6), mat("fl_sh", (1.0, 0.85, 0.6), 0.6, emit=3.0)))
# tashqarisi (tun): yer, butalar, panjara, uzoqda chiroqli uylar
H_(plane("h_out", (30, 14), (100.0, 9.5, -0.02), grass))
for i, x in enumerate((97.6, 99.25, 100.75, 102.4)):
    H_(bush(f"h_bush{i}", (x, 3.55, 0.25), 0.45, seed=20 + i))
for x in range(96, 106):
    H_(box("fence", (0.08, 0.04, 1.0), (x, 7.5, 0.5), mat("fence_m", (0.75, 0.73, 0.68), 0.6)))
H_(box("fence_r", (10, 0.04, 0.06), (100.5, 7.5, 0.85), mat("fence_m2", (0.75, 0.73, 0.68), 0.6)))
H_(box("far_house", (8, 5, 4), (101, 14, 2), siding2)); H_(box("far_win", (1.0, 0.05, 1.0), (99.5, 11.48, 1.8), winlit)); H_(box("far_win2", (1.0, 0.05, 1.0), (102.5, 11.48, 1.8), winlit))

# ======================================================================
# 3) TO'Y ZALI (cherkov uslubidagi oq zal, skameykalar, gul arkasi)
# ======================================================================
hall = []
def T_(o): hall.append(o); return o
TX = -100.0
TX0, TX1, TY0, TY1, TH = TX - 5.5, TX + 5.5, -9.0, 9.5, 7.0
wall_t = pbr("t_wall", "painted_plaster_wall", 0.5, tint=(0.95, 0.93, 0.88))
floor_t = mat("t_floor", (0.55, 0.5, 0.45), 0.25, coat=0.4)
_fn = floor_t.node_tree.nodes; _fc = _fn.new("ShaderNodeTexChecker"); _fc.inputs["Scale"].default_value = 30
_fc.inputs["Color1"].default_value = (0.62, 0.6, 0.56, 1); _fc.inputs["Color2"].default_value = (0.42, 0.38, 0.34, 1)
_ftc = _fn.new("ShaderNodeTexCoord"); floor_t.node_tree.links.new(_ftc.outputs["Object"], _fc.inputs["Vector"])
floor_t.node_tree.links.new(_fc.outputs["Color"], _fn["Principled BSDF"].inputs["Base Color"])
T_(plane("t_floor", (TX1 - TX0, TY1 - TY0), (TX, (TY0 + TY1) / 2, 0), floor_t))
T_(box("t_wl", (0.3, TY1 - TY0, TH), (TX0 - 0.15, (TY0 + TY1) / 2, TH / 2), wall_t))
T_(box("t_wr", (0.3, TY1 - TY0, TH), (TX1 + 0.15, (TY0 + TY1) / 2, TH / 2), wall_t))
T_(box("t_wb", (TX1 - TX0, 0.3, TH), (TX, TY1 + 0.15, TH / 2), wall_t))
T_(box("t_wf", (TX1 - TX0, 0.3, TH), (TX, TY0 - 0.15, TH / 2), wall_t))
T_(box("t_ceil", (TX1 - TX0, TY1 - TY0, 0.2), (TX, (TY0 + TY1) / 2, TH + 0.1), mat("t_ceil_m", (0.9, 0.88, 0.84), 0.7)))
beam_m = mat("beam", (0.25, 0.14, 0.07), 0.5)
for y in range(-8, 10, 3):
    T_(box("beam", (TX1 - TX0, 0.25, 0.35), (TX, y, TH - 0.15), beam_m))
# baland derazalar (yorug' kun) — ikki yon devorda
skywin = mat("skywin", (0.85, 0.92, 1.0), emit=6.0)
for y in (-6.5, -3.0, 0.5, 4.0):
    for sx in (-1, 1):
        x = TX + sx * (5.5 - 0.02)
        T_(box("t_win", (0.04, 1.3, 3.2), (x, y, 3.4), skywin))
        T_(cyl("t_win_arch", 0.65, 0.04, (x, y, 5.0), skywin, rot=(0, 90, 0), verts=32))
        for dz in (2.2, 3.4, 4.6): T_(box("t_mull", (0.06, 1.34, 0.05), (x - sx * 0.02, y, dz), trim))
        T_(box("t_mullv", (0.06, 0.05, 3.2), (x - sx * 0.02, y, 3.4), trim))
# altar platformasi va gilam
ALT_Y0, ALT_Z = 5.4, 0.3
T_(box("t_altar", (TX1 - TX0, TY1 - ALT_Y0, ALT_Z), (TX, (ALT_Y0 + TY1) / 2, ALT_Z / 2), mat("t_alt_m", (0.75, 0.72, 0.68), 0.35)))
T_(box("t_step", (4.0, 0.4, 0.15), (TX, ALT_Y0 - 0.2, 0.075), mat("t_step_m", (0.75, 0.72, 0.68), 0.35)))
runner = mat("runner", (0.92, 0.92, 0.9), 0.85, sheen=0.6)
T_(box("t_runner", (1.3, ALT_Y0 - TY0 - 0.6, 0.012), (TX, (TY0 + 0.6 + ALT_Y0) / 2, 0.006), runner))
petal_w = mat("petal_w", (0.95, 0.93, 0.92), 0.6, sheen=0.5)
petal_p = mat("petal_p", (0.9, 0.35, 0.45), 0.6, sheen=0.5)
leaf_g = mat("leaf_g", (0.08, 0.25, 0.06), 0.6)
rr = random.Random(5)
for i in range(70):
    T_(box("petal", (0.04, 0.03, 0.004), (TX + rr.uniform(-0.6, 0.6), rr.uniform(TY0 + 1, ALT_Y0 - 0.5), 0.014), rr.choice([petal_w, petal_p]), rot=(0, 0, rr.uniform(0, 180))))
# gul arkasi (altar ortida)
ARCH_C = V(TX, 8.3, ALT_Z)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1.0); FL = bpy.context.object; FL.name = "flower_proto"
for p in FL.data.polygons: p.use_smooth = True
FL.data.materials.append(petal_w); FL.hide_render = True; FL.location = (0, 0, -60)
FLM = {"w": petal_w, "p": petal_p, "g": leaf_g}
def flower(loc, r, kind):
    o = bpy.data.objects.new("flower", FL.data.copy() if False else FL.data); sc.collection.objects.link(o)
    o.location = loc; o.scale = (r, r, r * 0.8)
    o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = FLM[kind]
    return T_(o)
for i in range(150):
    a = math.pi * rr.uniform(0, 1); rad = 1.75 + rr.uniform(-0.12, 0.12)
    p = ARCH_C + V(math.cos(a) * rad, rr.uniform(-0.15, 0.15), math.sin(a) * rad * 1.25)
    flower(tuple(p), rr.uniform(0.07, 0.15), rr.choice("wwwppgg"))
for sx in (-1, 1):
    T_(cyl("arch_post", 0.04, 2.4, tuple(ARCH_C + V(sx * 1.75, 0, 1.2)), mat("gold", (0.8, 0.6, 0.3), 0.3, metal=1.0)))
# skameykalar
pew_m = mat("pew", (0.24, 0.13, 0.07), 0.4, coat=0.3)
ROWS = [-6.6 + 1.25 * i for i in range(9)]                # o'rindiq markazi y
PEW_L = (TX - 4.6, TX - 0.9); PEW_R = (TX + 0.9, TX + 4.6)
SEAT_Z = 0.44
for y in ROWS:
    for x0, x1 in (PEW_L, PEW_R):
        w = x1 - x0; cx = (x0 + x1) / 2
        T_(box("pew_seat", (w, 0.46, 0.06), (cx, y, SEAT_Z - 0.03), pew_m, bevel=0.01))
        T_(box("pew_back", (w, 0.05, 0.55), (cx, y - 0.25, 0.75), pew_m, rot=(-8, 0, 0), bevel=0.01))
        for ex in (x0, x1):
            T_(box("pew_end", (0.06, 0.55, 0.95), (ex, y - 0.02, 0.475), pew_m, bevel=0.01))
        T_(box("pew_kick", (w, 0.03, 0.35), (cx, y + 0.2, 0.2), pew_m))
        aisle_x = x1 if x0 < TX else x0
        flower((aisle_x + (0.06 if x0 > TX else -0.06), y - 0.02, 0.98), 0.1, "w"); flower((aisle_x, y - 0.06, 0.92), 0.07, "p")
# shamdonlar
cand_m = mat("candle", (0.95, 0.92, 0.85), 0.5); flame_m = mat("flame", (1.0, 0.6, 0.2), emit=20.0)
for sx in (-1, 1):
    for dy in (0, 1.2):
        b = V(TX + sx * 2.6, 6.2 + dy, ALT_Z)
        T_(cyl("cstand", 0.03, 1.3, tuple(b + V(0, 0, 0.65)), mat("gold2", (0.8, 0.6, 0.3), 0.3, metal=1.0)))
        T_(cyl("candle", 0.035, 0.25, tuple(b + V(0, 0, 1.42)), cand_m))
        T_(cyl("flame", 0.012, 0.05, tuple(b + V(0, 0, 1.58)), flame_m, verts=8))
T_(import_gltf(PH + "potted_plant_01/potted_plant_01.gltf", (TX - 4.6, 8.6, ALT_Z), 0, 1.6))
T_(import_gltf(PH + "potted_plant_01/potted_plant_01.gltf", (TX + 4.6, 8.6, ALT_Z), 90, 1.6))

# ======================================================================
# 4) QAHRAMONLAR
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
    s = mc.add_strip(arm, act, start, speed=speed, blend=0, hold=True, src=src)
    s.blend_in = s.blend_out = 0; s.use_auto_blend = False
    return s
def load(name, file, scale=1.0):
    root, arm, ms = mc.load_character(name, file); sc.render.fps = 24
    root.scale = (scale,) * 3
    for m in ms: matte(m)
    return root, arm, ms
_matted = set()
def matte(mesh):
    """Mixamo kiyimlari Cycles'da lateksdek yaltiramasin: FBX importi Metallic=0.5 va spekulyar teksturani ulaydi"""
    for m in mesh.data.materials:
        if not m or not m.node_tree or m.name in _matted: continue
        _matted.add(m.name)
        N = m.node_tree.nodes; L = m.node_tree.links; b = N.get("Principled BSDF")
        if not b: continue
        for nm in ("Metallic", "Specular IOR Level"):
            for l in list(b.inputs[nm].links): L.remove(l)
        b.inputs["Metallic"].default_value = 0.0
        b.inputs["Specular IOR Level"].default_value = 0.3
        if b.inputs["Roughness"].links:
            src = b.inputs["Roughness"].links[0].from_socket
            mx = N.new("ShaderNodeMath"); mx.operation = "MAXIMUM"; mx.inputs[1].default_value = 0.55
            L.new(src, mx.inputs[0]); L.new(mx.outputs[0], b.inputs["Roughness"])
        else:
            b.inputs["Roughness"].default_value = max(0.6, b.inputs["Roughness"].default_value)
def W(arm, b, f):
    sc.frame_set(f); return arm.matrix_world @ arm.pose.bones["mixamorig:" + b].head
def HP(arm, f, off, bone="Head"):
    sc.frame_set(f)
    M = arm.matrix_world @ arm.pose.bones["mixamorig:" + bone].matrix
    o = M.translation; x = M.col[0].xyz.normalized(); y = M.col[1].xyz.normalized(); z = M.col[2].xyz.normalized()
    return o + x * off[0] + y * off[1] + z * off[2]
def place(root, f, loc, rz=0.0):
    key(root, f, loc=tuple(loc), rot=(0, 0, rz))
def face(a, b):
    d = Vector(b) - Vector(a); return math.degrees(math.atan2(d.x, -d.y))
def fwd(rz): return V(math.sin(R(rz)), -math.cos(R(rz)), 0)
def recolor(mesh, col, rough=0.6, sheen=0.0):
    for i, m in enumerate(mesh.data.materials):
        m2 = m.copy(); m2.name = m.name + "_re"; mesh.data.materials[i] = m2
        b = m2.node_tree.nodes.get("Principled BSDF")
        for l in list(b.inputs["Base Color"].links): m2.node_tree.links.remove(l)
        b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
        for l in list(b.inputs["Roughness"].links): m2.node_tree.links.remove(l)
        b.inputs["Sheen Weight"].default_value = sheen
def additive(arm, name, bone, keys, axis_mode="QUATERNION"):
    ad = arm.animation_data; act = bpy.data.actions.new(name)
    prev = ad.action; prev_slot = ad.action_slot if prev else None
    ad.action = act
    pb = arm.pose.bones["mixamorig:" + bone]; pb.rotation_mode = "QUATERNION"
    for f, e in keys:
        pb.rotation_quaternion = Euler([R(a) for a in e]).to_quaternion(); pb.keyframe_insert("rotation_quaternion", frame=f)
    ad.action = prev
    if prev is not None and prev_slot is not None: ad.action_slot = prev_slot
    pb.rotation_quaternion = (1, 0, 0, 0)
    tr = ad.nla_tracks.new(); tr.name = name; st = tr.strips.new(name, int(keys[0][0]), act)
    if hasattr(st, "action_slot") and act.slots: st.action_slot = act.slots[0]
    st.blend_type = "COMBINE"; st.extrapolation = "NOTHING"
    return st
YAW_SIGN = float(os.environ.get("YAW_SIGN", 1))
def look_keys(pos, rz, target, k=1.0):
    d = Vector(target) - Vector(pos)
    yaw = math.degrees(math.atan2(d.x, -d.y)) - rz
    yaw = (yaw + 180) % 360 - 180
    yaw = max(-140, min(140, yaw)) * YAW_SIGN * k
    pitch = -math.degrees(math.atan2(d.z, math.hypot(d.x, d.y)))
    return yaw, pitch
def turn_head(arm, name, plan):
    """plan: [(f, yaw, pitch)] — Spine2/Neck/Head ga bo'linadi"""
    additive(arm, name + "_sp", "Spine2", [(f, (0, y * 0.25, 0)) for f, y, p in plan])
    additive(arm, name + "_nk", "Neck", [(f, (p * 0.2, y * 0.35, 0)) for f, y, p in plan])
    additive(arm, name + "_hd", "Head", [(f, (p * 0.3, y * 0.4, 0)) for f, y, p in plan])
def full_inplace(act, name):
    a2 = act.copy(); a2.name = name
    for fc in list(mc._fcurves(a2)):
        if fc.data_path == 'pose.bones["mixamorig:Hips"].location': mc._channelbag_remove(a2, fc)
    return a2

IP = dict(inplace=False)
WAVE = A_("Waving.fbx"); WAVE2 = A_("Waving_2.fbx"); WAVEG = A_("Waving_Gesture.fbx")
IDLE = A_("Standing_Idle.fbx"); BORED = A_("Bored.fbx"); LOOK = A_("Look_Around.fbx"); CATIDLE = A_("Catwalk_Idle.fbx")
FWALK = A_("Female_Walk.fbx"); WALK = A_("Walking.fbx"); SNEAK = A_("Sneak_Walk_2.fbx")
CLIMB = full_inplace(A_("Climbing_A_Rope.fbx"), "Climb_fixed")
SIT5 = A_("Sitting_Idle_5.fbx", **IP); SIT4 = A_("Sitting_Idle_4.fbx", **IP); SIT3 = A_("Sitting_Idle_3.fbx", **IP)
STANDUP = A_("Stand_Up.fbx", **IP); TALK = A_("Talking.fbx"); REACT = A_("Reacting.fbx")
WALK_SPEED = 1.25

# --- joylashuvlar (ko'cha) ---
M0 = V(RX - 5.0, 0.0, 0.14)                               # Megan
J0 = V(RX + 5.1, 0.6, 0.14)                               # Joe
K0 = V(RX - 8.7, 1.0, 0.12)                               # Kate (Megan ortida, maysazorda)
K1 = V(RX + 4.3, 1.25, 0.14)                              # Kate Joe yoniga yetib boradi
MZ = face(M0, J0); JZ = face(J0, M0 + V(-2, 0.6, 0)); KZ = face(K0, J0)
K_WALK0 = 150
K_WALK1 = K_WALK0 + int((K1 - K0).length / WALK_SPEED * 24)

# ---------------- Megan ("siz") ----------------
mroot, megan, mms = load("megan", "Megan.fbx")
strip(megan, IDLE, 1, 35, 1.0)
strip_once(megan, WAVE, 36, 1.05, (17, 91))                      # back: quvonib silkitadi
strip(megan, WAVE, 107, 152, 1.0, src=(31, 81))                  # behind: davom etadi
strip(megan, IDLE, 153, 340, 0.9)                                # hair..three (qo'l IK bilan sochga)
strip(megan, WAVE, 341, 402, 1.45, src=(25, 85))                 # wave: to'xtovsiz
strip(megan, CLIMB, 403, 439, 1.9)                               # climb
strip(megan, WAVE2, 440, 478, 1.35, src=(14, 66))                # top: ikki qo'llab
strip(megan, SNEAK, 479, 524, 0.67)                              # follow
strip(megan, WAVE, 525, 586, 1.5, src=(25, 85))                  # windows
strip(megan, SIT4, 587, 672, 0.8)                                # wedding, priest: o'tiradi
ST_UP = 673
strip_once(megan, STANDUP, ST_UP, 1.5, (30, 66))                 # turadi (~19 kadr)
ST_DONE = ST_UP + int((66 - 30) * 0.8 / 1.5) + 1
strip(megan, WAVE, ST_DONE, END, 1.25, src=(22, 88))
place(mroot, 1, M0, MZ)
# chiroq ustuniga tirmashish: qo'llar o'rtasi ustun o'qiga tushsin
CLZ = 180.0                                                      # ustunning -Y tomonida, +Y ga qaraydi
place(mroot, 403, V(0, 0, 0), CLZ)
for fc in mc._fcurves(mroot.animation_data.action):
    for k in fc.keyframe_points: k.interpolation = "CONSTANT"
sc.frame_set(420)
hm = (W(megan, "LeftHand", 420) + W(megan, "RightHand", 420)) / 2
off = hm - mroot.matrix_world.translation
CL0 = V(POLE.x - off.x, POLE.y - off.y - 0.06, 0.15)
print("CLIMB hands offset", tuple(round(c, 3) for c in off))
for f, z in ((403, 0.15), (439, 1.85)):
    place(mroot, f, CL0 + V(0, 0, z - 0.15), CLZ)
TOPP = V(POLE.x, POLE.y, CROWN_Z)
place(mroot, 440, TOPP, face(TOPP, J0))
# tun: Joe va Kate ortidan yashirincha (o'ng trotuar, +Y tomonga)
FY0 = 13.0; SNEAK_V = 1.86 * 0.67
place(mroot, 479, V(RX + 5.35, FY0, 0.14), 180); place(mroot, 524, V(RX + 5.35, FY0 + SNEAK_V * 45 / 24, 0.14), 180)
# derazalar
for f, wx in zip(POPS, WINS):
    place(mroot, f, V(wx, RY1 + 0.48, 0.0), 0)
# to'y: chap skameykalar, 4-qator, yo'lak chetida
MEG_ROW = ROWS[3]
MSEAT = V(PEW_L[1] - 0.35, MEG_ROW - 0.04, SEAT_Z - 0.50)
place(mroot, 587, MSEAT, 180)
place(mroot, ST_UP, V(MSEAT.x, MSEAT.y, SEAT_Z + 0.10 - 0.76), 180)       # Stand_Up boshida Hips 0.76
place(mroot, ST_DONE - 1, V(MSEAT.x, MSEAT.y, 0.0), 180)
place(mroot, ST_DONE, V(MSEAT.x, MSEAT.y + 0.41, 0.0), 180)               # Stand_Up 0.41 m oldinga siljiydi
interp(mroot, "CONSTANT")
for fc in fcurves(mroot):
    for k in fc.keyframe_points:
        if k.co.x in (403, 479, ST_UP): k.interpolation = "LINEAR"
# soch to'g'rilash: o'ng qo'l IK -> boshning o'ng tomoni (Head fazosi: X chap, Y tepa, Z old)
hair_t = empty("hair_target")
ch = hair_t.constraints.new("CHILD_OF"); ch.target = megan; ch.subtarget = "mixamorig:Head"
ch.use_scale_x = ch.use_scale_y = ch.use_scale_z = False; ch.inverse_matrix = Matrix.Identity(4)
H0, H1 = S["hair"]
for f, p in ((H0 - 2, (-0.13, 0.13, 0.06)), (H0 + 8, (-0.115, 0.13, 0.03)), (H0 + 22, (-0.11, 0.10, -0.06)),
             (H0 + 34, (-0.115, 0.135, 0.03)), (H0 + 48, (-0.11, 0.10, -0.07)), (H0 + 60, (-0.115, 0.13, 0.02)), (H1, (-0.11, 0.11, -0.04))):
    key(hair_t, f, loc=p)
ik = megan.pose.bones["mixamorig:RightForeArm"].constraints.new("IK")
ik.target = hair_t; ik.chain_count = 2; ik.use_tail = True
pole_t = empty("hair_pole")
cp = pole_t.constraints.new("CHILD_OF"); cp.target = megan; cp.subtarget = "mixamorig:Spine2"
cp.use_scale_x = cp.use_scale_y = cp.use_scale_z = False; cp.inverse_matrix = Matrix.Identity(4)
pole_t.location = (-0.6, -0.2, -0.3)
ik.pole_target = pole_t; ik.pole_angle = R(-90)
for f, v in ((1, 0.0), (H0 - 4, 0.0), (H0 + 4, 1.0), (H1 - 2, 1.0), (H1 + 2, 0.0)):
    ik.influence = v; megan.keyframe_insert(f'pose.bones["mixamorig:RightForeArm"].constraints["{ik.name}"].influence', frame=f)
# Megan boshi: orqaga o'girilib Kate'ni ko'radi (behind), keyin qaytadi
b0, b1 = S["behind"]
yawK, pitK = look_keys(M0, MZ, K0 + V(0, 0, 1.5))
turn_head(megan, "meg_lookback", [(b0 + 20, 0, 0), (b0 + 34, yawK * 0.75, 0), (b1 - 4, yawK * 0.75, 0), (b1 + 3, 0, 0)])
# "Bu xato": qotib, boshi biroz orqaga; liar: atrofga qaraydi
x0_, x1_ = S["xato"]; l0, l1 = S["liar"]
additive(megan, "meg_xato", "Head", [(x0_, (0, 0, 0)), (x0_ + 3, (-8, 0, 0)), (x1_, (-8, 0, 0)), (l0 + 6, (0, -25, 0)),
                                     (l0 + 26, (0, -25, 0)), (l0 + 34, (2, 22, 0)), (l1, (2, 22, 0)), (l1 + 1, (0, 0, 0))])
# top: pastga (Joe/Kate) qaraydi
t0, t1 = S["top"]
additive(megan, "meg_down", "Neck", [(t0, (14, 0, 0)), (t1, (14, 0, 0)), (t1 + 1, (0, 0, 0))])
vis(mroot, DAY + NIGHT + HOME + HALL)

# ---------------- Joe (qo'l silkituvchi, kuyov) ----------------
jroot, joe, jms = load("joe", "Joe.fbx")
strip_once(joe, WAVE, 1, 1.0, (26, 91))
strip(joe, WAVE, 53, 150, 1.0, src=(31, 81))
strip(joe, IDLE, 151, 478, 1.0)
strip(joe, WALK, 479, 524, 1.0)
strip(joe, SIT5, 525, 586, 0.8)
strip(joe, IDLE, 587, 722, 0.9)
strip_once(joe, WAVE, 731, 0.9, (20, 95))
place(jroot, 1, J0, JZ)
place(jroot, 400, J0, face(J0, K1))
place(jroot, 440, J0, face(J0, TOPP))
JF0 = V(RX + 4.85, FY0 + 6.0, 0.14)
place(jroot, 479, JF0, 180); place(jroot, 524, JF0 + V(0, WALK_SPEED * 45 / 24, 0), 180)
place(jroot, 525, V(SOFA.x + 0.42, SOFA.y - 0.28, -0.12), 0)
JALT = V(TX + 0.55, 6.6, ALT_Z); KALT = V(TX - 0.55, 6.6, ALT_Z)
place(jroot, 587, JALT, face(JALT, KALT))
a0, a1 = S["answer"]
place(jroot, a0 + 2, JALT, face(JALT, KALT)); place(jroot, a0 + 10, JALT, face(JALT, V(MSEAT.x, MSEAT.y + 0.41, 0)) * 0.8 + face(JALT, KALT) * 0.2)
interp(jroot, "CONSTANT")
for fc in fcurves(jroot):
    for k in fc.keyframe_points:
        if k.co.x in (479, a0 + 2): k.interpolation = "LINEAR"
# boshlar: top — tepaga (Megan'ga); windows — har chaqnashda derazaga
JS = V(SOFA.x + 0.42, SOFA.y - 0.28, 1.15)
plan = [(1, 0, 0), (S["top"][0] - 1, 0, 0)]
yw, pt = look_keys(J0, face(J0, TOPP), TOPP + V(0, 0, 1.5)); plan += [(S["top"][0], yw, pt), (S["top"][1], yw, pt), (S["top"][1] + 1, 0, 0)]
plan += [(POPS[0] + 4, 0, 0)]
for i, f in enumerate(POPS):
    y_, p_ = look_keys(JS, 0, V(WINS[i], RY1 + 0.4, 1.5)); plan += [(f + 6, y_ * 0.8, p_), (f + 18, y_ * 0.8, p_)]
plan += [(S["windows"][1] + 1, 0, 0)]
turn_head(joe, "joe_look", plan)
vis(jroot, DAY + NIGHT + HOME + HALL)

# ---------------- Kate (orqadagi qiz, kelin) ----------------
kroot, kate, kms = load("kate", "Kate.fbx")
strip(kate, IDLE, 1, 84, 1.0)
strip(kate, WAVEG, 85, K_WALK0 - 1, 0.8, src=(4, 42))
strip(kate, FWALK, K_WALK0, K_WALK1, 1.0)
strip(kate, IDLE, K_WALK1 + 1, 478, 1.0)
strip(kate, FWALK, 479, 524, 1.0)
strip(kate, SIT5, 525, 586, 0.85)
strip(kate, CATIDLE, 587, END, 0.8)
place(kroot, 1, K0, KZ)
kz = face(K0, K1)
place(kroot, K_WALK0, K0, kz)
# yo'l bo'ylab (trotuar 0.14 / maysa 0.12 / asfalt 0)
def k_at(x):
    t = (x - K0.x) / (K1.x - K0.x); return K0 + (K1 - K0) * t
for x, z in ((-6.4, 0.13), (-4.25, 0.14), (-4.0, 0.0), (4.0, 0.0), (4.22, 0.14)):
    p = k_at(x); f = K_WALK0 + int((p - K0).length / WALK_SPEED * 24)
    place(kroot, f, V(p.x, p.y, z), kz)
place(kroot, K_WALK1, K1, kz)
place(kroot, K_WALK1 + 1, K1, face(K1, J0))
place(kroot, 440, K1, face(K1, TOPP))
place(kroot, 479, JF0 + V(0.6, 0.15, 0), 180); place(kroot, 524, JF0 + V(0.6, 0.15 + WALK_SPEED * 45 / 24, 0), 180)
place(kroot, 525, V(SOFA.x - 0.42, SOFA.y - 0.28, -0.12), 0)
place(kroot, 587, KALT, face(KALT, JALT))
interp(kroot, "LINEAR")
for fc in fcurves(kroot):
    for k in fc.keyframe_points:
        if (k.co.x in (1, K_WALK1, 440, 524) or k.co.x > K_WALK1) and k.co.x != 479: k.interpolation = "CONSTANT"
KS = V(SOFA.x - 0.42, SOFA.y - 0.28, 1.15)
plan = [(1, 0, 0), (S["top"][0] - 1, 0, 0)]
yw, pt = look_keys(K1, face(K1, TOPP), TOPP + V(0, 0, 1.5)); plan += [(S["top"][0], yw, pt), (S["top"][1], yw, pt), (S["top"][1] + 1, 0, 0)]
plan += [(POPS[0] + 6, 0, 0)]
for i, f in enumerate(POPS):
    y_, p_ = look_keys(KS, 0, V(WINS[i], RY1 + 0.4, 1.5)); plan += [(f + 8, y_ * 0.8, p_), (f + 19, y_ * 0.8, p_)]
plan += [(S["windows"][1], 0, 0), (a0 + 8, 0, 0), (a0 + 18, 25, 4), (END, 30, 4)]
turn_head(kate, "kate_look", plan)
# kelin libosi: oq ko'ylak/shim, oq tufli (faqat to'yda) — alohida material nusxasi + kalitlangan rang
for m in kms:
    if m.name.endswith(("Shirt", "Pants", "Shoes")):
        for i, mm in enumerate(m.data.materials):
            m2 = mm.copy(); m2.name = mm.name + "_bride"; m.data.materials[i] = m2
            N = m2.node_tree.nodes; L = m2.node_tree.links; b = N["Principled BSDF"]
            src = b.inputs["Base Color"].links[0].from_socket if b.inputs["Base Color"].links else None
            mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MIX"
            if src: L.new(src, mx.inputs[6])
            mx.inputs[7].default_value = (0.93, 0.92, 0.9, 1); L.new(mx.outputs[2], b.inputs["Base Color"])
            for f, v in ((1, 0.0), (587, 1.0)): mx.inputs["Factor"].default_value = v; mx.inputs["Factor"].keyframe_insert("default_value", frame=f)
            interp(m2.node_tree, "CONSTANT")
            b.inputs["Sheen Weight"].default_value = 0.5
# guldasta (to'yda qo'lida)
bq = empty("bouquet")
cb = bq.constraints.new("CHILD_OF"); cb.target = kate; cb.subtarget = "mixamorig:RightHand"
cb.use_scale_x = cb.use_scale_y = cb.use_scale_z = False; cb.inverse_matrix = Matrix.Identity(4)
for i in range(9):
    a = i * 2.4; rr_ = 0.035 * math.sqrt(i)
    o = bpy.data.objects.new("bq_fl", FL.data); sc.collection.objects.link(o); o.parent = bq
    o.location = (math.cos(a) * rr_, 0.08 + 0.01 * (i % 2), math.sin(a) * rr_); o.scale = (0.035,) * 3
    o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = petal_p if i % 3 else petal_w
vis(bq, HALL)
vis(kroot, DAY + NIGHT + HOME + HALL)

# ---------------- Leonard (ruhoniy) ----------------
proot, priest, pms = load("priest", "Leonard.fbx")
PRI = V(TX, 7.55, ALT_Z)
strip(priest, IDLE, 1, 600, 0.8)
strip_once(priest, TALK, 601, 1.0, (1, 156))
place(proot, 1, PRI, 0)
book = box("book", (0.16, 0.22, 0.035), (0, 0, 0), mat("book_m", (0.08, 0.05, 0.04), 0.5))
cbk = book.constraints.new("CHILD_OF"); cbk.target = priest; cbk.subtarget = "mixamorig:LeftHand"
cbk.use_scale_x = cbk.use_scale_y = cbk.use_scale_z = False; cbk.inverse_matrix = Matrix.Identity(4)
book.location = (0.0, 0.09, 0.03)
vis(book, HALL); vis(proot, HALL)

# ---------------- o'tkinchilar (kunduz) va mehmonlar (to'y) ----------------
EXTRA = [("brian", "Brian.fbx", V(RX - 6.6, -2.4, 0.14), (PEW_L[0] + 0.9, 2)),
         ("elizabeth", "Elizabeth.fbx", V(RX - 7.6, 2.3, 0.12), (PEW_L[0] + 1.6, 4)),
         ("lewis", "Lewis.fbx", V(RX - 4.6, 3.4, 0.14), (PEW_R[0] + 0.45, 3)),
         ("jody", "Jody.fbx", V(RX - 7.9, -1.0, 0.12), (PEW_R[0] + 1.2, 2)),
         ("david", "David.fbx", None, (PEW_R[0] + 0.5, 1)),
         ("louise", "Louise.fbx", None, (PEW_L[1] - 0.5, 1)),
         ("martha", "Martha.fbx", None, (PEW_L[1] - 0.45, 5))]
GUESTS = {}
for i, (nm, fl, street_p, pew) in enumerate(EXTRA):
    if fl is None: continue
    rt, ar, ms_ = load(nm, fl)
    ranges = []
    if street_p is not None:
        strip(ar, [BORED, IDLE, LOOK][i % 3], 1, 478, 0.8 + 0.1 * (i % 3))
        rz0 = face(street_p, M0)
        place(rt, 1, street_p, rz0)
        yw, pt = look_keys(street_p, rz0, M0 + V(0, 0, 1.5))
        st = S["liar"][0] + 2 + 3 * i
        turn_head(ar, nm + "_stare", [(1, 0, 0), (st, 0, 0), (st + 10, yw, pt), (S["three"][1], yw, pt), (S["three"][1] + 1, 0, 0)])
        ranges += rng("liar", "three")
    sx, row = pew
    P = V(sx, ROWS[row] - 0.04, SEAT_Z - (0.46 if i % 3 == 2 else 0.50))
    strip(ar, [SIT4, SIT5, SIT3][i % 3], 587, END, 0.7 + 0.1 * (i % 3))
    place(rt, 587, P, 180)
    yw, pt = look_keys(P + V(0, 0, 1.1), 180, V(MSEAT.x, MSEAT.y + 0.41, 1.5))
    st = ST_UP + 6 + 2 * i
    turn_head(ar, nm + "_turn", [(587, 0, 0), (st, 0, 0), (st + 10, yw, pt * 0.5), (END, yw, pt * 0.5)])
    interp(rt, "CONSTANT")
    ranges += HALL
    vis(rt, ranges)
    GUESTS[nm] = (rt, ar, P)

# ======================================================================
# 5) KAMERALAR
# ======================================================================
CAMS = {}
def camera(name, lens, fstop=None, clip=0.02):
    d = bpy.data.cameras.new(name); d.lens = lens; d.sensor_fit = "VERTICAL"; d.sensor_height = 24; d.clip_start = clip
    d.clip_end = 400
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
        c.data.dof.focus_distance = max(0.05, (Vector(focus) - pos).length); c.data.keyframe_insert("dof.focus_distance", frame=f)
def shot(name, lens, fn, fstop=None, clip=0.02, lens_keys=None, shake=0.0, shake_frames=(), seed=1, roll=None, hand=0.0):
    """fn(f, t) -> (pos, tgt, focus). hand>0: qo'l kamera tebranishi (m)."""
    a, b = S[name]; c = camera("cam_" + name, lens, fstop, clip); CAMS[name] = c
    rnd = random.Random(seed); ph = [rnd.uniform(0, 6) for _ in range(6)]
    for f in range(a, b + 1):
        t = (f - a) / max(1, b - a)
        pos, tgt, foc = fn(f, t)
        amp = 0.0
        for kf in shake_frames:
            if 0 <= f - kf < 9: amp = max(amp, shake * (1 - (f - kf) / 9) ** 2)
        if amp: pos = pos + V(rnd.uniform(-amp, amp), rnd.uniform(-amp, amp), rnd.uniform(-amp, amp))
        if hand:
            tt = f / 24.0
            pos = pos + V(math.sin(tt * 2.1 + ph[0]) + 0.5 * math.sin(tt * 5.3 + ph[1]), math.sin(tt * 1.7 + ph[2]) * 0.6,
                          math.sin(tt * 2.6 + ph[3]) + 0.4 * math.sin(tt * 6.1 + ph[4])) * hand
        look(c, f, pos, tgt, roll=(roll(t) if roll else 0.0), focus=foc)
    if lens_keys:
        for t, l in lens_keys: c.data.lens = l; c.data.keyframe_insert("lens", frame=int(a + t * (b - a)))
    return c
def eo(t, k=3.0): return 1 - (1 - t) ** k
def ei(t, k=3.0): return t ** k

MF = fwd(MZ)                                                     # Megan qaragan yo'nalish (ko'chada)
MSIDE = V(-MF.y, MF.x, 0)
MH = lambda f: HP(megan, f, (0, 0.08, 0.1))
JH = lambda f: HP(joe, f, (0, 0.08, 0.1))
KH = lambda f: HP(kate, f, (0, 0.08, 0.1))
def hand_r(arm, f): return W(arm, "RightHand", f)
# 1 hook: Megan yonidan, yo'l chetidan past burchak; Joe ga crash zoom-in
def f_hook(f, t):
    u = eo(min(1, t * 2.4), 3)
    pos = M0 + V(1.1, -1.0, 0.45) + (J0 - M0).normalized() * 2.2 * u
    tgt = lerp(JH(f) + V(0, 0, -0.35), JH(f) + V(0, 0, -0.12), u)
    return pos, tgt, JH(f)
shot("hook", 24, f_hook, fstop=2.8, seed=1, lens_keys=[(0, 22), (0.42, 62), (1, 70)], hand=0.006)
# 2 back: Megan yuzi, oldidan tez push-in
def f_back(f, t):
    h = MH(f)
    pos = h + MF * lerp(1.7, 1.15, eo(t, 2)) + MSIDE * 0.35 + V(0, 0, -0.1)
    return pos, h + V(0, 0, -0.05) - MSIDE * 0.12, h
shot("back", 35, f_back, fstop=2.0, seed=2, hand=0.004)
# 3 behind: Megan yelkasi ortidan -> uning atrofida 160° orbit, fokus Megan -> Kate
def f_behind(f, t):
    h = MH(f); k = KH(f); u = ease(min(1, t * 1.3))
    dk = (h - k); dk.z = 0; dk.normalize()
    a0 = math.atan2(-MF.y, -MF.x); a1 = math.atan2(dk.y, dk.x) + R(7)   # Megan ortidan -> Kate–Megan chizig'i
    if a1 > a0: a1 -= 2 * math.pi
    ang = a0 + (a1 - a0) * u
    d = V(math.cos(ang), math.sin(ang), 0)
    pos = h + d * lerp(1.1, 1.5, u) + V(0, 0, 0.05 - 0.1 * u)
    tgt = lerp(JH(f) + V(0, 0, -0.2), lerp(h, k, 0.5) + V(0, 0, -0.12), u)
    foc = lerp(h, k, min(1, max(0, (t - 0.4) / 0.3)))
    return pos, tgt, foc
shot("behind", 28, f_behind, fstop=2.4, seed=3, hand=0.004)
# 4 hair: o'rta yaqin plan, sekin push-in; orqada Kate o'tib ketadi
def f_hair(f, t):
    h = MH(f)
    pos = h + (MF * 0.85 + MSIDE * -0.55).normalized() * lerp(1.55, 1.05, ease(t)) + V(0, 0, -0.12)
    return pos, h + V(0, 0, -0.15), h
shot("hair", 40, f_hair, fstop=2.2, seed=4, hand=0.003)
# 5 xato: yuzga crash zoom-in
def f_xato(f, t):
    h = MH(S["xato"][0]); u = eo(min(1, t * 2.2), 4)
    pos = h + MF * lerp(2.0, 0.95, u) + V(0, 0, 0.03)
    return pos, h + V(0, 0, -0.04), h
shot("xato", 35, f_xato, fstop=2.0, seed=5, lens_keys=[(0, 28), (0.45, 55), (1, 58)])
# 6 liar: yerdan past burchak (16 mm), o'tkinchilar atrofda tikilib turadi
def f_liar(f, t):
    h = MH(f)
    ang = R(-30 + 40 * ease(t))
    d = MF * math.cos(ang) + MSIDE * math.sin(ang)
    pos = M0 + d * 1.35 + V(0, 0, 0.16)
    return pos, h + V(0, 0, -0.25), h
shot("liar", 16, f_liar, fstop=4.0, seed=6, roll=lambda t: -6 + 8 * t)
# 7 three: tepadan dron (deyarli vertikal — burilishni qo'lda beramiz)
c3 = camera("cam_three", 20, 5.6); CAMS["three"] = c3
a, b = S["three"]
for f in range(a, b + 1):
    t = (f - a) / (b - a); u = eo(t, 2)
    c3.location = M0 + V(0.3, -0.8, lerp(5.5, 12.0, u)); c3.rotation_euler = (R(6), 0, R(20 + 70 * u))
    c3.keyframe_insert("location", frame=f); c3.keyframe_insert("rotation_euler", frame=f)
    c3.data.dof.focus_distance = c3.location.z - 1.0; c3.data.keyframe_insert("dof.focus_distance", frame=f)
# 8 wave: yuz + qo'l, qo'l kamera, sekin orbit
def f_wave(f, t):
    h = MH(f); ang = R(15 - 30 * t)
    d = MF * math.cos(ang) + MSIDE * math.sin(ang)
    pos = h + d * 1.2 + V(0, 0, -0.2)
    return pos, h + V(0, 0, -0.05) + MSIDE * -0.12, h
shot("wave", 38, f_wave, fstop=2.0, seed=8, hand=0.008)
# 9 climb: ustun tagidan 16 mm, tepaga tilt
def f_climb(f, t):
    h = HP(megan, f, (0, 0.05, 0.0))
    pos = POLE + V(1.05, -1.25, 0.22 + 0.4 * t)
    tgt = lerp(h + V(0, 0, -0.4), h + V(0, 0, 0.6), t)
    return pos, tgt, h
shot("climb", 16, f_climb, fstop=4.0, seed=9, roll=lambda t: 8 - 6 * t, hand=0.004)
# 10 top: ustun tepasi, dron orbit
def f_top(f, t):
    ang = R(-60 + 45 * ease(t))
    d = V(math.cos(ang), math.sin(ang), 0)
    pos = TOPP + d * 3.2 + V(0, 0, 0.25 + 0.5 * t)
    return pos, TOPP + V(0, 0, 1.05), TOPP + V(0, 0, 1.3)
shot("top", 24, f_top, fstop=4.0, seed=10)
# 11 follow: tungi ko'cha, yo'l tomondan past tracking
def f_follow(f, t):
    mp = W(megan, "Hips", f)
    pos = V(RX + 3.75, mp.y - 2.4 + 0.3 * t, 0.75)
    tgt = lerp(mp, W(joe, "Hips", f), 0.17) + V(0, 0, 0.35)
    return pos, tgt, mp + V(0, 0, 0.3)
shot("follow", 22, f_follow, fstop=2.8, seed=11, roll=lambda t: -5 + 3 * t, hand=0.004)
# 12 windows: divan ortidan derazalarga, har chaqnashda whip pan
WC = [V(x, RY1, 1.55) for x in WINS]
def f_windows(f, t):
    i = sum(1 for p in POPS if f >= p) - 1
    tgt = WC[i]
    if i + 1 < len(POPS):
        nf = POPS[i + 1]
        if f > nf - 5: tgt = lerp(WC[i], WC[i + 1], ease((f - (nf - 5)) / 5))
    pos = V(100.0 + (tgt.x - 100.0) * 0.3, -1.9 + 0.25 * t, 1.25)
    return pos, tgt + V(0, 0, -0.2), tgt
shot("windows", 22, f_windows, fstop=2.8, seed=12, hand=0.004)
# 13 wedding: yo'lak bo'ylab kran-dolly altarga
def f_wedding(f, t):
    u = eo(t, 2)
    pos = V(TX + 0.15, lerp(-8.3, -4.2, u), lerp(3.0, 1.75, u))
    return pos, V(TX, 6.8, lerp(1.0, 1.35, u)), V(TX, 6.6, 1.5)
shot("wedding", 20, f_wedding, fstop=5.6, seed=13)
# 14 priest: ruhoniy yaqin plan, kuyov-kelin orasidan
PH_ = lambda f: HP(priest, f, (0, 0.08, 0.1))
def f_priest(f, t):
    h = PH_(f)
    pos = h + V(0.12, -lerp(1.7, 1.25, ease(t)), -0.12)
    return pos, h + V(0, 0, -0.08), h
shot("priest", 65, f_priest, fstop=2.0, seed=14, hand=0.003)
# 15 stand: skameyka darajasidan past burchak, Megan turib silkitadi, crash zoom
MST = V(MSEAT.x, MSEAT.y + 0.41, 0)
def f_stand(f, t):
    h = MH(f)
    pos = V(TX + 0.1, MSEAT.y + 2.6, 0.72)
    u = eo(min(1, max(0, (f - ST_DONE) / 6.0)), 3)
    pos = lerp(pos, pos + (h - pos).normalized() * 0.5, u)
    return pos, h + V(0, 0, -0.45), h
shot("stand", 18, f_stand, fstop=3.2, seed=15, lens_keys=[(0, 18), (0.45, 18), (0.6, 28), (1, 30)], shake=0.02, shake_frames=[ST_DONE])
# 16 answer: Joe ga push-in, u o'girilib qo'l silkitadi
def f_answer(f, t):
    h = JH(f)
    pos = V(TX + 0.35, lerp(3.4, 4.3, ease(t)), 1.55)
    return pos, h + V(-0.05, 0, -0.2), h
shot("answer", 45, f_answer, fstop=2.4, seed=16)
for f, n in SHOTS:
    m = sc.timeline_markers.new(n, frame=f); m.camera = CAMS[n]
sc.camera = CAMS["hook"]

# ======================================================================
# 6) YORUG'LIK
# ======================================================================
w = bpy.data.worlds.new("world"); sc.world = w; w.use_nodes = True
N = w.node_tree.nodes; L = w.node_tree.links
bg = N["Background"]
env = N.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(PH + "kloofendal_48d_partly_cloudy_puresky.hdr")
mpw = N.new("ShaderNodeMapping"); tcw = N.new("ShaderNodeTexCoord"); L.new(tcw.outputs["Generated"], mpw.inputs[0]); L.new(mpw.outputs[0], env.inputs[0])
mpw.inputs["Rotation"].default_value = (0, 0, R(110))
L.new(env.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 1.0
bg2 = N.new("ShaderNodeBackground")
mix = N.new("ShaderNodeMixShader"); L.new(bg.outputs[0], mix.inputs[1]); L.new(bg2.outputs[0], mix.inputs[2])
L.new(mix.outputs[0], N["World Output"].inputs["Surface"])
for f, n in SHOTS:
    fac, col = 0.0, (0, 0, 0)
    if n == "follow": fac, col = 1.0, (0.012, 0.02, 0.05)
    if n == "windows": fac, col = 1.0, (0.004, 0.006, 0.015)
    if n in ("wedding", "priest", "stand", "answer"): fac, col = 1.0, (0.3, 0.3, 0.32)
    mix.inputs[0].default_value = fac; mix.inputs[0].keyframe_insert("default_value", frame=f)
    bg2.inputs[0].default_value = (*col, 1); bg2.inputs[0].keyframe_insert("default_value", frame=f)
interp(w.node_tree, "CONSTANT")
# --- kunduzgi ko'cha: quyosh ---
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sc.collection.objects.link(sun)
sun.rotation_euler = (R(48), 0, R(-35)); sun.data.color = (1.0, 0.93, 0.82); sun.data.angle = R(1.5)
for f, e in lights_for(DAY, 3.2): sun.data.energy = e; sun.data.keyframe_insert("energy", frame=f)
interp(sun.data, "CONSTANT")
mfT = empty("mfT", tuple(M0 + V(0, 0, 1.4)))
area("meg_fill", tuple(M0 + MF * 2.0 + V(0, -0.8, 1.8)), 1.5, (1.0, 0.95, 0.9), lights_for(rng("back", "hair", "xato", "wave", "liar"), 90), target=mfT)
# --- tungi ko'cha ---
moon = bpy.data.objects.new("moon", bpy.data.lights.new("moon", "SUN")); sc.collection.objects.link(moon)
moon.rotation_euler = (R(55), 0, R(150)); moon.data.color = (0.55, 0.65, 1.0); moon.data.angle = R(1)
for f, e in lights_for(NIGHT, 0.9): moon.data.energy = e; moon.data.keyframe_insert("energy", frame=f)
interp(moon.data, "CONSTANT")
for i, p in enumerate(LAMPS):
    if 0 < p.y < 40:
        point(f"slamp{i}", tuple(p + V(0, 0, 0.0)), 0.25, (1.0, 0.72, 0.42), lights_for(NIGHT, 700))
area("follow_key", (RX + 3.0, FY0 + 2.0, 2.6), 1.5, (0.7, 0.8, 1.0), lights_for(NIGHT, 260), target=empty("fkT", (RX + 5.2, FY0 + 3.0, 1.0)))
area("follow_rim", (RX + 6.5, FY0 + 6.0, 2.4), 1.0, (1.0, 0.75, 0.45), lights_for(NIGHT, 150), target=empty("frT", (RX + 5.2, FY0 + 1.5, 1.0)))
# --- uy ichi: TV (miltillovchi ko'k), torsher (iliq), tashqarida oy ---
tv = area("tv", (100.0, -2.6, 0.9), 1.0, (0.55, 0.7, 1.0), [(1, 0)], target=empty("tvT", (100.0, 1.0, 0.9)), shape=(1.2, 0.7))
rr2 = random.Random(3)
for f in range(1, END + 1, 3):
    on = any(a <= f <= b for a, b in HOME)
    tv.data.energy = (120 + rr2.uniform(-50, 50)) if on else 0; tv.data.keyframe_insert("energy", frame=f)
point("floorlamp_l", (98.3, 1.9, 1.55), 0.15, (1.0, 0.75, 0.45), lights_for(HOME, 60))
area("win_spill", (100.0, 1.8, 2.3), 2.5, (1.0, 0.8, 0.55), lights_for(HOME, 140), target=empty("wsT", (100.0, 3.2, 1.4)), shape=(3.6, 0.6))
area("out_moon", (100.0, 6.0, 3.0), 3.0, (0.45, 0.6, 1.0), lights_for(HOME, 220), target=empty("omT", (100.0, 2.8, 1.2)))
area("room_fill", (100.0, -1.5, 2.5), 2.0, (0.9, 0.8, 0.7), lights_for(HOME, 60), target=empty("rfT", (100.0, 1.0, 0.8)))
# --- to'y zali: derazalardan kun nuri + iliq tepadan ---
for y in (-6.5, -3.0, 0.5, 4.0):
    for sx in (-1, 1):
        l = area(f"t_winl{y}{sx}", (TX + sx * 5.2, y, 3.6), 1.0, (0.85, 0.92, 1.0), lights_for(HALL, 500), shape=(1.3, 3.2))
        l.rotation_euler = (0, R(-90 * sx), 0)
area("t_top", (TX, 0.0, 6.6), 4.0, (1.0, 0.85, 0.65), lights_for(HALL, 900), shape=(6.0, 14.0))
area("t_altar_key", (TX, 3.5, 4.5), 2.0, (1.0, 0.9, 0.8), lights_for(HALL, 350), target=empty("takT", (TX, 6.8, 1.4)))
area("t_meg_key", (TX + 1.2, MSEAT.y + 1.8, 2.6), 1.0, (1.0, 0.9, 0.8), lights_for(rng("stand"), 120), target=empty("tmkT", (MSEAT.x, MSEAT.y, 1.4)))
for sx in (-1, 1):
    for dy in (0, 1.2):
        point(f"cflame{sx}{dy}", (TX + sx * 2.6, 6.2 + dy, ALT_Z + 1.62), 0.02, (1.0, 0.6, 0.25), lights_for(HALL, 3))

# ======================================================================
# 7) RENDER
# ======================================================================
for o in strt: vis(o, DAY + NIGHT, recursive=(o.type == "EMPTY"))
for o in home: vis(o, HOME, recursive=(o.type == "EMPTY"))
for o in hall: vis(o, HALL, recursive=(o.type == "EMPTY"))
ev = os.environ.get("EVENTS")
if ev:
    json.dump({"shots": SHOTS, "end": END, "pops": POPS, "stand": ST_UP, "stand_done": ST_DONE, "kate_walk": [K_WALK0, K_WALK1]}, open(ev, "w"))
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

def blocked_check():
    """kamera biror narsa ichida emasmi (CLAUDE.md: ray_cast 6 yo'nalish, 0.12 m)"""
    dg = bpy.context.evaluated_depsgraph_get(); bad = []
    for f in range(1, END + 1, 3):
        sc.frame_set(f); cam = sc.camera; p = cam.matrix_world.translation
        hits = 0
        for d in (V(1, 0, 0), V(-1, 0, 0), V(0, 1, 0), V(0, -1, 0), V(0, 0, 1), V(0, 0, -1)):
            h = sc.ray_cast(dg, p, d, distance=0.12)
            if h[0]: hits += 1
        fw = cam.matrix_world.to_3x3() @ V(0, 0, -1)
        h = sc.ray_cast(dg, p, fw, distance=0.25)
        if hits >= 3 or h[0]: bad.append((f, cam.name, h[4].name if h[0] and h[4] else "-"))
    print("BLOCKED", bad)
if os.environ.get("CHECK"): blocked_check()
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
