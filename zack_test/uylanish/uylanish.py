# "Qachon uylanasan?" — Zack D. Films uslubida 33.29 s video (799 kadr, 24 fps, 9:16) + logo kartasi (montaj.sh).
# Ovoz: foydalanuvchining o'zbekcha ovozi (Whisper bilan matnga o'girilgan, STORYBOARD.md).
# Asos: zack_test/qarsak/qarsak.py (yordamchilar) + mixchar.py.
# Assetlar: zack_test/tools/get_uylanish.sh
# Render: OUT=/tmp/claude-0/frames/ SAMPLES=8 PCT=40 /tmp/claude-0/bvenv/bin/python -I zack_test/uylanish/uylanish.py --render
# Sinov:  FRAMES=20,110,300,470,560,700 PCT=35 OUT=/tmp/claude-0/test/ ... --render
# Voqealar (tovush uchun): EVENTS=/tmp/claude-0/uylanish_events.json
#
# Joylar (dunyo koordinatasi):
#   OSHXONA/MEHMONXONA — (0,0,0): ovqat stoli markazda (uzun tomoni X), Josh -Y tomonda (+Y ga qaraydi).
#   TO'YXONA           — (60,0,0): zal, raqs maydoni, dumaloq stollar; Kate va Josh -Y ga (kameraga) qaraydi.
#   JANOZA             — (120,0,0): maysazor, gulchambar -Y da; odamlar -Y ga qaraydi.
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
END = 799
sc.frame_start, sc.frame_end = 1, END

# ---------------- kadrlar (ovoz so'zlariga bog'langan, STORYBOARD.md) ----------------
SHOTS = [(1, "hook"), (36, "ask"), (86, "smile"), (145, "xato"), (171, "never"), (219, "three"), (255, "step1"),
         (346, "weight"), (363, "shock"), (385, "ring"), (428, "kneel"), (457, "turkey"), (514, "wedding"),
         (585, "navbat1"), (621, "funeral"), (681, "navbat2"), (720, "end")]
S = {}
for i, (f, n) in enumerate(SHOTS):
    S[n] = (f, (SHOTS[i + 1][0] - 1) if i + 1 < len(SHOTS) else END)
def rng(*names): return [S[n] for n in names]
DINING = rng("hook", "ask", "smile", "xato", "never", "three", "step1", "weight", "shock", "ring", "kneel", "turkey")
WEDDING = rng("wedding", "navbat1")
FUNERAL = rng("funeral", "navbat2", "end")
LID_OPEN = 392                                   # uzuk qutisi ochiladi
FORK_DROP = 368                                  # "qancha?" — vilka tushadi
THUNDER = 793                                    # "Chunki..." 33.0 s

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

def hide_all(objs, ranges):
    for o in objs:
        if o.type != "EMPTY": vis(o, ranges, recursive=False)
        else:
            for c in o.children_recursive:
                if c.type != "EMPTY": vis(c, ranges, recursive=False)

# ======================================================================
# 1) OVQAT XONASI (kechki ovqat, iliq chiroq)
# ======================================================================
din = []
def D_(o): din.append(o); return o
RW, RD, RH = 7.0, 6.4, 2.8
D_(plane("d_floor", (RW, RD), (0, 0, 0), pbr("d_floor_m", "laminate_floor_02", 0.5)))
dwall = pbr("d_wall", "painted_plaster_wall", 0.6, tint=(0.92, 0.78, 0.6))
D_(box("d_wb", (RW, 0.1, RH), (0, RD / 2, RH / 2), dwall))
D_(box("d_wf", (RW, 0.1, RH), (0, -RD / 2, RH / 2), dwall))
D_(box("d_wl", (0.1, RD, RH), (-RW / 2, 0, RH / 2), dwall))
D_(box("d_wr", (0.1, RD, RH), (RW / 2, 0, RH / 2), dwall))
D_(box("d_ceil", (RW, RD, 0.1), (0, 0, RH + 0.05), mat("d_ceil_m", (0.85, 0.83, 0.8), 0.8)))
# yog'och panel (devor pastki qismi) va plintus
panel = mat("d_panel", (0.25, 0.13, 0.07), 0.45, coat=0.2)
for nm, sz, loc in (("pb", (RW, 0.03, 0.9), (0, RD / 2 - 0.065, 0.45)), ("pl", (0.03, RD, 0.9), (-RW / 2 + 0.065, 0, 0.45)),
                    ("pr", (0.03, RD, 0.9), (RW / 2 - 0.065, 0, 0.45)), ("pf", (RW, 0.03, 0.9), (0, -RD / 2 + 0.065, 0.45))):
    D_(box("d_" + nm, sz, loc, panel, bevel=0.005))
# deraza (orqa devorda): tungi ko'k shisha + parda
D_(box("win_glass", (1.4, 0.02, 1.3), (-1.9, RD / 2 - 0.04, 1.65), mat("win_g", (0.02, 0.04, 0.1), 0.05, emit=0.6, emit_col=(0.08, 0.15, 0.4))))
D_(box("win_frame", (1.5, 0.06, 0.06), (-1.9, RD / 2 - 0.06, 1.65), mat("win_f", (0.9, 0.9, 0.88), 0.4)))
D_(box("win_frame2", (0.06, 0.06, 1.4), (-1.9, RD / 2 - 0.06, 1.65), mat("win_f2", (0.9, 0.9, 0.88), 0.4)))
curtain = mat("curtain", (0.45, 0.08, 0.06), 0.9, sheen=0.6)
for dx in (-0.95, 0.95):
    c_ = D_(box("curtain", (0.45, 0.06, 2.3), (-1.9 + dx, RD / 2 - 0.12, 1.45), curtain)); noisy(c_, 0.03, 0.15)
TOPZ = 0.75
TBL = V(0, 0, 0)
D_(import_gltf(PH + "dining_table/dining_table.gltf", tuple(TBL), 0, (1.0, 1.0, TOPZ / 0.873)))
# stullar: qahramonlar o'tiradigan joylar (stul sukut bo'yicha -Y ga qaraydi = qahramon rz 0)
JC = V(0.0, -1.02, 0); KC_ = V(0.42, 1.02, 0); MC_ = V(-0.48, 1.02, 0); BC = V(1.52, 0.05, 0)
def face(a, b):
    """a -> b yo'nalishiga qaratish uchun root z burilishi (gradus); qahramon rot 0 da -Y ga qaraydi."""
    d = Vector(b) - Vector(a); return math.degrees(math.atan2(d.x, -d.y))
CHAIRS = {}
for nm, P in (("josh", JC), ("kate", KC_), ("martha", MC_), ("brian", BC), ("e1", V(-1.52, 0.05, 0))):
    CHAIRS[nm] = D_(import_gltf(PH + "dining_chair_02/dining_chair_02.gltf", tuple(P + V(0, 0, 0)), face(P, TBL), 1.0))
# Josh stuli tizza cho'kishda chetga suriladi
jch = CHAIRS["josh"]
key(jch, 1, loc=tuple(JC)); key(jch, S["kneel"][0] - 1, loc=tuple(JC)); key(jch, S["kneel"][0], loc=tuple(JC + V(-0.75, -0.25, 0)))
interp(jch, "CONSTANT")
# dasturxon ustidagilar
plate_m = mat("plate", (0.95, 0.95, 0.93), 0.12, coat=0.7)
gold_m = mat("gold", (1.0, 0.72, 0.32), 0.18, metal=1.0)
steel = mat("steel", (0.85, 0.85, 0.87), 0.15, metal=1.0)
glass_m = mat("glass", (0.85, 0.9, 0.95), 0.03, alpha=0.18, coat=1.0)
juice_m = mat("juice", (0.55, 0.05, 0.08), 0.1, alpha=0.85, coat=1.0)
food_cols = [(0.62, 0.3, 0.07), (0.2, 0.42, 0.1), (0.75, 0.55, 0.2), (0.55, 0.12, 0.08)]
SEATS = {"josh": JC, "kate": KC_, "martha": MC_, "brian": BC, "e1": V(-1.52, 0.05, 0)}
for i, (nm, P) in enumerate(SEATS.items()):
    d = (TBL - P); d.z = 0; d.normalize()
    pc = P + d * (0.58 if nm in ("brian", "e1") else 0.62)
    pc.z = TOPZ
    D_(cyl("plate_" + nm, 0.13, 0.014, tuple(pc + V(0, 0, 0.008)), plate_m, verts=48))
    D_(cyl("plate2_" + nm, 0.1, 0.012, tuple(pc + V(0, 0, 0.022)), plate_m, verts=48))
    D_(cyl("food_" + nm, 0.055, 0.025, tuple(pc + V(0.01, 0.0, 0.04)), mat(f"food{i}", food_cols[i % 4], 0.6), verts=20))
    side = Vector((-d.y, d.x, 0))
    if nm != "kate":
        D_(box("fork_" + nm, (0.012, 0.17, 0.004), tuple(pc + side * 0.17 + V(0, 0, 0.004)), steel, rot=(0, 0, math.degrees(math.atan2(-d.x, d.y)))))
    D_(box("knife_" + nm, (0.014, 0.19, 0.004), tuple(pc - side * 0.17 + V(0, 0, 0.004)), steel, rot=(0, 0, math.degrees(math.atan2(-d.x, d.y)))))
    gp = pc + d * 0.2 - side * 0.12
    D_(cyl("glass_" + nm, 0.032, 0.12, tuple(gp + V(0, 0, 0.06)), glass_m))
    D_(cyl("juice_" + nm, 0.029, 0.07, tuple(gp + V(0, 0, 0.037)), juice_m))
# Kate vilkasi: "qancha?" da qo'lidan tushadi (stolga urilib sakraydi)
KFORK0 = KC_ + V(-0.17, -0.62, TOPZ + 0.004)
kfork = D_(box("kate_fork", (0.012, 0.17, 0.004), tuple(KFORK0), steel))
key(kfork, 1, loc=tuple(KFORK0 + V(0, 0, 0.06)), rot=(25, 0, 10))
key(kfork, FORK_DROP, loc=tuple(KFORK0 + V(0, 0, 0.06)), rot=(25, 0, 10))
key(kfork, FORK_DROP + 4, loc=tuple(KFORK0), rot=(0, 0, 25))
key(kfork, FORK_DROP + 7, loc=tuple(KFORK0 + V(0.01, -0.02, 0.025)), rot=(8, 4, 40))
key(kfork, FORK_DROP + 10, loc=tuple(KFORK0 + V(0.02, -0.03, 0)), rot=(0, 0, 48))
# non (o'zbek noni) va boshqa taomlar
non_m = mat("non", (0.62, 0.36, 0.14), 0.7)
for i, (x, y) in enumerate(((-0.62, -0.18), (0.68, 0.22), (-0.2, 0.32))):
    n_ = D_(cyl(f"non{i}", 0.12, 0.035, (x, y, TOPZ + 0.018), non_m, verts=40)); noisy(n_, 0.004, 0.05)
    D_(cyl(f"non_c{i}", 0.06, 0.012, (x, y, TOPZ + 0.037), mat(f"non_c{i}", (0.78, 0.6, 0.35), 0.8), verts=32))
D_(import_gltf(PH + "food_pomegranate_01/food_pomegranate_01.gltf", (0.35, -0.3, TOPZ), 20, 1.0))
D_(import_gltf(PH + "food_pomegranate_01/food_pomegranate_01.gltf", (0.45, -0.22, TOPZ), 80, 0.9))
D_(import_gltf(PH + "carrot_cake/carrot_cake.gltf", (-0.75, 0.3, TOPZ), 0, 1.0))
D_(import_gltf(PH + "tea_set_01/tea_set_01.gltf", (0.88, -0.32, TOPZ), 200, 0.8))
D_(import_gltf(PH + "brass_candleholders/brass_candleholders.gltf", (-0.45, -0.05, TOPZ), 0, 0.42))
flame_m = mat("flame", (1.0, 0.6, 0.2), emit=25.0)
# --- QOVURILGAN KURKA (protsedural): tana, sonlar (suyak uchida qog'oz), qanotlar, laganda ---
TK = V(0.02, 0.06, TOPZ)
def turkey_skin():
    m = bpy.data.materials.new("turkey_skin"); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links; b = N["Principled BSDF"]
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 18; nz.inputs["Detail"].default_value = 8
    cr = N.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (0.32, 0.12, 0.03, 1); cr.color_ramp.elements[1].color = (0.85, 0.48, 0.14, 1)
    cr.color_ramp.elements[0].position = 0.35; cr.color_ramp.elements[1].position = 0.7
    L.new(nz.outputs["Fac"], cr.inputs[0]); L.new(cr.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.32; b.inputs["Coat Weight"].default_value = 0.6; b.inputs["Coat Roughness"].default_value = 0.15
    b.inputs["Subsurface Weight"].default_value = 0.15; b.inputs["Subsurface Scale"].default_value = 0.005
    bm = N.new("ShaderNodeBump"); bm.inputs["Strength"].default_value = 0.35; bm.inputs["Distance"].default_value = 0.004
    nz2 = N.new("ShaderNodeTexNoise"); nz2.inputs["Scale"].default_value = 90
    L.new(nz2.outputs["Fac"], bm.inputs["Height"]); L.new(bm.outputs[0], b.inputs["Normal"])
    return m
tskin = turkey_skin()
bone_m = mat("bone", (0.95, 0.92, 0.85), 0.5)
paper_m = mat("paper", (0.98, 0.98, 0.98), 0.7)
tparts = []
def uvs(name, loc, sc_, rot=(0, 0, 0), m=tskin):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=24, radius=1, location=(0, 0, 0)); o = bpy.context.object
    o.name = name; o.scale = sc_; bpy.ops.object.transform_apply(scale=True)
    o.location = loc; o.rotation_euler = [R(a) for a in rot]; o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = True
    return o
platter = D_(cyl("platter", 0.28, 0.02, tuple(TK + V(0, 0, 0.012)), plate_m, verts=64)); platter.scale = (1.25, 0.95, 1)
tb = D_(uvs("t_body", tuple(TK + V(0, 0, 0.1)), (0.17, 0.13, 0.1))); noisy(tb, 0.008, 0.06)
D_(uvs("t_breast", tuple(TK + V(-0.05, 0, 0.14)), (0.1, 0.1, 0.07)))
for s_ in (-1, 1):
    D_(uvs(f"t_thigh{s_}", tuple(TK + V(0.07, s_ * 0.1, 0.1)), (0.09, 0.055, 0.06), rot=(0, -20, s_ * 15)))
    D_(uvs(f"t_wing{s_}", tuple(TK + V(-0.06, s_ * 0.12, 0.08)), (0.07, 0.03, 0.04), rot=(0, 10, -s_ * 20)))
    D_(cyl(f"t_bone{s_}", 0.011, 0.07, tuple(TK + V(0.18, s_ * 0.13, 0.14)), bone_m, rot=(0, 62, s_ * 15)))
    pp = D_(cyl(f"t_paper{s_}", 0.017, 0.035, tuple(TK + V(0.21, s_ * 0.137, 0.155)), paper_m, rot=(0, 62, s_ * 15), verts=12))
garn = mat("garnish", (0.12, 0.38, 0.06), 0.6)
orng = mat("orange", (0.95, 0.42, 0.05), 0.4, coat=0.3)
for i in range(14):
    a = i / 14 * 2 * math.pi
    p = TK + V(math.cos(a) * 0.27, math.sin(a) * 0.2, 0.03)
    D_(uvs(f"garn{i}", tuple(p), (0.035, 0.03, 0.02), m=garn if i % 3 else orng))
# osma qandil (Chandelier_02) va devordagi narsalar
D_(import_gltf(PH + "Chandelier_02/Chandelier_02.gltf", (0, 0.0, RH - 0.92), 0, 1.0))
CLOCK_P = V(1.6, RD / 2 - 0.06, 1.95)
clock = D_(import_gltf(PH + "wall_clock/wall_clock.gltf", tuple(CLOCK_P), 0, 1.3))
D_(import_gltf(PH + "fancy_picture_frame_01/fancy_picture_frame_01.gltf", (RW / 2 - 0.08, -0.4, 1.7), 90, 1.4))
D_(import_gltf(PH + "fancy_picture_frame_01/fancy_picture_frame_01.gltf", (-RW / 2 + 0.08, 0.6, 1.7), -90, 1.2))
D_(import_gltf(PH + "potted_plant_01/potted_plant_01.gltf", (-RW / 2 + 0.5, RD / 2 - 0.5, 0), 0, 1.3))
D_(import_gltf(PH + "potted_plant_01/potted_plant_01.gltf", (RW / 2 - 0.5, -RD / 2 + 0.5, 0), 60, 1.2))
D_(import_gltf(PH + "sofa_02/sofa_02.gltf", (2.4, RD / 2 - 0.5, 0), 180, 1.0))
# soat millari: "never" kadrida tez aylanadi (vaqt o'tyapti)
hands = [o for o in clock.children_recursive if "hand" in o.name]
for h in hands:
    sp = {"hours": 1.0, "minute": 12.0, "second": 40.0}
    k_ = next((v for kk, v in sp.items() if kk in h.name), 1.0)
    h.rotation_mode = "XYZ"; r0 = h.rotation_euler.y
    n0, n1 = S["never"]
    h.rotation_euler.y = r0; h.keyframe_insert("rotation_euler", index=1, frame=1)
    h.keyframe_insert("rotation_euler", index=1, frame=n0)
    h.rotation_euler.y = r0 + k_ * 2 * math.pi * 0.9; h.keyframe_insert("rotation_euler", index=1, frame=n1)
    interp(h, "LINEAR")
# uzuk qutisi (BlenderKit c3bb3fa5) + oltin uzuk: "ring" kadrida stolda ochiladi, "turkey" da Josh qo'lida
def ring_box(name, loc, rz=0.0, scale=1.0):
    g = import_gltf(BK + "c3bb3fa5_u.glb", loc, rz, scale); g.name = name
    top = next(o for o in g.children_recursive if o.name.startswith("TOP"))
    bot = next(o for o in g.children_recursive if o.name.startswith("BOTTOM"))
    return g, top, bot
RB = V(0.08, -0.47, TOPZ)
rbox, rtop, rbot = ring_box("ringbox_table", tuple(RB), 160, 1.0)
D_(rbox)
ring_m = mat("ring_gold", (1.0, 0.76, 0.38), 0.08, metal=1.0)
dia_m = mat("diamond", (1.0, 1.0, 1.0), 0.0, emit=0.0); dia_m.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 1.0
dia_m.node_tree.nodes["Principled BSDF"].inputs["IOR"].default_value = 2.4
def ring_obj(name, parent, loc):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.0105, minor_radius=0.0018, major_segments=48, minor_segments=12, location=(0, 0, 0))
    t = bpy.context.object; t.name = name; t.data.materials.append(ring_m)
    for p in t.data.polygons: p.use_smooth = True
    t.rotation_euler = (R(90), 0, 0); t.location = loc; t.parent = parent
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.0035, location=(0, 0, 0)); d = bpy.context.object
    d.name = name + "_dia"; d.data.materials.append(dia_m); d.parent = t; d.location = (0, 0.0118, 0); d.scale = (1, 0.8, 1)
    return t
# qopqoq oshig'i: TOP mesh orqa chetida — bo'sh ob'ekt atrofida aylantiramiz
bpy.context.view_layer.update()
def lid_hinge(top, bot, name):
    pts = [top.matrix_world @ Vector(c) for c in top.bound_box]
    yb = max(p.y for p in pts); zb = min(p.z for p in pts)
    hinge = empty(name, (sum(p.x for p in pts) / 8, yb, zb))
    mw = top.matrix_world.copy(); top.parent = hinge; top.matrix_parent_inverse = hinge.matrix_world.inverted()
    return hinge
# qutini mahalliy fazoda ochish uchun: guruhni vaqtincha (0,0,0) ga qo'yib o'lchaymiz
rbox.location = (0, 0, 0); rbox.rotation_euler = (0, 0, 0); bpy.context.view_layer.update()
hz = lid_hinge(rtop, rbot, "lid_hinge"); hz.parent = rbox
rbox.location = tuple(RB); rbox.rotation_euler = (0, 0, R(160))
bpy.context.view_layer.update()
pts = [rbot.matrix_world @ Vector(c) for c in rbot.bound_box]
ring1 = ring_obj("ring1", rbox, (0, 0, 0)); 
rbox_inv = rbox.matrix_world.inverted()
ctr = Vector((sum(p.x for p in pts) / 8, sum(p.y for p in pts) / 8, max(p.z for p in pts) + 0.006))
ring1.location = rbox_inv @ ctr
key(hz, 1, rot=(0, 0, 0)); key(hz, LID_OPEN, rot=(0, 0, 0)); key(hz, LID_OPEN + 9, rot=(-108, 0, 0)); key(hz, LID_OPEN + 12, rot=(-100, 0, 0))
interp(hz, "BEZIER")

# ======================================================================
# 2) TO'YXONA (60,0,0): qandillar, oq dasturxonli dumaloq stollar, gul ravoq, iliq bokeh chiroqlar
# ======================================================================
wed = []
def W_(o): wed.append(o); return o
WC = V(60.0, 0.0, 0.0)
HW, HD, HH = 16.0, 16.0, 4.6
marble = pbr("w_floor_m", "marble_01", 0.35)
W_(plane("w_floor", (HW, HD), tuple(WC), marble))
wwall = pbr("w_wall", "painted_plaster_wall", 0.5, tint=(0.42, 0.12, 0.12))
W_(box("w_wb", (HW, 0.2, HH), tuple(WC + V(0, HD / 2, HH / 2)), wwall))
W_(box("w_wf", (HW, 0.2, HH), tuple(WC + V(0, -HD / 2, HH / 2)), wwall))
W_(box("w_wl", (0.2, HD, HH), tuple(WC + V(-HW / 2, 0, HH / 2)), wwall))
W_(box("w_wr", (0.2, HD, HH), tuple(WC + V(HW / 2, 0, HH / 2)), wwall))
W_(box("w_ceil", (HW, HD, 0.2), tuple(WC + V(0, 0, HH + 0.1)), mat("w_ceil_m", (0.05, 0.03, 0.03), 0.8)))
# oltin ustunlar
gold_col = mat("w_gold", (0.9, 0.62, 0.28), 0.25, metal=1.0)
for x in (-7.4, 7.4):
    for y in (-6, -2, 2, 6):
        W_(cyl("w_col", 0.18, HH, tuple(WC + V(x, y, HH / 2)), gold_col))
# iliq "fairy lights" — shift ostida osilgan zanjirlar (bokeh)
bulb = mat("bulb", (1.0, 0.72, 0.38), emit=30.0)
random.seed(3)
for j in range(9):
    y = -7 + j * 1.75
    for i in range(40):
        x = -7.6 + i * 0.39
        z = HH - 0.15 - 0.45 * math.sin(math.pi * (i / 39.0)) ** 1.0 * (0.6 + 0.4 * ((j % 2)))
        bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=6, radius=0.03, location=tuple(WC + V(x, y, z)))
        o = bpy.context.object; o.data.materials.append(bulb); W_(o)
# qandillar
for x, y in ((-3.5, -2.5), (3.5, -2.5), (0, 1.5), (-3.5, 4.5), (3.5, 4.5)):
    W_(import_gltf(PH + "Chandelier_01/Chandelier_01.gltf", tuple(WC + V(x, y, HH)), 0, 1.6))
# dumaloq stollar oq dasturxon bilan, ustida gul
cloth_w = mat("w_cloth", (0.95, 0.94, 0.9), 0.75, sheen=0.5)
rose_cols = [(0.9, 0.2, 0.35), (1.0, 0.85, 0.88), (0.95, 0.5, 0.6)]
TABLES_W = [(-4.5, 2.2), (4.5, 2.2), (-5.0, -3.2), (5.0, -3.2), (-2.3, 5.4), (2.3, 5.4), (-5.6, 6.0), (5.6, 6.0)]
for k, (x, y) in enumerate(TABLES_W):
    P = WC + V(x, y, 0)
    cl = W_(cyl(f"w_tcloth{k}", 0.85, 0.76, tuple(P + V(0, 0, 0.38)), cloth_w, verts=48))
    W_(cyl(f"w_ttop{k}", 0.86, 0.02, tuple(P + V(0, 0, 0.77)), cloth_w, verts=48))
    W_(cyl(f"w_vase{k}", 0.06, 0.22, tuple(P + V(0, 0, 0.89)), glass_m))
    for r_ in range(9):
        a = r_ / 9 * 2 * math.pi
        W_(uvs(f"w_rose{k}_{r_}", tuple(P + V(math.cos(a) * 0.08, math.sin(a) * 0.08, 1.04 + 0.03 * (r_ % 2))), (0.045, 0.045, 0.04),
               m=mat(f"rose{k}{r_}", rose_cols[(k + r_) % 3], 0.6, sheen=0.4)))
    for c_ in range(6):
        a = c_ / 6 * 2 * math.pi + 0.3
        W_(cyl(f"w_pl{k}_{c_}", 0.12, 0.012, tuple(P + V(math.cos(a) * 0.6, math.sin(a) * 0.6, 0.785)), plate_m, verts=32))
        cc = P + V(math.cos(a) * 1.1, math.sin(a) * 1.1, 0)
        W_(box(f"w_ch{k}_{c_}", (0.42, 0.42, 0.06), tuple(cc + V(0, 0, 0.46)), gold_col, bevel=0.01))
        W_(box(f"w_chb{k}_{c_}", (0.42, 0.05, 0.55), tuple(cc + V(math.cos(a) * 0.2, math.sin(a) * 0.2, 0.75)), gold_col,
               rot=(0, 0, math.degrees(a) + 90), bevel=0.01))
# gul ravoq (kelin-kuyov sahnasi) orqa devor oldida
arch_c = WC + V(0, 7.2, 0)
for i in range(70):
    a = math.pi * i / 69
    p = arch_c + V(math.cos(a) * 2.2, 0, 0.2 + math.sin(a) * 3.0)
    W_(uvs(f"arch{i}", tuple(p), (0.16, 0.12, 0.14), m=mat(f"archm{i % 3}", rose_cols[i % 3], 0.6, sheen=0.4)))
W_(box("stage", (6.0, 2.4, 0.3), tuple(arch_c + V(0, -0.2, 0.15)), mat("stage_m", (0.92, 0.9, 0.86), 0.5)))
dance = W_(cyl("dance_floor", 3.2, 0.012, tuple(WC + V(0, 2.0, 0.006)), mat("dance_m", (0.9, 0.75, 0.5), 0.15, metal=0.4, coat=0.8), verts=64))

# ======================================================================
# 3) JANOZA (120,0,0): bulutli kun, maysazor, daraxtlar, gulchambar, qora kiyimdagi odamlar
# ======================================================================
fun = []
def F_(o): fun.append(o); return o
FC = V(120.0, 0.0, 0.0)
grass = pbr("f_grass", "grass_path_2", 0.25, tint=(0.75, 0.85, 0.7))
gp_ = F_(plane("f_ground", (80, 80), tuple(FC), grass))
F_(box("f_path", (1.6, 30, 0.02), tuple(FC + V(-3.2, 0, 0.01)), pbr("f_path_m", "concrete_pavement", 0.4)))
for i, (x, y, rz, s_) in enumerate(((-9, 8, 0, 1.2), (8, 10, 60, 1.4), (-14, -6, 120, 1.3), (13, -4, 200, 1.1), (2, 18, 30, 1.6), (-6, 20, 90, 1.5),
                                    (16, 14, 10, 1.3), (-18, 12, 70, 1.4), (5, -16, 150, 1.4), (-8, -18, 40, 1.3))):
    if i == 0:
        tree0 = F_(import_gltf(PH + "island_tree_01/island_tree_01.gltf", tuple(FC + V(x, y, 0)), rz, s_))
    else:
        g = F_(empty(f"tree{i}", tuple(FC + V(x, y, 0)))); g.rotation_euler.z = R(rz); g.scale = (s_,) * 3
        for c_ in tree0.children:
            d_ = c_.copy(); sc.collection.objects.link(d_); d_.parent = g
for i in range(10):
    a = i / 10 * 2 * math.pi
    if i == 0:
        shrub0 = F_(import_gltf(PH + "shrub_01/shrub_01.gltf", tuple(FC + V(math.cos(a) * 7 + 1.0, math.sin(a) * 6 - 1.0, 0)), math.degrees(a), 1.4))
    else:
        g = F_(empty(f"shrub{i}", tuple(FC + V(math.cos(a) * 7 + 1.0, math.sin(a) * 6 - 1.0, 0)))); g.rotation_euler.z = a; g.scale = (1.4,) * 3
        for c_ in shrub0.children:
            d_ = c_.copy(); sc.collection.objects.link(d_); d_.parent = g
# gulchambar (oq va qizil gullar halqasi) tirgovichda
WR = FC + V(-0.2, -3.2, 0)
stand_m = mat("stand", (0.12, 0.08, 0.05), 0.5)
for dx in (-0.35, 0.35):
    F_(cyl("w_leg", 0.02, 1.6, tuple(WR + V(dx, 0.15, 0.78)), stand_m, rot=(-8, 0, 0)))
F_(cyl("w_leg_b", 0.02, 1.6, tuple(WR + V(0, 0.45, 0.78)), stand_m, rot=(18, 0, 0)))
bpy.ops.mesh.primitive_torus_add(major_radius=0.55, minor_radius=0.12, major_segments=48, minor_segments=12, location=tuple(WR + V(0, 0.1, 1.45)))
wr = bpy.context.object; wr.rotation_euler = (R(90), 0, 0); wr.data.materials.append(mat("leaf", (0.08, 0.22, 0.06), 0.7)); noisy(wr, 0.03, 0.05); F_(wr)
for i in range(36):
    a = i / 36 * 2 * math.pi
    p = WR + V(math.cos(a) * 0.55, 0.0, 1.45 + math.sin(a) * 0.55)
    F_(uvs(f"wfl{i}", tuple(p), (0.07, 0.06, 0.07), m=mat(f"wflm{i % 2}", (0.95, 0.95, 0.92) if i % 2 else (0.75, 0.05, 0.08), 0.6, sheen=0.3)))
F_(box("w_ribbon", (0.12, 0.02, 0.7), tuple(WR + V(0.25, 0.0, 0.95)), mat("ribbon", (0.02, 0.02, 0.02), 0.4), rot=(0, -15, 0)))
# oq stullar qatorlari (orqada, bo'sh)
chair_w = mat("chair_w", (0.9, 0.9, 0.88), 0.4)
for r_ in range(3):
    for i in range(6):
        p = FC + V(-2.2 + i * 0.6 + (1.8 if i > 2 else 0), 2.8 + r_ * 0.9, 0)
        F_(box(f"fch{r_}{i}", (0.42, 0.42, 0.04), tuple(p + V(0, 0, 0.45)), chair_w, bevel=0.01))
        F_(box(f"fchb{r_}{i}", (0.42, 0.04, 0.45), tuple(p + V(0, 0.2, 0.7)), chair_w, bevel=0.01))
        for dx in (-0.18, 0.18):
            for dy in (-0.18, 0.18):
                F_(cyl(f"fchl{r_}{i}", 0.012, 0.45, tuple(p + V(dx, dy, 0.225)), chair_w, verts=8))
# yomg'ir: zarralar (tomchi uzunchoq sfera; motion blur'da chiziq bo'ladi)
bpy.ops.mesh.primitive_uv_sphere_add(segments=6, ring_count=4, radius=1, location=(0, 0, -50))
drop = bpy.context.object; drop.name = "drop"; drop.scale = (0.003, 0.003, 0.003)
drop.data.materials.append(mat("drop_m", (0.8, 0.85, 0.9), 0.05, alpha=0.5, emit=0.4, emit_col=(0.7, 0.75, 0.8)))
bpy.ops.mesh.primitive_plane_add(size=1, location=tuple(FC + V(0, -1.5, 6.0)))
rain = bpy.context.object; rain.name = "rain_emit"; rain.scale = (9, 9, 1)
ps = rain.modifiers.new("rain", "PARTICLE_SYSTEM").particle_system; pst = ps.settings
pst.count = 4500; pst.frame_start = S["funeral"][0] - 30; pst.frame_end = END; pst.lifetime = 34
pst.emit_from = "FACE"; pst.normal_factor = -11.0; pst.factor_random = 0.5
pst.render_type = "OBJECT"; pst.instance_object = drop; pst.particle_size = 1.0; pst.size_random = 0.4
pst.effector_weights.gravity = 0.4
rain.show_instancer_for_render = False
F_(rain)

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
def strip_once(arm, act, start, end, speed=1.0, src=None):
    """bir marta o'ynaydi va oxirgi pozani end gacha ushlab turadi"""
    s = mc.add_strip(arm, act, start, speed=speed, blend=0, hold=False, src=src)
    s.blend_in = s.blend_out = 0; s.use_auto_blend = False
    ln = (s.action_frame_end - s.action_frame_start) * s.scale
    if start + ln < end:
        a1 = s.action_frame_end
        tr = arm.animation_data.nla_tracks.new(); h = tr.strips.new(act.name + "_hold", int(start + ln) + 1, act)
        if hasattr(h, "action_slot") and act.slots: h.action_slot = act.slots[0]
        h.action_frame_start = a1 - 0.5; h.action_frame_end = a1
        h.scale = max(0.01, (end - int(start + ln)) / 0.5); h.blend_in = h.blend_out = 0; h.use_auto_blend = False
        h.extrapolation = "NOTHING"
    return s
def load(name, file, scale=1.0):
    root, arm, ms = mc.load_character(name, file); sc.render.fps = 24
    root.scale = (scale,) * 3
    return root, arm, ms
def HP(arm, f, off, bone="Head"):
    """Head fazosidagi nuqta (X chap, Y tepa, Z old; metr) -> dunyo"""
    sc.frame_set(f)
    M = arm.matrix_world @ arm.pose.bones["mixamorig:" + bone].matrix
    o = M.translation; x = M.col[0].xyz.normalized(); y = M.col[1].xyz.normalized(); z = M.col[2].xyz.normalized()
    return o + x * off[0] + y * off[1] + z * off[2]
def BW(arm, b, f):
    sc.frame_set(f); return arm.matrix_world @ arm.pose.bones["mixamorig:" + b].head
def place(root, f, loc, rz=0.0):
    key(root, f, loc=tuple(loc), rot=(0, 0, rz))
def hips_local(root, arm, act, af):
    """harakatning af-kadridagi Hips joyi (root fazosida) — strip'lar qo'shilishidan OLDIN chaqir"""
    ad = arm.animation_data; ad.action = act
    if hasattr(ad, "action_slot") and act.slots: ad.action_slot = act.slots[0]
    root.location = (0, 0, 0); root.rotation_euler = (0, 0, 0)
    sc.frame_set(int(af)); bpy.context.view_layer.update()
    h = root.matrix_world.inverted() @ arm.matrix_world @ arm.pose.bones["mixamorig:Hips"].head
    ad.action = None
    return h.copy()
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
CLOTH_KEYS = ("Shirt", "Pants", "Suit", "Hoody", "Zipper", "Belt", "Tie", "Sneakers", "Shoes", "Heels")
def cloth_tint(ms, ranges_black, base_tint=None, black=(0.025, 0.025, 0.028)):
    """kiyim materialini nusxalab, MULTIPLY aralashma qo'shadi: janozada qora (Factor kalitlanadi)"""
    for mesh in ms:
        if not any(k in mesh.name for k in CLOTH_KEYS): continue
        for i, m in enumerate(mesh.data.materials):
            m2 = m.copy(); m2.name = mesh.name + "_cl"; mesh.data.materials[i] = m2
            N = m2.node_tree.nodes; L = m2.node_tree.links; b = N.get("Principled BSDF")
            if not b: continue
            src = b.inputs["Base Color"].links[0].from_socket if b.inputs["Base Color"].links else None
            if base_tint and "Shirt" in mesh.name:
                mt = N.new("ShaderNodeMix"); mt.data_type = "RGBA"; mt.blend_type = "MULTIPLY"; mt.inputs["Factor"].default_value = 1.0
                if src: L.new(src, mt.inputs[6])
                else: mt.inputs[6].default_value = b.inputs["Base Color"].default_value
                mt.inputs[7].default_value = (*base_tint, 1); src = mt.outputs[2]
            mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MIX"
            if src: L.new(src, mx.inputs[6])
            else: mx.inputs[6].default_value = b.inputs["Base Color"].default_value
            mx.inputs[7].default_value = (*black, 1); L.new(mx.outputs[2], b.inputs["Base Color"])
            fi = mx.inputs["Factor"]
            marks = sorted({1} | {a for a, _ in ranges_black} | {e + 1 for _, e in ranges_black})
            for f in marks:
                fi.default_value = 1.0 if any(a <= f <= e for a, e in ranges_black) else 0.0
                fi.keyframe_insert("default_value", frame=f)
            interp(m2.node_tree, "CONSTANT")

IP = dict(inplace=False)
SEATED = A_("Seated_Idle.fbx", **IP); SIT_TALK = A_("Sitting_Talking.fbx", **IP); SIT_TALK2 = A_("Sitting_Talking_2.fbx", **IP)
SIT_POINT = A_("Sitting_And_Pointing.fbx", **IP); SIT_DISAP = A_("Sitting_Disapproval.fbx", **IP)
SIT_LAUGH = A_("Sitting_Laughing.fbx", **IP); DISB2 = A_("Sitting_Disbelief_2.fbx", **IP); DISB3 = A_("Sitting_Disbelief_3.fbx", **IP)
ASKQ = A_("Asking_Question.fbx", **IP)
KNEEL_DOWN = A_("Kneeling_Down.fbx"); KNEEL = A_("Kneeling.fbx")
SECRET = A_("Telling_A_Secret.fbx"); IDLE = A_("Standing_Idle.fbx"); IDLE7 = A_("Idle_7.fbx"); HAPPY = A_("Happy_Idle.fbx")
DANCE = A_("Dancing.fbx"); CLAPS = A_("Clapping.fbx"); TALK2 = A_("Talking_2.fbx"); WATER = A_("Talking_At_Watercooler.fbx")
SAD = A_("Sad_Idle.fbx"); SAD2 = A_("Sad_Idle_2.fbx"); TERR = A_("Terrified.fbx"); REACT = A_("Reacting.fbx"); LAUGH = A_("Laughing.fbx")
SITTING_ACTS = [SEATED, SIT_TALK, SIT_TALK2, SIT_POINT, SIT_DISAP, SIT_LAUGH, DISB2, DISB3, ASKQ]

class Ch:
    def __init__(s, name, file, scale=1.0):
        s.root, s.arm, s.ms = load(name, file, scale)
        s.name = name
        s.hips = {a.name: hips_local(s.root, s.arm, a, a.frame_range[0] + 2) for a in SITTING_ACTS}
        s.ref = s.hips[SEATED.name]
    def sit(s, act, a, b, seat, rz, speed=1.0, src=None, once=False, lift=0.03):
        """seat: stul joyi; harakat Hips'i Seated_Idle Hips'iga tushadigan qilib root siljitiladi"""
        off = s.ref - s.hips[act.name]
        off = Matrix.Rotation(R(rz), 3, "Z") @ Vector((off.x, off.y, 0)) + Vector((0, 0, off.z))
        place(s.root, a, seat + off + V(0, 0, lift), rz)
        (strip_once if once else strip)(s.arm, act, a, b, speed, src)
    def stand(s, act, a, b, loc, rz, speed=1.0, src=None, once=False):
        place(s.root, a, loc, rz)
        (strip_once if once else strip)(s.arm, act, a, b, speed, src)
    def done(s, ranges):
        interp(s.root, "CONSTANT"); vis(s.root, ranges)

# --- Josh ("siz") ---
josh = Ch("josh", "Josh.fbx")
J_RZ = face(JC, TBL)
josh.sit(SEATED, 1, 85, JC, J_RZ, 0.8)
josh.sit(SIT_TALK2, 86, 144, JC, J_RZ, 0.9, src=(1, 120))
josh.sit(SEATED, 145, 254, JC, J_RZ, 1.0)
josh.sit(SIT_TALK, 255, 345, JC, J_RZ, 1.0)
josh.sit(SIT_POINT, 346, 384, JC, J_RZ, 1.6, src=(20, 120))
josh.sit(SEATED, 385, 427, JC, J_RZ, 1.0)
JK = V(0.05, -1.08, 0)                                                 # tizza cho'kadigan joy (stul surilgan)
josh.stand(KNEEL_DOWN, 428, 456, JK, J_RZ, 1.7, src=(25, 84), once=True)
josh.stand(KNEEL, 457, 513, JK, J_RZ, 1.0)
JW = WC + V(-0.32, -2.6, 0)                                            # to'yda (Kate'ning o'ng tomonida: Telling_A_Secret o'ngga engashadi)
josh.stand(IDLE7, 514, 620, JW, 12, 1.0)
JF_ = FC + V(0.32, -0.8, 0)                                            # janozada (Kate Josh'ning o'ng tomonida)
josh.stand(SAD, 621, 666, JF_, -8, 1.0)
josh.stand(SECRET, 667, 719, JF_, -8, 1.3, src=(70, 220), once=True)
josh.stand(SAD2, 720, END, JF_, -8, 0.8)
josh.done(DINING + WEDDING + FUNERAL)
cloth_tint(josh.ms, FUNERAL)
# "step1": oldinga engashib qarshi savolga tayyorlanadi; "xato": qotib qoladi
additive(josh.arm, "j_lean", "Spine", [(255, (0, 0, 0)), (300, (10, 0, 0)), (345, (14, 0, 0)), (346, (0, 0, 0))])
additive(josh.arm, "j_xato", "Head", [(145, (0, 0, 0)), (148, (-9, 0, 0)), (170, (-9, 0, 0)), (171, (0, 0, 0))])
additive(josh.arm, "j_nod", "Head", [(100, (0, 0, 0)), (106, (8, 0, 0)), (112, (0, 0, 0)), (118, (7, 0, 0)), (124, (0, 0, 0)), (144, (0, 0, 0))])
# taklif: o'ng qo'l (uzuk qutisi bilan) kurka tomon cho'ziladi — IK
ikT = empty("j_ikT", (0, 0, 0))
ik = josh.arm.pose.bones["mixamorig:RightForeArm"].constraints.new("IK"); ik.target = ikT; ik.chain_count = 2; ik.use_tail = True
ik.influence = 0.0; ik.keyframe_insert("influence", frame=1); ik.keyframe_insert("influence", frame=462)
ik.influence = 1.0; ik.keyframe_insert("influence", frame=472); ik.keyframe_insert("influence", frame=513)
ik.influence = 0.0; ik.keyframe_insert("influence", frame=514)
JACT = josh.arm.animation_data.action                                  # influence kalitlari shu harakatda (keyin qayta tayinlanadi)

# --- Kate (xola) ---
kate = Ch("kate", "Kate.fbx")
K_RZ = face(KC_, TBL)
kate.sit(SIT_POINT, 1, 35, KC_, K_RZ, 1.4, src=(15, 110))
kate.sit(ASKQ, 36, 144, KC_, K_RZ, 1.0)
kate.sit(SEATED, 145, 170, KC_, K_RZ, 1.0)
kate.sit(SIT_DISAP, 171, 218, KC_, K_RZ, 1.3)
kate.sit(SIT_TALK, 219, 362, KC_, K_RZ, 1.0)
kate.sit(DISB3, 363, 456, KC_, K_RZ, 1.5, src=(1, 120), once=True)
kate.sit(DISB2, 457, 513, KC_, K_RZ, 1.0, src=(10, 150))
KW = WC + V(0.32, -2.6, 0)
kate.stand(HAPPY, 514, 540, KW, -12, 1.0)
kate.stand(SECRET, 541, 620, KW, -12, 1.3, src=(50, 210), once=True)
KF = FC + V(-0.32, -0.8, 0)
kate.stand(SAD2, 621, 709, KF, 8, 0.8)
kate.stand(REACT, 710, 719, KF, 8, 1.6, src=(10, 40), once=True)
kate.stand(TERR, 720, END, KF, 8, 0.7, src=(1, 90), once=True)
kate.done(DINING + WEDDING + FUNERAL)
cloth_tint(kate.ms, FUNERAL, base_tint=(0.9, 0.6, 0.75))
additive(kate.arm, "k_ear", "Head", [(700, (0, 0, 0)), (706, (-6, 0, 0)), (719, (-6, 0, 0)), (720, (0, 0, 0))])

# --- Martha (amma) va Brian (tog'a) ---
martha = Ch("martha", "Martha.fbx")
M_RZ = face(MC_, TBL)
martha.sit(SIT_POINT, 1, 35, MC_, M_RZ, 1.2, src=(20, 110))
martha.sit(SIT_DISAP, 36, 144, MC_, M_RZ, 0.9)
martha.sit(SIT_LAUGH, 145, 218, MC_, M_RZ, 1.0)
martha.sit(SIT_TALK2, 219, 362, MC_, M_RZ, 1.0)
martha.sit(DISB2, 363, 456, MC_, M_RZ, 1.3, src=(1, 150))
martha.sit(DISB3, 457, 513, MC_, M_RZ, 1.0, src=(1, 120), once=True)
martha.stand(CLAPS, 514, 620, WC + V(-4.0, 0.2, 0), face(WC + V(-4.0, 0.2, 0), WC + V(0, 2, 0)), 0.8)
martha.stand(SAD, 621, END, FC + V(1.3, 0.4, 0), -15, 0.8)
martha.done(DINING + WEDDING + FUNERAL)
cloth_tint(martha.ms, FUNERAL)
brian = Ch("brian", "Brian.fbx")
B_RZ = face(BC, TBL)
brian.sit(SIT_POINT, 1, 35, BC, B_RZ, 1.3, src=(18, 110))
brian.sit(SIT_TALK, 36, 218, BC, B_RZ, 1.0)
brian.sit(ASKQ, 219, 362, BC, B_RZ, 1.0)
brian.sit(DISB3, 363, 456, BC, B_RZ, 1.0, src=(1, 120), once=True)
brian.sit(DISB2, 457, 513, BC, B_RZ, 1.2, src=(1, 150))
brian.stand(TALK2, 514, 620, WC + V(3.6, 0.6, 0), face(WC + V(3.6, 0.6, 0), WC + V(0, 0, 0)), 1.0)
brian.stand(SAD2, 621, END, FC + V(-1.4, 0.5, 0), 12, 0.9)
brian.done(DINING + WEDDING + FUNERAL)
cloth_tint(brian.ms, FUNERAL)

# --- to'y: raqsga tushayotgan juftlik va mehmonlar ---
megan = Ch("megan", "Megan.fbx")
megan.stand(DANCE, 514, 620, WC + V(-0.5, 2.3, 0), 160, 1.0)
megan.done(WEDDING)
for m_ in megan.ms:
    if any(k in m_.name for k in ("Shirt", "Pants", "Sneakers")):
        m_.data.materials[0] = mat("dress_w", (0.95, 0.94, 0.92), 0.5, sheen=0.6)
james = Ch("james", "James.fbx")
james.stand(HAPPY, 514, 620, WC + V(0.45, 2.6, 0), 200, 1.0)
james.done(WEDDING)
joe = Ch("joe", "Joe.fbx")
joe.stand(CLAPS, 514, 620, WC + V(2.2, 0.8, 0), face(WC + V(2.2, 0.8, 0), WC + V(0, 2.4, 0)), 1.1)
joe.stand(SAD, 621, END, FC + V(0.6, 1.3, 0), -5, 0.9)
joe.done(WEDDING + FUNERAL); cloth_tint(joe.ms, FUNERAL)
jody = Ch("jody", "Jody.fbx")
jody.stand(LAUGH, 514, 620, WC + V(-2.4, 0.9, 0), face(WC + V(-2.4, 0.9, 0), WC + V(0, 2.4, 0)), 1.0)
jody.stand(SAD2, 621, END, FC + V(-0.7, 1.4, 0), 5, 0.85)
jody.done(WEDDING + FUNERAL); cloth_tint(jody.ms, FUNERAL)
david = Ch("david", "David.fbx")
david.stand(SAD, 621, END, FC + V(2.3, 1.0, 0), -20, 0.75)
david.done(FUNERAL); cloth_tint(david.ms, FUNERAL)
lewis = Ch("lewis", "Lewis.fbx")
lewis.stand(WATER, 514, 620, WC + V(4.6, 3.6, 0), face(WC + V(4.6, 3.6, 0), WC + V(3.6, 0.6, 0)), 1.0)
lewis.done(WEDDING)

# taklif IK nishoni: Josh'ning o'ng yelkasidan kurka tomon
SH = BW(josh.arm, "RightArm", 480)
ikT.location = tuple(SH + (TK + V(0, 0, 0.25) - SH).normalized() * 0.55)
# Josh qo'lidagi uzuk qutisi (ochiq) + uzuk
hbox, htop, hbot = ring_box("ringbox_hand", (0, 0, 0), 0, 1.0)
hbox.location = (0, 0, 0); bpy.context.view_layer.update()
hz2 = lid_hinge(htop, hbot, "lid_hinge2"); hz2.parent = hbox; hz2.rotation_euler = (R(-105), 0, 0)
pts2 = [hbot.matrix_world @ Vector(c) for c in hbot.bound_box]
ring2 = ring_obj("ring2", hbox, (sum(p.x for p in pts2) / 8, sum(p.y for p in pts2) / 8, max(p.z for p in pts2) + 0.006))
hand_e = empty("hand_e", (0, 0, 0))
ce = hand_e.constraints.new("CHILD_OF"); ce.target = josh.arm; ce.subtarget = "mixamorig:RightHand"
ce.use_scale_x = ce.use_scale_y = ce.use_scale_z = False; ce.inverse_matrix = Matrix.Identity(4)
hbox.parent = hand_e; hbox.location = (0.0, 0.09, 0.03); hbox.rotation_euler = (R(-90), 0, R(180))
vis(hbox, rng("turkey"))
JACT2 = josh.arm.animation_data.action
if JACT2 is None and JACT is not None:
    josh.arm.animation_data.action = JACT
    if JACT.slots: josh.arm.animation_data.action_slot = JACT.slots[0]

# ======================================================================
# 5) KAMERALAR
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
def shot(name, lens, fn, fstop=None, clip=0.02, lens_keys=None, shake=0.0, shake_frames=(), seed=1, roll=None, hand=0.0):
    """fn(f, t) -> (pos, tgt, focus) — har kadr uchun (t 0..1). hand: qo'l kamerasi tebranishi (m)."""
    a, b = S[name]; c = camera("cam_" + name, lens, fstop, clip); CAMS[name] = c
    rnd = random.Random(seed); ph = [rnd.uniform(0, 6.28) for _ in range(6)]
    for f in range(a, b + 1):
        t = (f - a) / max(1, b - a)
        pos, tgt, foc = fn(f, t)
        amp = 0.0
        for kf in shake_frames:
            if 0 <= f - kf < 9: amp = max(amp, shake * (1 - (f - kf) / 9) ** 2)
        if amp: pos = pos + V(rnd.uniform(-amp, amp), rnd.uniform(-amp, amp), rnd.uniform(-amp, amp))
        if hand:
            u = f / 24.0
            pos = pos + V(math.sin(u * 2.1 + ph[0]), math.sin(u * 1.7 + ph[1]), math.sin(u * 2.6 + ph[2])) * hand
            tgt = tgt + V(math.sin(u * 1.3 + ph[3]), math.sin(u * 1.1 + ph[4]), math.sin(u * 1.9 + ph[5])) * hand * 0.6
        look(c, f, pos, tgt, roll=(roll(t) if roll else 0.0), focus=foc)
    if lens_keys:
        for t, l in lens_keys: c.data.lens = l; c.data.keyframe_insert("lens", frame=int(a + t * (b - a)))
    return c
def eo(t, k=3.0): return 1 - (1 - t) ** k
def ei(t, k=3.0): return t ** k
def sm(t): return t * t * (3 - 2 * t)

FACE = (0, 0.07, 0.09)
JFc = lambda f: HP(josh.arm, f, FACE)
KFc = lambda f: HP(kate.arm, f, FACE)
J60 = JFc(60); K60 = KFc(60); TC = TBL + V(0, 0, TOPZ)
print("JOSH FACE", J60, "KATE FACE", K60)
# 1 hook: shiftdan Josh yuziga crash zoom (hamma uni ko'rsatib turibdi)
J20 = JFc(20)
def f_hook(f, t):
    e = eo(min(1, t * 1.25), 4)
    p0 = V(0.3, 0.9, 2.55); p1 = J20 + V(0.12, 0.62, 0.12)
    return lerp(p0, p1, e), lerp(TC + V(0, -0.2, 0), J20, eo(min(1, t * 1.5), 2)), J20
shot("hook", 20, f_hook, fstop=2.8, roll=lambda t: 12 * (1 - eo(t)), seed=1)
# 2 ask: Josh yelkasi ortidan past burchak, Kate'ga dolly-in
def f_ask(f, t):
    k = KFc(f)
    p = J60 + V(0.42 - 0.08 * t, -0.38 + 0.3 * sm(t), -0.12 + 0.04 * t)
    return p, k, k
shot("ask", 22, f_ask, fstop=2.2, hand=0.006, seed=2)
# 3 smile: Josh yuziga yaqin plan, sekin push-in
def f_smile(f, t):
    j = JFc(f)
    return j + V(0.12 - 0.05 * t, 0.85 - 0.25 * sm(t), 0.03), j, j
shot("smile", 65, f_smile, fstop=1.8, hand=0.002, seed=3)
# 4 xato: crash zoom-in + silkinish
def f_xato(f, t):
    j = JFc(f); e = eo(min(1, t * 4.5), 3)
    return j + V(0.03, lerp(1.2, 0.46, e), lerp(0.18, 0.02, e)), j + V(0, 0, -0.02), j
shot("xato", 45, f_xato, fstop=2.0, shake=0.012, shake_frames=(149,), seed=4)
# 5 never: stol atrofida tez orbit (soat millari aylanadi)
def f_never(f, t):
    a = R(-30 + 175 * sm(t))
    p = TC + V(math.sin(a) * 2.35, -math.cos(a) * 2.35, 0.75 + 0.2 * math.sin(math.pi * t))
    return p, TC + V(0, 0, 0.35), TC
shot("never", 16, f_never, fstop=5.6, seed=5)
# 6 three: tepadan (top-down) kran yuqoriga, burilish bilan — burchakni qo'lda beramiz
a6, b6 = S["three"]; c6 = camera("cam_three", 16, 6.0); CAMS["three"] = c6
for f in range(a6, b6 + 1):
    t = (f - a6) / (b6 - a6)
    c6.location = tuple(TC + V(0.0, -0.05, 0.75 + 0.33 * eo(t, 2)))
    c6.rotation_euler = (0, 0, R(70 + 40 * sm(t)))
    c6.keyframe_insert("location", frame=f); c6.keyframe_insert("rotation_euler", frame=f)
    c6.data.dof.focus_distance = 0.75 + 0.33 * eo(t, 2); c6.data.keyframe_insert("dof.focus_distance", frame=f)
# 7 step1: polga yaqin past burchak, Josh tomon sekin dolly
def f_step1(f, t):
    j = JFc(f)
    p = V(1.0 - 0.45 * sm(t), 0.05 - 0.25 * sm(t), 0.88 + 0.05 * t)
    return p, j + V(0, 0, -0.05), j
shot("step1", 18, f_step1, fstop=2.8, hand=0.004, seed=7)
# 8 weight: Josh'ga tez push-in (barmog'ini ko'taradi)
def f_weight(f, t):
    j = JFc(f)
    return j + V(-0.25 + 0.05 * t, lerp(1.25, 0.75, eo(t)), 0.05), j + V(0, 0, 0.05), j
shot("weight", 32, f_weight, fstop=2.4, seed=8)
# 9 shock: Kate yuziga crash zoom
def f_shock(f, t):
    k = KFc(f); e = eo(min(1, t * 4.0), 3)
    return k + V(0.06, -lerp(1.3, 0.42, e), lerp(0.15, 0.0, e)), k, k
shot("shock", 40, f_shock, fstop=2.0, shake=0.01, shake_frames=(364, FORK_DROP + 4), seed=9)
# 10 ring: makro — uzuk qutisi ochiladi
bpy.context.view_layer.update()
RBC = rbox.matrix_world.translation + V(0, 0, 0.035)
def f_ring(f, t):
    a = R(30 + 40 * sm(t))
    d = 0.3 - 0.07 * sm(t)
    return RBC + V(math.cos(a) * d, math.sin(a) * d, 0.09 - 0.02 * t), RBC + V(0, 0, 0.005), RBC
shot("ring", 50, f_ring, fstop=4.0, clip=0.005, seed=10)
# 11 kneel: yon tomondan past burchak, kamera pastga tushadi
def f_kneel(f, t):
    j = JFc(f)
    return JK + V(1.25 - 0.1 * t, 0.5 - 0.05 * t, 1.2 - 0.45 * sm(t)), j + V(0, 0, -0.2), j
shot("kneel", 24, f_kneel, fstop=2.8, hand=0.004, seed=11)
# 12 turkey: kurka ortidan Josh'ga, keyin orbit
def f_turkey(f, t):
    j = JFc(f); a = R(-38 + 70 * sm(t))
    base = TK + V(0, 0, 0.18)
    p = base + V(math.sin(a) * 0.55, 0.45 * math.cos(a) * 0.9 + 0.12, 0.22 + 0.1 * t)
    return p, lerp(j, base, 0.25), j
shot("turkey", 24, f_turkey, fstop=3.2, hand=0.003, seed=12)
# 13 wedding: qandil ostidan kran pastga, Kate va Josh'ga
KWF = lambda f: HP(kate.arm, f, FACE); JWF = lambda f: HP(josh.arm, f, FACE)
def f_wedding(f, t):
    mid = (KWF(f) + JWF(f)) / 2
    e = eo(t, 2.2)
    p = WC + V(lerp(-1.4, -0.35, e), lerp(-6.4, -3.75, e), lerp(3.4, 1.55, e))
    return p, mid + V(0, 0, -0.1), mid
shot("wedding", 24, f_wedding, fstop=2.0, seed=13)
# 14 navbat1: Kate yuziga yaqin plan (tirjayib pichirlaydi), Josh xira
def f_navbat1(f, t):
    k = KWF(f)
    return k + V(-0.12 + 0.04 * t, -0.8 + 0.14 * sm(t), 0.04), k + V(-0.04, 0, 0), k
shot("navbat1", 60, f_navbat1, fstop=1.8, hand=0.002, seed=14)
# 15 funeral: gulchambar ortidan baland kran pastga, Josh Kate'ni turtadi
KFF = lambda f: HP(kate.arm, f, FACE); JFF = lambda f: HP(josh.arm, f, FACE)
def f_funeral(f, t):
    mid = (KFF(f) + JFF(f)) / 2
    e = eo(t, 2.0)
    p = FC + V(lerp(-1.6, -0.55, e), lerp(-5.8, -3.0, e), lerp(4.6, 1.5, e))
    return p, mid + V(0, 0, -0.15 * (1 - e)), mid
shot("funeral", 22, f_funeral, fstop=2.8, seed=15)
# 16 navbat2: ekstremal yaqin plan — Josh og'zi Kate qulog'i yonida
def f_navbat2(f, t):
    k = KFF(f); j = JFF(f); mid = lerp(k, j, 0.5)
    return mid + V(0.04, -0.78 + 0.1 * sm(t), 0.03), mid, mid
shot("navbat2", 28, f_navbat2, fstop=2.8, hand=0.0015, seed=16)
# 17 end: Kate qotib qolgan yuziga sekin push-in, "Chunki..." da momaqaldiroq
def f_end(f, t):
    k = KFF(f)
    return k + V(0.45, -lerp(1.5, 0.6, sm(t)), 0.0), k, k
shot("end", 50, f_end, fstop=2.0, shake=0.008, shake_frames=(THUNDER,), seed=17)
for f, n in SHOTS:
    m = sc.timeline_markers.new(n, frame=f); m.camera = CAMS[n]
sc.camera = CAMS["hook"]

# ======================================================================
# 6) YORUG'LIK
# ======================================================================
w = bpy.data.worlds.new("world"); sc.world = w; w.use_nodes = True
WN = w.node_tree.nodes; WL = w.node_tree.links
bg = WN["Background"]
env = WN.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(PH + "kloofendal_overcast_puresky.hdr")
WL.new(env.outputs[0], bg.inputs["Color"])
for f, n in SHOTS:
    st_ = 0.03 if n in [x for x, _ in []] else 0.0
    if S[n] in FUNERAL: st_ = 0.9
    elif S[n] in WEDDING: st_ = 0.02
    else: st_ = 0.03
    bg.inputs["Strength"].default_value = st_; bg.inputs["Strength"].keyframe_insert("default_value", frame=f)
interp(w.node_tree, "CONSTANT")
# --- ovqat xonasi: qandil (iliq), deraza (sovuq), yuz uchun key/rim ---
point("chand_l", (0, 0, RH - 0.65), 0.25, (1.0, 0.72, 0.42), lights_for(DINING, 380))
area("d_fill", (-2.2, -2.4, 2.4), 2.5, (1.0, 0.85, 0.7), lights_for(DINING, 260), target=empty("dfT", (0, 0, 0.8)))
area("d_win", (-1.9, RD / 2 - 0.3, 1.7), 1.4, (0.45, 0.6, 1.0), lights_for(DINING, 90), target=empty("dwT", (0, 0, 0.9)))
jT = empty("jT", tuple(J60)); kT = empty("kT", tuple(K60))
area("j_key", tuple(J60 + V(0.9, 0.9, 0.6)), 0.8, (1.0, 0.85, 0.7), lights_for(rng("smile", "xato", "weight", "step1", "hook"), 45), target=jT)
area("j_rim", tuple(J60 + V(-0.8, -0.8, 0.6)), 0.6, (1.0, 0.6, 0.32), lights_for(DINING, 30), target=jT)
area("k_key", tuple(K60 + V(-0.6, -1.0, 0.5)), 0.8, (1.0, 0.85, 0.72), lights_for(rng("ask", "shock", "turkey"), 45), target=kT)
area("k_rim", tuple(K60 + V(0.7, 0.9, 0.6)), 0.6, (1.0, 0.62, 0.35), lights_for(rng("ask", "shock"), 28), target=kT)
spot("turkey_spot", tuple(TK + V(0.3, -0.4, 1.6)), empty("tkT", tuple(TK)), (1.0, 0.8, 0.55), lights_for(rng("turkey", "three", "kneel", "never"), 120), angle=35)
rbT = empty("rbT", tuple(RBC))
area("ring_key", tuple(RBC + V(-0.25, -0.3, 0.35)), 0.25, (1.0, 0.92, 0.8), lights_for(rng("ring"), 6), target=rbT)
area("ring_rim", tuple(RBC + V(0.3, 0.25, 0.25)), 0.2, (1.0, 0.7, 0.4), lights_for(rng("ring"), 4), target=rbT)
gl = point("ring_glint", tuple(RBC + V(0, 0, 0.03)), 0.005, (1.0, 0.95, 0.85), [(1, 0), (LID_OPEN + 8, 0), (LID_OPEN + 10, 3), (LID_OPEN + 16, 0.3), (S["ring"][1] + 1, 0)])
interp(gl.data, "LINEAR")
# --- to'yxona: iliq qandillar, binafsha/pushti devor yoritgichlari ---
for x, y in ((-3.5, -2.5), (3.5, -2.5), (0, 1.5), (-3.5, 4.5), (3.5, 4.5)):
    point(f"wch{x}{y}", tuple(WC + V(x, y, HH - 0.9)), 0.3, (1.0, 0.72, 0.42), lights_for(WEDDING, 450))
for i, x in enumerate((-7.0, -3.5, 0, 3.5, 7.0)):
    spot(f"uplight{i}", tuple(WC + V(x, HD / 2 - 0.4, 0.2)), empty("upT", tuple(WC + V(x, HD / 2, 3.5))),
         (0.75, 0.25, 1.0) if i % 2 else (1.0, 0.3, 0.55), lights_for(WEDDING, 500), angle=40)
mwT = empty("mwT", tuple(WC + V(0, -2.6, 1.5)))
area("w_key", tuple(WC + V(-1.5, -4.6, 2.4)), 1.5, (1.0, 0.85, 0.7), lights_for(WEDDING, 170), target=mwT)
area("w_rim", tuple(WC + V(1.8, -0.8, 2.6)), 1.2, (1.0, 0.55, 0.35), lights_for(WEDDING, 160), target=mwT)
# --- janoza: bulutli HDRI + yumshoq sovuq key; momaqaldiroq chaqnashi ---
mfT = empty("mfT", tuple(FC + V(0, -0.8, 1.5)))
area("f_key", tuple(FC + V(-1.2, -3.0, 3.0)), 3.0, (0.75, 0.82, 1.0), lights_for(FUNERAL, 120), target=mfT)
th = area("thunder", tuple(FC + V(2.0, -6.0, 8.0)), 6.0, (0.8, 0.85, 1.0),
          [(1, 0), (THUNDER, 0), (THUNDER + 1, 4000), (THUNDER + 2, 600), (THUNDER + 3, 2500), (THUNDER + 5, 0)], target=mfT)

# ======================================================================
# 7) RENDER
# ======================================================================
hide_all(din, DINING)
hide_all(wed, WEDDING)
hide_all(fun, FUNERAL)
vis(rbox, rng("ring") + rng("hook", "ask", "smile", "xato", "never", "three", "step1", "weight", "shock"))
ev = os.environ.get("EVENTS")
if ev:
    json.dump({"shots": SHOTS, "end": END, "lid": LID_OPEN, "fork": FORK_DROP, "thunder": THUNDER}, open(ev, "w"))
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
if os.environ.get("DEBUG"):
    for f in map(int, os.environ["DEBUG"].split(",")):
        sc.frame_set(f); cam = sc.camera
        print("DBG", f, cam.name, tuple(round(x, 3) for x in cam.matrix_world.translation))
        for ch in (josh, kate):
            print("   ", ch.name, "hips", tuple(round(x, 3) for x in BW(ch.arm, "Hips", f)), "head", tuple(round(x, 3) for x in BW(ch.arm, "Head", f)),
                  "Rhand", tuple(round(x, 3) for x in BW(ch.arm, "RightHand", f)))
if "--render" in sys.argv:
    fs = os.environ.get("FRAMES")
    if fs:
        for f in map(int, fs.split(",")):
            sc.frame_set(f); r.filepath = f"{OUT}test_{f:04d}.png"; r.use_overwrite = True; bpy.ops.render.render(write_still=True)
    else:
        a, b = map(int, os.environ.get("RANGE", f"1,{END}").split(","))
        sc.frame_start, sc.frame_end = a, b
        bpy.ops.render.render(animation=True)
