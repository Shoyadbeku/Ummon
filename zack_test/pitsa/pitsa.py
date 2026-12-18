# Pitsaning oxirgi bo'lagi — Zack D. Films uslubida 21.7 s video (520 kadr, 24 fps, 9:16). Kadr rejasi: STORYBOARD.md
# Asos: zack_test/scene3.py + mixchar.py, yordamchilar tirnoq/tirnoq.py dan.
# Assetlar: zack_test/tools/get_pitsa.sh
# Render: OUT=/tmp/claude-0/frames/ SAMPLES=8 PCT=40 /tmp/claude-0/bvenv/bin/python -I zack_test/pitsa/pitsa.py --render
# Sinov:  FRAMES=30,100,200,340,500 PCT=30 OUT=/tmp/claude-0/test/ ... --render
import bpy, math, sys, os, random
HERE = os.path.dirname(os.path.abspath(__file__))
ZT = os.path.dirname(HERE)
sys.path.insert(0, ZT)
from mathutils import Vector, Matrix, Euler
import mixchar as mc

R = math.radians
V = Vector
OUT = os.environ.get("OUT", "/tmp/claude-0/frames/")
PH = os.environ.get("PH_DIR", "/tmp/claude-0/assets/ph/")
BK = os.environ.get("BK_DIR", "/tmp/claude-0/assets/bk/")
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = 24
END = 520
sc.frame_start, sc.frame_end = 1, END

# ---------------- kadrlar (ovoz so'zlariga bog'langan: kadr = round(t*24)+1) ----------------
SHOTS = [(1, "hook"), (46, "eyes"), (92, "reach"), (125, "notice"), (154, "offer"), (233, "brian"), (257, "jody"),
         (283, "refuse"), (325, "lift"), (361, "sad"), (407, "lewis"), (449, "point"), (482, "mine")]
S = {}
for i, (f, n) in enumerate(SHOTS):
    S[n] = (f, (SHOTS[i + 1][0] - 1) if i + 1 < len(SHOTS) else END)
F_STOP = 109       # "cho'zmang" — qo'l to'xtaydi (qizil chaqnash)
F_TURN = 128       # "Buni" — boshlar buriladi
F_XOHLASA = 441    # "xohlasa"
F_CHALG = 461      # "chalg'iting" — ishora
F_BREAK = 350      # pishloq iplari uziladi

# ---------------- yordamchilar ----------------
def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None); sc.collection.objects.link(o); o.location = loc; o.parent = parent
    o.empty_display_size = 0.05; return o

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

def mat(name, col, rough=0.5, metal=0.0, emit=0.0, alpha=1.0, coat=0.0, trans=0.0, sss=0.0, emit_col=None, sss_scale=None, ior=1.45):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal; b.inputs["Alpha"].default_value = alpha
    b.inputs["Coat Weight"].default_value = coat; b.inputs["Transmission Weight"].default_value = trans
    b.inputs["Subsurface Weight"].default_value = sss; b.inputs["IOR"].default_value = ior
    if sss_scale: b.inputs["Subsurface Scale"].default_value = sss_scale
    if emit:
        b.inputs["Emission Color"].default_value = (*(emit_col or col), 1); b.inputs["Emission Strength"].default_value = emit
    return m

def noise_mat(name, c1, c2, scale=20.0, rough=0.6, bump=0.0, detail=4.0, sss=0.0, coat=0.0, voronoi=None):
    """Ikki rang orasida shovqin; voronoi=(scale, rang, ulush) — dog'lar (yog')."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links; b = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord")
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = detail
    L.new(tc.outputs["Object"], nz.inputs["Vector"])
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = (*c1, 1); mx.inputs[7].default_value = (*c2, 1)
    L.new(nz.outputs["Fac"], mx.inputs["Factor"])
    col = mx.outputs[2]
    if voronoi:
        vs, vcol, frac = voronoi
        vo = N.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = vs; L.new(tc.outputs["Object"], vo.inputs["Vector"])
        nz2 = N.new("ShaderNodeTexNoise"); nz2.inputs["Scale"].default_value = vs * 0.7; L.new(tc.outputs["Object"], nz2.inputs["Vector"])
        mr = N.new("ShaderNodeMath"); mr.operation = "MULTIPLY_ADD"
        L.new(vo.outputs["Distance"], mr.inputs[0]); mr.inputs[1].default_value = 1.0; L.new(nz2.outputs["Fac"], mr.inputs[2])
        cr = N.new("ShaderNodeMapRange"); L.new(mr.outputs[0], cr.inputs[0])
        cr.inputs[1].default_value = 0.55 + frac; cr.inputs[2].default_value = 0.75 + frac; cr.inputs[3].default_value = 1.0; cr.inputs[4].default_value = 0.0
        m2 = N.new("ShaderNodeMix"); m2.data_type = "RGBA"; m2.inputs[7].default_value = (*vcol, 1)
        L.new(col, m2.inputs[6]); L.new(cr.outputs[0], m2.inputs["Factor"]); col = m2.outputs[2]
        rr = N.new("ShaderNodeMapRange"); L.new(cr.outputs[0], rr.inputs[0]); rr.inputs[3].default_value = rough; rr.inputs[4].default_value = 0.25
        L.new(rr.outputs[0], b.inputs["Roughness"])
    else:
        b.inputs["Roughness"].default_value = rough
    L.new(col, b.inputs["Base Color"])
    b.inputs["Subsurface Weight"].default_value = sss; b.inputs["Coat Weight"].default_value = coat
    if bump:
        bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump
        L.new(nz.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs[0], b.inputs["Normal"])
    return m

def pbr(name, folder, scale=1.0, tint=None, proj="BOX", coord="Object"):
    m = bpy.data.materials.new(name); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links; b = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale,) * 3
    L.new(tc.outputs[coord], mp.inputs[0])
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

def smooth(o):
    for p in o.data.polygons: p.use_smooth = True

def box(name, size, loc, m, rot=(0, 0, 0), parent=None, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(location=(0, 0, 0)); o = bpy.context.object
    o.name = name; o.scale = [s / 2 for s in size]; bpy.ops.object.transform_apply(scale=True)
    o.location = loc; o.rotation_euler = [R(a) for a in rot]
    o.data.materials.append(m)
    if bevel:
        bv = o.modifiers.new("bv", "BEVEL"); bv.width = bevel; bv.segments = 3; smooth(o)
    if parent: o.parent = parent
    return o

def cyl(name, r, depth, loc, m, rot=(0, 0, 0), parent=None, verts=40, bevel=0.0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=(0, 0, 0))
    o = bpy.context.object; o.name = name; o.data.materials.append(m); smooth(o)
    o.location = loc; o.rotation_euler = [R(a) for a in rot]
    if bevel:
        bv = o.modifiers.new("bv", "BEVEL"); bv.width = bevel; bv.segments = 3; bv.limit_method = "ANGLE"
    if parent: o.parent = parent
    return o

def sphere(name, r, loc, m, scale=(1, 1, 1), sub=2, parent=None):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r, location=(0, 0, 0))
    o = bpy.context.object; o.name = name; o.scale = scale; o.data.materials.append(m); smooth(o)
    o.location = loc
    if parent: o.parent = parent
    return o

def plane(name, size, loc, m, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0)); o = bpy.context.object
    o.name = name; o.scale = (size[0], size[1], 1); bpy.ops.object.transform_apply(scale=True); o.data.materials.append(m)
    o.location = loc; o.rotation_euler = [R(a) for a in rot]
    return o

def import_gltf(path, loc, rot_z=0.0, scale=1.0):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    root = empty(os.path.basename(path).split(".")[0] + "_grp", loc)
    for o in new:
        if o.parent is None: o.parent = root
    root.rotation_euler.z = R(rot_z); root.scale = scale if isinstance(scale, tuple) else (scale,) * 3
    return root, new

def area(name, loc, size, col, energy, target=None, keys=None):
    l = bpy.data.objects.new(name, bpy.data.lights.new(name, "AREA")); sc.collection.objects.link(l)
    l.data.size = size; l.data.color = col; l.location = loc; l.data.energy = energy
    if keys:
        for f, e in keys: l.data.energy = e; l.data.keyframe_insert("energy", frame=f)
        interp(l.data, "CONSTANT")
    l.visible_camera = False
    if target is not None:
        t = l.constraints.new("TRACK_TO"); t.target = target; t.track_axis = "TRACK_NEGATIVE_Z"; t.up_axis = "UP_Y"
    return l

def point(name, loc, r, col, energy):
    l = bpy.data.objects.new(name, bpy.data.lights.new(name, "POINT")); sc.collection.objects.link(l)
    l.data.shadow_soft_size = r; l.data.color = col; l.location = loc; l.visible_camera = False; l.data.energy = energy
    return l

def ease(t): return t * t * (3 - 2 * t)
def lerp(a, b, t): return a + (b - a) * t

# ======================================================================
# 1) XONA: ovqat xonasi. Stol markazi (0,0). Megan -Y tomonda (+Y ga qaraydi), deraza -X devorda.
# ======================================================================
X0, X1, Y0, Y1, HZ = -3.0, 3.2, -3.4, 2.6, 2.75
floor_m = pbr("floor", "laminate_floor_02", 0.6)
wall_m = pbr("wall", "painted_plaster_wall", 0.6, tint=(0.80, 0.68, 0.55))
plane("floor", (X1 - X0, Y1 - Y0), ((X0 + X1) / 2, (Y0 + Y1) / 2, 0), floor_m)
box("ceil", (X1 - X0, Y1 - Y0, 0.05), ((X0 + X1) / 2, (Y0 + Y1) / 2, HZ + 0.025), mat("ceil_m", (0.82, 0.8, 0.78), 0.8))
box("wall_B", (X1 - X0, 0.1, HZ), ((X0 + X1) / 2, Y1 + 0.05, HZ / 2), wall_m)
box("wall_F", (X1 - X0, 0.1, HZ), ((X0 + X1) / 2, Y0 - 0.05, HZ / 2), wall_m)
box("wall_R", (0.1, Y1 - Y0, HZ), (X1 + 0.05, (Y0 + Y1) / 2, HZ / 2), wall_m)
# chap devor (-X): katta deraza, ortida kechki osmon
WY0, WY1, WZ0, WZ1 = -1.3, 1.3, 0.85, 2.35
box("wall_L1", (0.1, WY0 - Y0, HZ), (X0 - 0.05, (Y0 + WY0) / 2, HZ / 2), wall_m)
box("wall_L2", (0.1, Y1 - WY1, HZ), (X0 - 0.05, (WY1 + Y1) / 2, HZ / 2), wall_m)
box("wall_L3", (0.1, WY1 - WY0, WZ0), (X0 - 0.05, (WY0 + WY1) / 2, WZ0 / 2), wall_m)
box("wall_L4", (0.1, WY1 - WY0, HZ - WZ1), (X0 - 0.05, (WY0 + WY1) / 2, (WZ1 + HZ) / 2), wall_m)
# osmon: pastda iliq shafaq, tepada to'q ko'k (gradient)
sky_m = bpy.data.materials.new("sky"); sky_m.use_nodes = True
N = sky_m.node_tree.nodes; L = sky_m.node_tree.links
for n in list(N):
    if n.type != "OUTPUT_MATERIAL": N.remove(n)
em = N.new("ShaderNodeEmission"); tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ")
L.new(tc.outputs["Generated"], sep.inputs[0])
ramp = N.new("ShaderNodeValToRGB"); L.new(sep.outputs["Y"], ramp.inputs[0])
ramp.color_ramp.elements[0].color = (1.0, 0.45, 0.18, 1); ramp.color_ramp.elements[1].color = (0.08, 0.14, 0.42, 1)
ramp.color_ramp.elements[0].position = 0.15; ramp.color_ramp.elements[1].position = 0.75
L.new(ramp.outputs[0], em.inputs[0]); em.inputs[1].default_value = 3.0
L.new(em.outputs[0], N["Material Output"].inputs[0])
plane("win_sky", (8.0, 5.0), (X0 - 2.5, 0.0, 1.6), sky_m, rot=(90, 0, 90))
# shahar chiroqlari (deraza ortida uzoqda kichik nuqtalar)
city_m = mat("city", (1.0, 0.75, 0.4), emit=8.0)
rnd = random.Random(3)
for i in range(60):
    box(f"cityl{i}", (0.02, 0.05, 0.03), (X0 - 2.3, rnd.uniform(-3.5, 3.5), rnd.uniform(0.2, 1.1)), city_m)
fr_m = mat("win_frame", (0.93, 0.93, 0.9), 0.4)
WC = ((WY0 + WY1) / 2, (WZ0 + WZ1) / 2)
for nm, sz, off in (("wf_t", (0.14, WY1 - WY0 + 0.1, 0.06), (0, 0, (WZ1 - WZ0) / 2)), ("wf_b", (0.22, WY1 - WY0 + 0.1, 0.06), (0.04, 0, -(WZ1 - WZ0) / 2)),
                    ("wf_l", (0.14, 0.06, WZ1 - WZ0), (0, -(WY1 - WY0) / 2, 0)), ("wf_r", (0.14, 0.06, WZ1 - WZ0), (0, (WY1 - WY0) / 2, 0)),
                    ("wf_m", (0.1, 0.05, WZ1 - WZ0), (0, 0, 0))):
    box(nm, sz, (X0 - 0.05 + off[0], WC[0] + off[1], WC[1] + off[2]), fr_m)
curt_m = noise_mat("curtain", (0.62, 0.5, 0.38), (0.5, 0.38, 0.28), scale=6.0, rough=0.9, bump=0.3)
for y in (WY0 - 0.25, WY1 + 0.25):
    c = box("curtain", (0.06, 0.55, 2.5), (X0 + 0.12, y, 1.3), curt_m)
    bpy.ops.object.select_all(action="DESELECT"); c.select_set(True); bpy.context.view_layer.objects.active = c
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.subdivide(number_cuts=20); bpy.ops.object.mode_set(mode="OBJECT")
    for v in c.data.vertices: v.co.x += 0.05 * math.sin(v.co.y * 40)
skirt_m = mat("skirt", (0.95, 0.95, 0.93), 0.4)
box("skirt_B", (X1 - X0, 0.02, 0.1), ((X0 + X1) / 2, Y1 - 0.01, 0.05), skirt_m)
box("skirt_F", (X1 - X0, 0.02, 0.1), ((X0 + X1) / 2, Y0 + 0.01, 0.05), skirt_m)
box("skirt_R", (0.02, Y1 - Y0, 0.1), (X1 - 0.01, (Y0 + Y1) / 2, 0.05), skirt_m)

# --- stol va stullar (Poly Haven) ---
TZ = 0.852                                   # stol balandligini qisqartirish (ustki yuza ~0.69)
tbl, tbl_objs = import_gltf(PH + "dining_table/dining_table.gltf", (0, 0, 0), 0, (1.0, 1.0, TZ))
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
TOP = sc.ray_cast(dg, V((0.0, 0.0, 1.5)), V((0, 0, -1)))[1].z
print("TOP", TOP)
CHZ = 1.12                                   # stul o'rindig'i ~0.51
SEATS = {"meg": V((-0.3, -0.79, 0)), "lew": V((0.45, -0.79, 0)), "jod": V((-0.3, 0.79, 0)), "bri": V((0.45, 0.79, 0))}
ROTZ = {"meg": 180.0, "lew": 180.0, "jod": 0.0, "bri": 0.0}
for k, p in SEATS.items():
    yoff = -0.03 if ROTZ[k] == 0 else 0.03
    import_gltf(PH + "dining_chair_02/dining_chair_02.gltf", (p.x, p.y + (0.06 if ROTZ[k] == 0 else -0.06), 0), ROTZ[k], (1.0, 1.0, CHZ))
# osma lampa (stol ustida)
lamp, lamp_objs = import_gltf(PH + "modern_ceiling_lamp_01/modern_ceiling_lamp_01.gltf", (0.05, 0.0, HZ - 1.173), 0, 1.0)
LAMP_P = V((0.05, 0.0, HZ - 1.173 + 0.3))
# orqa fon mebeli
import_gltf(PH + "Sofa_01/Sofa_01.gltf", (0.2, Y0 + 0.55, 0), 0, 1.0)      # Megan ortida (devorga orqa)
bpy.data.objects["Sofa_01_grp"].rotation_euler.z = R(0)
import_gltf(PH + "potted_plant_01/potted_plant_01.gltf", (X1 - 0.45, Y1 - 0.45, 0), 30, 1.25)
import_gltf(PH + "potted_plant_01/potted_plant_01.gltf", (X0 + 0.45, WY1 + 0.75, 0), 100, 1.0)
import_gltf(PH + "fancy_picture_frame_01/fancy_picture_frame_01.gltf", (0.1, Y1 - 0.02, 1.5), 0, 1.7)
# yon tomonda tokcha + chiroq (iliq amaliy yorug'lik)
side_m = mat("side_wood", (0.3, 0.18, 0.1), 0.45, coat=0.2)
box("sideboard", (0.5, 1.6, 0.8), (X1 - 0.3, -0.2, 0.4), side_m, bevel=0.01)
cyl("lamp2_shade", 0.17, 0.24, (X1 - 0.3, -0.6, 1.25), mat("shade", (1.0, 0.92, 0.78), 0.8, emit=2.0, emit_col=(1.0, 0.7, 0.4)))
cyl("lamp2_stem", 0.012, 0.35, (X1 - 0.3, -0.6, 0.97), mat("stem", (0.7, 0.6, 0.4), 0.3, metal=1.0))
for i, (dy, h, c) in enumerate(((0.1, 0.24, (0.55, 0.12, 0.1)), (0.14, 0.26, (0.12, 0.25, 0.45)), (0.17, 0.22, (0.75, 0.62, 0.3)), (0.21, 0.25, (0.2, 0.35, 0.2)))):
    box(f"book{i}", (0.18, 0.035, h), (X1 - 0.3, 0.2 + dy, 0.8 + h / 2), mat(f"bookm{i}", c, 0.6))

# ======================================================================
# 2) PITSA QUTISI, BO'LAK, TARELKALAR, STAKANLAR
# ======================================================================
card_out = noise_mat("card_out", (0.42, 0.27, 0.14), (0.34, 0.21, 0.1), scale=60.0, rough=0.85, bump=0.08)
card_in = noise_mat("card_in", (0.6, 0.47, 0.32), (0.52, 0.4, 0.26), scale=40.0, rough=0.8, bump=0.05,
                    voronoi=(9.0, (0.45, 0.28, 0.12), 0.0))
BW, BH = 0.38, 0.045
B0 = V((-0.17, -0.24, TOP))                     # quti markazi (Megan oldida)
BOX = empty("BOX", tuple(B0))
box("box_bottom", (BW, BW, 0.004), (0, 0, 0.002), card_in, parent=BOX)
for i, (dx, dy, sx, sy) in enumerate(((BW / 2, 0, 0.004, BW), (-BW / 2, 0, 0.004, BW), (0, -BW / 2, BW, 0.004), (0, BW / 2, BW, 0.004))):
    box(f"box_wall{i}", (sx, sy, BH), (dx, dy, BH / 2), card_out, parent=BOX)
lid_h = empty("lid_hinge", (0, BW / 2, BH), BOX)
lid = box("box_lid", (BW, BW, 0.004), (0, BW / 2, 0), card_out, parent=lid_h)
for i, (dx, dy, sx, sy) in enumerate(((BW / 2, BW / 2, 0.004, BW), (-BW / 2, BW / 2, 0.004, BW), (0, BW, BW, 0.004))):
    box(f"lid_wall{i}", (sx, sy, 0.035), (dx, dy, -0.0175), card_out, parent=lid_h)
lid_h.rotation_euler = (R(-1.5), 0, 0)              # qopqoq to'liq ochiq, quti ortida stolga yotadi (cheti pastga)
lid_h.location.z = 0.037
# ichida ushoqlar
crumb_m = noise_mat("crumb", (0.78, 0.55, 0.28), (0.6, 0.38, 0.18), scale=200, rough=0.7)
rnd = random.Random(9)
for i in range(30):
    s = rnd.uniform(0.002, 0.006)
    o = sphere(f"crumb{i}", s, (rnd.uniform(-0.16, 0.16), rnd.uniform(-0.16, 0.16), 0.005 + s * 0.4), crumb_m,
               scale=(1, rnd.uniform(0.6, 1.4), 0.6), sub=1, parent=BOX)
# --- bo'lak (BlenderKit skaneri). Uchini +Y ga, qobig'ini -Y ga (Megan tomonga) qaratamiz ---
SL = empty("SLICE")                               # bo'lak harakati shu bo'sh ob'ektda (dunyo koordinatasi)
sl_root, sl_objs = import_gltf(BK + "46f7e509_u.glb", (0, 0, 0), 0, 1.0)
for o in sl_objs:
    if o.type != "MESH": continue
    for m in o.data.materials:
        N = m.node_tree.nodes; L = m.node_tree.links; b = next(n for n in N if n.type == "BSDF_PRINCIPLED")
        src = b.inputs["Base Color"].links[0].from_socket
        hs = N.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = 1.7; hs.inputs["Value"].default_value = 0.85
        L.new(src, hs.inputs["Color"]); L.new(hs.outputs[0], b.inputs["Base Color"])
        b.inputs["Coat Weight"].default_value = 0.25; b.inputs["Coat Roughness"].default_value = 0.2   # yog' yaltirashi
bpy.context.view_layer.update()
pts = [o.matrix_world @ v.co for o in sl_objs if o.type == "MESH" for v in o.data.vertices]
cen = sum(pts, V()) / len(pts)
tip = max(pts, key=lambda p: (V((p.x, p.y, 0)) - V((cen.x, cen.y, 0))).length)
d = V((tip.x - cen.x, tip.y - cen.y, 0)).normalized()
zmin = min(p.z for p in pts)
ang = math.atan2(d.x, d.y)                        # uchi yo'nalishini +Y ga burish uchun
sl_root.location = (-cen.x, -cen.y, -zmin)
pivot = empty("slice_pivot", (0, 0, 0), SL); pivot.rotation_euler.z = ang
sl_root.parent = pivot
bpy.context.view_layer.update()
L_SL = (tip - cen).length                          # markazdan uchigacha
print("slice len", L_SL, "ang", math.degrees(ang))
SL_IN = B0 + V((0.03, -0.01, 0.004))
SL.rotation_euler = (0, 0, R(15))
# qobiq chekkasi (ushlash nuqtasi) — bo'lak markazidan -Y tomonda
GRIP = empty("grip", (0.0, -L_SL * 0.85, 0.035), SL)
TIPE = empty("tip_e", (0.0, L_SL * 0.9, 0.01), SL)
# --- tarelkalar, qobiqlar, stakanlar, salfetkalar ---
plate_m = mat("plate", (0.95, 0.95, 0.93), 0.15, coat=0.6)
crust_m = noise_mat("crust", (0.72, 0.45, 0.2), (0.55, 0.3, 0.12), scale=40, rough=0.65, bump=0.3)
glass_m = mat("glass", (0.95, 0.97, 1.0), 0.02, trans=1.0, ior=1.5)
soda_m = mat("soda", (0.12, 0.03, 0.01), 0.05, trans=0.6, ior=1.34)
nap_m = noise_mat("napkin", (0.92, 0.9, 0.85), (0.85, 0.82, 0.78), scale=30, rough=0.9, bump=0.1)
def fwd(k): return V((0, 1, 0)) if ROTZ[k] == 180 else V((0, -1, 0))
def rgt(k): return V((1, 0, 0)) if ROTZ[k] == 180 else V((-1, 0, 0))
for k, p in SEATS.items():
    pc = V((p.x, p.y, TOP)) + fwd(k) * 0.42
    if k == "meg": pc += rgt(k) * -0.12
    cyl(f"plate_{k}", 0.12, 0.012, tuple(pc + V((0, 0, 0.006))), plate_m, bevel=0.004)
    cyl(f"plate_rim_{k}", 0.125, 0.006, tuple(pc + V((0, 0, 0.014))), plate_m, bevel=0.002)
    if k != "meg":
        for j in range(2 if k != "jod" else 1):
            bpy.ops.mesh.primitive_torus_add(major_radius=0.07, minor_radius=0.012, major_segments=24, minor_segments=10,
                                             location=tuple(pc + V((0.02 * j, 0.03 * j, 0.03))))
            t = bpy.context.object; t.name = f"crust_{k}{j}"; t.data.materials.append(crust_m); smooth(t)
            bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.object.mode_set(mode="OBJECT")
            for v in t.data.vertices:                 # faqat yoyning bir qismi qoladi
                a_ = math.atan2(v.co.y, v.co.x)
                if a_ < -0.9 or a_ > 0.9: v.co *= 0.0
            t.rotation_euler = (0, 0, R(random.uniform(0, 360))); t.scale = (1, 1, 0.8)
    gp = pc + rgt(k) * (0.2 if k != "meg" else -0.22) + fwd(k) * 0.08
    g = cyl(f"glass_{k}", 0.035, 0.12, tuple(gp + V((0, 0, 0.06))), glass_m, verts=32)
    sol = g.modifiers.new("s", "SOLIDIFY"); sol.thickness = 0.003
    cyl(f"soda_{k}", 0.031, 0.07, tuple(gp + V((0, 0, 0.04))), soda_m, verts=32)
    box(f"nap_{k}", (0.12, 0.12, 0.003), tuple(pc + rgt(k) * (-0.2 if k != "meg" else -0.36) + V((0, 0, 0.0015))), nap_m, rot=(0, 0, random.uniform(-15, 15)))
# gazli ichimlik shishasi stol o'rtasida
bot_m = mat("bottle", (0.15, 0.05, 0.02), 0.05, trans=0.7, ior=1.45, coat=0.5)
cyl("bottle", 0.045, 0.24, (0.35, 0.05, TOP + 0.12), bot_m)
cyl("bottle_neck", 0.018, 0.08, (0.35, 0.05, TOP + 0.28), bot_m)
cyl("bottle_cap", 0.019, 0.015, (0.35, 0.05, TOP + 0.325), mat("cap", (0.8, 0.05, 0.05), 0.3))
label = cyl("bottle_label", 0.0455, 0.08, (0.35, 0.05, TOP + 0.11), mat("label", (0.85, 0.1, 0.08), 0.5))

# ======================================================================
# 3) QAHRAMONLAR (Mixamo) + harakatlar + IK
# ======================================================================
def A_(f):
    a = mc.load_action(f, inplace=False); sc.render.fps = 24; return a
def load(name, file):
    root, arm, ms = mc.load_character(name, file); sc.render.fps = 24
    for o in ms:
        for m in o.data.materials:
            if not m or not m.use_nodes: continue
            for n in m.node_tree.nodes:
                if n.type == "BSDF_PRINCIPLED":
                    for l in list(n.inputs["Specular IOR Level"].links): m.node_tree.links.remove(l)
                    n.inputs["Specular IOR Level"].default_value = 0.35
                    if "hair" not in m.name.lower():
                        for l in list(n.inputs["Roughness"].links): m.node_tree.links.remove(l)
                        n.inputs["Roughness"].default_value = 0.5
                    n.inputs["Coat Weight"].default_value = 0.0
    return root, arm, ms
CH = {}
for k, f in (("meg", "Megan.fbx"), ("lew", "Lewis.fbx"), ("jod", "Jody.fbx"), ("bri", "Brian.fbx")):
    CH[k] = load(k, f)
IDLE = A_("Seated_Idle.fbx"); TALK = A_("Sitting_Talking.fbx"); DISAP = A_("Sitting_Disapproval.fbx")
SAD = A_("Sitting_Disbelief_2.fbx"); IDLE3 = A_("Sitting_Idle_3.fbx"); TALK6 = A_("Talking_6.fbx")

def strip(k, act, start, end, src=None, speed=1.0):
    s = mc.add_strip(CH[k][1], act, start, speed=speed, blend=0, hold=False, src=src)
    rep = (end - start + 1) / max(1.0, (s.frame_end - s.frame_start))
    if rep > 1.0: s.repeat = rep
    return s
# harakat ro'yxati (almashish faqat kesishlarda)
SEG = {
    "meg": [(1, 360, IDLE, (1, 126)), (361, END, IDLE, (20, 126))],
    "lew": [(1, END, IDLE, (40, 126))],
    "jod": [(1, 282, TALK, (100, 700)), (283, 324, DISAP, (25, 119)), (325, END, TALK, (300, 900))],
    "bri": [(1, END, IDLE3, (1, 130))],
}
for k, segs in SEG.items():
    for a, b, act, src in segs: strip(k, act, a, b, src)
HIPS_Z = 0.61
def settle(k):
    """Har segment boshida Hips ni o'rindiq ustiga qo'yish (root CONSTANT kalitlar)."""
    root, arm, _ = CH[k]
    root.rotation_euler.z = R(ROTZ[k])
    tgt = V((SEATS[k].x, SEATS[k].y, HIPS_Z))
    for a, b, act, src in SEG[k]:
        root.location = (0, 0, 0); root.keyframe_insert("location", frame=a)
        sc.frame_set(a)
        h = arm.matrix_world @ arm.pose.bones["mixamorig:Hips"].head
        root.location = tgt - h; root.keyframe_insert("location", frame=a)
    interp(root, "CONSTANT")
for k in CH: settle(k)

# --- IK / qarash rig'i ---
FING = ("Index", "Middle", "Ring", "Pinky", "Thumb")
class Rig:
    def __init__(self, k):
        self.k = k; root, arm, _ = CH[k]; self.arm = arm; pb = arm.pose.bones
        self.looks = []; self.last = None; self.lastf = -99
        self.look = empty(k + "_look"); hd = pb["mixamorig:Head"].constraints.new("DAMPED_TRACK")
        hd.target = self.look; hd.track_axis = "TRACK_Z"; self.hd = hd
        nk = pb["mixamorig:Neck"].constraints.new("DAMPED_TRACK"); nk.target = self.look; nk.track_axis = "TRACK_Z"; self.nk = nk
        self.side = {}
        for s in ("Right", "Left"):
            T = empty(f"{k}_{s}_t"); P_ = empty(f"{k}_{s}_pole"); Y_ = empty(f"{k}_{s}_y"); Z_ = empty(f"{k}_{s}_z")
            ik = pb[f"mixamorig:{s}ForeArm"].constraints.new("IK"); ik.target = T; ik.chain_count = 2; ik.use_tail = True
            ik.pole_target = P_; ik.pole_angle = R(-90 if s == "Right" else -90)
            dt = pb[f"mixamorig:{s}Hand"].constraints.new("DAMPED_TRACK"); dt.target = Y_; dt.track_axis = "TRACK_Y"
            lt = pb[f"mixamorig:{s}Hand"].constraints.new("LOCKED_TRACK"); lt.target = Z_; lt.track_axis = "TRACK_Z"; lt.lock_axis = "LOCK_Y"
            curl = {}
            for fn in FING:
                for j in (1, 2, 3):
                    b = pb.get(f"mixamorig:{s}Hand{fn}{j}")
                    if not b: continue
                    c = b.constraints.new("TRANSFORM"); c.target = arm; c.subtarget = f"mixamorig:{s}Hand"
                    c.map_from = "LOCATION"; c.from_min_x = -1.0; c.from_max_x = 0.0; c.map_to = "ROTATION"
                    c.to_max_x_rot = R(55 if fn != "Thumb" else 25); c.owner_space = "LOCAL"; c.target_space = "LOCAL"
                    c.mix_mode_rot = "ADD"; c.map_to_x_from = "X"; c.influence = 0.0
                    curl.setdefault(fn, []).append(c)
            self.side[s] = dict(T=T, P=P_, Y=Y_, Z=Z_, ik=ik, dt=dt, lt=lt, curl=curl)
            self.infl([ik, dt, lt] + [c for v in curl.values() for c in v], 1, 0.0)
    @staticmethod
    def infl(cons, f, v):
        for c in cons: c.influence = v; c.keyframe_insert("influence", frame=f)
    def arm_on(self, s, f0, f1, ramp=4, grip=0.0, point=False):
        d = self.side[s]; cons = [d["ik"], d["dt"], d["lt"]]
        self.infl(cons, f0 - ramp, 0.0); self.infl(cons, f0, 1.0); self.infl(cons, f1, 1.0); self.infl(cons, f1 + ramp, 0.0)
        cl = [c for fn, v in d["curl"].items() for c in v if not (point and fn == "Index")]
        if grip:
            self.infl(cl, f0 - ramp, 0.0); self.infl(cl, f0, grip); self.infl(cl, f1, grip); self.infl(cl, f1 + ramp, 0.0)
    def look_on(self, f0, f1, ramp=4, w=0.85):
        self.looks.append((f0, f1, ramp, w))
    def look_finalize(self):
        def W(f):
            v = 0.0
            for f0, f1, ramp, w in self.looks:
                if f0 <= f <= f1: v = max(v, w)
                elif f0 - ramp < f < f0: v = max(v, w * (f - (f0 - ramp)) / ramp)
                elif f1 < f < f1 + ramp: v = max(v, w * ((f1 + ramp) - f) / ramp)
            return v
        prev = None
        for f in range(1, END + 2):
            v = W(f)
            if v != prev:
                self.infl([self.hd], f, v); self.infl([self.nk], f, v * 0.4)
                if prev is not None and f > 2:
                    self.infl([self.hd], f - 1, prev); self.infl([self.nk], f - 1, prev * 0.4)
                prev = v
        for fc in fcurves(self.arm):
            if "influence" in fc.data_path and ("Head" in fc.data_path or "Neck" in fc.data_path):
                for k_ in fc.keyframe_points: k_.interpolation = "LINEAR"
    def hand(self, s, f, p, fdir, palm, pole=None):
        """p: bilak nuqtasi, fdir: barmoqlar yo'nalishi, palm: kaft normali (dunyo)."""
        d = self.side[s]
        key(d["T"], f, loc=tuple(p)); key(d["Y"], f, loc=tuple(p + fdir.normalized() * 0.3))
        key(d["Z"], f, loc=tuple(p + palm.normalized() * 0.3))
        if pole is None:
            sh = SEATS[self.k] + V((0, 0, 1.0)) + rgt(self.k) * (0.2 if s == "Right" else -0.2)
            pole = sh + rgt(self.k) * (0.45 if s == "Right" else -0.45) - fwd(self.k) * 0.3 - V((0, 0, 0.45))
        key(d["P"], f, loc=tuple(pole))
    def lookat(self, f, p, dur=5, hold=True):
        if hold and self.last is not None and f - dur > self.lastf:
            key(self.look, f - dur, loc=tuple(self.last))
        key(self.look, f, loc=tuple(p)); self.last = V(p); self.lastf = f
RG = {k: Rig(k) for k in CH}
def head_pos(k, f, off=(0, 0.08, 0.06)):
    sc.frame_set(f); arm = CH[k][1]; pb = arm.pose.bones["mixamorig:Head"]
    m = arm.matrix_world @ pb.matrix
    rot = m.to_quaternion()
    return m.translation + rot @ V(off)
UP = V((0, 0, 1))
M_F, M_R = fwd("meg"), rgt("meg")
# yuz nuqtalari (o'lchangan: Head + (0, 0.09, 0.09), 60-kadr)
FACES = {"meg": V((-0.28, -0.537, 1.125)), "lew": V((0.447, -0.552, 1.194)), "jod": V((-0.37, 0.69, 1.275)), "bri": V((0.459, 0.622, 1.253))}
MH = FACES["meg"]

# --- bo'lak harakati (dunyo) ---
SLP = {}
def slk(f, p, rz=15.0, rx=0.0, ry=0.0):
    SLP[f] = (V(p), rz); key(SL, f, loc=tuple(p), rot=(rx, ry, rz))
slk(1, SL_IN)
LI0, LI1 = S["lift"]
slk(LI0 + 6, SL_IN)
UPP = SL_IN + V((0, -0.06, 0.16))
slk(LI1, UPP, 10, 8)
SAD_P = SEATS["meg"] + M_F * 0.38 + M_R * 0.12 + V((0, 0, 0.86))
slk(S["sad"][0], SAD_P, 5, 25)                     # xafa: qo'lda, qobiq pastda
slk(S["sad"][1], SAD_P + V((0, 0, -0.01)), 5, 25)
slk(S["lewis"][0], SAD_P + M_R * 0.04, 0, 20)
slk(S["point"][1], SAD_P + M_R * 0.02, 0, 20)
MOUTH = MH + M_F * 0.04 + V((0, 0, -0.07))
slk(S["mine"][0], SAD_P + M_R * 0.02, 0, 20)
slk(S["mine"][0] + 16, MOUTH + M_F * 0.17 + V((0, 0, 0.07)), 180, -14, 0)
slk(END, MOUTH + M_F * 0.13 + V((0, 0, 0.075)), 180, -15, 0)
interp(SL, "BEZIER")

# --- MEGAN ---
mg = RG["meg"]
# 2: ko'zi bo'lakda
mg.lookat(1, SL_IN + V((0, 0, 0.02))); mg.look_on(30, S["notice"][1], ramp=8, w=0.7)
# 3: qo'l bo'lakka otiladi, "cho'zmang" da to'xtaydi
RE0, RE1 = S["reach"]
rest_R = SEATS["meg"] + M_F * 0.42 + M_R * 0.22 + V((0, 0, TOP + 0.03 - 0.0))
rest_R.z = TOP + 0.03
over = SL_IN + V((0, -0.06, 0.09))
mg.hand("Right", RE0, rest_R, M_F, -UP)
mg.hand("Right", RE0 + 6, lerp(rest_R, over, 0.35) + V((0, 0, 0.05)), M_F, -UP)
mg.hand("Right", F_STOP, over, M_F + V((0, 0, -0.3)), -UP)
mg.hand("Right", F_STOP + 4, over + V((0, -0.015, 0.01)), M_F, -UP)
mg.hand("Right", RE1, over + V((0, -0.06, 0.02)), M_F, -UP)
mg.arm_on("Right", RE0, RE1, ramp=2, grip=0.15)
# 5: qutini suradi (o'ng qo'l qutining old chetida)
OF0, OF1 = S["offer"]
B1 = B0 + V((0.16, 0.3, 0)); BOX_R1 = -20
key(BOX, 1, loc=tuple(B0), rot=(0, 0, 0)); key(BOX, OF0 + 10, loc=tuple(B0), rot=(0, 0, 0))
key(BOX, OF0 + 42, loc=tuple(B1), rot=(0, 0, BOX_R1))
def box_edge(p, rz): return p + Matrix.Rotation(R(rz), 3, "Z") @ V((0.02, -BW / 2 - 0.035, 0.03))
mg.hand("Right", OF0, box_edge(B0, 0) + V((0, -0.08, 0.06)), M_F, -UP)
mg.hand("Right", OF0 + 10, box_edge(B0, 0), M_F + V((0, 0, -0.4)), -M_F * 0.6 - UP)
mg.hand("Right", OF0 + 42, box_edge(B1, BOX_R1), M_F + V((0, 0, -0.4)), -M_F * 0.6 - UP)
mg.hand("Right", OF0 + 54, box_edge(B1, BOX_R1) + V((-0.05, -0.12, 0.1)), M_F + M_R * 0.5, UP * 0.6 + M_F * 0.3)    # kaft ochiq: "oling"
mg.hand("Right", OF1, box_edge(B1, BOX_R1) + V((-0.06, -0.16, 0.12)), M_F + M_R * 0.5, UP * 0.6 + M_F * 0.3)
mg.arm_on("Right", OF0, OF1, ramp=3)
mg.lookat(OF0, FACES["jod"]); mg.look_on(OF0 + 40, OF1, ramp=8, w=0.6)
# bo'lak quti bilan birga siljiydi (quti ichida)
def box_world(p_local, bpos, brz): return bpos + Matrix.Rotation(R(brz), 3, "Z") @ p_local
slp_local = SL_IN - B0
slk(OF0 + 10, SL_IN)
slk(OF0 + 42, box_world(slp_local, B1, BOX_R1), 15 + BOX_R1)
# 8: Brian qutini qaytarib suradi
RF0, RF1 = S["refuse"]
key(BOX, RF0, loc=tuple(B1), rot=(0, 0, BOX_R1)); key(BOX, RF0 + 6, loc=tuple(B1), rot=(0, 0, BOX_R1))
key(BOX, RF0 + 30, loc=tuple(B0), rot=(0, 0, 0))
slk(RF0 + 6, box_world(slp_local, B1, BOX_R1), 15 + BOX_R1)
slk(RF0 + 30, SL_IN)
interp(BOX, "BEZIER")
br = RG["bri"]; B_F, B_R = fwd("bri"), rgt("bri")
def box_back(p, rz): return p + Matrix.Rotation(R(rz), 3, "Z") @ V((0.04, BW / 2 + 0.035, 0.03))
br.hand("Right", RF0, box_back(B1, BOX_R1) + V((0, 0.1, 0.08)), B_F, -UP)
br.hand("Right", RF0 + 6, box_back(B1, BOX_R1), B_F + V((0, 0, -0.4)), -B_F * 0.6 - UP)
br.hand("Right", RF0 + 30, box_back(B0, 0), B_F + V((0, 0, -0.4)), -B_F * 0.6 - UP)
br.hand("Right", RF1, box_back(B0, 0) + V((0, 0.15, 0.08)), B_F, -UP)
br.arm_on("Right", RF0, RF1, ramp=3)
# 9: Megan bo'lakni sekin oladi: qo'l qobiqda (GRIP), bo'lak bilan birga
key(GRIP, 1, loc=(0.0, -L_SL * 0.85, 0.035))
gw = lambda: GRIP.matrix_world.translation
def hand_on_slice(f0, f1, step=2):
    for f in list(range(f0, f1 + 1, step)) + [f1]:
        sc.frame_set(f)
        g = GRIP.matrix_world.translation.copy(); t_ = TIPE.matrix_world.translation.copy()
        mg.hand("Right", f, g + V((0, 0, 0.03)), t_ - g, -UP * 0.8 + M_R * 0.4)
hand_on_slice(LI0, END)
mg.arm_on("Right", LI0, END, ramp=2, grip=0.6)
mg.lookat(LI0, SL_IN); mg.lookat(LI1, UPP)
mg.look_on(LI0, LI1, ramp=2, w=0.6)
# 10: xafa — bosh bo'lakka qarab pastga
mg.lookat(S["sad"][0], SAD_P + V((0, 0.1, -0.25))); mg.look_on(S["sad"][0], S["sad"][1], ramp=1, w=0.9)
# 12: chap qo'l bilan derazaga ishora, bosh ham derazaga
PO0, PO1 = S["point"]
WIN_T = V((-3.4, 0.3, 1.55))
lsh = SEATS["meg"] + V((0, 0, 1.0)) - M_R * 0.2
mg.hand("Left", PO0, lsh + M_F * 0.25 - V((0, 0, 0.3)), M_F, -UP)
mg.hand("Left", F_CHALG - 3, lsh + M_F * 0.2 - M_R * 0.15 + V((0, 0, 0.05)), WIN_T - lsh, -M_F)
mg.hand("Left", F_CHALG + 1, lsh + (WIN_T - lsh).normalized() * 0.5, WIN_T - lsh, -UP)
mg.hand("Left", PO1, lsh + (WIN_T - lsh).normalized() * 0.52, WIN_T - lsh, -UP)
mg.arm_on("Left", PO0 + 4, PO1 + 2, ramp=4, grip=0.9, point=True)
mg.lookat(PO0, WIN_T); mg.look_on(F_CHALG - 2, PO1, ramp=3, w=0.7)
# 13: "Meniki" — kameraga/bo'lakka
mg.lookat(S["mine"][0], MOUTH + M_F * 0.6 + V((0, 0, -0.1))); mg.look_on(S["mine"][0] + 2, END, ramp=2, w=0.45)

# --- DO'STLAR: qarashlar ---
others = ("jod", "bri", "lew")
for k in others:
    RG[k].lookat(1, SL_IN)
# 1-3: hamma o'zaro gaplashadi (qarash yo'q); 4: "Buni" da hamma Meganga
for k in others:
    RG[k].lookat(F_TURN - 6, MH); RG[k].look_on(F_TURN, S["offer"][0] + 30, ramp=3, w=0.9)
# 5: taklif — qutiga qarashadi
for k in ("jod", "bri"):
    RG[k].lookat(S["offer"][0] + 31, B1 + V((0, 0, 0.05)))
    RG[k].look_on(S["offer"][0] + 38, S["offer"][1], ramp=6, w=0.7)
# 6: Brian bo'lakka qaraydi, keyin ko'zini olib qochadi; 7: Jody ham
BRI0, BRI1 = S["brian"]; JO0, JO1 = S["jody"]
br.lookat(BRI0, B1 + V((0, 0, 0.03))); br.lookat(BRI0 + 10, B1 + V((0, 0, 0.03)))
br.lookat(BRI0 + 15, FACES["bri"] + B_F * 0.5 - B_R * 0.25 + V((0, 0, -0.45)))
br.look_on(BRI0, BRI1, ramp=1, w=0.9)
jd = RG["jod"]; J_F, J_R = fwd("jod"), rgt("jod")
jd.lookat(JO0, B1 + V((0, 0, 0.03))); jd.lookat(JO0 + 8, B1 + V((0, 0, 0.03)))
jd.lookat(JO0 + 13, FACES["jod"] + J_F * 0.5 + J_R * 0.25 + V((0, 0, -0.45)))
jd.look_on(JO0, JO1, ramp=1, w=0.9)
# 8: rad etish — Brian va Lewis bosh chayqaydi (qarash nuqtasi chapga-o'ngga)
for k, ph in (("bri", 0), ("lew", 3)):
    rg = RG[k]; c = FACES[k] + fwd(k) * 0.8 + V((0, 0, -0.15))
    for i, f in enumerate(range(RF0, RF1 + 1, 5)):
        s_ = 1 if ((i + ph // 3) % 2) else -1
        rg.lookat(f + ph, c + rgt(k) * 0.35 * s_, hold=False)
    rg.look_on(RF0, RF1, ramp=1, w=0.8)
# Lewis: kafti bilan "yo'q, rahmat"
lw = RG["lew"]; L_F, L_R = fwd("lew"), rgt("lew")
lsh_r = SEATS["lew"] + V((0, 0, 1.02)) + L_R * 0.2
for i, f in enumerate(range(RF0, RF1 + 1, 6)):
    s_ = 1 if i % 2 else -1
    lw.hand("Right", f, lsh_r + L_F * 0.32 + L_R * (0.03 + 0.06 * s_) + V((0, 0, -0.02)), UP + L_R * 0.15 * s_, L_F)
lw.arm_on("Right", RF0 + 2, RF1, ramp=3)
# Jody: barmoq qimirlatadi (Sitting_Disapproval) + qarash Meganga
jd.lookat(RF0, MH); jd.look_on(RF0, RF1, ramp=1, w=0.5)
# 11: Lewis chap qo'li bo'lakka cho'ziladi, ko'zi bo'lakda
LE0, LE1 = S["lewis"]
lsh_l = SEATS["lew"] + V((0, 0, 1.02)) - L_R * 0.2
sc.frame_set(LE0)
lw.hand("Left", LE0, lsh_l + L_F * 0.3 - V((0, 0, 0.32)), L_F, -UP)
def slice_pt(f, off=(0, 0.04, 0.04)):
    sc.frame_set(f); return SL.matrix_world @ V(off)
lw.hand("Left", LE0 + 14, lerp(lsh_l + L_F * 0.3 - V((0, 0, 0.25)), slice_pt(LE0 + 14), 0.6), slice_pt(LE0 + 14) - lsh_l, -UP)
lw.hand("Left", F_XOHLASA, slice_pt(F_XOHLASA) + V((0.02, 0, 0.06)), slice_pt(F_XOHLASA) - lsh_l, -UP)
lw.hand("Left", LE1, slice_pt(LE1) + V((0.03, 0, 0.06)), slice_pt(LE1) - lsh_l, -UP)
lw.hand("Left", S["point"][0] + 10, slice_pt(LE1) + V((0.03, 0, 0.06)), slice_pt(LE1) - lsh_l, -UP)
lw.hand("Left", F_CHALG + 8, lsh_l + L_F * 0.25 - V((0, 0, 0.2)), L_F, -UP)
lw.arm_on("Left", LE0 + 2, F_CHALG + 4, ramp=4, grip=0.3)
lw.lookat(LE0, slice_pt(LE0)); lw.lookat(F_CHALG - 1, slice_pt(F_CHALG))
lw.look_on(LE0, F_CHALG + 1, ramp=2, w=0.85)
# 12: "chalg'iting" — hamma derazaga
for k in others:
    RG[k].lookat(F_CHALG, WIN_T); RG[k].look_on(F_CHALG + 3, END, ramp=3, w=0.95)
for rg in RG.values():
    rg.look_finalize()
    for s in rg.side.values():
        for e in (s["T"], s["Y"], s["Z"], s["P"]): interp(e, "BEZIER")
    interp(rg.look, "BEZIER")
# qarash nuqtalari keskin sakrashlari (Buni / chalg'iting) — kesh: oxirgi kalitgacha LINEAR emas, BEZIER yetarli

# ======================================================================
# 4) PISHLOQ IPLARI (bo'lak ko'tarilganda cho'ziladi, F_BREAK da uziladi)
# ======================================================================
cheese_m = mat("cheese", (1.0, 0.78, 0.32), 0.35, sss=0.6, sss_scale=0.004, coat=0.4)
strands = []
rnd = random.Random(4)
for i in range(5):
    ox = rnd.uniform(-0.03, 0.03); oy = rnd.uniform(-0.02, 0.08)
    a_s = empty(f"chs_a{i}", (ox, oy, 0.012), SL)               # bo'lak tagida
    b_w = empty(f"chs_b{i}")                                    # qutida qoladi
    m_w = empty(f"chs_m{i}")
    r_ = rnd.uniform(0.0025, 0.005)
    segs = []
    for j in range(2):
        bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=r_, depth=1.0, location=(0, 0, 0))
        o = bpy.context.object; o.name = f"cheese{i}_{j}"; o.data.materials.append(cheese_m); smooth(o)
        for v in o.data.vertices: v.co = V((v.co.x, v.co.z + 0.5, v.co.y))      # o'q +Y, boshi 0 da
        o.scale = (1, 0.01, 1)
        st = o.constraints.new("STRETCH_TO"); st.target = m_w if j == 0 else b_w; st.volume = "VOLUME_XZX"; st.rest_length = 0.01
        st.bulge = 1.6
        segs.append(o)
    strands.append((a_s, b_w, m_w, segs, rnd.uniform(-1, 1) * 3, r_))
for i, (a_s, b_w, m_w, segs, jit, r_) in enumerate(strands):
    for f in range(LI0, F_BREAK + 3):
        sc.frame_set(f)
        A = a_s.matrix_world.translation.copy()
        if f == LI0:
            b_fix = A + V((0, 0, -0.008)); a_s["b"] = list(b_fix)
        b_fix = V(a_s["b"])
        brk = f >= F_BREAK + (i % 3) - 1
        Bw = b_fix if not brk else A + (b_fix - A) * 0.25 + V((0, 0, -0.01))
        Mw = (A + Bw) / 2 + V((0, 0, -0.18 * (A - Bw).length))
        key(b_w, f, loc=tuple(Bw)); key(m_w, f, loc=tuple(Mw))
        for o in segs: key(o, f, loc=tuple(A if o is segs[0] else Mw))
    for o in segs:
        for f, h in ((1, True), (LI0, False), (F_BREAK + 8, True)):
            o.hide_render = h; o.keyframe_insert("hide_render", frame=f)
        interp(o, "CONSTANT", "hide_render")
        interp(o, "LINEAR", "location")
    interp(b_w, "LINEAR"); interp(m_w, "LINEAR")

# ======================================================================
# 5) KAMERALAR
# ======================================================================
CAMS = {}
def camera(name, lens, fstop=None, clip=0.01):
    d = bpy.data.cameras.new(name); d.lens = lens; d.sensor_fit = "VERTICAL"; d.sensor_height = 24; d.clip_start = clip
    d.clip_end = 100
    c = bpy.data.objects.new(name, d); sc.collection.objects.link(c)
    if fstop: d.dof.use_dof = True; d.dof.aperture_fstop = fstop
    return c
def shot(name, keys, lens, fstop=4.0, focus=None, clip=0.01, roll=None):
    """keys: [(f, pos, target)], focus: ob'ekt yoki nuqta."""
    c = camera("cam_" + name, lens if isinstance(lens, (int, float)) else lens[0][1], fstop, clip)
    T = empty("camT_" + name)
    tr = c.constraints.new("TRACK_TO"); tr.target = T; tr.track_axis = "TRACK_NEGATIVE_Z"; tr.up_axis = "UP_Y"
    for f, p, t in keys: key(c, f, loc=tuple(p)); key(T, f, loc=tuple(t))
    if not isinstance(lens, (int, float)):
        for f, l in lens: c.data.lens = l; c.data.keyframe_insert("lens", frame=f)
    if fstop:
        if focus is None: c.data.dof.focus_object = T
        elif isinstance(focus, bpy.types.Object): c.data.dof.focus_object = focus
        else: c.data.dof.focus_object = empty("camF_" + name, tuple(focus))
    CAMS[name] = c; return c
def shake(cam, f0, f1, amp, seed=1, decay=True):
    rnd = random.Random(seed); base = {}
    for f in range(f0, f1 + 1):
        sc.frame_set(f); p = cam.location.copy()
        k = amp * ((1 - (f - f0) / max(1, f1 - f0)) ** 2 if decay else 1.0)
        base[f] = p + V((rnd.uniform(-k, k), rnd.uniform(-k, k), rnd.uniform(-k, k)))
    for f, p in base.items(): key(cam, f, loc=tuple(p))
def bone_empty(name, k, off, bone="mixamorig:Head"):
    e = empty(name); co = e.constraints.new("CHILD_OF"); co.target = CH[k][1]; co.subtarget = bone
    co.use_scale_x = co.use_scale_y = co.use_scale_z = False; co.inverse_matrix = Matrix.Identity(4)
    e.location = off; return e
FACE_E = {k: bone_empty(f"face_{k}", k, (0, 0.09, 0.09)) for k in CH}
SLC = SL_IN + V((0, 0, 0.02))
HO0, HO1 = S["hook"]
# 1 ILGAK: stol sathidan, qutidagi bo'lakka uchib keladi (16 -> 28 mm)
c = shot("hook", [(HO0, SLC + V((0.75, 1.1, 0.55)), SLC + V((0.05, 0.15, 0.0))),
                  (HO0 + 20, SLC + V((0.25, 0.4, 0.2)), SLC + V((0.0, 0.0, 0.0))),
                  (HO1, SLC + V((0.1, 0.17, 0.11)), SLC + V((-0.01, -0.03, 0.0)))],
         [(HO0, 16), (HO1, 24)], 3.5, focus=empty("hookF", tuple(SLC)))
# 2 Megan yuzi (oldinda bo'lak xira): yoy
EY0, EY1 = S["eyes"]
fm = FACE_E["meg"]
c = shot("eyes", [(EY0, MH + M_F * 0.7 + M_R * 0.3 + V((0, 0, -0.3)), MH + V((0.0, 0.0, -0.03))),
                  (EY1, MH + M_F * 0.62 + M_R * 0.05 + V((0, 0, -0.27)), MH + V((0.0, 0.0, -0.03)))], [(EY0, 40), (EY1, 50)], 2.0, focus=fm)
# 3 qo'l: stol sathidan past, yon tomondan
c = shot("reach", [(RE0, SL_IN + V((0.42, 0.3, 0.16)), SL_IN + V((-0.05, -0.18, 0.05))),
                   (RE1, SL_IN + V((0.34, 0.22, 0.14)), SL_IN + V((-0.05, -0.14, 0.06)))], [(RE0, 22), (F_STOP - 1, 24), (F_STOP + 1, 30), (RE1, 31)], 4.0,
         focus=empty("reachF", tuple(over)))
shake(c, F_STOP, F_STOP + 10, 0.012, 3)
# 4 tepadan keng aylanma (whip): hamma Meganga qaraydi
NO0, NO1 = S["notice"]
cen_t = V((0.05, 0.0, TOP + 0.2))
pts_ = []
for f in range(NO0, NO1 + 1, 2):
    t = ease((f - NO0) / (NO1 - NO0)); a = R(150 - 70 * t) if f > NO0 + 2 else R(175)
    pts_.append((f, cen_t + V((1.45 * math.cos(a), 1.45 * math.sin(a), 1.15 - 0.15 * t)), cen_t + V((0, -0.15, 0.1))))
c = shot("notice", pts_, [(NO0, 18), (NO1, 20)], 5.6)
# 5 taklif: past burchakdan keng, qutini kuzatadi
c = shot("offer", [(OF0, B0 + V((-0.65, -0.35, 0.14)), B0 + V((0.1, 0.25, 0.1))),
                   (OF0 + 42, B1 + V((-0.75, -0.1, 0.16)), B1 + V((0.1, 0.25, 0.15))),
                   (OF1, B1 + V((-0.8, 0.05, 0.2)), B1 + V((0.1, 0.35, 0.2)))], [(OF0, 18), (OF1, 20)], 4.5, focus=BOX)
# 6 Brian yuziga push-in
fb = FACE_E["bri"]
c = shot("brian", [(BRI0, FACES["bri"] + B_F * 0.9 + B_R * 0.25 + V((0, 0, -0.08)), FACES["bri"]),
                   (BRI1, FACES["bri"] + B_F * 0.55 + B_R * 0.15 + V((0, 0, -0.06)), FACES["bri"])], [(BRI0, 40), (BRI1, 50)], 2.0, focus=fb)
# 7 Jody yuziga push-in (boshqa tomondan)
fj = FACE_E["jod"]
c = shot("jody", [(JO0, FACES["jod"] + J_F * 0.9 - J_R * 0.3 + V((0, 0, -0.05)), FACES["jod"]),
                  (JO1, FACES["jod"] + J_F * 0.55 - J_R * 0.18 + V((0, 0, -0.04)), FACES["jod"])], [(JO0, 40), (JO1, 52)], 2.0, focus=fj)
# 8 rad etish: keng, past, yonlama dolly (Megan orqasidan, uchalasi ko'rinadi)
c = shot("refuse", [(RF0, V((-0.3, -1.75, 1.5)), V((0.1, 0.35, 0.95))),
                    (RF1, V((0.3, -1.7, 1.42)), V((0.05, 0.35, 0.95)))], [(RF0, 17), (RF1, 18)], 5.6)
# 9 makro: bo'lak sekin ko'tariladi, pishloq iplari
c = shot("lift", [(LI0, SL_IN + V((0.3, 0.12, 0.05)), SL_IN + V((0, -0.02, 0.03))),
                  (LI1, SL_IN + V((0.26, 0.05, 0.1)), SL_IN + V((0, -0.04, 0.1)))], [(LI0, 35), (LI1, 40)], 5.0,
         focus=empty("liftF", tuple(SL_IN + V((0, 0.0, 0.05)))))
# 10 xafa: yuz + bo'lak, sekin push
SA0, SA1 = S["sad"]
c = shot("sad", [(SA0, MH + M_F * 0.75 + M_R * 0.35 + V((0, 0, -0.28)), MH + V((0, 0.08, -0.16))),
                 (SA1, MH + M_F * 0.58 + M_R * 0.25 + V((0, 0, -0.25)), MH + V((0, 0.08, -0.15)))], [(SA0, 30), (SA1, 36)], 2.4, focus=fm)
# 11 Lewis qo'li: Megan yelkasi ortidan
c = shot("lewis", [(LE0, V((0.35, 0.05, 1.05)), SAD_P + M_R * 0.15 + V((0, 0, 0.05))),
                   (LE1, V((0.25, -0.05, 1.0)), SAD_P + M_R * 0.15 + V((0, 0, 0.05)))], [(LE0, 24), (LE1, 30)], 3.5,
         focus=empty("lewF", tuple(SAD_P + M_R * 0.04)))
shake(c, F_XOHLASA, F_XOHLASA + 7, 0.01, 7)
# 12 ishora: whip pan — Megan yuzidan derazaga
c = shot("point", [(PO0, V((-1.0, -1.85, 1.2)), V((-0.05, 0.1, 1.05))),
                   (F_CHALG, V((-0.95, -1.8, 1.2)), V((-0.05, 0.1, 1.05))),
                   (PO1, V((-0.8, -1.55, 1.18)), V((-0.15, -0.1, 1.08)))], [(PO0, 16), (F_CHALG, 17), (F_CHALG + 4, 22), (PO1, 23)], 5.0, focus=fm)
shake(c, F_CHALG, F_CHALG + 8, 0.02, 9)
# 13 "Meniki": past burchak, yaqin, tez push-in
MI0, MI1 = S["mine"]
c = shot("mine", [(MI0, MH + M_F * 0.75 - M_R * 0.55 + V((0, 0, -0.2)), MH + V((0, 0.06, -0.06))),
                  (MI0 + 8, MH + M_F * 0.55 - M_R * 0.42 + V((0, 0, -0.16)), MH + V((0, 0.06, -0.06))),
                  (MI1, MH + M_F * 0.45 - M_R * 0.35 + V((0, 0, -0.13)), MH + V((0, 0.06, -0.05)))], [(MI0, 18), (MI0 + 8, 22), (MI1, 26)], 2.8, focus=fm)
for n, cam in CAMS.items():
    for fc in fcurves(cam) + fcurves(cam.data) + fcurves(bpy.data.objects["camT_" + n]):
        for k_ in fc.keyframe_points:
            if k_.interpolation == "BEZIER": k_.interpolation = "LINEAR"
for f, n in SHOTS:
    sc.timeline_markers.new(n, frame=f).camera = CAMS[n]
sc.camera = CAMS["hook"]
if os.environ.get("DBGCAM"):
    for m_ in list(sc.timeline_markers): sc.timeline_markers.remove(m_)
    dc = camera("dbg", 18); dc.location = (1.8, -2.2, 1.9)
    t = dc.constraints.new("TRACK_TO"); t.target = empty("dbgT", (0, 0, 0.8)); t.track_axis = "TRACK_NEGATIVE_Z"; t.up_axis = "UP_Y"
    sc.camera = dc

# ======================================================================
# 6) YORUG'LIK: iliq osma lampa (asosiy), deraza (sovuq to'ldiruvchi), yon chiroq, yuz uchun yumshoq
# ======================================================================
w = bpy.data.worlds.new("world"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.05, 0.07, 0.12, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.3
tcen = empty("tcen", (0.05, 0, TOP))
l = area("pendant", tuple(LAMP_P + V((0, 0, -0.32))), 0.35, (1.0, 0.78, 0.52), 110.0, target=tcen)
point("pendant_bulb", tuple(LAMP_P + V((0, 0, -0.2))), 0.05, (1.0, 0.75, 0.5), 25.0)
area("win_fill", (X0 + 0.4, 0.0, 1.6), 2.2, (0.55, 0.68, 1.0), 70.0, target=empty("wfT", (0.0, 0.0, 1.0)))
area("ceil_fill", (0.5, -1.0, HZ - 0.1), 3.0, (1.0, 0.85, 0.7), 25.0, target=empty("cfT", (0.3, -0.5, 0)))
point("lamp2", (X1 - 0.3, -0.6, 1.25), 0.1, (1.0, 0.65, 0.35), 40.0)
area("rim_back", (1.5, 2.2, 2.0), 1.5, (1.0, 0.7, 0.45), 60.0, target=empty("rbT", (0, -0.5, 1.0)))
area("face_meg", tuple(MH + M_F * 0.9 + M_R * 0.6 + V((0, 0, 0.25))), 0.8, (1.0, 0.88, 0.75), 14.0, target=fm)
area("face_other", (0.0, -0.6, 1.5), 1.2, (1.0, 0.88, 0.75), 18.0, target=empty("foT", (0.05, 0.8, 1.1)))
area("macro_key", tuple(SL_IN + V((0.15, 0.25, 0.35))), 0.3, (1.0, 0.9, 0.75), 4.0, target=empty("mkT", tuple(SL_IN)))

# ======================================================================
# 7) RENDER
# ======================================================================
r = sc.render
r.engine = "CYCLES"; sc.cycles.device = "CPU"
sc.cycles.samples = int(os.environ.get("SAMPLES", 8)); sc.cycles.use_adaptive_sampling = True
sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5; sc.cycles.transparent_max_bounces = 16; sc.cycles.transmission_bounces = 6
sc.cycles.volume_bounces = 0
sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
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
        for f in map(int, fs.split(",")):
            sc.frame_set(f); r.filepath = f"{OUT}test_{f:04d}.png"; r.use_overwrite = True; bpy.ops.render.render(write_still=True)
    else:
        a, b = map(int, os.environ.get("RANGE", f"1,{END}").split(","))
        sc.frame_start, sc.frame_end = a, b
        bpy.ops.render.render(animation=True)
if os.environ.get("PROBE"):
    for f in (60, 140, 245, 270, 300, 385, 435, 470, 505):
        sc.frame_set(f)
        print("P", f, {k: tuple(round(x, 3) for x in FACE_E[k].matrix_world.translation) for k in CH},
              "SL", tuple(round(x, 3) for x in SL.matrix_world.translation),
              "MRH", tuple(round(x, 3) for x in (CH["meg"][1].matrix_world @ CH["meg"][1].pose.bones["mixamorig:RightHand"].head)))
if os.environ.get("PROBE2"):
    for f in (300, 385, 482, 498, 505):
        sc.frame_set(f); m = SL.matrix_world
        tipw = TIPE.matrix_world.translation; gw_ = GRIP.matrix_world.translation
        print("Q", f, "rot", tuple(round(math.degrees(a)) for a in SL.rotation_euler), "tip", tuple(round(x, 3) for x in tipw), "grip", tuple(round(x, 3) for x in gw_))
