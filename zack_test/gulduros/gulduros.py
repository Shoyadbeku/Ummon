# Qorin g'uldirashi (oshqozon "tozalash" to'lqini) — Zack D. Films uslubida 34.5 s video (828 kadr, 24 fps, 9:16).
# Kadr rejasi: STORYBOARD.md. Asos: zack_test/scene3.py + mixchar.py, sakkada/nafas (xona, rentgen, kamera yordamchilari).
# Assetlar: zack_test/tools/get_gulduros.sh
# Render: OUT=/tmp/claude-0/frames/ SAMPLES=8 PCT=40 /tmp/claude-0/bvenv/bin/python -I zack_test/gulduros/gulduros.py --render
# Sinov:  FRAMES=20,60,215,430,600 PCT=35 OUT=/tmp/claude-0/test/ ... --render
import bpy, math, sys, os, random, bmesh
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
END = 828
sc.frame_start, sc.frame_end = 1, END

# ---------------- kadrlar (ovoz so'zlariga bog'langan, STORYBOARD.md) ----------------
SHOTS = [(1, "hook"), (35, "rumble"), (88, "kate"), (106, "shame"), (124, "hunger"), (200, "xray"), (246, "stomach"),
         (321, "muscle"), (394, "tunnel"), (481, "wave"), (509, "squeeze"), (533, "empty"), (581, "slosh"), (623, "echo"),
         (667, "loud"), (700, "clean"), (764, "end")]
S = {}
for i, (f, n) in enumerate(SHOTS):
    S[n] = (f, (SHOTS[i + 1][0] - 1) if i + 1 < len(SHOTS) else END)
def rng(*names): return [S[n] for n in names]
LIBN = ("hook", "rumble", "kate", "shame", "hunger", "loud", "end")
XRN = ("xray", "stomach", "muscle", "wave", "clean")
TUNN = ("tunnel", "squeeze")
STON = ("empty", "slosh", "echo")
LIB = rng(*LIBN); XR = rng(*XRN); TUN = rng(*TUNN); STO = rng(*STON)
F_GURGLE = 73        # "g'uldirab"
F_WAVE = 481         # "kuchli to'lqin"
F_SQZ = 512          # "qisqaradi"

# ---------------- yordamchilar ----------------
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
    bpy.ops.mesh.primitive_cube_add(location=(0, 0, 0)); o = bpy.context.object
    o.name = name; o.scale = [s / 2 for s in size]; bpy.ops.object.transform_apply(scale=True)
    o.location = loc; o.rotation_euler = [R(a) for a in rot]
    o.data.materials.append(m)
    if bevel:
        bv = o.modifiers.new("bv", "BEVEL"); bv.width = bevel; bv.segments = 3
        for p in o.data.polygons: p.use_smooth = True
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
    o = bpy.context.object; o.name = name; o.scale = scale; o.data.materials.append(m); o.location = loc
    for p in o.data.polygons: p.use_smooth = True
    if parent: o.parent = parent
    return o

def plane(name, size, loc, m, rot=(0, 0, 0), parent=None):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0)); o = bpy.context.object
    o.name = name; o.scale = (size[0], size[1], 1); bpy.ops.object.transform_apply(scale=True); o.data.materials.append(m)
    o.location = loc; o.rotation_euler = [R(a) for a in rot]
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

def area(name, loc, size, col, keys, target=None, cam_vis=False):
    l = bpy.data.objects.new(name, bpy.data.lights.new(name, "AREA")); sc.collection.objects.link(l)
    l.data.size = size; l.data.color = col; l.location = loc
    for f, e in keys: l.data.energy = e; l.data.keyframe_insert("energy", frame=f)
    interp(l.data, "CONSTANT")
    l.visible_camera = cam_vis
    if target is not None:
        t = l.constraints.new("TRACK_TO"); t.target = target; t.track_axis = "TRACK_NEGATIVE_Z"; t.up_axis = "UP_Y"
    return l

def point(name, loc, r, col, keys, const=True, parent=None):
    l = bpy.data.objects.new(name, bpy.data.lights.new(name, "POINT")); sc.collection.objects.link(l)
    l.data.shadow_soft_size = r; l.data.color = col; l.location = loc; l.visible_camera = False
    if parent: l.parent = parent
    for f, e in keys: l.data.energy = e; l.data.keyframe_insert("energy", frame=f)
    if const: interp(l.data, "CONSTANT")
    return l

def lights_for(ranges, energy):
    keys = [(1, 0)]
    for a, b in ranges: keys += [(a, energy), (b + 1, 0)]
    return keys

def V(*a): return Vector(a)
M_ = P.math_n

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

# ======================================================================
# 1) KUTUBXONA (kunduz, jimjit o'quv zali). Megan (0,0) da -Y tomonga (stolga) qarab o'tiradi, Kate o'ng tomonda (+X).
# ======================================================================
lib_objs = []
def L_(o): lib_objs.append(o); return o
floor_m = pbr("floor", "laminate_floor_02", 0.5)
wall_m = pbr("wall", "painted_plaster_wall", 0.6, tint=(0.93, 0.88, 0.8))
X0, X1, Y0, Y1, HZ = -4.2, 4.0, -4.5, 3.3, 3.3
L_(plane("floor", (X1 - X0, Y1 - Y0), ((X0 + X1) / 2, (Y0 + Y1) / 2, 0), floor_m))
L_(box("ceil", (X1 - X0, Y1 - Y0, 0.05), ((X0 + X1) / 2, (Y0 + Y1) / 2, HZ + 0.025), mat("ceil_m", (0.92, 0.9, 0.86), 0.8)))
L_(box("wall_R", (0.1, Y1 - Y0, HZ), (X1 + 0.05, (Y0 + Y1) / 2, HZ / 2), wall_m))
L_(box("wall_F", (X1 - X0, 0.1, HZ), ((X0 + X1) / 2, Y1 + 0.05, HZ / 2), wall_m))
L_(box("wall_B", (X1 - X0, 0.1, HZ), ((X0 + X1) / 2, Y0 - 0.05, HZ / 2), wall_m))
# chap devor: uchta baland deraza (quyosh nuri shu yerdan)
frame_m = mat("win_frame", (0.93, 0.92, 0.88), 0.4)
WINS = [(-3.2, -1.7), (-0.9, 0.6), (1.4, 2.9)]; WZ0, WZ1 = 0.8, 2.9
ys = [Y0] + [v for w in WINS for v in w] + [Y1]
for i in range(0, len(ys), 2):
    a, b = ys[i], ys[i + 1]
    L_(box(f"wallL{i}", (0.1, b - a, HZ), (X0 - 0.05, (a + b) / 2, HZ / 2), wall_m))
for k, (a, b) in enumerate(WINS):
    L_(box(f"wlo{k}", (0.1, b - a, WZ0), (X0 - 0.05, (a + b) / 2, WZ0 / 2), wall_m))
    L_(box(f"whi{k}", (0.1, b - a, HZ - WZ1), (X0 - 0.05, (a + b) / 2, (WZ1 + HZ) / 2), wall_m))
    c = V(X0 - 0.05, (a + b) / 2, (WZ0 + WZ1) / 2); W_, H_ = b - a, WZ1 - WZ0
    for nm, sz, off in (("t", (0.12, W_ + 0.04, 0.05), (0, 0, H_ / 2)), ("b", (0.22, W_ + 0.04, 0.06), (0.05, 0, -H_ / 2)),
                        ("l", (0.12, 0.05, H_), (0, -W_ / 2, 0)), ("r", (0.12, 0.05, H_), (0, W_ / 2, 0)),
                        ("m", (0.08, W_, 0.04), (0, 0, 0.25)), ("v", (0.08, 0.04, H_), (0, 0, 0))):
        L_(box(f"wf{k}{nm}", sz, tuple(c + V(*off)), frame_m))
L_(box("baseboard", (X1 - X0, 0.03, 0.1), ((X0 + X1) / 2, Y1 - 0.015, 0.05), frame_m))
# tashqarida: maysa va daraxtlar
L_(plane("out_ground", (30, 40), (X0 - 15, 0, -0.3), mat("out_grass", (0.12, 0.2, 0.06), 0.9)))
rw = random.Random(3)
leaf_m = mat("leaf", (0.1, 0.25, 0.06), 0.8, sss=0.1); trunk_m = mat("trunk", (0.12, 0.08, 0.05), 0.9)
for i in range(7):
    y = -6 + i * 2.2 + rw.uniform(-0.5, 0.5); x = X0 - 5 - rw.uniform(0, 5)
    L_(cyl(f"trunk{i}", 0.14, 3.0, (x, y, 1.2), trunk_m))
    L_(sphere(f"crown{i}", rw.uniform(1.3, 1.9), (x, y, 3.4), leaf_m, scale=(1, 1, 0.85), sub=2))
# kitob javonlari (orqa devor +Y va o'ng devor)
book_ms = [mat(f"book{i}", c, 0.6) for i, c in enumerate(((0.45, 0.08, 0.06), (0.08, 0.2, 0.4), (0.12, 0.3, 0.14), (0.5, 0.38, 0.12),
                                                         (0.85, 0.8, 0.7), (0.2, 0.08, 0.25), (0.05, 0.05, 0.05), (0.6, 0.25, 0.1)))]
shelf_m = mat("shelf_wood", (0.32, 0.18, 0.09), 0.5, coat=0.3)
def bookcase(name, loc, rot_z, width=1.6, h=2.4, seed=1):
    g = L_(empty(name, loc)); g.rotation_euler.z = R(rot_z); rb = random.Random(seed)
    d = 0.35
    box(name + "_back", (width, 0.02, h), (0, d / 2 - 0.01, h / 2), shelf_m, parent=g)
    for sx in (-1, 1): box(name + f"_side{sx}", (0.03, d, h), (sx * width / 2, 0, h / 2), shelf_m, parent=g)
    box(name + "_top", (width + 0.04, d + 0.02, 0.03), (0, 0, h), shelf_m, parent=g)
    n = 5
    for k in range(n):
        z = 0.08 + k * (h - 0.1) / n
        box(name + f"_sh{k}", (width, d, 0.025), (0, 0, z), shelf_m, parent=g)
        x = -width / 2 + 0.03
        while x < width / 2 - 0.08:
            bw = rb.uniform(0.025, 0.055); bh = rb.uniform(0.2, 0.33) * min(1.0, (h - 0.1) / n / 0.36); lean = 0
            if rb.random() < 0.06: x += rb.uniform(0.05, 0.15); continue
            if rb.random() < 0.05: lean = rb.uniform(8, 15)
            box(name + f"_b{k}_{int(x * 1000)}", (bw, rb.uniform(0.17, 0.24), bh), (x + bw / 2, 0.02, z + 0.0125 + bh / 2), rb.choice(book_ms),
                rot=(0, lean, 0), parent=g)
            x += bw + 0.002
    return g
for i, x in enumerate((-3.2, -1.55, 0.1, 1.75, 3.3)):
    bookcase(f"bc_back{i}", (x, Y1 - 0.2, 0), 0, seed=10 + i)
for i, y in enumerate((-3.2, -1.5, 0.2)):
    bookcase(f"bc_right{i}", (X1 - 0.2, y, 0), -90, seed=20 + i)
# stol qatorlari: Megan va Kate oldingi qatorda; orqada va oldinda bo'sh stollar
DESK_TOP = 0.715
def desk(name, cx, cy, chair=True, lamp=False):
    L_(import_gltf(PH + "WoodenTable_01/WoodenTable_01.gltf", (cx, cy - 0.7, 0), 0, (0.7, 1.1, 1.3)))
    if chair: L_(import_gltf(PH + "modern_arm_chair_01/modern_arm_chair_01.gltf", (cx, cy + 0.1, 0), 0, 1.0))
    if lamp: L_(import_gltf(PH + "desk_lamp_arm_01/desk_lamp_arm_01.gltf", (cx + 0.45, cy - 0.95, DESK_TOP), 200, 1.0))
MEG = V(0.0, 0.0, 0.0); KATE = V(1.55, 0.0, 0.0)
desk("d_meg", MEG.x, MEG.y, lamp=True); desk("d_kate", KATE.x, KATE.y, lamp=False)
for i, x in enumerate((-1.55, 0.0, 1.55)):
    desk(f"d_back{i}", x, 2.0, lamp=(i == 1))
    desk(f"d_front{i}", x, -2.3, lamp=(i != 1))
# Megan stolida: daftar, ruchka, kitoblar to'plami; Kate stolida noutbuk
paper_m = mat("paper", (0.93, 0.92, 0.88), 0.8); ink_m = mat("ink", (0.05, 0.08, 0.3), 0.6)
L_(box("notebook", (0.3, 0.22, 0.008), (MEG.x + 0.02, MEG.y - 0.52, DESK_TOP + 0.004), paper_m, rot=(0, 0, 6)))
for k in range(9):
    L_(box(f"nb_line{k}", (0.24, 0.0015, 0.0003), (MEG.x + 0.02, MEG.y - 0.6 + k * 0.02, DESK_TOP + 0.0085), ink_m, rot=(0, 0, 6)))
for k, (c, h) in enumerate(((1, 0.04), (3, 0.03), (0, 0.035), (5, 0.025))):
    L_(box(f"stack{k}", (0.24 - 0.01 * k, 0.17, h), (MEG.x - 0.42, MEG.y - 0.75, DESK_TOP + 0.02 + sum(x[1] for x in ((1, 0.04), (3, 0.03), (0, 0.035), (5, 0.025))[:k]) + h / 2 - 0.02),
                book_ms[c], rot=(0, 0, 4 * k - 6), bevel=0.003))
lap_m = mat("lap_alu", (0.55, 0.56, 0.6), 0.3, metal=0.9); key_m = mat("lap_keys", (0.03, 0.03, 0.035), 0.6)
LAP = V(KATE.x, KATE.y - 0.6, DESK_TOP)
L_(box("lap_base", (0.33, 0.23, 0.014), tuple(LAP + V(0, 0, 0.007)), lap_m, bevel=0.004))
L_(box("lap_kb", (0.28, 0.1, 0.002), tuple(LAP + V(0, 0.03, 0.0145)), key_m))
scr_par = L_(empty("scr_par", tuple(LAP + V(0, -0.115, 0.014)))); scr_par.rotation_euler = (R(-12), 0, 0)
box("lap_lid", (0.33, 0.008, 0.22), (0, -0.004, 0.11), lap_m, parent=scr_par, bevel=0.003)
plane("lap_screen", (0.30, 0.19), (0, 0.0005, 0.115), mat("screen", (0.0, 0.0, 0.0), 0.3, emit=1.2, emit_col=(0.75, 0.82, 0.95)),
      rot=(90, 0, 180), parent=scr_par)
# shiftdagi osma chiroqlar
lamp_m = mat("pend", (0.1, 0.1, 0.1), 0.4, metal=0.6); bulb_m = mat("bulb", (1, 0.9, 0.7), 0.3, emit=6.0, emit_col=(1.0, 0.85, 0.6))
for i, (x, y) in enumerate(((-1.55, -1.0), (0.0, -1.0), (1.55, -1.0), (-1.55, 1.5), (0.0, 1.5), (1.55, 1.5))):
    L_(cyl(f"pcord{i}", 0.004, 0.8, (x, y, HZ - 0.4), lamp_m, verts=8))
    bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=0.2, radius2=0.04, depth=0.16, location=(0, 0, 0))
    sh = bpy.context.object; sh.name = f"pshade{i}"; sh.location = (x, y, HZ - 0.85); sh.data.materials.append(lamp_m); L_(sh)
    L_(sphere(f"pbulb{i}", 0.045, (x, y, HZ - 0.93), bulb_m, sub=2))
L_(import_gltf(PH + "potted_plant_01/potted_plant_01.gltf", (X0 + 0.35, -3.9, 0), 20, 1.3))
L_(import_gltf(PH + "potted_plant_01/potted_plant_01.gltf", (X0 + 0.35, 2.8, 0), 80, 1.2))
L_(import_gltf(PH + "fancy_picture_frame_01/fancy_picture_frame_01.gltf", (2.1, Y0 + 0.03, 1.7), 180, 1.4))
# devor soati yo'q — sukunat; "SUKUNAT" yozuvi (kutubxona belgisi) orqa devorda
def text_obj(name, body, loc, rot, size, m, parent=None):
    cu = bpy.data.curves.new(name, "FONT"); cu.body = body; cu.size = size; cu.align_x = "CENTER"; cu.align_y = "CENTER"
    cu.extrude = 0.003
    o = bpy.data.objects.new(name, cu); sc.collection.objects.link(o); o.parent = parent
    o.location = loc; o.rotation_euler = [R(a) for a in rot]; cu.materials.append(m)
    return o
L_(box("sign_plate", (1.1, 0.02, 0.3), (0.1, Y1 - 0.03, 2.7), mat("sign_m", (0.12, 0.2, 0.15), 0.4)))
L_(text_obj("sign_txt", "SUKUNAT", (0.1, Y1 - 0.045, 2.7), (90, 0, 180), 0.17, mat("sign_t", (0.95, 0.9, 0.75), 0.4)))

# ======================================================================
# 2) QAHRAMONLAR: Megan yozadi (Writing) -> qornini ushlaydi (Sitting_Idle_5 + IK) -> kuladi (Sitting_Laughing).
#    Kate noutbukda yozadi (Typing), ikki marta Megan tomonga o'giriladi (COMBINE bosh burilishi).
# ======================================================================
def A_(f, inplace=True):
    a = mc.load_action(f, inplace); sc.render.fps = 24; return a
def strip(arm, act, start, repeat=1.0, speed=1.0, src=None, bi=0, bo=0, hold=False):
    s = mc.add_strip(arm, act, start, repeat=repeat, speed=speed, blend=0, hold=hold, src=src)
    s.use_auto_blend = False; s.blend_in = bi; s.blend_out = bo
    return s
def span(act, n, src=None, speed=1.0):
    a, b = src or act.frame_range
    return n / ((b - a) * 0.8 / speed)
def pose_action(arm, name, keys):
    act = bpy.data.actions.new(name); act.use_fake_user = True
    arm.animation_data.action = act
    if hasattr(arm.animation_data, "action_slot") and act.slots: arm.animation_data.action_slot = act.slots[0]
    for bn, ks in keys.items():
        pb = arm.pose.bones["mixamorig:" + bn]; pb.rotation_mode = "QUATERNION"
        for f, e in ks:
            pb.rotation_quaternion = Euler([R(a) for a in e]).to_quaternion(); pb.keyframe_insert("rotation_quaternion", frame=f)
        pb.rotation_quaternion = (1, 0, 0, 0)
    arm.animation_data.action = None
    tr_ = arm.animation_data.nla_tracks.new(); tr_.name = name
    st_ = tr_.strips.new(name, 1, act)
    if hasattr(st_, "action_slot") and act.slots: st_.action_slot = act.slots[0]
    st_.blend_type = "COMBINE"; st_.extrapolation = "NOTHING"
    return act

mroot, meg, mmeshes = mc.load_character("meg", "Megan.fbx"); sc.render.fps = 24
soften(mmeshes, 0.48)
mroot.location = tuple(MEG)
WRITE = A_("Writing.fbx"); IDLE5 = A_("Sitting_Idle_5.fbx"); LAUGH = A_("Sitting_Laughing.fbx")
F_HOLD = S["hunger"][0]; F_LAUGH = S["end"][0]
strip(meg, WRITE, -40, repeat=span(WRITE, 90))
strip(meg, IDLE5, 28, repeat=span(IDLE5, F_LAUGH - 10), bi=8)
strip(meg, LAUGH, F_LAUGH - 20, src=(1, 251), repeat=1.0, speed=1.0, hold=True)
# boshi: "qo'yganmi" — Kate tomonga qarab, keyin uyalib pastga; "baland eshitiladi" da yana pastga
SH0 = S["shame"][0]; LO0, LO1 = S["loud"]
pose_action(meg, "meg_head", {
    "Head": [(1, (0, 0, 0)), (SH0 - 2, (0, 0, 0)), (SH0 + 3, (-6, 24, 0)), (SH0 + 9, (-4, 22, 0)), (SH0 + 13, (18, 6, 0)), (S["hunger"][0], (16, 0, 0)),
             (S["hunger"][0] + 20, (22, 0, 0)), (S["xray"][0], (10, 0, 0)), (LO0 - 2, (10, 0, 0)), (LO0 + 4, (26, -8, 0)), (LO1 + 2, (26, -8, 0)),
             (F_LAUGH - 2, (0, 0, 0))],
    "Neck": [(1, (0, 0, 0)), (SH0 + 3, (0, 10, 0)), (SH0 + 13, (10, 0, 0)), (S["xray"][0], (5, 0, 0)), (LO0 + 4, (12, 0, 0)), (F_LAUGH - 2, (0, 0, 0))]})
# qo'llar qoringa: IK (bilak) — nishonlar Spine fazosida (X chap, Y tepa, Z old)
spineE = child_of_bone("meg_spine", meg, "Spine")
IKT = {"Left": empty("ikL", (0.135, 0.075, 0.12), spineE), "Right": empty("ikR", (-0.135, 0.01, 0.12), spineE)}
POLE = {"Left": empty("poleL", (0.4, 0.0, -0.2), spineE), "Right": empty("poleR", (-0.4, 0.0, -0.2), spineE)}
HAND_ON = [(S["hunger"][0], S["hunger"][1]), S["loud"]]
ik_cons = []
for side in ("Left", "Right"):
    fa = meg.pose.bones[f"mixamorig:{side}ForeArm"]
    c = fa.constraints.new("IK"); c.target = IKT[side]; c.chain_count = 2; c.use_tail = True
    c.pole_target = POLE[side]; c.pole_angle = R(float(os.environ.get("POLE_ANG", -90)))
    ik_cons.append(c)
    hb = meg.pose.bones[f"mixamorig:{side}Hand"]
    dt = hb.constraints.new("DAMPED_TRACK"); dt.target = empty(f"fing{side}", (-0.02 if side == "Left" else 0.02, 0.075 if side == "Left" else 0.01, 0.19), spineE)
    dt.track_axis = "TRACK_Y"; ik_cons.append(dt)
def ik_key(f, v):
    for c in ik_cons: c.influence = v; c.keyframe_insert("influence", frame=f)
ik_key(1, 0.0)
for a, b in HAND_ON:
    ik_key(a, 0.0 if a == S["hunger"][0] else 1.0)
    if a == S["hunger"][0]: ik_key(a + 14, 1.0)
    ik_key(b, 1.0); ik_key(b + 1, 0.0)
for o in mmeshes: vis(o, LIB, recursive=False)

kroot, kate, kmeshes = mc.load_character("kate", "Kate.fbx"); sc.render.fps = 24
soften(kmeshes, 0.5)
kroot.location = tuple(KATE)
TYPE = A_("Typing.fbx")
strip(kate, TYPE, -60, repeat=span(TYPE, END + 80))
KA0 = S["kate"][0]
pose_action(kate, "kate_head", {
    "Head": [(1, (0, 0, 0)), (KA0 + 1, (0, 0, 0)), (KA0 + 6, (-4, -38, 0)), (S["hunger"][0] + 30, (-4, -34, 0)), (S["hunger"][0] + 44, (0, 0, 0)),
             (LO0 + 2, (0, 0, 0)), (LO0 + 8, (-6, -40, 0)), (END, (-4, -32, 0))],
    "Neck": [(1, (0, 0, 0)), (KA0 + 1, (0, 0, 0)), (KA0 + 6, (0, -22, 0)), (S["hunger"][0] + 30, (0, -20, 0)), (S["hunger"][0] + 44, (0, 0, 0)),
             (LO0 + 2, (0, 0, 0)), (LO0 + 8, (0, -24, 0)), (END, (0, -18, 0))],
    "Spine2": [(1, (0, 0, 0)), (KA0 + 1, (0, 0, 0)), (KA0 + 7, (0, -10, 0)), (S["hunger"][0] + 44, (0, 0, 0)),
               (LO0 + 2, (0, 0, 0)), (LO0 + 9, (0, -12, 0))]})
for o in kmeshes: vis(o, LIB, recursive=False)

headE = child_of_bone("meg_head", meg, "Head")
faceT = empty("faceT", (0.0, 0.075, 0.11), headE)
bellyT = empty("bellyT", (0.0, 0.07, 0.13), spineE)
kheadE = child_of_bone("kate_head", kate, "Head")
kfaceT = empty("kfaceT", (0.0, 0.075, 0.11), kheadE)
def wpos(o, f):
    sc.frame_set(f); bpy.context.view_layer.update(); return o.matrix_world.translation.copy()
FACE = {n: wpos(faceT, (a + b) // 2) for n, (a, b) in S.items()}
BELLY = {n: wpos(bellyT, (a + b) // 2) for n, (a, b) in S.items()}
print("FACE", {k: tuple(round(x, 3) for x in v) for k, v in FACE.items() if k in LIBN})
print("BELLY", {k: tuple(round(x, 3) for x in v) for k, v in BELLY.items()})

exec(open(os.path.join(HERE, "gut.py")).read())
