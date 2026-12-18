# Avtobusga ulgurmaslik — Zack D. Films uslubida 32.5 s video (781 kadr, 24 fps, 9:16).
# Ovoz matni (Whisper) STORYBOARD.md da; 15 ta qisqa kadr, har kadrda kamera harakatda.
# Asos: zack_test/scene3.py + mixchar.py; yordamchilar kino/kino.py dan.
# Assetlar: zack_test/tools/get_avtobus.sh
# Render: OUT=/tmp/claude-0/frames/ SAMPLES=8 PCT=40 /tmp/claude-0/bvenv/bin/python -I zack_test/avtobus/avtobus.py --render
# Sinov:  FRAMES=20,120,250,520,580 PCT=35 OUT=/tmp/claude-0/test/ ... --render
#
# Dunyo: ko'cha Y o'qi bo'ylab (yo'l x -6.5..6.5), o'ng trotuar x 6.6..11, binolar x >= 11.5 (chapda nosimmetrik).
# Avtobus o'ng (tashqi) polosada x = 4.9, old tomoni +Y. Bekat A: y = 0, bekat B: y = 140 (o'ng trotuarda).
import bpy, math, sys, os, random, bmesh
HERE = os.path.dirname(os.path.abspath(__file__))
ZT = os.path.dirname(HERE)
sys.path.insert(0, ZT); sys.path.insert(0, HERE)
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
END = 781
sc.frame_start, sc.frame_end = 1, END

# ---------------- kadrlar (ovoz so'zlariga bog'langan, STORYBOARD.md) ----------------
SHOTS = [(1, "hook"), (56, "leave"), (90, "slow"), (149, "fake"), (197, "xato"), (223, "mirror"), (287, "drone"),
         (320, "run"), (372, "nolook"), (409, "arrive"), (486, "stretch"), (558, "drive"), (611, "strand"),
         (652, "nomirror"), (694, "final")]
S = {}
for i, (f, n) in enumerate(SHOTS):
    S[n] = (f, (SHOTS[i + 1][0] - 1) if i + 1 < len(SHOTS) else END)
def rng(*names): return [S[n] for n in names]
SHOT_ENDS = [b for a, b in S.values()]

# ---------------- yordamchilar ----------------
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

def cut_constant(idb):
    """Kadr oxiridagi kalitlar CONSTANT: keyingi kadrga sakrash motion blur'da chiziq bermasin."""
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

def mat(name, col, rough=0.5, metal=0.0, emit=0.0, alpha=1.0, coat=0.0, emit_col=None, spec=0.5):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal; b.inputs["Alpha"].default_value = alpha
    b.inputs["Coat Weight"].default_value = coat; b.inputs["Specular IOR Level"].default_value = spec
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

def cyl(name, r, depth, loc, m, rot=(0, 0, 0), parent=None, verts=24):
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

def instance_of(src_root, loc, rot_z=0.0, scale=1.0):
    """Mesh ma'lumotini ulashgan nusxa (daraxtlar: 1.7M vertex bir marta xotirada)."""
    r = empty(src_root.name + "_i", loc); r.rotation_euler.z = R(rot_z); r.scale = (scale,) * 3
    for c in src_root.children:
        n = c.copy(); sc.collection.objects.link(n); n.parent = r
    return r

def area(name, loc, size, col, energy, target=None, cam_vis=False):
    l = bpy.data.objects.new(name, bpy.data.lights.new(name, "AREA")); sc.collection.objects.link(l)
    l.data.size = size; l.data.color = col; l.location = loc; l.data.energy = energy
    l.visible_camera = cam_vis
    if target is not None:
        t = l.constraints.new("TRACK_TO"); t.target = target; t.track_axis = "TRACK_NEGATIVE_Z"; t.up_axis = "UP_Y"
    return l

def ease(t): return t * t * (3 - 2 * t)
def V(*a): return Vector(a)
def lerp(a, b, t): return a + (b - a) * t

# ======================================================================
# 1) KO'CHA
# ======================================================================
Y0, Y1 = -140.0, 320.0
YC, YL = (Y0 + Y1) / 2, Y1 - Y0
asph = pbr("asphalt", "asphalt_02", 0.22)
pave = pbr("pavement", "concrete_pavement", 0.45)
curb_m = pbr("curb", "concrete_pavement", 1.2, tint=(0.8, 0.8, 0.78))
plane("road", (13.2, YL), (0, YC, 0), asph)
plane("ground_far", (400, 900), (0, YC, -0.02), mat("ground_far", (0.18, 0.17, 0.16), 0.9))
for sx in (-1, 1):
    box("walk", (4.4, YL, 0.15), (sx * 8.8, YC, 0.075), pave)
    box("curb", (0.22, YL, 0.16), (sx * 6.62, YC, 0.08), curb_m)
paint = mat("paint", (0.85, 0.85, 0.82), 0.55)
paint_y = mat("paint_y", (0.9, 0.7, 0.1), 0.55)
box("center_line_a", (0.12, YL, 0.006), (-0.1, YC, 0.003), paint)
box("center_line_b", (0.12, YL, 0.006), (0.1, YC, 0.003), paint)
for sx in (-1, 1):
    box("edge_line", (0.15, YL, 0.006), (sx * 6.25, YC, 0.003), paint)
    for y in range(int(Y0), int(Y1), 9):
        box("lane_dash", (0.13, 3.0, 0.006), (sx * 3.2, y, 0.003), paint)
# piyodalar o'tish joyi
for i in range(9):
    box("zebra", (0.6, 3.6, 0.007), (-5.6 + i * 1.4, 64.0, 0.0035), paint)
# bekat zonasi (sariq yozuvsiz chiziqlar)
for yb in (0.0, 140.0):
    for dy in (-9, 9):
        box("bus_zone_end", (1.9, 0.15, 0.006), (5.3, yb + dy, 0.003), paint_y)
    box("bus_zone", (0.15, 18.0, 0.006), (4.35, yb, 0.003), paint_y)

# --- binolar (bmesh: blok + derazalar + do'kon vitrinalari + karniz) ---
facades = [pbr("fac_beige", "beige_wall_001", 0.5), pbr("fac_brick", "red_brick_03", 0.4),
           pbr("fac_tiles", "rectangular_facade_tiles", 0.35), pbr("fac_plaster", "grey_plaster_02", 0.5, tint=(1.0, 0.92, 0.8)),
           pbr("fac_plaster2", "painted_plaster_wall", 0.5, tint=(0.75, 0.85, 0.95))]
glass_m = mat("win_glass", (0.05, 0.07, 0.09), 0.04, spec=1.0)
frame_w = mat("win_frame", (0.85, 0.85, 0.83), 0.4)
frame_d = mat("win_frame_d", (0.08, 0.08, 0.09), 0.35, metal=0.6)
shop_m = mat("shop_in", (1.0, 0.82, 0.6), 0.3, emit=2.2, emit_col=(1.0, 0.85, 0.65))
shopglass = mat("shop_glass", (0.05, 0.06, 0.07), 0.03, spec=1.0, alpha=1.0)
awn_cols = [mat(f"awning{i}", c, 0.7) for i, c in enumerate([(0.55, 0.06, 0.05), (0.05, 0.25, 0.12), (0.08, 0.12, 0.35), (0.6, 0.4, 0.08)])]
corn_m = mat("cornice", (0.75, 0.73, 0.7), 0.6)

def add_cube(bm, center, size, mi, layer):
    M = Matrix.Translation(Vector(center)) @ Matrix.Diagonal((*size, 1.0))
    res = bmesh.ops.create_cube(bm, size=1.0, matrix=M)
    fs = {f for v in res["verts"] for f in v.link_faces}
    for f in fs: f.material_index = mi

def building(side, y0, w, h, fmat, awn):
    """side=+1: o'ng tomon (fasad x=11.5, -X ga qaraydi)."""
    bm = bmesh.new()
    X0 = side * 11.5; D = 14.0
    xc = side * (11.5 + D / 2)
    add_cube(bm, (xc, y0 + w / 2, h / 2), (D, w, h), 0, None)
    out = -side                                   # fasaddan tashqariga (yo'l tomonga) yo'nalish
    fx = X0 + out * 0.0
    # karniz
    add_cube(bm, (X0 + out * 0.15, y0 + w / 2, h - 0.25), (0.3, w + 0.1, 0.5), 3, None)
    add_cube(bm, (X0 + out * 0.08, y0 + w / 2, 4.25), (0.16, w, 0.25), 3, None)
    # do'kon vitrinasi
    add_cube(bm, (X0 + out * 0.02, y0 + w / 2, 2.0), (0.04, w - 1.2, 2.8), 4, None)       # ichki nur (emissiya)
    add_cube(bm, (X0 + out * 0.05, y0 + w / 2, 2.0), (0.02, w - 1.2, 2.8), 5, None)       # vitrina oynasi
    for k in range(int((w - 1.2) / 2.2) + 1):
        yy = y0 + 0.6 + k * (w - 1.2) / max(1, int((w - 1.2) / 2.2))
        add_cube(bm, (X0 + out * 0.08, yy, 2.0), (0.1, 0.1, 2.85), 2, None)
    add_cube(bm, (X0 + out * 0.08, y0 + w / 2, 3.45), (0.1, w - 1.2, 0.12), 2, None)
    # soyabon
    add_cube(bm, (X0 + out * 0.6, y0 + w / 2, 3.65), (1.1, w - 1.6, 0.06), 6, None)
    # yuqori qavat derazalari
    ncol = max(1, int((w - 1.0) / 2.6))
    step = (w - 1.0) / ncol
    nfl = int((h - 4.8) / 3.1)
    for fl in range(nfl):
        zc = 4.6 + fl * 3.1 + 1.45
        for c in range(ncol):
            yc = y0 + 0.5 + step * (c + 0.5)
            add_cube(bm, (X0 + out * 0.01, yc, zc), (0.03, 1.25, 1.65), 1, None)            # oyna
            add_cube(bm, (X0 + out * 0.06, yc, zc - 0.88), (0.14, 1.45, 0.1), 2, None)      # tokcha
            add_cube(bm, (X0 + out * 0.04, yc, zc + 0.86), (0.08, 1.4, 0.08), 2, None)
            for dy in (-0.66, 0.0, 0.66):
                add_cube(bm, (X0 + out * 0.04, yc + dy, zc), (0.07, 0.06, 1.7), 2, None)
    me = bpy.data.meshes.new("bld"); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("bld", me); sc.collection.objects.link(o)
    for m in (fmat, glass_m, frame_w if random.random() < 0.6 else frame_d, corn_m, shop_m, shopglass, awn):
        me.materials.append(m)
    return o

for side in (1, -1):
    y = Y0 + random.uniform(0, 5)
    while y < Y1:
        w = random.choice([10.0, 12.0, 14.0, 16.0, 18.0]); h = random.choice([11.0, 14.0, 17.0, 20.0, 23.0])
        building(side, y, w, h, random.choice(facades), random.choice(awn_cols))
        y += w + random.choice([0.0, 0.0, 0.4])

# --- ko'cha jihozlari: chiroqlar, daraxtlar (faqat chap trotuarda: o'ngda avtobus o'tadi), gidrant, axlat qutisi ---
lamp_src = import_gltf(PH + "street_lamp_01/street_lamp_01.gltf", (0, 0, -500))
for y in range(int(Y0) + 6, int(Y1), 24):
    for sx in (-1, 1):
        instance_of(lamp_src, (sx * 7.3, y + (12 if sx < 0 else 0), 0.15), 0, 1.5)
tree_src = import_gltf(PH + "tree_small_02/tree_small_02.gltf", (0, 0, -520))
for y in range(int(Y0) + 3, int(Y1), 13):
    instance_of(tree_src, (-7.6 + random.uniform(-0.2, 0.2), y + random.uniform(-1.5, 1.5), 0.15), random.uniform(0, 360), random.uniform(1.05, 1.3))
hyd = import_gltf(PH + "fire_hydrant/fire_hydrant.gltf", (0, 0, -540))
can = import_gltf(PH + "metal_trash_can/metal_trash_can.gltf", (0, 0, -560))
plb = import_gltf(PH + "planter_box_01/planter_box_01.gltf", (0, 0, -580))
for y in range(int(Y0) + 10, int(Y1), 37):
    instance_of(hyd, (7.2, y, 0.15), 90, 0.6)
for y in range(int(Y0) + 20, int(Y1), 29):
    if all(abs(y - yb) > 6 for yb in (0, 140)):
        instance_of(can, (10.9, y, 0.15), 90, 0.75)
        instance_of(plb, (10.95, y + 3.0, 0.15), 90, 1.6)
        instance_of(can, (-10.9, y + 9, 0.15), -90, 0.75)

# --- bekatlar (BlenderKit "Taiwan Bus Station"): uzunligi Y bo'ylab, ochiq tomoni yo'lga (-X) ---
SHELTER_ROT = float(os.environ.get("SHELTER_ROT", -90))
STOP_A, STOP_B = 0.0, 140.0
for yb in (STOP_A, STOP_B):
    import_gltf(BK + "ea490077_u.glb", (10.3, yb, 0.15), SHELTER_ROT, 1.0)

# ======================================================================
# 2) AVTOBUS (BlenderKit Neoplan Skyliner, old tomoni +Y, haydovchi chapda x<0)
# ======================================================================
import bus_build as bb
bus, _wheels = bb.build_bus("BUS")
BUS_X, BUS_Z = 4.9, 0.0
def rod(name, p0, p1, r, m, parent):
    """p0 -> p1 silindr (avtobus mahalliy)."""
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0
    o = cyl(name, r, d.length, tuple((p0 + p1) / 2), m, parent=parent, verts=12)
    o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("Z", "Y")
    return o
# o'ng ko'zgu (oldinga cho'zilgan "quloq"): bo'sh ob'ekt avtobusga bog'langan, burilishi kadrga qarab
mir_m = mat("mirror", (0.95, 0.95, 0.95), 0.01, metal=1.0)
mir_h = mat("mirror_housing", (0.03, 0.03, 0.035), 0.35)
MIR_L = V(1.72, 6.42, 2.2)                        # avtobus mahalliy koordinatasi
mir = empty("mirror_rig", tuple(MIR_L)); mir.parent = bus
box("mir_glass", (0.025, 0.36, 0.56), (0.03, 0, 0), mir_m, parent=mir)       # oyna yuzi +X (mahalliy)
box("mir_house", (0.09, 0.42, 0.62), (-0.025, 0, 0), mir_h, parent=mir, bevel=0.03)
rod("mir_arm", (1.1, 5.98, 2.92), (1.55, 6.3, 2.75), 0.025, mir_h, bus)
rod("mir_arm2", (1.55, 6.3, 2.75), (1.7, 6.4, 2.47), 0.025, mir_h, bus)
mirL = empty("mirror_rigL", (-1.72, 6.42, 2.2)); mirL.parent = bus
box("mirL_glass", (0.025, 0.3, 0.46), (-0.03, 0, 0), mir_m, parent=mirL)
box("mirL_house", (0.09, 0.36, 0.52), (0.025, 0, 0), mir_h, parent=mirL, bevel=0.03)
mirL.rotation_euler.z = R(-30)
rod("mirL_arm", (-1.1, 5.98, 2.92), (-1.55, 6.3, 2.75), 0.025, mir_h, bus)
rod("mirL_arm2", (-1.55, 6.3, 2.75), (-1.7, 6.4, 2.47), 0.025, mir_h, bus)
area("bus_interior", (0, 0, 2.9), 2.0, (1.0, 0.95, 0.88), 60.0).parent = bus
cabT = empty("cabT", tuple(bb.DRIVER_SEAT_HIPS + V(0, 0, 0.6))); cabT.parent = bus
area("cab_face", tuple(bb.DRIVER_SEAT_HIPS + V(0.5, 0.9, 1.2)), 0.6, (1.0, 0.93, 0.85), 25.0, target=cabT).parent = bus

# avtobus harakati: har kadr kaliti (kadrlar orasida sakraydi)
def bus_y(f):
    t = lambda a: (f - S[a][0]) / 24.0
    if f <= S["hook"][1]: return 6.0
    if f <= S["leave"][1]: return 6.0 + 2.0 * t("leave") + 1.75 * t("leave") ** 2
    if f <= S["fake"][1]: return 260.0                       # ko'rinmaydi (oldinda ketib qolgan)
    if f <= S["xato"][1]: return 34.0 + 6.0 * t("xato")
    if f <= S["mirror"][1]: return 60.0 + 4.0 * t("mirror")
    if f <= S["drone"][1]: return 58.0 + 6.0 * t("drone")
    if f <= S["run"][1]: return 260.0
    if f <= S["nolook"][1]: return 80.0 - 1.2 + 5.92 * t("nolook")
    if f <= S["arrive"][1]: return 84.0 + 6.0 * t("arrive")
    if f <= S["stretch"][1]:
        T = (S["stretch"][1] - 10 - S["stretch"][0]) / 24.0; u = min(t("stretch"), T)
        return 134.5 - 0.5 * (2 * 18.0 / T ** 2) * (T - u) ** 2              # 18 m sekinlashib to'xtaydi
    if f <= S["drive"][1]: return 134.5 + 1.2 * t("drive") + 1.6 * t("drive") ** 2
    if f <= S["strand"][1]: return 146.0 + 6.0 * t("strand") + 1.5 * t("strand") ** 2
    if f <= S["nomirror"][1]: return 152.0 + 6.0 * t("nomirror")
    return 300.0
def bus_pos(f): return V(BUS_X, bus_y(f), BUS_Z)
for f in range(1, END + 1):
    key(bus, f, loc=tuple(bus_pos(f)))
interp(bus, "LINEAR"); cut_constant(bus)
def bus_w(local, f):
    """avtobus mahalliy nuqtasi -> dunyo (burilish yo'q)."""
    return bus_pos(f) + V(*local)

# ======================================================================
# 3) QAHRAMONLAR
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
    return root, arm, ms
def W(arm, b, f):
    sc.frame_set(f); return arm.matrix_world @ arm.pose.bones["mixamorig:" + b].head
def additive(arm, name, bone, keys):
    """keys: [(f, (rx, ry, rz) gradus)] — bone ga qo'shimcha burilish (NLA COMBINE)."""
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

SPRINT = A_("Sprint.fbx"); JOG = A_("Jogging.fbx"); SLOW = A_("Slow_Run.fbx"); STOP = A_("Run_To_Stop_3.fbx")
STRETCH = A_("Arm_Stretching.fbx"); DRIVE = A_("Driving.fbx", inplace=False); BREATH = A_("Breathing_Idle.fbx")
LOOK = A_("Looking_Around.fbx"); DISAP = A_("Disappointed.fbx")
V_SPRINT, V_JOG, V_SLOW = 5.92, 1.9, 3.0                    # m/s (Hips siljishidan o'lchangan)
SX = 8.6                                                     # trotuarda yugurish chizig'i

broot, brian, bms = load("brian", "Brian.fbx")
lroot, lewis, lms = load("lewis", "Lewis.fbx")

def run_path(root, a, b, y0, vfun, x=SX):
    """a..b kadrlarda root ni +Y bo'ylab tezlik vfun(f) (m/s) bilan yurgizadi; oxirgi y ni qaytaradi."""
    y = y0
    for f in range(a, b + 1):
        key(root, f, loc=(x, y, 0.15), rot=(0, 0, 180))
        y += vfun(f) / 24.0
    return y
def ramp(f, f0, f1, v0, v1):
    if f <= f0: return v0
    if f >= f1: return v1
    return lerp(v0, v1, ease((f - f0) / (f1 - f0)))

# --- haydovchi o'rni: Driving harakatini o'rindiqqa moslash ---
SEAT_HIPS = bb.DRIVER_SEAT_HIPS.copy()
WHEEL = bb.DRIVER_HANDS.copy()
def drive_offset(arm, root, f):
    key(root, f, loc=(0, 0, 0), rot=(0, 0, 180))
    h = W(arm, "Hips", f)
    hands = (W(arm, "LeftHand", f) + W(arm, "RightHand", f)) / 2
    return h, hands

# Brian: yugurish kadrlari
f0, f1 = S["hook"][0], S["leave"][1]
strip(brian, SPRINT, f0, f1)
yB = run_path(broot, f0, f1, -32.0, lambda f: V_SPRINT)
a, b = S["slow"]
strip(brian, SPRINT, a, a + 20)
strip(brian, SLOW, a + 15, a + 44, blend=6)
strip(brian, JOG, a + 38, S["xato"][1], blend=6)
yB = run_path(broot, a, S["xato"][1], 14.0,
              lambda f: ramp(f, a + 14, a + 22, V_SPRINT, V_SLOW) if f < a + 38 else ramp(f, a + 38, a + 46, V_SLOW, V_JOG))
Y_XATO_END = yB
a, b = S["mirror"]
strip(brian, JOG, a, b)
run_path(broot, a, b, bus_y(a) + 6.4 - 15.0, lambda f: V_JOG, x=10.0)
a, b = S["drone"]
strip(brian, JOG, a, b)
run_path(broot, a, b, 44.0, lambda f: V_JOG)
a, b = S["run"]
strip(brian, JOG, a, a + 14)
strip(brian, SPRINT, a + 10, b, blend=5)
run_path(broot, a, b, 46.0, lambda f: ramp(f, a + 10, a + 18, V_JOG, V_SPRINT))
a, b = S["nolook"]
strip(brian, SPRINT, a, b)
run_path(broot, a, b, 80.0, lambda f: V_SPRINT)
a, b = S["arrive"]
FSTOP = b - 26
strip(brian, SPRINT, a, FSTOP + 2)
strip(brian, STOP, FSTOP, FSTOP + 22, blend=3)
strip(brian, BREATH, FSTOP + 20, b, blend=4)
BR_STOP = V(SX, STOP_B - 0.5, 0.15)
dist = V_SPRINT * (FSTOP - a) / 24.0 + 1.3
yy = run_path(broot, a, b, BR_STOP.y - dist, lambda f: V_SPRINT if f < FSTOP else ramp(f, FSTOP, FSTOP + 12, V_SPRINT, 0.0))
print("Brian stop y", yy)
a, b = S["stretch"]
strip(brian, STRETCH, a, b, src=(20, 190))
BR_STR = V(7.6, STOP_B - 0.5, 0.15)
key(broot, a, loc=tuple(BR_STR), rot=(0, 0, -90))        # yo'lga qaraydi (-X)
key(broot, b, loc=tuple(BR_STR), rot=(0, 0, -90))
# Brian rulda (drive, strand, nomirror)
a, b = S["drive"][0], S["nomirror"][1]
strip(brian, DRIVE, a, b)
sc.frame_set(a); h, hands = drive_offset(brian, broot, a)
B_OFF = SEAT_HIPS - h
print("BRIAN drive hips", h, "hands", hands, "-> offset", B_OFF, "hands at", hands + B_OFF, "wheel", WHEEL)
for f in range(a, b + 1):
    key(broot, f, loc=tuple(bus_pos(f) + B_OFF), rot=(0, 0, 180))
a, b = S["final"]
key(broot, a, loc=(0, -900, -50), rot=(0, 0, 180))                           # yashirin
interp(broot, "LINEAR"); cut_constant(broot)

# Brian bosh harakatlari: "shunchaki sport qilayapman" (atrofga qaraydi), "qaramang" (qat'iy to'g'riga)
a, b = S["fake"]
additive(brian, "fake_neck", "Neck", [(a - 3, (0, 0, 0)), (a + 8, (-4, 28, 0)), (a + 20, (-4, 28, 0)), (a + 28, (-8, -22, 4)),
                                      (a + 40, (-8, -22, 4)), (b + 1, (-2, 5, 0)), (S["xato"][1], (0, 0, 0))])

# Lewis: rulda (1..stretch), bekatda (strand, nomirror), "sport qilib" yugurish (final)
a, b = 1, S["stretch"][1]
strip(lewis, DRIVE, a, b)
sc.frame_set(a); h, hands = drive_offset(lewis, lroot, a)
L_OFF = SEAT_HIPS - h
print("LEWIS drive hips", h, "hands", hands, "-> offset", L_OFF)
for f in range(a, b + 1):
    key(lroot, f, loc=tuple(bus_pos(f) + L_OFF), rot=(0, 0, 180))
a, b = S["drive"]
key(lroot, a, loc=(SX - 0.1, STOP_B + 1.2, 0.15), rot=(0, 0, 180)); key(lroot, b, loc=(SX - 0.1, STOP_B + 1.2, 0.15), rot=(0, 0, 180))
a, b = S["strand"][0], S["nomirror"][1]
strip(lewis, DISAP, a, b, speed=0.9)
LW_STOP = V(8.0, STOP_B + 1.2, 0.15)
key(lroot, a, loc=tuple(LW_STOP), rot=(0, 0, 165)); key(lroot, S["strand"][1], loc=tuple(LW_STOP), rot=(0, 0, 165))
key(lroot, S["nomirror"][0], loc=(8.7, STOP_B + 1.2, 0.15), rot=(0, 0, 165)); key(lroot, b, loc=(8.7, STOP_B + 1.2, 0.15), rot=(0, 0, 165))
a, b = S["final"]
strip(lewis, JOG, a, b)
run_path(lroot, a, b, STOP_B + 3.0, lambda f: V_JOG)
additive(lewis, "fin_neck", "Neck", [(a, (0, 0, 0)), (a + 10, (-5, -25, 0)), (a + 24, (-5, -25, 0)), (a + 34, (-6, 24, 3)),
                                    (a + 50, (-6, 24, 3)), (a + 60, (0, 0, 0)), (b, (0, 0, 0))])
interp(lroot, "LINEAR"); cut_constant(lroot)

# ======================================================================
# 4) KAMERALAR
# ======================================================================
CAMS = {}
def camera(name, lens, fstop=None, clip=0.05):
    d = bpy.data.cameras.new(name); d.lens = lens; d.sensor_fit = "VERTICAL"; d.sensor_height = 24; d.clip_start = clip
    d.clip_end = 800
    c = bpy.data.objects.new(name, d); sc.collection.objects.link(c)
    if fstop: d.dof.use_dof = True; d.dof.aperture_fstop = fstop
    return c
_prev = {}
def look(c, f, pos, tgt, roll=0.0, focus=None):
    pos = Vector(pos); tgt = Vector(tgt)
    dd = (tgt - pos).normalized()
    q = dd.to_track_quat("-Z", "Y")
    if abs(dd.z) > 0.97: q = Euler((0, 0, R(90))).to_quaternion()            # tepadan: kadr tepasi = +Y (yugurish yo'nalishi)
    if roll: q = q @ Euler((0, 0, R(roll))).to_quaternion()
    e = q.to_euler("XYZ", _prev[c.name]) if c.name in _prev else q.to_euler()
    _prev[c.name] = e.copy()
    c.location = pos; c.rotation_euler = e
    c.keyframe_insert("location", frame=f); c.keyframe_insert("rotation_euler", frame=f)
    if focus is not None and c.data.dof.use_dof:
        c.data.dof.focus_distance = (Vector(focus) - pos).length; c.data.keyframe_insert("dof.focus_distance", frame=f)
def shot(name, lens, fstop, fn, shake=0.0, seed=1, lens_keys=None):
    """fn(f, t) -> (pos, tgt, focus, roll). shake: qo'l kamerasi silkinishi (m)."""
    a, b = S[name]; c = camera("cam_" + name, lens, fstop); CAMS[name] = c
    rnd = random.Random(seed); n1 = V(0, 0, 0); n2 = V(0, 0, 0)
    for f in range(a, b + 1):
        t = (f - a) / max(1, b - a)
        pos, tgt, foc, roll = fn(f, t)
        if shake:
            n1 = n1 * 0.7 + V(rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)) * 0.3
            pos = V(*pos) + n1 * shake
        look(c, f, pos, tgt, roll=roll, focus=foc)
    if lens_keys:
        for ff, l in lens_keys: c.data.lens = l; c.data.keyframe_insert("lens", frame=ff)
    return c
def head(arm, f): return W(arm, "Head", f) + V(0, 0, 0.08)

# 1 ILGAK: past burchak, keng ob'ektiv, Brian kameraga qarab chopadi, kamera orqaga
def fn_hook(f, t):
    h = head(brian, f); hips = W(brian, "Hips", f)
    pos = V(SX - 0.4, hips.y + 2.6 - 1.2 * ease(t), 0.42)
    return pos, hips + V(0, 0, 0.35), h, -4 + 6 * t
shot("hook", 16, 2.8, fn_hook, shake=0.035, seed=1)
# 2 yelka ortidan: avtobus qo'zg'alib ketadi
def fn_leave(f, t):
    hips = W(brian, "Hips", f)
    pos = hips + V(0.55, -2.2 + 0.4 * t, -0.35)
    return pos, bus_w((0, 2.0, 1.6), f) * 0.6 + (hips + V(0, 8, 0.6)) * 0.4, bus_w((0, -7.0, 1.6), f), 3
shot("leave", 20, 4.0, fn_leave, shake=0.03, seed=2)
# 3 yon kuzatuv: sprintdan sekin yugurishga
def fn_slow(f, t):
    hips = W(brian, "Hips", f)
    pos = V(SX - 4.6 + 0.6 * t, hips.y + 0.6 - 0.9 * t, 1.05)
    return pos, hips + V(0, 0.4, 0.25), hips + V(0, 0, 0.3), 0
shot("slow", 45, 2.2, fn_slow, shake=0.01, seed=3)
# 4 yuzga yaqin plan: bamaylixotir
def fn_fake(f, t):
    h = head(brian, f)
    pos = V(SX - 0.35 + 0.25 * t, h.y + 1.25 - 0.3 * t, h.z - 0.05)
    return pos, h + V(0, 0, -0.06), h, 0
shot("fake", 60, 1.8, fn_fake, shake=0.012, seed=4)
# 5 "Bu xato": tepadan crash zoom
def fn_xato(f, t):
    hips = W(brian, "Hips", f)
    pos = hips + V(-2.0, 3.5, 11.0)
    return pos, hips + V(0, 0.2, 0.3), hips, 0
shot("xato", 18, 5.6, fn_xato, shake=0.03, seed=5,
     lens_keys=[(S["xato"][0], 18), (S["xato"][0] + 6, 62), (S["xato"][1], 70)])
# 6 ko'zgu: oldinga cho'zilgan o'ng ko'zgu, ichida orqada yugurayotgan Brian
def mirror_cam(f, t, d0, d1, tgt_fn):
    m = bus_w(MIR_L, f)
    pos = lerp(m + d0, m + d1, ease(t))
    fd = (pos - m).length + (tgt_fn(f) - m).length               # fokus: aksdagi odamgacha bo'lgan yo'l
    return pos, m, pos + (m - pos).normalized() * fd
MDIR = V(-1.0, -0.14, 0.03).normalized()            # kamera ko'zguga bir yo'nalishda yaqinlashadi (aks markazi o'zgarmaydi)
shot("mirror", 30, 4.0, lambda f, t: (*mirror_cam(f, t, MDIR * 1.75, MDIR * 0.85, lambda g: W(brian, "Hips", g)), 0), shake=0.004, seed=6)
# 7 dron: ko'tarilib aylanadi
def fn_drone(f, t):
    c = (W(brian, "Hips", f) + bus_w((0, 0, 0), f)) / 2
    ang = R(-35 + 50 * t)
    pos = c + V(-14 * math.cos(ang), -14 * math.sin(ang) - 8, 16 + 8 * t)
    return pos, c + V(0, 2, 0), c, 0
shot("drone", 20, 8.0, fn_drone, seed=7)
# 8 yana sprint: past burchak, orqaga chekinish
def fn_run(f, t):
    hips = W(brian, "Hips", f); h = head(brian, f)
    pos = V(SX + 0.35, hips.y + 2.6 - 0.8 * t, 0.35 + 0.1 * t)
    return pos, hips + V(0, 0, 0.5), h, 5 - 8 * t
shot("run", 16, 2.8, fn_run, shake=0.04, seed=8)
# 9 yonma-yon: binolar tomonidan, oldinda Brian, orqada avtobus
def fn_nolook(f, t):
    hips = W(brian, "Hips", f)
    pos = V(10.9, hips.y + 1.8 - 0.8 * t, 1.25)
    return pos, hips + V(-0.6, 0.0, 0.55), hips + V(0, 0, 0.5), 0
shot("nolook", 30, 2.8, fn_nolook, shake=0.015, seed=9)
# 10 B bekatiga yetib keladi: kran pastga
def fn_arrive(f, t):
    hips = W(brian, "Hips", f)
    te = ease(t)
    pos = V(SX - 2.4 + 0.8 * te, STOP_B + 8.0 - 2.0 * te, 5.5 - 4.3 * te)
    return pos, lerp(hips + V(0, -6, 0.5), hips + V(0, 0, 0.6), te), hips, 0
shot("arrive", 22, 5.6, fn_arrive, shake=0.008, seed=10)
# 11 cho'zilish: aylanma o'rta plan, orqada avtobus kelib to'xtaydi
def fn_stretch(f, t):
    hips = W(brian, "Hips", f)
    pos = V(9.6 - 0.5 * t, STOP_B + 6.5 - 1.2 * t, 1.0 + 0.25 * t)
    return pos, hips + V(-0.5, -1.5, 0.45), hips + V(0, 0, 0.5), 0
shot("stretch", 24, 3.2, fn_stretch, shake=0.008, seed=11)
# 12 old oyna orqali: rulda Brian
def fn_drive(f, t):
    h = head(brian, f)
    pos = bus_w((-0.75 + 0.2 * t, 10.0 - 1.6 * ease(t), 1.55), f)
    return pos, h + V(0, 0, -0.05), h, 0
shot("drive", 35, 2.8, fn_drive, shake=0.01, seed=12)
# 13 bekatda qolgan Lewis ortidan, past burchak
def fn_strand(f, t):
    hips = W(lewis, "Hips", f)
    pos = V(8.75 - 0.2 * t, STOP_B - 1.4 + 0.5 * t, 0.38)
    return pos, lerp(bus_w((0, -4, 1.8), f), hips + V(-1.5, 6, 0.8), 0.35), hips + V(0, 0, 0.6), -4
shot("strand", 18, 4.0, fn_strand, shake=0.012, seed=13)
# 14 ko'zgu: ichida kichkina Lewis
shot("nomirror", 30, 4.0, lambda f, t: (*mirror_cam(f, t, MDIR * 1.6, MDIR * 0.8, lambda g: W(lewis, "Hips", g)), 0), shake=0.004, seed=14)
# 15 endi Lewis "sport qiladi": past burchak, sekin chekinish
def fn_final(f, t):
    hips = W(lewis, "Hips", f); h = head(lewis, f)
    pos = V(SX - 0.9 + 0.3 * t, hips.y + 3.0 - 0.9 * t, 0.55 + 0.25 * t)
    return pos, hips + V(0, 0, 0.6), h, -3 + 3 * t
shot("final", 24, 2.8, fn_final, shake=0.01, seed=15)

# ko'zgu burilishi: kamera (shot oxiri) va nishon (Brian / Lewis) yo'nalishlari bissektrisasi
def aim_mirror(name, target_fn):
    a, b = S[name]; fm = (a + b) // 2
    m = bus_w(MIR_L, fm)
    cam_p = m + MDIR
    tg = target_fn(fm)
    dc = (cam_p - m).normalized(); dt = (tg - m).normalized()
    n = (dc + dt).normalized()
    rz = math.atan2(n.y, n.x); ry = -math.asin(max(-1, min(1, n.z)))
    mir.rotation_euler = (0, ry, rz)
    mir.keyframe_insert("rotation_euler", frame=a)
    print("mirror", name, "normal", n)
mir.rotation_euler = (0, 0, R(-150)); mir.keyframe_insert("rotation_euler", frame=1)
aim_mirror("mirror", lambda f: W(brian, "Hips", f) + V(0, 0, 0.6))
mir.rotation_euler = (0, 0, R(-150)); mir.keyframe_insert("rotation_euler", frame=S["drone"][0])
aim_mirror("nomirror", lambda f: W(lewis, "Hips", f) + V(0, 0, 0.6))
mir.rotation_euler = (0, 0, R(-150)); mir.keyframe_insert("rotation_euler", frame=S["final"][0])
interp(mir, "CONSTANT")

for f, n in SHOTS:
    m = sc.timeline_markers.new(n, frame=f); m.camera = CAMS[n]
sc.camera = CAMS["hook"]

# ======================================================================
# 5) YORUG'LIK: HDRI + quyosh
# ======================================================================
w = bpy.data.worlds.new("hdri"); sc.world = w; w.use_nodes = True
N = w.node_tree.nodes; env = N.new("ShaderNodeTexEnvironment")
env.image = bpy.data.images.load(PH + "kloofendal_48d_partly_cloudy_puresky.hdr")
mp = N.new("ShaderNodeMapping"); tc = N.new("ShaderNodeTexCoord"); mp.inputs["Rotation"].default_value = (0, 0, R(200))
w.node_tree.links.new(tc.outputs["Generated"], mp.inputs[0]); w.node_tree.links.new(mp.outputs[0], env.inputs[0])
w.node_tree.links.new(env.outputs[0], N["Background"].inputs[0]); N["Background"].inputs[1].default_value = 1.0
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sc.collection.objects.link(sun)
sun.data.energy = float(os.environ.get("SUN", 3.2)); sun.data.angle = R(1.5); sun.data.color = (1.0, 0.94, 0.84)
sun.rotation_euler = (R(-48), 0, R(32))

# ======================================================================
# 6) RENDER
# ======================================================================
r = sc.render
r.engine = "CYCLES"; sc.cycles.device = "CPU"
sc.cycles.samples = int(os.environ.get("SAMPLES", 8)); sc.cycles.use_adaptive_sampling = True
sc.cycles.use_denoising = True; sc.cycles.max_bounces = 4; sc.cycles.transparent_max_bounces = 12
sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
sc.cycles.light_sampling_threshold = 0.02
r.use_motion_blur = True; r.motion_blur_shutter = 0.5; r.motion_blur_position = "START"
r.resolution_x, r.resolution_y = 1080, 1920; r.resolution_percentage = int(os.environ.get("PCT", 40))
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Punchy"; sc.view_settings.exposure = float(os.environ.get("EXPO", -0.3))
r.image_settings.file_format = "PNG"; r.filepath = OUT
r.use_persistent_data = False
r.use_overwrite = False; r.use_placeholder = True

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
