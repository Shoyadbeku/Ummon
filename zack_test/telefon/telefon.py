# Telefonga mo'ralagan qo'shni — Zack D. Films uslubida 40.5 s video (972 kadr, 24 fps, 9:16).
# Ovoz matni (Whisper) va kadr rejasi STORYBOARD.md da; 23 ta qisqa kadr, har kadrda kamera harakatda.
# Asos: zack_test/scene3.py + mixchar.py; avtobus avtobus/bus_build.py, ko'cha avtobus/avtobus.py, yotoqxona tishlar/tishlar.py dan.
# Assetlar: zack_test/tools/get_telefon.sh; ekran rasmlari: telefon/photos.py + telefon/screens.py (/tmp/claude-0/telefon/)
# Avval surat: PHOTO=1 ... telefon.py --render  (-> /tmp/claude-0/telefon/bed.png, keyin screens.py qayta)
# Render: OUT=/tmp/claude-0/frames/ SAMPLES=8 PCT=40 /tmp/claude-0/bvenv/bin/python -I zack_test/telefon/telefon.py --render
# Sinov:  FRAMES=20,60,300,400,700 PCT=35 OUT=/tmp/claude-0/test/ ... --render
#
# Dunyo: avtobus (0,0,0) da turadi, old tomoni +Y; ko'cha (STREET) uning ostida -Y ga suriladi (harakat illyuziyasi).
# Megan va Brian o'ng qatordagi o'rindiqda (y=1.6), eshik oldidagi bo'sh joyga qarab. Kechki ko'cha: STREET to'xtaydi,
# ikkalasi o'ng trotuarda. Yotoqxona: RB = (300, 0, 0).
import bpy, math, sys, os, random, bmesh
HERE = os.path.dirname(os.path.abspath(__file__)); ZT = os.path.dirname(HERE)
sys.path.insert(0, ZT); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ZT, "avtobus"))
from mathutils import Vector, Matrix, Euler, Quaternion
import mixchar as mc
import props as P

R = math.radians
OUT = os.environ.get("OUT", "/tmp/claude-0/frames/")
PH = os.environ.get("PH_DIR", "/tmp/claude-0/assets/ph/")
TD = "/tmp/claude-0/telefon/"
PHOTO = bool(os.environ.get("PHOTO"))
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = 24
END = 972
sc.frame_start, sc.frame_end = 1, END

# ---------------- kadrlar (ovoz so'zlariga bog'langan: kadr = round(t*24)+1) ----------------
SHOTS = [(1, "hook"), (29, "seat"), (68, "hide"), (117, "xato"), (143, "curious"), (193, "more"), (253, "bus3"),
         (291, "face"), (364, "nose"), (428, "slow"), (454, "give"), (516, "baby"), (556, "search"), (591, "trash"),
         (614, "react"), (636, "follow"), (689, "clock"), (721, "corner"), (742, "wake"), (780, "show2"), (813, "pov"),
         (841, "shake"), (908, "yoq"), (928, "final")]
S = {}
for i, (f, n) in enumerate(SHOTS):
    S[n] = (f, (SHOTS[i + 1][0] - 1) if i + 1 < len(SHOTS) else END)
def rng(*names): return [S[n] for n in names]
SHOT_ENDS = [b for a, b in S.values()]
BUSR = (1, S["react"][1]); FOLLOW = S["follow"]; BED = (S["clock"][0], END)

# ---------------- yordamchilar ----------------
empty = P.empty; mat = P.mat; box = P.box; cyl = P.cyl; plane = P.plane; sphere = P.sphere
def pbr(name, folder, scale=1.0, tint=None): return P.pbr(name, PH, folder, scale, tint)
def V(*a): return Vector(a)
def lerp(a, b, t): return a + (b - a) * t
def ease(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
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
def cut_constant(idb):
    for fc in fcurves(idb):
        for k in fc.keyframe_points:
            if int(round(k.co.x)) in SHOT_ENDS: k.interpolation = "CONSTANT"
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
def import_gltf(path, loc, rot_z=0.0, scale=1.0, parent=None):
    r = P.import_gltf(path, loc, rot_z, scale)
    if parent: r.parent = parent
    return r
def instance_of(src_root, loc, rot_z=0.0, scale=1.0, parent=None):
    r = empty(src_root.name + "_i", loc, parent); r.rotation_euler.z = R(rot_z); r.scale = (scale,) * 3
    for c in src_root.children:
        n = c.copy(); sc.collection.objects.link(n); n.parent = r
    return r
def matte(meshes, spec=0.25, rough=0.62):
    for m in meshes:
        for s in m.material_slots:
            mt = s.material
            if not mt or not mt.use_nodes or "Principled BSDF" not in mt.node_tree.nodes: continue
            b = mt.node_tree.nodes["Principled BSDF"]
            b.inputs["Specular IOR Level"].default_value = min(spec, b.inputs["Specular IOR Level"].default_value)
            if not b.inputs["Roughness"].is_linked: b.inputs["Roughness"].default_value = max(rough, b.inputs["Roughness"].default_value)
            b.inputs["Coat Weight"].default_value = 0.0

# ======================================================================
# 1) AVTOBUS (0,0,0) — protsedural, o'rindiqlar pastroq (o'tirish harakati: Hips root'dan 0.59)
# ======================================================================
import bus_build as bb
bus, WHEELS = bb.build_bus("BUS", route="7", seat_z=0.88)
FLOOR = 0.48
for o in list(bus.children):                       # yo'lak kamerasini to'sadigan old tutqichlar (y=2.4) va qahramonlar
    nm = o.name; y = o.location.y                   # oldidagi o'ng qatorlar (y=2.45, 3.3) olib tashlanadi: old tomonda bo'sh maydon
    if (nm.startswith("bus_pole") and abs(y - 2.4) < 0.1) or \
       (nm.startswith(("bus_seat", "bus_seatback")) and o.location.x > 0 and any(abs(y - c) < 0.05 for c in (2.45, 3.3, 2.21, 3.06))):
        bpy.data.objects.remove(o, do_unlink=True)
SEAT_Y = 1.6
MEG_SEAT = V(0.95, SEAT_Y - 0.12, FLOOR); BRI_SEAT = V(0.50, SEAT_Y - 0.12, FLOOR)
# ko'cha ko'rinib turishi uchun salon chiroqlari kuchsizroq; derazadan kunduzgi yorug'lik
for o in bus.children_recursive:
    for s in getattr(o, "material_slots", []):
        if s.material and s.material.name.startswith("bus_ceil_light"):
            s.material.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 2.5

# ======================================================================
# 2) KO'CHA (STREET bo'sh ob'ekti ichida, avtobus.py koordinatalari: yo'l x -6.5..6.5, o'ng trotuar 6.6..11)
# ======================================================================
STREET = empty("STREET", (-4.9, 0, 0))
Y0, Y1 = -160.0, 340.0
YC, YL = (Y0 + Y1) / 2, Y1 - Y0
asph = pbr("asphalt", "asphalt_02", 0.22)
pave = pbr("pavement", "concrete_pavement", 0.45)
curb_m = pbr("curb", "concrete_pavement", 1.2, tint=(0.8, 0.8, 0.78))
plane("road", (13.2, YL), (0, YC, 0), asph, parent=STREET)
plane("ground_far", (400, 900), (0, YC, -0.02), mat("ground_far", (0.18, 0.17, 0.16), 0.9), parent=STREET)
for sx in (-1, 1):
    box("walk", (4.4, YL, 0.15), (sx * 8.8, YC, 0.075), pave, parent=STREET)
    box("curb", (0.22, YL, 0.16), (sx * 6.62, YC, 0.08), curb_m, parent=STREET)
paint = mat("paint", (0.85, 0.85, 0.82), 0.55)
box("center_line_a", (0.12, YL, 0.006), (-0.1, YC, 0.003), paint, parent=STREET)
box("center_line_b", (0.12, YL, 0.006), (0.1, YC, 0.003), paint, parent=STREET)
for sx in (-1, 1):
    box("edge_line", (0.15, YL, 0.006), (sx * 6.25, YC, 0.003), paint, parent=STREET)
    for y in range(int(Y0), int(Y1), 9):
        box("lane_dash", (0.13, 3.0, 0.006), (sx * 3.2, y, 0.003), paint, parent=STREET)
facades = [pbr("fac_beige", "beige_wall_001", 0.5), pbr("fac_brick", "red_brick_03", 0.4),
           pbr("fac_tiles", "rectangular_facade_tiles", 0.35), pbr("fac_plaster", "grey_plaster_02", 0.5, tint=(1.0, 0.92, 0.8)),
           pbr("fac_plaster2", "painted_plaster_wall", 0.5, tint=(0.75, 0.85, 0.95))]
glass_m = mat("win_glass", (0.05, 0.07, 0.09), 0.04, spec=1.0)
frame_w = mat("win_frame", (0.85, 0.85, 0.83), 0.4)
frame_d = mat("win_frame_d", (0.08, 0.08, 0.09), 0.35, metal=0.6)
shop_m = mat("shop_in", (1.0, 0.82, 0.6), 0.3, emit=2.2, emit_col=(1.0, 0.85, 0.65))
shopglass = mat("shop_glass", (0.05, 0.06, 0.07), 0.03, spec=1.0)
awn_cols = [mat(f"awning{i}", c, 0.7) for i, c in enumerate([(0.55, 0.06, 0.05), (0.05, 0.25, 0.12), (0.08, 0.12, 0.35), (0.6, 0.4, 0.08)])]
corn_m = mat("cornice", (0.75, 0.73, 0.7), 0.6)
win_lit = mat("win_lit", (1.0, 0.8, 0.5), 0.3, emit=0.0, emit_col=(1.0, 0.75, 0.45))   # kechqurun yonadi (kalit)
def add_cube(bm, center, size, mi):
    M = Matrix.Translation(Vector(center)) @ Matrix.Diagonal((*size, 1.0))
    res = bmesh.ops.create_cube(bm, size=1.0, matrix=M)
    for f in {f for v in res["verts"] for f in v.link_faces}: f.material_index = mi
def building(side, y0, w, h, fmat, awn):
    bm = bmesh.new(); X0 = side * 11.5; D = 14.0; out = -side
    add_cube(bm, (side * (11.5 + D / 2), y0 + w / 2, h / 2), (D, w, h), 0)
    add_cube(bm, (X0 + out * 0.15, y0 + w / 2, h - 0.25), (0.3, w + 0.1, 0.5), 3)
    add_cube(bm, (X0 + out * 0.08, y0 + w / 2, 4.25), (0.16, w, 0.25), 3)
    add_cube(bm, (X0 + out * 0.02, y0 + w / 2, 2.0), (0.04, w - 1.2, 2.8), 4)
    add_cube(bm, (X0 + out * 0.05, y0 + w / 2, 2.0), (0.02, w - 1.2, 2.8), 5)
    for k in range(int((w - 1.2) / 2.2) + 1):
        yy = y0 + 0.6 + k * (w - 1.2) / max(1, int((w - 1.2) / 2.2))
        add_cube(bm, (X0 + out * 0.08, yy, 2.0), (0.1, 0.1, 2.85), 2)
    add_cube(bm, (X0 + out * 0.08, y0 + w / 2, 3.45), (0.1, w - 1.2, 0.12), 2)
    add_cube(bm, (X0 + out * 0.6, y0 + w / 2, 3.65), (1.1, w - 1.6, 0.06), 6)
    ncol = max(1, int((w - 1.0) / 2.6)); step = (w - 1.0) / ncol; nfl = int((h - 4.8) / 3.1)
    for fl in range(nfl):
        zc = 4.6 + fl * 3.1 + 1.45
        for c in range(ncol):
            yc = y0 + 0.5 + step * (c + 0.5)
            add_cube(bm, (X0 + out * 0.01, yc, zc), (0.03, 1.25, 1.65), 7 if random.random() < 0.35 else 1)
            add_cube(bm, (X0 + out * 0.06, yc, zc - 0.88), (0.14, 1.45, 0.1), 2)
            add_cube(bm, (X0 + out * 0.04, yc, zc + 0.86), (0.08, 1.4, 0.08), 2)
            for dy in (-0.66, 0.0, 0.66):
                add_cube(bm, (X0 + out * 0.04, yc + dy, zc), (0.07, 0.06, 1.7), 2)
    me = bpy.data.meshes.new("bld"); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("bld", me); sc.collection.objects.link(o); o.parent = STREET
    for m in (fmat, glass_m, frame_w if random.random() < 0.6 else frame_d, corn_m, shop_m, shopglass, awn, win_lit):
        me.materials.append(m)
    return o
for side in (1, -1):
    y = Y0 + random.uniform(0, 5)
    while y < Y1:
        w = random.choice([10.0, 12.0, 14.0, 16.0, 18.0]); h = random.choice([11.0, 14.0, 17.0, 20.0, 23.0])
        building(side, y, w, h, random.choice(facades), random.choice(awn_cols))
        y += w + random.choice([0.0, 0.0, 0.4])
lamp_src = import_gltf(PH + "street_lamp_01/street_lamp_01.gltf", (0, 0, -500))
LAMPS = []
for y in range(int(Y0) + 6, int(Y1), 24):
    for sx in (-1, 1):
        LAMPS.append(instance_of(lamp_src, (sx * 7.3, y + (12 if sx < 0 else 0), 0.15), 0, 1.5, parent=STREET))
tree_src = import_gltf(PH + "tree_small_02/tree_small_02.gltf", (0, 0, -520))
for y in range(int(Y0) + 3, int(Y1), 13):
    instance_of(tree_src, (-7.6 + random.uniform(-0.2, 0.2), y + random.uniform(-1.5, 1.5), 0.15), random.uniform(0, 360), random.uniform(1.05, 1.3), parent=STREET)
can = import_gltf(PH + "metal_trash_can/metal_trash_can.gltf", (0, 0, -560))
for y in range(int(Y0) + 20, int(Y1), 29):
    instance_of(can, (10.9, y, 0.15), 90, 0.75, parent=STREET); instance_of(can, (-10.9, y + 9, 0.15), -90, 0.75, parent=STREET)
# ko'cha harakati: avtobus kadrlarida 9 m/s, kechki ko'chada to'xtagan
VBUS = 9.0
for f in (1, BUSR[1]):
    key(STREET, f, loc=(-4.9, 100.0 - VBUS * (f - 1) / 24.0, 0))
interp(STREET, "LINEAR")
key(STREET, FOLLOW[0], loc=(-4.9, 0.0, 0)); key(STREET, FOLLOW[1] + 1, loc=(-4.9, 0.0, 0))
for fc in fcurves(STREET):
    for k in fc.keyframe_points:
        if int(k.co.x) >= BUSR[1]: k.interpolation = "CONSTANT"
WALK_X = -4.9 + 8.4                                  # o'ng trotuar (dunyo x)
# g'ildiraklar aylanadi (tashqi kadr)
for w_ in WHEELS:
    w_.rotation_mode = "ZYX"
    w_.rotation_euler = (0, R(90), 0); w_.keyframe_insert("rotation_euler", frame=1)
    w_.rotation_euler = (0, R(90), -VBUS / 0.5 * (BUSR[1] - 1) / 24.0 * (1 if w_.location.x > 0 else -1)); w_.keyframe_insert("rotation_euler", frame=BUSR[1])
    interp(w_, "LINEAR")

# ======================================================================
# 3) YOTOQXONA (RB atrofida, tishlar.py dan)
# ======================================================================
RB = V(300.0, 0.0, 0.0)
ROOM = empty("ROOM", tuple(RB))
def Rp(o): o.parent = ROOM; return o
floor_m = pbr("floor", "laminate_floor_02", 0.5)
wall_m = pbr("wall", "painted_plaster_wall", 0.6, tint=(0.62, 0.72, 0.82))
X0, X1, RY0, RY1, HZ_ = -2.4, 2.0, -1.75, 1.6, 2.6
Rp(plane("floor", (X1 - X0, RY1 - RY0), ((X0 + X1) / 2, (RY0 + RY1) / 2, 0), floor_m))
Rp(box("ceil", (X1 - X0, RY1 - RY0, 0.05), ((X0 + X1) / 2, (RY0 + RY1) / 2, HZ_ + 0.025), mat("ceil_m", (0.85, 0.85, 0.85), 0.8)))
Rp(box("wall_L", (0.1, RY1 - RY0, HZ_), (X0 - 0.05, (RY0 + RY1) / 2, HZ_ / 2), wall_m))
Rp(box("wall_R", (0.1, RY1 - RY0, HZ_), (X1 + 0.05, (RY0 + RY1) / 2, HZ_ / 2), wall_m))
Rp(box("wall_F", (X1 - X0, 0.1, HZ_), ((X0 + X1) / 2, RY1 + 0.05, HZ_ / 2), wall_m))
WX0, WX1, WZ0, WZ1 = 0.0, 1.2, 1.0, 2.1
Rp(box("wall_B1", (WX0 - X0, 0.1, HZ_), ((X0 + WX0) / 2, RY0 - 0.05, HZ_ / 2), wall_m))
Rp(box("wall_B2", (X1 - WX1, 0.1, HZ_), ((WX1 + X1) / 2, RY0 - 0.05, HZ_ / 2), wall_m))
Rp(box("wall_B3", (WX1 - WX0, 0.1, WZ0), ((WX0 + WX1) / 2, RY0 - 0.05, WZ0 / 2), wall_m))
Rp(box("wall_B4", (WX1 - WX0, 0.1, HZ_ - WZ1), ((WX0 + WX1) / 2, RY0 - 0.05, (WZ1 + HZ_) / 2), wall_m))
frame_m = mat("rwin_frame", (0.92, 0.92, 0.9), 0.4)
WC = V((WX0 + WX1) / 2, RY0 - 0.05, (WZ0 + WZ1) / 2)
for nm, sz, off in (("wf_t", (1.24, 0.12, 0.05), (0, 0, 0.55)), ("wf_b", (1.24, 0.16, 0.06), (0, 0.03, -0.55)),
                    ("wf_l", (0.05, 0.12, 1.1), (-0.6, 0, 0)), ("wf_r", (0.05, 0.12, 1.1), (0.6, 0, 0)),
                    ("wf_m", (0.04, 0.08, 1.1), (0, 0, 0)), ("wf_h", (1.2, 0.08, 0.04), (0, 0, 0.12))):
    Rp(box(nm, sz, tuple(WC + V(*off)), frame_m))
Rp(plane("nightsky", (6, 4), (0.6, RY0 - 1.2, 1.6), mat("nightsky_m", (0.01, 0.02, 0.06), emit=0.8, emit_col=(0.02, 0.04, 0.12)), rot=(90, 0, 0)))
Rp(sphere("moon", 0.11, (1.05, RY0 - 1.1, 2.55), mat("moon_m", (0.9, 0.93, 1.0), emit=8.0), sub=3))
star_m = mat("star", (1, 1, 1), emit=6.0)
for i in range(30):
    Rp(sphere(f"star{i}", random.uniform(0.004, 0.009), (random.uniform(-1.4, 2.6), RY0 - 1.15, random.uniform(1.0, 3.4)), star_m, sub=1))
Rp(import_gltf(PH + "Shelf_01/Shelf_01.gltf", (X1 - 0.02, -0.9, 0), -90, 1.0))
Rp(import_gltf(PH + "potted_plant_01/potted_plant_01.gltf", (1.65, -1.35, 0), 30, 0.9))
Rp(import_gltf(PH + "fancy_picture_frame_01/fancy_picture_frame_01.gltf", (X0 + 0.03, 0.35, 1.45), 90, 1.0))
BEDC = V(-1.0, 0.2, 0); MT = 0.55
wood_m = mat("bed_wood", (0.33, 0.2, 0.12), 0.45, coat=0.2)
sheet_m = mat("sheet", (0.88, 0.9, 0.95), 0.75)
duvet_m = mat("duvet", (0.42, 0.12, 0.1), 0.85, sheen=0.6)
Rp(box("bed_frame", (1.5, 2.1, 0.22), tuple(BEDC + V(0, 0, 0.22)), wood_m, bevel=0.02))
Rp(box("bed_head", (1.55, 0.08, 1.05), tuple(BEDC + V(0, 1.09, 0.525)), wood_m, bevel=0.02))
Rp(box("mattress", (1.42, 2.0, 0.22), tuple(BEDC + V(0, 0.0, MT - 0.11)), sheet_m, bevel=0.06))
for sx in (-0.33, 0.33):
    Rp(box(f"pillow{sx}", (0.6, 0.38, 0.12), tuple(BEDC + V(sx, 0.86, MT + 0.02)), sheet_m, bevel=0.06))
duv = Rp(box("duvet", (1.56, 1.6, 0.3), tuple(BEDC + V(0, -0.18, MT + 0.15)), duvet_m, bevel=0.08))
_bm = bmesh.new(); _bm.from_mesh(duv.data)
bmesh.ops.subdivide_edges(_bm, edges=_bm.edges[:], cuts=10, use_grid_fill=True); _bm.to_mesh(duv.data); _bm.free()
for v in duv.data.vertices:
    if abs(v.co.x) > 0.7: v.co.z -= 0.16
    if v.co.y < -0.5: v.co.z -= 0.08
    if v.co.y > 0.5: v.co.z -= 0.05
sb = duv.modifiers.new("s", "SUBSURF"); sb.levels = 1; sb.render_levels = 2; sb.show_viewport = False
NS = BEDC + V(1.05, 0.85, 0)
Rp(box("nightstand", (0.45, 0.4, 0.5), tuple(NS + V(0, 0, 0.25)), wood_m, bevel=0.01))
CLOCK_L = NS + V(-0.02, -0.04, 0.5)
clock = Rp(P.digital_clock("clock", tuple(CLOCK_L), 25, mat, "03:00"))
Rp(plane("rug", (1.4, 1.0), (0.4, -0.5, 0.004), mat("rug", (0.2, 0.25, 0.35), 0.95)))
Rp(box("door", (0.9, 0.04, 2.05), (0.9, RY1 - 0.01, 1.025), mat("door", (0.5, 0.36, 0.25), 0.5, coat=0.2), bevel=0.01))
# Brian yonidagi axlat qopi (faqat oxirgi kadr va suratda)
BAG = P.trash_bag("bedbag", (0, 0, 0), 0.78, mat, seed=7, rot_z=0, lying=True)
BAG.location = RB + BEDC + V(-0.42, 0.55, MT + 0.17); BAG.rotation_euler = (R(-90), R(-25), R(8))   # "boshi" yostiqda, tanasi ko'rpa ostida

# ======================================================================
# 4) QAHRAMONLAR
# ======================================================================
def A_(f, inplace=True):
    a = mc.load_action(f, inplace); sc.render.fps = 24; return a
def strip(arm, act, start, end, speed=1.0, src=None, blend=0):
    s = mc.add_strip(arm, act, start, speed=speed, blend=0, hold=False, src=src)
    n = end - start + 1
    ln = ((s.action_frame_end - s.action_frame_start) * s.scale)
    s.repeat = max(0.05, n / ln)
    s.use_auto_blend = False; s.blend_in = blend; s.blend_out = 0
    return s
def load(name, file):
    root, arm, ms = mc.load_character(name, file); sc.render.fps = 24
    matte([m for m in ms if not m.name.endswith("Body")])
    return root, arm, ms
def W(arm, b, f=None):
    if f is not None: sc.frame_set(f)
    return arm.matrix_world @ arm.pose.bones["mixamorig:" + b].head
def additive(arm, name, bone, keys):
    """keys: [(f, (rx, ry, rz) gradus)] — suyakka qo'shimcha burilish (NLA COMBINE)."""
    ad = arm.animation_data; act = bpy.data.actions.new(name)
    ad.action = act
    pb = arm.pose.bones["mixamorig:" + bone]; pb.rotation_mode = "QUATERNION"
    for f, e in keys:
        pb.rotation_quaternion = Euler([R(a) for a in e]).to_quaternion(); pb.keyframe_insert("rotation_quaternion", frame=f)
    ad.action = None
    tr = ad.nla_tracks.new(); tr.name = name; st = tr.strips.new(name, int(keys[0][0]), act)
    if hasattr(st, "action_slot") and act.slots: st.action_slot = act.slots[0]
    st.blend_type = "COMBINE"; st.extrapolation = "NOTHING"
    return st
def place(root, segs):
    """segs: [(f, loc, rot_z)] — CONSTANT sakrashlar; loc None bo'lsa joy kalitlanmaydi."""
    for f, loc, rz in segs:
        if loc is not None: root.location = loc; root.keyframe_insert("location", frame=f)
        root.rotation_euler = (0, 0, R(rz)); root.keyframe_insert("rotation_euler", frame=f)
    interp(root, "CONSTANT")

mroot, meg, mmesh = load("meg", "Megan.fbx")
broot, bri, bmesh_ = load("bri", "Brian.fbx")
SIT = A_("Sitting_Idle_4.fbx", inplace=False)
DISB = A_("Sitting_Disbelief.fbx", inplace=False)
WALK = A_("Walking.fbx"); SNEAK = A_("Sneak_Walk_2.fbx")
SLEEP = A_("Laying_Sleeping.fbx", inplace=False); LIDLE = A_("Laying_Idle_2.fbx", inplace=False)
LGEST = A_("Laying_Hand_Gesture.fbx", inplace=False)
BREATH = A_("Breathing_Idle.fbx"); SHAKE = A_("Shaking_Head_No.fbx")

# --- avtobus ---
strip(meg, SIT, 1, BUSR[1]); strip(bri, SIT, 1, 567)
DIS0 = 568
strip(bri, DISB, DIS0, BUSR[1])
# --- kechki ko'cha: Brian oldinda yuradi, Megan 3.6 m orqada yashirinib ergashadi ---
F0, F1 = FOLLOW
BW_Y0 = 30.0; VW = 1.09 / 24.0; VS = 1.06 / 24.0
strip(bri, WALK, F0 - 12, F1 + 2); strip(meg, SNEAK, F0 - 12, F1 + 2, speed=0.55)
# --- yotoqxona ---
SL0 = S["clock"][0]
BRI_BED = RB + BEDC + V(0.0, 0.2, MT - 0.95)        # Laying_Sleeping / Hand_Gesture (Hips 1.06)
BRI_BED2 = RB + BEDC + V(0.0, 0.2, MT - 0.08)       # Laying_Idle_2 (Hips 0.11)
strip(bri, SLEEP, SL0, S["wake"][1]); strip(bri, LIDLE, S["show2"][0], S["pov"][1])
strip(bri, LGEST, S["shake"][0], S["yoq"][1]); strip(bri, LIDLE, S["final"][0], END)
MEG_BED = RB + BEDC + V(0.95, 0.25, 0.0)            # karavotning +X tomonida, -X ga (karavotga) qaraydi
strip(meg, BREATH, SL0, S["pov"][1]); strip(meg, SHAKE, S["shake"][0], S["yoq"][1]); strip(meg, BREATH, S["final"][0], END)

place(mroot, [(1, tuple(MEG_SEAT), 180), (F0, None, 180), (SL0, tuple(MEG_BED), -90)])
place(broot, [(1, tuple(BRI_SEAT), 180), (F0, None, 180), (SL0, tuple(BRI_BED), 0),
              (S["show2"][0], tuple(BRI_BED2), 0), (S["shake"][0], tuple(BRI_BED), 0), (S["final"][0], tuple(BRI_BED2), 0)])
# ko'chada yurish: root'ni yurish tezligida kalitla (oyoq sirpanmaydi)
for f in (F0, F1):
    broot.location = (WALK_X, BW_Y0 + VW * (f - F0), 0.15); broot.keyframe_insert("location", frame=f)
    mroot.location = (WALK_X + 1.4, BW_Y0 - 2.4 + VS * (f - F0), 0.15); mroot.keyframe_insert("location", frame=f)
for rt in (broot, mroot):
    for fc in fcurves(rt):
        if fc.data_path != "location": continue
        for k in fc.keyframe_points:
            if F0 <= k.co.x < F1: k.interpolation = "LINEAR"
# yotoqda: sneaker'lar ko'rpa ostidan chiqmasin
for m in bmesh_:
    if m.name.endswith(("Sneakers", "Shoes")): vis(m, [(1, F1)], recursive=False)

# --- qo'shimcha burilishlar (mo'ralash, orqaga tisarilish, egilish, uyg'onish) ---
a, b = S["hook"]; c_, d_ = S["seat"]
PEEK = (-8, -32, 14)                                  # Head: (pastga, o'ngga burilish, o'ngga qiyshayish)
additive(bri, "b_spine", "Spine2", [(1, (4, -6, 10)), (S["hide"][0] + 10, (2, -3, 6)), (S["curious"][0], (6, -8, 13)),
                                     (S["more"][1], (6, -8, 13)), (S["face"][0] + 8, (6, -8, 13)), (S["face"][0] + 22, (-14, 0, 0)),
                                     (S["slow"][1], (-14, 0, 0)), (S["give"][0] + 20, (6, 0, 0)), (S["trash"][0], (8, 0, 0)), (DIS0, (0, 0, 0))])
additive(bri, "b_head", "Head", [(1, (14, -28, 12)), (S["hide"][0] + 10, (10, -22, 10)), (S["curious"][0], (16, -34, 14)),
                                  (S["curious"][0] + 30, (18, -38, 20)), (S["more"][1], (16, -30, 12)), (S["face"][0] + 8, (10, -18, 6)),
                                  (S["face"][0] + 22, (-10, 0, 0)), (S["slow"][1], (-10, 0, 0)), (S["give"][0] + 20, (24, 0, 0)),
                                  (S["trash"][0], (24, 0, 0)), (DIS0, (0, 0, 0))])
additive(meg, "m_head", "Head", [(1, (22, 0, 0)), (S["hide"][0], (22, 0, 0)), (S["hide"][0] + 12, (18, 22, -6)),
                                  (S["curious"][1], (18, 22, -6)), (S["more"][0] + 20, (10, -25, 0)), (S["bus3"][1], (10, -25, 0)),
                                  (S["face"][0] + 15, (5, -30, 0)), (S["give"][1], (5, -30, 0)), (S["react"][1], (8, -25, 0))])
additive(meg, "m_spine", "Spine1", [(1, (8, 0, 0)), (S["hide"][0], (8, 0, 0)), (S["hide"][0] + 12, (10, 16, -8)),
                                     (S["curious"][1], (10, 16, -8)), (S["more"][0] + 20, (5, -8, 4)), (S["face"][0] + 15, (8, -18, 8)),
                                     (S["slow"][1], (8, -18, 8)), (S["give"][1], (6, -10, 4)), (S["react"][1], (2, 0, 0))])
additive(meg, "m_bend", "Spine", [(SL0, (6, 0, 0)), (S["wake"][0], (6, 0, 0)), (S["wake"][0] + 10, (25, 0, 0)),
                                   (S["show2"][0], (38, 0, 0)), (S["pov"][1], (38, 0, 0)), (S["shake"][0], (0, 0, 0)),
                                   (S["final"][0], (8, 0, 0)), (END, (8, 0, 0))])
additive(meg, "m_headbed", "Head", [(SL0, (25, 0, 0)), (S["wake"][0] + 10, (30, 0, 0)), (S["pov"][1], (30, 0, 0)),
                                     (S["shake"][0], (0, 0, 0)), (S["final"][0], (20, 0, 0)), (END, (20, 0, 0))])
WK = S["wake"][0] + 22
additive(bri, "b_wake", "Head", [(SL0, (0, 0, 0)), (WK, (0, 0, 0)), (WK + 4, (-18, 10, 0)), (WK + 10, (-12, 25, 0)),
                                  (S["wake"][1], (-15, 30, 0))])

# ======================================================================
# 5) TELEFON (erkin ob'ekt, har kadr kalitlanadi; qo'llar IK bilan unga yopishadi)
# ======================================================================
SCR = {"feed": (TD + "feed.png", True, 3.0), "baby": (TD + "g_baby.png", False, 1.0), "search": (TD + "search.png", False, 1.0),
       "trash": (TD + "g_trash.png", False, 1.0),
       "bed": ((TD + "g_bed.png") if os.path.exists(TD + "g_bed.png") else (TD + "g_trash.png"), False, 1.0)}
phone, scr = P.build_phone("phone", SCR)
gR = empty("gripR", (P.PW / 2 + 0.06, -0.035, -0.05), phone)   # bilak: telefonning o'ng chetidan tashqarida va orqasida
gL = empty("gripL", (-P.PW / 2 - 0.06, -0.035, -0.05), phone)  # (barmoqlar chetni orqadan ushlaydi, ekranni to'smaydi)
pc = empty("phone_c", (0, -0.01, -0.07), phone)

def child_of_bone(name, arm, bone, loc=(0, 0, 0)):
    e = empty(name); c = e.constraints.new("CHILD_OF"); c.target = arm; c.subtarget = "mixamorig:" + bone
    c.use_scale_x = c.use_scale_y = c.use_scale_z = False; c.inverse_matrix = Matrix.Identity(4)
    if any(loc): return empty(name + "_o", loc, e)
    return e
bHead = child_of_bone("bri_head", bri, "Head"); mHead = child_of_bone("meg_head", meg, "Head")
bNose = empty("bri_nose", (0, 0.052, 0.155), bHead); bFace = empty("bri_face", (0, 0.07, 0.11), bHead)
mFace = empty("meg_face", (0, 0.07, 0.11), mHead)
def wpos(o): return o.matrix_world.translation.copy()
def head_axes(e):
    m = e.matrix_world.to_3x3().normalized()
    return m.col[0], m.col[1], m.col[2]              # chap, tepa, old
def orient(normal, up):
    z = normal.normalized(); x = up.cross(z).normalized(); y = z.cross(x)
    return Matrix((x, y, z)).transposed().to_quaternion()
def fwd(root):
    return (Matrix.Rotation(root.rotation_euler.z, 3, "Z") @ V(0, -1, 0))

PKEYS = {}
def P_hold_meg(f):
    """Megan ko'krak oldida, ekran yuziga qaragan."""
    bpy.context.view_layer.update()
    h = wpos(mFace); fw = fwd(mroot)
    p = h + fw * 0.30 + V(0, 0, -0.30)
    return p, orient(h - p, fw + V(0, 0, 0.6))
def P_hold_bri(f):
    bpy.context.view_layer.update()
    sp = W(bri, "Spine2"); fw = fwd(broot); h = wpos(bFace)
    p = sp + fw * 0.34 + V(0, 0, -0.14)
    return p, orient(h - p, fw + V(0, 0, 0.6))
def slerp_pose(A, B, t):
    return A[0].lerp(B[0], t), A[1].slerp(B[1], t)
def phone_fn(f):
    sc.frame_set(f); bpy.context.view_layer.update()
    hm = P_hold_meg(f)
    if f < S["hide"][0]:
        return hm
    if f < S["more"][0]:                              # chetga (deraza tomonga) burilgan, ko'kragiga yaqin
        t = ease((f - S["hide"][0]) / 12)
        p_aw = hm[0] + V(0.12, -0.12, -0.04); q_aw = orient(wpos(mFace) - hm[0] + V(0.25, -0.1, 0.0), V(0.3, 0.4, 1.0))
        return slerp_pose(hm, (p_aw, q_aw), t)
    bh = wpos(bFace)
    if f < S["face"][0]:                              # Brian tomonga buriladi
        t = ease((f - S["more"][0]) / 30)
        p_aw = hm[0] + V(0.12, -0.12, -0.04); q_aw = orient(wpos(mFace) - hm[0] + V(0.25, -0.1, 0.0), V(0.3, 0.4, 1.0))
        p_to = hm[0] + V(-0.2, 0.02, 0.03); q_to = orient(bh - p_to, V(0, 0.3, 1))
        return slerp_pose((p_aw, q_aw), (p_to, q_to), t)
    l, u, fo = head_axes(bHead)
    if f < S["nose"][0]:                              # yuziga tiqiladi (5-10 sm)
        t = ease((f - S["face"][0]) / 18)
        p_to = hm[0] + V(-0.2, 0.02, 0.03); q_to = orient(bh - p_to, V(0, 0.3, 1))
        p_f = wpos(bNose) + fo * 0.07; q_f = orient(-fo, u)
        return slerp_pose((p_to, q_to), (p_f, q_f), t)
    if f < S["give"][0]:                              # burun bilan aylantirish: telefon tepaga-pastga yuradi
        n0 = S["nose"][0]; ff = f - n0
        per = 18.0 if f < S["slow"][0] else 40.0
        s = 0.045 * math.sin(2 * math.pi * ff / per) if f < S["slow"][0] else 0.045 * math.sin(2 * math.pi * ((S["slow"][0] - n0) / 18.0 + (f - S["slow"][0]) / per))
        p = wpos(bNose) + fo * (0.004 + P.PD / 2) + u * s
        return p, orient(-fo, u)
    hb = P_hold_bri(f)
    if f < S["give"][0] + 30:                         # Brian qo'liga o'tadi
        t = ease((f - S["give"][0]) / 30)
        p_n = wpos(bNose) + fo * 0.08; q_n = orient(-fo, u)
        return slerp_pose((p_n, q_n), hb, t)
    if f <= BUSR[1]:
        return hb
    if f <= FOLLOW[1]:
        return V(0, 0, -50), Quaternion()
    # --- yotoqxona ---
    if f < S["wake"][0]:
        return hm
    if f < S["show2"][0]:                             # chap qo'lda, ko'krak oldida
        return hm[0] + V(0, -0.12, -0.05), hm[1]
    bf = wpos(bFace)
    if f <= S["pov"][1]:                              # yotgan Brian yuziga tepadan
        t = ease((f - S["show2"][0]) / 14)
        p_up = bf + V(0.05, 0.0, 0.26); q_up = orient(V(0, 0, -1), V(0, 1, 0))
        return slerp_pose((hm[0] + V(0, -0.12, -0.05), hm[1]), (p_up, q_up), t)
    if f < S["final"][0]:
        return V(0, 0, -50), Quaternion()
    return hm
phone.rotation_mode = "QUATERNION"
for f in range(1, END + 1):
    p, q = phone_fn(f)
    phone.location = p; phone.rotation_quaternion = q
    phone.keyframe_insert("location", frame=f); phone.keyframe_insert("rotation_quaternion", frame=f)
interp(phone, "LINEAR"); cut_constant(phone)
# ekran holatlari (avval telefonning o'zi: vis() rekursiv, bolalar kalitlarini qayta yozadi)
vis(phone, [(1, BUSR[1]), (SL0 + 32, S["pov"][1]), S["final"]])
FEEDR = [(1, S["give"][1]), (SL0, S["wake"][1])]
vis(scr["feed"], FEEDR, False)
vis(scr["baby"], rng("baby"), False); vis(scr["search"], rng("search"), False)
vis(scr["trash"], rng("trash", "react") + rng("show2", "pov"), False); vis(scr["bed"], rng("final"), False)
vis(scr["off"], [(1, END)], False)
# lenta aylanishi: oddiy holatda sekin, burun kadrlarida telefon pastga yurganda tez
mp = scr["feed"].data.materials[0].node_tree.nodes["map"]
yy = 0.0
for f in range(1, END + 1):
    if S["nose"][0] <= f < S["give"][0]:
        n0 = S["nose"][0]; per = 18.0 if f < S["slow"][0] else 40.0
        yy += 0.006 * (1 if f < S["slow"][0] else 0.4) * (1 + math.sin(2 * math.pi * (f - n0) / per))
    elif f < S["hide"][0] or SL0 <= f:
        yy += 0.0012
    mp.inputs["Location"].default_value = (0, -yy, 0); mp.inputs["Location"].keyframe_insert("default_value", index=1, frame=f)

# ---------------- IK: qo'llar telefonga ----------------
def ik(arm, side, target, pole=None, pole_angle=-90, name=None):
    pb = arm.pose.bones[f"mixamorig:{side}ForeArm"]
    c = pb.constraints.new("IK"); c.name = name or f"ik_{target.name}"; c.target = target; c.chain_count = 2; c.use_tail = True
    if pole is not None: c.pole_target = pole; c.pole_angle = R(pole_angle)
    c.influence = 0.0
    hb = arm.pose.bones[f"mixamorig:{side}Hand"]
    d = hb.constraints.new("DAMPED_TRACK"); d.name = c.name + "_dt"; d.target = pc; d.track_axis = "TRACK_Y"; d.influence = 0.0
    return c, d
def pole_e(name, root, loc):
    return empty(name, loc, root)
mPoleR = pole_e("m_poleR", mroot, (-0.7, 0.35, 0.55)); mPoleL = pole_e("m_poleL", mroot, (0.7, 0.35, 0.55))
bPoleR = pole_e("b_poleR", broot, (-0.7, 0.35, 0.55)); bPoleL = pole_e("b_poleL", broot, (0.7, 0.35, 0.55))
pokeT = empty("pokeT")
mR = ik(meg, "Right", gR, mPoleR); mL = ik(meg, "Left", gL, mPoleL); mLn = ik(meg, "Left", gR, mPoleL, name="ik_noseL")
mPk = ik(meg, "Right", pokeT, mPoleR, name="ik_poke")
bR = ik(bri, "Right", gR, bPoleR); bL = ik(bri, "Left", gL, bPoleL)
# turtish nishoni: Brian yelkasi ustida tebranadi
for f in range(S["wake"][0], S["wake"][1] + 1):
    sc.frame_set(f)
    base = W(bri, "Spine2") + V(0.0, 0.0, 0.16)
    k = max(0.0, math.sin(2 * math.pi * (f - S["wake"][0]) / 9.0))
    pokeT.location = base + V(0.1 + 0.07 * (1 - k), 0, 0.04 * (1 - k)); pokeT.keyframe_insert("location", frame=f)
def ikeys(cons, pairs):
    """pairs: [(f, ta'sir)] — IK va DAMPED_TRACK ta'sir kalitlari (armaturaning aktiv harakatiga tushadi)."""
    for c in cons:
        for f, v in pairs:
            c.influence = v; c.keyframe_insert("influence", frame=f)
# ta'sir kalitlari: oxirida, additive() lardan keyin (aktiv harakat keyin almashtirilmasin)
F_FACE = S["face"][0]
ikeys(mR, [(1, 1), (F_FACE + 2, 1), (F_FACE + 10, 0), (BUSR[1], 0), (SL0, 1), (S["wake"][0] - 1, 1), (S["wake"][0], 0),
           (S["show2"][0], 0), (S["show2"][0] + 1, 1), (S["pov"][1], 1), (S["pov"][1] + 1, 0), (S["final"][0], 1), (END, 1)])
ikeys(mL, [(1, 1), (F_FACE + 2, 1), (F_FACE + 10, 0), (BUSR[1], 0), (SL0, 1), (S["pov"][1], 1), (S["pov"][1] + 1, 0),
           (S["final"][0], 1), (END, 1)])
ikeys(mLn, [(1, 0), (F_FACE + 2, 0), (F_FACE + 10, 1), (S["give"][0] + 18, 1), (S["give"][0] + 28, 0), (END, 0)])
ikeys(mPk, [(1, 0), (S["wake"][0] - 1, 0), (S["wake"][0], 1), (S["wake"][1], 1), (S["wake"][1] + 1, 0), (END, 0)])
ikeys(bR, [(1, 0), (S["give"][0] + 8, 0), (S["give"][0] + 24, 1), (BUSR[1], 1), (BUSR[1] + 1, 0), (END, 0)])
ikeys(bL, [(1, 0), (S["give"][0] + 8, 0), (S["give"][0] + 24, 1), (BUSR[1], 1), (BUSR[1] + 1, 0), (END, 0)])
for arm in (meg, bri):
    act = arm.animation_data.action
    if act and act.slots: arm.animation_data.action_slot = act.slots[0]
    for fc in mc._fcurves(act):
        for k in fc.keyframe_points:
            k.interpolation = "LINEAR"
            if int(k.co.x) in SHOT_ENDS or int(k.co.x) in (BUSR[1], S["pov"][1]): k.interpolation = "CONSTANT"

# ======================================================================
# 6) KAMERALAR
# ======================================================================
CAMS = {}
def camera(name, lens, fstop=None, clip=0.02):
    d = bpy.data.cameras.new(name); d.lens = lens; d.sensor_fit = "VERTICAL"; d.sensor_height = 24; d.clip_start = clip
    d.clip_end = 800
    c = bpy.data.objects.new(name, d); sc.collection.objects.link(c)
    if fstop: d.dof.use_dof = True; d.dof.aperture_fstop = fstop
    return c
_prev = {}
def look(c, f, pos, tgt, roll=0.0, focus=None):
    pos = Vector(pos); tgt = Vector(tgt); dd = (tgt - pos).normalized()
    if abs(dd.z) > 0.97:
        q = (Euler((0, 0, R(90))).to_quaternion() if dd.z < 0 else Euler((R(180), 0, R(90))).to_quaternion())
    else:
        q = dd.to_track_quat("-Z", "Y")
    if roll: q = q @ Euler((0, 0, R(roll))).to_quaternion()
    e = q.to_euler("XYZ", _prev[c.name]) if c.name in _prev else q.to_euler()
    _prev[c.name] = e.copy()
    c.location = pos; c.rotation_euler = e
    c.keyframe_insert("location", frame=f); c.keyframe_insert("rotation_euler", frame=f)
    if focus is not None and c.data.dof.use_dof:
        c.data.dof.focus_distance = max(0.03, (Vector(focus) - pos).length); c.data.keyframe_insert("dof.focus_distance", frame=f)
def shot(name, lens, fstop, fn, shake=0.0, seed=1, lens_keys=None, clip=0.02):
    a, b = S[name]; c = camera("cam_" + name, lens, fstop, clip); CAMS[name] = c
    rnd = random.Random(seed); n1 = V(0, 0, 0)
    for f in range(a, b + 1):
        t = (f - a) / max(1, b - a)
        sc.frame_set(f); bpy.context.view_layer.update()
        pos, tgt, foc, roll = fn(f, t)
        if shake:
            n1 = n1 * 0.7 + V(rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)) * 0.3
            k = shake if not callable(shake) else shake(t)
            pos = V(*pos) + n1 * k
        look(c, f, pos, tgt, roll=roll, focus=foc)
    if lens_keys:
        for ff, l in lens_keys: c.data.lens = l; c.data.keyframe_insert("lens", frame=a + ff)
    for fc in fcurves(c) + fcurves(c.data):
        for k in fc.keyframe_points: k.interpolation = "LINEAR"
    return c
def PHP(): return wpos(phone)
def PHN(): return phone.matrix_world.to_3x3() @ V(0, 0, 1)
def PHU(): return phone.matrix_world.to_3x3() @ V(0, 1, 0)
def MH(): return wpos(mFace)
def BH(): return wpos(bFace)
def decay(t): return (1 - t) ** 2

# 1 ILGAK: Megan o'ng yelkasi ustidan telefon ekrani; Brian boshi orqa fonda engashadi, fokus ekrandan Brian'ga o'tadi
def fn_hook(f, t):
    m = MH(); p = PHP()
    pos = lerp(m + V(0.17, -0.3, 0.2), m + V(0.12, -0.12, 0.08), ease(t))
    foc = p if t < 0.45 else lerp(p, BH(), ease((t - 0.45) / 0.35))
    return pos, lerp(p, (p + BH()) / 2, 0.25 * t), foc, 0
shot("hook", 30, 2.0, fn_hook, shake=0.004, seed=1)
# 2 yo'lak polidan, 16 mm: ikkalasi o'rindiqda, Brian mo'ralaydi; derazada ko'cha o'tadi
def fn_seat(f, t):
    tgt = (W(meg, "Hips") + W(bri, "Hips")) / 2 + V(0, 0, 0.28)
    pos = lerp(V(0.1, 3.3, FLOOR + 0.55), V(0.3, 2.75, FLOOR + 0.5), ease(t))
    return pos, tgt, BH(), -3 + 4 * t
shot("seat", 16, 2.8, fn_seat, shake=0.012, seed=2)
# 3 Megan yuziga yaqin, yondan ergashish: telefonni chetga buradi
def fn_hide(f, t):
    m = MH()
    pos = lerp(m + V(-0.12, 0.62, -0.06), m + V(0.12, 0.5, -0.04), ease(t))
    return pos, lerp(m, PHP(), 0.35) + V(0, 0, 0.02), m, 0
shot("hide", 40, 2.0, fn_hide, shake=0.006, seed=3)
# 4 Bu xato! tepadan crash zoom
def fn_xato(f, t):
    m = MH()
    pos = lerp(m + V(0.12, 1.15, 0.65), m + V(0.04, 0.42, 0.14), ease(min(1, t * 2.2)))
    return pos, m + V(0, 0, -0.03), m, 0
shot("xato", 18, 2.8, fn_xato, shake=lambda t: 0.03 * decay(t), seed=4, lens_keys=[(0, 18), (6, 34), (25, 38)])
# 5 Brian yuziga yaqin: ko'zi telefonda
def fn_cur(f, t):
    h = BH()
    pos = lerp(h + V(0.08, 0.62, 0.02), h + V(0.04, 0.42, 0.03), ease(t))
    return pos, h + V(0.02, 0, -0.02), h, 0
shot("curious", 50, 2.0, fn_cur, shake=0.003, seed=5)
# 6 aylanma o'rta plan: Megan telefonni Brian tomonga buradi
def fn_more(f, t):
    c = (W(meg, "Hips") + W(bri, "Hips")) / 2 + V(0, 0, 0.42)
    a_ = R(28 - 50 * ease(t)); r = 1.35 - 0.2 * t
    pos = c + V(r * math.sin(a_), r * math.cos(a_), 0.25 - 0.1 * t)
    return pos, c, PHP(), 0
shot("more", 26, 2.8, fn_more, shake=0.004, seed=6)
# 7 tashqaridan: avtobus ko'chada ketmoqda (kamera old-yonidan ko'tariladi)
def fn_bus3(f, t):
    pos = lerp(V(1.9, 10.5, 1.2), V(1.9, 12.0, 4.8), ease(t))
    return pos, lerp(V(0.2, 3.0, 1.6), V(0.0, 1.0, 1.2), t), V(0.6, 4.5, 1.6), 0
shot("bus3", 20, 5.6, fn_bus3, seed=7)
# 8 yondan push-in: telefon Brian yuziga tiqiladi, u orqaga tisariladi
def fn_face(f, t):
    h = BH()
    pos = lerp(h + V(-0.72, 0.72, 0.02), h + V(-0.5, 0.48, 0.0), ease(t))
    return pos, lerp(h, PHP(), 0.4), h, 0
shot("face", 30, 2.8, fn_face, shake=0.004, seed=8)
# 9 profil makro: ekran burunga tegib yuradi
def fn_nose(f, t):
    n = wpos(bNose)
    pos = lerp(n + V(-0.34, -0.02, 0.03), n + V(-0.25, -0.01, 0.02), ease(t))
    return pos, n + V(0.0, 0.0, 0.0), n, 0
shot("nose", 50, 4.0, fn_nose, shake=0.002, seed=9, clip=0.005)
# 10 Sekinroq: o'ta yaqin, juda sekin push-in
def fn_slow(f, t):
    n = wpos(bNose)
    pos = lerp(n + V(-0.15, -0.05, 0.035), n + V(-0.13, -0.045, 0.03), t)
    return pos, n + V(0.01, 0.0, -0.005), n, 0
shot("slow", 60, 5.6, fn_slow, seed=10, clip=0.005)
# 11 past burchak: telefon Brian qo'liga o'tadi
def fn_give(f, t):
    pos = lerp(V(0.55, 2.95, FLOOR + 0.25), V(0.62, 2.6, FLOOR + 0.35), ease(t))
    return pos, lerp(PHP(), (BH() + PHP()) / 2, 0.4), PHP(), 2
shot("give", 22, 2.8, fn_give, shake=0.006, seed=11)
# 12 Brian yelkasi ortidan: chaqaloqlik surati
def fn_baby(f, t):
    h = BH(); p = PHP(); n = PHN()
    hh = wpos(bHead)
    pos = lerp(hh + V(-0.2, -0.14, 0.24), p + n * 0.2 + V(-0.03, -0.01, 0.02), ease(t))
    return pos, p, p, 0
shot("baby", 35, 2.8, fn_baby, shake=0.003, seed=12)
# 13 qidiruv tarixi: yonlama siljish
def fn_search(f, t):
    p = PHP(); n = PHN(); x = phone.matrix_world.to_3x3() @ V(1, 0, 0)
    pos = p + n * 0.21 + x * lerp(-0.07, 0.05, t) + PHU() * 0.01
    return pos, p, p, 0
shot("search", 40, 4.0, fn_search, seed=13)
# 14 axlat surati: push-in
def fn_trash(f, t):
    p = PHP(); n = PHN()
    pos = p + n * lerp(0.26, 0.17, ease(t)) + PHU() * 0.01
    return pos, p, p, 0
shot("trash", 40, 4.0, fn_trash, seed=14)
# 15 Brian yuzi: hayrat (boshini orqaga tashlaydi), crash zoom
def fn_react(f, t):
    h = BH()
    pos = lerp(h + V(0.12, 0.95, 0.05), h + V(0.05, 0.5, 0.05), ease(min(1, t * 2.5)))
    return pos, h, h, 0
shot("react", 22, 2.8, fn_react, shake=lambda t: 0.025 * decay(t), seed=15, lens_keys=[(0, 22), (6, 42), (21, 46)])
# 16 kechki ko'cha: oldinda Brian, orqada yashirin Megan; kamera orqaga chekinadi
def fn_follow(f, t):
    hb = W(bri, "Hips")
    pos = V(WALK_X - 0.9, hb.y + 3.3 - 0.4 * t, 0.15 + 0.5)
    return pos, (hb + W(meg, "Hips")) / 2 + V(0, 0, 0.35), hb, -3
shot("follow", 18, 2.8, fn_follow, shake=0.01, seed=16)
# 17 soat 03:00 ga push-in
CLK = RB + CLOCK_L + V(0, 0, 0.05)
cdir = Matrix.Rotation(R(25), 3, "Z") @ V(0, -1, 0)
def fn_clock(f, t):
    pos = CLK + cdir * lerp(0.55, 0.2, ease(t)) + V(-0.05, 0, 0.06 - 0.03 * t)
    return pos, CLK, CLK, 0
shot("clock", 45, 2.8, fn_clock, seed=17)
# 18 burchakda Megan, yuzi telefon nurida
def fn_corner(f, t):
    m = MH()
    pos = lerp(m + V(-0.95, -0.35, -0.45), m + V(-0.72, -0.25, -0.38), ease(t))
    return pos, m + V(0, 0, -0.06), m, 0
shot("corner", 28, 2.2, fn_corner, shake=0.003, seed=18)
# 19 tepadan: Megan turtadi, Brian uyg'onadi
def fn_wake(f, t):
    c = W(bri, "Spine2", None)
    a_ = R(-20 + 30 * t)
    pos = c + V(0.35 * math.cos(a_), 0.35 * math.sin(a_), 1.45)
    return pos, c + V(0.12, 0.05, 0), c, 0
shot("wake", 22, 4.0, fn_wake, seed=19)
# 20 yotgan Brian yuziga telefon tiqiladi, nur yuzini yoritadi
def fn_show2(f, t):
    h = BH()
    pos = lerp(h + V(-0.62, -0.1, 0.12), h + V(-0.5, -0.06, 0.12), ease(t))
    return pos, lerp(h, PHP(), 0.5), h, 0
shot("show2", 30, 2.8, fn_show2, shake=0.003, seed=20)
# 21 Brian ko'zidan: ekranda yana axlat qopi
def fn_pov(f, t):
    h = BH(); p = PHP()
    pos = lerp(h + V(0.0, -0.02, 0.07), h + V(0.0, -0.01, 0.11), ease(t))
    return pos, p, p, 0
shot("pov", 32, 4.0, fn_pov, seed=21, clip=0.005)
# 22 past burchakdan aylanma: Brian qo'l silkitadi, Megan boshini chayqaydi
def fn_shake(f, t):
    m = MH(); bh = BH()
    pos = lerp(RB + V(-2.0, 0.75, 1.42), RB + V(-1.95, 1.05, 1.32), ease(t))     # karavotning narigi tomonidan: oldinda Brian, orqada Megan
    return pos, lerp(m, bh, 0.45), m, 0
shot("shake", 18, 3.2, fn_shake, shake=0.004, seed=22)
# 23 Yo'q! crash zoom
def fn_yoq(f, t):
    m = MH(); fw = fwd(mroot)
    pos = m + fw * lerp(1.15, 0.45, ease(min(1, t * 2.5))) + V(0, -0.15, -0.1)
    return pos, m, m, 0
shot("yoq", 20, 2.8, fn_yoq, shake=lambda t: 0.03 * decay(t), seed=23, lens_keys=[(0, 20), (5, 38), (19, 42)])
# 24 ekrandagi surat -> orqaga chekinib haqiqiy karavot ochiladi
def fn_final(f, t):
    p = PHP(); n = PHN(); m = MH(); bc = wpos(BAG) + V(0.25, 0.15, 0.05)
    u = PHU(); k = ease(max(0, min(1, (t - 0.18) * 1.5)))         # ekranda surat -> kamera tepaga ko'tarilib haqiqiy karavotni ochadi
    pos = p + n * lerp(0.11, 0.3, k) + u * lerp(0.0, 0.3, k) + V(0, 0, 0.12 * k)
    return pos, lerp(p, bc, k), lerp(p, bc, k), 0
shot("final", 32, 2.8, fn_final, seed=24, lens_keys=[(0, 34), (10, 34), (36, 22)])

for f, n in SHOTS:
    m = sc.timeline_markers.new(n, frame=f); m.camera = CAMS[n]
sc.camera = CAMS["hook"]
vis(BAG, [S["final"]])
vis(bus, [BUSR])
for o in bus.children_recursive:                     # boolean kesuvchilar hech qachon ko'rinmasin (vis() ularni ham yoqib yuborgan edi)
    if o.name.startswith("cut"):
        o.animation_data_clear(); o.hide_render = True

# ======================================================================
# 7) YORUG'LIK
# ======================================================================
w = bpy.data.worlds.new("hdri"); sc.world = w; w.use_nodes = True
N = w.node_tree.nodes; L = w.node_tree.links
env = N.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(PH + "kloofendal_48d_partly_cloudy_puresky.hdr")
mpw = N.new("ShaderNodeMapping"); tcw = N.new("ShaderNodeTexCoord"); mpw.inputs["Rotation"].default_value = (0, 0, R(200))
L.new(tcw.outputs["Generated"], mpw.inputs[0]); L.new(mpw.outputs[0], env.inputs[0])
tint = N.new("ShaderNodeMix"); tint.data_type = "RGBA"; tint.blend_type = "MULTIPLY"; tint.inputs["Factor"].default_value = 1.0
L.new(env.outputs[0], tint.inputs[6]); L.new(tint.outputs[2], N["Background"].inputs[0])
bgn = N["Background"]
def wkey(f, col, st):
    tint.inputs[7].default_value = (*col, 1); tint.inputs[7].keyframe_insert("default_value", frame=f)
    bgn.inputs[1].default_value = st; bgn.inputs[1].keyframe_insert("default_value", frame=f)
wkey(1, (1, 1, 1), 1.0); wkey(FOLLOW[0], (1.0, 0.55, 0.35), 0.35); wkey(SL0, (0.15, 0.25, 0.6), 0.02)
interp(w.node_tree, "CONSTANT")
def lkeys(l, pairs, path="energy"):
    for f, e in pairs: setattr(l.data, path, e); l.data.keyframe_insert(path, frame=f)
    interp(l.data, "CONSTANT")
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sc.collection.objects.link(sun)
sun.data.angle = R(1.5)
sun.rotation_euler = (R(50), 0, R(140)); sun.keyframe_insert("rotation_euler", frame=1)
sun.rotation_euler = (R(80), 0, R(205)); sun.keyframe_insert("rotation_euler", frame=FOLLOW[0])
interp(sun, "CONSTANT")
lkeys(sun, [(1, 3.0), (FOLLOW[0], 2.2), (SL0, 0.0)])
sun.data.color = (1.0, 0.94, 0.84); sun.data.keyframe_insert("color", frame=1)
sun.data.color = (1.0, 0.55, 0.28); sun.data.keyframe_insert("color", frame=FOLLOW[0]); interp(sun.data, "CONSTANT")
# kechqurun derazalar yonadi
wl = win_lit.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
wl.default_value = 0.0; wl.keyframe_insert("default_value", frame=1)
wl.default_value = 3.0; wl.keyframe_insert("default_value", frame=FOLLOW[0]); interp(win_lit.node_tree, "CONSTANT")
def area(name, loc, size, col, pairs, target=None, cam_vis=False):
    l = bpy.data.objects.new(name, bpy.data.lights.new(name, "AREA")); sc.collection.objects.link(l)
    l.data.size = size; l.data.color = col; l.location = loc; l.visible_camera = cam_vis
    if target is not None:
        tc = l.constraints.new("TRACK_TO"); tc.target = target; tc.track_axis = "TRACK_NEGATIVE_Z"; tc.up_axis = "UP_Y"
    lkeys(l, pairs); return l
def on(ranges, e):
    k = [(1, 0)]
    for a_, b_ in ranges: k += [(a_, e), (b_ + 1, 0)]
    return k
seatT = empty("seatT", (0.72, SEAT_Y, 1.45))
area("bus_face", (0.6, 3.3, 2.3), 1.2, (1.0, 0.95, 0.9), on([BUSR], 45.0), target=seatT)
area("bus_win", (1.9, 1.2, 1.9), 1.5, (0.85, 0.92, 1.0), on([BUSR], 60.0), target=seatT)
# yotoqxona: oy nuri derazadan, xona to'ldiruvchi, telefon nuri (yuzlarga), soat qizil nuri
bedT = empty("bedT", tuple(RB + BEDC + V(0.2, 0.3, 0.7)))
area("moon_key", tuple(RB + V(0.6, RY0 + 0.15, 2.0)), 1.0, (0.5, 0.62, 1.0), on([BED], 70.0), target=bedT)
area("room_fill", tuple(RB + V(0.2, 0.2, 2.5)), 2.0, (0.35, 0.45, 0.85), on([BED], 5.0), target=bedT)
pl = bpy.data.objects.new("phone_glow", bpy.data.lights.new("phone_glow", "AREA")); sc.collection.objects.link(pl)
pl.data.size = 0.07; pl.data.color = (0.75, 0.85, 1.0); pl.parent = phone; pl.location = (0, 0, 0.02); pl.visible_camera = False
pl.rotation_euler = (R(180), 0, 0)
pl.data.shape = "RECTANGLE"; pl.data.size, pl.data.size_y = 0.07, 0.15
pl_en = [(1, 0.6), (FOLLOW[0], 0.0), (SL0, 0.0), (S["corner"][0], 2.5), (S["final"][0], 1.5)]
# lightning AREA yo'nalishi -Z: telefon ekrani +Z tomonda; 180° burilgan
lkeys(pl, pl_en)
cg = bpy.data.objects.new("clock_glow", bpy.data.lights.new("clock_glow", "POINT")); sc.collection.objects.link(cg)
cg.location = RB + CLOCK_L + V(0, -0.12, 0.06); cg.data.color = (1.0, 0.1, 0.05); cg.data.shadow_soft_size = 0.03; cg.visible_camera = False
lkeys(cg, on([BED], 0.25))
# kechki ko'cha: chiroq ustunlari yoniq
for i, lp in enumerate(LAMPS):
    if lp.location.x < 0 or abs(lp.location.y - BW_Y0) > 40: continue
    ll = bpy.data.objects.new("lamp_l", bpy.data.lights.new("lamp_l", "POINT")); sc.collection.objects.link(ll)
    ll.parent = STREET; ll.location = lp.location + V(-0.9, 0, 6.0); ll.data.color = (1.0, 0.7, 0.4); ll.visible_camera = False
    ll.data.shadow_soft_size = 0.2; lkeys(ll, on([FOLLOW], 300.0))

# ======================================================================
# 8) RENDER
# ======================================================================
r = sc.render
r.engine = "CYCLES"; sc.cycles.device = "CPU"
sc.cycles.samples = int(os.environ.get("SAMPLES", 8)); sc.cycles.use_adaptive_sampling = True
sc.cycles.use_denoising = True; sc.cycles.max_bounces = 4; sc.cycles.transparent_max_bounces = 12
sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
sc.cycles.light_sampling_threshold = 0.02
r.use_motion_blur = True; r.motion_blur_shutter = 0.5; r.motion_blur_position = "START"
r.resolution_x, r.resolution_y = 1080, 1920; r.resolution_percentage = int(os.environ.get("PCT", 40))
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Punchy"; sc.view_settings.exposure = float(os.environ.get("EXPO", -0.2))
r.image_settings.file_format = "PNG"; r.filepath = OUT
r.use_persistent_data = False
r.use_overwrite = False; r.use_placeholder = True

if PHOTO:
    # Megan telefonidagi "surat": Brian axlat qopi yonida uxlayotgani (oxirgi kadrdagi ko'rinish, telefon chirog'i bilan)
    fph = S["final"][0] + 20; sc.frame_set(fph); bpy.context.view_layer.update()
    m = MH(); bc = W(bri, "Spine2") + V(-0.2, 0.15, 0.0)
    c = camera("cam_photo", 26, None); sc.camera = c
    look(c, fph, m + fwd(mroot) * 0.15 + V(0, 0, 0.1), bc)
    for mk in list(sc.timeline_markers): sc.timeline_markers.remove(mk)
    sc.camera = c
    for o in [phone] + list(phone.children_recursive) + mmesh: o.hide_render = True
    for fc in fcurves(phone): pass
    fl = bpy.data.objects.new("flash", bpy.data.lights.new("flash", "AREA")); sc.collection.objects.link(fl)
    fl.data.size = 0.1; fl.data.energy = 25; fl.location = c.location; fl.rotation_euler = c.rotation_euler; fl.visible_camera = False
    BAG.hide_render = False
    r.resolution_x, r.resolution_y = 540, 1170; r.resolution_percentage = 100; sc.cycles.samples = 32
    r.filepath = TD + "bed.png"; r.use_overwrite = True
    # vis() kalitlari hide_render ni qayta yozmasin: kalitlarni o'chiramiz
    for o in [phone] + list(phone.children_recursive) + mmesh + [BAG]:
        if o.animation_data and o.animation_data.action:
            for fc in list(mc._fcurves(o.animation_data.action)):
                if fc.data_path == "hide_render": mc._channelbag_remove(o.animation_data.action, fc)
    for o in [phone] + list(phone.children_recursive) + mmesh: o.hide_render = True
    BAG.hide_render = False
    bpy.ops.render.render(write_still=True)
    sys.exit(0)
if os.environ.get("SAVE"):
    bpy.ops.wm.save_as_mainfile(filepath=os.environ["SAVE"])
if "--render" in sys.argv:
    fs = os.environ.get("FRAMES")
    if fs:
        os.makedirs(OUT, exist_ok=True)
        for f in map(int, fs.split(",")):
            sc.frame_set(f); r.filepath = f"{OUT}test_{f:04d}.png"; r.use_overwrite = True; bpy.ops.render.render(write_still=True)
    else:
        a, b = map(int, os.environ.get("RANGE", f"1,{END}").split(","))
        sc.frame_start, sc.frame_end = a, b
        bpy.ops.render.render(animation=True)
