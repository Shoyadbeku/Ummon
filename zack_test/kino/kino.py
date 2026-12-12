# Kinoda o'rindiqni tepgan bola — Zack D. Films uslubida 31 s video (750 kadr, 24 fps, 9:16).
# Foydalanuvchi yuklagan namunaviy videoga moslab: 13 ta qisqa kadr, har kadrda kamera harakatda.
# Asos: zack_test/scene3.py + mixchar.py; yordamchilar tishlar/tishlar.py dan.
# Assetlar: zack_test/tools/get_kino.sh
# Render: OUT=/tmp/claude-0/frames/ SAMPLES=8 PCT=40 /tmp/claude-0/bvenv/bin/python -I zack_test/kino/kino.py --render
# Sinov:  FRAMES=15,60,120,350,460 PCT=35 OUT=/tmp/claude-0/test/ ... --render
#
# Joylar (dunyo koordinatasi):
#   KINOTEATR — (0,0,0) atrofi; ekran -Y da, qatorlar +Y ga qarab ko'tariladi, qahramonlar -Y ga qaraydi.
#   KO'CHA    — yo'l x=60 bo'ylab (Y o'qi), mashina -Y ga yuradi.
#   UY        — fasad x=66 (eshik y=0, yotoqxona derazasi y=-4), yotoqxona x 66.2..71, y -6..-1.8.
import bpy, math, sys, os, random, bmesh
HERE = os.path.dirname(os.path.abspath(__file__))
ZT = os.path.dirname(HERE)
sys.path.insert(0, ZT)
from mathutils import Vector, Matrix, Euler
import mixchar as mc

R = math.radians
OUT = os.environ.get("OUT", "/tmp/claude-0/frames/")
PH = os.environ.get("PH_DIR", "/tmp/claude-0/assets/ph/")
BK = os.environ.get("BK_DIR", "/tmp/claude-0/assets/bk/")
random.seed(5)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = 24
END = 750
sc.frame_start, sc.frame_end = 1, END

# ---------------- kadrlar (ovoz so'zlariga bog'langan, STORYBOARD.md) ----------------
SHOTS = [(1, "hook"), (27, "kick"), (92, "polite"), (157, "anx"), (212, "endure"), (272, "long"), (323, "family"),
         (426, "car"), (493, "house"), (565, "wall"), (603, "tie"), (661, "crawl"), (704, "bedkick")]
S = {}
for i, (f, n) in enumerate(SHOTS):
    S[n] = (f, (SHOTS[i + 1][0] - 1) if i + 1 < len(SHOTS) else END)
def rng(*names): return [S[n] for n in names]
CINEMA = rng("hook", "kick", "polite", "anx", "endure", "long", "family")
STREET = rng("car", "house", "wall")
BEDROOM = rng("wall", "tie", "crawl", "bedkick")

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

def sphere(name, r, loc, m, scale=(1, 1, 1), sub=3, parent=None):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r, location=(0, 0, 0))
    o = bpy.context.object; o.name = name; o.location = loc; o.scale = scale; o.data.materials.append(m)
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

# ======================================================================
# 1) KINOTEATR
# ======================================================================
cin = []
def C_(o): cin.append(o); return o
ROW_D, ROW_H = 1.0, 0.3                    # qator qadami va ko'tarilishi
NROW = 7
SEAT_X = [round(-5.58 + 0.62 * i, 2) for i in range(14)]      # -5.58 .. 2.48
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
# pog'onali pol
C_(box("cin_floor0", (HALL_X1 - HALL_X0, 10.0 + ROW_D * 0.5, 0.1), ((HALL_X0 + HALL_X1) / 2, HALL_Y0 + (10 + 0.5) / 2, -0.05), carpet))
for r in range(1, NROW):
    C_(box(f"cin_step{r}", (HALL_X1 - HALL_X0, ROW_D, row_z(r)), ((HALL_X0 + HALL_X1) / 2, row_y(r), row_z(r) / 2), carpet))
C_(box("cin_stepTop", (HALL_X1 - HALL_X0, HALL_Y1 - row_y(NROW - 1) - 0.5, row_z(NROW - 1)),
       ((HALL_X0 + HALL_X1) / 2, (row_y(NROW - 1) + 0.5 + HALL_Y1) / 2, row_z(NROW - 1) / 2), carpet))
# yo'lakdagi LED chiziqlar (har pog'ona qirrasida)
led = mat("led", (1.0, 0.86, 0.6), emit=12.0)
for r in range(1, NROW):
    C_(box(f"led{r}", (AISLE_X1 - AISLE_X0 - 0.1, 0.025, 0.02), ((AISLE_X0 + AISLE_X1) / 2, row_y(r) - 0.5 + 0.015, row_z(r) + 0.005), led))
    C_(box(f"ledS{r}", (0.025, ROW_D, 0.015), (AISLE_X0 + 0.05, row_y(r), row_z(r) + 0.008), led))
# devorlar, ship
C_(box("cin_wallL", (0.2, HALL_Y1 - HALL_Y0, HALL_Z), (HALL_X0 - 0.1, (HALL_Y0 + HALL_Y1) / 2, HALL_Z / 2), wall_c))
C_(box("cin_wallR", (0.2, HALL_Y1 - HALL_Y0, HALL_Z), (HALL_X1 + 0.1, (HALL_Y0 + HALL_Y1) / 2, HALL_Z / 2), wall_c))
C_(box("cin_wallB", (HALL_X1 - HALL_X0, 0.2, HALL_Z), ((HALL_X0 + HALL_X1) / 2, HALL_Y1 + 0.1, HALL_Z / 2), wall_c))
C_(box("cin_wallF", (HALL_X1 - HALL_X0, 0.2, HALL_Z), ((HALL_X0 + HALL_X1) / 2, HALL_Y0 - 0.1, HALL_Z / 2), mat("blackwall", (0.01, 0.01, 0.012), 0.9)))
C_(box("cin_ceil", (HALL_X1 - HALL_X0, HALL_Y1 - HALL_Y0, 0.2), ((HALL_X0 + HALL_X1) / 2, (HALL_Y0 + HALL_Y1) / 2, HALL_Z + 0.1), mat("cin_ceil_m", (0.02, 0.025, 0.05), 0.9)))
# akustik panellar (devorda vertikal chiziqlar)
panel_m = mat("panel", (0.05, 0.08, 0.22), 0.8)
for y in [HALL_Y0 + 1.5 + 1.6 * i for i in range(10)]:
    for x in (HALL_X0 + 0.02, HALL_X1 - 0.02):
        C_(box("panel", (0.06, 1.2, 4.2), (x, y, 3.6), panel_m, bevel=0.02))
# ekran (kino tasviri: shovqin tekstura, miltillaydi)
scr = bpy.data.materials.new("screen"); scr.use_nodes = True
N = scr.node_tree.nodes; L = scr.node_tree.links; N.remove(N["Principled BSDF"])
tcs = N.new("ShaderNodeTexCoord"); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.5
nz.inputs["Detail"].default_value = 3
L.new(tcs.outputs["Generated"], nz.inputs["Vector"])
ramp = N.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].color = (0.25, 0.45, 0.75, 1); ramp.color_ramp.elements[1].color = (1.0, 0.85, 0.6, 1)
L.new(nz.outputs["Fac"], ramp.inputs[0])
em = N.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 3.0; L.new(ramp.outputs[0], em.inputs["Color"])
L.new(em.outputs[0], N["Material Output"].inputs["Surface"])
SCREEN_W = 10.0
screen = C_(plane("screen", (SCREEN_W, SCREEN_W * 0.42), (-1.2, HALL_Y0 + 0.05, 3.6), scr, rot=(90, 0, 0)))
# kino "voqealari": shovqin W koordinatasi vaqt bilan o'zgaradi
nz.noise_dimensions = "4D"
for f in range(1, END + 1, 12):
    nz.inputs["W"].default_value = f * 0.05 + random.uniform(0, 0.4); nz.inputs["W"].keyframe_insert("default_value", frame=f)
# ship chiroqlari
dl_m = mat("downlight", (1.0, 0.8, 0.55), emit=8.0)
for y in (-6, -2, 2, 6):
    for x in (HALL_X0 + 0.8, HALL_X1 - 0.8):
        C_(cyl("dl", 0.08, 0.02, (x, y, HALL_Z - 0.01), dl_m))

# --- o'rindiq (bitta mesh, hammasi linked nusxa) ---
velvet = mat("velvet", (0.36, 0.015, 0.03), 0.85, sheen=1.0)
vn = velvet.node_tree.nodes; vb = vn["Principled BSDF"]; vb.inputs["Sheen Tint"].default_value = (1.0, 0.4, 0.45, 1)
vnz = vn.new("ShaderNodeTexNoise"); vnz.inputs["Scale"].default_value = 400; vbp = vn.new("ShaderNodeBump"); vbp.inputs["Strength"].default_value = 0.15
velvet.node_tree.links.new(vnz.outputs["Fac"], vbp.inputs["Height"]); velvet.node_tree.links.new(vbp.outputs[0], vb.inputs["Normal"])
plastic = mat("seat_plastic", (0.015, 0.015, 0.018), 0.45)
def build_seat():
    parts = []
    parts.append(box("s_cush", (0.5, 0.5, 0.13), (0, -0.07, 0.42), velvet, bevel=0.04))
    parts.append(box("s_back", (0.52, 0.12, 0.66), (0, 0.21, 0.83), velvet, rot=(-8, 0, 0), bevel=0.05))
    parts.append(box("s_shell", (0.55, 0.04, 0.7), (0, 0.29, 0.82), plastic, rot=(-8, 0, 0), bevel=0.015))
    parts.append(box("s_arm", (0.07, 0.52, 0.06), (0.31, -0.02, 0.66), plastic, bevel=0.02))
    parts.append(box("s_leg", (0.07, 0.12, 0.62), (0.31, 0.12, 0.31), plastic, bevel=0.01))
    parts.append(box("s_base", (0.4, 0.3, 0.3), (0, 0.06, 0.15), plastic, bevel=0.01))
    for p in parts:
        bpy.context.view_layer.objects.active = p
        for m in list(p.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
        p.select_set(True)
    bpy.ops.object.select_all(action="DESELECT")
    for p in parts: p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    o = bpy.context.object; o.name = "seat_proto"
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return o
SEAT = build_seat()
seats = {}
for r in range(NROW):
    for x in SEAT_X:
        o = SEAT.copy(); sc.collection.objects.link(o); o.location = (x, row_y(r), row_z(r)); seats[(r, x)] = C_(o)
SEAT.location = (0, 0, -50); SEAT.hide_render = True
plant = C_(import_gltf(PH + "potted_plant_01/potted_plant_01.gltf", (AISLE_X1 - 0.35, row_y(NROW - 1) + 1.0, row_z(NROW - 1)), 30, 1.3))

# ======================================================================
# 2) KO'CHA VA UY
# ======================================================================
strt = []
def S_(o): strt.append(o); return o
RX = 60.0                                   # yo'l o'qi
asph = pbr("asphalt", "asphalt_02", 0.25)
pave = pbr("pavement", "concrete_pavement", 0.5)
grass = mat("grass", (0.03, 0.07, 0.02), 0.95)
S_(plane("road", (8, 140), (RX, -10, 0), asph))
lane = mat("lane", (0.8, 0.78, 0.7), 0.6)
for y in range(-75, 60, 6): S_(box("lane", (0.12, 3.0, 0.004), (RX, y, 0.002), lane))
for sx in (-1, 1):
    S_(box("curb", (0.2, 140, 0.14), (RX + sx * 4.1, -10, 0.07), pave))
S_(box("walk", (2.2, 140, 0.14), (RX - 5.3, -10, 0.07), pave))
S_(box("walkR", (1.8, 140, 0.14), (RX + 5.1, -10, 0.07), pave))               # uy fasadigacha (x 66)
S_(plane("lawnL", (14, 140), (RX - 13.4, -10, 0.12), grass))
S_(plane("lawnR1", (14, 60), (RX + 13.0, -45, 0.12), grass))                    # uy oldi/orqasidan tashqari
S_(plane("lawnR2", (14, 40), (RX + 13.0, 30, 0.12), grass))
S_(plane("lawnR3", (14, 16), (79.0, -1.0, 0.12), grass))

siding = pbr("siding", "painted_plaster_wall", 0.8, tint=(0.95, 0.85, 0.55))
siding2 = pbr("siding2", "painted_plaster_wall", 0.8, tint=(0.55, 0.75, 0.6))
roof_m = mat("roof", (0.08, 0.07, 0.07), 0.8)
winlit = mat("winlit", (1.0, 0.78, 0.45), emit=4.0)
trim = mat("trim", (0.9, 0.9, 0.88), 0.4)
def fake_house(cx, cy, w, d, h, side, m):
    """Fon uylari (oddiy quti + tom + yoniq derazalar). side=+1: yo'lning o'ng tomoni (fasad -X ga qaraydi)."""
    S_(box("fh", (w, d, h), (cx, cy, h / 2 + 0.12), m))
    rf = S_(box("fh_roof", (w * 0.75, d + 0.4, 0.12), (cx - side * w * 0.18, cy, h + 0.55), roof_m, rot=(0, side * 32, 0)))
    rf2 = S_(box("fh_roof2", (w * 0.75, d + 0.4, 0.12), (cx + side * w * 0.18, cy, h + 0.55), roof_m, rot=(0, -side * 32, 0)))
    fx = cx - side * (w / 2 + 0.01)
    for i, dy in enumerate((-d * 0.3, d * 0.3)):
        lit = random.random() < 0.7
        S_(box("fh_win", (0.02, 1.0, 1.0), (fx, cy + dy, 1.5), winlit if lit else mat("dark", (0.02, 0.02, 0.03), 0.1)))
houses_y = list(range(-70, 50, 14))
for y in houses_y:
    if abs(y - 0) > 8: fake_house(RX + 11.0, y + random.uniform(-1, 1), 6, 9, 2.8, +1, random.choice([siding, siding2]))
    fake_house(RX - 11.0, y + 7 + random.uniform(-1, 1), 6, 9, 2.8, -1, random.choice([siding, siding2]))
# ko'cha chiroqlari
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

# --- asosiy uy (fasad x=66) ---
HX0, HX1, HY0, HY1, HH = 66.0, 72.0, -6.2, 4.0, 2.8
WT = 0.2
fac_m = pbr("facade", "painted_plaster_wall", 0.7, tint=(0.95, 0.88, 0.62))
int_m = pbr("bedwall", "painted_plaster_wall", 0.6, tint=(0.12, 0.42, 0.45))
def wall_with_holes(name, x, y0, y1, z1, holes, m):
    """x = const devor (y0..y1, 0..z1), holes = [(ya, yb, za, zb)]: teshik atrofida qutilar."""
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
# tashqi fasad (sariq) + ichki qatlam (yotoqxona qismida ko'k-yashil)
wall_with_holes("facade", HX0 - 0.02, HY0, HY1, HH, [DOOR, WIN], fac_m)
S_(box("house_back", (WT, HY1 - HY0, HH), (HX1, (HY0 + HY1) / 2, HH / 2), fac_m))
S_(box("house_s1", (HX1 - HX0, WT, HH), ((HX0 + HX1) / 2, HY0, HH / 2), fac_m))
S_(box("house_s2", (HX1 - HX0, WT, HH), ((HX0 + HX1) / 2, HY1, HH / 2), fac_m))
S_(box("roof1", (3.9, HY1 - HY0 + 0.6, 0.15), (HX0 + 1.45, (HY0 + HY1) / 2, HH + 0.9), roof_m, rot=(0, -33, 0)))
S_(box("roof2", (3.9, HY1 - HY0 + 0.6, 0.15), (HX1 - 1.45, (HY0 + HY1) / 2, HH + 0.9), roof_m, rot=(0, 33, 0)))
S_(box("ceil_h", (HX1 - HX0, HY1 - HY0, 0.1), ((HX0 + HX1) / 2, (HY0 + HY1) / 2, HH + 0.05), mat("ceil_m", (0.8, 0.8, 0.78), 0.8)))
# eshik (ochiq) + ichkaridagi iliq yorug'lik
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
# deraza ramkasi
WC = V(HX0, (WIN[0] + WIN[1]) / 2, (WIN[2] + WIN[3]) / 2)
for nm, sz, off in (("wf_t", (0.3, 1.3, 0.06), (0, 0, 0.58)), ("wf_b", (0.36, 1.4, 0.07), (-0.04, 0, -0.58)),
                    ("wf_l", (0.3, 0.06, 1.16), (0, -0.62, 0)), ("wf_r", (0.3, 0.06, 1.16), (0, 0.62, 0)),
                    ("wf_m", (0.24, 0.04, 1.1), (0, 0, 0))):
    S_(box(nm, sz, tuple(WC + V(*off)), trim))
glass = mat("glass", (0.8, 0.85, 0.9), 0.02, alpha=0.08)

# --- yotoqxona (uy ichida) ---
BX0, BX1, BY0, BY1 = HX0 + WT, 71.0, -6.0, -1.8
bed_objs = []
def B_(o): bed_objs.append(o); return o
B_(plane("bed_floor", (BX1 - BX0, BY1 - BY0), ((BX0 + BX1) / 2, (BY0 + BY1) / 2, 0.005), pbr("floor", "laminate_floor_02", 0.5)))
# ichki fasad yuzasi teshik bilan
def inner_face():
    x = BX0 + 0.005; ys = [BY0, WIN[0], WIN[1], BY1]
    B_(box("in1", (0.01, WIN[0] - BY0, HH), (x, (BY0 + WIN[0]) / 2, HH / 2), int_m))
    B_(box("in2", (0.01, BY1 - WIN[1], HH), (x, (WIN[1] + BY1) / 2, HH / 2), int_m))
    B_(box("in3", (0.01, WIN[1] - WIN[0], WIN[2]), (x, WC.y, WIN[2] / 2), int_m))
    B_(box("in4", (0.01, WIN[1] - WIN[0], HH - WIN[3]), (x, WC.y, (WIN[3] + HH) / 2), int_m))
inner_face()
B_(box("bw_back", (0.1, BY1 - BY0, HH), (BX1 + 0.05, (BY0 + BY1) / 2, HH / 2), int_m))
B_(box("bw_s0", (BX1 - BX0, 0.1, HH), ((BX0 + BX1) / 2, BY0 - 0.05, HH / 2), int_m))
B_(box("bw_s1", (BX1 - BX0, 0.1, HH), ((BX0 + BX1) / 2, BY1 + 0.05, HH / 2), int_m))
B_(box("baseboard", (BX1 - BX0, 0.02, 0.1), ((BX0 + BX1) / 2, BY0 + 0.01, 0.05), trim))
pic = B_(import_gltf(PH + "fancy_picture_frame_01/fancy_picture_frame_01.gltf", (BX1 - 0.03, -2.6, 1.55), 90, 1.2))
# karavot (baland: tagida odam emaklab sig'adi)
BEDC = V(69.0, -3.85, 0)
BL, BW_ = 2.1, 1.75
FB, FT, MT = 0.5, 0.64, 0.9                       # rama pasti, rama usti, matras usti
bed = empty("BED", (0, 0, 0)); bed_objs.append(bed)
wood = mat("bed_wood", (0.22, 0.12, 0.07), 0.4, coat=0.2)
sheet = mat("sheet", (0.92, 0.93, 0.96), 0.75)
blanket = mat("blanket", (0.75, 0.68, 0.5), 0.85, sheen=0.5)
for dx in (-BL / 2 + 0.06, BL / 2 - 0.06):
    for dy in (-BW_ / 2 + 0.06, BW_ / 2 - 0.06):
        B_(box("bed_leg", (0.09, 0.09, FB), tuple(BEDC + V(dx, dy, FB / 2)), wood))
B_(box("bed_frame", (BL, BW_, FT - FB), tuple(BEDC + V(0, 0, (FB + FT) / 2)), wood, bevel=0.01, parent=None))
B_(box("bed_head", (0.09, BW_ + 0.06, 1.25), tuple(BEDC + V(BL / 2 + 0.03, 0, 0.62)), wood, bevel=0.02))
mattress = B_(box("mattress", (BL - 0.06, BW_ - 0.06, MT - FT), tuple(BEDC + V(0, 0, (FT + MT) / 2)), sheet, bevel=0.05))
mattress.parent = bed
for sy in (-0.42, 0.42):
    pl = B_(box(f"pillow{sy}", (0.42, 0.62, 0.13), tuple(BEDC + V(BL / 2 - 0.3, sy, MT + 0.05)), sheet, bevel=0.06)); pl.parent = bed
    noisy(pl, 0.015, 0.2)
# tungi stol, chiroq, soat
NS = BEDC + V(BL / 2 - 0.25, -BW_ / 2 - 0.4, 0)
B_(box("nightstand", (0.42, 0.4, 0.55), tuple(NS + V(0, 0, 0.275)), wood, bevel=0.01))
lampb = B_(cyl("nlamp_base", 0.06, 0.3, tuple(NS + V(0, 0, 0.7)), mat("ceramic", (0.85, 0.85, 0.8), 0.3)))
B_(cyl("nlamp_shade", 0.14, 0.2, tuple(NS + V(0, 0, 0.95)), mat("shade", (1.0, 0.85, 0.6), 0.6, emit=2.5)))
clock = B_(import_gltf(PH + "alarm_clock_01/alarm_clock_01.gltf", tuple(NS + V(0.1, 0.1, 0.55)), 120, 1.3))
rug = B_(plane("rug", (1.6, 1.0), (68.4, -5.3, 0.01), mat("rug", (0.4, 0.12, 0.1), 0.95)))
# tasmalar (karavotga bog'lash): ko'krak, bel, tizza — har biri ustki + ikki yon bo'lak
strap_m = mat("strap", (0.62, 0.5, 0.32), 0.7)
STRAPS = []
def strap(dx, top):
    g = empty(f"strap{dx}", (0, 0, 0)); g.parent = bed
    B_(box("st_top", (0.07, BW_ + 0.02, 0.015), tuple(BEDC + V(dx, 0, top)), strap_m, bevel=0.005, parent=g))
    for sy in (-1, 1):
        B_(box("st_side", (0.07, 0.015, top - FB + 0.02), tuple(BEDC + V(dx, sy * (BW_ / 2 + 0.01), (top + FB) / 2)), strap_m, parent=g))
    B_(box("st_bot", (0.07, BW_ + 0.02, 0.015), tuple(BEDC + V(dx, 0, FB - 0.01)), strap_m, parent=g))
    bed_objs.append(g); STRAPS.append(g); return g
strap(0.42, MT + 0.15); strap(0.05, MT + 0.13); strap(-0.4, MT + 0.1)

# ======================================================================
# 3) MASHINA (BlenderKit Audi e-tron GT, old tomoni -Y)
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
CAR_Y0, CAR_Y1 = 30.0, 0.0                            # "car" kadri: y 30 -> 0 (sekundiga ~11 m)
c0, c1 = S["car"]
key(car, 1, loc=(RX - 1.6, CAR_Y0 + 4, 0.0), rot=(0, 0, 0))
key(car, c0, loc=(RX - 1.6, CAR_Y0, 0.0), rot=(0, 0, 0))
key(car, c1, loc=(RX - 1.6, CAR_Y1, 0.0), rot=(0, 0, 0))
PARK = V(RX + 2.75, 1.9, 0.0)                         # yo'l chetida, uy oldida (old tomoni -Y)
key(car, S["house"][0], loc=tuple(PARK), rot=(0, 0, 0))
interp(car, "LINEAR")
for fc in fcurves(car):
    for k in fc.keyframe_points:
        if int(k.co.x) == S["house"][0]: k.interpolation = "CONSTANT"
    # c1 -> house: sakrash (CONSTANT)
    for k in fc.keyframe_points:
        if int(k.co.x) == c1: k.interpolation = "CONSTANT"
vis(car, rng("car", "house"))
head_m = mat("headlight", (1.0, 0.97, 0.9), emit=30.0)
def car_pos(f):
    t = (f - c0) / (c1 - c0); return V(RX - 1.6, CAR_Y0 + (CAR_Y1 - CAR_Y0) * t, 0)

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
def load(name, file, scale=1.0):
    root, arm, ms = mc.load_character(name, file); sc.render.fps = 24
    root.scale = (scale,) * 3
    return root, arm, ms
def W(arm, b, f):
    sc.frame_set(f); return arm.matrix_world @ arm.pose.bones["mixamorig:" + b].head
def place(root, f, loc, rz=0.0, rx=0.0):
    key(root, f, loc=tuple(loc), rot=(rx, 0, rz))
def finalize_root(root):
    interp(root, "CONSTANT")
def tint_shirt(mesh, col):
    for i, m in enumerate(mesh.data.materials):
        m2 = m.copy(); m2.name = m.name + "_tint"; mesh.data.materials[i] = m2
        N = m2.node_tree.nodes; L = m2.node_tree.links; b = N.get("Principled BSDF")
        if not b or not b.inputs["Base Color"].links: b.inputs["Base Color"].default_value = (*col, 1); continue
        src = b.inputs["Base Color"].links[0].from_socket
        mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs["Factor"].default_value = 1.0
        L.new(src, mx.inputs[6]); mx.inputs[7].default_value = (*col, 1); L.new(mx.outputs[2], b.inputs["Base Color"])
def drop_scale(act, bone):
    a2 = act.copy(); a2.name = act.name + "_kid"
    for fc in list(mc._fcurves(a2)):
        if fc.data_path == f'pose.bones["mixamorig:{bone}"].scale': mc._channelbag_remove(a2, fc)
    return a2

IP = dict(inplace=False)                     # o'tirish/yotish: Hips siljishi saqlansin
SIT_IDLE = A_("Sitting_Idle_5.fbx", **IP); SIT_RUB = A_("Sitting_Rubbing_Arm.fbx", **IP); SIT_LAUGH = A_("Sitting_Laughing.fbx", **IP)
SIT_TALK = A_("Sitting_Talking.fbx", **IP); SIT3 = A_("Sitting_Idle_3.fbx", **IP); SIT4 = A_("Sitting_Idle_4.fbx", **IP)
SWING = A_("Sitting_2.fbx", **IP); TALK = A_("Talking_4.fbx", **IP); HANG2 = A_("Hanging_Idle_2.fbx", **IP); HANG3 = A_("Hanging_Idle_3.fbx", **IP)
WALK = A_("Walking.fbx"); FWALK = A_("Female_Walk.fbx"); KNEEL = A_("Kneeling_Inspecting.fbx", **IP)
CRAWL = A_("Crawl_Forward.fbx"); LAY = A_("Laying_3.fbx", **IP)
def face(a, b):
    """a -> b yo'nalishiga qaratish uchun root z burilishi (gradus); qahramon rot 0 da -Y ga qaraydi."""
    d = Vector(b) - Vector(a); return math.degrees(math.atan2(d.x, -d.y))

BR_ROW, KID_ROW = 2, 3
def seat_pos(r, x): return V(x, row_y(r), row_z(r))

# --- Brian (asosiy qahramon) ---
broot, brian, bms = load("brian", "Brian.fbx")
tint_shirt(next(m for m in bms if m.name.endswith("Shirt")), (0.28, 0.42, 0.16))
BR_SEAT = seat_pos(BR_ROW, 0.0)
place(broot, 1, BR_SEAT, 0)
strip(brian, SIT_IDLE, 1, S["family"][1])
vis(broot, [(1, S["kick"][1]), (S["anx"][0], END)])
# mashina orqasiga yopishgan: gorizontal (rx=+90: bosh -Y da, yuzi pastga), qo'llar bamperda
strip(brian, HANG2, S["car"][0], S["car"][1], speed=2.2)
# mashina ostida (uy kadri): emaklab yotadi, sekin
strip(brian, CRAWL, S["house"][0], S["house"][1], speed=0.25)
strip(brian, HANG3, S["wall"][0], S["wall"][1])
strip(brian, KNEEL, S["tie"][0], S["tie"][1], speed=1.2, src=(20, 149))
strip(brian, CRAWL, S["crawl"][0], S["crawl"][1], speed=1.2)
strip(brian, LAY, S["bedkick"][0], END)
for f in range(S["car"][0], S["car"][1] + 1, 2):
    p = car_pos(f); place(broot, f, p + V(0.0, 2.45 + 2.2, 0.36), 0, 90)
BR_HOUSE = PARK + V(1.65, 2.7, 0.14)                                     # mashina orqasida yotib, uyga qaraydi
place(broot, S["house"][0], BR_HOUSE, face(BR_HOUSE, (HX0, 0, 0)))
place(broot, S["wall"][0], V(HX0 - 0.32, WIN[0] - 0.75, -0.05), 90)    # devorga yopishgan (deraza o'ngida)
place(broot, S["tie"][0], BEDC + V(0.05, -BW_ / 2 - 0.62, 0), 180)
cr0, cr1 = S["crawl"]
place(broot, cr0, BEDC + V(-0.15, -BW_ / 2 - 1.3, -0.05), 180)
place(broot, cr1, BEDC + V(-0.15, -0.15, -0.05), 180)
place(broot, S["bedkick"][0], BEDC + V(-0.1, 0.0, 0.0), -90)
finalize_root(broot)
for fc in fcurves(broot):
    for k in fc.keyframe_points:
        if S["car"][0] <= k.co.x <= S["car"][1] or k.co.x == cr0: k.interpolation = "LINEAR"

# xavotir: bosh u yoq-bu yoqqa (qo'shimcha harakat, NLA COMBINE)
def additive(arm, name, bone, keys):
    """keys: [(f, (rx, ry, rz) gradus)] — bone ga qo'shimcha burilish (quaternion, COMBINE)."""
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
a0, a1 = S["anx"]
additive(brian, "anx_neck", "Neck", [(a0 - 2, (0, 0, 0)), (a0 + 6, (6, 0, 0)), (a0 + 14, (4, 22, 0)), (a0 + 24, (4, 22, 0)),
                                     (a0 + 32, (5, -20, -3)), (a0 + 42, (5, -20, -3)), (a0 + 48, (8, 6, 0)), (a1 + 2, (10, 0, 0))])
additive(brian, "long_neck", "Neck", [(S["long"][0], (-3, 0, 0)), (S["long"][1], (-3, 0, 0))])

# --- bola (Bryce, kichraytirilgan, boshi kattaroq) ---
KID_S = 0.68
kroot, kid, kms = load("kid", "Bryce.fbx", KID_S)
SWING_K = drop_scale(SWING, "Head"); WALK_K = drop_scale(WALK, "Head")
KID_SEAT = seat_pos(KID_ROW, 0.0) + V(0, -0.16, 0)
place(kroot, 1, KID_SEAT, 0)
KICK_SPEED = 1.7
strip(kid, SWING_K, 1, S["family"][1], speed=KICK_SPEED)
strip(kid, WALK_K, S["house"][0], S["house"][1], speed=1.0)
hb = kid.pose.bones["mixamorig:Head"]; hb.scale = (1.22,) * 3
h0, h1 = S["house"]
K0, K1 = PARK + V(1.2, 0.4, 0), V(HX0 + 0.35, -0.2, 0.145)
place(kroot, h0, K0, face(K0, K1)); place(kroot, h1, K1, face(K0, K1))
finalize_root(kroot)
for fc in fcurves(kroot):
    for k in fc.keyframe_points:
        if k.co.x == h0: k.interpolation = "LINEAR"
vis(kroot, CINEMA + rng("house"))

# --- ota (Lewis) va ona (Kate) ---
froot, father, fms = load("father", "Lewis.fbx")
mroot, mother, mms = load("mother", "Kate.fbx")
F_SEAT = seat_pos(KID_ROW, 1.24); M_SEAT = seat_pos(KID_ROW, 0.62)
place(froot, 1, F_SEAT, 0); place(mroot, 1, M_SEAT, 0)
strip(father, SIT_LAUGH, 1, S["family"][1], speed=0.9)
strip(mother, SIT_TALK, 1, S["family"][1], src=(200, 1300))
strip(father, WALK, h0, h1); strip(mother, FWALK, h0, h1)
F0, F1 = PARK + V(1.3, -1.3, 0), V(HX0 + 2.0, 0.1, 0.145)
M0_, M1_ = PARK + V(1.6, -0.5, 0), V(HX0 + 1.3, -0.3, 0.145)
place(froot, h0, F0, face(F0, F1)); place(froot, h1, F1, face(F0, F1))
place(mroot, h0, M0_, face(M0_, M1_)); place(mroot, h1, M1_, face(M0_, M1_))
LAY_F = BEDC + V(0.2, 0.42, MT + 0.03); LAY_M = BEDC + V(0.17, -0.42, MT + 0.03)
strip(father, LAY, S["wall"][0], END); strip(mother, LAY, S["wall"][0], END)
place(froot, S["wall"][0], LAY_F, -90); place(mroot, S["wall"][0], LAY_M, -90)
for r_ in (froot, mroot):
    finalize_root(r_)
    for fc in fcurves(r_):
        for k in fc.keyframe_points:
            if k.co.x == h0: k.interpolation = "LINEAR"
for r_ in (froot, mroot): vis(r_, CINEMA + rng("house", "wall", "tie", "crawl", "bedkick"))

# --- muloyim tomoshabin (Joe): faqat "polite" kadrida, Brian o'rnida turib orqaga o'girilgan ---
jroot, joe, jms = load("joe", "Joe.fbx")
place(jroot, 1, BR_SEAT + V(0.0, -0.32, 0.0), 180)
strip(joe, TALK, 1, END)
finalize_root(jroot)
vis(jroot, rng("polite"))

# --- fon tomoshabinlari ---
fill = []
for nm, fl, r, x, act in (("Megan", "Megan.fbx", 1, -1.86, SIT4), ("Jody", "Jody.fbx", 4, -2.48, SIT3),
                          ("David", "David.fbx", 5, 1.24, SIT_IDLE), ("Megan2", "Megan.fbx", 0, 1.86, SIT3)):
    rt, ar, ms_ = load(nm.lower(), fl)
    rt.location = seat_pos(r, x); strip(ar, act, 1, S["family"][1], speed=0.8)
    vis(rt, CINEMA); fill.append(rt)

# ---------------- tepki zarbalari: bola oyog'i eng oldinda bo'lgan kadrlar ----------------
KICKS = []
prev = None; ys = []
for f in range(1, S["family"][1] + 1):
    ys.append(W(kid, "LeftFoot", f).y)
for i in range(1, len(ys) - 1):
    if ys[i] < ys[i - 1] and ys[i] <= ys[i + 1]: KICKS.append(i + 1)
print("KICKS", KICKS)
# Brian har zarbada oldinga siltanadi, o'rindiq suyanchig'i silkinadi
bseat = seats[(BR_ROW, 0.0)]
bjolt = empty("brian_jolt", (0, 0, 0))
# root'ning ota-onasi sifatida jolt bo'sh ob'ekti (root kalitlari buzilmasin)
broot.parent = bjolt
for f in KICKS:
    if f < 4: continue
    key(bjolt, f - 1, loc=(0, 0, 0), rot=(0, 0, 0))
    key(bjolt, f + 1, loc=(0, -0.05, 0.01), rot=(0, 0, 0))
    key(bjolt, f + 6, loc=(0, 0, 0), rot=(0, 0, 0))
    key(bseat, f - 1, rot=(0, 0, 0)); key(bseat, f + 1, rot=(4, 0, 0)); key(bseat, f + 5, rot=(0, 0, 0))
key(bjolt, S["family"][1] + 1, loc=(0, 0, 0))
# Brian'ning jolt'i faqat o'tirgan qismda: oxirgi kalitdan keyin (0,0,0) qoladi

# ---------------- karavot tepkilari (bedkick) ----------------
BK0, BK1 = S["bedkick"]
BEDKICKS = list(range(BK0 + 3, END, 7))
for f in BEDKICKS:
    key(bed, f - 1, loc=(0, 0, 0)); key(bed, f + 1, loc=(0, 0, 0.07)); key(bed, f + 4, loc=(0, 0, 0))
LAYROOTS = (froot, mroot)
lj = empty("lay_jolt", (0, 0, 0))
for r_ in LAYROOTS: pass
# juftlik ham sakraydi: roots'ni bed'ga bog'lash o'rniga alohida jolt kalitlari (froot/mroot kalitlari CONSTANT)
fjolt = empty("fjolt"); mjolt = empty("mjolt"); froot.parent = fjolt; mroot.parent = mjolt
for jo, amp in ((fjolt, 0.075), (mjolt, 0.065)):
    key(jo, BK0 - 1, loc=(0, 0, 0))
    for f in BEDKICKS:
        key(jo, f - 1, loc=(0, 0, 0)); key(jo, f + 1, loc=(0, 0, amp)); key(jo, f + 4, loc=(0, 0, 0))

# tasmalar: "tie" kadrida bittadan paydo bo'ladi (ko'krak tasmasi Brian qo'lida tortiladi)
t0, t1 = S["tie"]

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
    dd = (tgt - pos).normalized()
    if abs(dd.z) > 0.95: q = Euler((0, 0, R(-90))).to_quaternion()            # tepadan: rasm tepasi = +X (bosh tomoni)
    if roll: q = q @ Euler((0, 0, R(roll))).to_quaternion()
    e = q.to_euler("XYZ", _prev[c.name]) if c.name in _prev else q.to_euler()
    _prev[c.name] = e.copy()
    c.location = pos; c.rotation_euler = e
    c.keyframe_insert("location", frame=f); c.keyframe_insert("rotation_euler", frame=f)
    if focus is not None and c.data.dof.use_dof:
        c.data.dof.focus_distance = (Vector(focus) - pos).length; c.data.keyframe_insert("dof.focus_distance", frame=f)
def move(name, lens, keys, fstop=None, focus_pt=None, step=1, lens_keys=None, shake=0.0, shake_frames=(), seed=1):
    """keys: [(t 0..1, pos, tgt)] — kadr ichida silliq (ease) harakat; shake_frames: zarba kadrlari."""
    a, b = S[name]; c = camera("cam_" + name, lens, fstop); CAMS[name] = c
    rnd = random.Random(seed)
    for f in range(a, b + 1, step):
        t = (f - a) / max(1, b - a); te = ease(t) * 0.6 + t * 0.4
        for i in range(len(keys) - 1):
            if keys[i][0] <= te <= keys[i + 1][0]: break
        k0, k1 = keys[i], keys[i + 1]; u = (te - k0[0]) / max(1e-6, k1[0] - k0[0])
        pos = lerp(V(*k0[1]), V(*k1[1]), u); tgt = lerp(V(*k0[2]), V(*k1[2]), u)
        amp = 0.0
        for kf in shake_frames:
            if 0 <= f - kf < 8: amp = max(amp, shake * (1 - (f - kf) / 8) ** 2)
        if amp: pos = pos + V(rnd.uniform(-amp, amp), rnd.uniform(-amp, amp), rnd.uniform(-amp, amp))
        fp = focus_pt(f) if callable(focus_pt) else focus_pt
        look(c, f, pos, tgt, focus=fp if fp is not None else tgt)
    if lens_keys:
        for t, l in lens_keys: c.data.lens = l; c.data.keyframe_insert("lens", frame=int(a + t * (b - a)))
    return c

# Brian boshi (o'tirgan holat)
sc.frame_set(10); BH = W(brian, "Head", 10) + V(0, -0.05, 0.08)       # yuz markazi
KH = W(kid, "Head", 10) + V(0, 0, 0.05); FH = W(father, "Head", 340); MH = W(mother, "Head", 340)
print("BRIAN HEAD", BH, "KID HEAD", KH)
fwd = V(0, -1, 0)
move("hook", 55, [(0, BH + V(0.12, -0.8, -0.04), BH + V(0, 0, 0.01)), (1, BH + V(0.06, -0.52, -0.02), BH + V(0, 0, 0.01))],
     fstop=1.8, shake=0.025, shake_frames=KICKS, seed=2)
move("kick", 20, [(0, (0.4, 3.75, 2.75), (-0.02, 2.3, 1.2)), (1, (0.33, 3.55, 2.62), (-0.02, 2.25, 1.2))], fstop=4.0,
     focus_pt=BH + V(0, 0.4, -0.2), shake=0.012, shake_frames=KICKS, seed=3)
move("polite", 26, [(0, (3.8, -1.6, 3.4), (0.3, 2.4, 1.3)), (1, (2.6, -1.8, 3.0), (0.2, 2.6, 1.4))], fstop=5.6,
     focus_pt=BR_SEAT + V(0, 0, 1.4))
move("anx", 60, [(0, BH + V(-0.3, -0.85, 0.02), BH), (1, BH + V(-0.15, -0.52, 0.0), BH)], fstop=2.0)
move("endure", 35, [(0, (3.6, 0.9, 2.0), BH + V(0, 0.5, -0.35)), (1, (3.3, 1.25, 2.05), BH + V(0, 0.5, -0.3))], fstop=3.5,
     focus_pt=BH, shake=0.01, shake_frames=KICKS, seed=4)
move("long", 70, [(0, BH + V(0.02, -0.75, 0.0), BH), (1, BH + V(0.0, -0.6, 0.0), BH)], fstop=2.8,
     shake=0.006, shake_frames=KICKS, seed=5)
FAM = (FH + MH + KH) / 3
move("family", 16, [(0, (0.45, 0.7, 2.5), FAM + V(-0.05, 0, -0.2)), (1, (0.5, 1.15, 2.38), FAM + V(-0.05, 0, -0.15))], fstop=3.2,
     focus_pt=MH, shake=0.01, shake_frames=KICKS, seed=6)
# mashina: kamera mashina bilan birga, past burchakdan, odam yonidan
ca0, ca1 = S["car"]
c = camera("cam_car", 22, 4.0); CAMS["car"] = c
rnd = random.Random(9)
for f in range(ca0, ca1 + 1):
    t = (f - ca0) / (ca1 - ca0); p = car_pos(f)
    man = p + V(0, 3.6, 0.35)
    pos = man + V(1.55 - 0.3 * t, 1.6 - 1.2 * t, 0.12 + 0.1 * t) + V(rnd.uniform(-0.01, 0.01), 0, rnd.uniform(-0.01, 0.01))
    look(c, f, pos, p + V(-0.1, 2.6, 0.45), roll=-6 + 4 * t, focus=man)
# uy: mashina ostidan (Brian ortidan) eshikka qarab
move("house", 18, [(0, BR_HOUSE + V(0.9, 2.0, 0.5), V(HX0 - 0.3, 0.0, 1.0)), (1, BR_HOUSE + V(0.7, 1.6, 0.42), V(HX0 - 0.3, 0.0, 1.05))], fstop=5.6,
     focus_pt=V(HX0 - 0.6, 0, 1.0))
move("wall", 20, [(0, (HX0 - 3.9, WC.y - 0.75, 1.2), (HX0, WC.y - 0.55, 1.5)), (1, (HX0 - 3.2, WC.y - 0.6, 1.3), (HX0, WC.y - 0.5, 1.5))],
     fstop=5.0, focus_pt=V(HX0 - 0.3, WIN[0] - 0.7, 1.4))
move("tie", 20, [(0, BEDC + V(-1.9, -1.9, 1.45), BEDC + V(0.0, -0.55, 0.75)), (1, BEDC + V(-1.4, -2.05, 1.3), BEDC + V(0.15, -0.6, 0.8))],
     fstop=4.0, focus_pt=BEDC + V(0.05, -BW_ / 2 - 0.4, 0.8))
move("crawl", 16, [(0, BEDC + V(-1.85, -1.6, 0.22), BEDC + V(-0.2, -0.6, 0.3)), (1, BEDC + V(-1.6, -1.25, 0.18), BEDC + V(-0.1, -0.3, 0.32))],
     fstop=5.0, focus_pt=lambda f: W(brian, "Hips", f))
move("bedkick", 17, [(0, BEDC + V(0.1, 0.0, 2.5), BEDC + V(0.11, 0.0, 0.8)), (1, BEDC + V(0.05, 0.0, 2.25), BEDC + V(0.05, 0.0, 0.8))],
     fstop=8.0, shake=0.03, shake_frames=BEDKICKS, seed=11)
# tepadan qarovchi kamera aylanishi: bosh kadr tepasida bo'lsin
cb = CAMS["bedkick"]
for fc in fcurves(cb):
    if fc.data_path == "rotation_euler":
        pass
for f in range(BK0, END + 1):
    sc.frame_set(f)
# kamera markerlari
for f, n in SHOTS:
    m = sc.timeline_markers.new(n, frame=f); m.camera = CAMS[n]
sc.camera = CAMS["hook"]

# ======================================================================
# 6) YORUG'LIK
# ======================================================================
w = bpy.data.worlds.new("world"); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes["Background"]
for i, (f, n) in enumerate(SHOTS):
    col, st = ((0.01, 0.015, 0.04), 1.0) if i < 7 else ((0.015, 0.025, 0.06), 1.0)
    if n in ("tie", "crawl", "bedkick"): col, st = (0.01, 0.015, 0.025), 1.0
    bg.inputs[0].default_value = (*col, 1); bg.inputs[1].default_value = st
    bg.inputs[0].keyframe_insert("default_value", frame=f); bg.inputs[1].keyframe_insert("default_value", frame=f)
interp(w.node_tree, "CONSTANT")

# --- kinoteatr: ekran nuri (miltillaydi), ship chiroqlari, yuz to'ldiruvchilari ---
scr_l = area("screen_light", (-1.2, HALL_Y0 + 1.0, 3.6), 1.0, (0.75, 0.82, 1.0), [(1, 0)], shape=(9.0, 4.0))
scr_l.rotation_euler = (R(90), 0, 0)
rs = random.Random(3)
for f in range(1, END + 1, 3):
    on = any(a <= f <= b for a, b in CINEMA)
    e = (rs.uniform(500, 900) if not (S["long"][0] <= f <= S["long"][1]) else rs.uniform(200, 1100)) if on else 0
    scr_l.data.energy = e; scr_l.data.keyframe_insert("energy", frame=f)
    v = rs.uniform(0, 1); scr_l.data.color = (0.7 + 0.3 * v, 0.8, 1.0 - 0.25 * v); scr_l.data.keyframe_insert("color", frame=f)
interp(scr_l.data, "LINEAR")
bht = empty("bhT", tuple(BH))
for y in (-6, -2, 2, 6):
    for x in (HALL_X0 + 0.8, HALL_X1 - 0.8):
        spot(f"dl{x}{y}", (x, y, HALL_Z - 0.05), empty("dlT", (x, y, 0)), (1.0, 0.75, 0.5), lights_for(CINEMA, 350), angle=60)
area("cin_fill", (0.5, -3.0, 5.5), 4.0, (0.45, 0.55, 1.0), lights_for(CINEMA, 260), target=empty("cfT", (0, 2.5, 1.2)))
area("face_key", tuple(BH + V(0.6, -1.0, 0.4)), 0.5, (0.8, 0.88, 1.0), lights_for(rng("hook", "anx", "long"), 18), target=bht)
area("face_rim", tuple(BH + V(-0.7, 0.6, 0.5)), 0.4, (1.0, 0.6, 0.35), lights_for(rng("hook", "anx", "long"), 10), target=bht)
famT = empty("famT", tuple(FAM))
area("fam_key", tuple(FAM + V(0.0, -1.6, 0.9)), 1.2, (0.85, 0.9, 1.0), lights_for(rng("family"), 70), target=famT)
area("kick_key", (1.5, 3.8, 3.0), 1.5, (0.8, 0.85, 1.0), lights_for(rng("kick", "endure"), 110), target=empty("kkT", (0, 2.4, 1.2)))

# --- ko'cha: oy (ko'k), chiroqlar (iliq) ---
moon = bpy.data.objects.new("moon", bpy.data.lights.new("moon", "SUN")); sc.collection.objects.link(moon)
moon.rotation_euler = (R(50), 0, R(-60)); moon.data.color = (0.55, 0.65, 1.0); moon.data.angle = R(1)
for f, e in lights_for(STREET, 0.35): moon.data.energy = e; moon.data.keyframe_insert("energy", frame=f)
interp(moon.data, "CONSTANT")
for i, (x, y, z) in enumerate(LAMPS):
    if -40 < y < 45:
        point(f"slamp{i}", (x, y, z), 0.3, (1.0, 0.7, 0.4), lights_for(rng("car", "house"), 900))
# mashina faralari va orqa chiroqlari (mashina bilan yuradi)
tail = point("taillight", (0, 2.7, 0.75), 0.4, (1.0, 0.05, 0.02), lights_for(rng("car"), 60)); tail.parent = car
hl = spot("headlights", (0, -2.8, 0.7), empty("hlT", (0, -12, 0.0), car), (1.0, 0.95, 0.85), lights_for(rng("car"), 1500), angle=60)
hl.parent = car
# uy: eshik yorug'i, ayvon chirog'i
point("porch_l", (HX0 - 0.4, 0.8, 2.1), 0.15, (1.0, 0.8, 0.5), lights_for(rng("house", "wall"), 120))
area("door_spill", (HX0 + 1.2, 0, 1.6), 1.2, (1.0, 0.78, 0.5), lights_for(rng("house"), 250), target=empty("dsT", (HX0 - 3, 0, 0)))
area("house_fill", (RX + 2.0, -2.0, 4.0), 3.0, (0.45, 0.55, 1.0), lights_for(rng("house", "wall"), 150), target=empty("hfT", (HX0, -2, 1.0)))
# yotoqxona: tungi chiroq (iliq), deraza orqali oy nuri, past to'ldiruvchi
point("nlamp", tuple(NS + V(0, 0, 0.95)), 0.12, (1.0, 0.72, 0.4), lights_for(BEDROOM, 60))
point("room_glow", tuple(BEDC + V(0.6, 0.2, 2.3)), 0.4, (1.0, 0.8, 0.55), lights_for(rng("wall"), 250))
area("moon_win", tuple(WC + V(-1.0, 0, 0.6)), 1.2, (0.5, 0.62, 1.0), lights_for(BEDROOM, 140), target=empty("mwT", tuple(BEDC + V(0, 0, 0.9))))
area("bed_top", tuple(BEDC + V(0.3, -0.3, 2.6)), 1.2, (0.85, 0.9, 1.0), lights_for(rng("tie", "bedkick"), 90), target=empty("btT", tuple(BEDC + V(0, 0, MT))))
area("floor_pool", tuple(BEDC + V(-0.8, -1.4, 2.5)), 0.8, (1.0, 0.85, 0.65), lights_for(rng("tie", "crawl"), 110), target=empty("fpT", tuple(BEDC + V(-0.3, -1.1, 0))))

# ======================================================================
# 7) RENDER
# ======================================================================
for o in cin: vis(o, CINEMA)
for o in strt: vis(o, STREET)
for o in bed_objs:
    if o.type != "EMPTY": vis(o, BEDROOM, recursive=False)
vis(STRAPS[2], [(t0, END)]); vis(STRAPS[1], [(t0, END)]); vis(STRAPS[0], [(t0 + 26, END)])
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
