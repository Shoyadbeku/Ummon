# Singan suyak qanday bitadi — Zack D. Films uslubida 34 s video (815 kadr, 24 fps, 9:16) + ZUCK FILMS logo.
# Asos: zack_test/scene3.py + mixchar.py, zack_test/ishqalash/ishqalash.py (yordamchilar, rentgen materiali, kamera).
# Assetlar: zack_test/tools/get_suyak.sh
# Render: OUT=/tmp/claude-0/frames/ SAMPLES=8 PCT=40 /tmp/claude-0/bvenv/bin/python -I zack_test/suyak/suyak.py --render
# Sinov:  FRAMES=10,30,150,400,700 PCT=35 OUT=/tmp/claude-0/test/ ... --render
import bpy, math, sys, os, random, bmesh
HERE = os.path.dirname(os.path.abspath(__file__))
ZT = os.path.dirname(HERE)
sys.path.insert(0, ZT)
from mathutils import Vector, Matrix, Euler
import mixchar as mc

R = math.radians
OUT = os.environ.get("OUT", "/tmp/claude-0/frames/")
PH = os.environ.get("PH_DIR", "/tmp/claude-0/assets/ph/")
random.seed(11)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = 24
END = 815
sc.frame_start, sc.frame_end = 1, END

# ---------------- kadrlar (ovoz so'zlariga bog'langan, STORYBOARD.md) ----------------
SHOTS = [(1, "hook"), (21, "snap"), (49, "pain"), (78, "dive"), (118, "blood"), (210, "bridge"), (319, "days"),
         (355, "cart"), (445, "weeks"), (472, "calc"), (553, "harden"), (627, "eng"), (659, "xheal"), (714, "strong"),
         (762, "logo")]
S = {}
for i, (f, n) in enumerate(SHOTS):
    S[n] = (f, (SHOTS[i + 1][0] - 1) if i + 1 < len(SHOTS) else END)
def rng(*names): return [S[n] for n in names]
PARKN = ("hook", "pain"); XRN = ("snap", "xheal"); ROOMN = ("days", "weeks", "eng")
MICN = ("dive", "blood", "bridge", "cart", "calc", "harden", "strong"); LOGON = ("logo",)
PARK = rng(*PARKN); XR = rng(*XRN); ROOMR = rng(*ROOMN); MIC = rng(*MICN); LOGOR = rng(*LOGON)
F_QUYQA = 167       # "qattiq quyqa"
F_KOPRIK = 278      # "ko'prik"
F_QATTIQ = 576      # "qattiq (haqiqiy suyak)"
F_MUST = 737        # "mustahkamroq"

# ---------------- yordamchilar (ishqalash.py dan) ----------------
def empty(name, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None); e.location = loc; e.empty_display_size = 0.01
    sc.collection.objects.link(e)
    if parent: e.parent = parent
    return e

def math_n(N, L, op, a=None, b=None, clamp=False):
    n = N.new("ShaderNodeMath"); n.operation = op; n.use_clamp = clamp
    for i, x in enumerate((a, b)):
        if x is None: continue
        if isinstance(x, (int, float)): n.inputs[i].default_value = x
        else: L.new(x, n.inputs[i])
    return n.outputs[0]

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

def mat(name, col, rough=0.5, metal=0.0, emit=0.0, alpha=1.0, coat=0.0, trans=0.0, sss=0.0, emit_col=None, sss_scale=0.05):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal; b.inputs["Alpha"].default_value = alpha
    b.inputs["Coat Weight"].default_value = coat; b.inputs["Transmission Weight"].default_value = trans
    b.inputs["Subsurface Weight"].default_value = sss; b.inputs["Subsurface Scale"].default_value = sss_scale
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

def sphere(name, r, loc, m, scale=(1, 1, 1), sub=3, parent=None, data=None):
    if data is None:
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r, location=(0, 0, 0))
        o = bpy.context.object; o.name = name; o.data.materials.append(m)
        for p in o.data.polygons: p.use_smooth = True
    else:
        o = bpy.data.objects.new(name, data); sc.collection.objects.link(o)
    o.location = loc; o.scale = scale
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
def val_key(m, name, f, v):
    n = m.node_tree.nodes[name]; n.outputs[0].default_value = v; n.outputs[0].keyframe_insert("default_value", frame=f)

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
def point(name, loc, r, col, keys, const=True):
    l = bpy.data.objects.new(name, bpy.data.lights.new(name, "POINT")); sc.collection.objects.link(l)
    l.data.shadow_soft_size = r; l.data.color = col; l.location = loc; l.visible_camera = False
    for f, e in keys: l.data.energy = e; l.data.keyframe_insert("energy", frame=f)
    if const: interp(l.data, "CONSTANT")
    return l
def lights_for(ranges, energy):
    keys = [(1, 0)]
    for a, b in ranges: keys += [(a, energy), (b + 1, 0)]
    return keys
def V(*a): return Vector(a)
def ease(t): return t * t * (3 - 2 * t)

def mesh_obj(name, verts, faces, m=None, smooth=True, mat_idx=None):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], faces); me.update()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    if m is not None:
        for mm in (m if isinstance(m, (list, tuple)) else [m]): me.materials.append(mm)
    if mat_idx is not None:
        for p, i in zip(me.polygons, mat_idx): p.material_index = i
    for p in me.polygons: p.use_smooth = smooth
    return o

# ---------------- rentgen materiallari ----------------
def xr_mat(name, col=(0.35, 0.75, 1.0), glow=1.2):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    out = N["Material Output"]; N.remove(N["Principled BSDF"])
    gl = value_node(m, "glow", glow)
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.35
    fac = math_n(N, L, "POWER", lw.outputs["Facing"], 1.6)
    em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*col, 1)
    L.new(math_n(N, L, "ADD", math_n(N, L, "MULTIPLY", fac, gl), 0.015), em.inputs["Strength"])
    tr = N.new("ShaderNodeBsdfTransparent")
    mx = N.new("ShaderNodeMixShader"); L.new(math_n(N, L, "ADD", math_n(N, L, "MULTIPLY", fac, 0.6), 0.04, clamp=True), mx.inputs[0])
    L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0])
    return m
def bone_xr_mat(name, col=(0.82, 0.92, 1.0), glow=1.6, base=0.08, opa=0.12):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    out = N["Material Output"]; N.remove(N["Principled BSDF"])
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.5
    fac = math_n(N, L, "POWER", lw.outputs["Facing"], 1.2)
    gl = value_node(m, "glow", glow)
    em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*col, 1)
    L.new(math_n(N, L, "ADD", math_n(N, L, "MULTIPLY", fac, gl), base), em.inputs["Strength"])
    tr = N.new("ShaderNodeBsdfTransparent")
    mx = N.new("ShaderNodeMixShader"); L.new(math_n(N, L, "ADD", math_n(N, L, "MULTIPLY", fac, 0.75), opa, clamp=True), mx.inputs[0])
    L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0])
    return m

# ---------------- geometriya generatorlari ----------------
def jag_fn(seed, amp):
    rnd = random.Random(seed); ph = [rnd.uniform(0, 6.28) for _ in range(4)]
    def j(th):
        return amp * (0.55 * math.sin(3 * th + ph[0]) + 0.3 * math.sin(7 * th + ph[1]) + 0.18 * math.sin(13 * th + ph[2])
                      + 0.1 * math.sin(23 * th + ph[3]))
    return j

def lathe_y(name, prof, m, segs=18, jag0=None, jag1=None):
    """Y o'qi bo'ylab aylanma jism: prof = [(y, r), ...]; uchlari yopiq; jag0/jag1 — uchdagi halqani y bo'ylab tishlash"""
    verts, faces = [], []
    n = len(prof)
    for i, (y, r) in enumerate(prof):
        for j in range(segs):
            th = 2 * math.pi * j / segs
            yy = y
            if i == 0 and jag0: yy += jag0(th)
            if i == n - 1 and jag1: yy += jag1(th)
            verts.append((r * math.cos(th), yy, r * math.sin(th)))
    for i in range(n - 1):
        for j in range(segs):
            a = i * segs + j; b = i * segs + (j + 1) % segs
            faces.append((a, b, b + segs, a + segs))
    c0 = len(verts); verts.append((0, prof[0][0], 0)); c1 = len(verts); verts.append((0, prof[-1][0], 0))
    for j in range(segs):
        faces.append((c0, (j + 1) % segs, j))
        faces.append((c1, (n - 1) * segs + j, (n - 1) * segs + (j + 1) % segs))
    return mesh_obj(name, verts, faces, m)

def half_shell(name, x0, x1, Ro, Ri, mats, jag0=None, jag1=None, nx=36, nt=40, ro_fn=None):
    """X o'qi bo'ylab yarim (y>=0) quvur: tashqi(0), ichki(1), kesim yuzlari(2). Uchlari tishli bo'lishi mumkin."""
    verts, faces, mi = [], [], []
    def X(i, th):
        x = x0 + (x1 - x0) * i / nx
        if i == 0 and jag0: x += jag0(th)
        if i == nx and jag1: x += jag1(th)
        return x
    ths = [math.pi * j / nt for j in range(nt + 1)]
    def ring(r_of):
        base = len(verts)
        for i in range(nx + 1):
            for th in ths:
                x = X(i, th); r = r_of(x)
                verts.append((x, r * math.sin(th), r * math.cos(th)))
        return base
    o0 = ring(ro_fn or (lambda x: Ro)); i0 = ring(lambda x: Ri)
    W = nt + 1
    for i in range(nx):
        for j in range(nt):
            a = i * W + j
            faces.append((o0 + a, o0 + a + W, o0 + a + W + 1, o0 + a + 1)); mi.append(0)
            faces.append((i0 + a, i0 + a + 1, i0 + a + W + 1, i0 + a + W)); mi.append(1)
    for j in (0, nt):          # kesim tekisligi (y=0) — tepa va past chiziq
        for i in range(nx):
            a, b = i * W + j, (i + 1) * W + j
            f = (o0 + a, i0 + a, i0 + b, o0 + b)
            faces.append(f if j == 0 else f[::-1]); mi.append(2)
    for i in (0, nx):          # uchlar (tishli halqa)
        for j in range(nt):
            a, b = i * W + j, i * W + j + 1
            f = (o0 + a, o0 + b, i0 + b, i0 + a)
            faces.append(f if i == 0 else f[::-1]); mi.append(2)
    return mesh_obj(name, verts, faces, mats, mat_idx=mi)

# ======================================================================
# 1) PARK: yo'lakcha, maysa, ko'lmak, skameyka
# ======================================================================
park_objs = []
def P_(o): park_objs.append(o); return o
path_m = pbr("path", "concrete_pavement", 0.5)
grass_m = pbr("grass", "leafy_grass", 0.35, tint=(0.75, 0.9, 0.6))
P_(plane("path", (3.2, 40), (0, 4, 0.0), path_m))
P_(plane("grassL", (30, 40), (-16.6, 4, -0.01), grass_m)); P_(plane("grassR", (30, 40), (16.6, 4, -0.01), grass_m))
for s in (-1, 1):
    P_(box(f"curb{s}", (0.12, 40, 0.06), (1.66 * s, 4, 0.02), mat("curb_m", (0.55, 0.55, 0.52), 0.7)))
puddle_m = mat("puddle", (0.02, 0.025, 0.03), 0.02, coat=1.0)
bpy.ops.mesh.primitive_circle_add(vertices=48, radius=0.55, fill_type="NGON", location=(0, 0, 0))
pud = bpy.context.object; pud.name = "puddle"
for v in pud.data.vertices:
    a = math.atan2(v.co.y, v.co.x); k = 1 + 0.18 * math.sin(3 * a + 1) + 0.1 * math.sin(7 * a)
    v.co.x *= k * 1.25; v.co.y *= k * 0.8
pud.data.materials.append(puddle_m); pud.location = (0.05, 0.15, 0.004); P_(pud)
P_(import_gltf(PH + "painted_wooden_bench/painted_wooden_bench.gltf", (2.35, 1.2, 0), rot_z=-90))
P_(import_gltf(PH + "painted_wooden_bench/painted_wooden_bench.gltf", (-2.35, -3.6, 0), rot_z=90))
lamp_m = mat("lamp_m", (0.05, 0.05, 0.05), 0.4, metal=0.8)
for i, y in enumerate((-6, 3.5, 13)):
    P_(cyl(f"lpost{i}", 0.05, 3.6, (2.1, y, 1.8), lamp_m)); P_(sphere(f"lbulb{i}", 0.16, (2.1, y, 3.65), mat("bulb_m", (1, 0.95, 0.85), 0.2, emit=2.0)))
bush_m = mat("bush_m", (0.06, 0.16, 0.04), 0.8, sss=0.2)
for i in range(14):
    s = random.choice((-1, 1)); y = random.uniform(-8, 18)
    o = P_(sphere(f"bush{i}", random.uniform(0.5, 0.9), (s * random.uniform(3.2, 6.5), y, 0.25), bush_m, scale=(1.3, 1.0, 0.8), sub=3))
    d = o.modifiers.new("d", "DISPLACE"); t = bpy.data.textures.new(f"bt{i}", "CLOUDS"); t.noise_scale = 0.3; d.texture = t; d.strength = 0.35
for o in park_objs: vis(o, PARK)

# ======================================================================
# 2) XONA: divan, stolcha, gul, rasm, deraza (timelapse quyosh)
# ======================================================================
RM = V(40.0, 0.0, 0.0)
room_objs = []
def R_(o): room_objs.append(o); return o
floor_m = pbr("floor", "laminate_floor_02", 0.5)
wall_m = pbr("wall", "painted_plaster_wall", 0.6, tint=(0.9, 0.86, 0.8))
X0, X1, Y0, Y1, HZ_ = -2.6, 2.6, -3.0, 2.0, 2.7
R_(plane("rfloor", (X1 - X0, Y1 - Y0), tuple(RM + V((X0 + X1) / 2, (Y0 + Y1) / 2, 0)), floor_m))
R_(box("rceil", (X1 - X0, Y1 - Y0, 0.05), tuple(RM + V((X0 + X1) / 2, (Y0 + Y1) / 2, HZ_ + 0.025)), mat("ceil_m", (0.9, 0.9, 0.88), 0.8)))
R_(box("wall_B", (X1 - X0, 0.1, HZ_), tuple(RM + V(0, Y1 + 0.05, HZ_ / 2)), wall_m))
R_(box("wall_R", (0.1, Y1 - Y0, HZ_), tuple(RM + V(X1 + 0.05, (Y0 + Y1) / 2, HZ_ / 2)), wall_m))
R_(box("wall_F", (X1 - X0, 0.1, HZ_), tuple(RM + V(0, Y0 - 0.05, HZ_ / 2)), wall_m))
# chap devor derazali: (y 0.0..1.5, z 0.9..2.2)
WY0, WY1, WZ0, WZ1 = -0.2, 1.4, 0.85, 2.25
R_(box("wall_L1", (0.1, WY0 - Y0, HZ_), tuple(RM + V(X0 - 0.05, (Y0 + WY0) / 2, HZ_ / 2)), wall_m))
R_(box("wall_L2", (0.1, Y1 - WY1, HZ_), tuple(RM + V(X0 - 0.05, (WY1 + Y1) / 2, HZ_ / 2)), wall_m))
R_(box("wall_L3", (0.1, WY1 - WY0, WZ0), tuple(RM + V(X0 - 0.05, (WY0 + WY1) / 2, WZ0 / 2)), wall_m))
R_(box("wall_L4", (0.1, WY1 - WY0, HZ_ - WZ1), tuple(RM + V(X0 - 0.05, (WY0 + WY1) / 2, (WZ1 + HZ_) / 2)), wall_m))
frame_m = mat("wframe", (0.92, 0.92, 0.9), 0.4)
for (sy, sz, ly, lz) in (((WY1 - WY0) + 0.1, 0.06, (WY0 + WY1) / 2, WZ0), ((WY1 - WY0) + 0.1, 0.06, (WY0 + WY1) / 2, WZ1),
                         (0.06, WZ1 - WZ0, WY0, (WZ0 + WZ1) / 2), (0.06, WZ1 - WZ0, WY1, (WZ0 + WZ1) / 2), (0.04, WZ1 - WZ0, (WY0 + WY1) / 2, (WZ0 + WZ1) / 2)):
    R_(box("wf", (0.12, sy, sz), tuple(RM + V(X0 - 0.03, ly, lz)), frame_m))
R_(box("baseboard", (X1 - X0, 0.02, 0.09), tuple(RM + V(0, Y1 - 0.01, 0.045)), frame_m))
SOFA = RM + V(0.0, 1.62, 0)
R_(import_gltf(PH + "Sofa_01/Sofa_01.gltf", tuple(SOFA), rot_z=0, scale=1.25))
R_(import_gltf(PH + "modern_coffee_table_01/modern_coffee_table_01.gltf", tuple(RM + V(0.0, 0.55, 0)), rot_z=90))
R_(import_gltf(PH + "potted_plant_01/potted_plant_01.gltf", tuple(RM + V(1.6, 1.55, 0)), rot_z=20))
R_(import_gltf(PH + "fancy_picture_frame_01/fancy_picture_frame_01.gltf", tuple(RM + V(0.0, Y1 - 0.01, 1.75)), rot_z=180, scale=1.6))
rug_m = mat("rug", (0.32, 0.12, 0.1), 0.9)
R_(box("rug", (2.6, 1.8, 0.012), tuple(RM + V(0, 0.6, 0.006)), rug_m, bevel=0.004))
# devor soati: timelapse kadrlarida millar tez aylanadi
CLK = RM + V(-1.0, Y1 - 0.02, 1.9)
clk = empty("clock", tuple(CLK)); clk.rotation_euler = (R(90), 0, 0)
R_(cyl("clk_rim", 0.2, 0.04, (0, 0, 0), mat("clk_rim_m", (0.05, 0.05, 0.05), 0.3, metal=0.5), parent=clk, verts=48))
R_(cyl("clk_face", 0.182, 0.045, (0, 0, 0), mat("clk_face_m", (0.95, 0.95, 0.92), 0.5), parent=clk, verts=48))
tick_m = mat("tick_m", (0.02, 0.02, 0.02), 0.5)
for i in range(12):
    a_ = 2 * math.pi * i / 12
    R_(box(f"tick{i}", (0.012, 0.03 if i % 3 else 0.045, 0.01), (0.16 * math.sin(a_), 0.16 * math.cos(a_), -0.024), tick_m, rot=(0, 0, -math.degrees(a_)), parent=clk))
hands = []
for nm, ln, wd in (("hour", 0.1, 0.014), ("minute", 0.15, 0.009)):
    hp = empty("clk_" + nm, (0, 0, -0.03 - (0.004 if nm == "minute" else 0)), clk)
    R_(box("clk_" + nm + "_m", (wd, ln, 0.004), (0, ln / 2 - 0.015, 0), tick_m, parent=hp)); hands.append(hp)
for hp, turns in zip(hands, (2.0, 24.0)):
    hp.rotation_euler = (0, 0, 0); hp.keyframe_insert("rotation_euler", frame=S["days"][0])
    hp.rotation_euler = (0, 0, -2 * math.pi * turns * 0.5); hp.keyframe_insert("rotation_euler", frame=S["days"][1])
    hp.keyframe_insert("rotation_euler", frame=S["weeks"][0])
    hp.rotation_euler = (0, 0, -2 * math.pi * turns * 1.5); hp.keyframe_insert("rotation_euler", frame=S["weeks"][1])
    interp(hp, "LINEAR")
for o in room_objs: vis(o, ROOMR)

# ======================================================================
# 3) MEGAN: yugurish -> sirpanib yiqilish (park), divanda gips (xona), gantel (xona)
# ======================================================================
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
mroot, meg, mmeshes = mc.load_character("meg", "Megan.fbx"); sc.render.fps = 24
soften(mmeshes, 0.48)
def A_(f, inplace=True):
    a = mc.load_action(f, inplace); sc.render.fps = 24; return a
def strip(arm, act, start, repeat=1.0, speed=1.0, src=None, bi=0, bo=0, hold=False):
    s = mc.add_strip(arm, act, start, repeat=repeat, speed=speed, blend=0, hold=hold, src=src)
    s.use_auto_blend = False; s.blend_in = bi; s.blend_out = bo
    return s

JOG = A_("Jogging.fbx", inplace=True)
FALL = A_("Falling_Down.fbx", inplace=False)
RUBA = A_("Sitting_Rubbing_Arm.fbx", inplace=True)
CURL = A_("Bicep_Curl.fbx", inplace=True)
F_FALL0 = 5                                                  # yiqilish strip'i boshlanishi
strip(meg, JOG, -40, repeat=0.8)
strip(meg, FALL, F_FALL0, src=(10, 69), bi=4, bo=0)
_h = strip(meg, FALL, F_FALL0 + 47, src=(68, 69)); _h.scale = 80.0      # oxirgi pozani ushlab turish (hold emas: keyingi inplace harakatlarga Hips siljishi o'tmasin)
# yugurish: root -Y tomonga 0.078 m/kadr, yiqilish boshida to'xtaydi
SPD = 0.078
mroot.location = (0, SPD * 45, 0); mroot.keyframe_insert("location", frame=F_FALL0 - 45)
mroot.location = (0, 0, 0); mroot.keyframe_insert("location", frame=F_FALL0)
# xona: divanda (Sitting_Rubbing_Arm, chap bilakni silaydi), keyin tik turib gantel (Bicep_Curl, chap qo'l bo'lagi)
SIT0 = 296
SIT_Z = float(os.environ.get("SIT_Z", -0.13))
SITP = SOFA + V(0.0, -0.12, SIT_Z)
mroot.location = tuple(SITP); mroot.keyframe_insert("location", frame=SIT0)
strip(meg, RUBA, SIT0, repeat=1.0, src=(1, 240))
strip(meg, RUBA, SIT0 + 192, repeat=1.0, src=(1, 240))
STAND0 = 600
ST = RM + V(0.55, 0.15, 0)
mroot.location = tuple(ST); mroot.keyframe_insert("location", frame=STAND0)
mroot.rotation_euler = (0, 0, 0); mroot.keyframe_insert("rotation_euler", frame=1)
mroot.rotation_euler = (0, 0, R(-18)); mroot.keyframe_insert("rotation_euler", frame=STAND0)
strip(meg, CURL, 612, src=(60, 177), hold=True)
for fc in fcurves(mroot):
    for k in fc.keyframe_points: k.interpolation = "CONSTANT"
    if fc.data_path == "location":
        fc.keyframe_points[0].interpolation = "LINEAR"         # yugurish bo'lagi chiziqli
for o in mmeshes: vis(o, PARK + ROOMR, recursive=False)

# chap bilak: suyak uzunligi va yerga tegish kadri
FA_LEN = meg.data.bones["mixamorig:LeftForeArm"].length * meg.scale[0]
UA_LEN = meg.data.bones["mixamorig:LeftArm"].length * meg.scale[0]
faE = child_of_bone("meg_forearm", meg, "LeftForeArm")
uaE = child_of_bone("meg_upperarm", meg, "LeftArm")
handE = child_of_bone("meg_hand", meg, "LeftHand")
faMid = empty("faMid", (0, FA_LEN * 0.6, 0), faE)
headE = child_of_bone("meg_head", meg, "Head")
faceT = empty("faceT", (0.0, 0.075, 0.11), headE)
def wpos(o, f):
    sc.frame_set(f); bpy.context.view_layer.update(); return o.matrix_world.translation.copy()
F_IMP = None
for f in range(F_FALL0, F_FALL0 + 40):
    sc.frame_set(f); bpy.context.view_layer.update()
    if (meg.matrix_world @ meg.pose.bones["mixamorig:LeftHand"].head).z < 0.035: F_IMP = f; break
F_IMP = F_IMP or 22
F_SNAP = max(F_IMP, S["snap"][0] + 2)
print("FA_LEN", FA_LEN, "F_IMP", F_IMP, "F_SNAP", F_SNAP)

# gips (chap bilak): xona divan kadrlarida
cast_m = mat("cast", (0.93, 0.93, 0.9), 0.75, sss=0.1, sss_scale=0.01)
_cn = cast_m.node_tree.nodes; _cl = cast_m.node_tree.links
_nz = _cn.new("ShaderNodeTexNoise"); _nz.inputs["Scale"].default_value = 180; _bp = _cn.new("ShaderNodeBump"); _bp.inputs["Strength"].default_value = 0.25
_cl.new(_nz.outputs["Fac"], _bp.inputs["Height"]); _cl.new(_bp.outputs[0], _cn["Principled BSDF"].inputs["Normal"])
CR0 = float(os.environ.get("CAST_R0", 0.045)); CR1 = float(os.environ.get("CAST_R1", 0.036))
L_ = FA_LEN
cast = lathe_y("cast", [(L_ * 0.12, CR0 - 0.006), (L_ * 0.16, CR0), (L_ * 0.6, (CR0 + CR1) / 2 + 0.002), (L_ * 1.0, CR1),
                        (L_ * 1.06, CR1 + 0.002), (L_ * 1.1, CR1 - 0.004)], cast_m, segs=28)
cast.parent = faE
cast_ranges = rng("days", "weeks")
vis(cast, cast_ranges)
# gantel (chap qo'lda)
db_m = mat("dumbbell", (0.03, 0.03, 0.035), 0.35, metal=0.6)
dbE = empty("dbE", (float(os.environ.get("DB_X", 0.0)), float(os.environ.get("DB_Y", 0.065)), float(os.environ.get("DB_Z", -0.02))), handE)
db = cyl("db_bar", 0.014, 0.2, (0, 0, 0), mat("db_bar_m", (0.6, 0.6, 0.62), 0.25, metal=1.0), rot=(0, 90, 0), parent=dbE)
for s in (-1, 1):
    cyl(f"db_w{s}", 0.055, 0.05, (s * 0.085, 0, 0), db_m, rot=(0, 90, 0), parent=dbE, verts=6)
for o in [db] + list(dbE.children): vis(o, rng("eng", "xheal"), recursive=False)

# ======================================================================
# 4) RENTGEN: shaffof Megan + chap qo'l suyaklari (yelka, bilak, tirsak, kaft, barmoqlar)
# ======================================================================
xbody = xr_mat("xr_body")
ghosts = []
for o in mmeshes:
    if "Eyelash" in o.name or "Sneakers" in o.name: continue
    g = o.copy(); g.name = o.name + "_xray"; sc.collection.objects.link(g)
    g.animation_data_clear()
    for slot in g.material_slots: slot.link = "OBJECT"; slot.material = xbody
    ghosts.append(g)
for g in ghosts: vis(g, XR, recursive=False)
for o in mmeshes: vis(o, PARK + ROOMR, recursive=False)
xbone = bone_xr_mat("xr_bone")
xcrack = mat("xr_crack", (1.0, 0.2, 0.05), 0.5, emit=0.0, emit_col=(1.0, 0.25, 0.05))
xbones = []
def bone_prof(L, r, knob0=1.6, knob1=1.5, t0=0.0, t1=1.0, n=14):
    pts = []
    for i in range(n + 1):
        t = t0 + (t1 - t0) * i / n
        k = 1 + (knob0 - 1) * max(0, 1 - t / 0.14) ** 2 + (knob1 - 1) * max(0, 1 - (1 - t) / 0.14) ** 2
        rr = r * k
        if i == 0 and t0 < 0.01: rr *= 0.7
        if i == n and t1 > 0.99: rr *= 0.7
        pts.append((L * t, rr))
    return pts
uah = lathe_y("x_humerus", bone_prof(UA_LEN, 0.0095, 2.2, 1.9), xbone); uah.parent = uaE; xbones.append(uah)
BRK = 0.62                                                   # sinish joyi (bilak uzunligi ulushi)
pieces = {}
for nm, off, r in (("radius", (0.012, 0, 0.004), 0.0072), ("ulna", (-0.011, 0, -0.003), 0.0065)):
    j = jag_fn(hash(nm) % 1000, 0.0035)
    e = empty(f"x_{nm}_e", off, faE)
    pa = lathe_y(f"x_{nm}_a", bone_prof(FA_LEN, r, 1.9 if nm == "ulna" else 1.4, 1.3 if nm == "ulna" else 1.9, 0.0, BRK), xbone, jag1=j)
    pa.parent = e
    de = empty(f"x_{nm}_de", (0, FA_LEN * BRK, 0), e)          # distal bo'lak siljiydi/buriladi
    pb = lathe_y(f"x_{nm}_b", [(y - FA_LEN * BRK, rr) for y, rr in bone_prof(FA_LEN, r, 1.9 if nm == "ulna" else 1.4, 1.3 if nm == "ulna" else 1.9, BRK, 1.0)],
                 xbone, jag0=j)
    pb.parent = de
    pieces[nm] = de; xbones += [pa, pb]
    # qadoq (bitgandan keyin): halqa
    cal = lathe_y(f"x_{nm}_callus", [(-0.03, r * 0.9), (-0.018, r * 1.5), (0, r * 1.85), (0.018, r * 1.5), (0.03, r * 0.9)], None, segs=20)
    cal.parent = de; pieces[nm + "_cal"] = cal
# sinish: F_SNAP da distal bo'laklar siljiydi; xheal da bitgan (joyida) + qadoq
for nm, (dx, dz, rx, rz) in (("radius", (0.009, 0.005, 12, -8)), ("ulna", (-0.006, 0.004, -9, 7))):
    de = pieces[nm]
    key(de, 1, loc=(0, FA_LEN * BRK, 0), rot=(0, 0, 0)); key(de, F_SNAP - 1, loc=(0, FA_LEN * BRK, 0), rot=(0, 0, 0))
    key(de, F_SNAP + 1, loc=(dx * 1.3, FA_LEN * BRK - 0.004, dz * 1.3), rot=(rx * 1.3, 0, rz * 1.3))
    key(de, F_SNAP + 4, loc=(dx, FA_LEN * BRK - 0.003, dz), rot=(rx, 0, rz))
    key(de, S["xheal"][0] - 1, loc=(dx, FA_LEN * BRK - 0.003, dz), rot=(rx, 0, rz))
    key(de, S["xheal"][0], loc=(0, FA_LEN * BRK, 0), rot=(0, 0, 0))
    for fc in fcurves(de):
        for k in fc.keyframe_points:
            if k.co[0] >= S["xheal"][0] - 1: k.interpolation = "CONSTANT"
gold_m = bone_xr_mat("xr_gold", col=(1.0, 0.72, 0.22), glow=2.2, base=0.3, opa=0.3)
for nm in ("radius", "ulna"):
    c = pieces[nm + "_cal"]; c.data.materials.append(gold_m); vis(c, [S["xheal"]])
# sinish uchquni (qizil chaqnash)
crackL = point("crack_glow", (0, 0, 0), 0.01, (1.0, 0.25, 0.05), [(1, 0), (F_SNAP - 1, 0), (F_SNAP, 3.0), (F_SNAP + 3, 1.2), (F_SNAP + 8, 0.0)], const=False)
crackL.parent = faMid
# qo'l kafti va barmoqlar
fingers = []
for b in meg.data.bones:
    n = b.name.replace("mixamorig:", "")
    if n.startswith("LeftHand") and n != "LeftHand" and not n.endswith("4"):
        fingers.append(n)
for n in fingers:
    bl = meg.data.bones["mixamorig:" + n].length * meg.scale[0]
    e = child_of_bone("xf_" + n, meg, n)
    o = lathe_y("x_" + n, bone_prof(bl, 0.0042 if "Thumb" not in n else 0.005, 1.35, 1.25, n=6), xbone, segs=10); o.parent = e
    xbones.append(o)
    if n.endswith("1"):        # kaft suyagi (metakarpal): kaft boshidan barmoq asosigacha
        hb = meg.data.bones["mixamorig:LeftHand"]; fb = meg.data.bones["mixamorig:" + n]
        loc_ = (hb.matrix_local.inverted() @ fb.head_local) * meg.scale[0]
        if "Thumb" in n: continue
        ln = loc_.length
        e2 = empty("xm_" + n, (0, 0, 0), handE)
        e2.rotation_euler = Vector((0, 1, 0)).rotation_difference(loc_.normalized()).to_euler()
        o2 = lathe_y("x_meta_" + n, bone_prof(ln * 0.92, 0.0045, 1.4, 1.5, n=6), xbone, segs=10); o2.parent = e2
        xbones.append(o2)
for o in xbones: vis(o, XR, recursive=False)

# ======================================================================
# 5) MIKRO DUNYO: singan suyakning 50x yarim kesimi (MW atrofida, suyak X o'qi bo'ylab, kesim y=0 tekisligida)
# ======================================================================
MW = V(300.0, 0.0, 0.0)
mic_objs = []
def M_(o, loc=True):
    if loc: o.location = tuple(MW + Vector(o.location))
    mic_objs.append(o); return o
def tex_mat(name, c1, c2, scale, rough=0.5, sss=0.0, kind="NOISE", bump=0.3, coat=0.0, sss_scale=0.05, emit=0.0, stretch=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; b = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = stretch or (1, 1, 1)
    L.new(tc.outputs["Object"], mp.inputs[0])
    if kind == "NOISE":
        t = N.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = scale; t.inputs["Detail"].default_value = 6; fo = t.outputs["Fac"]
    elif kind == "WAVE":
        t = N.new("ShaderNodeTexWave"); t.inputs["Scale"].default_value = scale; t.inputs["Distortion"].default_value = 6; t.inputs["Detail"].default_value = 4
        t.wave_type = "BANDS"; t.bands_direction = "Z"; fo = t.outputs["Fac"]
    else:
        t = N.new("ShaderNodeTexVoronoi"); t.inputs["Scale"].default_value = scale; t.feature = "DISTANCE_TO_EDGE"; fo = t.outputs["Distance"]
        fo = math_n(N, L, "POWER", math_n(N, L, "MULTIPLY", fo, 4.0, clamp=True), 0.5)
    L.new(mp.outputs[0], t.inputs["Vector"])
    cr = N.new("ShaderNodeMix"); cr.data_type = "RGBA"; cr.inputs[6].default_value = (*c1, 1); cr.inputs[7].default_value = (*c2, 1)
    L.new(fo, cr.inputs["Factor"]); L.new(cr.outputs[2], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough; b.inputs["Subsurface Weight"].default_value = sss; b.inputs["Subsurface Scale"].default_value = sss_scale
    b.inputs["Coat Weight"].default_value = coat
    if emit:
        L.new(cr.outputs[2], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; L.new(fo, bp.inputs["Height"]); L.new(bp.outputs[0], b.inputs["Normal"])
    return m
bone_out = tex_mat("m_bone_out", (0.78, 0.62, 0.52), (0.92, 0.84, 0.7), 6, 0.55, sss=0.15, sss_scale=0.05, bump=0.2)
bone_in = tex_mat("m_bone_in", (0.35, 0.05, 0.03), (0.8, 0.45, 0.22), 22, 0.6, kind="VORONOI", bump=0.5)
bone_cut = tex_mat("m_bone_cut", (0.8, 0.72, 0.58), (0.96, 0.92, 0.82), 14, 0.5, kind="WAVE", bump=0.15, stretch=(1, 1, 1))
marrow_m = tex_mat("m_marrow", (0.42, 0.05, 0.03), (0.93, 0.68, 0.36), 26, 0.55, sss=0.3, sss_scale=0.02, kind="VORONOI", bump=0.8)
muscle_m = tex_mat("m_muscle", (0.28, 0.02, 0.02), (0.6, 0.08, 0.07), 3, 0.4, sss=0.3, sss_scale=0.1, kind="WAVE", bump=0.4, coat=0.4,
                   stretch=(0.15, 1, 1))
muscle_in = tex_mat("m_muscle_in", (0.12, 0.01, 0.01), (0.3, 0.04, 0.03), 4, 0.35, coat=0.6, bump=0.3)
GAP = 0.13
BR_O, BR_I = 0.5, 0.33
jL = jag_fn(5, 0.07); jR = jag_fn(5, 0.07)
M_(half_shell("bone_L", -5.0, -GAP, BR_O, BR_I, [bone_out, bone_in, bone_cut], jag1=jL))
M_(half_shell("bone_R", GAP, 5.0, BR_O, BR_I, [bone_out, bone_in, bone_cut], jag0=jR))
M_(half_shell("marrow_L", -5.0, -GAP - 0.01, BR_I - 0.003, 0.02, [marrow_m, marrow_m, marrow_m], jag1=jL, nt=24))
M_(half_shell("marrow_R", GAP + 0.01, 5.0, BR_I - 0.003, 0.02, [marrow_m, marrow_m, marrow_m], jag0=jR, nt=24))
M_(half_shell("muscle", -7.0, 7.0, 2.6, 0.95, [muscle_in, muscle_in, muscle_m], nx=40, nt=48,
              ro_fn=lambda x: 2.6))
# suyak usti parda (periosteum) — yupqa pushti qatlam
peri_m = mat("m_peri", (0.75, 0.38, 0.36), 0.35, sss=0.4, sss_scale=0.02, coat=0.4)
M_(half_shell("peri_L", -5.0, -GAP - 0.04, BR_O + 0.025, BR_O + 0.003, [peri_m, peri_m, peri_m], jag1=jag_fn(9, 0.03), nt=40))
M_(half_shell("peri_R", GAP + 0.04, 5.0, BR_O + 0.025, BR_O + 0.003, [peri_m, peri_m, peri_m], jag0=jag_fn(9, 0.03), nt=40))
# qon tomirlari (y>0, suyak atrofida): singan joyda yirtilgan
vess_m = mat("m_vessel", (0.5, 0.02, 0.03), 0.3, sss=0.4, sss_scale=0.05, coat=0.5)
VESS = [(0.3, 0.72, 0.035), (0.35, -0.7, 0.03), (0.75, 0.25, 0.028)]
for i, (y, z, r) in enumerate(VESS):
    for s in (-1, 1):
        x0, x1 = (0.32, 6.0) if s > 0 else (-6.0, -0.32)
        o = cyl(f"vessel{i}{s}", r, x1 - x0, ((x0 + x1) / 2, y, z), vess_m, rot=(0, 90, 0), verts=16); M_(o)
# --- qon quyqasi -> tog'ay -> suyak qadoq (bitta yarim aylanma jism, shape key'lar bilan) ---
cal_m = bpy.data.materials.new("m_callus"); cal_m.use_nodes = True
N = cal_m.node_tree.nodes; L = cal_m.node_tree.links; out = N["Material Output"]; N.remove(N["Principled BSDF"])
tc = N.new("ShaderNodeTexCoord")
def pr(col, rough, sss=0.0, coat=0.0, sss_r=0.05):
    b = N.new("ShaderNodeBsdfPrincipled"); b.inputs["Roughness"].default_value = rough; b.inputs["Subsurface Weight"].default_value = sss
    b.inputs["Subsurface Scale"].default_value = sss_r; b.inputs["Coat Weight"].default_value = coat
    if isinstance(col, tuple): b.inputs["Base Color"].default_value = (*col, 1)
    else: L.new(col, b.inputs["Base Color"])
    return b
def cmix(fac, a, b_):
    x = N.new("ShaderNodeMix"); x.data_type = "RGBA"; x.inputs[6].default_value = (*a, 1); x.inputs[7].default_value = (*b_, 1)
    L.new(fac, x.inputs["Factor"]); return x.outputs[2]
nzc = N.new("ShaderNodeTexNoise"); nzc.inputs["Scale"].default_value = 7; nzc.inputs["Detail"].default_value = 8; L.new(tc.outputs["Object"], nzc.inputs["Vector"])
vor = N.new("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 18; vor.feature = "DISTANCE_TO_EDGE"; L.new(tc.outputs["Object"], vor.inputs["Vector"])
blood_b = pr(cmix(nzc.outputs["Fac"], (0.12, 0.004, 0.004), (0.4, 0.02, 0.015)), 0.3, sss=0.3, coat=0.6)
lac = math_n(N, L, "POWER", math_n(N, L, "MULTIPLY", vor.outputs["Distance"], 3.0, clamp=True), 0.35)     # tog'ay hujayra bo'shliqlari
cart_b = pr(cmix(math_n(N, L, "MULTIPLY", lac, nzc.outputs["Fac"]), (0.12, 0.16, 0.3), (0.42, 0.52, 0.68)), 0.22, sss=0.35, coat=0.7, sss_r=0.03)
pores = math_n(N, L, "POWER", math_n(N, L, "MULTIPLY", vor.outputs["Distance"], 5.0, clamp=True), 0.6)
bone_b = pr(cmix(pores, (0.32, 0.2, 0.12), (0.8, 0.72, 0.58)), 0.6, sss=0.1)
cartV = value_node(cal_m, "cart", 0.0); boneV = value_node(cal_m, "bone", 0.0); glowV = value_node(cal_m, "glow", 0.0)
pulseV = value_node(cal_m, "pulse", 0.0); minV = value_node(cal_m, "mineral", 0.0)
nz2 = N.new("ShaderNodeTexNoise"); nz2.inputs["Scale"].default_value = 2.5; nz2.inputs["Detail"].default_value = 3; L.new(tc.outputs["Object"], nz2.inputs["Vector"])
def front(v):          # dog'-dog' tarqaluvchi o'tish: clamp(((v*1.5-0.25) - n) * 7 + 0.5)
    return math_n(N, L, "ADD", math_n(N, L, "MULTIPLY", math_n(N, L, "SUBTRACT", math_n(N, L, "SUBTRACT", math_n(N, L, "MULTIPLY", v, 1.5), 0.25), nz2.outputs["Fac"]), 7.0), 0.5, clamp=True)
m1 = N.new("ShaderNodeMixShader"); L.new(front(cartV), m1.inputs[0]); L.new(blood_b.outputs[0], m1.inputs[1]); L.new(cart_b.outputs[0], m1.inputs[2])
m2 = N.new("ShaderNodeMixShader"); L.new(front(boneV), m2.inputs[0]); L.new(m1.outputs[0], m2.inputs[1]); L.new(bone_b.outputs[0], m2.inputs[2])
# minerallar: oltinrang nuqtalar (tog'ay ichida), qattiqlashganda yo'qoladi
vor2 = N.new("ShaderNodeTexVoronoi"); vor2.inputs["Scale"].default_value = 40; L.new(tc.outputs["Object"], vor2.inputs["Vector"])
dots = math_n(N, L, "SUBTRACT", 1.0, math_n(N, L, "MULTIPLY", vor2.outputs["Distance"], 6.0, clamp=True))
dots = math_n(N, L, "POWER", dots, 3.0)
lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.4
emS = math_n(N, L, "ADD", math_n(N, L, "MULTIPLY", dots, math_n(N, L, "MULTIPLY", minV, 6.0)),
             math_n(N, L, "MULTIPLY", math_n(N, L, "POWER", lw.outputs["Facing"], 2.0), math_n(N, L, "MULTIPLY", glowV, 5.0)))
em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (1.0, 0.7, 0.25, 1); L.new(emS, em.inputs["Strength"])
emP = N.new("ShaderNodeEmission"); emP.inputs["Color"].default_value = (1.0, 0.18, 0.05, 1)
L.new(math_n(N, L, "MULTIPLY", math_n(N, L, "POWER", nzc.outputs["Fac"], 3.0), math_n(N, L, "MULTIPLY", pulseV, 8.0)), emP.inputs["Strength"])
a1 = N.new("ShaderNodeAddShader"); L.new(m2.outputs[0], a1.inputs[0]); L.new(em.outputs[0], a1.inputs[1])
a2 = N.new("ShaderNodeAddShader"); L.new(a1.outputs[0], a2.inputs[0]); L.new(emP.outputs[0], a2.inputs[1])
L.new(a2.outputs[0], out.inputs[0])
bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.8; L.new(math_n(N, L, "ADD", nzc.outputs["Fac"], math_n(N, L, "MULTIPLY", lac, 0.3)), bp.inputs["Height"])
for b_ in (blood_b, cart_b, bone_b): L.new(bp.outputs[0], b_.inputs["Normal"])
# geometriya: X bo'ylab yarim aylanma (y>=0), kesim yuzi y=+0.004 da
CX = [(-1.25 + 2.5 * i / 60) for i in range(61)]
def r_seed(x): return 0.05 * max(0.0, 1 - abs(x) / 0.2)
def r_clot(x):
    a = abs(x)
    if a < GAP + 0.06: return 0.6 + 0.04 * math.cos(x * 20)
    return max(0.02, 0.6 - (a - GAP - 0.06) * 2.2)
def r_cal(x):
    a = abs(x)
    return max(0.02, BR_O + 0.2 * math.cos(min(1.0, a / 1.15) * math.pi / 2) ** 1.5 + (0.02 * math.sin(x * 9) if a < 1.1 else 0) - (0.0 if a < 1.15 else 0.4))
NT = 40
def cal_verts(rf, lump=0.0):
    vs = []
    for x in CX:
        r0 = rf(x)
        for j in range(NT + 1):
            th = math.pi * j / NT
            r = r0 * (1 + lump * (0.6 * math.sin(7 * x + 3 * th + 1) + 0.4 * math.sin(13 * x - 5 * th) + 0.3 * math.sin(23 * x + 9 * th + 2)))
            vs.append((x, r * math.sin(th) + 0.004, r * math.cos(th)))
    for x in CX:          # kesim yuzi: tepa va past o'rtasidagi markaz chizig'i
        vs.append((x, 0.004, 0.0))
    return vs
W = NT + 1; NX = len(CX)
faces = []
for i in range(NX - 1):
    for j in range(NT):
        a = i * W + j; faces.append((a, a + 1, a + W + 1, a + W))
CEN = NX * W
for i in range(NX - 1):
    t0, t1 = i * W, (i + 1) * W; b0, b1 = i * W + NT, (i + 1) * W + NT; c0, c1 = CEN + i, CEN + i + 1
    faces.append((t0, c0, c1, t1)); faces.append((c0, b0, b1, c1))
for i in (0, NX - 1):
    for j in range(NT):
        a = i * W + j; f = (a, CEN + i, a + 1)
        faces.append(f if i == NX - 1 else f[::-1])
callus = mesh_obj("callus", cal_verts(r_seed), faces, cal_m)
callus.shape_key_add(name="Basis", from_mix=False)
kc = callus.shape_key_add(name="clot", from_mix=False); kc.value = 0
kk = callus.shape_key_add(name="callus", from_mix=False); kk.value = 0
vs_s, vs_c, vs_k = cal_verts(r_seed), cal_verts(r_clot, 0.06), cal_verts(r_cal, 0.035)
for i in range(len(vs_s)):
    kc.data[i].co = vs_c[i]
    kk.data[i].co = tuple(Vector(vs_k[i]) - Vector(vs_c[i]) + Vector(vs_s[i]))
M_(callus)
def skey(k, f, v): k.value = v; k.keyframe_insert("value", frame=f)
B0, B1 = S["blood"]
skey(kc, 1, 0.0); skey(kc, B0 + 4, 0.0); skey(kc, B0 + 45, 0.7); skey(kc, F_QUYQA, 1.0)
C0, C1 = S["cart"]
skey(kk, 1, 0.0); skey(kk, C0 + 8, 0.0); skey(kk, C1 - 6, 1.0)
val_key(cal_m, "cart", 1, 0.0); val_key(cal_m, "cart", C0 + 18, 0.0); val_key(cal_m, "cart", C1 - 4, 1.0)
CA0, CA1 = S["calc"]; HA0, HA1 = S["harden"]
val_key(cal_m, "mineral", 1, 0.0); val_key(cal_m, "mineral", CA0 + 20, 0.0); val_key(cal_m, "mineral", CA1, 0.6)
val_key(cal_m, "mineral", F_QATTIQ, 0.4); val_key(cal_m, "mineral", HA1 - 8, 0.0)
val_key(cal_m, "bone", 1, 0.0); val_key(cal_m, "bone", CA1 - 10, 0.08); val_key(cal_m, "bone", F_QATTIQ - 4, 0.3); val_key(cal_m, "bone", HA1 - 10, 1.0)
val_key(cal_m, "pulse", 1, 0.0); val_key(cal_m, "pulse", F_KOPRIK - 6, 0.0); val_key(cal_m, "pulse", F_KOPRIK, 1.0); val_key(cal_m, "pulse", F_KOPRIK + 22, 0.0)
val_key(cal_m, "glow", 1, 0.0); val_key(cal_m, "glow", F_MUST - 5, 0.0); val_key(cal_m, "glow", F_MUST + 1, 1.4); val_key(cal_m, "glow", END, 0.6)
# --- zarralar ---
def disc_mesh(name, r, flat, m):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=r, location=(0, 0, 0)); o = bpy.context.object
    for v in o.data.vertices:
        rr = math.hypot(v.co.x, v.co.y) / r
        v.co.z *= flat * (0.45 + 0.9 * rr * rr)            # o'rtasi botiq disk (eritrotsit)
    o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = True
    d = o.data; bpy.data.objects.remove(o, do_unlink=True); return d
rbc_m = mat("m_rbc", (0.55, 0.02, 0.02), 0.3, sss=0.5, sss_scale=0.02, coat=0.6)
rbc_d = disc_mesh("rbc", 0.055, 0.45, rbc_m)
def rnd_in_gap():
    return V(random.uniform(-GAP * 0.9, GAP * 0.9), random.uniform(-0.1, 0.35), random.uniform(-0.55, 0.55))
cells = []
for i in range(55):
    vy, vz, _ = random.choice(VESS); s = random.choice((-1, 1))
    st = V(s * 0.34, vy, vz) + V(0, random.uniform(-0.03, 0.03), random.uniform(-0.03, 0.03))
    en = rnd_in_gap() if i % 3 else V(random.uniform(-0.5, 0.5), random.uniform(-0.25, 0.05), random.choice((-1, 1)) * random.uniform(0.62, 0.9))
    f0 = random.randint(B0 - 30, B0 + 55); f1 = f0 + random.randint(28, 55)
    o = sphere(f"rbc{i}", 0, (0, 0, 0), None, data=rbc_d); M_(o, loc=False)
    mid = (st + en) / 2 + V(0, random.uniform(-0.25, -0.05), random.uniform(-0.15, 0.15))
    for f, p in ((f0, st), ((f0 + f1) // 2, mid), (f1, en)):
        key(o, f, loc=tuple(MW + p), rot=(random.uniform(0, 360), random.uniform(0, 360), 0))
    key(o, f1 + 40, loc=tuple(MW + en + V(0, -0.02, 0)), rot=(random.uniform(0, 360), random.uniform(0, 360), 0))
    o.scale = (1, 1, 1); cells.append(o)
    vis(o, [(max(f0, S["dive"][0]), S["bridge"][1])])
# oq qon hujayralari (sho'ng'ish kadrida yonidan o'tadi)
wbc_m = tex_mat("m_wbc", (0.75, 0.72, 0.78), (0.95, 0.94, 0.97), 22, 0.45, sss=0.5, sss_scale=0.03, bump=0.8)
D0, D1 = S["dive"]
for i in range(26):
    o = M_(sphere(f"wbc{i}", random.uniform(0.07, 0.12), (0, 0, 0), wbc_m, sub=3), loc=False)
    y = random.uniform(-2.5, 0.3); z = random.uniform(-1.4, 1.4) * (1 if abs(y) > 0.6 else 1.6)
    if abs(z) < 0.6 and y > -0.6: z = math.copysign(0.75, z)
    x0 = random.uniform(-7, -2.5); x1 = x0 + random.uniform(4.5, 7.5)
    f0 = D0 - random.randint(0, 20); f1 = D1 + random.randint(0, 25)
    key(o, f0, loc=tuple(MW + V(x0, y, z))); key(o, f1, loc=tuple(MW + V(min(x1, -0.2 - random.uniform(0, 0.3)) if random.random() < 0.6 else x1, y + random.uniform(-0.2, 0.2), z * 0.8)))
    interp(o, "LINEAR", "location")
    vis(o, [S["dive"]])
# maxsus hujayralar (xondroblastlar): binafsha, quyqaga o'rmalab kirib, erib ketadi
chon_m = tex_mat("m_chon", (0.35, 0.12, 0.55), (0.62, 0.35, 0.85), 16, 0.35, sss=0.5, sss_scale=0.03, bump=0.6, emit=0.15)
for i in range(34):
    x = random.uniform(-1.0, 1.0); th = random.uniform(0.08, math.pi - 0.08)
    rc = r_cal(x); r0 = rc + random.uniform(0.25, 0.55)
    st = V(x * 1.2, r0 * math.sin(th) * 0.6 - 0.3, r0 * math.cos(th)); en = V(x, rc * math.sin(th) * 0.5, rc * math.cos(th) * 0.97)
    f0 = random.randint(C0 - 6, C0 + 35); f1 = f0 + random.randint(30, 50)
    o = M_(sphere(f"chon{i}", random.uniform(0.045, 0.07), (0, 0, 0), chon_m, sub=3), loc=False)
    o.scale = (1.3, 1.0, 0.85)
    key(o, f0, loc=tuple(MW + st), scale=(1.3, 1.0, 0.85)); key(o, f1, loc=tuple(MW + en), scale=(1.3, 1.0, 0.85))
    key(o, f1 + 18, loc=tuple(MW + en * 0.98), scale=(0.01, 0.01, 0.01))
    vis(o, [(max(f0, C0), C1)])
# kalsiy va minerallar: tomirlardan oqib kelib qadoqqa yopishadi
calc_m = mat("m_calc", (1.0, 0.8, 0.4), 0.2, emit=6.0, emit_col=(1.0, 0.75, 0.3))
calc_d = None
for i in range(130):
    vy, vz, vr = random.choice(VESS); s = random.choice((-1, 1))
    xs = s * random.uniform(1.0, 4.5)
    x = random.uniform(-1.05, 1.05); th = random.uniform(0.05, math.pi - 0.05); rc = r_cal(x) + 0.01
    en = V(x, rc * math.sin(th) * 0.35, rc * math.cos(th))
    st = V(xs, vy - 0.05, vz)
    f0 = random.randint(CA0 - 15, CA0 + 50); fm = f0 + random.randint(12, 22); f1 = fm + random.randint(12, 25)
    if calc_d is None:
        o = sphere(f"calc{i}", 0.016, (0, 0, 0), calc_m, sub=2); calc_d = o.data
    else:
        o = sphere(f"calc{i}", 0, (0, 0, 0), None, data=calc_d)
    M_(o, loc=False)
    key(o, f0, loc=tuple(MW + st)); key(o, fm, loc=tuple(MW + V(xs * 0.4, vy * 0.6 - 0.15, vz * 0.9))); key(o, f1, loc=tuple(MW + en))
    vis(o, [(max(f0, CA0), F_QATTIQ + 10)])
# mikro dunyo ob'ektlari faqat mikro kadrlarda
for o in mic_objs:
    if not o.name.startswith(("rbc", "wbc", "chon", "calc")): vis(o, MIC)

# ======================================================================
# 6) LOGO sahnasi: ZUCK FILMS (qora yaltiroq pol, qizil chiroqlar, nur chaqnashi)
# ======================================================================
LG = V(-300.0, 0.0, 0.0)
logo_objs = []
LO0, LO1 = S["logo"]
lm = bpy.data.materials.new("m_logo"); lm.use_nodes = True; N = lm.node_tree.nodes; L = lm.node_tree.links
out = N["Material Output"]; N.remove(N["Principled BSDF"])
img = N.new("ShaderNodeTexImage"); img.image = bpy.data.images.load(os.path.join(HERE, "logo.png")); img.extension = "CLIP"
tcl = N.new("ShaderNodeTexCoord"); L.new(tcl.outputs["UV"], img.inputs[0])
stV = value_node(lm, "strength", 0.0); swV = value_node(lm, "sweep", -1.0)
# nur chizig'i: diagonal yorug' tasma (uv.x + 0.35*uv.y - sweep)
sep = N.new("ShaderNodeSeparateXYZ"); L.new(tcl.outputs["UV"], sep.inputs[0])
dd = math_n(N, L, "ABSOLUTE", math_n(N, L, "SUBTRACT", math_n(N, L, "ADD", sep.outputs[0], math_n(N, L, "MULTIPLY", sep.outputs[1], 0.35)), swV))
band = math_n(N, L, "POWER", math_n(N, L, "SUBTRACT", 1.0, math_n(N, L, "DIVIDE", dd, 0.07), clamp=True), 2.0)
emS = math_n(N, L, "MULTIPLY", stV, math_n(N, L, "ADD", 1.0, math_n(N, L, "MULTIPLY", band, 3.0)))
em = N.new("ShaderNodeEmission"); L.new(img.outputs["Color"], em.inputs["Color"]); L.new(emS, em.inputs["Strength"])
tr = N.new("ShaderNodeBsdfTransparent")
alpha = math_n(N, L, "MULTIPLY", img.outputs["Alpha"], math_n(N, L, "MINIMUM", stV, 1.0))
mx = N.new("ShaderNodeMixShader"); L.new(alpha, mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2])
L.new(mx.outputs[0], out.inputs[0])
LW_, LH_ = 1.9, 1.9 * 570 / 1160
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0)); lp = bpy.context.object; lp.name = "logo_plane"
lp.scale = (LW_, LH_, 1); bpy.ops.object.transform_apply(scale=True); lp.data.materials.append(lm)
lp.rotation_euler = (R(90), 0, 0); lp.location = tuple(LG + V(0, 0, 0.62)); logo_objs.append(lp)
val_key(lm, "strength", 1, 0.0); val_key(lm, "strength", LO0 + 2, 0.0); val_key(lm, "strength", LO0 + 7, 2.6)
val_key(lm, "strength", LO0 + 12, 1.15); val_key(lm, "strength", LO1, 1.25)
val_key(lm, "sweep", 1, -0.6); val_key(lm, "sweep", LO0 + 14, -0.6); val_key(lm, "sweep", LO0 + 36, 1.6)
key(lp, LO0, scale=1.18); key(lp, LO0 + 9, scale=0.98); key(lp, LO0 + 14, scale=1.0); key(lp, LO1, scale=1.03)
floor_lm = mat("m_logo_floor", (0.004, 0.004, 0.005), 0.12, coat=1.0)
logo_objs.append(plane("logo_floor", (30, 30), tuple(LG + V(0, 4, 0)), floor_lm))
bgm = bpy.data.materials.new("m_logo_bg"); bgm.use_nodes = True; N = bgm.node_tree.nodes; L = bgm.node_tree.links
out = N["Material Output"]; N.remove(N["Principled BSDF"])
tcb = N.new("ShaderNodeTexCoord"); gr = N.new("ShaderNodeTexGradient"); gr.gradient_type = "SPHERICAL"
mpb = N.new("ShaderNodeMapping"); mpb.inputs["Scale"].default_value = (0.32, 0.6, 1); L.new(tcb.outputs["Object"], mpb.inputs[0]); L.new(mpb.outputs[0], gr.inputs[0])
emb = N.new("ShaderNodeEmission"); emb.inputs["Color"].default_value = (0.6, 0.02, 0.01, 1)
bgS = value_node(bgm, "bg", 0.0)
L.new(math_n(N, L, "MULTIPLY", math_n(N, L, "POWER", gr.outputs["Fac"], 2.0), bgS), emb.inputs["Strength"]); L.new(emb.outputs[0], out.inputs[0])
bgp = plane("logo_bg", (12, 7), tuple(LG + V(0, 3.0, 1.4)), bgm, rot=(90, 0, 0)); logo_objs.append(bgp)
val_key(bgm, "bg", 1, 0.0); val_key(bgm, "bg", LO0 + 3, 0.0); val_key(bgm, "bg", LO0 + 9, 0.9); val_key(bgm, "bg", LO1, 0.45)
dust_m = mat("m_dust", (1.0, 0.3, 0.15), 0.5, emit=3.0, emit_col=(1.0, 0.25, 0.1))
dust_d = None
for i in range(46):
    p0 = LG + V(random.uniform(-1.6, 1.6), random.uniform(-1.6, 1.6), random.uniform(0.05, 1.8))
    if dust_d is None:
        o = sphere("dust0", 0.006, (0, 0, 0), dust_m, sub=1); dust_d = o.data
    else:
        o = sphere(f"dust{i}", 0, (0, 0, 0), None, data=dust_d)
    key(o, LO0, loc=tuple(p0)); key(o, LO1, loc=tuple(p0 + V(random.uniform(-0.1, 0.1), 0, random.uniform(0.05, 0.25))))
    interp(o, "LINEAR", "location"); logo_objs.append(o)
for o in logo_objs: vis(o, LOGOR, recursive=False)

# ======================================================================
# 7) KAMERALAR
# ======================================================================
def rig(name, target):
    e = empty(name + "_rig"); c = e.constraints.new("COPY_LOCATION"); c.target = target; return e
def rel_cam(name, target, lens, fstop, offsets, track=None, clip=0.003):
    r_ = rig(name, target)
    c = shot_cam(name, (0, 0, 0), track or target, lens, fstop, focus=track or target, clip=clip)
    c.parent = r_
    path_keys(c, offsets)
    return c
def abs_cam(name, pts, tgt_pts, lens, fstop, clip=0.005):
    t = empty(name + "_t"); path_keys(t, tgt_pts)
    c = shot_cam(name, (0, 0, 0), t, lens, fstop, focus=t, clip=clip); path_keys(c, pts)
    return c
# 1 ILGAK: yerdan, keng ob'ektiv, Megan kameraga yugurib kelib sirpanadi
H0, H1 = S["hook"]
c = abs_cam("hook", [(H0, V(0.55, -2.15, 0.1)), (H1, V(0.42, -1.75, 0.12))],
            [(H0, V(0.0, 0.1, 0.95)), (F_IMP - 4, V(-0.15, 0.3, 0.6)), (H1, V(-0.35, 0.6, 0.35))], 15, 4.0)
lens_keys(c, [(H0, 14), (H1, 17)])
# 2 rentgen sinish: bilakka crash zoom
SN0, SN1 = S["snap"]
c = rel_cam("snap", faMid, 30, 5.6, [(SN0, V(0.28, -0.42, 0.32)), (F_SNAP - 1, V(0.22, -0.34, 0.26)), (F_SNAP + 2, V(0.13, -0.2, 0.16)), (SN1, V(0.11, -0.19, 0.14))])
lens_keys(c, [(SN0, 26), (F_SNAP - 1, 30), (F_SNAP + 2, 42), (SN1, 46)]); shake(c, F_SNAP, F_SNAP + 14, 0.02, seed=2)
# 3 og'riq: yuzga yaqin, past burchak, sekin aylanma
PA0, PA1 = S["pain"]
c = rel_cam("pain", faceT, 40, 2.0, [(PA0, V(0.55, -0.22, -0.06)), (PA1, V(0.42, -0.42, 0.02))])
# 4 sho'ng'ish: mikro dunyoga uchib kirish
c = abs_cam("dive", [(D0, MW + V(-4.8, -6.2, 1.4)), (D0 + 22, MW + V(-1.2, -3.0, 0.5)), (D1, MW + V(-0.25, -2.0, 0.22))],
            [(D0, MW + V(-1.6, 0, 0)), (D1, MW + V(0, 0, 0))], 18, 2.8)
lens_keys(c, [(D0, 16), (D0 + 22, 22), (D1, 28)])
# 5 qon quyqasi: aylanma + "qattiq quyqa" da crash zoom
c = abs_cam("blood", [(B0, MW + V(-1.3, -2.0, 1.25)), (F_QUYQA - 1, MW + V(0.25, -2.1, 0.85)), (F_QUYQA + 3, MW + V(0.18, -1.35, 0.55)), (B1, MW + V(0.4, -1.25, 0.5))],
            [(B0, MW + V(0, 0.1, 0)), (B1, MW + V(0, 0.05, 0))], 26, 3.2)
lens_keys(c, [(B0, 24), (F_QUYQA - 1, 28), (F_QUYQA + 3, 40), (B1, 42)]); shake(c, F_QUYQA, F_QUYQA + 14, 0.05, seed=5)
# 6 ko'prik: yondan yonlama siljish
BR0, BR1 = S["bridge"]
c = abs_cam("bridge", [(BR0, MW + V(-1.7, -1.9, -0.95)), (BR1, MW + V(1.5, -1.9, 0.75))],
            [(BR0, MW + V(-0.45, 0, -0.05)), (BR1, MW + V(0.4, 0, 0.0))], 32, 3.5)
shake(c, F_KOPRIK, F_KOPRIK + 10, 0.03, seed=6)
# 7 xona timelapse: push-in
DA0, DA1 = S["days"]
SITF = wpos(faceT, (DA0 + DA1) // 2); CASTW = wpos(faMid, (DA0 + DA1) // 2)
c = abs_cam("days", [(DA0, SITF + V(1.1, -1.9, -0.2)), (DA1, SITF + V(0.65, -1.15, -0.25))],
            [(DA0, (SITF + CASTW) / 2), (DA1, (SITF + CASTW) / 2 + V(0, 0, 0.02))], 24, 2.8)
# 8 tog'ay: aylanma
c = abs_cam("cart", [(C0, MW + V(1.15, -1.7, 1.3)), (C1, MW + V(-1.0, -2.0, 0.55))], [(C0, MW + V(0, 0.1, 0.1)), (C1, MW + V(0, 0.05, 0))], 28, 3.2)
# 9 haftalar: past burchak, yonlama
WE0, WE1 = S["weeks"]
WF = wpos(faceT, (WE0 + WE1) // 2); WC = wpos(faMid, (WE0 + WE1) // 2)
c = abs_cam("weeks", [(WE0, WC + V(-1.15, -0.45, -0.25)), (WE1, WC + V(-0.95, -0.62, -0.18))], [(WE0, (WF + WC) / 2), (WE1, (WF + WC) / 2)], 20, 2.4)
# 10 kalsiy: tomir bo'ylab
c = abs_cam("calc", [(CA0, MW + V(-2.3, -1.3, 1.4)), (CA1, MW + V(-0.5, -1.7, 0.95))],
            [(CA0, MW + V(-1.3, 0.2, 0.55)), (CA1, MW + V(0, 0.1, 0.1))], 26, 3.2)
# 11 qattiqlashish: crash zoom
c = abs_cam("harden", [(HA0, MW + V(0.95, -2.2, -1.0)), (F_QATTIQ - 1, MW + V(0.65, -1.9, -0.8)), (F_QATTIQ + 3, MW + V(0.38, -1.25, -0.5)), (HA1, MW + V(0.18, -1.2, -0.42))],
            [(HA0, MW + V(0, 0.1, 0)), (HA1, MW + V(0, 0.1, 0.05))], 28, 3.2)
lens_keys(c, [(HA0, 26), (F_QATTIQ - 1, 30), (F_QATTIQ + 3, 44), (HA1, 46)]); shake(c, F_QATTIQ, F_QATTIQ + 14, 0.05, seed=11)
# 12 "Eng qizig'i": past burchak, keng ob'ektiv, gantel
EN0, EN1 = S["eng"]
STC = wpos(faMid, EN1)
c = abs_cam("eng", [(EN0, ST + V(0.75, -1.75, 0.22)), (EN1, ST + V(0.45, -1.3, 0.3))], [(EN0, ST + V(0.05, 0, 1.05)), (EN1, STC + V(0, 0, 0.05))], 17, 3.5)
# 13 rentgen: bitgan suyak, aylanma
XH0, XH1 = S["xheal"]
c = rel_cam("xheal", faMid, 34, 5.6, [(XH0, V(0.42, -0.45, 0.12)), (XH1, V(-0.12, -0.55, 0.2))])
# 14 mustahkamroq: yaqindan orqaga tortilish
ST0, ST1 = S["strong"]
c = abs_cam("strong", [(ST0, MW + V(0.35, -1.2, 0.65)), (F_MUST, MW + V(0.45, -1.8, 0.95)), (ST1, MW + V(1.1, -4.3, 2.1))],
            [(ST0, MW + V(0, 0.1, 0.1)), (ST1, MW + V(0, 0.1, 0))], 36, 3.5)
lens_keys(c, [(ST0, 40), (F_MUST, 34), (ST1, 24)]); shake(c, F_MUST, F_MUST + 10, 0.03, seed=14)
# 15 logo
c = abs_cam("logo", [(LO0, LG + V(0.0, -4.1, 0.75)), (LO1, LG + V(0.0, -3.35, 0.68))], [(LO0, LG + V(0, 0, 0.62)), (LO1, LG + V(0, 0, 0.6))], 30, 5.6)
for n, cam in CAMS.items():
    for fc in fcurves(cam):
        for k in fc.keyframe_points:
            if k.interpolation == "BEZIER": k.interpolation = "LINEAR"
    for fc in fcurves(cam.data):
        for k in fc.keyframe_points: k.interpolation = "LINEAR"
for f, n in SHOTS:
    sc.timeline_markers.new(n, frame=f).camera = CAMS[n]
sc.camera = CAMS["hook"]

# ======================================================================
# 8) YORUG'LIK VA FON
# ======================================================================
w = bpy.data.worlds.new("world"); sc.world = w; w.use_nodes = True
N = w.node_tree.nodes; L = w.node_tree.links
out = N["World Output"]; N.remove(N["Background"])
env = N.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(PH + "kloofendal_48d_partly_cloudy_puresky.hdr")
mp = N.new("ShaderNodeMapping"); tc = N.new("ShaderNodeTexCoord"); mp.inputs["Rotation"].default_value = (0, 0, R(120))
L.new(tc.outputs["Generated"], mp.inputs[0]); L.new(mp.outputs[0], env.inputs[0])
bg_env = N.new("ShaderNodeBackground"); L.new(env.outputs[0], bg_env.inputs[0])
bg_col = N.new("ShaderNodeBackground")
a1 = N.new("ShaderNodeAddShader"); L.new(bg_env.outputs[0], a1.inputs[0]); L.new(bg_col.outputs[0], a1.inputs[1]); L.new(a1.outputs[0], out.inputs["Surface"])
WORLD = {"park": (1.0, (0, 0, 0), 0.0), "room": (0.5, (0.02, 0.018, 0.015), 1.0), "xr": (0.0, (0.004, 0.01, 0.028), 1.0),
         "mic": (0.0, (0.02, 0.002, 0.002), 1.0), "logo": (0.0, (0, 0, 0), 0.0)}
def world_of(n):
    return "park" if n in PARKN else "room" if n in ROOMN else "xr" if n in XRN else "mic" if n in MICN else "logo"
for f, n in SHOTS:
    es, col, cs = WORLD[world_of(n)]
    bg_env.inputs[1].default_value = es; bg_env.inputs[1].keyframe_insert("default_value", frame=f)
    bg_col.inputs[0].default_value = (*col, 1); bg_col.inputs[0].keyframe_insert("default_value", frame=f)
    bg_col.inputs[1].default_value = cs; bg_col.inputs[1].keyframe_insert("default_value", frame=f)
interp(w.node_tree, "CONSTANT")
# park: quyosh
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sc.collection.objects.link(sun)
sun.data.angle = R(1.5); sun.data.color = (1.0, 0.93, 0.82)
sun.rotation_euler = (R(50), 0, R(-35)); sun.keyframe_insert("rotation_euler", frame=1)
for f, e in lights_for(PARK, 4.0): sun.data.energy = e; sun.data.keyframe_insert("energy", frame=f)
# xona: deraza orqali timelapse quyosh (soyalar suriladi), "haftalar"da kun/tun
sun2 = bpy.data.objects.new("sun_room", bpy.data.lights.new("sun_room", "SUN")); sc.collection.objects.link(sun2)
sun2.data.angle = R(1.0); sun2.data.color = (1.0, 0.86, 0.68)
def sun2_key(f, el, az, e):
    sun2.rotation_euler = (R(90 - el), 0, R(az)); sun2.keyframe_insert("rotation_euler", frame=f)
    sun2.data.energy = e; sun2.data.keyframe_insert("energy", frame=f)
sun2_key(1, 30, -60, 0.0); sun2_key(DA0 - 1, 30, -60, 0.0)
sun2_key(DA0, 22, -125, 5.0); sun2_key(DA1, 40, -50, 5.0); sun2_key(DA1 + 1, 40, -50, 0.0)
sun2_key(WE0 - 1, 40, -50, 0.0); sun2_key(WE0, 18, -130, 5.0); sun2_key(WE0 + 9, 45, -90, 6.0); sun2_key(WE0 + 16, 10, -40, 1.0)
sun2_key(WE0 + 19, 8, -135, 1.0); sun2_key(WE1, 35, -100, 5.0); sun2_key(WE1 + 1, 35, -100, 0.0)
sun2_key(EN0 - 1, 35, -100, 0.0); sun2_key(EN0, 35, -95, 4.5); sun2_key(EN1, 36, -92, 4.5); sun2_key(EN1 + 1, 36, -92, 0.0)
for fc in fcurves(sun2.data):
    for k in fc.keyframe_points: k.interpolation = "LINEAR"
for fc in fcurves(sun2):
    for k in fc.keyframe_points: k.interpolation = "LINEAR"
for f, n in SHOTS:            # boshqa kadrlarga quyosh tushmasin (keskin o'chirish)
    if n not in ROOMN:
        sun2.data.energy = 0.0; sun2.data.keyframe_insert("energy", frame=f)
        fc = [x for x in fcurves(sun2.data) if x.data_path == "energy"][0]
        for k in fc.keyframe_points:
            if int(k.co[0]) == f: k.interpolation = "CONSTANT"
RT = empty("roomT", tuple(SOFA + V(0, -0.4, 0.9)))
area("room_fill", tuple(RM + V(1.5, -2.2, 2.3)), 2.0, (1.0, 0.92, 0.85), lights_for(ROOMR, 70.0), target=RT)
area("room_win", tuple(RM + V(X0 - 0.3, (WY0 + WY1) / 2, 1.5)), 1.4, (0.75, 0.85, 1.0), lights_for(ROOMR, 60.0), target=RT)
area("room_rim", tuple(RM + V(-1.2, 1.4, 2.4)), 1.0, (1.0, 0.85, 0.7), lights_for(ROOMR, 35.0), target=RT)
# park: yuzga yumshoq to'ldiruvchi
FT = empty("faceKeyT"); cl_ = FT.constraints.new("COPY_LOCATION"); cl_.target = faceT
area("park_fill", (1.6, -1.6, 1.2), 1.5, (1.0, 0.95, 0.9), lights_for(rng("pain"), 60.0), target=FT)
# mikro dunyo
MT = empty("micT", tuple(MW + V(0, 0.1, 0)))
area("M_key", tuple(MW + V(-1.2, -2.8, 2.2)), 2.5, (1.0, 0.9, 0.85), lights_for(MIC, 120.0), target=MT)
area("M_fill", tuple(MW + V(2.2, -2.0, -1.0)), 2.0, (0.9, 0.5, 0.45), lights_for(MIC, 90.0), target=MT)
area("M_rim", tuple(MW + V(0.3, 1.5, 3.0)), 2.0, (1.0, 0.6, 0.5), lights_for(MIC, 100.0), target=MT)
point("M_glow", tuple(MW + V(0, -0.5, 0)), 0.2, (1.0, 0.7, 0.3), [(1, 0), (F_MUST - 4, 0), (F_MUST + 1, 60), (ST1, 25), (ST1 + 1, 0)], const=False)
# rentgen: yengil to'ldiruvchi (emissiya asosiy)
XT = empty("xrT"); clx = XT.constraints.new("COPY_LOCATION"); clx.target = faMid
area("X_key", (1.2, -1.2, 2.0), 1.0, (0.8, 0.9, 1.0), lights_for(XR, 10.0), target=XT)
# logo: qizil kontur chiroqlar
LT = empty("logoT", tuple(LG + V(0, 0, 0.6)))
area("L_red1", tuple(LG + V(-2.2, 0.6, 0.4)), 1.0, (1.0, 0.08, 0.04), lights_for(LOGOR, 120.0), target=LT)
area("L_red2", tuple(LG + V(2.2, 0.6, 0.4)), 1.0, (1.0, 0.08, 0.04), lights_for(LOGOR, 120.0), target=LT)

# ======================================================================
# 9) RENDER
# ======================================================================
r = sc.render
r.engine = "CYCLES"; sc.cycles.device = "CPU"
sc.cycles.samples = int(os.environ.get("SAMPLES", 8)); sc.cycles.use_adaptive_sampling = True
sc.cycles.use_denoising = True; sc.cycles.max_bounces = 6; sc.cycles.transparent_max_bounces = 24; sc.cycles.transmission_bounces = 6
sc.cycles.volume_bounces = 0
sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
r.use_motion_blur = True; r.motion_blur_shutter = 0.5; r.motion_blur_position = "START"
r.resolution_x, r.resolution_y = 1080, 1920; r.resolution_percentage = int(os.environ.get("PCT", 40))
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Punchy"; sc.view_settings.exposure = float(os.environ.get("EXPO", 0.0))
r.image_settings.file_format = "PNG"; r.filepath = OUT
r.use_persistent_data = False
r.use_overwrite = False; r.use_placeholder = True

if os.environ.get("PROBE"): exec(open(os.environ["PROBE"]).read())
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
