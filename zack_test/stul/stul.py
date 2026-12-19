# Stul ovozi — Zack D. Films uslubida 36.58 s video (878 kadr, 24 fps, 9:16) + logo kartasi (montaj.sh).
# Ovoz: foydalanuvchining o'zbekcha ovozi (Whisper bilan matnga o'girilgan, STORYBOARD.md).
# Asos: zack_test/qarsak/qarsak.py (yordamchilar, kameralar, zarb to'lqini) + mixchar.py.
# Assetlar: zack_test/tools/get_stul.sh
# Render: OUT=/tmp/claude-0/frames/ SAMPLES=8 PCT=40 /tmp/claude-0/bvenv/bin/python -I zack_test/stul/stul.py --render
# Sinov:  FRAMES=20,80,300,450,700 PCT=35 OUT=/tmp/claude-0/test/ ... --render
# Voqealar (tovush uchun): EVENTS=/tmp/claude-0/stul_events.json
#
# Joy: bitta ofis majlislar xonasi. Stol markazi (0,0), uzun o'qi X. Derazalar +Y devorda (y=3.0), eshik -Y devorda (x=3.8).
# Navbat (qator) x=3.8 bo'ylab: Megan stuli QM=(3.8, 2.1) -Y ga qaraydi, navbatdagilar +Y ga qaraydi.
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
END = 878
sc.frame_start, sc.frame_end = 1, END

# ---------------- kadrlar (ovoz so'zlariga bog'langan, STORYBOARD.md) ----------------
SHOTS = [(1, "hook"), (54, "copy"), (109, "xato"), (140, "room"), (224, "raise"), (291, "face"), (349, "compare"),
         (375, "line"), (428, "turn"), (500, "listen"), (534, "third"), (579, "eyes"), (615, "point"), (662, "mana"),
         (704, "guards"), (757, "sit"), (788, "calm"), (815, "lock"), (841, "whisper")]
S = {}
for i, (f, n) in enumerate(SHOTS):
    S[n] = (f, (SHOTS[i + 1][0] - 1) if i + 1 < len(SHOTS) else END)
def rng(*names): return [S[n] for n in names]
TABLE_SH = rng("hook", "copy", "xato", "room", "raise", "face", "compare")
QUEUE_SH = rng("line", "turn", "listen", "third", "eyes", "point", "mana", "guards", "sit", "calm", "lock", "whisper")
MANA = 671                                       # "Mana o'sha!" 27.62 s (+ ishora cho'qqisi)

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


def import_ph(aid, loc, rot_z=0.0, scale=1.0):
    return import_gltf(os.path.join(PH, aid, aid + ".gltf"), loc, rot_z, scale)

# ======================================================================
# 1) XONA (ofis majlislar xonasi)
# ======================================================================
X0, X1, Y0, Y1, ZC = -4.5, 5.2, -3.3, 3.0, 2.9
CX, CY = (X0 + X1) / 2, (Y0 + Y1) / 2
floor_m = pbr("floor", "laminate_floor_02", 0.6, tint=(0.85, 0.8, 0.75))
wall_m = pbr("wall", "painted_plaster_wall", 0.5, tint=(0.93, 0.9, 0.85))
wall_acc = pbr("wall_acc", "painted_plaster_wall", 0.5, tint=(0.16, 0.22, 0.3))   # -X devor: to'q ko'k aksent
ceil_m = mat("ceil", (0.9, 0.9, 0.88), 0.8)
alu = mat("alu", (0.08, 0.085, 0.09), 0.35, metal=0.8)
box("floor", (X1 - X0 + 2, Y1 - Y0 + 2, 0.1), (CX, CY, -0.05), floor_m)
box("ceil", (X1 - X0 + 2, Y1 - Y0 + 2, 0.1), (CX, CY, ZC + 0.05), ceil_m)
box("wallW", (0.2, Y1 - Y0 + 0.4, ZC), (X0 - 0.1, CY, ZC / 2), wall_acc)
box("wallE", (0.2, Y1 - Y0 + 0.4, ZC), (X1 + 0.1, CY, ZC / 2), wall_m)
# +Y devor: katta derazalar (ochiq, tashqarida HDRI osmon)
WS0, WS1 = 0.8, 2.55
box("winLow", (X1 - X0, 0.2, WS0), (CX, Y1 + 0.1, WS0 / 2), wall_m)
box("winHigh", (X1 - X0, 0.2, ZC - WS1), (CX, Y1 + 0.1, (WS1 + ZC) / 2), wall_m)
box("sill", (X1 - X0, 0.28, 0.04), (CX, Y1 + 0.02, WS0 + 0.02), mat("sill_m", (0.85, 0.85, 0.83), 0.4))
for x in [X0 + 0.04 + (X1 - X0 - 0.08) * i / 6 for i in range(7)]:
    box("mull", (0.07, 0.14, WS1 - WS0), (x, Y1 + 0.05, (WS0 + WS1) / 2), alu)
box("winRail", (X1 - X0, 0.12, 0.05), (CX, Y1 + 0.05, WS0 + 0.06), alu)
box("winRail2", (X1 - X0, 0.12, 0.05), (CX, Y1 + 0.05, WS1 - 0.03), alu)
# -Y devor: eshik teshigi x=3.8
DX, DW, DH = 3.8, 0.88, 2.07
box("wallS_a", (DX - DW / 2 - X0, 0.2, ZC), ((X0 + DX - DW / 2) / 2, Y0 - 0.1, ZC / 2), wall_m)
box("wallS_b", (X1 - DX - DW / 2, 0.2, ZC), ((DX + DW / 2 + X1) / 2, Y0 - 0.1, ZC / 2), wall_m)
box("wallS_c", (DW, 0.2, ZC - DH), (DX, Y0 - 0.1, (DH + ZC) / 2), wall_m)
door = import_gltf(BK + "68fdd19e_u.glb", (DX, Y0 - 0.06, 0), 0, 1.0)
box("corridor", (3, 0.1, 3), (DX, Y0 - 1.6, 1.5), mat("corr", (0.25, 0.24, 0.22), 0.8))
# qulf (ichki tomondagi buraladigan "thumbturn"): joyi Megan qo'liga qarab keyin aniqlanadi
lock_root = empty("lock_root", (DX - 0.3, Y0 + 0.0, 1.0))
lock_plate = box("lock_plate", (0.05, 0.012, 0.09), (0, 0.006, 0), mat("brass", (0.75, 0.6, 0.3), 0.25, metal=1.0), parent=lock_root, bevel=0.004)
lock_turn = empty("lock_turn", (0, 0.016, 0.0), lock_root)
box("lock_knob", (0.012, 0.02, 0.045), (0, 0.006, 0), mat("brass2", (0.8, 0.65, 0.35), 0.2, metal=1.0), parent=lock_turn, bevel=0.004)
# shift chiroq panellari
panel_m = mat("ceil_panel", (1, 1, 1), emit=6.0)
for x in (-2.4, 0.0, 2.4, 4.2):
    for y in (-1.6, 0.0, 1.6):
        plane("cpanel", (1.1, 0.55), (x, y, ZC - 0.005), panel_m, rot=(180, 0, 0))
# devor: televizor (grafik) va rasm, gullar
tv_m = mat("tv_frame", (0.01, 0.01, 0.012), 0.3)
box("tv", (0.06, 2.0, 1.15), (X0 + 0.03, 0.0, 1.55), tv_m, bevel=0.01)
scr = bpy.data.materials.new("tv_scr"); scr.use_nodes = True
N = scr.node_tree.nodes; L = scr.node_tree.links; N.remove(N["Principled BSDF"])
tcs = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(tcs.outputs["Generated"], sep.inputs[0])
wv = N.new("ShaderNodeTexWave"); wv.wave_type = "BANDS"; wv.bands_direction = "X"; wv.inputs["Scale"].default_value = 6; wv.inputs["Distortion"].default_value = 0
L.new(tcs.outputs["Generated"], wv.inputs["Vector"])
bars = N.new("ShaderNodeMath"); bars.operation = "GREATER_THAN"; bars.inputs[1].default_value = 0.45; L.new(wv.outputs["Fac"], bars.inputs[0])
nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.0; L.new(sep.outputs[0], nz.inputs["Vector"])
hgt = N.new("ShaderNodeMath"); hgt.operation = "LESS_THAN"; L.new(sep.outputs[1], hgt.inputs[0]); L.new(nz.outputs["Fac"], hgt.inputs[1])
mm = N.new("ShaderNodeMath"); mm.operation = "MULTIPLY"; L.new(bars.outputs[0], mm.inputs[0]); L.new(hgt.outputs[0], mm.inputs[1])
mixc = N.new("ShaderNodeMix"); mixc.data_type = "RGBA"; L.new(mm.outputs[0], mixc.inputs[0])
mixc.inputs[6].default_value = (0.02, 0.05, 0.12, 1); mixc.inputs[7].default_value = (0.2, 0.75, 1.0, 1)
em = N.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 2.5; L.new(mixc.outputs[2], em.inputs["Color"])
L.new(em.outputs[0], N["Material Output"].inputs["Surface"])
plane("tv_screen", (1.9, 1.05), (X0 + 0.065, 0.0, 1.55), scr, rot=(90, 0, -90))
try:
    import_ph("fancy_picture_frame_01", (X1 - 0.02, -1.0, 1.5), -90, 1.6)
    import_ph("fancy_picture_frame_01", (X1 - 0.02, 1.2, 1.5), -90, 1.6)
except Exception as e: print("frame fail", e)
for p in ((X0 + 0.4, Y1 - 0.4), (X0 + 0.4, Y0 + 0.4), (X1 - 0.4, Y1 - 0.35)):
    import_ph("potted_plant_01", (p[0], p[1], 0), random.uniform(0, 360), 1.7)
# stol va stullar
table = import_gltf(BK + "158471b4_u.glb", (0, 0, 0), 0, 1.0)
CHAIR_GLB = BK + "5d54f3aa_u.glb"
def chair(loc, rz):
    return import_gltf(CHAIR_GLB, loc, rz, 1.0)
SEATS = {}                                       # nom -> (stul joyi, burilish)
for x, nm in ((-1.2, "lewis"), (-0.4, "jody"), (0.4, "megan"), (1.2, "kate")):
    SEATS[nm] = (V(x, 1.15, 0), 0.0)
for x, nm in ((-1.2, "david"), (-0.4, "brian"), (0.4, "joe"), (1.2, "empty")):
    SEATS[nm] = (V(x, -1.15, 0), 180.0)
SEATS["megan"] = (V(0.4, 1.55, 0), 0.0)         # stuli orqaga tortilgan (o'tirish harakati 0.46 m orqaga yuradi)
CHAIRS = {nm: chair(tuple(p), rz) for nm, (p, rz) in SEATS.items()}
QM = V(3.8, 2.1, 0)                              # navbat oldidagi Megan stuli
meg_ch = CHAIRS["megan"]
key(meg_ch, 1, loc=tuple(SEATS["megan"][0])); key(meg_ch, S["line"][0], loc=tuple(QM))
interp(meg_ch, "CONSTANT")
br_ch = CHAIRS["brian"]
BR_PUSH = V(-0.4, -1.75, 0)
key(br_ch, 1, loc=tuple(SEATS["brian"][0])); key(br_ch, S["face"][0], loc=tuple(BR_PUSH)); key(br_ch, S["line"][0], loc=tuple(SEATS["brian"][0]))
interp(br_ch, "CONSTANT")
# laptoplar va qog'ozlar
paper_m = mat("paper", (0.92, 0.92, 0.9), 0.6)
for nm, (p, rz) in SEATS.items():
    if nm in ("megan", "empty"): continue
    s_ = -1 if rz == 0 else 1
    if nm in ("kate", "brian", "david"):
        import_gltf(BK + "e68dc9f3_u.glb", (p.x - 0.1, 0.5 if rz == 0 else -0.5, 0.75), rz + 180, 1.0)
    plane("paper_" + nm, (0.21, 0.297), (p.x + 0.18, 0.45 if rz == 0 else -0.45, 0.752), paper_m, rot=(0, 0, random.uniform(-15, 15)))
mug_m = mat("mug", (0.85, 0.2, 0.1), 0.3, coat=0.5)
for x, y in ((-0.9, 0.35), (0.9, -0.4), (-0.1, -0.3)):
    cyl("mug", 0.04, 0.1, (x, y, 0.8), mug_m)
# hook: Megan oldidagi qog'ozlar uchib ketadi
PAPERS = []
for i in range(6):
    pp = plane(f"fly{i}", (0.21, 0.297), (0, 0, 0), paper_m)
    PAPERS.append((pp, V(0.15 + 0.13 * i - 0.2, 0.45 + 0.05 * (i % 3), 0.752 + 0.002 * i), random.uniform(-25, 25)))

# ======================================================================
# 2) QAHRAMONLAR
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
def strip_once(arm, act, start, end, speed, src):
    """bir marta o'ynaydi; end gacha oxirgi pozani ushlab turadi"""
    s = mc.add_strip(arm, act, start, speed=speed, blend=0, hold=False, src=src)
    s.blend_in = s.blend_out = 0; s.use_auto_blend = False
    e1 = int(start + (src[1] - src[0]) * s.scale) + 1
    if e1 < end:
        h = mc.add_strip(arm, act, e1, speed=1.0, blend=0, hold=False, src=(src[1] - 1, src[1]))
        h.blend_in = h.blend_out = 0; h.use_auto_blend = False
        h.repeat = max(1.0, (end - e1 + 1) / h.scale)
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
def place(root, f, loc, rz=0.0):
    key(root, f, loc=tuple(loc), rot=(0, 0, rz))
def face(a, b):
    """a -> b yo'nalishiga qaratish uchun root z burilishi (gradus); qahramon rot 0 da -Y ga qaraydi."""
    d = Vector(b) - Vector(a); return math.degrees(math.atan2(d.x, -d.y))
def wrap(a): return (a + 180) % 360 - 180
def additive(arm, name, bone, keys):
    """keys: [(f, (rx, ry, rz) gradus)] — bone ga qo'shimcha burilish (quaternion, NLA COMBINE)."""
    ad = arm.animation_data; act = bpy.data.actions.new(name)
    prev = ad.action; prev_slot = ad.action_slot if prev else None
    ad.action = act
    pb = arm.pose.bones["mixamorig:" + bone]; pb.rotation_mode = "QUATERNION"
    for f, e in keys:
        pb.rotation_quaternion = Euler([R(a) for a in e]).to_quaternion(); pb.keyframe_insert("rotation_quaternion", frame=f)
    ad.action = prev
    if prev and prev_slot: ad.action_slot = prev_slot
    tr = ad.nla_tracks.new(); tr.name = name; st = tr.strips.new(name, int(keys[0][0]), act)
    if hasattr(st, "action_slot") and act.slots: st.action_slot = act.slots[0]
    st.blend_type = "COMBINE"; st.extrapolation = "NOTHING"
    return st
UPPER = ("Shoulder", "Arm", "ForeArm", "Hand")
def upper_only(act, name):
    a2 = act.copy(); a2.name = name
    for fc in list(mc._fcurves(a2)):
        bn = fc.data_path.split('"')[1] if '"' in fc.data_path else ""
        if not any(k in bn for k in UPPER): mc._channelbag_remove(a2, fc)
    return a2
def seat_root(chair_loc, rz, hips_rel=V(0, -0.03, 0)):
    """o'tirgan qahramon root'i: Hips stul o'rindig'i markaziga (stul mahalliy y -0.09) tushsin"""
    Rz = Matrix.Rotation(R(rz), 3, "Z")
    return chair_loc + Rz @ (V(0, -0.09, 0) - V(hips_rel.x, hips_rel.y, 0))
def bend(arm, name, f0, f1, amt=1.0, ramp=8):
    """oldinga engashish (yel chiqarish pozasi): umurtqa X bo'yicha"""
    for bn, a in (("Spine", 38), ("Spine1", 22), ("Spine2", 14), ("Neck", -18)):
        additive(arm, f"{name}_{bn}_{f0}", bn, [(f0, (0, 0, 0)), (f0 + ramp, (a * amt, 0, 0)), (f1, (a * amt, 0, 0)), (f1 + 1, (0, 0, 0))])

IP = dict(inplace=False)
STS = A_("Stand_To_Sit.fbx", **IP); SUP = A_("Stand_Up.fbx", **IP)
SIT5 = A_("Sitting_Idle_5.fbx", **IP); SIT4 = A_("Sitting_Idle_4.fbx", **IP); SIT3 = A_("Sitting_3.fbx", **IP)
SEATED = A_("Seated_Idle.fbx", **IP); SCARED = A_("Scared.fbx", **IP); DICE = A_("Dice_Idle.fbx", **IP)
REACT = A_("Reacting.fbx"); RAISE = A_("Hand_Raising.fbx"); POINT = A_("Angry_Point.fbx")
IDLE = A_("Standing_Idle.fbx"); BORED = A_("Bored.fbx"); LOOK = A_("Look_Around.fbx")
WALK = A_("Walking.fbx"); PUSH = A_("Button_Pushing.fbx")
RAISE_UP = upper_only(RAISE, "Hand_Raising_upper")
c0, c1 = S["hook"]

# --- Megan ("siz") ---
mroot, megan, mms = load("megan", "Megan.fbx")
MCH, _ = SEATS["megan"]
# 1 hook: o'tiradi (Stand_To_Sit: Hips 0.46 m orqaga, 0.99 -> 0.56)
STS_SPEED = 1.3
strip_once(megan, STS, 1, S["hook"][1], STS_SPEED, (1, 68))
place(mroot, 1, seat_root(MCH, 0, V(0, 0.46, 0)))
# o'rindiqqa tegish kadri (Hips pastga tushib to'xtaydi)
CONTACT = None
prev = None
for f in range(10, 50):
    z = W(megan, "Hips", f).z
    if z < 0.585: CONTACT = f; break
CONTACT = CONTACT or 30
print("CONTACT", CONTACT)
strip(megan, SIT5, S["copy"][0], S["xato"][1], 1.0)
M_SEAT = seat_root(MCH, 0)
place(mroot, S["copy"][0], M_SEAT)
# copy: o'rindiqda sakrab ovozni qaytarishga urinadi (root z sakrashlari)
cp0, cp1 = S["copy"]
BOUNCES = []
for f in range(cp0, cp1 + 1):
    t = (f - cp0) / 24.0
    ph = (t * 2.6) % 1.0
    z = 0.07 * math.sin(math.pi * ph) if 0.15 < t < 2.0 else 0.0
    key(mroot, f, loc=(M_SEAT.x, M_SEAT.y, z), rot=(0, 0, 0))
    if 0.15 < t < 2.0 and ph < 2.6 / 24: BOUNCES.append(f)
place(mroot, cp1 + 1, M_SEAT)
additive(megan, "meg_copy", "Spine", [(cp0, (0, 0, 0)), (cp0 + 8, (8, 0, 6)), (cp0 + 20, (8, 0, -6)), (cp0 + 32, (10, 0, 6)), (cp1, (6, 0, 0)), (cp1 + 1, (0, 0, 0))])
x0, x1 = S["xato"]
additive(megan, "meg_xato", "Head", [(x0, (0, 0, 0)), (x0 + 3, (-9, 0, 0)), (x1, (-9, 0, 0)), (x1 + 1, (0, 0, 0))])
strip(megan, SIT4, S["room"][0], S["raise"][1], 0.8)
place(mroot, S["room"][0], M_SEAT)
# face / compare: Brian'ning oldida turib, orqasini qilib engashadi (+Y ga qaraydi)
M_FACE = V(-0.4, -1.22, 0)
strip(megan, IDLE, S["face"][0], S["compare"][1], 0.5)
place(mroot, S["face"][0], M_FACE, 180)
f0_, f1_ = S["face"]
FACE_BEND = f0_ + 10
bend(megan, "meg_bend", FACE_BEND - 8, f1_ - 4, 1.0)
cm0, cm1 = S["compare"]
additive(megan, "meg_cmp", "Head", [(cm0, (0, 0, 0)), (cm0 + 6, (6, 0, 14)), (cm1, (10, 0, 16)), (cm1 + 1, (0, 0, 0))])
# navbat sahnalari: QM stulida
M_Q = seat_root(QM, 0)
strip(megan, SIT5, S["line"][0], S["eyes"][1], 1.0)
place(mroot, S["line"][0], M_Q)
t0, t1 = S["turn"]
TURN_PUFF = t0 + 22
additive(megan, "meg_turn_hd", "Head", [(TURN_PUFF + 6, (0, 0, 0)), (TURN_PUFF + 10, (-20, 0, 8)), (t1, (-14, 0, 5)), (t1 + 1, (0, 0, 0))])
additive(megan, "meg_turn_sp", "Spine2", [(TURN_PUFF + 6, (0, 0, 0)), (TURN_PUFF + 11, (-10, 0, 0)), (t1, (-8, 0, 0)), (t1 + 1, (0, 0, 0))])
l0, l1 = S["listen"]
additive(megan, "meg_listen", "Head", [(l0, (4, -18, -6)), (l1, (6, -24, -8)), (l1 + 1, (0, 0, 0))])
e0, e1 = S["eyes"]
additive(megan, "meg_eyes", "Head", [(e0, (0, 0, 0)), (e0 + 3, (-12, 0, 0)), (e0 + 8, (-8, 0, 0)), (e1, (-8, 0, 0)), (e1 + 1, (0, 0, 0))])
additive(megan, "meg_eyes2", "Spine2", [(e0, (0, 0, 0)), (e0 + 3, (-8, 0, 0)), (e1, (-6, 0, 0)), (e1 + 1, (0, 0, 0))])
# point: o'rnidan turadi (Stand_Up: Hips 0.76 -> 0.98, 0.41 m oldinga). Stul pastroq: root z -0.18 -> 0
p0, p1 = S["point"]
SUP_SRC = (22, 82); SUP_SPEED = 1.0
strip_once(megan, SUP, p0, p1, SUP_SPEED, SUP_SRC)
M_UP0 = seat_root(QM, 0, V(0, -0.02, 0))
for f in range(p0, p1 + 1):
    a_ = SUP_SRC[0] + (f - p0) * SUP_SPEED * 30 / 24
    u = min(1, max(0, (a_ - 36) / 37))
    key(mroot, f, loc=(M_UP0.x, M_UP0.y, -0.18 * (1 - ease(u))), rot=(0, 0, 0))
M_STAND = M_UP0 + V(0, -0.43, 0)
# mana: ishora (Angry_Point cho'qqisi ~18-kadr)
m0, m1 = S["mana"]
strip(megan, POINT, m0, m1, 1.0, src=(6, 74))
place(mroot, m0, M_STAND)
strip(megan, IDLE, S["guards"][0], S["guards"][1], 0.6)
place(mroot, S["guards"][0], M_STAND, 0)
# sit: qayta o'tiradi
s0, s1 = S["sit"]
strip_once(megan, STS, s0, s1, 1.45, (10, 68))
place(mroot, s0, seat_root(QM, 0, V(0, 0.46, 0)))
strip(megan, SIT4, S["calm"][0], S["calm"][1], 0.7)
place(mroot, S["calm"][0], M_Q)
# lock: eshik oldida qulfni buraydi
k0, k1 = S["lock"]
PUSH_SPEED = 2.6
strip_once(megan, PUSH, k0, k1, PUSH_SPEED, (1, 60))
M_LOCK = V(DX - 0.3, Y0 + 0.55, 0)
place(mroot, k0, M_LOCK, 0)
# qo'l eng oldinga chiqqan kadr -> qulf o'sha joyda
best = None
for f in range(k0, k1 + 1):
    h = W(megan, "RightHand", f)
    if best is None or h.y < best[1].y: best = (f, h)
LOCK_F, HAND_L = best
# qo'l kaft uchi eshik yuzasiga tegsin: root'ni y bo'yicha sur
dy = HAND_L.y - (Y0 + 0.15)
M_LOCK = M_LOCK - V(0, dy, 0)
place(mroot, k0, M_LOCK, 0)
HAND_L = W(megan, "RightHand", LOCK_F)
lock_root.location = (HAND_L.x, Y0 + 0.045, HAND_L.z)
print("LOCK", LOCK_F, HAND_L)
for f, a in ((1, 0), (LOCK_F - 2, 0), (LOCK_F + 3, 90)):
    lock_turn.rotation_euler = (0, R(a), 0); lock_turn.keyframe_insert("rotation_euler", frame=f)
# whisper: eshik oldida xonaga (+Y) qarab engashib pichirlaydi
w0, w1 = S["whisper"]
strip(megan, IDLE, w0, w1, 0.35)
M_WH = V(DX - 0.15, Y0 + 0.75, 0)
place(mroot, w0, M_WH, 180)
additive(megan, "meg_wh", "Spine1", [(w0, (4, 0, 0)), (w1, (12, 0, 0))])
additive(megan, "meg_wh2", "Head", [(w0, (6, 8, -6)), (w1, (10, 10, -8))])
interp(mroot, "CONSTANT")
for fc in fcurves(mroot):
    for k in fc.keyframe_points:
        if cp0 <= k.co.x < cp1 or p0 <= k.co.x < p1: k.interpolation = "LINEAR"

# --- hamkasblar ---
CREW = [("kate", "Kate.fbx"), ("brian", "Brian.fbx"), ("joe", "Joe.fbx"), ("jody", "Jody.fbx"), ("david", "David.fbx"), ("lewis", "Lewis.fbx")]
P = {}
for nm, fl in CREW:
    rt, ar, ms_ = load(nm, fl); P[nm] = (rt, ar)
MFACE_T = HP(megan, 60, (0, 0.08, 0.1))                 # Megan yuzi (stolda o'tirgan)
def look_head(arm, rz, at_pos, target, f_on, f_off, ramp=8, frac=1.0):
    d = target - (at_pos + V(0, 0, 1.15))
    yaw = wrap(math.degrees(math.atan2(d.x, -d.y)) - rz) * frac
    yaw = max(-120, min(120, yaw))
    pitch = -math.degrees(math.atan2(d.z, math.hypot(d.x, d.y)))
    for bn, k, kp in (("Spine2", 0.3, 0.0), ("Neck", 0.35, 0.15), ("Head", 0.35, 0.2)):
        additive(arm, f"{arm.name}_{bn}_{f_on}", bn, [(f_on, (0, 0, 0)), (f_on + ramp, (pitch * kp, yaw * k, 0)), (f_off, (pitch * kp, yaw * k, 0)), (f_off + 1, (0, 0, 0))])
# stolda (hook .. compare)
SIT_ACTS = {"kate": SIT4, "brian": SIT5, "joe": SIT3, "jody": SIT5, "david": SIT4, "lewis": SIT3}
JUMPERS = {"kate": 2, "joe": 0, "lewis": 4}
T_END = S["compare"][1]
for i, (nm, fl) in enumerate(CREW):
    rt, ar = P[nm]; cl, rz = SEATS[nm]
    SR_ = seat_root(cl, rz)
    if nm in JUMPERS:
        j = CONTACT + JUMPERS[nm]
        strip(ar, SIT_ACTS[nm], 1, j - 1, 0.8)
        strip_once(ar, SCARED, j, S["copy"][0] - 1, 1.5, (1, 52))
        strip(ar, SIT_ACTS[nm], S["copy"][0], T_END, 0.75 + 0.07 * i)
    else:
        strip(ar, SIT_ACTS[nm], 1, T_END, 0.75 + 0.07 * i)
    place(rt, 1, SR_, rz)
    look_head(ar, rz, SR_, MFACE_T, (CONTACT + 3 + 2 * i) if nm not in JUMPERS else S["copy"][0], S["raise"][1])
    # qo'l ko'tarish (raise): birin-ketin
    r0 = S["raise"][0] + 3 + 6 * i
    strip_once(ar, RAISE_UP, r0, S["raise"][1], 1.1, (1, 40))
# face: Brian stuli orqaga surilgan, yel kelganda orqaga tashlanadi
brt, bar = P["brian"]
BR_FACE_ROOT = seat_root(BR_PUSH, 180)
place(brt, S["face"][0], BR_FACE_ROOT, 180)
place(brt, S["line"][0], seat_root(SEATS["brian"][0], 180), 180)
FACE_PUFF = FACE_BEND + 4
additive(bar, "br_recoil_hd", "Head", [(FACE_PUFF + 7, (0, 0, 0)), (FACE_PUFF + 11, (-22, 10, 0)), (T_END, (-18, 14, 0)), (T_END + 1, (0, 0, 0))])
additive(bar, "br_recoil_sp", "Spine1", [(FACE_PUFF + 7, (0, 0, 0)), (FACE_PUFF + 12, (-14, 0, 0)), (T_END, (-12, 0, 0)), (T_END + 1, (0, 0, 0))])
# navbat (line .. whisper): x=3.8 bo'ylab, +Y ga (Megan'ga) qaraydi
QY = [1.38, 0.68, -0.02, -0.72, -1.42, -2.12]
def qpos(i): return V(3.8 + (0.04 if i % 2 else -0.04), QY[i], 0)
ORDERS = {
    "line": ["kate", "brian", "joe", "jody", "david", "lewis"],
    "listen": ["brian", "joe", "jody", "david", "lewis", "kate"],
    "third": ["joe", "jody", "david", "lewis", "kate", "brian"],
    "sit": ["jody", "david", "lewis", "kate", "brian"],
}
STAND_ACTS = {"kate": IDLE, "brian": BORED, "joe": IDLE, "jody": BORED, "david": IDLE, "lewis": BORED}
def q_block(order, a, b, front_bend=None):
    for i, nm in enumerate(order):
        rt, ar = P[nm]
        if i == 0 and front_bend:
            place(rt, a, qpos(0) + V(0, -0.1, 0), 0)            # orqasini Megan'ga qiladi
            strip(ar, IDLE, a, b, 0.5)
            bend(ar, f"{nm}_bend", front_bend - 6, b - 2, 1.0, ramp=6)
        else:
            place(rt, a, qpos(i), 180)
            strip(ar, STAND_ACTS[nm], a, b, 0.6 + 0.05 * i, src=(1, 50) if STAND_ACTS[nm] is IDLE else None)
q_block(ORDERS["line"], S["line"][0], S["line"][1])
q_block(ORDERS["line"], S["turn"][0], S["turn"][1], front_bend=TURN_PUFF - 4)
LISTEN_PUFF = S["listen"][0] + 4
q_block(ORDERS["listen"], S["listen"][0], S["listen"][1], front_bend=S["listen"][0] + 2)
THIRD_PUFF = S["third"][0] + 14
q_block(ORDERS["third"], S["third"][0], S["eyes"][1], front_bend=THIRD_PUFF - 4)
# point / mana: Joe orqaga chekinib Megan'ga o'giriladi
J_UP = V(3.8, 0.78, 0)
order_pm = ["joe", "jody", "david", "lewis", "kate", "brian"]
q_block(order_pm, S["point"][0], S["mana"][1])
jrt, jar = P["joe"]
place(jrt, S["point"][0], J_UP, 180)
strip(jar, REACT, S["mana"][0] + 4, S["mana"][1], 1.4, src=(1, 60))
# guards: Joe eshik tomon olib ketiladi, qolganlar chetga chiqib qarab turadi
g0, g1 = S["guards"]
WALK_V = 1.08                                         # m/s (Walking)
J_W0 = V(3.8, 0.55, 0); J_W1 = J_W0 + V(0, -WALK_V * 0.9 * (g1 - g0) / 24.0, 0)
strip(jar, WALK, g0, g1, 0.9)
place(jrt, g0, J_W0, 0); place(jrt, g1, J_W1, 0)
ASIDE = {"jody": V(4.75, 0.9, 0), "david": V(4.8, 0.0, 0), "lewis": V(2.85, 0.6, 0), "kate": V(2.8, -0.3, 0), "brian": V(4.7, -0.9, 0)}
for nm, pos in ASIDE.items():
    rt, ar = P[nm]
    place(rt, g0, pos, face(pos, (J_W0 + J_W1) / 2))
    strip(ar, STAND_ACTS[nm], g0, g1, 0.7, src=(1, 50) if STAND_ACTS[nm] is IDLE else None)
# sit .. whisper: navbat (Joe'siz), xavotirda atrofga qaraydi
for i, nm in enumerate(ORDERS["sit"]):
    rt, ar = P[nm]
    place(rt, S["sit"][0], qpos(i), 180)
    strip(ar, LOOK, S["sit"][0], END, 0.7 + 0.08 * i, src=(1 + 20 * i, 135))
for nm, _ in CREW:
    rt, ar = P[nm]
    interp(rt, "CONSTANT")
    if nm == "joe":
        for fc in fcurves(rt):
            for k in fc.keyframe_points:
                if k.co.x == g0: k.interpolation = "LINEAR"
vis(jrt, [(1, g1)])

# --- qo'riqchilar (Swat Guy): Joe'ni qo'ltig'idan ushlab olib chiqadi ---
GUARDS = []
for side, gx in (("L", 0.46), ("R", -0.46)):
    grt, gar, gms = load("guard" + side, "Swat_Guy.fbx")
    strip(gar, WALK, g0, g1, 0.9)
    place(grt, g0, J_W0 + V(gx, 0.05, 0), 0); place(grt, g1, J_W1 + V(gx, 0.05, 0), 0)
    interp(grt, "LINEAR")
    # qo'l -> Joe'ning yelkasi (IK)
    tgt = empty("gtgt" + side)
    cc = tgt.constraints.new("CHILD_OF"); cc.target = jar; cc.subtarget = "mixamorig:" + ("LeftArm" if side == "L" else "RightArm")
    cc.use_scale_x = cc.use_scale_y = cc.use_scale_z = False
    cc.inverse_matrix = Matrix.Identity(4)
    tgt.location = (0, 0.13, 0.0)
    hb = "RightForeArm" if side == "L" else "LeftForeArm"
    ik = gar.pose.bones["mixamorig:" + hb].constraints.new("IK"); ik.target = tgt; ik.chain_count = 2; ik.use_tail = True
    vis(grt, [(g0, g1)])
    GUARDS.append((grt, gar))
vis(mroot, [(1, END)])
def matte(objs):
    seen = set()
    for o in objs:
        for ms_ in o.children_recursive:
            if ms_.type != "MESH": continue
            for m in ms_.data.materials:
                if not m or m.name in seen or not m.node_tree: continue
                seen.add(m.name); b = m.node_tree.nodes.get("Principled BSDF")
                if not b: continue
                b.inputs["Specular IOR Level"].default_value = min(b.inputs["Specular IOR Level"].default_value, 0.3)
                if not b.inputs["Roughness"].links: b.inputs["Roughness"].default_value = max(0.6, b.inputs["Roughness"].default_value)
matte([mroot] + [P[n][0] for n, _ in CREW] + [g[0] for g in GUARDS])

# ======================================================================
# 3) YEL BULUTI (hajmli sarg'ish-yashil bulut) va havo halqasi
# ======================================================================
def cloud_mat(name, col=(0.55, 0.75, 0.12)):
    m = bpy.data.materials.new(name); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links; N.remove(N["Principled BSDF"])
    vol = N.new("ShaderNodeVolumePrincipled"); vol.inputs["Color"].default_value = (*col, 1)
    vol.inputs["Emission Color"].default_value = (*col, 1); vol.inputs["Emission Strength"].default_value = 0.9
    tc = N.new("ShaderNodeTexCoord"); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.0; nz.inputs["Detail"].default_value = 4
    L.new(tc.outputs["Object"], nz.inputs["Vector"])
    gr = N.new("ShaderNodeVectorMath"); gr.operation = "LENGTH"; L.new(tc.outputs["Object"], gr.inputs[0])
    fall = N.new("ShaderNodeMapRange"); fall.inputs[1].default_value = 1.0; fall.inputs[2].default_value = 0.2
    L.new(gr.outputs["Value"], fall.inputs[0])
    nm_ = N.new("ShaderNodeMapRange"); nm_.inputs[1].default_value = 0.35; nm_.inputs[2].default_value = 0.75; L.new(nz.outputs["Fac"], nm_.inputs[0])
    m1 = N.new("ShaderNodeMath"); m1.operation = "MULTIPLY"; L.new(fall.outputs[0], m1.inputs[0]); L.new(nm_.outputs[0], m1.inputs[1])
    dv = N.new("ShaderNodeValue"); dv.name = "D"; dv.outputs[0].default_value = 0.0
    m2 = N.new("ShaderNodeMath"); m2.operation = "MULTIPLY"; L.new(m1.outputs[0], m2.inputs[0]); L.new(dv.outputs[0], m2.inputs[1])
    L.new(m2.outputs[0], vol.inputs["Density"])
    L.new(vol.outputs[0], N["Material Output"].inputs["Volume"])
    return m, dv
PUFFS = []
def puff(src, dst, f0, dur, ranges, size=0.35, dens=16.0, col=(0.55, 0.75, 0.12), n=3, seed=0):
    rnd = random.Random(seed)
    for k in range(n):
        m, dv = cloud_mat(f"puff{f0}_{k}", col)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1.0, location=(0, 0, 0))
        o = bpy.context.object; o.name = f"puff{f0}_{k}"; o.data.materials.append(m)
        o.visible_shadow = False
        off = V(rnd.uniform(-0.06, 0.06), rnd.uniform(-0.06, 0.06), rnd.uniform(-0.04, 0.06))
        d0 = f0 + 2 * k
        for i in range(0, dur + 1):
            t = i / dur; u = 1 - (1 - t) ** 2.2
            p = src + (dst - src) * u + off * (1 + 2 * t) + V(0, 0, 0.08 * t)
            s = size * (0.25 + 0.9 * u) * (1 - 0.15 * k)
            key(o, d0 + i, loc=tuple(p), scale=s, rot=(0, 0, 40 * t + 60 * k))
        for f, v in ((d0 - 1, 0.0), (d0 + 1, dens), (d0 + int(dur * 0.5), dens * 0.6), (d0 + dur, 0.0)):
            dv.outputs[0].default_value = v; dv.outputs[0].keyframe_insert("default_value", frame=f)
        vis(o, [(max(a, d0), min(b, d0 + dur)) for a, b in ranges if b >= d0 and a <= d0 + dur])
        PUFFS.append(o)
def ring_mat(name, col=(1.0, 0.85, 0.35), strength=6.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links; N.remove(N["Principled BSDF"])
    av = N.new("ShaderNodeValue"); av.outputs[0].default_value = 0.0
    em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*col, 1); em.inputs["Strength"].default_value = strength
    tr = N.new("ShaderNodeBsdfTransparent")
    mx = N.new("ShaderNodeMixShader"); L.new(av.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], N["Material Output"].inputs["Surface"])
    return m, av
def ring(center, f0, dur, rmax, ranges, col=(1.0, 0.8, 0.3), alpha=0.8, tilt=(0, 0, 0), pw=2.0, thick=0.012, strength=6.0):
    rm, av = ring_mat(f"ring{f0}", col, strength)
    bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=thick, major_segments=96, minor_segments=8, location=(0, 0, 0))
    o = bpy.context.object; o.name = f"ring{f0}"; o.data.materials.append(rm); o.location = center; o.visible_shadow = False
    o.rotation_euler = [R(a) for a in tilt]
    for k in range(0, dur + 1):
        t = k / dur; s = 0.04 + (rmax - 0.04) * (1 - (1 - t) ** pw)
        o.scale = (s, s, s); o.keyframe_insert("scale", frame=f0 + k)
    for f, v in ((f0 - 1, 0.0), (f0 + 1, alpha), (f0 + int(dur * 0.6), alpha * 0.5), (f0 + dur, 0.0)):
        av.outputs[0].default_value = v; av.outputs[0].keyframe_insert("default_value", frame=f)
    vis(o, [(max(a, f0), min(b, f0 + dur)) for a, b in ranges if b >= f0 and a <= f0 + dur])
    return o

SEAT_PT = MCH + V(0, -0.09, 0.5)
# hook: stuldan havo halqasi + bulut + qog'ozlar
ring(SEAT_PT + V(0, -0.05, 0.02), CONTACT, 22, 1.6, rng("hook"), alpha=0.9)
ring(SEAT_PT + V(0, -0.05, 0.02), CONTACT + 3, 22, 1.0, rng("hook"), alpha=0.5)
puff(SEAT_PT + V(0, 0.05, 0.05), SEAT_PT + V(0, -0.45, 0.25), CONTACT, 30, rng("hook", "copy"), size=0.4, dens=4.0, n=3, seed=1)
for i, (pp, base, rz) in enumerate(PAPERS):
    rnd = random.Random(30 + i)
    vx, vy, vz = rnd.uniform(-0.5, 0.5), rnd.uniform(-0.9, -0.4), rnd.uniform(1.2, 2.0)
    spin = [rnd.uniform(-500, 500) for _ in range(3)]
    key(pp, 1, loc=tuple(base), rot=(0, 0, rz))
    key(pp, CONTACT, loc=tuple(base), rot=(0, 0, rz))
    for k in range(1, 40):
        t = k / 24.0
        z = base.z + vz * t - 2.2 * t * t
        if z < base.z: z = base.z
        key(pp, CONTACT + k, loc=(base.x + vx * t, base.y + vy * t, z), rot=(spin[0] * t * (z > base.z + 0.01), spin[1] * t * (z > base.z + 0.01), rz + spin[2] * t))
    interp(pp, "LINEAR")
# copy: urinishlar — kichik bulutchalar yo'q (ovoz chiqmaydi)
# face: Megan -> Brian yuziga
MEG_HIPS_FACE = W(megan, "Hips", FACE_PUFF)
BR_FACE = HP(bar, FACE_PUFF, (0, 0.08, 0.1))
puff(MEG_HIPS_FACE + V(0, -0.1, -0.05), BR_FACE, FACE_PUFF, 26, rng("face", "compare"), size=0.32, n=3, seed=2)
# turn: Kate -> Megan yuziga
kar = P["kate"][1]
K_H = W(kar, "Hips", TURN_PUFF); MQF = HP(megan, TURN_PUFF, (0, 0.08, 0.1))
puff(K_H + V(0, 0.1, -0.05), MQF, TURN_PUFF, 28, rng("turn"), size=0.32, n=3, seed=3)
# listen: Brian'dan tovush halqalari Megan qulog'iga
B_H = W(bar, "Hips", LISTEN_PUFF)
for k in range(3):
    ring(B_H + V(0, 0.1, 0), LISTEN_PUFF + 7 * k, 24, 1.3, rng("listen"), col=(0.7, 0.85, 1.0), alpha=0.7, tilt=(90, 0, 0), pw=1.3)
# third: Joe — slow-motion, stul halqasi bilan bir xil sariq halqa
J_H = W(jar, "Hips", THIRD_PUFF)
ring(J_H + V(0, 0.12, 0), THIRD_PUFF, 40, 1.7, rng("third", "eyes"), alpha=1.0, tilt=(90, 0, 0), pw=1.4, thick=0.016)
ring(J_H + V(0, 0.12, 0), THIRD_PUFF + 6, 40, 1.1, rng("third", "eyes"), alpha=0.6, tilt=(90, 0, 0), pw=1.4)
puff(J_H + V(0, 0.12, -0.05), MQF, THIRD_PUFF, 50, rng("third", "eyes"), size=0.36, n=3, seed=4)

# ======================================================================
# 4) KAMERALAR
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
    a, b = S[name]; c = camera("cam_" + name, lens, fstop, clip); CAMS[name] = c
    rnd = random.Random(seed)
    for f in range(a, b + 1):
        t = (f - a) / max(1, b - a)
        pos, tgt, foc = fn(f, t)
        amp = 0.0
        for kf in shake_frames:
            if 0 <= f - kf < 10: amp = max(amp, shake * (1 - (f - kf) / 10) ** 2)
        if amp: pos = pos + V(rnd.uniform(-amp, amp), rnd.uniform(-amp, amp), rnd.uniform(-amp, amp))
        look(c, f, pos, tgt, roll=(roll(t) if roll else 0.0), focus=foc)
    if lens_keys:
        for t, l in lens_keys: c.data.lens = l; c.data.keyframe_insert("lens", frame=int(a + t * (b - a)))
    return c
def eo(t, k=3.0): return 1 - (1 - t) ** k
def ei(t, k=3.0): return t ** k
def seg(t, a, b): return min(1.0, max(0.0, (t - a) / (b - a)))

MF = lambda f: HP(megan, f, (0, 0.08, 0.1))
# 1 hook: stol ustidan, o'rindiq oldidan crash zoom-out
CT = (CONTACT - c0) / max(1, c1 - c0)
def f_hook(f, t):
    u = eo(seg(t, CT + 0.02, CT + 0.35), 2.5)
    near = SEAT_PT + V(0.5, -0.95, 0.5)
    far = V(1.35, -0.75, 1.55)
    pos = lerp(near, far, u)
    tgt = lerp(SEAT_PT + V(0, 0, 0.2), V(0.1, 1.1, 0.85), u)
    return pos, tgt, lerp(SEAT_PT, MCH + V(0, 0, 1.0), u)
shot("hook", 18, f_hook, fstop=4.0, seed=1, shake=0.025, shake_frames=[CONTACT], roll=lambda t: -6 + 6 * t)
# 2 copy: yuzga yaqin plan, orbit
def f_copy(f, t):
    m = MF(f); ang = R(-20 + 40 * ease(t))
    pos = m + V(math.sin(ang) * 0.85, -math.cos(ang) * 0.85, -0.04)
    return pos, m + V(0, 0, -0.08), m
shot("copy", 55, f_copy, fstop=2.0, seed=2, shake=0.006, shake_frames=BOUNCES)
# 3 xato: crash zoom-in
def f_xato(f, t):
    m = MF(f); u = eo(min(1, (f - x0) / 5.0), 2.5)
    pos = m + lerp(V(0.18, -1.5, 0.05), V(0.04, -0.42, 0.02), u) + V(0, 0.05 * t, 0)
    return pos, m, m
shot("xato", 50, f_xato, fstop=2.0, seed=3, shake=0.02, shake_frames=[x0 + 5])
# 4 room: shiftdan kran pastga
def f_room(f, t):
    u = eo(t, 2)
    pos = lerp(V(2.7, -2.7, 2.75), V(2.25, -2.15, 1.75), u)
    return pos, lerp(V(0, 0.4, 0.6), MCH + V(-0.2, -0.5, 0.9), u), MCH + V(0, 0, 1)
shot("room", 18, f_room, fstop=5.6, seed=4)
# 5 raise: stol oxiridan yon dolly
def f_raise(f, t):
    u = ease(t)
    pos = lerp(V(2.75, -0.9, 1.65), V(2.55, 0.5, 1.45), u)
    return pos, V(-0.4, 0.0, 1.35), V(0.4, 0, 1.2)
shot("raise", 22, f_raise, fstop=4.0, seed=5)
# 6 face: past burchak, keng
FMID = (MEG_HIPS_FACE + BR_FACE) / 2
def f_face(f, t):
    pos = FMID + lerp(V(1.35, -0.35, -0.55), V(1.1, -0.2, -0.5), ease(t))
    return pos, FMID + V(0, 0, 0.12), FMID
shot("face", 18, f_face, fstop=4.0, seed=6, shake=0.012, shake_frames=[FACE_PUFF + 8])
# 7 compare: yuz yaqin plan (Megan +Y ga qaraydi)
def f_compare(f, t):
    m = MF(f)
    pos = m + lerp(V(0.25, 0.85, 0.02), V(0.15, 0.6, 0.0), ease(t))
    return pos, m, m
shot("compare", 70, f_compare, fstop=2.2, seed=7)
# 8 line: navbat bo'ylab tracking
def f_line(f, t):
    u = ease(t)
    y = lerp(-2.4, 0.6, u)
    pos = V(2.65, y, 1.35)
    return pos, V(3.85, y + 1.3, 1.15), V(3.8, y + 1.3, 1.2)
shot("line", 22, f_line, fstop=3.5, seed=8)
# 9 turn: yondan past burchak
TMID = (K_H + MQF) / 2
def f_turn(f, t):
    pos = TMID + lerp(V(-1.6, -0.55, -0.35), V(-1.35, -0.45, -0.3), ease(t))
    return pos, TMID + V(0, 0, 0.1), TMID
shot("turn", 18, f_turn, fstop=4.0, seed=9, shake=0.01, shake_frames=[TURN_PUFF + 9])
# 10 listen: quloq yaqin plani (chap quloq +X tomonda)
EAR = lambda f: HP(megan, f, (0.078, 0.07, -0.01))
def f_listen(f, t):
    e = EAR(f)
    pos = e + lerp(V(0.42, -0.22, 0.04), V(0.32, -0.16, 0.03), ease(t))
    return pos, e + V(0, -0.03, 0), e
shot("listen", 85, f_listen, fstop=2.8, seed=10, clip=0.01)
# 11 third: Joe — slow push, past burchak
JMID = (J_H + MQF) / 2
def f_third(f, t):
    pos = JMID + lerp(V(1.1, -1.0, -0.3), V(0.92, -0.85, -0.25), ease(t))
    return pos, JMID + V(0, -0.05, 0.08), J_H
shot("third", 20, f_third, fstop=3.2, seed=11)
# 12 eyes: Megan yuziga crash zoom
def f_eyes(f, t):
    m = MF(f); u = eo(min(1, (f - e0) / 6.0), 2.5)
    pos = m + lerp(V(0.6, -0.5, 0.05), V(0.03, -0.33, 0.01), u)
    return pos, m, m
shot("eyes", 60, f_eyes, fstop=2.0, seed=12, shake=0.015, shake_frames=[e0 + 6])
# 13 point: poldan past burchak, keng
def f_point(f, t):
    pos = lerp(V(4.5, 0.75, 0.22), V(4.35, 0.95, 0.28), ease(t))
    return pos, V(3.8, 1.9, 1.05), M_UP0 + V(0, 0, 1.0)
shot("point", 16, f_point, fstop=4.0, seed=13)
# 14 mana: Megan yelkasi ortidan Joe'ga crash zoom
JF = lambda f: HP(jar, f, (0, 0.08, 0.1))
MHD = HP(megan, MANA, (0, 0.08, 0.0))
def f_mana(f, t):
    j = JF(f); u = eo(min(1, max(0, (f - (MANA - 3)) / 6.0)), 2.5)
    start = MHD + V(0.3, 0.55, 0.1)
    end_ = MHD + (j - MHD) * 0.42 + V(0.16, 0.0, 0.1)
    pos = lerp(start, end_, u)
    return pos, lerp((MHD + j) / 2, j, u), lerp(j, j, u)
shot("mana", 28, f_mana, fstop=2.8, seed=14, shake=0.03, shake_frames=[MANA + 3])
# 15 guards: eshik tomondan, ular kameraga qarab yuradi
def f_guards(f, t):
    jp = lerp(J_W0, J_W1, t)
    pos = V(3.65, -2.75 + 0.35 * t, 1.3)
    return pos, jp + V(0, 0, 1.15), jp + V(0, 0, 1.2)
shot("guards", 22, f_guards, fstop=3.2, seed=15, roll=lambda t: 3 - 4 * t)
# 16 sit: push-in
def f_sit(f, t):
    pos = lerp(V(3.0, 0.8, 1.05), V(3.2, 1.15, 1.0), eo(t, 2))
    return pos, QM + V(0, -0.2, 0.85), QM + V(0, -0.1, 0.9)
shot("sit", 24, f_sit, fstop=3.2, seed=16)
# 17 calm: Megan yelkasi ortidan, orqada xavotirdagi navbat
def f_calm(f, t):
    pos = QM + lerp(V(0.55, 0.45, 1.3), V(0.35, 0.45, 1.28), ease(t))
    return pos, V(3.8, 0.0, 1.3), V(3.8, 0.7, 1.4)
shot("calm", 32, f_calm, fstop=2.8, seed=17)
# 18 lock: qulf makro
LK = V(*lock_root.location) + V(0, 0.02, 0)
def f_lock(f, t):
    pos = LK + lerp(V(0.3, 0.38, 0.08), V(0.22, 0.3, 0.06), ease(t))
    return pos, LK + V(-0.02, 0, 0), LK
shot("lock", 45, f_lock, fstop=4.0, seed=18, clip=0.005, shake=0.004, shake_frames=[LOCK_F + 3])
# 19 whisper: yuz yaqin plan, sekin push-in
def f_whisper(f, t):
    m = MF(f)
    pos = m + lerp(V(0.14, 0.62, 0.03), V(0.08, 0.4, 0.02), ease(t))
    return pos, m, m
shot("whisper", 50, f_whisper, fstop=1.8, seed=19)
for f, n in SHOTS:
    mk = sc.timeline_markers.new(n, frame=f); mk.camera = CAMS[n]
sc.camera = CAMS["hook"]

# ======================================================================
# 5) YORUG'LIK
# ======================================================================
w = bpy.data.worlds.new("world"); sc.world = w; w.use_nodes = True
N = w.node_tree.nodes; L = w.node_tree.links; bg = N["Background"]
envt = N.new("ShaderNodeTexEnvironment"); envt.image = bpy.data.images.load(PH + "kloofendal_48d_partly_cloudy_puresky.hdr")
mpw = N.new("ShaderNodeMapping"); tcw = N.new("ShaderNodeTexCoord"); L.new(tcw.outputs["Generated"], mpw.inputs[0]); L.new(mpw.outputs[0], envt.inputs[0])
mpw.inputs["Rotation"].default_value = (0, 0, R(90))
L.new(envt.outputs[0], bg.inputs[0])
for f, n in SHOTS:
    bg.inputs[1].default_value = {"whisper": 0.25, "calm": 0.7, "lock": 0.5}.get(n, 1.2); bg.inputs[1].keyframe_insert("default_value", frame=f)
interp(w.node_tree, "CONSTANT")
DIM = {"calm": 0.6, "lock": 0.35, "whisper": 0.12}
def keys_dim(energy):
    ks = []
    for f, n in SHOTS: ks.append((f, energy * DIM.get(n, 1.0)))
    return ks
# derazadan osmon nuri
area("win_fill", (CX, Y1 - 0.3, 1.7), 1.0, (0.85, 0.92, 1.0), keys_dim(900), shape=(9.0, 1.7)).rotation_euler = (R(-90), 0, 0)
# shift panellari
for x in (-2.4, 0.0, 2.4, 4.2):
    for y in (-1.6, 1.6):
        area(f"ceilA{x}{y}", (x, y, ZC - 0.02), 1.0, (1.0, 0.96, 0.9), keys_dim(140), shape=(1.1, 0.55))
# shot kalitlari
def target_e(name, p): return empty(name, tuple(p))
area("key_table", (1.6, -1.2, 2.2), 1.5, (1.0, 0.92, 0.82), lights_for(rng("hook", "copy", "xato", "room", "raise"), 120), target=target_e("ktT", MCH + V(0, -0.1, 1.0)))
area("key_face", tuple(FMID + V(1.0, -0.4, 1.0)), 1.0, (1.0, 0.92, 0.82), lights_for(rng("face", "compare"), 90), target=target_e("kfT", FMID))
area("key_queue", (2.6, 0.5, 2.3), 1.5, (1.0, 0.92, 0.82), lights_for(rng("line", "turn", "listen", "third", "eyes", "point", "mana", "guards", "sit"), 140),
     target=target_e("kqT", V(3.8, 1.0, 1.1)))
area("rim_queue", (4.9, 2.6, 2.2), 1.0, (1.0, 0.75, 0.5), lights_for(rng("turn", "third", "eyes", "mana", "calm"), 70), target=target_e("rqT", MQF))
area("calm_key", (3.0, 1.6, 2.0), 0.8, (0.8, 0.85, 1.0), lights_for(rng("calm"), 40), target=target_e("caT", V(3.8, 0.5, 1.3)))
area("lock_key", tuple(LK + V(0.5, 0.6, 0.4)), 0.4, (1.0, 0.85, 0.65), lights_for(rng("lock"), 18), target=target_e("lkT", LK))
WHF = HP(megan, w0 + 10, (0, 0.08, 0.1))
area("wh_side", tuple(WHF + V(0.7, 0.2, 0.15)), 0.35, (1.0, 0.8, 0.6), lights_for(rng("whisper"), 14), target=target_e("whT", WHF))
area("wh_rim", tuple(WHF + V(-0.5, -0.4, 0.3)), 0.3, (0.5, 0.65, 1.0), lights_for(rng("whisper"), 8), target=target_e("wrT", WHF))

# ======================================================================
# 6) RENDER
# ======================================================================
ev = os.environ.get("EVENTS")
if ev:
    json.dump({"shots": SHOTS, "end": END, "contact": CONTACT, "bounces": BOUNCES, "face": FACE_PUFF, "turn": TURN_PUFF,
               "listen": LISTEN_PUFF, "third": THIRD_PUFF, "mana": MANA, "lock": LOCK_F}, open(ev, "w"))
r = sc.render
r.engine = "CYCLES"; sc.cycles.device = "CPU"
sc.cycles.samples = int(os.environ.get("SAMPLES", 8)); sc.cycles.use_adaptive_sampling = True
sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5; sc.cycles.transparent_max_bounces = 16
sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
sc.cycles.light_sampling_threshold = 0.02
sc.cycles.volume_step_rate = 2.0; sc.cycles.volume_max_steps = 256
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
    dg = bpy.context.evaluated_depsgraph_get()
    for f in map(int, os.environ["DEBUG"].split(",")):
        sc.frame_set(f); cam = sc.camera
        hit = sc.ray_cast(bpy.context.evaluated_depsgraph_get(), cam.matrix_world.translation, cam.matrix_world.to_3x3() @ V(0, 0, -1))
        print("DBG", f, cam.name, tuple(round(x, 2) for x in cam.matrix_world.translation), "hit", hit[4].name if hit[4] else None,
              round((hit[1] - cam.matrix_world.translation).length, 2) if hit[0] else None)
