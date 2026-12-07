# "Dorini suvsiz yutish" (qizilo'ngach yarasi) — Zack D. Films uslubida 27.9 s video (670 kadr, 24 fps, 9:16).
# Asos: zack_test/scene3.py, mixchar.py, oshqozon/oshqozon.py (xona, rentgen organlar, devor kesimi), burish/parts.py.
# Kadr rejasi: STORYBOARD.md. Assetlar: zack_test/tools/get_dori.sh
# Render: OUT=/tmp/claude-0/frames/ SAMPLES=8 PCT=40 /tmp/claude-0/bvenv/bin/python -I zack_test/dori/dori.py --render
# Sinov: FRAMES=30,70,130,200,282,330,380,440,490,520,560,600,650 PCT=30 OUT=/tmp/claude-0/test/ ... --render
import bpy, bmesh, math, sys, os, random
HERE = os.path.dirname(os.path.abspath(__file__))
ZT = os.path.dirname(HERE)
sys.path.insert(0, ZT); sys.path.insert(0, os.path.join(ZT, "burish"))
from mathutils import Vector, Matrix, Quaternion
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
END = 670
sc.frame_start, sc.frame_end = 1, END

# ---------------- kadrlar (ovoz so'zlariga bog'langan, Whisper; STORYBOARD.md) ----------------
SHOTS = [(1, "hook"), (38, "face"), (95, "xpill"), (168, "slide"), (241, "stick"), (308, "melt"), (349, "chem"),
         (401, "erode"), (472, "chest"), (508, "xburn"), (537, "ulcer"), (580, "glass"), (627, "drink")]
S = {}
for i, (f, n) in enumerate(SHOTS):
    S[n] = (f, (SHOTS[i + 1][0] - 1) if i + 1 < len(SHOTS) else END)
def rng(*names): return [S[n] for n in names]
DRINK1 = -25                                 # 1-Drinking strip boshi: qo'l og'izga ~40-kadrda
POP = 41                                     # kapsula og'izga kiradi ("quruq yutib", 1.7 s)
GULP = 84                                    # quruq yutish (bosh orqaga)
STICK = 282                                  # "yopishib" (11.72 s)
HIT = 484                                    # ko'krakni changallash zarbasi
DRINK2 = 577                                 # 2-Drinking (stakan suv)
# ---------------- yordamchilar (magnit.py dan) ----------------
empty = P.empty
def key(o, f, loc=None, rot=None, scale=None):
    if loc is not None: o.location = loc; o.keyframe_insert("location", frame=f)
    if rot is not None: o.rotation_euler = [R(a) for a in rot]; o.keyframe_insert("rotation_euler", frame=f)
    if scale is not None: o.scale = scale; o.keyframe_insert("scale", frame=f)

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

def mat(name, col, rough=0.5, metal=0.0, emit=0.0, alpha=1.0, coat=0.0, trans=0.0, sss=0.0, sss_scale=None, emit_col=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal; b.inputs["Alpha"].default_value = alpha
    b.inputs["Coat Weight"].default_value = coat; b.inputs["Transmission Weight"].default_value = trans
    b.inputs["Subsurface Weight"].default_value = sss
    if sss_scale is not None: b.inputs["Subsurface Scale"].default_value = sss_scale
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

def _par(o, parent):
    o.parent = parent
    bpy.context.view_layer.update(); o.matrix_parent_inverse = parent.matrix_world.inverted()

def box(name, size, loc, m, rot=(0, 0, 0), parent=None):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=[R(a) for a in rot]); o = bpy.context.object
    o.name = name; o.scale = [s / 2 for s in size]; bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(m)
    if parent: _par(o, parent)
    return o

def cyl(name, r, depth, loc, m, rot=(0, 0, 0), parent=None, verts=32):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=[R(a) for a in rot])
    o = bpy.context.object; o.name = name; o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = True
    if parent: _par(o, parent)
    return o

def sphere(name, r, loc, m, scale=(1, 1, 1), sub=3, parent=None, world=True):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=r, location=loc) if sub >= 4 else \
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r, location=loc)
    o = bpy.context.object; o.name = name; o.scale = scale; o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = True
    if parent:
        if world: _par(o, parent)
        else: o.parent = parent
    return o

def plane(name, size, loc, m, rot=(0, 0, 0), parent=None):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=[R(a) for a in rot]); o = bpy.context.object
    o.name = name; o.scale = (size[0], size[1], 1); bpy.ops.object.transform_apply(scale=True); o.data.materials.append(m)
    if parent: _par(o, parent)
    return o

def import_gltf(path, parent):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    for o in new:
        if o.parent is None: o.parent = parent
    return new

CAMS = {}
def camera(name, loc, target, lens, fstop=None, focus=None, clip=0.005):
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
    for f in range(f0, f1):
        k = amp * ((1 - (f - f0) / (f1 - f0)) ** 2 if decay else 1.0)
        cam.delta_location = Vector((rnd.uniform(-k, k), rnd.uniform(-k, k), rnd.uniform(-k, k)))
        cam.keyframe_insert("delta_location", frame=f)
    cam.delta_location = (0, 0, 0); cam.keyframe_insert("delta_location", frame=f1)

def lens_keys(cam, pairs):
    for f, l in pairs: cam.data.lens = l; cam.data.keyframe_insert("lens", frame=f)

def path_keys(cam, pts):
    for f, p in pts: key(cam, f, loc=p)

def orbit(cam, f0, f1, center, r0, r1, a0, a1, z0, z1, step=2):
    for f in range(f0, f1 + 1, step):
        t = (f - f0) / max(1, f1 - f0); a = R(a0 + (a1 - a0) * t); rr = r0 + (r1 - r0) * t
        key(cam, f, loc=tuple(Vector(center) + Vector((rr * math.sin(a), -rr * math.cos(a), z0 + (z1 - z0) * t))))
    interp(cam, "LINEAR", "location")

def lights_for(ranges, energy):
    keys = [(1, 0)]
    for a, b in ranges: keys += [(a, energy), (b + 1, 0)]
    return keys

def area(name, loc, size, col, keys, target=None, parent=None, shape=None, cam_vis=False):
    l = bpy.data.objects.new(name, bpy.data.lights.new(name, "AREA")); sc.collection.objects.link(l)
    l.data.size = size; l.data.color = col; l.location = loc
    if shape: l.data.shape = "RECTANGLE"; l.data.size, l.data.size_y = shape
    if parent: l.parent = parent
    for f, e in keys: l.data.energy = e; l.data.keyframe_insert("energy", frame=f)
    interp(l.data, "CONSTANT")
    if target is not None:
        t = l.constraints.new("TRACK_TO"); t.target = target; t.track_axis = "TRACK_NEGATIVE_Z"; t.up_axis = "UP_Y"
    l.visible_camera = cam_vis
    return l

def point(name, loc, r, col, keys, parent=None, const=True):
    l = bpy.data.objects.new(name, bpy.data.lights.new(name, "POINT")); sc.collection.objects.link(l)
    l.data.shadow_soft_size = r; l.data.color = col; l.location = loc
    if parent: l.parent = parent
    for f, e in keys: l.data.energy = e; l.data.keyframe_insert("energy", frame=f)
    if const: interp(l.data, "CONSTANT")
    l.visible_camera = False                 # Blender 5: POINT chiroq kameraga oq shar bo'lib ko'rinadi
    return l

def ease(t): return t * t * (3 - 2 * t)

def child_of_bone(name, arm, bone, loc=(0, 0, 0)):
    e = empty(name)
    c = e.constraints.new("CHILD_OF"); c.target = arm; c.subtarget = "mixamorig:" + bone
    c.use_scale_x = c.use_scale_y = c.use_scale_z = False; c.inverse_matrix = Matrix.Identity(4)
    if any(loc): return empty(name + "_o", loc, e)
    return e

def val_key(m, name, f, v):
    P.mat_value(m, name, f, v)

def value_node(m, name, v):
    n = m.node_tree.nodes.new("ShaderNodeValue"); n.name = name; n.outputs[0].default_value = v; return n.outputs[0]

def catmull(pts, step=0.004):
    P_ = [Vector(p) for p in pts]; P_ = [P_[0] * 2 - P_[1]] + P_ + [P_[-1] * 2 - P_[-2]]
    out = []
    for i in range(1, len(P_) - 2):
        p0, p1, p2, p3 = P_[i - 1], P_[i], P_[i + 1], P_[i + 2]
        n = max(2, int((p2 - p1).length / step))
        for k in range(n):
            t = k / n
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(P_[-2])
    return out

def glow_mat(name, col, strength=3.0, alpha=1.0):
    """emissiya + shaffoflik (kislota tomchilari, zarralar)"""
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    out = N["Material Output"]; N.remove(N["Principled BSDF"])
    em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*col, 1); em.inputs["Strength"].default_value = strength
    if alpha < 1.0:
        tr = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader"); mx.inputs[0].default_value = alpha
        L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0])
    else:
        L.new(em.outputs[0], out.inputs[0])
    return m

def acid_mat(name, strength=1.4, alpha=0.55, scale=8.0):
    """yashil kislota: qaynayotgan (4D noise, W kalitlanadi) emissiya + yaltiroq + shaffof"""
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    b = N["Principled BSDF"]; out = N["Material Output"]
    b.inputs["Base Color"].default_value = (0.25, 0.9, 0.08, 1); b.inputs["Roughness"].default_value = 0.05
    b.inputs["Coat Weight"].default_value = 1.0
    tc = N.new("ShaderNodeTexCoord"); nz = N.new("ShaderNodeTexNoise"); nz.noise_dimensions = "4D"
    nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = 4; L.new(tc.outputs["Object"], nz.inputs["Vector"])
    nz.name = "boil"
    for f, w in ((1, 0.0), (END, 60.0)):
        nz.inputs["W"].default_value = w; nz.inputs["W"].keyframe_insert("default_value", frame=f)
    interp(m.node_tree, "LINEAR")
    cr = N.new("ShaderNodeValToRGB"); L.new(nz.outputs["Fac"], cr.inputs[0])
    cr.color_ramp.elements[0].position = 0.35; cr.color_ramp.elements[0].color = (0.1, 0.55, 0.02, 1)
    cr.color_ramp.elements[1].position = 0.7; cr.color_ramp.elements[1].color = (0.75, 1.0, 0.2, 1)
    L.new(cr.outputs[0], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = strength
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.4; L.new(nz.outputs["Fac"], bp.inputs["Height"])
    L.new(bp.outputs[0], b.inputs["Normal"])
    tr = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader"); mx.inputs[0].default_value = alpha
    L.new(tr.outputs[0], mx.inputs[1]); L.new(b.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs["Surface"])
    return m


ROOM_SHOTS = rng("hook", "face", "chest", "glass", "drink")
X_SHOTS = rng("xpill", "xburn")
TUN_SHOTS = rng("slide", "stick", "melt", "ulcer")
SEC_SHOTS = rng("chem", "erode")
MEG_ON = rng("hook", "face", "chest", "drink")
HO0, HO1 = S["hook"]; FA0, FA1 = S["face"]; XP0, XP1 = S["xpill"]; SL0, SL1 = S["slide"]; ST0, ST1 = S["stick"]
ME0, ME1 = S["melt"]; CH0, CH1 = S["chem"]; ER0, ER1 = S["erode"]; CS0, CS1 = S["chest"]; XB0, XB1 = S["xburn"]
UL0, UL1 = S["ulcer"]; GL0, GL1 = S["glass"]; DR0, DR1 = S["drink"]

# ---------------- kapsula (qizil + oq yarmi), uzun o'qi Z ----------------
def capsule(name, L, r, mats, seg=40, rings=20, parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=r, location=(0, 0, 0))
    o = bpy.context.object; o.name = name
    h = L / 2 - r
    for v in o.data.vertices:
        if v.co.z > 1e-6: v.co.z += h
        elif v.co.z < -1e-6: v.co.z -= h
    # o'rtadagi halqa (z=0) yo'q bo'lsa ham, ikki yarim o'z materialiga ega
    for m in mats: o.data.materials.append(m)
    for p in o.data.polygons:
        p.use_smooth = True
        p.material_index = 0 if p.center.z > 0 else (len(mats) - 1)
    if parent: o.parent = parent
    return o

def shell_material(name, col, eat_scale=6.0):
    """kapsula qobig'i: yaltiroq, "eat" qiymati bilan teshilib eriydi (chekkasi sariq yonadi)"""
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    b = N["Principled BSDF"]; out = N["Material Output"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = 0.18
    b.inputs["Coat Weight"].default_value = 1.0; b.inputs["Coat Roughness"].default_value = 0.03
    b.inputs["Subsurface Weight"].default_value = 0.15; b.inputs["Subsurface Scale"].default_value = 0.002
    eat = value_node(m, "eat", 0.0)
    tc = N.new("ShaderNodeTexCoord")
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = eat_scale; nz.inputs["Detail"].default_value = 6
    L.new(tc.outputs["Object"], nz.inputs[0])
    gone = P.math_n(N, L, "LESS_THAN", nz.outputs["Fac"], P.math_n(N, L, "MULTIPLY", eat, 0.75))
    edge = P.math_n(N, L, "LESS_THAN", nz.outputs["Fac"], P.math_n(N, L, "ADD", P.math_n(N, L, "MULTIPLY", eat, 0.75), 0.04))
    on = P.math_n(N, L, "GREATER_THAN", eat, 0.001)
    b.inputs["Emission Color"].default_value = (1.0, 0.75, 0.15, 1)
    L.new(P.math_n(N, L, "MULTIPLY", P.math_n(N, L, "MULTIPLY", edge, on), 6.0), b.inputs["Emission Strength"])
    tr = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader")
    L.new(P.math_n(N, L, "MULTIPLY", gone, on), mx.inputs[0]); L.new(b.outputs[0], mx.inputs[1]); L.new(tr.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], out.inputs["Surface"])
    return m

def powder_material(name):
    """dori kukuni: oq, g'adir-budur, "glow" bilan sariq-zaharli yonadi"""
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    b = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord")
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 40; nz.inputs["Detail"].default_value = 8
    L.new(tc.outputs["Object"], nz.inputs[0])
    glow = value_node(m, "glow", 0.0)
    cr = N.new("ShaderNodeValToRGB"); L.new(nz.outputs["Fac"], cr.inputs[0])
    cr.color_ramp.elements[0].color = (0.75, 0.72, 0.62, 1); cr.color_ramp.elements[1].color = (0.97, 0.96, 0.92, 1)
    L.new(cr.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.9
    b.inputs["Emission Color"].default_value = (1.0, 0.72, 0.1, 1)
    L.new(P.math_n(N, L, "MULTIPLY", glow, P.math_n(N, L, "ADD", nz.outputs["Fac"], 0.2)), b.inputs["Emission Strength"])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.8; L.new(nz.outputs["Fac"], bp.inputs["Height"])
    L.new(bp.outputs[0], b.inputs["Normal"])
    return m

pill_red = mat("pill_red", (0.72, 0.02, 0.03), 0.15, coat=1.0)
pill_white = mat("pill_white", (0.92, 0.9, 0.84), 0.2, coat=1.0)

# ======================================================================
# 1) MEHMONXONA (0,0,0) — oshqozon.py dagi xona (soatsiz)
# ======================================================================

# ======================================================================
# 1) MEHMONXONA (0,0,0) — magnit.py dagi xona + devor soati
# ======================================================================
room = empty("room", (0, 0, 0))
floor_m = pbr("floor", "laminate_floor_02", 0.5)
wall_m = pbr("wall", "painted_plaster_wall", 0.4, tint=(0.93, 0.86, 0.76))
plane("floor", (7, 7), (0, 0.5, 0), floor_m, parent=room)
plane("wall_back", (7, 3), (0, 2.25, 1.5), wall_m, rot=(90, 0, 0), parent=room)
plane("wall_left", (7, 3), (-2.4, 0.5, 1.5), wall_m, rot=(90, 0, 90), parent=room)
plane("wall_right", (7, 3), (2.6, 0.5, 1.5), wall_m, rot=(90, 0, -90), parent=room)
plane("ceiling", (7, 7), (0, 0.5, 2.8), mat("ceil", (0.9, 0.9, 0.88), 0.8), rot=(180, 0, 0), parent=room)
box("skirting", (7, 0.02, 0.08), (0, 2.24, 0.04), mat("skirt", (0.95, 0.95, 0.93), 0.4), parent=room)
win_glass = mat("win_sky", (0.75, 0.85, 1.0), 0.0, emit=3.0)
plane("window", (1.4, 1.5), (-2.39, 0.6, 1.5), win_glass, rot=(90, 0, 90), parent=room)
frame_m = mat("win_frame", (0.95, 0.95, 0.95), 0.35)
for dz in (-0.76, 0.76):
    box("wframe", (0.08, 1.5, 0.06), (-2.36, 0.6, 1.5 + dz), frame_m, parent=room)
for dy in (-0.73, 0.0, 0.73):
    box("wframe", (0.08, 0.06, 1.55), (-2.36, 0.6 + dy, 1.5), frame_m, parent=room)
rug_m = bpy.data.materials.new("rug"); rug_m.use_nodes = True
N = rug_m.node_tree.nodes; L = rug_m.node_tree.links; b = N["Principled BSDF"]
tc = N.new("ShaderNodeTexCoord"); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 300; L.new(tc.outputs["Object"], nz.inputs[0])
wv = N.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = 3.0; L.new(tc.outputs["Object"], wv.inputs[0])
cr = N.new("ShaderNodeValToRGB"); L.new(wv.outputs["Fac"], cr.inputs[0])
cr.color_ramp.elements[0].color = (0.55, 0.18, 0.12, 1); cr.color_ramp.elements[1].color = (0.85, 0.7, 0.5, 1)
L.new(cr.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.95
bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.6; L.new(nz.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs[0], b.inputs["Normal"])
plane("rug", (2.6, 1.8), (0.1, 0.7, 0.004), rug_m, parent=room)
sofaR = empty("sofaR", (0, 1.85, 0), room); import_gltf(PH + "Sofa_01/Sofa_01.gltf", sofaR)
sofaR.scale = (1.15, 1.15, 1.0)
tableR = empty("tableR", (0, 0.85, 0), room); tableR.rotation_euler = (0, 0, R(90))
import_gltf(PH + "modern_coffee_table_01/modern_coffee_table_01.gltf", tableR)
plantR = empty("plantR", (-1.55, 1.85, 0), room); import_gltf(PH + "potted_plant_01/potted_plant_01.gltf", plantR)
plantR2 = empty("plantR2", (1.6, 1.95, 0), room); plantR2.scale = (0.8, 0.8, 0.8); import_gltf(PH + "potted_plant_01/potted_plant_01.gltf", plantR2)
picR = empty("picR", (0.0, 2.24, 1.55), room); picR.scale = (1.6, 1.6, 1.6); import_gltf(PH + "fancy_picture_frame_01/fancy_picture_frame_01.gltf", picR)
picR2 = empty("picR2", (-0.9, 2.24, 1.35), room); import_gltf(PH + "fancy_picture_frame_01/fancy_picture_frame_01.gltf", picR2)
lamp_m = mat("lamp_shade", (1.0, 0.85, 0.6), 0.6, emit=2.5, emit_col=(1.0, 0.75, 0.45))
cyl("lamp_pole", 0.015, 1.5, (1.05, 1.9, 0.75), mat("lamp_pole_m", (0.1, 0.1, 0.1), 0.3, metal=0.8), parent=room)
cyl("lamp_shade", 0.18, 0.28, (1.05, 1.9, 1.55), lamp_m, parent=room)
cyl("lamp_base", 0.14, 0.03, (1.05, 1.9, 0.015), mat("lamp_base_m", (0.1, 0.1, 0.1), 0.3, metal=0.8), parent=room)
TABLE_Z = 0.395
vis(room, ROOM_SHOTS)

def fake_glass(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    out = N["Material Output"]; N.remove(N["Principled BSDF"])
    gl = N.new("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = 0.02
    tr = N.new("ShaderNodeBsdfTransparent")
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.15
    mx = N.new("ShaderNodeMixShader")
    L.new(P.math_n(N, L, "ADD", P.math_n(N, L, "MULTIPLY", lw.outputs["Facing"], 0.8), 0.14, clamp=True), mx.inputs[0])
    L.new(tr.outputs[0], mx.inputs[1]); L.new(gl.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0])
    return m
def water_mat(name):
    m = fake_glass(name); N = m.node_tree.nodes
    N["Transparent BSDF"].inputs["Color"].default_value = (0.82, 0.93, 1.0, 1)
    N["Glossy BSDF"].inputs["Color"].default_value = (0.85, 0.95, 1.0, 1)
    return m
GLR, GLH, WAT_H = 0.034, 0.115, 0.058                 # stakan radiusi, balandligi, suv (yarim stakan)
def glass_cup(name, parent):
    g = empty(name, (0, 0, 0), parent)
    bpy.ops.mesh.primitive_cylinder_add(vertices=72, radius=GLR, depth=GLH, location=(0, 0, GLH / 2))
    o = bpy.context.object; o.name = name + "_glass"
    bm_ = bmesh.new(); bm_.from_mesh(o.data)
    bmesh.ops.delete(bm_, geom=[f_ for f_ in bm_.faces if f_.normal.z > 0.9], context="FACES"); bm_.to_mesh(o.data); bm_.free()
    for p_ in o.data.polygons: p_.use_smooth = True
    so = o.modifiers.new("th", "SOLIDIFY"); so.thickness = 0.0022
    o.data.materials.append(bpy.data.materials.get("cup_glass") or fake_glass("cup_glass")); o.parent = g
    w_ = cyl(name + "_water", GLR - 0.0025, WAT_H, (0, 0, 0.004 + WAT_H / 2), bpy.data.materials.get("cup_water") or water_mat("cup_water"), verts=72)
    w_.parent = g
    cyl(name + "_base", GLR - 0.001, 0.004, (0, 0, 0.002), bpy.data.materials["cup_glass"], verts=72).parent = g
    return g
GLASS_T = Vector((0.16, 0.66, TABLE_Z))
gT_ = glass_cup("cup_table", None); gT_.location = GLASS_T
PILL_T = GLASS_T + Vector((-0.075, -0.035, 0.0047))
pill_tab = capsule("pill_table", 0.021, 0.0047, [pill_red, pill_white]); pill_tab.location = PILL_T
pill_tab.rotation_euler = (R(90), 0, R(-35))
for o in (gT_, pill_tab): vis(o, rng("glass"))

# ======================================================================
# 2) MEGAN
# ======================================================================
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
def A_(f):
    a = mc.load_action(f, True); sc.render.fps = 24; return a
STAND = (0.75, 1.05, 0.0); STAND_ROT = -12
mroot.location = STAND; mroot.rotation_euler = (0, 0, R(STAND_ROT))
def strip(arm, act, start, src=None, speed=1.0, blend=6, bout=6, repeat=1.0):
    s = mc.add_strip(arm, act, start, src=src, speed=speed, blend=blend, hold=False, repeat=repeat)
    s.blend_out = bout; s.use_auto_blend = False
    return s
mc.add_strip(meg, A_("Breathing_Idle.fbx"), -60, blend=0, repeat=6.0)
drink = A_("Drinking.fbx")
strip(meg, drink, DRINK1, blend=0, bout=10)
strip(meg, A_("Big_Stomach_Hit.fbx"), HIT - 12, src=(1, 43), speed=0.6, blend=4, bout=8)
strip(meg, drink, DRINK2, blend=6, bout=0)
headE = child_of_bone("meg_head", meg, "Head")
hipsE = child_of_bone("meg_hips", meg, "Hips")
sp2E = child_of_bone("meg_spine2", meg, "Spine2")
# o'ng qo'l ko'krakka (IK, faqat ko'krak kadrlarida)
chestHand = empty("chestHand", (0.02, 0.04, 0.16), sp2E)
ik = meg.pose.bones["mixamorig:RightForeArm"].constraints.new("IK")
ik.target = chestHand; ik.use_tail = True; ik.chain_count = 2
for f, v in ((1, 0.0), (HIT - 8, 0.0), (HIT, 1.0), (XB1, 1.0), (XB1 + 1, 0.0)):
    ik.influence = v; ik.keyframe_insert("influence", frame=f)
# kapsula chap qo'lda (barmoqlar uchida), POP da og'izga kiradi
lhE = child_of_bone("meg_lhand", meg, "LeftHand")
pill_hand = capsule("pill_hand", 0.021, 0.0047, [pill_red, pill_white]); pill_hand.parent = lhE
pill_hand.location = (0.0, 0.105, 0.025); pill_hand.rotation_euler = (0, R(90), 0)
vis(pill_hand, [(1, POP)])
# stakan chap qo'lda (oxirgi kadr)
sc.frame_set(DRINK2 + 80)
_mouth = lhE.matrix_world.inverted() @ (headE.matrix_world @ Vector((0, 0.02, 0.1)))
_grip = Vector((0.0, 0.08, 0.035)); _ax = (_mouth - _grip).normalized()
cupH = empty("cupH", tuple(_mouth - _ax * 0.068), lhE)
cupH.rotation_mode = "QUATERNION"; cupH.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(_ax)
cup_hand = glass_cup("cup_hand", cupH); cup_hand.location = (0, 0, -GLH / 2)
vis(cupH, rng("drink"))

# ---- rentgen nusxa + organlar (Spine2 fazosiga bog'langan, Hips koordinatasida: X chap, Y tepa, Z old) ----
xray_body = P.xray_material("xray_body", col=(0.35, 0.75, 1.0), strength=1.2, base=0.012)
ghosts = []
for o in mmeshes:
    g = o.copy(); g.name = o.name + "_xray"; sc.collection.objects.link(g)
    g.animation_data_clear()
    for slot in g.material_slots: slot.link = "OBJECT"; slot.material = xray_body
    ghosts.append(g)
for g in ghosts: vis(g, X_SHOTS, recursive=False)
for o in mmeshes: vis(o, MEG_ON, recursive=False)
org = empty("organs", (0, -0.313, 0), sp2E)
def organ_mat(name, col, emit=0.35, transp=0.5):
    m = mat(name, col, 0.3, sss=0.4, sss_scale=0.005, coat=0.8, emit=emit)
    nm = m.node_tree.nodes; L_ = m.node_tree.links; b = nm["Principled BSDF"]
    lw = nm.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.4
    mm_ = nm.new("ShaderNodeMath"); mm_.operation = "MULTIPLY"; mm_.inputs[1].default_value = emit * 2.5
    L_.new(lw.outputs["Facing"], mm_.inputs[0])
    burn = value_node(m, "burn", 0.0)
    c2 = nm.new("ShaderNodeMix"); c2.data_type = "RGBA"; L_.new(burn, c2.inputs["Factor"])
    c2.inputs[6].default_value = (*col, 1); c2.inputs[7].default_value = (1.0, 0.18, 0.02, 1)
    L_.new(c2.outputs[2], b.inputs["Base Color"]); L_.new(c2.outputs[2], b.inputs["Emission Color"])
    boost = P.math_n(nm, L_, "ADD", 1.0, P.math_n(nm, L_, "MULTIPLY", burn, 5.0))
    L_.new(P.math_n(nm, L_, "MULTIPLY", mm_.outputs[0], boost), b.inputs["Emission Strength"])
    tr = nm.new("ShaderNodeBsdfTransparent"); mx = nm.new("ShaderNodeMixShader"); mx.inputs[0].default_value = transp
    L_.new(b.outputs[0], mx.inputs[1]); L_.new(tr.outputs[0], mx.inputs[2])
    L_.new(mx.outputs[0], nm["Material Output"].inputs["Surface"])
    return m
eso_m = organ_mat("eso_m", (0.9, 0.45, 0.45), emit=0.4, transp=0.7)
sto_m = organ_mat("sto_m", (0.9, 0.5, 0.48), emit=0.35, transp=0.6)
ESO = [(0.0, 0.565, 0.085), (0.0, 0.535, 0.035), (0.0, 0.495, 0.012), (0.0, 0.44, 0.01), (0.005, 0.38, 0.025),
       (0.015, 0.33, 0.035), (0.03, 0.295, 0.045)]
STO = [(0.03, 0.295, 0.045), (0.06, 0.275, 0.055), (0.075, 0.235, 0.06), (0.065, 0.19, 0.065), (0.03, 0.17, 0.065),
       (-0.01, 0.175, 0.06), (-0.035, 0.185, 0.055)]
eso_pts = catmull(ESO, 0.004)
eso = P.tube("esophagus", eso_pts, 0.0085, eso_m, org)
sto_pts = catmull(STO, 0.008)
sto_tp = [0.3 + 0.7 * math.sin(math.pi * min(1.0, max(0.0, i / (len(sto_pts) - 1)))) ** 0.6 for i in range(len(sto_pts))]
sto = P.tube("stomach", sto_pts, 0.042, sto_m, org, taper=sto_tp)
tg = P.tube_group()
for n in tg.nodes:
    if n.bl_idname == "GeometryNodeResampleCurve": n.inputs["Count"].default_value = 220
    if n.bl_idname == "GeometryNodeCurvePrimitiveCircle": n.inputs["Resolution"].default_value = 28
# kapsula qizilo'ngach bo'ylab: og'izdan tushib, o'rtasida (aorta yoyi) to'xtaydi
xpill_m = glow_mat("xpill_glow", (1.0, 0.95, 0.85), 4.0)
xpill = capsule("xpill", 0.03, 0.0068, [glow_mat("xpill_red", (1.0, 0.08, 0.05), 5.0), xpill_m], parent=org)
cum = [0.0]
for a, b_ in zip(eso_pts, eso_pts[1:]): cum.append(cum[-1] + (b_ - a).length)
def eso_at(s):
    s = max(0.0, min(cum[-1], s))
    for i in range(1, len(cum)):
        if cum[i] >= s:
            t = (s - cum[i - 1]) / max(1e-9, cum[i] - cum[i - 1])
            return eso_pts[i - 1].lerp(eso_pts[i], t), (eso_pts[i] - eso_pts[i - 1]).normalized()
    return eso_pts[-1], (eso_pts[-1] - eso_pts[-2]).normalized()
S_STOP = cum[-1] * 0.48
for f in range(XP0 - 2, XP1 + 2):
    t = min(1.0, max(0.0, (f - XP0 + 6) / 58.0)); t = 1 - (1 - t) ** 2.4
    p, tan = eso_at(0.02 + (S_STOP - 0.02) * t)
    q = Vector((0, 0, 1)).rotation_difference(tan)
    xpill.location = p; xpill.keyframe_insert("location", frame=f)
    xpill.rotation_mode = "QUATERNION"; xpill.rotation_quaternion = q; xpill.keyframe_insert("rotation_quaternion", frame=f)
P_STOP, _ = eso_at(S_STOP)
vis(xpill, rng("xpill"))
# kuygan joy (xburn): qip-qizil yonayotgan dog'
hot = sphere("xhot", 0.011, tuple(P_STOP + Vector((0, 0, 0.003))), glow_mat("xhot_m", (1.0, 0.12, 0.02), 2.5, alpha=0.85), scale=(1, 1.9, 1), sub=3, parent=org, world=False)
vis(org, X_SHOTS)
vis(hot, rng("xburn"), recursive=False); vis(xpill, rng("xpill"), recursive=False)
val_key(eso_m, "burn", 1, 0.0); val_key(eso_m, "burn", XB0, 0.0); val_key(eso_m, "burn", XB0 + 5, 0.85); val_key(eso_m, "burn", XB1, 1.0)
for f in range(XB0, XB1 + 1, 6):                 # yurak urishidek og'riq impulslari
    hot.scale = (1.4, 2.6, 1.4); hot.keyframe_insert("scale", frame=f)
    hot.scale = (1.0, 1.9, 1.0); hot.keyframe_insert("scale", frame=f + 3)

# ======================================================================
# 3) QIZILO'NGACH ICHI (0,-60,0): burmali tunnel (o'qi Z), ulkan kapsula, yara
# ======================================================================
TUN = Vector((0, -60, 0))
tun = empty("tun", tuple(TUN))
TR = 1.0; TZ0, TZ1 = -16.0, 9.0
def t_center(z): return Vector((0.12 * math.sin(0.23 * z + 0.4), 0.09 * math.sin(0.31 * z + 1.1), z))
def t_radius(a, z):
    return TR * (1 + 0.085 * math.sin(6 * a + 0.55 * math.sin(0.6 * z)) + 0.035 * math.sin(13 * a + 1.4 * z + 0.4)
                 + 0.025 * math.sin(3 * a - 0.9 * z + 2.0) + 0.04 * math.sin(0.8 * z + 0.3))
NA, DZ = 144, 0.04
NZ = int((TZ1 - TZ0) / DZ)
CONT = t_center(0.0) + Vector((t_radius(0.0, 0.0), 0, 0))      # kapsula yopishadigan devor nuqtasi (+X tomon, z=0)
verts = []; ulc = []
for j in range(NZ + 1):
    z = TZ0 + j * DZ; c = t_center(z)
    for i in range(NA):
        a = 2 * math.pi * i / NA
        p = c + Vector((math.cos(a), math.sin(a), 0)) * t_radius(a, z)
        verts.append(tuple(p))
faces = []
for j in range(NZ):
    for i in range(NA):
        i2 = (i + 1) % NA
        faces.append((j * NA + i, (j + 1) * NA + i, (j + 1) * NA + i2, j * NA + i2))   # normal ichkariga
tme = bpy.data.meshes.new("tunnel"); tme.from_pydata(verts, [], faces); tme.update()
tunnel = bpy.data.objects.new("tunnel", tme); sc.collection.objects.link(tunnel); tunnel.parent = tun
for p_ in tme.polygons: p_.use_smooth = True
# yara (krater) shape key: kontakt nuqtasi atrofida devor tashqariga botadi, chetida bo'rtiq
tunnel.shape_key_add(name="Basis")
uk = tunnel.shape_key_add(name="ulcer", from_mix=False); uk.value = 0.0
UR = 0.42
for k, v in enumerate(verts):
    p = Vector(v); d = (p - CONT).length
    if d < UR * 1.35:
        c = t_center(p.z); radial = (p - c); radial.z = 0; radial.normalize()
        q = d / UR
        dep = 0.16 * max(0.0, 1 - q * q) ** 1.5 - 0.035 * math.exp(-((q - 1.0) / 0.18) ** 2)
        dep *= 1 + 0.25 * math.sin(p.z * 31 + p.y * 17)
        uk.data[k].co = tuple(p + radial * dep)
def wall_material():
    m = bpy.data.materials.new("eso_wall"); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    b = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord"); obj = tc.outputs["Object"]
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2.2; nz.inputs["Detail"].default_value = 6; L.new(obj, nz.inputs[0])
    cr = N.new("ShaderNodeValToRGB"); L.new(nz.outputs["Fac"], cr.inputs[0])
    cr.color_ramp.elements[0].color = (0.6, 0.16, 0.16, 1); cr.color_ramp.elements[1].color = (0.95, 0.5, 0.46, 1)
    vn = N.new("ShaderNodeTexNoise"); vn.inputs["Scale"].default_value = 1.4; vn.inputs["Distortion"].default_value = 0.8; L.new(obj, vn.inputs[0])
    vr = N.new("ShaderNodeMapRange"); L.new(vn.outputs["Fac"], vr.inputs["Value"]); vr.inputs["From Min"].default_value = 0.48; vr.inputs["From Max"].default_value = 0.5
    vr2 = N.new("ShaderNodeMapRange"); L.new(vn.outputs["Fac"], vr2.inputs["Value"]); vr2.inputs["From Min"].default_value = 0.52; vr2.inputs["From Max"].default_value = 0.5
    vein = P.math_n(N, L, "MULTIPLY", vr.outputs[0], vr2.outputs[0])
    c1 = N.new("ShaderNodeMix"); c1.data_type = "RGBA"; L.new(vein, c1.inputs["Factor"]); L.new(cr.outputs[0], c1.inputs[6])
    c1.inputs[7].default_value = (0.38, 0.02, 0.05, 1)
    # kimyoviy dog' (sariq) va yara (qip-qizil) — kontakt nuqtasigacha masofa
    dist = P.math_n(N, L, "DISTANCE", obj, tuple(CONT), vec=True)
    wob = N.new("ShaderNodeTexNoise"); wob.inputs["Scale"].default_value = 6.0; L.new(obj, wob.inputs[0])
    dist = P.math_n(N, L, "ADD", dist, P.math_n(N, L, "MULTIPLY", P.math_n(N, L, "SUBTRACT", wob.outputs["Fac"], 0.5), 0.25))
    srad = value_node(m, "srad", 0.0); urad = value_node(m, "urad", 0.0); throb = value_node(m, "throb", 0.0)
    smask = P.math_n(N, L, "MULTIPLY", P.math_n(N, L, "SUBTRACT", srad, dist), 6.0, clamp=True)
    umask = P.math_n(N, L, "MULTIPLY", P.math_n(N, L, "SUBTRACT", urad, dist), 10.0, clamp=True)
    c2 = N.new("ShaderNodeMix"); c2.data_type = "RGBA"; L.new(smask, c2.inputs["Factor"]); L.new(c1.outputs[2], c2.inputs[6])
    c2.inputs[7].default_value = (0.85, 0.55, 0.06, 1)
    c3 = N.new("ShaderNodeMix"); c3.data_type = "RGBA"; L.new(umask, c3.inputs["Factor"]); L.new(c2.outputs[2], c3.inputs[6])
    c3.inputs[7].default_value = (0.42, 0.01, 0.01, 1)
    L.new(c3.outputs[2], b.inputs["Base Color"])
    em = N.new("ShaderNodeMix"); em.data_type = "RGBA"; L.new(umask, em.inputs["Factor"])
    em.inputs[6].default_value = (1.0, 0.65, 0.08, 1); em.inputs[7].default_value = (1.0, 0.06, 0.01, 1)
    L.new(em.outputs[2], b.inputs["Emission Color"])
    L.new(P.math_n(N, L, "ADD", P.math_n(N, L, "MULTIPLY", smask, 0.3), P.math_n(N, L, "MULTIPLY", umask, throb)), b.inputs["Emission Strength"])
    b.inputs["Roughness"].default_value = 0.28; b.inputs["Coat Weight"].default_value = 1.0; b.inputs["Coat Roughness"].default_value = 0.03
    b.inputs["Subsurface Weight"].default_value = 0.3; b.inputs["Subsurface Scale"].default_value = 0.03
    b.inputs["Subsurface Radius"].default_value = (1.0, 0.3, 0.2)
    bn = N.new("ShaderNodeTexNoise"); bn.inputs["Scale"].default_value = 26; bn.inputs["Detail"].default_value = 8; L.new(obj, bn.inputs[0])
    raw = P.math_n(N, L, "MULTIPLY", umask, 2.5)
    bmp = N.new("ShaderNodeBump"); bmp.inputs["Distance"].default_value = 0.01
    L.new(P.math_n(N, L, "ADD", 0.25, raw), bmp.inputs["Strength"])
    L.new(bn.outputs["Fac"], bmp.inputs["Height"]); L.new(bmp.outputs[0], b.inputs["Normal"])
    return m
wall_m = wall_material(); tme.materials.append(wall_m)
# oshqozon nuri (pastda): yashil porlash
glowd = plane("sto_glow", (2.6, 2.6), (0, 0, 0), glow_mat("sto_glow_m", (0.35, 1.0, 0.15), 1.0)); glowd.parent = tun
glowd.location = tuple(t_center(TZ0 + 0.6))
# ulkan kapsula (1.0 m) + ichidagi kukun
PL, PR = 1.0, 0.235
shell_r = shell_material("tshell_red", (0.72, 0.02, 0.03)); shell_w = shell_material("tshell_white", (0.93, 0.9, 0.84))
tpill = empty("tpill", (0, 0, 0), tun)
tp_shell = capsule("tpill_shell", PL, PR, [shell_r, shell_w], seg=64, rings=32, parent=tpill)
powder_m = powder_material("powder")
tp_core = capsule("tpill_core", PL * 0.95, PR * 0.9, [powder_m], seg=48, rings=24, parent=tpill)
PSTICK = CONT + Vector((-(PR + 0.035), 0.0, 0.05))
tpill.rotation_mode = "XYZ"
for f, p, rot in ((SL0 - 2, t_center(7.4) + Vector((0, 0, 0)), (6, -4, 0)), (SL0 + 30, t_center(4.3), (-5, 6, 70)),
                  (SL1, t_center(1.45) + Vector((0.12, 0, 0)), (4, -8, 150)), (STICK - 10, PSTICK + Vector((-0.1, 0.0, 0.35)), (0, -10, 190)),
                  (STICK, PSTICK, (0, -14, 200)), (STICK + 3, PSTICK + Vector((0.012, 0, -0.02)), (0, -15, 200)),
                  (STICK + 8, PSTICK, (0, -14, 200))):
    key(tpill, f, loc=tuple(p), rot=rot)
for fc in fcurves(tpill):
    for k in fc.keyframe_points:
        if STICK - 10 <= k.co.x <= STICK: k.interpolation = "QUAD"; k.easing = "EASE_IN"
vis(tpill, [(SL0, ME1)])
for m_ in (shell_r, shell_w):
    val_key(m_, "eat", 1, 0.0); val_key(m_, "eat", ME0 + 2, 0.0); val_key(m_, "eat", ME1, 0.62)
val_key(powder_m, "glow", 1, 0.0); val_key(powder_m, "glow", ME0 + 4, 0.0); val_key(powder_m, "glow", ME1, 1.6)
val_key(wall_m, "srad", 1, 0.0); val_key(wall_m, "srad", STICK + 2, 0.0); val_key(wall_m, "srad", ME0, 0.12); val_key(wall_m, "srad", ME1, 0.7)
val_key(wall_m, "srad", UL0, 0.6)
val_key(wall_m, "urad", 1, 0.0); val_key(wall_m, "urad", UL0 - 1, 0.0); val_key(wall_m, "urad", UL0, 0.3); val_key(wall_m, "urad", UL1, 0.42)
uk.value = 0.0; uk.keyframe_insert("value", frame=1); uk.keyframe_insert("value", frame=UL0 - 1)
uk.value = 0.6; uk.keyframe_insert("value", frame=UL0); uk.value = 1.0; uk.keyframe_insert("value", frame=UL1)
for f in range(UL0, UL1 + 2, 8):                  # yara "urib" turadi (og'riq)
    val_key(wall_m, "throb", f, 2.2); val_key(wall_m, "throb", f + 4, 0.6)
# erish: pufakchalar va sariq kimyoviy bulut (kapsuladan devor bo'ylab yoyiladi)
rt = random.Random(21)
fizz_m = glow_mat("fizz", (1.0, 0.85, 0.4), 1.5, alpha=0.6)
chem_m = glow_mat("chem_cloud", (1.0, 0.62, 0.05), 2.2, alpha=0.5)
for i in range(70):
    o = sphere(f"fizz{i}", rt.uniform(0.008, 0.022), (0, 0, 0), fizz_m, sub=2, parent=tun, world=False)
    t0 = rt.randint(ME0, ME1 - 6); u = rt.uniform(-0.45, 0.45); a = rt.uniform(-1.6, 1.6)
    p0 = PSTICK + Vector((PR * 0.9 * math.cos(a) * -1, PR * 0.9 * math.sin(a), u))
    key(o, 1, loc=tuple(p0), scale=(0.01,) * 3); key(o, t0 - 1, loc=tuple(p0), scale=(0.01,) * 3); key(o, t0, loc=tuple(p0), scale=(1, 1, 1))
    key(o, t0 + 14, loc=tuple(p0 + Vector((rt.uniform(-0.12, 0.02), rt.uniform(-0.08, 0.08), 0.25 + rt.uniform(0, 0.2)))), scale=(1, 1, 1))
    key(o, t0 + 15, scale=(0.01,) * 3)
    interp(o, "LINEAR", "location")
for i in range(46):
    o = sphere(f"chem{i}", rt.uniform(0.03, 0.07), (0, 0, 0), chem_m, sub=2, parent=tun, world=False)
    t0 = rt.randint(ME0 + 4, ME1 - 4); ang = rt.uniform(0, 2 * math.pi)
    d0 = Vector((0, math.cos(ang), math.sin(ang) * 1.3))
    p0 = CONT + Vector((-0.06, 0, 0)) + d0 * 0.15
    p1 = CONT + Vector((-0.05, 0, 0)) + d0 * rt.uniform(0.45, 0.8)
    key(o, 1, loc=tuple(p0), scale=(0.01,) * 3); key(o, t0 - 1, loc=tuple(p0), scale=(0.01,) * 3)
    key(o, t0, loc=tuple(p0), scale=(1, 1, 0.5)); key(o, ME1 + 1, loc=tuple(p1), scale=(1.4, 1.4, 0.6))
    interp(o, "LINEAR", "location")
# tunnel ichida suzib yurgan shilliq tomchilari (chuqurlik hissi)
muc_m = mat("mucus_drop", (0.95, 0.85, 0.8), 0.05, coat=1.0, alpha=0.35)
for i in range(60):
    z = rt.uniform(-6, 6); a = rt.uniform(0, 2 * math.pi); rr = rt.uniform(0.2, 0.75)
    o = sphere(f"mdrop{i}", rt.uniform(0.01, 0.03), tuple(t_center(z) + Vector((math.cos(a) * rr, math.sin(a) * rr, 0))), muc_m, sub=2, parent=tun, world=False)
    key(o, SL0, loc=tuple(o.location)); key(o, UL1, loc=tuple(Vector(o.location) + Vector((0, 0, -0.5))))
    interp(o, "LINEAR", "location")
vis(tun, TUN_SHOTS)
vis(tpill, [(SL0, ME1)])          # bolaga alohida vis otadan keyin (tuzoq)

# ======================================================================
# 4) DEVOR KESIMI (60,0,0): mushak, shilliq osti, hujayralar, ko'k shilliq qavat, erigan dori bo'lagi
# ======================================================================
def gel_material(name, glow0=0.08):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    b = N["Principled BSDF"]; out = N["Material Output"]
    b.inputs["Base Color"].default_value = (0.45, 0.72, 1.0, 1); b.inputs["Roughness"].default_value = 0.06
    b.inputs["Coat Weight"].default_value = 1.0; b.inputs["Coat Roughness"].default_value = 0.02
    glow = value_node(m, "glow", glow0); flash = value_node(m, "flash", 0.0); sweep = value_node(m, "sweep", 10.0)
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.35
    tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sep.inputs[0])
    sw = P.math_n(N, L, "MULTIPLY", P.math_n(N, L, "SUBTRACT", sweep, sep.outputs[0]), 2.0, clamp=True)
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 14; L.new(tc.outputs["Object"], nz.inputs[0])
    e = P.math_n(N, L, "MULTIPLY", P.math_n(N, L, "ADD", P.math_n(N, L, "MULTIPLY", lw.outputs["Facing"], 1.5), P.math_n(N, L, "MULTIPLY", nz.outputs["Fac"], 0.6)),
                 P.math_n(N, L, "ADD", P.math_n(N, L, "MULTIPLY", glow, sw), flash))
    b.inputs["Emission Color"].default_value = (0.2, 0.6, 1.0, 1); L.new(e, b.inputs["Emission Strength"])
    bmp = N.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = 0.3; L.new(nz.outputs["Fac"], bmp.inputs["Height"]); L.new(bmp.outputs[0], b.inputs["Normal"])
    tr = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader")
    a_ = value_node(m, "alpha", 0.45)
    L.new(P.math_n(N, L, "SUBTRACT", 1.0, P.math_n(N, L, "ADD", a_, P.math_n(N, L, "MULTIPLY", lw.outputs["Facing"], 0.3)), clamp=True), mx.inputs[0])
    L.new(b.outputs[0], mx.inputs[1]); L.new(tr.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs["Surface"])
    return m
def striated(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; b = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord"); wv = N.new("ShaderNodeTexWave"); wv.bands_direction = "Y"
    wv.inputs["Scale"].default_value = 9.0; wv.inputs["Distortion"].default_value = 4.0; wv.inputs["Detail"].default_value = 4
    L.new(tc.outputs["Object"], wv.inputs["Vector"])
    cr = N.new("ShaderNodeValToRGB"); L.new(wv.outputs["Fac"], cr.inputs[0])
    cr.color_ramp.elements[0].color = (0.45, 0.06, 0.06, 1); cr.color_ramp.elements[1].color = (0.8, 0.25, 0.22, 1)
    L.new(cr.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.45
    b.inputs["Subsurface Weight"].default_value = 0.3; b.inputs["Subsurface Scale"].default_value = 0.02
    b.inputs["Coat Weight"].default_value = 0.4
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.5; L.new(wv.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs[0], b.inputs["Normal"])
    return m
SEC = Vector((60, 0, 0))
sec = empty("sec", tuple(SEC))
SX, SY = 1.3, 0.65
Z_MUS, Z_SUB, Z_CELL0, Z_CELLT, Z_GEL = 0.32, 0.48, 0.48, 0.78, 0.98
box("sec_muscle", (2 * SX, 2 * SY, Z_MUS), tuple(SEC + Vector((0, 0, Z_MUS / 2))), striated("muscle"), parent=sec)
sub_m = mat("submucosa", (0.92, 0.66, 0.6), 0.5, sss=0.4, sss_scale=0.02, coat=0.3)
box("sec_sub", (2 * SX, 2 * SY, Z_SUB - Z_MUS), tuple(SEC + Vector((0, 0, (Z_MUS + Z_SUB) / 2))), sub_m, parent=sec)
vess_m = mat("vessel", (0.55, 0.02, 0.03), 0.3, coat=0.8, sss=0.3, sss_scale=0.01)
rv = random.Random(4)
for j in range(4):
    zc = Z_MUS + 0.04 + j * 0.035
    pts = [(-SX + k * 0.26, -SY + 0.02 + rv.uniform(0, 0.25), zc + rv.uniform(-0.02, 0.02)) for k in range(11)]
    P.tube(f"vessel{j}", pts, rv.uniform(0.012, 0.02), vess_m, sec)
def cell_material():
    """hujayra: yadroli; "burn" bilan markazdan (dori ostidan) chetga qarab qorayib kuyadi"""
    m = bpy.data.materials.new("cell"); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; b = N["Principled BSDF"]
    oi = N.new("ShaderNodeObjectInfo")
    burn = value_node(m, "burn", 0.0)
    sx = N.new("ShaderNodeSeparateXYZ"); L.new(oi.outputs["Location"], sx.inputs[0])
    dx = P.math_n(N, L, "ABSOLUTE", P.math_n(N, L, "SUBTRACT", sx.outputs[0], SEC.x))
    bf = P.math_n(N, L, "SUBTRACT", P.math_n(N, L, "SUBTRACT", P.math_n(N, L, "MULTIPLY", burn, 2.0), P.math_n(N, L, "MULTIPLY", dx, 0.9)),
                  P.math_n(N, L, "MULTIPLY", oi.outputs["Random"], 0.35), clamp=True)
    c0 = N.new("ShaderNodeMix"); c0.data_type = "RGBA"; L.new(oi.outputs["Random"], c0.inputs["Factor"])
    c0.inputs[6].default_value = (0.9, 0.42, 0.42, 1); c0.inputs[7].default_value = (0.82, 0.32, 0.38, 1)
    c1 = N.new("ShaderNodeMix"); c1.data_type = "RGBA"; L.new(bf, c1.inputs["Factor"]); L.new(c0.outputs[2], c1.inputs[6])
    c1.inputs[7].default_value = (0.12, 0.02, 0.015, 1)
    tcn = N.new("ShaderNodeTexCoord")
    nd = P.math_n(N, L, "DISTANCE", tcn.outputs["Object"], (0.0, -0.065, -0.03), vec=True)
    nuc = N.new("ShaderNodeMapRange"); L.new(nd, nuc.inputs["Value"]); nuc.inputs["From Min"].default_value = 0.04
    nuc.inputs["From Max"].default_value = 0.03; nuc.interpolation_type = "SMOOTHSTEP"
    c2 = N.new("ShaderNodeMix"); c2.data_type = "RGBA"; L.new(P.math_n(N, L, "MULTIPLY", nuc.outputs[0], P.math_n(N, L, "SUBTRACT", 1.0, bf)), c2.inputs["Factor"])
    L.new(c1.outputs[2], c2.inputs[6]); c2.inputs[7].default_value = (0.3, 0.08, 0.4, 1)
    L.new(c2.outputs[2], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.4; b.inputs["Coat Weight"].default_value = 0.3
    b.inputs["Subsurface Weight"].default_value = 0.4; b.inputs["Subsurface Scale"].default_value = 0.004
    b.inputs["Subsurface Radius"].default_value = (1.0, 0.4, 0.3)
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.4
    b.inputs["Emission Color"].default_value = (1.0, 0.12, 0.02, 1)
    L.new(P.math_n(N, L, "MULTIPLY", P.math_n(N, L, "MULTIPLY", bf, P.math_n(N, L, "SUBTRACT", 1.0, bf)), P.math_n(N, L, "ADD", P.math_n(N, L, "MULTIPLY", lw.outputs["Facing"], 14.0), 1.0)), b.inputs["Emission Strength"])
    tc = N.new("ShaderNodeTexCoord"); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 18; L.new(tc.outputs["Object"], nz.inputs[0])
    bp = N.new("ShaderNodeBump"); L.new(P.math_n(N, L, "MULTIPLY", nz.outputs["Fac"], P.math_n(N, L, "ADD", 0.2, bf)), bp.inputs["Height"])
    bp.inputs["Strength"].default_value = 0.6; L.new(bp.outputs[0], b.inputs["Normal"])
    return m
cell_m = cell_material()
bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 0))
cmesh_o = bpy.context.object; CW = 0.13
for v in cmesh_o.data.vertices:
    v.co.x *= CW * 0.95; v.co.y *= CW * 0.95; v.co.z *= (Z_CELLT - Z_CELL0)
bm_ = bmesh.new(); bm_.from_mesh(cmesh_o.data)
bmesh.ops.bevel(bm_, geom=list(bm_.edges), offset=0.02, segments=4, affect="EDGES", profile=0.5)
bm_.to_mesh(cmesh_o.data); bm_.free()
for p_ in cmesh_o.data.polygons: p_.use_smooth = True
cmesh = cmesh_o.data; cmesh.materials.append(cell_m); bpy.data.objects.remove(cmesh_o)
rcell = random.Random(8)
NX, NY = 20, 10
ZC = (Z_CELL0 + Z_CELLT) / 2
cells = []
for j in range(NY):
    for i in range(NX):
        x = -SX + CW * (i + 0.5); y = -SY + CW * (j + 0.5)
        o = bpy.data.objects.new(f"cell_{i}_{j}", cmesh); sc.collection.objects.link(o); o.parent = sec
        o.location = (x + rcell.uniform(-0.004, 0.004), y + rcell.uniform(-0.004, 0.004), ZC)
        o.rotation_euler = (0, 0, rcell.uniform(-0.05, 0.05)); cells.append(o)
# kuygan hujayralar cho'kadi/kichrayadi (markazdan chetga)
for o in cells:
    x = o.location.x; t_i = ER0 + 14 + int(abs(x) * 28 + rcell.uniform(0, 10))
    sq = rcell.uniform(0.35, 0.7) if abs(x) < 0.9 else 1.0
    key(o, 1, loc=tuple(o.location), scale=(1, 1, 1)); key(o, min(t_i, ER1 - 6), loc=tuple(o.location), scale=(1, 1, 1))
    key(o, ER1, loc=(o.location.x, o.location.y, ZC - (1 - sq) * 0.13), scale=(0.8 + 0.2 * sq, 0.8 + 0.2 * sq, sq))
val_key(cell_m, "burn", 1, 0.0); val_key(cell_m, "burn", ER0 + 8, 0.0); val_key(cell_m, "burn", ER1, 1.25)
# shilliq qavat (ko'k gel): dori ostida chuqur yemiriladi (shape key "erode")
def gel_slab(name, nx=104, ny=52):
    vs = []; fs = []
    for j in range(ny + 1):
        for i in range(nx + 1):
            vs.append((-SX + 2 * SX * i / nx, -SY + 2 * SY * j / ny, Z_GEL))
    nt = len(vs)
    for j in range(ny + 1):
        for i in range(nx + 1):
            vs.append((-SX + 2 * SX * i / nx, -SY + 2 * SY * j / ny, Z_CELLT - 0.07))
    I_ = lambda i, j, b=0: b * nt + j * (nx + 1) + i
    for j in range(ny):
        for i in range(nx):
            fs.append((I_(i, j), I_(i + 1, j), I_(i + 1, j + 1), I_(i, j + 1)))
            fs.append((I_(i, j + 1, 1), I_(i + 1, j + 1, 1), I_(i + 1, j, 1), I_(i, j, 1)))
    for i in range(nx):
        fs.append((I_(i, 0, 1), I_(i + 1, 0, 1), I_(i + 1, 0), I_(i, 0)))
        fs.append((I_(i, ny), I_(i + 1, ny), I_(i + 1, ny, 1), I_(i, ny, 1)))
    for j in range(ny):
        fs.append((I_(0, j), I_(0, j + 1), I_(0, j + 1, 1), I_(0, j, 1)))
        fs.append((I_(nx, j, 1), I_(nx, j + 1, 1), I_(nx, j + 1), I_(nx, j)))
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.update()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    for p_ in me.polygons: p_.use_smooth = True
    o.shape_key_add(name="Basis")
    er = o.shape_key_add(name="erode", from_mix=False); er.value = 0.0
    rr_ = random.Random(2)
    pits = [(rr_.gauss(0, 0.45), rr_.uniform(-SY, SY), rr_.uniform(0.05, 0.16), rr_.uniform(0.04, 0.09)) for _ in range(30)]
    for k in range(nt):
        x, y, z = vs[k]
        d = 0.02 + 0.13 * math.exp(-(x / 0.55) ** 2) + 0.015 * math.sin(x * 7.0) * math.cos(y * 6.0)
        for px, py, pr, pd in pits:
            q = math.hypot(x - px, y - py)
            if q < pr: d += pd * (1 - (q / pr) ** 2)
        er.data[k].co.z = max(Z_CELLT - 0.06, z - d)
    return o
gel = gel_slab("sec_gel"); gel.parent = sec
gel_m = gel_material("sec_gel_m", 0.6); gel_m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.2, 0.5, 1.0, 1)
val_key(gel_m, "alpha", 1, 0.22); gel.data.materials.append(gel_m)
erk = gel.data.shape_keys.key_blocks["erode"]
for f, v in ((1, 0.0), (CH0 + 10, 0.0), (CH1, 0.12), (ER1 - 4, 1.0)):
    erk.value = v; erk.keyframe_insert("value", frame=f)
val_key(gel_m, "glow", 1, 0.6); val_key(gel_m, "glow", ER0, 0.6); val_key(gel_m, "glow", ER1, 0.12)
# erigan dori bo'lagi (kukun), gel ustida; gel yemirilgan sari cho'kadi
bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 0))
chunk = bpy.context.object; chunk.name = "sec_pill"
for v in chunk.data.vertices: v.co.x *= 0.62; v.co.y *= 0.4; v.co.z *= 0.2
bm_ = bmesh.new(); bm_.from_mesh(chunk.data)
bmesh.ops.subdivide_edges(bm_, edges=list(bm_.edges), cuts=10, use_grid_fill=True)
bm_.to_mesh(chunk.data); bm_.free()
for v in chunk.data.vertices:                      # yumaloqlash + g'adir-budur
    c = v.co; n = c.normalized()
    c.z *= 1.0 - 0.35 * (abs(c.x) / 0.5) ** 4
    c += n * 0.03 * math.sin(c.x * 23 + c.y * 17) * math.cos(c.z * 29)
for p_ in chunk.data.polygons: p_.use_smooth = True
sd = chunk.modifiers.new("sub", "SUBSURF"); sd.levels = 1; sd.render_levels = 2
chunk_m = powder_material("powder_sec"); val_key(chunk_m, "glow", 1, 0.5)
chunk.data.materials.append(chunk_m); chunk.parent = sec
for f, z in ((1, Z_GEL + 0.06), (ER0, Z_GEL + 0.05), (ER1, Z_GEL - 0.06)):
    key(chunk, f, loc=(0.0, -0.3, z), rot=(0, 3, 4))
# zaharli zarralar: dori ostidan gel orqali hujayralarga sizib tushadi
tox_m = glow_mat("tox", (1.0, 0.6, 0.05), 3.0, alpha=0.85)
rtx = random.Random(31)
for i in range(150):
    o = sphere(f"tox{i}", rtx.uniform(0.008, 0.02), (0, 0, 0), tox_m, sub=2, parent=sec, world=False)
    t0 = rtx.randint(CH0 - 6, ER1 - 30)
    x0 = rtx.gauss(0, 0.24); y0 = rtx.uniform(-0.6, 0.0)
    z0 = Z_GEL + 0.02; z1 = Z_CELLT - 0.05 + rtx.uniform(-0.05, 0.03)
    n_ = int((z0 - z1) / rtx.uniform(0.004, 0.007))
    key(o, 1, loc=(x0, y0, z0), scale=(0.01,) * 3); key(o, t0 - 1, loc=(x0, y0, z0), scale=(0.01,) * 3)
    key(o, t0, loc=(x0, y0, z0), scale=(1, 1, 1.6))
    key(o, t0 + n_, loc=(x0 + rtx.uniform(-0.05, 0.05), y0, z1), scale=(1, 1, 1.6))
    key(o, t0 + n_ + 8, loc=(x0, y0, z1 - 0.03), scale=(0.01,) * 3)
    interp(o, "LINEAR", "location")
bg_m = mat("sec_bg", (0.0, 0.0, 0.0), 1.0, emit=0.22, emit_col=(0.35, 0.18, 0.03))
plane("sec_bg", (24, 14), tuple(SEC + Vector((0, 3.5, 3.0))), bg_m, rot=(90, 0, 0), parent=sec)
plane("sec_floor", (10, 10), tuple(SEC + Vector((0, 0, -0.001))), mat("sec_floor_m", (0.02, 0.012, 0.01), 0.3, coat=1.0), parent=sec)
vis(sec, SEC_SHOTS)

# ======================================================================
# 5) KAMERALAR
# ======================================================================
def hips_world(f, local):
    sc.frame_set(f); return Vector(tuple(hipsE.matrix_world @ Vector(local)))
def head_world(f, local=(0, 0.06, 0.09)):
    sc.frame_set(f); return Vector(tuple(headE.matrix_world @ Vector(local)))
def org_world(f, local):
    sc.frame_set(f); return Vector(tuple(org.matrix_world @ Vector(local)))
def follow(name, fn, f0, f1, step=2):
    e = empty(name, (0, 0, 0))
    for f in list(range(f0, f1 + 1, step)) + [f1]: key(e, f, loc=tuple(fn(f)))
    return e
def ease_in(c):
    for fc in fcurves(c):
        for k in fc.keyframe_points: k.interpolation = "QUAD"; k.easing = "EASE_IN"
# 1 ilgak: poldan yuzga tez push-in
hT = follow("hookT", lambda f: head_world(f, (0, 0.0, 0.08)) * 0.75 + hips_world(f, (0, 0.3, 0.1)) * 0.25, HO0, HO1)
h0 = head_world(HO0)
c = shot_cam("hook", (0, 0, 0), hT, 15, 4.0, focus=hT)
path_keys(c, ((HO0, tuple(h0 + Vector((0.75, -2.4, -1.35)))), (HO1, tuple(h0 + Vector((0.28, -0.95, -0.55))))))
ease_in(c); lens_keys(c, ((HO0, 15), (HO1, 21)))
# 2 yuz: kapsula og'izga, quruq yutish
fT = follow("faceT", lambda f: head_world(f), FA0, FA1)
h1 = head_world(FA0)
c = shot_cam("face", (0, 0, 0), fT, 58, 2.0, focus=fT)
path_keys(c, ((FA0, tuple(h1 + Vector((0.22, -0.62, -0.06)))), (FA1, tuple(h1 + Vector((0.1, -0.47, -0.1))))))
interp(c, "LINEAR", "location")
lens_keys(c, ((FA0, 50), (FA0 + 3, 62), (FA1, 66)))
shake(c, GULP, GULP + 10, 0.006, 2)
# 3 rentgen: kapsula bilan pastga
xT = follow("xpillT", lambda f: org_world(f, tuple(xpill.location)), XP0, XP1)
x0 = org_world(XP0, tuple(eso_at(0.02)[0])); x1 = org_world(XP1, tuple(P_STOP))
c = shot_cam("xpill", (0, 0, 0), xT, 30, 4.0, focus=xT)
path_keys(c, ((XP0, tuple(x0 + Vector((0.35, -0.75, 0.08)))), (XP0 + 30, tuple(x0 + Vector((0.3, -0.62, -0.04)))),
              (XP1, tuple(x1 + Vector((0.24, -0.52, -0.07))))))
lens_keys(c, ((XP0, 24), (XP0 + 4, 42), (XP0 + 8, 50), (XP1, 62)))
shake(c, XP0 + 2, XP0 + 14, 0.01, 3)
# 4 tunnel: kapsula kameraga qarab tushadi (pastdan yuqoriga qarab)
sT = empty("slideT", (0, 0, 0), tun)
for f in range(SL0, SL1 + 1, 2):
    sc.frame_set(f); key(sT, f, loc=tuple(tpill.location))
c = shot_cam("slide", (0, 0, 0), sT, 16, 5.6, focus=sT, clip=0.01)
for f, z in ((SL0, -0.4), (SL1, -1.9)):
    key(c, f, loc=tuple(TUN + t_center(z) + Vector((-0.25, -0.18, 0))))
interp(c, "LINEAR", "location")
lens_keys(c, ((SL0, 15), (SL1, 19)))
shake(c, SL0, SL1, 0.012, 4, decay=False)
# 5 yopishish: yondan, STICK da crash zoom + silkinish
kT = empty("stickT", tuple(TUN + PSTICK + Vector((0.08, 0, 0.0))))
c = shot_cam("stick", (0, 0, 0), kT, 20, 4.0, focus=kT, clip=0.01)
path_keys(c, ((ST0, tuple(TUN + PSTICK + Vector((-0.85, -0.35, 2.1)))), (STICK, tuple(TUN + PSTICK + Vector((-0.8, -0.38, 1.55)))),
              (ST1, tuple(TUN + PSTICK + Vector((-0.72, -0.35, 1.3))))))
lens_keys(c, ((ST0, 15), (STICK - 1, 16), (STICK + 2, 21), (ST1, 23)))
shake(c, STICK, STICK + 14, 0.04, 5)
# 6 erish: makro aylanma
mT = empty("meltT", tuple(TUN + PSTICK + Vector((0.12, 0, 0.0))))
c = shot_cam("melt", (0, 0, 0), mT, 26, 5.0, focus=mT, clip=0.005)
for f in range(ME0, ME1 + 1, 2):
    t = (f - ME0) / (ME1 - ME0); a = R(-40 + 70 * t); rr = 0.72 - 0.06 * t
    key(c, f, loc=tuple(TUN + PSTICK + Vector((0.05 - rr * math.cos(a), rr * math.sin(a), -1.25 + 0.3 * t))))
lens_keys(c, ((ME0, 16), (ME1, 19)))
# 7 kesim: kimyoviy moddalar (past burchak, yonlama)
cT = empty("chemT", tuple(SEC + Vector((0.0, -0.3, Z_GEL - 0.05))))
c = shot_cam("chem", (0, 0, 0), cT, 22, 5.0, focus=cT)
path_keys(c, ((CH0, tuple(SEC + Vector((-1.1, -2.1, 1.3)))), (CH1, tuple(SEC + Vector((0.25, -1.85, 1.35))))))
interp(c, "LINEAR", "location")
lens_keys(c, ((CH0, 20), (CH0 + 3, 26), (CH1, 28)))
# 8 yemirilish: aylanma + qo'l kamerasi
eT = empty("erodeT", tuple(SEC + Vector((0.0, -0.3, Z_CELLT + 0.05))))
c = shot_cam("erode", (0, 0, 0), eT, 30, 4.0, focus=eT)
orbit(c, ER0, ER1, tuple(SEC + Vector((0.0, -0.3, 0))), 1.7, 1.25, 25, -15, 1.25, 1.05)
shake(c, ER0, ER1, 0.008, 9, decay=False)
lens_keys(c, ((ER0, 26), (ER1, 34)))
# 9 ko'krak: past burchak, HIT da silkinish
chT = follow("chestT2", lambda f: hips_world(f, (0, 0.32, 0.1)), CS0, CS1)
c0 = hips_world(CS0, (0, 0.32, 0.1))
c = shot_cam("chest", (0, 0, 0), chT, 18, 4.0, focus=chT)
path_keys(c, ((CS0, tuple(c0 + Vector((0.55, -1.45, -0.75)))), (CS1, tuple(c0 + Vector((0.38, -1.05, -0.6))))))
interp(c, "LINEAR", "location")
lens_keys(c, ((CS0, 17), (HIT - 1, 19), (HIT + 2, 24), (CS1, 26)))
shake(c, HIT, HIT + 14, 0.03, 10)
# 10 rentgen kuyish: crash zoom
bT = follow("xburnT", lambda f: org_world(f, tuple(P_STOP)), XB0, XB1)
b0 = org_world(XB0, tuple(P_STOP))
c = shot_cam("xburn", (0, 0, 0), bT, 24, 4.0, focus=bT)
path_keys(c, ((XB0, tuple(b0 + Vector((0.3, -0.85, 0.1)))), (XB1, tuple(b0 + Vector((0.18, -0.55, 0.04))))))
lens_keys(c, ((XB0, 22), (XB0 + 3, 36), (XB0 + 6, 44), (XB1, 50)))
shake(c, XB0 + 2, XB1, 0.01, 11, decay=False)
# 11 yara: pastdan push-in
uT = empty("ulcerT", tuple(TUN + CONT + Vector((0.05, 0, 0))))
c = shot_cam("ulcer", (0, 0, 0), uT, 22, 4.5, focus=uT, clip=0.005)
path_keys(c, ((UL0, tuple(TUN + CONT + Vector((-0.85, -0.3, -1.45)))), (UL1, tuple(TUN + CONT + Vector((-0.75, -0.2, -0.9))))))
interp(c, "LINEAR", "location")
lens_keys(c, ((UL0, 17), (UL1, 21)))
shake(c, UL0, UL1, 0.006, 12, decay=False)
# 12 stakan: makro aylanma push-in
gT = empty("glassT", tuple(GLASS_T + Vector((-0.02, 0, 0.045))))
c = shot_cam("glass", (0, 0, 0), gT, 45, 2.8, focus=gT, clip=0.005)
orbit(c, GL0, GL1, tuple(GLASS_T + Vector((-0.02, 0, 0))), 0.62, 0.4, -60, -15, 0.09, 0.07)
lens_keys(c, ((GL0, 42), (GL1, 50)))
# 13 ichish: past burchak
dT = follow("drinkT", lambda f: head_world(f, (0, 0.03, 0.08)), DR0, DR1)
d0 = head_world(DR0)
c = shot_cam("drink", (0, 0, 0), dT, 24, 2.8, focus=dT)
path_keys(c, ((DR0, tuple(d0 + Vector((0.45, -1.25, -0.6)))), (DR1, tuple(d0 + Vector((0.3, -0.9, -0.45))))))
interp(c, "LINEAR", "location")
lens_keys(c, ((DR0, 24), (DR1, 30)))
for f, n in SHOTS:
    sc.timeline_markers.new(n, frame=f).camera = CAMS[n]
sc.camera = CAMS["hook"]

# ======================================================================
# 6) YORUG'LIK + DUNYO
# ======================================================================
w = bpy.data.worlds.new("world"); sc.world = w; w.use_nodes = True
N = w.node_tree.nodes; L = w.node_tree.links
out = N["World Output"]; N.remove(N["Background"])
tcw = N.new("ShaderNodeTexCoord")
mpw = N.new("ShaderNodeMapping"); mpw.inputs["Rotation"].default_value = (0, 0, R(120)); L.new(tcw.outputs["Generated"], mpw.inputs[0])
env = N.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(PH + "kloofendal_48d_partly_cloudy_puresky.hdr"); L.new(mpw.outputs[0], env.inputs[0])
bg_sky = N.new("ShaderNodeBackground"); L.new(env.outputs[0], bg_sky.inputs[0])
bg_dk = N.new("ShaderNodeBackground"); bg_dk.inputs[0].default_value = (0.002, 0.004, 0.012, 1)
a1 = N.new("ShaderNodeAddShader"); L.new(bg_sky.outputs[0], a1.inputs[0]); L.new(bg_dk.outputs[0], a1.inputs[1]); L.new(a1.outputs[0], out.inputs["Surface"])
WCOL = {"x": (0.002, 0.004, 0.012), "tun": (0.02, 0.003, 0.003), "sec": (0.01, 0.005, 0.002)}
KIND = {"hook": "room", "face": "room", "chest": "room", "glass": "room", "drink": "room", "xpill": "x", "xburn": "x",
        "slide": "tun", "stick": "tun", "melt": "tun", "ulcer": "tun", "chem": "sec", "erode": "sec"}
def set_world(f, kind):
    s1, s2 = (0.35, 0.0) if kind == "room" else (0.0, 1.0)
    for bgn, v in ((bg_sky, s1), (bg_dk, s2)):
        bgn.inputs[1].default_value = v; bgn.inputs[1].keyframe_insert("default_value", frame=f)
    bg_dk.inputs[0].default_value = (*WCOL.get(kind, (0, 0, 0)), 1); bg_dk.inputs[0].keyframe_insert("default_value", frame=f)
for f, n in SHOTS: set_world(f, KIND[n])
interp(w.node_tree, "CONSTANT")
# xona
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sc.collection.objects.link(sun)
sun.data.angle = R(2.0); sun.data.color = (1.0, 0.9, 0.78); sun.rotation_euler = (R(55), 0, R(-62))
for f, e in lights_for(ROOM_SHOTS, 3.5): sun.data.energy = e; sun.data.keyframe_insert("energy", frame=f)
interp(sun.data, "CONSTANT")
chestT = empty("chestT", (STAND[0], STAND[1] - 0.1, 1.2))
area("room_key", (-0.6, -0.9, 2.3), 1.5, (1.0, 0.88, 0.75), lights_for(ROOM_SHOTS, 260.0), target=chestT)
area("room_fill", (2.2, -0.6, 1.4), 1.2, (0.85, 0.9, 1.0), lights_for(ROOM_SHOTS, 90.0), target=chestT)
area("room_rim", (0.4, 2.1, 2.2), 0.8, (1.0, 0.75, 0.5), lights_for(ROOM_SHOTS, 140.0), target=chestT)
point("lamp_light", (1.05, 1.9, 1.5), 0.15, (1.0, 0.7, 0.4), lights_for(ROOM_SHOTS, 60.0))
area("chest_red", (STAND[0] + 0.9, STAND[1] - 0.9, 0.6), 1.0, (1.0, 0.06, 0.03), [(1, 0), (HIT, 500), (HIT + 4, 150), (CS1 + 1, 0)], target=chestT)
gl_ = empty("glassL", tuple(GLASS_T + Vector((0, 0, 0.05))))
area("glass_back", tuple(GLASS_T + Vector((0.35, 0.55, 0.25))), 0.4, (0.85, 0.92, 1.0), lights_for(rng("glass"), 60.0), target=gl_)
area("glass_key", tuple(GLASS_T + Vector((-0.5, -0.3, 0.45))), 0.5, (1.0, 0.9, 0.8), lights_for(rng("glass"), 35.0), target=gl_)
# rentgen
xc = empty("xChest", (STAND[0], STAND[1], 1.3))
area("x_rim", (STAND[0] - 0.8, STAND[1] + 1.4, 1.6), 1.0, (0.3, 0.6, 1.0), lights_for(X_SHOTS, 30.0), target=xc)
area("x_key", (STAND[0] + 0.6, STAND[1] - 0.8, 1.5), 0.8, (1.0, 0.92, 0.88), lights_for(X_SHOTS, 18.0), target=xc)
area("x_red", (STAND[0] + 0.4, STAND[1] - 0.6, 1.3), 0.8, (1.0, 0.08, 0.03), [(1, 0), (XB0, 70), (XB1 + 1, 0)], target=xc)
# tunnel: "endoskop" chirog'i har kamerada + oshqozonning yashil nuri
for n in ("slide", "stick", "melt", "ulcer"):
    point(f"endo_{n}", (0.12, 0.1, 0.05), 0.08, (1.0, 0.92, 0.85), lights_for(rng(n), 18.0), parent=CAMS[n])
point("tun_green", tuple(TUN + t_center(TZ0 + 2.0)), 0.8, (0.4, 1.0, 0.15), lights_for(TUN_SHOTS, 150.0))
point("tun_warm", tuple(TUN + t_center(3.0)), 0.4, (1.0, 0.55, 0.45), lights_for(TUN_SHOTS, 60.0))
point("tun_stick", tuple(TUN + PSTICK + Vector((-0.55, -0.3, 0.6))), 0.2, (1.0, 0.85, 0.8), lights_for(rng("stick", "melt", "ulcer"), 25.0))
point("tun_yellow", tuple(TUN + PSTICK + Vector((-0.4, 0.0, 0.0))), 0.15, (1.0, 0.65, 0.1),
      [(1, 0), (ME0, 0), (ME0 + 1, 3), (ME1, 14), (ME1 + 1, 0)], const=False)
point("tun_red", tuple(TUN + CONT + Vector((-0.45, 0.0, -0.1))), 0.2, (1.0, 0.05, 0.02),
      [(1, 0), (STICK, 0), (STICK + 1, 60), (STICK + 6, 0), (UL0, 18), (UL1 + 1, 0)], const=False)
# kesim
area("sec_key", tuple(SEC + Vector((-1.2, -2.2, 2.4))), 2.0, (1.0, 0.92, 0.88), lights_for(SEC_SHOTS, 170.0), target=cT)
area("sec_rim", tuple(SEC + Vector((1.4, 1.6, 1.8))), 1.5, (1.0, 0.65, 0.2), lights_for(SEC_SHOTS, 220.0), target=cT)
area("sec_fill", tuple(SEC + Vector((1.8, -1.6, 0.6))), 1.2, (0.55, 0.7, 1.0), lights_for(SEC_SHOTS, 110.0), target=cT)
area("sec_red", tuple(SEC + Vector((0.6, -1.4, 1.6))), 1.4, (1.0, 0.06, 0.02),
     [(1, 0), (ER0 + 10, 0), (ER0 + 14, 220), (ER0 + 30, 120), (ER0 + 44, 380), (ER1 + 1, 0)], target=cT)

# ======================================================================
# 7) RENDER
# ======================================================================
r = sc.render
r.engine = "CYCLES"; sc.cycles.device = "CPU"
sc.cycles.samples = int(os.environ.get("SAMPLES", 8)); sc.cycles.use_adaptive_sampling = True
sc.cycles.use_denoising = True; sc.cycles.max_bounces = 6; sc.cycles.transparent_max_bounces = 24; sc.cycles.transmission_bounces = 6
sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
r.use_motion_blur = True; r.motion_blur_shutter = 0.5; r.motion_blur_position = "START"
r.resolution_x, r.resolution_y = 1080, 1920; r.resolution_percentage = int(os.environ.get("PCT", 40))
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Punchy"; sc.view_settings.exposure = -0.1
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
