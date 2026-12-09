# Og'iz ochib uxlash -> tishlar — Zack D. Films uslubida 30 s video (720 kadr, 24 fps, 9:16).
# Asos: zack_test/scene3.py + mixchar.py; yotoqxona va yordamchilar falaj/falaj.py dan, og'iz qismlari muzlash/muzlash.py
# (build_mouth) dan moslashtirilgan; procedural yordamchilar: zack_test/burish/parts.py
# Assetlar: zack_test/tools/get_tishlar.sh
# Render: OUT=/tmp/claude-0/frames/ SAMPLES=8 PCT=40 /tmp/claude-0/bvenv/bin/python -I zack_test/tishlar/tishlar.py --render
# Sinov: FRAMES=30,130,200,420,560 PCT=35 OUT=/tmp/claude-0/test/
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
END = 720
sc.frame_start, sc.frame_end = 1, END

# ---------------- kadrlar (ovoz so'zlariga bog'langan, STORYBOARD.md) ----------------
SHOTS = [(1, "hook"), (44, "mouth"), (85, "xteeth"), (160, "saliva"), (234, "enamel"), (281, "open"), (318, "dry"),
         (401, "bact"), (473, "acid"), (540, "morning"), (610, "decay"), (676, "gums")]
S = {}
for i, (f, n) in enumerate(SHOTS):
    S[n] = (f, (SHOTS[i + 1][0] - 1) if i + 1 < len(SHOTS) else END)
def rng(*names): return [S[n] for n in names]
ROOM = rng("hook", "mouth", "open", "morning")
NIGHT = rng("hook", "mouth", "open")
XR = rng("xteeth")
MOUTHW = rng("saliva", "dry", "decay", "gums")          # makro og'iz (x10)
TOOTHW = rng("enamel", "bact", "acid")                  # makro tish / mikro dunyo
F_ZARAR = 134          # "zarar"
F_KESKIN = 451         # "keskin oshib"
F_YEMIR = 484          # "yemiruvchi"
F_HID = 591            # "hid keladi"
F_CHIRIB = 666         # "chirib"
F_YALL = 688           # "yallig'lanishiga"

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

def mat(name, col, rough=0.5, metal=0.0, emit=0.0, alpha=1.0, coat=0.0, trans=0.0, sss=0.0, emit_col=None, sss_scale=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal; b.inputs["Alpha"].default_value = alpha
    b.inputs["Coat Weight"].default_value = coat; b.inputs["Transmission Weight"].default_value = trans
    b.inputs["Subsurface Weight"].default_value = sss
    if sss_scale: b.inputs["Subsurface Scale"].default_value = sss_scale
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
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=[R(a) for a in rot]); o = bpy.context.object
    o.name = name; o.scale = [s / 2 for s in size]; bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(m)
    if bevel:
        bv = o.modifiers.new("bv", "BEVEL"); bv.width = bevel; bv.segments = 3
        for p in o.data.polygons: p.use_smooth = True
    if parent: o.parent = parent
    return o

def cyl(name, r, depth, loc, m, rot=(0, 0, 0), parent=None, verts=32):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=[R(a) for a in rot])
    o = bpy.context.object; o.name = name; o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = True
    if parent: o.parent = parent
    return o

def sphere(name, r, loc, m, scale=(1, 1, 1), sub=3, parent=None):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r, location=loc)
    o = bpy.context.object; o.name = name; o.scale = scale; o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = True
    if parent: o.parent = parent
    return o

def plane(name, size, loc, m, rot=(0, 0, 0), parent=None):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=[R(a) for a in rot]); o = bpy.context.object
    o.name = name; o.scale = (size[0], size[1], 1); bpy.ops.object.transform_apply(scale=True); o.data.materials.append(m)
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

def noisy(o, strength=0.05, scale=0.5, sub=0, seed=0):
    t = bpy.data.textures.new(o.name + "_n", "CLOUDS"); t.noise_scale = scale
    if sub:
        s = o.modifiers.new("s", "SUBSURF"); s.levels = sub; s.render_levels = sub; s.show_viewport = False
    d = o.modifiers.new("d", "DISPLACE"); d.texture = t; d.strength = strength; d.texture_coords = "LOCAL"
    d.show_viewport = False
    return o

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
    sc.frame_set(f0); base = {f: None for f in range(f0, f1 + 1)}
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

def orbit(cam, f0, f1, center, r0, r1, a0, a1, z0, z1, step=2):
    for f in list(range(f0, f1 + 1, step)) + [f1]:
        t = (f - f0) / max(1, f1 - f0); t = t * t * (3 - 2 * t) * 0.5 + t * 0.5
        a = R(a0 + (a1 - a0) * t); rr = r0 + (r1 - r0) * t
        key(cam, f, loc=tuple(Vector(center) + Vector((rr * math.sin(a), -rr * math.cos(a), z0 + (z1 - z0) * t))))

def area(name, loc, size, col, keys, target=None, shape=None, cam_vis=False):
    l = bpy.data.objects.new(name, bpy.data.lights.new(name, "AREA")); sc.collection.objects.link(l)
    l.data.size = size; l.data.color = col; l.location = loc
    if shape: l.data.shape = "RECTANGLE"; l.data.size, l.data.size_y = shape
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

def ease(t): return t * t * (3 - 2 * t)

def child_of_bone(name, arm, bone, loc=(0, 0, 0)):
    e = empty(name)
    c = e.constraints.new("CHILD_OF"); c.target = arm; c.subtarget = "mixamorig:" + bone
    c.use_scale_x = c.use_scale_y = c.use_scale_z = False; c.inverse_matrix = Matrix.Identity(4)
    if any(loc): return empty(name + "_o", loc, e)
    return e

def value_node(m, name, v):
    n = m.node_tree.nodes.new("ShaderNodeValue"); n.name = name; n.outputs[0].default_value = v; return n.outputs[0]
val_key = P.mat_value

# ======================================================================
# 1) YOTOQXONA (dunyo markazi)
# ======================================================================
room_objs = []
def R_(o): room_objs.append(o); return o
floor_m = pbr("floor", "laminate_floor_02", 0.5)
wall_m = pbr("wall", "painted_plaster_wall", 0.6, tint=(0.62, 0.72, 0.82))
X0, X1, Y0, Y1, HZ_ = -2.4, 2.0, -1.75, 1.6, 2.6
R_(plane("floor", (X1 - X0, Y1 - Y0), ((X0 + X1) / 2, (Y0 + Y1) / 2, 0), floor_m))
R_(box("ceil", (X1 - X0, Y1 - Y0, 0.05), ((X0 + X1) / 2, (Y0 + Y1) / 2, HZ_ + 0.025), mat("ceil_m", (0.85, 0.85, 0.85), 0.8)))
R_(box("wall_L", (0.1, Y1 - Y0, HZ_), (X0 - 0.05, (Y0 + Y1) / 2, HZ_ / 2), wall_m))
R_(box("wall_R", (0.1, Y1 - Y0, HZ_), (X1 + 0.05, (Y0 + Y1) / 2, HZ_ / 2), wall_m))
R_(box("wall_F", (X1 - X0, 0.1, HZ_), ((X0 + X1) / 2, Y1 + 0.05, HZ_ / 2), wall_m))
# orqa devor: deraza teshigi bilan (x 0..1.2, z 1.0..2.1)
WX0, WX1, WZ0, WZ1 = 0.0, 1.2, 1.0, 2.1
R_(box("wall_B1", (WX0 - X0, 0.1, HZ_), ((X0 + WX0) / 2, Y0 - 0.05, HZ_ / 2), wall_m))
R_(box("wall_B2", (X1 - WX1, 0.1, HZ_), ((WX1 + X1) / 2, Y0 - 0.05, HZ_ / 2), wall_m))
R_(box("wall_B3", (WX1 - WX0, 0.1, WZ0), ((WX0 + WX1) / 2, Y0 - 0.05, WZ0 / 2), wall_m))
R_(box("wall_B4", (WX1 - WX0, 0.1, HZ_ - WZ1), ((WX0 + WX1) / 2, Y0 - 0.05, (WZ1 + HZ_) / 2), wall_m))
frame_m = mat("win_frame", (0.92, 0.92, 0.9), 0.4)
WC = Vector(((WX0 + WX1) / 2, Y0 - 0.05, (WZ0 + WZ1) / 2))
for nm, sz, off in (("wf_t", (1.24, 0.12, 0.05), (0, 0, 0.55)), ("wf_b", (1.24, 0.16, 0.06), (0, 0.03, -0.55)),
                    ("wf_l", (0.05, 0.12, 1.1), (-0.6, 0, 0)), ("wf_r", (0.05, 0.12, 1.1), (0.6, 0, 0)),
                    ("wf_m", (0.04, 0.08, 1.1), (0, 0, 0)), ("wf_h", (1.2, 0.08, 0.04), (0, 0, 0.12))):
    R_(box(nm, sz, tuple(WC + Vector(off)), frame_m))
# derazadan tashqari osmon (time-lapse: kun/tun)
sky_m = bpy.data.materials.new("sky"); sky_m.use_nodes = True
N = sky_m.node_tree.nodes; L = sky_m.node_tree.links; N.remove(N["Principled BSDF"])
dayv = value_node(sky_m, "day", 0.0)
tcs = N.new("ShaderNodeTexCoord"); grad = N.new("ShaderNodeSeparateXYZ"); L.new(tcs.outputs["Generated"], grad.inputs[0])
cn = N.new("ShaderNodeMix"); cn.data_type = "RGBA"; cn.inputs[6].default_value = (0.008, 0.015, 0.05, 1); cn.inputs[7].default_value = (0.45, 0.68, 1.0, 1)
L.new(dayv, cn.inputs["Factor"])
hor = N.new("ShaderNodeMix"); hor.data_type = "RGBA"; hor.inputs[7].default_value = (0.03, 0.05, 0.14, 1)
L.new(P.math_n(N, L, "MULTIPLY", P.math_n(N, L, "SUBTRACT", 1.0, grad.outputs["Y"], clamp=True), 0.5), hor.inputs["Factor"])
L.new(cn.outputs[2], hor.inputs[6])
em = N.new("ShaderNodeEmission"); L.new(hor.outputs[2], em.inputs["Color"])
L.new(P.math_n(N, L, "ADD", P.math_n(N, L, "MULTIPLY", dayv, 5.0), 0.6), em.inputs["Strength"])
L.new(em.outputs[0], N["Material Output"].inputs["Surface"])
R_(plane("sky", (6, 4), (0.6, Y0 - 1.2, 1.6), sky_m, rot=(90, 0, 0)))
# oy/yulduzlar (tunda): kichik yorug' nuqtalar
star_m = mat("star", (1, 1, 1), emit=6.0)
for i in range(30):
    R_(sphere(f"star{i}", random.uniform(0.004, 0.009), (random.uniform(-1.4, 2.6), Y0 - 1.15, random.uniform(1.0, 3.4)), star_m, sub=1))
moon = R_(sphere("moon", 0.11, (1.05, Y0 - 1.1, 2.55), mat("moon_m", (0.9, 0.93, 1.0), emit=8.0), sub=3))

# --- stol, stul, noutbuk ---
DESK = Vector((0.6, -1.3, 0))
DESK_TOP = 0.715
desk = R_(import_gltf(PH + "WoodenTable_01/WoodenTable_01.gltf", tuple(DESK), 0, (1.0, 1.1, 1.3)))
chair = R_(import_gltf(PH + "modern_arm_chair_01/modern_arm_chair_01.gltf", (0.6, -0.5, 0), 0, 1.0))
lamp = R_(import_gltf(PH + "desk_lamp_arm_01/desk_lamp_arm_01.gltf", (1.25, -1.45, DESK_TOP), 200, 1.0))
plant = R_(import_gltf(PH + "potted_plant_01/potted_plant_01.gltf", (1.65, -1.35, 0), 30, 0.9))
shelf = R_(import_gltf(PH + "Shelf_01/Shelf_01.gltf", (X1 - 0.02, 0.55, 0), -90, 1.0))
books = R_(import_gltf(PH + "book_encyclopedia_set_01/book_encyclopedia_set_01.gltf", (X1 - 0.15, 0.82, 1.03), -90, 1.0))
pic = R_(import_gltf(PH + "fancy_picture_frame_01/fancy_picture_frame_01.gltf", (X0 + 0.03, 0.35, 1.45), 90, 1.0))
lap_m = mat("lap_alu", (0.55, 0.56, 0.6), 0.3, metal=0.9)
key_m = mat("lap_keys", (0.03, 0.03, 0.035), 0.6)

# --- karavot ---
BEDC = Vector((-1.6, 0.2, 0))
MT = 0.55                                          # matras usti
wood_m = mat("bed_wood", (0.33, 0.2, 0.12), 0.45, coat=0.2)
sheet_m = mat("sheet", (0.88, 0.9, 0.95), 0.75, sss=0.05)
duvet_m = bpy.data.materials.new("duvet"); duvet_m.use_nodes = True
N = duvet_m.node_tree.nodes; L = duvet_m.node_tree.links; b = N["Principled BSDF"]
tcd = N.new("ShaderNodeTexCoord"); wv = N.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = 6.0
L.new(tcd.outputs["Object"], wv.inputs["Vector"])
dmx = N.new("ShaderNodeMix"); dmx.data_type = "RGBA"; dmx.inputs[6].default_value = (0.12, 0.2, 0.45, 1); dmx.inputs[7].default_value = (0.2, 0.32, 0.6, 1)
L.new(P.math_n(N, L, "GREATER_THAN", wv.outputs["Fac"], 0.5), dmx.inputs["Factor"]); L.new(dmx.outputs[2], b.inputs["Base Color"])
b.inputs["Roughness"].default_value = 0.85; b.inputs["Sheen Weight"].default_value = 0.6
R_(box("bed_frame", (1.5, 2.1, 0.22), tuple(BEDC + Vector((0, 0, 0.22))), wood_m, bevel=0.02))
R_(box("bed_head", (1.55, 0.08, 1.05), tuple(BEDC + Vector((0, 1.09, 0.525))), wood_m, bevel=0.02))
R_(box("mattress", (1.42, 2.0, 0.22), tuple(BEDC + Vector((0, 0.0, MT - 0.11))), sheet_m, bevel=0.06))
for sx in (-0.33, 0.33):
    pl = R_(box(f"pillow{sx}", (0.6, 0.38, 0.12), tuple(BEDC + Vector((sx, 0.86, MT + 0.02))), sheet_m, bevel=0.06))
    noisy(pl, 0.02, 0.2)
MEG_BED = BEDC + Vector((0.05, 0.25, MT - 0.95))
duv = R_(box("duvet", (1.56, 1.22, 0.3), tuple(BEDC + Vector((0, -0.43, MT + 0.15))), duvet_m, bevel=0.08))   # bel/ko'krakgacha: qo'llar ustida
import bmesh
_bm = bmesh.new(); _bm.from_mesh(duv.data)
bmesh.ops.subdivide_edges(_bm, edges=_bm.edges[:], cuts=10, use_grid_fill=True); _bm.to_mesh(duv.data); _bm.free()
for v in duv.data.vertices:                         # chetlari pastga osiladi (8 burchakli kubni emas, bo'laklanganini egamiz)
    if abs(v.co.x) > 0.7: v.co.z -= 0.16
    if v.co.y < -0.5: v.co.z -= 0.08
    if v.co.y > 0.5: v.co.z -= 0.05
sub = duv.modifiers.new("s", "SUBSURF"); sub.levels = 1; sub.render_levels = 2; sub.show_viewport = False
noisy(duv, 0.06, 0.25)
NS = BEDC + Vector((1.05, 0.85, 0))
R_(box("nightstand", (0.45, 0.4, 0.5), tuple(NS + Vector((0, 0, 0.25))), wood_m, bevel=0.01))
clock = R_(import_gltf(PH + "alarm_clock_01/alarm_clock_01.gltf", tuple(NS + Vector((0.0, 0.0, 0.5))), -35, 1.3))
point("clock_glow", tuple(NS + Vector((0.0, -0.15, 0.62))), 0.05, (1.0, 0.8, 0.5), lights_for(ROOM, 0.6))
rug = R_(plane("rug", (1.4, 1.0), (-0.3, -0.3, 0.004), mat("rug", (0.45, 0.14, 0.12), 0.95)))
noisy(rug, 0.004, 0.05)

# ======================================================================
for o in (duv,): pass
R_(box("wall_door", (0.9, 0.04, 2.05), (-0.6, Y1 - 0.01, 1.025), mat("door", (0.5, 0.36, 0.25), 0.5, coat=0.2), bevel=0.01))

# ======================================================================
# 2) MEGAN: kechasi yonboshlab uxlaydi (og'zi ochiq), ertalab yo'taladi
# ======================================================================
sys.path.insert(0, os.path.join(ZT, "qovoq"))
import twitch as TW
mroot, meg, mmeshes = mc.load_character("meg", "Megan.fbx"); sc.render.fps = 24
def soften(meshes):
    for o in meshes:
        for m in o.data.materials:
            if not m or not m.use_nodes: continue
            for n in m.node_tree.nodes:
                if n.type == "BSDF_PRINCIPLED":
                    for l in list(n.inputs["Specular IOR Level"].links): m.node_tree.links.remove(l)
                    n.inputs["Specular IOR Level"].default_value = 0.35
                    if "hair" not in m.name.lower():
                        for l in list(n.inputs["Roughness"].links): m.node_tree.links.remove(l)
                        n.inputs["Roughness"].default_value = 0.45
                    n.inputs["Coat Weight"].default_value = 0.0
soften(mmeshes)
body = next(o for o in mmeshes if o.name.endswith("Body"))
bpy.context.view_layer.update()
Wb = body.matrix_world.copy(); Wbi = Wb.inverted()
# --- og'iz ochilishi: dam holatida pastki jag' sohasini lab chizig'i ostidan aylantiruvchi shape key ---
LIPZ = 1.5584                                        # lablar tutashgan chiziq (dunyo, dam holati)
JAW_PIV = Vector((0.0, -0.045, 1.592))
JAW_DEG = float(os.environ.get("JAW", 10.0))
def sstep(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
bm = bmesh.new(); bm.from_mesh(body.data); bm.verts.ensure_lookup_table()
wpos = [Wb @ v.co for v in bm.verts]
weights = []
# lablar oralig'idagi quti: pastki labni topologiya bo'yicha (iyakdan to'ldirib) ajratamiz — yuqori va pastki lab faqat burchaklarda tutashadi
def _inbox(p): return abs(p.x) < 0.021 and abs(p.z - LIPZ) < 0.012 and p.y < -0.128
box_ids = {v.index for v in bm.verts if _inbox(wpos[v.index])}
seed = min(box_ids, key=lambda i: wpos[i].z)
lower = {seed}; stack = [seed]
while stack:
    vv = bm.verts[stack.pop()]
    for e in vv.link_edges:
        j = e.other_vert(vv).index
        if j in box_ids and j not in lower: lower.add(j); stack.append(j)
print("JAW box", len(box_ids), "lower", len(lower))
for v in bm.verts:
    p = wpos[v.index]
    if v.index in box_ids:
        t = 1.0 if v.index in lower else 0.0
    elif abs(p.x) < 0.024 and -0.152 < p.y < -0.08 and 1.53 < p.z < 1.585:      # og'iz ichki xaltasi: qattiq bo'linish
        t = 1.0 if p.z < LIPZ - 0.0005 else 0.0
    else:
        t = 1.0 - sstep(LIPZ - 0.012, LIPZ + 0.004, p.z)
    fy = sstep(-0.02, -0.07, p.y)
    fz = sstep(1.455, 1.495, p.z)
    fx = 1.0 - sstep(0.06, 0.085, abs(p.x))
    weights.append(t * fy * fz * fx)
# lab burchaklarida (|x| > 0.016) og'irliklarni qo'shnilar bilan silliqla: tikanlar (cho'zilgan uchburchaklar) chiqmasin
corner = [v.index for v in bm.verts if abs(wpos[v.index].x) > 0.012 and abs(wpos[v.index].x) < 0.055
          and abs(wpos[v.index].z - LIPZ) < 0.02 and wpos[v.index].y < -0.08]
nbr = {i: [e.other_vert(bm.verts[i]).index for e in bm.verts[i].link_edges] for i in corner}
for _ in range(int(os.environ.get("JSM", 40))):
    nw = {i: 0.4 * weights[i] + 0.6 * sum(weights[j] for j in nbr[i]) / max(1, len(nbr[i])) for i in corner}
    for i, x in nw.items(): weights[i] = x
bm.free()
# og'iz ichki yuzalari (lab old yuzasidan orqada, oldinga qaramagan) -> to'q qizil
inner_m = mat("mouth_inner", (0.08, 0.012, 0.012), 0.6)
body.data.materials.append(inner_m); _ii = len(body.data.materials) - 1
for pg in body.data.polygons:
    c = Wb @ pg.center; nrm = (Wb.to_3x3() @ pg.normal).normalized()
    if abs(c.x) < 0.026 and abs(c.z - LIPZ) < 0.012 and -0.150 < c.y < -0.09 and nrm.y > -0.6:
        pg.material_index = _ii
body.shape_key_add(name="Basis", from_mix=False)
kb = body.shape_key_add(name="jaw", from_mix=False); kb.value = 0.0
for i, w in enumerate(weights):
    if w <= 0: continue
    q = Matrix.Rotation(R(JAW_DEG) * w, 4, "X")
    kb.data[i].co = Wbi @ (JAW_PIV + (q @ (wpos[i] - JAW_PIV).to_4d()).to_3d())
JAWKEY = kb
def jaw_key(f, v): JAWKEY.value = v; JAWKEY.keyframe_insert("value", frame=f)
# --- yopiq ko'zlar: ko'z soqqasi orollarining teri rangli 1.14x nusxasi (yelim.py usuli) ---
_seen, _n = TW._islands(body.data)
_cnt = {}
for i in _seen: _cnt[i] = _cnt.get(i, 0) + 1
_big = max(_cnt, key=_cnt.get)
EYES = []
for sx in (1, -1):
    ec = Vector((sx * 0.0324, -0.1185, 1.6211)); near = {}
    for i, v in enumerate(body.data.vertices):
        if _seen[i] != _big and ((Wb @ v.co) - Vector((sx * 0.033, -0.133, 1.624))).length < 0.03: near[_seen[i]] = near.get(_seen[i], 0) + 1
    EYES.append((ec, max(near, key=near.get)))
lidcap = body.copy(); lidcap.data = body.data.copy(); lidcap.name = "meg_lidcap"; sc.collection.objects.link(lidcap)
lidcap.shape_key_clear()
bm = bmesh.new(); bm.from_mesh(lidcap.data); bm.verts.ensure_lookup_table()
keep = {isl for _, isl in EYES}
bmesh.ops.delete(bm, geom=[v for v in bm.verts if _seen[v.index] not in keep], context="VERTS")
for v in bm.verts:
    p = Wb @ v.co; ec = EYES[0][0] if p.x > 0 else EYES[1][0]
    v.co = Wbi @ (ec + (p - ec) * 1.14)
bm.to_mesh(lidcap.data); bm.free()
lid_skin = bpy.data.materials.new("lidcap_skin"); lid_skin.use_nodes = True
_b = lid_skin.node_tree.nodes["Principled BSDF"]
_b.inputs["Base Color"].default_value = (0.33, 0.17, 0.13, 1); _b.inputs["Roughness"].default_value = 0.5
_b.inputs["Subsurface Weight"].default_value = 0.1; _b.inputs["Subsurface Scale"].default_value = 0.002
lidcap.data.materials.clear(); lidcap.data.materials.append(lid_skin)
mmeshes_all = mmeshes + [lidcap]

def A_(f, inplace=True):
    a = mc.load_action(f, inplace); sc.render.fps = 24; return a
MEG_BED = BEDC + Vector((0.05, 0.25, MT - 0.95))
mroot.location = MEG_BED
def strip(arm, act, start, repeat=1.0, speed=1.0):
    s = mc.add_strip(arm, act, start, repeat=repeat, speed=speed, blend=0, hold=False)
    s.blend_in = s.blend_out = 0; s.use_auto_blend = False
    return s
def span(act, n): return n / ((act.frame_range[1] - act.frame_range[0]) * 0.8)
SLEEP = A_("Laying_Sleeping.fbx")
MO0, MO1 = S["morning"]
strip(meg, SLEEP, 1, repeat=span(SLEEP, MO0 - 1))
COUGH = A_("Laying_Mild_Cough.fbx")
strip(meg, COUGH, MO0, repeat=span(COUGH, END - MO0 + 3))
# jag': kechasi ochiq (nafas bilan biroz o'ynaydi), ertalab yo'tal bilan ochiladi
jaw_key(1, 1.0)
for f in range(1, MO0, 36): jaw_key(f, 1.0); jaw_key(f + 18, 0.85)
jaw_key(MO0 - 1, 0.9); jaw_key(MO0, 0.5); jaw_key(F_HID - 10, 0.6); jaw_key(F_HID - 2, 1.0); jaw_key(MO1, 0.8)

headE = child_of_bone("meg_head", meg, "Head")
faceT = empty("faceT", (0, 0.07, 0.1), headE)              # ko'zlar oldi (Head fazosi: Y tepa, Z old)
mouthT = empty("mouthT", (0, 0.022, 0.15), headE)          # og'iz oldi
def W(arm, b, f):
    sc.frame_set(f); return arm.matrix_world @ arm.pose.bones["mixamorig:" + b].head
REF = 30
BW = {b: W(meg, b, REF).copy() for b in ("Hips", "Spine1", "Spine2", "Neck", "Head", "HeadTop_End", "LeftFoot", "RightFoot")}
sc.frame_set(REF); bpy.context.view_layer.update()
FACE = faceT.matrix_world.translation.copy(); MOUTH = mouthT.matrix_world.translation.copy()
HMAT = headE.matrix_world.copy()
sc.frame_set(MO0 + 20); bpy.context.view_layer.update(); MOUTH2 = mouthT.matrix_world.translation.copy(); HMAT2 = headE.matrix_world.copy()
sc.frame_set(REF)
print("FACE", FACE, "MOUTH", MOUTH, "MOUTH2", MOUTH2, "HEAD", BW["Head"], "HIPS", BW["Hips"])

# ======================================================================
# 3) OG'IZ: tishlar, milklar, til, tanglay (x10 masshtabda yasaladi; boshda 0.1, makroda 1.0)
#    muzlash.py: build_mouth asosida; parametrlar: wet (so'lak), decay (chirish), inflame (milk yallig'lanishi), xr (rentgen)
# ======================================================================
MP = {"wet": 1.0, "decay": 0.0, "inflame": 0.0, "xr": 0.0, "red": 0.0, "glow": 0.0, "plaque": 0.0}
MMATS = []                                   # (material, [param nomlari])
def mkey(name, f, v):
    for m, names in MMATS:
        if name in names: val_key(m, name, f, v)
def _vals(m, names):
    d = {n: value_node(m, n, MP[n]) for n in names}; MMATS.append((m, names)); return d
def _mix(N, L, a, b, fac, rgba=True):
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA" if rgba else "FLOAT"
    ia, ib = (6, 7) if rgba else (2, 3)
    if isinstance(fac, (int, float)): mx.inputs["Factor"].default_value = fac
    else: L.new(fac, mx.inputs["Factor"])
    for i, x in ((ia, a), (ib, b)):
        if isinstance(x, (tuple, list)): mx.inputs[i].default_value = (*x, 1) if rgba else x
        elif isinstance(x, (int, float)): mx.inputs[i].default_value = x
        else: L.new(x, mx.inputs[i])
    return mx.outputs[2] if rgba else mx.outputs[0]
M_ = P.math_n
def _xr_out(m, N, L, bsdf, v, col=(0.75, 0.9, 1.0), strength=2.5):
    """rentgen: Principled <-> shaffof emissiya (Fresnel) aralashmasi; red: qizil chaqnash"""
    out = N["Material Output"]
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.4
    em = N.new("ShaderNodeEmission")
    L.new(_mix(N, L, col, (1.0, 0.05, 0.02), v["red"]), em.inputs["Color"])
    L.new(M_(N, L, "MULTIPLY", M_(N, L, "ADD", M_(N, L, "MULTIPLY", lw.outputs["Facing"], 0.8), 0.35), strength), em.inputs["Strength"])
    tr = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader"); mx.inputs[0].default_value = 0.55
    L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2])
    fin = N.new("ShaderNodeMixShader"); L.new(v["xr"], fin.inputs[0]); L.new(bsdf.outputs[0], fin.inputs[1]); L.new(mx.outputs[0], fin.inputs[2])
    L.new(fin.outputs[0], out.inputs["Surface"])

def tooth_mat(name, scale=1.0):
    """emal: ho'l yaltiroq -> quruq xira; decay: sarg'ayish + qora chuqurchalar; plaque: milk chizig'i yonida sariq qatlam"""
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; b = N["Principled BSDF"]
    v = _vals(m, ["wet", "decay", "xr", "red", "plaque"])
    tc = N.new("ShaderNodeTexCoord"); oi = N.new("ShaderNodeObjectInfo")
    vec = N.new("ShaderNodeVectorMath"); vec.operation = "ADD"; L.new(tc.outputs["Object"], vec.inputs[0])
    L.new(M_(N, L, "MULTIPLY", oi.outputs["Random"], 17.0), vec.inputs[1])          # har tishga o'z naqshi
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 30.0 / scale; nz.inputs["Detail"].default_value = 5
    L.new(vec.outputs[0], nz.inputs[0])
    vo = N.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 38.0 / scale; vo.inputs["Randomness"].default_value = 1.0
    L.new(vec.outputs[0], vo.inputs[0])
    # chuqurcha (kariyes): yuqori chastotali shovqin chegaradan oshgan joylar; decay oshgani sari kengayadi
    nz2 = N.new("ShaderNodeTexNoise"); nz2.inputs["Scale"].default_value = 55.0 / scale; nz2.inputs["Detail"].default_value = 2
    nz2.inputs["Roughness"].default_value = 0.4; L.new(vec.outputs[0], nz2.inputs[0])
    thr = M_(N, L, "SUBTRACT", 0.74, M_(N, L, "MULTIPLY", v["decay"], 0.16))
    mr = N.new("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHSTEP"; L.new(nz2.outputs["Fac"], mr.inputs["Value"])
    L.new(thr, mr.inputs["From Min"]); L.new(M_(N, L, "ADD", thr, 0.05), mr.inputs["From Max"])
    cav = M_(N, L, "MULTIPLY", mr.outputs[0], M_(N, L, "GREATER_THAN", v["decay"], 0.02))
    # sarg'ayish
    stain = M_(N, L, "MULTIPLY", v["decay"], M_(N, L, "ADD", M_(N, L, "MULTIPLY", nz.outputs["Fac"], 0.9), 0.25), clamp=True)
    c1 = _mix(N, L, (0.92, 0.9, 0.83), (0.62, 0.45, 0.2), stain)
    c2 = _mix(N, L, c1, (0.75, 0.68, 0.22), M_(N, L, "MULTIPLY", v["plaque"], M_(N, L, "GREATER_THAN", nz.outputs["Fac"], 0.45)))
    c3 = _mix(N, L, c2, (0.035, 0.022, 0.012), cav)
    L.new(c3, b.inputs["Base Color"])
    b.inputs["Subsurface Weight"].default_value = 0.25; b.inputs["Subsurface Scale"].default_value = 0.003 * scale
    L.new(M_(N, L, "ADD", M_(N, L, "MULTIPLY", M_(N, L, "SUBTRACT", 1.0, v["wet"]), 0.35), M_(N, L, "ADD", 0.12, M_(N, L, "MULTIPLY", cav, 0.5))), b.inputs["Roughness"])
    L.new(M_(N, L, "MULTIPLY", v["wet"], 0.9), b.inputs["Coat Weight"]); b.inputs["Coat Roughness"].default_value = 0.03
    bp = N.new("ShaderNodeBump"); bp.inputs["Distance"].default_value = 0.01 * scale; bp.invert = True
    L.new(M_(N, L, "ADD", cav, M_(N, L, "MULTIPLY", nz.outputs["Fac"], 0.08)), bp.inputs["Height"]); L.new(bp.outputs[0], b.inputs["Normal"])
    _xr_out(m, N, L, b, v)
    return m

def soft_mat(name, col, dry_col, scale=1.0, gum=False):
    """milk/til/lunj/tanglay: ho'l pushti; quruq: oqargan, yoriqli; gum: yallig'lanish (qizil, impuls)"""
    names = ["wet", "xr", "red"] + (["inflame", "glow"] if gum else [])
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; b = N["Principled BSDF"]
    v = _vals(m, names)
    tc = N.new("ShaderNodeTexCoord")
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 12.0 / scale; nz.inputs["Detail"].default_value = 6
    L.new(tc.outputs["Object"], nz.inputs[0])
    vo = N.new("ShaderNodeTexVoronoi"); vo.feature = "DISTANCE_TO_EDGE"; vo.inputs["Scale"].default_value = 18.0 / scale
    L.new(tc.outputs["Object"], vo.inputs[0])
    crack = M_(N, L, "MULTIPLY", M_(N, L, "LESS_THAN", vo.outputs["Distance"], 0.012), M_(N, L, "MULTIPLY", M_(N, L, "SUBTRACT", 1.0, v["wet"]), 0.5))
    base = _mix(N, L, col, tuple(c * 1.12 for c in col), nz.outputs["Fac"])
    c = _mix(N, L, base, dry_col, M_(N, L, "MULTIPLY", M_(N, L, "SUBTRACT", 1.0, v["wet"]), 0.75))
    if gum:
        c = _mix(N, L, c, (0.42, 0.0, 0.01), v["inflame"])
        b.inputs["Emission Color"].default_value = (1.0, 0.05, 0.02, 1)
        L.new(M_(N, L, "MULTIPLY", v["inflame"], v["glow"]), b.inputs["Emission Strength"])
    c = _mix(N, L, c, tuple(x * 0.6 for x in dry_col), M_(N, L, "MULTIPLY", crack, 0.6))
    L.new(c, b.inputs["Base Color"])
    b.inputs["Subsurface Weight"].default_value = 0.5; b.inputs["Subsurface Scale"].default_value = 0.004 * scale
    b.inputs["Subsurface Radius"].default_value = (1.0, 0.3, 0.2)
    L.new(M_(N, L, "ADD", 0.28, M_(N, L, "MULTIPLY", M_(N, L, "SUBTRACT", 1.0, v["wet"]), 0.45)), b.inputs["Roughness"])
    L.new(M_(N, L, "MULTIPLY", v["wet"], 1.0), b.inputs["Coat Weight"]); b.inputs["Coat Roughness"].default_value = 0.04
    bp = N.new("ShaderNodeBump"); bp.inputs["Distance"].default_value = 0.006 * scale
    L.new(M_(N, L, "ADD", M_(N, L, "MULTIPLY", nz.outputs["Fac"], 0.3), M_(N, L, "MULTIPLY", crack, -0.4)), bp.inputs["Height"])
    L.new(bp.outputs[0], b.inputs["Normal"])
    _xr_out(m, N, L, b, v, col=(1.0, 0.5, 0.55), strength=0.6)
    return m

def tooth_mesh(name, kind, w, d, h, res=(32, 16), cusp=0.18):
    """tish toji: superellipsoid; kind: inc (kesuvchi), can (qoziq), pre/mol (do'mboqli). mahalliy: x eni, y qalinlik, z balandlik (0..h)"""
    bpy.ops.mesh.primitive_uv_sphere_add(segments=res[0], ring_count=res[1], radius=1, location=(0, 0, 0))
    o = bpy.context.object; o.name = name
    for vv in o.data.vertices:
        x, y, z = vv.co
        ex = 0.55 if kind in ("pre", "mol") else 0.7
        x = math.copysign(abs(x) ** ex, x); y = math.copysign(abs(y) ** ex, y); z = math.copysign(abs(z) ** 0.45, z)
        t = (z + 1) / 2                                # 0 = bo'yin, 1 = chaynov yuzasi
        neck = 0.72 + 0.28 * math.sin(min(1.0, t * 1.6) * math.pi / 2)
        if kind == "inc":
            y *= 1.0 - 0.6 * t ** 1.5                  # kesuvchi qirra
        if kind == "can":
            r = math.sqrt(x * x + y * y)
            z += 0.35 * max(0.0, 1 - r) * max(0.0, z)
            x *= 1.0 - 0.35 * t ** 2
        if kind in ("pre", "mol") and z > 0.2:
            cusps = [(0.45, 0.45), (-0.45, 0.45), (0.45, -0.45), (-0.45, -0.45)] if kind == "mol" else [(0.0, 0.45), (0.0, -0.45)]
            bump = sum(math.exp(-((x - cx) ** 2 + (y - cy) ** 2) / 0.12) for cx, cy in cusps)
            z += cusp * min(1.0, bump) * (z - 0.2) / 0.8 - cusp / 3
        vv.co = (x * w / 2 * neck, y * d / 2 * neck, (z + 1) / 2 * h)
    o.data.shade_smooth()
    return o

def build_mouth(tag, root, interior, res=(32, 16)):
    """og'iz qismlari root ichida mahalliy koordinatada (x10: tanglay eni 0.6). -Y old, +Z tepa.
    pastki jag' (tishlar, milk, til) root ichidagi 'jaw' bo'sh ob'ektida: jag' ochilishi uchun."""
    parts = {"teeth": [], "lteeth": [], "uteeth": []}
    mats = parts["mats"] = {
        "tooth": tooth_mat(tag + "tooth", 1.0), "gum": soft_mat(tag + "gum", (0.78, 0.3, 0.33), (0.8, 0.62, 0.6), gum=True),
        "tongue": soft_mat(tag + "tongue", (0.8, 0.3, 0.34), (0.85, 0.72, 0.66)),
        "cheek": soft_mat(tag + "cheek", (0.5, 0.12, 0.14), (0.62, 0.45, 0.42)),
        "palate": soft_mat(tag + "palate", (0.75, 0.33, 0.36), (0.85, 0.68, 0.64))}
    PA, PB, PC = 0.30, 0.42, 0.18
    jaw = empty(tag + "jaw", (0, 0.30, 0.02), root)                  # jag' bo'g'imi (orqada, tepada)
    low = empty(tag + "low", (0, -0.30, -0.02), jaw)                 # jag' ichidagi koordinatani root bilan tenglash
    parts["jaw"] = jaw
    # tanglay gumbazi (rugae burmalari bilan)
    SEGU, SEGV = 96, 36
    verts, faces = [], []
    for i in range(SEGV + 1):
        th = (i / SEGV) * (math.pi / 2)
        for j in range(SEGU):
            ph = 2 * math.pi * j / SEGU
            x = PA * 0.86 * math.sin(th) * math.cos(ph); y = PB * 0.86 * math.sin(th) * math.sin(ph); z = PC * math.cos(th) + 0.01
            front = max(0.0, min(1.0, (-y - 0.02) / 0.1)) * max(0.0, 1 - abs(x) / (PA * 0.6))
            z -= 0.009 * max(0.0, math.sin(y * 70 + 2.5 * math.sin(x * 22))) ** 2 * front
            verts.append((x, y, z))
    for i in range(SEGV):
        for j in range(SEGU):
            a = i * SEGU + j; b2 = i * SEGU + (j + 1) % SEGU
            faces.append((a, b2, b2 + SEGU, a + SEGU))
    me = bpy.data.meshes.new(tag + "palate"); me.from_pydata(verts, [], faces); me.update()
    pal = bpy.data.objects.new(tag + "palate", me); sc.collection.objects.link(pal); pal.parent = root
    pal.data.materials.append(mats["palate"]); pal.data.shade_smooth(); parts["palate"] = pal
    if interior:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=1, location=(0, 0, 0))
        ch = bpy.context.object; ch.name = tag + "cheeks"; ch.scale = (0.42, 0.62, 0.42); bpy.ops.object.transform_apply(scale=True)
        bmc = bmesh.new(); bmc.from_mesh(ch.data)
        bmesh.ops.delete(bmc, geom=[v for v in bmc.verts if v.co.y < -0.50], context="VERTS"); bmc.to_mesh(ch.data); bmc.free()
        ch.data.materials.append(mats["cheek"]); ch.data.shade_smooth(); ch.parent = root; ch.location = (0, 0.06, -0.1)
        noisy(ch, 0.012, 0.08)
        parts["cheeks"] = ch
        # og'iz tubi (til ostidagi yumshoq qism) — pastki jag' bilan
        fl = sphere(tag + "floor", 1.0, (0, 0.02, -0.25), mats["cheek"], scale=(0.27, 0.36, 0.06), sub=4, parent=low)
    # tishlar: yoy bo'ylab, uzunlik bo'yicha joylanadi
    def arch(prefix, a, b, zb, up, parent, lower):
        N_ = 400
        pts = [(a * math.cos(R(180 + 180 * k / N_)), b * math.sin(R(180 + 180 * k / N_))) for k in range(N_ + 1)]
        cum = [0.0]
        for p0, p1 in zip(pts, pts[1:]): cum.append(cum[-1] + math.dist(p0, p1))
        mid = cum[N_ // 2]
        kinds = [("inc", 0.085, 0.07, 0.105), ("inc", 0.066, 0.065, 0.095), ("can", 0.074, 0.08, 0.11),
                 ("pre", 0.07, 0.085, 0.085), ("pre", 0.068, 0.085, 0.08), ("mol", 0.1, 0.1, 0.075), ("mol", 0.095, 0.095, 0.07)]
        if lower: kinds[0] = ("inc", 0.058, 0.06, 0.1); kinds[1] = ("inc", 0.062, 0.062, 0.095)
        total = sum(k[1] for k in kinds); kfit = (mid * 0.97) / total
        for side in (-1, 1):
            s = 0.0
            for i, (kind, w, d, h) in enumerate(kinds):
                wv = w * kfit; c = s + wv / 2; s += wv + 0.002
                L_ = mid + side * c
                j = min(range(len(cum)), key=lambda q: abs(cum[q] - L_))
                x, y = pts[j]; x2, y2 = pts[min(N_, j + 1)]; x1, y1 = pts[max(0, j - 1)]
                ang = math.atan2(y2 - y1, x2 - x1)
                t = tooth_mesh(f"{tag}{prefix}{side}_{i}", kind, wv * 0.98, d, h, res)
                if not up:
                    for vv in t.data.vertices: vv.co.z = -vv.co.z
                t.location = (x, y, zb); t.rotation_euler = (0, 0, ang)
                t.data.materials.append(mats["tooth"]); t.parent = parent
                parts["teeth"].append(t); parts["lteeth" if lower else "uteeth"].append(t)
    arch("U", PA * 0.86, PB * 0.86, 0.0, False, root, False)                  # yuqori: pastga qaragan
    arch("L", PA * 0.80, PB * 0.80, -0.17, True, low, True)                    # pastki: tepaga qaragan (yopiq tishlam)
    for nm_, z, a, b_, par in (("ugum", 0.012, PA * 0.86, PB * 0.86, root), ("lgum", -0.18, PA * 0.8, PB * 0.8, low)):
        bpy.ops.mesh.primitive_torus_add(major_radius=1, minor_radius=0.075, major_segments=128, minor_segments=24, location=(0, 0, 0))
        g = bpy.context.object; g.name = tag + nm_
        bmg = bmesh.new(); bmg.from_mesh(g.data)
        bmesh.ops.delete(bmg, geom=[v for v in bmg.verts if v.co.y > 0.55], context="VERTS"); bmg.to_mesh(g.data); bmg.free()
        g.scale = (a, b_, 0.55); g.location = (0, 0, z); g.parent = par
        g.data.materials.append(mats["gum"]); g.data.shade_smooth(); parts[nm_] = g
        noisy(g, 0.006, 0.05)
    # til (pastki yoy ichida)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=1, location=(0, 0, 0))
    tng = bpy.context.object; tng.name = tag + "tongue"; tng.scale = (0.2, 0.33, 0.09); bpy.ops.object.transform_apply(scale=True)
    for vv in tng.data.vertices:
        if vv.co.z > 0: vv.co.z -= 0.012 * math.exp(-(vv.co.x / 0.03) ** 2)
    tng.data.materials.append(mats["tongue"]); tng.data.shade_smooth(); tng.parent = low; tng.location = (0, 0.05, -0.17)
    parts["tongue"] = tng
    return parts

def key_jaw(parts, f, ang):
    parts["jaw"].rotation_euler = (R(ang), 0, 0); parts["jaw"].keyframe_insert("rotation_euler", frame=f)

# --- boshdagi og'iz (haqiqiy o'lcham): lablar ortida ko'rinadi; rentgen kadrda nurlanadi ---
# Head fazosi: X chap, Y tepa, Z old. Yuqori kesuvchi tishlar labdan ~1 sm ichkarida.
mouthH = empty("mouthH", (0, 0.031, 0.112), headE)
mouthH.rotation_euler = (R(-90), 0, 0); mouthH.scale = (0.1, 0.1, 0.1)
MH = build_mouth("H_", mouthH, False, res=(20, 10))
# boshdagi jag' Megan shape key'i bilan bir xil burchakda ochiladi (shape key qiymatiga bog'langan driver)
_jp = Vector((0, 0.056, 0.047))                                   # jag' bo'g'imi, Head fazosi
_inv = (Matrix.Translation(Vector((0, 0.031, 0.112))) @ Euler((R(-90), 0, 0)).to_matrix().to_4x4() @ Matrix.Scale(0.1, 4)).inverted()
MH["jaw"].location = (_inv @ _jp)
MH["jaw"].children[0].location = -(_inv @ _jp)
dr = MH["jaw"].driver_add("rotation_euler", 0).driver
dr.type = "SCRIPTED"; vv_ = dr.variables.new(); vv_.name = "j"
vv_.targets[0].id_type = "KEY"; vv_.targets[0].id = body.data.shape_keys; vv_.targets[0].data_path = 'key_blocks["jaw"].value'
dr.expression = f"{R(JAW_DEG):.5f}*j"

# ======================================================================
# 4) MAKRO OG'IZ (30,0,0) — x10 masshtab
# ======================================================================
M0 = Vector((30, 0, 0))
mouth = empty("mouthM", tuple(M0))
MA = build_mouth("A_", mouth, True, res=(48, 24))
JAW_M = 17.0
key_jaw(MA, 1, JAW_M)
LOW = MA["jaw"].children[0]
lip_m = soft_mat("A_lip", (0.72, 0.3, 0.3), (0.8, 0.6, 0.55))
for nm_, par, z, sy in (("A_ulip", mouth, 0.12, 1.0), ("A_llip", LOW, -0.3, 1.0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=1, minor_radius=0.09, major_segments=96, minor_segments=24, location=(0, 0, 0))
    lp = bpy.context.object; lp.name = nm_
    bml = bmesh.new(); bml.from_mesh(lp.data)
    bmesh.ops.delete(bml, geom=[v for v in bml.verts if v.co.y > -0.25], context="VERTS"); bml.to_mesh(lp.data); bml.free()
    lp.scale = (0.36, 0.5, 0.7); lp.location = (0, 0.02, z); lp.parent = par
    lp.data.materials.append(lip_m); lp.data.shade_smooth(); noisy(lp, 0.01, 0.06)
bpy.context.view_layer.update()
def mw(o, p=(0, 0, 0)): return o.matrix_world @ Vector(p)
# --- so'lak ko'li (pastki jag'da, til atrofida) ---
sal_m = bpy.data.materials.new("saliva"); sal_m.use_nodes = True
N = sal_m.node_tree.nodes; L = sal_m.node_tree.links; b = N["Principled BSDF"]
b.inputs["Base Color"].default_value = (0.8, 0.9, 1.0, 1); b.inputs["Transmission Weight"].default_value = 0.85
b.inputs["IOR"].default_value = 1.34; b.inputs["Roughness"].default_value = 0.03; b.inputs["Coat Weight"].default_value = 1.0
b.inputs["Emission Color"].default_value = (0.5, 0.75, 1.0, 1); b.inputs["Emission Strength"].default_value = 0.05
tcs = N.new("ShaderNodeTexCoord"); mps = N.new("ShaderNodeMapping"); L.new(tcs.outputs["Object"], mps.inputs[0])
nzs = N.new("ShaderNodeTexNoise"); nzs.inputs["Scale"].default_value = 9; nzs.inputs["Detail"].default_value = 3; L.new(mps.outputs[0], nzs.inputs[0])
bps = N.new("ShaderNodeBump"); bps.inputs["Strength"].default_value = 0.35; bps.inputs["Distance"].default_value = 0.02
L.new(nzs.outputs["Fac"], bps.inputs["Height"]); L.new(bps.outputs[0], b.inputs["Normal"])
mps.inputs["Location"].default_value = (0, 0, 0); mps.inputs["Location"].keyframe_insert("default_value", frame=1)
mps.inputs["Location"].default_value = (0, -3.0, 0); mps.inputs["Location"].keyframe_insert("default_value", frame=END)
interp(sal_m.node_tree, "LINEAR")
bpy.ops.mesh.primitive_circle_add(vertices=96, radius=1, fill_type="NGON", location=(0, 0, 0))
pool = bpy.context.object; pool.name = "A_saliva"; pool.scale = (0.25, 0.34, 1); pool.parent = LOW
pool.data.materials.append(sal_m)
SA0, SA1 = S["saliva"]; DY0, DY1 = S["dry"]; DC0, DC1 = S["decay"]; GU0, GU1 = S["gums"]
key(pool, 1, loc=(0, 0.02, -0.21)); key(pool, SA0 + 6, loc=(0, 0.02, -0.21)); key(pool, SA0 + 40, loc=(0, 0.02, -0.12))
key(pool, DY0, loc=(0, 0.02, -0.12)); key(pool, DY1 - 10, loc=(0, 0.05, -0.215))
key(pool, 1, scale=(0.25, 0.34, 1)); key(pool, DY0 + 10, scale=(0.25, 0.34, 1)); key(pool, DY1 - 10, scale=(0.12, 0.18, 1))
# --- kislota dog'lari (yashil) tishlarda: so'lak to'lqini yuvib ketadi; quruqlikda qaytadi ---
acid_m = mat("acid", (0.35, 1.0, 0.1), 0.2, emit=1.6, emit_col=(0.35, 1.0, 0.08))
water_m = P.water_material("tdrop", (0.9, 0.97, 1.0), 0.01)
specks, drops = [], []
for i, t in enumerate(MA["teeth"]):
    up = t in MA["uteeth"]
    sp = P.drops_on(t, 3, 0.006, 0.013, acid_m, seed=i + 3, region=(lambda c, u=up: (c.z < -0.03) if u else (c.z > 0.03)))
    specks += sp
rw = random.Random(3)
for d in specks:
    f_w = SA0 + 30 + int(rw.uniform(0, 26))                   # yuvilish vaqti
    key(d, 1, scale=(1, 1, 0.45)); key(d, f_w, scale=(1, 1, 0.45)); key(d, f_w + 6, scale=(0, 0, 0))
    key(d, DY1 - 20, scale=(0, 0, 0)); key(d, DY1 - 4, scale=(1.4, 1.4, 0.6))
for d in drops:
    key(d, 1, scale=(1, 1, 0.45)); f_d = DY0 + 20 + int(rw.uniform(0, 40)); key(d, f_d, scale=(1, 1, 0.45)); key(d, f_d + 12, scale=(0, 0, 0))
# --- so'lak iplari (yuqori va pastki tishlar orasida): quruqlikda ingichkalashib uziladi ---
strands = []
for k, (ui, li) in enumerate(((3, 3), (4, 4), (10, 10), (11, 11), (5, 5))):
    tu, tl = MA["uteeth"][ui], MA["lteeth"][li]
    a = mw(tu, (0, 0, -0.06)); b2 = mw(tl, (0, 0, 0.065))
    inv = mouth.matrix_world.inverted(); a = inv @ a; b2 = inv @ b2
    m_ = a.lerp(b2, 0.5) + Vector((0, -0.01, -0.01))
    st = P.tube(f"A_strand{k}", [tuple(a), tuple(m_), tuple(b2)], 0.006 + 0.003 * (k % 2), water_m, mouth, taper=[1.0, 0.55, 1.0])
    strands.append(st)
    P.tube_r(st, 1, st["r0"]); fs = DY0 + 14 + k * 9; P.tube_r(st, fs, st["r0"]); P.tube_r(st, fs + 14, 0.0)
# --- havo oqimi chiziqlari (makro: oldidan ichkariga) ---
def streak_mat(name, strength=3.0, col=(0.85, 0.93, 1.0)):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    out = N["Material Output"]; N.remove(N["Principled BSDF"])
    ua = N.new("ShaderNodeAttribute"); ua.attribute_name = "u"
    pos = value_node(m, "pos", -1.0)
    d = M_(N, L, "SUBTRACT", ua.outputs["Fac"], pos)                    # impuls ortida uzun dum
    head_ = M_(N, L, "SUBTRACT", 1.0, M_(N, L, "DIVIDE", M_(N, L, "ABSOLUTE", d), 0.45), clamp=True)
    a = M_(N, L, "MULTIPLY", M_(N, L, "POWER", head_, 1.5), M_(N, L, "LESS_THAN", d, 0.02))
    em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*col, 1); em.inputs["Strength"].default_value = strength
    tr = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader")
    L.new(M_(N, L, "MULTIPLY", a, 1.0), mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], out.inputs[0])
    return m
def run_streaks(m, f0, f1, period, travel, off):
    f = f0 + off
    val_key(m, "pos", 1, -1.0); val_key(m, "pos", f - 1, -1.0)
    while f < f1:
        val_key(m, "pos", f, -0.25); val_key(m, "pos", f + travel, 1.3); val_key(m, "pos", f + travel + 1, -1.0); f += period
    for fc in mc._fcurves(m.node_tree.animation_data.action):
        for k in fc.keyframe_points: k.interpolation = "LINEAR"
air_grp = empty("airM", tuple(M0))
ra = random.Random(11)
for i in range(26):
    x0 = ra.uniform(-0.2, 0.2); z0 = ra.uniform(-0.12, 0.06)
    pts = [(x0 * 1.6, -0.55, z0 + 0.05), (x0 * 1.2, -0.55, z0), (x0, -0.15, z0 - 0.02 * ra.random()), (x0 * 0.6, 0.2, z0 + 0.03), (x0 * 0.3, 0.45, z0 + 0.08)]
    sm = streak_mat(f"airM{i}", 6.0)
    t_ = P.tube(f"airM{i}", pts, 0.008 + 0.006 * ra.random(), sm, air_grp)
    run_streaks(sm, DY0, DY1 + 1, 10 + ra.randint(0, 6), 12, ra.randint(0, 10))

# ======================================================================
# 5) MAKRO TISH / MIKRO DUNYO (60,0,0): katta oziq tish (eni 1 m), bakteriyalar, kislota
# ======================================================================
T0 = Vector((60, 0, 0))
tw = empty("toothW", tuple(T0))
big_m = tooth_mat("big_tooth", 8.0)
big = tooth_mesh("bigmolar", "mol", 1.0, 0.92, 0.85, res=(128, 64), cusp=0.32); big.parent = tw
big.data.materials.append(big_m)
sb = big.modifiers.new("s", "SUBSURF"); sb.levels = 0; sb.render_levels = 1
for dx, kind, w_ in ((-1.08, "mol", 0.95), (1.02, "pre", 0.75)):
    o = tooth_mesh(f"nbr{dx}", kind, w_, 0.85, 0.75, res=(64, 32), cusp=0.3); o.parent = tw; o.location = (dx, 0.03, -0.03)
    o.data.materials.append(big_m)
bgum_m = soft_mat("big_gum", (0.75, 0.28, 0.32), (0.8, 0.6, 0.58), scale=8.0, gum=True)
bpy.ops.mesh.primitive_grid_add(x_subdivisions=120, y_subdivisions=60, size=1, location=(0, 0, 0))
gm = bpy.context.object; gm.name = "big_gumbed"; gm.scale = (5.0, 2.6, 1); bpy.ops.object.transform_apply(scale=True)
for v in gm.data.vertices:
    v.co.z = 0.18 - 0.22 * math.exp(-(v.co.y / 0.75) ** 2) * (1.0 if abs(v.co.x) < 2.2 else 0.5)
gm.parent = tw; gm.data.materials.append(bgum_m); gm.data.shade_smooth(); noisy(gm, 0.03, 0.3)
# emal qalqoni (himoya): ko'k shaffof qobiq, pastdan tepaga to'lqin
sh_m = bpy.data.materials.new("shield"); sh_m.use_nodes = True
N = sh_m.node_tree.nodes; L = sh_m.node_tree.links; out = N["Material Output"]; N.remove(N["Principled BSDF"])
shv = value_node(sh_m, "lvl", -0.2)
geo = N.new("ShaderNodeTexCoord"); spz = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Object"], spz.inputs[0])
band = M_(N, L, "SUBTRACT", 1.0, M_(N, L, "DIVIDE", M_(N, L, "ABSOLUTE", M_(N, L, "SUBTRACT", spz.outputs["Z"], shv)), 0.08), clamp=True)
below = M_(N, L, "LESS_THAN", spz.outputs["Z"], shv)
lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.3
amt = M_(N, L, "ADD", M_(N, L, "MULTIPLY", band, 1.0), M_(N, L, "MULTIPLY", M_(N, L, "MULTIPLY", below, lw.outputs["Facing"]), 0.45))
em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.35, 0.75, 1.0, 1); em.inputs["Strength"].default_value = 3.0
tr = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader")
L.new(M_(N, L, "MULTIPLY", amt, 0.6, clamp=True), mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2])
L.new(mx.outputs[0], out.inputs[0])
shell = big.copy(); shell.data = big.data.copy(); shell.name = "shield"; sc.collection.objects.link(shell)
shell.data.materials.clear(); shell.data.materials.append(sh_m); shell.parent = tw; shell.scale = (1.025, 1.03, 1.02)
EN0, EN1 = S["enamel"]
val_key(sh_m, "lvl", EN0, -0.1); val_key(sh_m, "lvl", EN0 + 34, 1.0); interp(sh_m.node_tree, "LINEAR")
# so'lak tomchilari (ho'l emal)
bdrops = []
bpy.context.view_layer.update()
# --- sirt nuqtalari (chaynov yuzasi) ---
def surf_pts(n, seed, rad=0.36, cx=0.0, cy=0.0):
    rr = random.Random(seed); out = []
    while len(out) < n:
        x, y = cx + rr.uniform(-rad, rad), cy + rr.uniform(-rad, rad)
        if (x - cx) ** 2 + (y - cy) ** 2 > rad * rad: continue
        hit, loc, nrm, _ = big.ray_cast(Vector((x, y, 3.0)), Vector((0, 0, -1)))
        if hit: out.append((loc, nrm))
    return out
# --- bakteriyalar: tayoqcha (yashil) va kokk zanjiri (binafsha); soni eksponensial oshadi ---
def bact_mat(name, col, rim):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; b = N["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = 0.35
    b.inputs["Subsurface Weight"].default_value = 0.6; b.inputs["Subsurface Scale"].default_value = 0.01
    b.inputs["Coat Weight"].default_value = 0.6
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.4
    b.inputs["Emission Color"].default_value = (*rim, 1); L.new(M_(N, L, "MULTIPLY", lw.outputs["Facing"], 1.5), b.inputs["Emission Strength"])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 60; bp = N.new("ShaderNodeBump"); bp.inputs["Distance"].default_value = 0.002
    L.new(nz.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs[0], b.inputs["Normal"])
    return m
rod_m = bact_mat("rod", (0.35, 0.75, 0.12), (0.6, 1.0, 0.2))
coc_m = bact_mat("cocc", (0.55, 0.2, 0.7), (0.9, 0.4, 1.0))
bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=10, radius=1); rod_me = bpy.context.object.data
for v in rod_me.vertices:
    v.co.x = v.co.x * 0.012 + math.copysign(0.016, v.co.x); v.co.y *= 0.012; v.co.z *= 0.012
rod_me.shade_smooth(); rod_me.materials.append(rod_m); bpy.data.objects.remove(bpy.context.object)
bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=0.011); coc_me = bpy.context.object.data
coc_me.shade_smooth(); coc_me.materials.append(coc_m); bpy.data.objects.remove(bpy.context.object)
BA0, BA1 = S["bact"]; AC0, AC1 = S["acid"]
NB = int(os.environ.get("NBACT", 420))
bact = []
rb = random.Random(21)
BC = (0.08, -0.05)                                                     # koloniya markazi (chaynov yuzasi)
for i, (loc, nrm) in enumerate(surf_pts(NB, 9, 0.38, *BC)):
    # eksponensial o'sish: avval bir nechta, "keskin" (F_KESKIN) dan keyin ko'chki
    u = i / NB
    fa = BA0 + 4 + int((F_KESKIN + 14 - BA0) * (math.log1p(u * 30) / math.log1p(30)) ** 0.5) if u > 0.02 else BA0 - 20
    me_ = rod_me if rb.random() < 0.65 else coc_me
    o = bpy.data.objects.new(f"bact{i}", me_); sc.collection.objects.link(o); o.parent = tw
    o.location = loc + nrm * 0.012
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = nrm.to_track_quat("Z", "Y") @ Euler((0, 0, rb.uniform(0, 6.28))).to_quaternion()
    s_ = rb.uniform(0.8, 1.25)
    key(o, 1, scale=0.0); key(o, fa, scale=0.0); key(o, fa + 4, scale=s_ * 1.15); key(o, fa + 7, scale=s_)
    # bo'linish "titrashi"
    key(o, AC1, scale=s_)
    bact.append((o, fa))
# kislota: bakteriyalar yonidan sariq-yashil tomchilar ko'tariladi va sirtga yoyiladi
acid2_m = mat("acid2", (0.85, 1.0, 0.1), 0.1, emit=2.5, emit_col=(0.75, 1.0, 0.05), alpha=0.85)
acids = []
for i, (loc, nrm) in enumerate(surf_pts(90, 31, 0.34, *BC)):
    o = sphere(f"acidd{i}", 0.009, (0, 0, 0), acid2_m, sub=2, parent=tw); o.location = loc + nrm * 0.008
    f0 = AC0 + 2 + int(rb.uniform(0, AC1 - AC0 - 18))
    key(o, 1, loc=tuple(loc + nrm * 0.008), scale=0.0); key(o, f0, loc=tuple(loc + nrm * 0.008), scale=0.0)
    key(o, f0 + 6, loc=tuple(loc + nrm * 0.03), scale=(1.4, 1.4, 1.1))
    key(o, f0 + 22, loc=tuple(loc + nrm * 0.006), scale=(2.6, 2.6, 0.35))
    acids.append(o)
val_key(big_m, "decay", 1, 0.0); val_key(big_m, "decay", AC0 + 10, 0.0); val_key(big_m, "decay", AC1, 0.75)
val_key(big_m, "wet", 1, 1.0); val_key(big_m, "wet", BA0, 0.25)
for d in bdrops: key(d, 1, scale=(1, 1, 0.45)); key(d, BA0 - 1, scale=(1, 1, 0.45)); key(d, BA0, scale=0.0)
for o in (shell,): vis(o, rng("enamel"), recursive=False)

# ======================================================================
# 6) RENTGEN (yotoqxonada, qora fon): shaffof Megan, ichida porlaydigan tishlar
# ======================================================================
def xr_mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    out = N["Material Output"]; N.remove(N["Principled BSDF"])
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.35
    fac = M_(N, L, "POWER", lw.outputs["Facing"], 1.6)
    em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.35, 0.75, 1.0, 1)
    L.new(M_(N, L, "ADD", M_(N, L, "MULTIPLY", fac, 1.3), 0.015), em.inputs["Strength"])
    tr = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader")
    L.new(M_(N, L, "ADD", M_(N, L, "MULTIPLY", fac, 0.7), 0.05, clamp=True), mx.inputs[0])
    L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0])
    return m
xbody = xr_mat("xr_body")
ghosts = []
for o in mmeshes:
    if "Eyelash" in o.name: continue
    g = o.copy(); g.name = o.name + "_xray"; sc.collection.objects.link(g); g.animation_data_clear()
    for slot in g.material_slots: slot.link = "OBJECT"; slot.material = xbody
    ghosts.append(g)
XT0, XT1 = S["xteeth"]
for n_ in ("xr",):
    mkey(n_, 1, 0.0); mkey(n_, XT0, 1.0); mkey(n_, XT1 + 1, 0.0)
mkey("red", 1, 0.0); mkey("red", F_ZARAR - 1, 0.0); mkey("red", F_ZARAR + 1, 1.0); mkey("red", XT1, 0.7); mkey("red", XT1 + 1, 0.0)
# xr/red faqat boshdagi og'izga: makro og'iz materiallari alohida (A_), ularda 0 qoladi
for m, names in MMATS:
    if m.name.startswith(("A_", "big_")) and m.node_tree.animation_data:
        for fc in list(mc._fcurves(m.node_tree.animation_data.action)):
            if '"xr"' in fc.data_path or '"red"' in fc.data_path: mc._channelbag_remove(m.node_tree.animation_data.action, fc)
for m, names in MMATS:
    if m.node_tree.animation_data and m.node_tree.animation_data.action:
        for fc in mc._fcurves(m.node_tree.animation_data.action):
            if '"xr"' in fc.data_path or '"red"' in fc.data_path:
                for k in fc.keyframe_points: k.interpolation = "CONSTANT"

# ======================================================================
# 7) XONADAGI EFFEKTLAR: og'izga kirayotgan havo, ertalabki badbo'y bulut
# ======================================================================
OP0, OP1 = S["open"]
FDIR = (HMAT.col[2].xyz).normalized()                     # yuz yo'nalishi (dunyo)
UPD = (HMAT.col[1].xyz).normalized()
air_room = empty("airR", tuple(MOUTH))
SIDE = UPD.cross(FDIR).normalized()
for i in range(26):
    sgn = 1 if i % 2 else -1
    sd = SIDE * sgn * ra.uniform(0.7, 1.0); up = UPD * ra.uniform(-0.25, 0.1); fw = FDIR * ra.uniform(0.2, 0.6)
    pts = [tuple(MOUTH + (sd + up + fw) * d_ + FDIR * 0.04 * math.sin(d_ * 12 + i)) for d_ in (0.42, 0.3, 0.19, 0.09, 0.0)]
    pts = [tuple(Vector(p) - MOUTH) for p in pts]
    sm = streak_mat(f"airR{i}", 5.0)
    P.tube(f"airR{i}", pts, 0.0035 + 0.002 * ra.random(), sm, air_room)
    run_streaks(sm, OP0, OP1 + 1, 9 + ra.randint(0, 5), 10, ra.randint(0, 9))
cloud_m = bpy.data.materials.new("stink"); cloud_m.use_nodes = True
N = cloud_m.node_tree.nodes; L = cloud_m.node_tree.links; out = N["Material Output"]; N.remove(N["Principled BSDF"])
tcc = N.new("ShaderNodeTexCoord"); nzc = N.new("ShaderNodeTexNoise"); nzc.inputs["Scale"].default_value = 3.0; nzc.inputs["Detail"].default_value = 4
L.new(tcc.outputs["Object"], nzc.inputs[0])
lwc = N.new("ShaderNodeLayerWeight"); lwc.inputs["Blend"].default_value = 0.5
fade = value_node(cloud_m, "fade", 0.0)
a_c = M_(N, L, "MULTIPLY", M_(N, L, "MULTIPLY", lwc.outputs["Facing"], M_(N, L, "POWER", nzc.outputs["Fac"], 2.0)), fade)
emc = N.new("ShaderNodeEmission"); emc.inputs["Color"].default_value = (0.45, 0.85, 0.08, 1); emc.inputs["Strength"].default_value = 1.2
trc = N.new("ShaderNodeBsdfTransparent"); mxc = N.new("ShaderNodeMixShader")
L.new(M_(N, L, "MULTIPLY", a_c, 2.2, clamp=True), mxc.inputs[0]); L.new(trc.outputs[0], mxc.inputs[1]); L.new(emc.outputs[0], mxc.inputs[2])
L.new(mxc.outputs[0], out.inputs[0])
FDIR2 = (HMAT2.col[2].xyz).normalized()
cloud_grp = empty("stink_grp")
rc = random.Random(5)
for i in range(11):
    f0 = F_HID - 16 + i * 2
    o = sphere(f"stink{i}", 0.05, (0, 0, 0), cloud_m, sub=3, parent=cloud_grp)
    noisy(o, 0.025, 0.08)
    d_ = FDIR2 * rc.uniform(0.25, 0.45) + Vector((rc.uniform(-0.15, 0.15), rc.uniform(-0.15, 0.15), rc.uniform(0.05, 0.3)))
    key(o, 1, loc=tuple(MOUTH2), scale=0.0); key(o, f0, loc=tuple(MOUTH2 + FDIR2 * 0.02), scale=0.2)
    key(o, MO1, loc=tuple(MOUTH2 + d_ * (1.0 + 0.6 * (MO1 - f0) / 40)), scale=rc.uniform(2.2, 3.4))
val_key(cloud_m, "fade", 1, 0.0); val_key(cloud_m, "fade", F_HID - 16, 0.0); val_key(cloud_m, "fade", F_HID - 4, 1.0); val_key(cloud_m, "fade", MO1, 0.8)
interp(cloud_m.node_tree, "LINEAR")

# ======================================================================
# 8) OG'IZ PARAMETRLARI (makro og'iz A_: so'lak -> quruq -> chirish -> milk yallig'lanishi)
# ======================================================================
def akey(name, f, v):
    for m, names in MMATS:
        if m.name.startswith("A_") and name in names: val_key(m, name, f, v)
akey("wet", 1, 1.0); akey("wet", DY0 + 12, 1.0); akey("wet", DY1 - 6, 0.0)
akey("decay", 1, 0.0); akey("decay", DC0, 0.05); akey("decay", DC1, 1.0)
akey("plaque", 1, 0.0); akey("plaque", DY1, 0.0); akey("plaque", DC0, 0.3); akey("plaque", DC1, 1.0)
akey("inflame", 1, 0.0); akey("inflame", DC0 + 20, 0.0); akey("inflame", F_YALL + 6, 1.0)
akey("glow", 1, 0.0)
for f in range(GU0, END + 1, 10): akey("glow", f, 3.5); akey("glow", f + 5, 1.0)
for m, names in MMATS:
    if m.name.startswith("A_") and m.node_tree.animation_data and m.node_tree.animation_data.action:
        for fc in mc._fcurves(m.node_tree.animation_data.action):
            for k in fc.keyframe_points: k.interpolation = "LINEAR"
for g in (MA["ugum"], MA["lgum"]):
    s0 = tuple(g.scale); key(g, 1, scale=s0); key(g, DC0 + 20, scale=s0)
    key(g, F_YALL + 8, scale=(s0[0] * 1.02, s0[1] * 1.02, s0[2] * 1.45))
    for f in range(F_YALL + 10, END + 1, 10):
        key(g, f, scale=(s0[0] * 1.02, s0[1] * 1.02, s0[2] * 1.5)); key(g, f + 5, scale=(s0[0] * 1.02, s0[1] * 1.02, s0[2] * 1.4))
val_key(big_m, "plaque", 1, 0.0); val_key(big_m, "plaque", BA0, 0.0); val_key(big_m, "plaque", AC1, 0.6)

# ======================================================================
# 9) KO'RINISH
# ======================================================================
for o in room_objs: vis(o, ROOM)
for o in mmeshes: vis(o, ROOM, recursive=False)
vis(lidcap, NIGHT, recursive=False)
for g in ghosts: vis(g, XR, recursive=False)
vis(mouthH, ROOM + XR)
vis(mouth, MOUTHW)
vis(air_grp, rng("dry"))
vis(tw, TOOTHW)
vis(shell, rng("enamel"), recursive=False)
vis(air_room, rng("open"))
vis(cloud_grp, rng("morning"))

# ======================================================================
# 10) KAMERALAR (har kadrda harakat: push-in, crash zoom, aylanma, qo'l silkinishi)
# ======================================================================
def V(*a): return Vector(a)
def look_cam(name, keys, target_pt, up, lens, fstop, focus_obj):
    c = shot_cam(name, (0, 0, 0), None, lens, fstop, focus=focus_obj)
    for f, p in keys:
        z = (Vector(p) - Vector(target_pt)).normalized(); x = Vector(up).cross(z).normalized(); y = z.cross(x)
        c.matrix_world = Matrix((x, y, z)).transposed().to_4x4(); c.location = p
        c.keyframe_insert("location", frame=f); c.keyframe_insert("rotation_euler", frame=f)
    return c
def at(name, p, parent=None): return empty(name, tuple(p), parent)
HO0, HO1 = S["hook"]; MO_0, MO_1 = S["mouth"]
# 1 ILGAK: tun, tepadan karavotga tushib kelish
c = shot_cam("hook", (0, 0, 0), faceT, 16, 2.8, focus=faceT)
path_keys(c, [(HO0, V(0.6, -1.3, 2.35)), (HO1, FACE + V(0.55, -0.55, 0.6))])
lens_keys(c, [(HO0, 15), (HO1, 22)])
# 2 yuzga yaqin, DOF: ochiq og'iz
SIDE = UPD.cross(FDIR).normalized()
c = look_cam("mouth", [(MO_0, MOUTH + FDIR * 0.36 + SIDE * 0.24 + UPD * 0.05), (MO_1, MOUTH + FDIR * 0.22 + SIDE * 0.13 + UPD * 0.03)],
             MOUTH + UPD * 0.02, UPD, 50, 1.8, mouthT)
lens_keys(c, [(MO_0, 45), (MO_1, 55)])
# 3 rentgen: aylanma, "zarar" da crash zoom
c = shot_cam("xteeth", (0, 0, 0), mouthT, 32, 4.0, focus=mouthT)
for f in range(XT0, XT1 + 1, 2):
    t = (f - XT0) / (XT1 - XT0); a = R(-55 + 80 * t); rr = 0.62 - 0.18 * t
    p = MOUTH + FDIR * (rr * math.cos(a)) + UPD.cross(FDIR).normalized() * (rr * math.sin(a)) + V(0, 0, 0.12)
    key(c, f, loc=tuple(p))
lens_keys(c, [(XT0, 30), (F_ZARAR - 1, 36), (F_ZARAR + 3, 70), (XT1, 76)])
shake(c, F_ZARAR, F_ZARAR + 12, 0.02, 3)
# 4 makro og'iz: so'lak to'lqini
lowT = at("lowT", (0, -0.12, -0.12), LOW)
c = shot_cam("saliva", (0, 0, 0), lowT, 22, 6.0, focus=lowT)
path_keys(c, [(SA0, M0 + V(0.28, -0.78, 0.1)), (SA1, M0 + V(-0.18, -0.7, 0.04))])
# 5 makro tish: emal qalqoni
tT = at("toothT", T0 + V(0, 0, 0.5))
c = shot_cam("enamel", (0, 0, 0), tT, 40, 5.6, focus=tT)
orbit(c, EN0, EN1, T0 + V(0, 0, 0.0), 2.5, 2.1, -50, 15, 2.1, 1.7)
# 6 xona, past burchak, keng ob'ektiv: og'iz ochiq qoladi, havo kiradi
c = look_cam("open", [(OP0, MOUTH + FDIR * 0.42 - UPD * 0.3), (OP1, MOUTH + FDIR * 0.3 - UPD * 0.22)], MOUTH + UPD * 0.06, UPD, 17, 2.8, mouthT)
shake(c, OP0, OP1, 0.008, 6, decay=False)
# 7 makro og'iz: havo oqimi, quriydi (push-in)
dT = at("dryT", (0, 0.15, -0.08), mouth)
c = shot_cam("dry", (0, 0, 0), dT, 20, 6.0, focus=at("dryF", (0, -0.2, -0.08), mouth))
path_keys(c, [(DY0, M0 + V(0.06, -1.05, 0.02)), (DY1, M0 + V(-0.02, -0.62, -0.03))])
lens_keys(c, [(DY0, 18), (DY1, 22)])
# 8 mikro: bakteriyalar ko'payadi; "keskin" da crash zoom
TOPZ = sum(l.z for l, _ in surf_pts(40, 77, 0.2, *BC)) / 40
bT = at("bactT", T0 + V(BC[0], BC[1], TOPZ))
c = shot_cam("bact", (0, 0, 0), bT, 30, 4.0, focus=bT)
path_keys(c, [(BA0, T0 + V(BC[0] + 0.9, BC[1] - 1.35, TOPZ + 1.0)), (F_KESKIN, T0 + V(BC[0] + 0.45, BC[1] - 0.7, TOPZ + 0.5)),
              (BA1, T0 + V(BC[0] + 0.35, BC[1] - 0.55, TOPZ + 0.38))])
lens_keys(c, [(BA0, 28), (F_KESKIN - 1, 32), (F_KESKIN + 3, 58), (BA1, 62)])
shake(c, F_KESKIN, F_KESKIN + 12, 0.025, 8)
# 9 mikro: kislota, emal yemiriladi (sirt bo'ylab past burchakdan)
aT = at("acidT", T0 + V(BC[0] + 0.05, BC[1], TOPZ - 0.02))
c = shot_cam("acid", (0, 0, 0), aT, 26, 4.0, focus=aT)
path_keys(c, [(AC0, T0 + V(BC[0] - 0.6, BC[1] - 0.45, TOPZ + 0.32)), (AC1, T0 + V(BC[0] - 0.35, BC[1] - 0.5, TOPZ + 0.24))])
shake(c, F_YEMIR, F_YEMIR + 12, 0.02, 9)
# 10 ertalab: yo'tal, badbo'y bulut
m2T = at("mouth2T", MOUTH2)
UPD2 = (HMAT2.col[1].xyz).normalized()
c = look_cam("morning", [(MO0, MOUTH2 + FDIR2 * 0.8 + V(0.1, -0.35, 0.1)), (MO1, MOUTH2 + FDIR2 * 0.6 + V(0.05, -0.25, 0.08))],
             MOUTH2 + V(0, 0, 0.1), V(0, 0, 1), 24, 2.8, m2T)
lens_keys(c, [(MO0, 24), (F_HID - 1, 30), (F_HID + 3, 40), (MO1, 42)])
shake(c, F_HID, F_HID + 10, 0.01, 10)
# 11 makro og'iz: tishlar chiriydi (timelapse), "chirib" da crash zoom
fT = at("frontT", (0, -0.36, -0.06), mouth)
c = shot_cam("decay", (0, 0, 0), fT, 26, 8.0, focus=fT)
path_keys(c, [(DC0, M0 + V(0.12, -0.95, 0.0)), (DC1, M0 + V(0.04, -0.75, -0.03))])
lens_keys(c, [(DC0, 26), (F_CHIRIB - 1, 32), (F_CHIRIB + 3, 52), (DC1, 54)])
shake(c, F_CHIRIB, F_CHIRIB + 10, 0.012, 11)
# 12 milklar yallig'lanadi
gT = at("gumT", (0.04, -0.36, 0.0), mouth)
c = shot_cam("gums", (0, 0, 0), gT, 30, 8.0, focus=gT)
path_keys(c, [(GU0, M0 + V(0.2, -0.85, -0.12)), (GU1, M0 + V(0.08, -0.68, -0.08))])
shake(c, F_YALL, F_YALL + 10, 0.01, 12)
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
# 11) YORUG'LIK
# ======================================================================
w = bpy.data.worlds.new("world"); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes["Background"]
for f, n in SHOTS:
    col, st = {"morning": ((0.55, 0.7, 1.0), 0.35), "hook": ((0.02, 0.03, 0.08), 1.0), "mouth": ((0.02, 0.03, 0.08), 1.0),
               "open": ((0.02, 0.03, 0.08), 1.0), "enamel": ((0.02, 0.04, 0.08), 1.0), "bact": ((0.02, 0.05, 0.04), 1.0),
               "acid": ((0.04, 0.05, 0.01), 1.0)}.get(n, ((0, 0, 0), 0.0))
    bg.inputs[0].default_value = (*col, 1); bg.inputs[1].default_value = st
    bg.inputs[0].keyframe_insert("default_value", frame=f); bg.inputs[1].keyframe_insert("default_value", frame=f)
interp(w.node_tree, "CONSTANT")
DAY = rng("morning")
val_key(sky_m, "day", 1, 0.0); val_key(sky_m, "day", MO0 - 1, 0.0); val_key(sky_m, "day", MO0, 1.0); interp(sky_m.node_tree, "CONSTANT")
for st_ in [o for o in room_objs if o.name.startswith(("star", "moon"))]: vis(st_, NIGHT, recursive=False)
SP2 = at("spine2T", BW["Spine2"])
area("moon_key", (0.6, Y0 + 0.15, 2.0), 1.0, (0.5, 0.62, 1.0), lights_for(NIGHT, 90.0), target=SP2)
area("room_fill", (-0.4, 0.0, 2.5), 2.0, (0.35, 0.45, 0.85), lights_for(NIGHT, 6.0), target=at("rfT", (-0.6, -0.2, 0.4)))
area("face_fill", tuple(FACE + FDIR * 0.6 + V(0.1, -0.5, 0.6)), 0.4, (0.6, 0.7, 1.0), lights_for(rng("mouth", "open", "hook"), 8.0), target=faceT)
area("face_warm", tuple(FACE + V(0.5, 0.45, 0.25)), 0.25, (1.0, 0.65, 0.35), lights_for(rng("mouth", "open"), 3.0), target=faceT)
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sc.collection.objects.link(sun)
sun.rotation_euler = (R(58), 0, R(170)); sun.data.color = (1.0, 0.86, 0.66); sun.data.angle = R(2)
for f, e in lights_for(DAY, 6.0): sun.data.energy = e; sun.data.keyframe_insert("energy", frame=f)
interp(sun.data, "CONSTANT")
area("day_fill", (-0.2, -0.6, 2.3), 2.5, (1.0, 0.93, 0.85), lights_for(DAY, 120.0), target=at("dfT", MOUTH2))
area("day_face", tuple(MOUTH2 + FDIR2 * 0.7 + V(0.2, -0.4, 0.4)), 0.5, (1.0, 0.92, 0.82), lights_for(DAY, 20.0), target=m2T)
# rentgen
area("X_rim", tuple(MOUTH + V(-0.5, 0.5, 0.8)), 0.8, (0.3, 0.6, 1.0), lights_for(XR, 12.0), target=mouthT)
# makro og'iz: oldidan iliq yorug'lik, ichida yumshoq to'ldiruvchi
inT = at("inT", (0, 0.0, -0.08), mouth)
area("M_key", tuple(M0 + V(0.35, -1.4, 0.45)), 0.6, (1.0, 0.92, 0.85), lights_for(MOUTHW, 90.0), target=inT)
area("M_key2", tuple(M0 + V(-0.4, -1.2, -0.1)), 0.5, (1.0, 0.85, 0.8), lights_for(MOUTHW, 40.0), target=inT)
point("M_in", tuple(M0 + V(0.0, -0.1, 0.05)), 0.08, (1.0, 0.75, 0.7), lights_for(MOUTHW, 6.0))
mr = area("M_red", tuple(M0 + V(0.0, -0.9, -0.5)), 0.6, (1.0, 0.08, 0.04), [(1, 0)], target=gT)
for f in range(GU0, END + 1, 10):
    mr.data.energy = 60; mr.data.keyframe_insert("energy", frame=f); mr.data.energy = 15; mr.data.keyframe_insert("energy", frame=f + 5)
interp(mr.data, "LINEAR")
# makro tish / mikro dunyo
area("T_key", tuple(T0 + V(-1.6, -2.2, 3.2)), 2.0, (1.0, 0.95, 0.9), lights_for(TOOTHW, 450.0), target=tT)
area("T_rim", tuple(T0 + V(2.0, 2.0, 1.8)), 1.5, (0.35, 0.6, 1.0), lights_for(TOOTHW, 300.0), target=tT)
area("T_low", tuple(T0 + V(BC[0] - 0.8, BC[1] - 0.8, TOPZ + 0.35)), 0.6, (0.7, 1.0, 0.4), lights_for(rng("bact", "acid"), 40.0), target=bT)

# ======================================================================
# 12) RENDER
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
