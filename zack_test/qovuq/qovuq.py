# "Siydikni ushlab turish" — Zack D. Films uslubida 32 s video (768 kadr, 24 fps, 9:16).
# Asos: zack_test/scene3.py, mixchar.py, oshqozon/oshqozon.py (yordamchilar, xona, rentgen, g'or), burish/parts.py. Kadr rejasi: STORYBOARD.md
# Assetlar: zack_test/tools/get_qovuq.sh
# Render: OUT=/tmp/claude-0/frames/ SAMPLES=8 PCT=40 /tmp/claude-0/bvenv/bin/python -I zack_test/qovuq/qovuq.py --render
# Sinov: FRAMES=20,100,160,290,420,460,640,700 PCT=30
import bpy, bmesh, math, sys, os, random
HERE = os.path.dirname(os.path.abspath(__file__))
ZT = os.path.dirname(HERE)
sys.path.insert(0, ZT); sys.path.insert(0, os.path.join(ZT, "burish"))
from mathutils import Vector, Matrix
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
END = 768
sc.frame_start, sc.frame_end = 1, END

# ---------------- kadrlar (ovoz so'zlariga bog'langan, Whisper) ----------------
SHOTS = [(1, "hook"), (41, "face"), (72, "xfill"), (134, "glass"), (200, "days"), (256, "muscle"), (324, "xresid"),
         (388, "cave"), (438, "bact"), (479, "pain"), (522, "xwide"), (559, "xback"), (603, "kidney"), (684, "signal"),
         (719, "final")]
S = {}
for i, (f, n) in enumerate(SHOTS):
    S[n] = (f, (SHOTS[i + 1][0] - 1) if i + 1 < len(SHOTS) else END)
def rng(*names): return [S[n] for n in names]
JIDDIY = 649                                  # "jiddiy" (27.0 s)
STAKAN = 135                                  # "ikki stakan" (5.56 s)

# ---------------- yordamchilar (oshqozon.py dan) ----------------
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

def ease_keys(o):
    for fc in fcurves(o):
        for k in fc.keyframe_points: k.interpolation = "BEZIER"; k.handle_left_type = k.handle_right_type = "AUTO_CLAMPED"

def liquid_mat(name, strength=0.8, alpha=0.6, scale=6.0, col0=(0.75, 0.5, 0.02), col1=(1.0, 0.88, 0.25)):
    """sariq suyuqlik (siydik): sekin aylanuvchi 4D noise emissiya + yaltiroq + shaffof"""
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    b = N["Principled BSDF"]; out = N["Material Output"]
    b.inputs["Base Color"].default_value = (*col1, 1); b.inputs["Roughness"].default_value = 0.04
    b.inputs["Coat Weight"].default_value = 1.0
    tc = N.new("ShaderNodeTexCoord"); nz = N.new("ShaderNodeTexNoise"); nz.noise_dimensions = "4D"
    nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = 3; L.new(tc.outputs["Object"], nz.inputs["Vector"])
    for f, w in ((1, 0.0), (END, 25.0)):
        nz.inputs["W"].default_value = w; nz.inputs["W"].keyframe_insert("default_value", frame=f)
    interp(m.node_tree, "LINEAR")
    cr = N.new("ShaderNodeValToRGB"); L.new(nz.outputs["Fac"], cr.inputs[0])
    cr.color_ramp.elements[0].position = 0.35; cr.color_ramp.elements[0].color = (*col0, 1)
    cr.color_ramp.elements[1].position = 0.7; cr.color_ramp.elements[1].color = (*col1, 1)
    L.new(cr.outputs[0], b.inputs["Emission Color"])
    em = value_node(m, "emit", strength); L.new(em, b.inputs["Emission Strength"])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.25; L.new(nz.outputs["Fac"], bp.inputs["Height"])
    L.new(bp.outputs[0], b.inputs["Normal"])
    tr = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader"); mx.inputs[0].default_value = alpha
    L.new(tr.outputs[0], mx.inputs[1]); L.new(b.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs["Surface"])
    return m

def train_mat(name, col, count=6.0, width=0.35, base=0.4, alpha=0.6):
    """quvur bo'ylab yuradigan impulslar poyezdi: 'phase' oshsa impulslar u=0 tomonga (tepaga) yuradi"""
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    b = N["Principled BSDF"]; out = N["Material Output"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = 0.25; b.inputs["Coat Weight"].default_value = 0.6
    ua = N.new("ShaderNodeAttribute"); ua.attribute_name = "u"
    phase = value_node(m, "phase", 0.0); amp = value_node(m, "amp", 1.0); bs = value_node(m, "base", base)
    x = P.math_n(N, L, "FRACT", P.math_n(N, L, "ADD", P.math_n(N, L, "MULTIPLY", ua.outputs["Fac"], count), phase))
    tri = P.math_n(N, L, "SUBTRACT", 1.0, P.math_n(N, L, "DIVIDE", P.math_n(N, L, "ABSOLUTE", P.math_n(N, L, "SUBTRACT", x, 0.5)), width), clamp=True)
    p = P.math_n(N, L, "POWER", tri, 2.0)
    e = P.math_n(N, L, "ADD", P.math_n(N, L, "MULTIPLY", P.math_n(N, L, "MULTIPLY", p, amp), 6.0), bs)
    b.inputs["Emission Color"].default_value = (*col, 1); L.new(e, b.inputs["Emission Strength"])
    tr = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader")
    L.new(P.math_n(N, L, "ADD", alpha, P.math_n(N, L, "MULTIPLY", p, 0.35), clamp=True), mx.inputs[0])
    L.new(tr.outputs[0], mx.inputs[1]); L.new(b.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs["Surface"])
    return m

def organ_mat(name, col, emit=0.35, transp=0.5, burn_col=(1.0, 0.07, 0.02)):
    m = mat(name, col, 0.3, sss=0.4, sss_scale=0.005, coat=0.8, emit=emit)
    nm = m.node_tree.nodes; L_ = m.node_tree.links; b = nm["Principled BSDF"]
    lw = nm.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.4
    mm_ = nm.new("ShaderNodeMath"); mm_.operation = "MULTIPLY"; mm_.inputs[1].default_value = emit * 2.5
    L_.new(lw.outputs["Facing"], mm_.inputs[0])
    burn = value_node(m, "burn", 0.0)
    c2 = nm.new("ShaderNodeMix"); c2.data_type = "RGBA"; L_.new(burn, c2.inputs["Factor"])
    c2.inputs[6].default_value = (*col, 1); c2.inputs[7].default_value = (*burn_col, 1)
    L_.new(c2.outputs[2], b.inputs["Base Color"]); L_.new(c2.outputs[2], b.inputs["Emission Color"])
    boost = P.math_n(nm, L_, "ADD", 1.0, P.math_n(nm, L_, "MULTIPLY", burn, 3.0))
    L_.new(P.math_n(nm, L_, "MULTIPLY", mm_.outputs[0], boost), b.inputs["Emission Strength"])
    tr = nm.new("ShaderNodeBsdfTransparent"); mx = nm.new("ShaderNodeMixShader"); mx.inputs[0].default_value = transp
    L_.new(b.outputs[0], mx.inputs[1]); L_.new(tr.outputs[0], mx.inputs[2])
    L_.new(mx.outputs[0], nm["Material Output"].inputs["Surface"])
    return m

def bladder_mesh(name, r, parent, m):
    """qovuq: biroz yassilangan, pastda bo'yinchali sfera (mahalliy: +Z tepa)"""
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=r, location=(0, 0, 0)); o = bpy.context.object
    o.name = name
    for v in o.data.vertices:
        z = v.co.z / r
        v.co.z *= 0.86
        if z < -0.55:                                   # bo'yincha (siydik chiqarish yo'li boshi)
            k = (-0.55 - z) / 0.45
            v.co.x *= 1 - 0.55 * k; v.co.y *= 1 - 0.55 * k; v.co.z -= 0.25 * r * k
        v.co.x *= 1.08
    for p in o.data.polygons: p.use_smooth = True
    o.data.materials.append(m); o.parent = parent
    return o

def kidney_mesh(name, side, parent, m):
    """loviya shaklidagi buyrak (mahalliy: +Y tepa ... chaqiruvchi o'qlarga qarab), side=+1 chap, -1 o'ng; ichki botiq tomoni -side*X"""
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1.0, location=(0, 0, 0)); o = bpy.context.object
    o.name = name
    for v in o.data.vertices:
        x, y, z = v.co
        y2 = y * y
        x = x * 0.27 + side * 0.10 * y2                  # uchlari tashqariga egiladi -> ichki tomoni botiq
        if x * side < 0: x *= 0.75                        # ichki (hilum) tomoni yassiroq
        v.co = (x, y * 0.55, z * 0.18)
    for p in o.data.polygons: p.use_smooth = True
    o.data.materials.append(m); o.parent = parent
    return o

def nla_combine(arm, name, bones, start):
    """qo'shimcha (COMBINE) harakat: bones = {bone: [(f, (w, x, y, z)), ...]}"""
    act = bpy.data.actions.new(name); act.use_fake_user = True
    ad = arm.animation_data; ad.action = act
    for bone, kf in bones.items():
        pb = arm.pose.bones[bone]
        for f, q in kf:
            pb.rotation_quaternion = q; pb.keyframe_insert("rotation_quaternion", frame=f)
    ad.action = None
    for b in arm.pose.bones: b.rotation_quaternion = (1, 0, 0, 0)
    tr = ad.nla_tracks.new(); tr.name = name
    s = tr.strips.new(name, int(start), act)
    if hasattr(s, "action_slot") and act.slots: s.action_slot = act.slots[0]
    s.blend_type = "COMBINE"; s.extrapolation = "NOTHING"
    return s

ROOM_SHOTS = rng("hook", "face", "days", "pain", "final")
X_SHOTS = rng("xfill", "xresid", "xwide", "xback", "kidney", "signal")
STU_SHOTS = rng("glass")
MUS_SHOTS = rng("muscle")
CAVE_SHOTS = rng("cave", "bact")

# ======================================================================
# 1) ISH XONASI (0,0,0): deraza yonida stol, noutbuk, stul
# ======================================================================
room = empty("room", (0, 0, 0))
floor_m = pbr("floor", "laminate_floor_02", 0.5)
wall_m = pbr("wall", "painted_plaster_wall", 0.4, tint=(0.9, 0.87, 0.8))
plane("floor", (7, 7), (0, 0.5, 0), floor_m, parent=room)
plane("wall_back", (7, 3), (0, 2.25, 1.5), wall_m, rot=(90, 0, 0), parent=room)
plane("wall_left", (7, 3), (-2.4, 0.5, 1.5), wall_m, rot=(90, 0, 90), parent=room)
plane("wall_right", (7, 3), (2.6, 0.5, 1.5), wall_m, rot=(90, 0, -90), parent=room)
plane("wall_front", (7, 3), (0, -2.6, 1.5), wall_m, rot=(90, 0, 180), parent=room)
plane("ceiling", (7, 7), (0, 0.5, 2.8), mat("ceil", (0.9, 0.9, 0.88), 0.8), rot=(180, 0, 0), parent=room)
skirt_m = mat("skirt", (0.95, 0.95, 0.93), 0.4)
box("skirting", (7, 0.02, 0.08), (0, 2.24, 0.04), skirt_m, parent=room)
box("skirting2", (0.02, 7, 0.08), (2.59, 0.5, 0.04), skirt_m, parent=room)
win_glass = mat("win_sky", (0.75, 0.85, 1.0), 0.0, emit=3.0)
WIN_Y = 0.75
plane("window", (1.5, 1.45), (-2.39, WIN_Y, 1.55), win_glass, rot=(90, 0, 90), parent=room)
frame_m = mat("win_frame", (0.95, 0.95, 0.95), 0.35)
for dz in (-0.74, 0.74):
    box("wframe", (0.08, 1.6, 0.06), (-2.36, WIN_Y, 1.55 + dz), frame_m, parent=room)
for dy in (-0.78, 0.0, 0.78):
    box("wframe", (0.08, 0.06, 1.5), (-2.36, WIN_Y + dy, 1.55), frame_m, parent=room)
box("wsill", (0.22, 1.7, 0.03), (-2.3, WIN_Y, 0.81), frame_m, parent=room)
SEAT = Vector((-1.25, 0.75, 0.0))
TABLE_Z = 0.735
tableR = empty("tableR", (SEAT.x - 0.72, SEAT.y, 0), room); tableR.rotation_euler = (0, 0, R(90)); tableR.scale = (1, 1, TABLE_Z / 0.799)
import_gltf(PH + "wooden_table_02/wooden_table_02.gltf", tableR)
chairR = empty("chairR", (SEAT.x + 0.04, SEAT.y, 0), room); chairR.rotation_euler = (0, 0, R(-90))
import_gltf(PH + "dining_chair_02/dining_chair_02.gltf", chairR)
dlamp = empty("dlamp", (SEAT.x - 0.95, SEAT.y + 0.42, TABLE_Z), room); dlamp.rotation_euler = (0, 0, R(200))
import_gltf(PH + "desk_lamp_arm_01/desk_lamp_arm_01.gltf", dlamp)
sofaR = empty("sofaR", (0.6, 1.85, 0), room); import_gltf(PH + "Sofa_01/Sofa_01.gltf", sofaR); sofaR.scale = (1.15, 1.15, 1.0)
plantR = empty("plantR", (-1.85, 1.9, 0), room); import_gltf(PH + "potted_plant_01/potted_plant_01.gltf", plantR)
plantR2 = empty("plantR2", (2.2, 1.95, 0), room); plantR2.scale = (0.8, 0.8, 0.8); import_gltf(PH + "potted_plant_01/potted_plant_01.gltf", plantR2)
picR = empty("picR", (0.6, 2.24, 1.55), room); picR.scale = (1.6, 1.6, 1.6); import_gltf(PH + "fancy_picture_frame_01/fancy_picture_frame_01.gltf", picR)
picR2 = empty("picR2", (2.59, 0.15, 1.45), room); picR2.rotation_euler = (0, 0, R(90)); picR2.scale = (1.3, 1.3, 1.3)
import_gltf(PH + "fancy_picture_frame_01/fancy_picture_frame_01.gltf", picR2)
# noutbuk
lap_m = mat("laptop", (0.55, 0.56, 0.6), 0.3, metal=0.9)
LAP = Vector((SEAT.x - 0.56, SEAT.y, TABLE_Z))
box("lap_base", (0.23, 0.33, 0.014), tuple(LAP + Vector((0, 0, 0.007))), lap_m, parent=room)
box("lap_keys", (0.12, 0.28, 0.002), tuple(LAP + Vector((0.01, 0, 0.0145))), mat("keys", (0.03, 0.03, 0.035), 0.6), parent=room)
lid = empty("lap_lid", tuple(LAP + Vector((-0.115, 0, 0.014))), room); lid.rotation_euler = (0, R(-18), 0)
box("lap_back", (0.008, 0.33, 0.22), (0, 0, 0), lap_m, parent=None).parent = lid
lid.children[0].location = (-0.004, 0, 0.11)
scr_m = mat("screen", (0.05, 0.08, 0.12), 0.2, emit=1.6, emit_col=(0.55, 0.75, 1.0))
s_ = box("lap_screen", (0.002, 0.30, 0.19), (0, 0, 0), scr_m); s_.parent = lid; s_.location = (0.001, 0, 0.11)
# stakanlar (timelapse da birin-ketin paydo bo'ladi)
cup_glass = None
def fake_glass(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    out = N["Material Output"]; N.remove(N["Principled BSDF"])
    gl = N.new("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = 0.02
    tr = N.new("ShaderNodeBsdfTransparent")
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.15
    mx = N.new("ShaderNodeMixShader")
    L.new(P.math_n(N, L, "ADD", P.math_n(N, L, "MULTIPLY", lw.outputs["Facing"], 1.0), 0.14, clamp=True), mx.inputs[0])
    L.new(tr.outputs[0], mx.inputs[1]); L.new(gl.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0])
    return m
def open_glass(name, r, h, loc, m, parent=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=r, depth=h, location=(loc[0], loc[1], loc[2] + h / 2))
    o = bpy.context.object; o.name = name
    bm_ = bmesh.new(); bm_.from_mesh(o.data)
    bmesh.ops.delete(bm_, geom=[f_ for f_ in bm_.faces if f_.normal.z > 0.9], context="FACES"); bm_.to_mesh(o.data); bm_.free()
    for p_ in o.data.polygons: p_.use_smooth = True
    so = o.modifiers.new("th", "SOLIDIFY"); so.thickness = 0.0025
    o.data.materials.append(m)
    if parent: _par(o, parent)
    return o
glass_m = fake_glass("glass")
water_m = mat("water_cup", (0.85, 0.93, 1.0), 0.02, alpha=0.25, coat=1.0)
DA0, DA1 = S["days"]
CUPS = [(-0.12, -0.30), (-0.05, -0.38), (-0.20, -0.44), (0.02, -0.47), (-0.14, -0.53), (-0.27, -0.33), (-0.06, -0.58)]
for i, (dx, dy) in enumerate(CUPS):
    p = (LAP.x - 0.13 + dx, SEAT.y + dy, TABLE_Z)
    g = open_glass(f"cup{i}", 0.032, 0.11, p, glass_m, room)
    w_ = cyl(f"cupw{i}", 0.029, 0.03 if i else 0.07, (p[0], p[1], TABLE_Z + 0.003 + (0.015 if i else 0.035)), water_m, parent=room)
    on = DA0 + 6 + i * 7
    vis(g, [(on, DA1), (S["pain"][0], END)] if i < 5 else [(on, DA1)]); vis(w_, [(on, DA1), (S["pain"][0], END)] if i < 5 else [(on, DA1)])
cup0 = (LAP.x - 0.25, SEAT.y - 0.38)
# devor soati (o'ng devorda, yuz kadrining orqa fonida) — (0,0,0) da yasab, keyin joyiga suriladi
clk = empty("clock", (0, 0, 0))
CLK = Vector((0, 0, 0)); CR = 0.17
cyl("clk_rim", CR + 0.018, 0.05, tuple(CLK), mat("clk_rim_m", (0.03, 0.03, 0.035), 0.3, metal=0.6), rot=(90, 0, 0), parent=clk, verts=64)
cyl("clk_face", CR, 0.052, tuple(CLK + Vector((0, -0.001, 0))), mat("clk_face_m", (0.92, 0.91, 0.86), 0.5), rot=(90, 0, 0), parent=clk, verts=64)
tick_m = mat("clk_tick", (0.03, 0.03, 0.03), 0.4)
for i in range(12):
    a = i * math.pi / 6; rr = CR - 0.03
    box("clk_tick", (0.008, 0.004, 0.026), tuple(CLK + Vector((rr * math.sin(a), -0.027, rr * math.cos(a)))), tick_m, rot=(0, math.degrees(a), 0), parent=clk)
def hand(name, length, width, col, back=0.02, dy=0.0):
    piv = empty(name + "_piv", tuple(CLK + Vector((0, -0.03 - dy, 0))), clk)
    bm = bpy.data.meshes.new(name); o = bpy.data.objects.new(name, bm); sc.collection.objects.link(o); o.parent = piv
    w = width / 2; t = 0.002
    vs = [(-w, -t, -back), (w, -t, -back), (w * 0.6, -t, length), (-w * 0.6, -t, length),
          (-w, t, -back), (w, t, -back), (w * 0.6, t, length), (-w * 0.6, t, length)]
    fs = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
    bm.from_pydata(vs, [], fs); bm.update(); bm.materials.append(mat(name + "_m", col, 0.35, metal=0.3))
    return piv
hpiv = hand("clk_hour", 0.085, 0.012, (0.02, 0.02, 0.02))
mpiv = hand("clk_min", 0.135, 0.008, (0.02, 0.02, 0.02), dy=0.003)
spiv = hand("clk_sec", 0.145, 0.0025, (0.8, 0.05, 0.03), back=0.04, dy=0.006)
for f in list(range(1, END + 1, 2)):
    m_ = 90 + (f / 24.0) * 6.0 + (max(0, min(f, DA1) - DA0) * 22.0)
    for piv, a in ((hpiv, m_ / 12.0 + 280), (mpiv, m_), (spiv, f * 15.0)):
        piv.rotation_euler = (0, R(a), 0); piv.keyframe_insert("rotation_euler", frame=f)
for piv in (hpiv, mpiv, spiv): interp(piv, "LINEAR")
clk.location = (2.58, 1.05, 1.62); clk.rotation_euler = (0, 0, R(-90)); clk.parent = room
vis(room, ROOM_SHOTS)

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
STAND = (0.0, 0.3, 0.0)
def place(root, f, loc, rot=0.0):
    root.location = loc; root.rotation_euler = (0, 0, R(rot))
    for p in ("location", "rotation_euler"): root.keyframe_insert(p, frame=f)
for f, n in SHOTS:
    if (f, n) and any(a == f for a, b in ROOM_SHOTS): place(mroot, f, tuple(SEAT), -90)
    else: place(mroot, f, STAND, 0)
interp(mroot, "CONSTANT")

def seg(arm, act, f0, f1, src0, speed=1.0, blend=0):
    """harakatning src0 kadridan boshlab [f0, f1] oralig'ini aniq qoplaydi (keyin pastki trek ko'rinadi)"""
    n_src = (f1 + 1 - f0) * speed * (mc.MIXAMO_FPS / sc.render.fps)
    s = mc.add_strip(arm, act, f0, src=(src0, src0 + n_src), speed=speed, blend=blend, hold=False)
    s.blend_out = 0; s.use_auto_blend = False
    return s
mc.add_strip(meg, A_("Breathing_Idle.fbx"), -60, blend=0, repeat=5.0)
HO0, HO1 = S["hook"]; FA0, FA1 = S["face"]; PA0, PA1 = S["pain"]; FI0, FI1 = S["final"]
seg(meg, A_("Sitting_3.fbx"), HO0, FA1, 14)
seg(meg, A_("Typing.fbx"), DA0, DA1, 60, speed=1.6)
seg(meg, A_("Typing.fbx"), PA0, PA1, 200)
# og'riq: Stomach_Hit faqat yuqori tana (Hips va oyoqlar kanallari o'chiriladi)
sh = A_("Stomach_Hit.fbx").copy(); sh.name = "Stomach_Hit_upper"
for fc in list(mc._fcurves(sh)):
    if any(k in fc.data_path for k in ("Hips", "UpLeg", "Leg\"", "Foot", "ToeBase")):
        mc._channelbag_remove(sh, fc)
seg(meg, sh, PA0 + 2, PA1, 1, speed=0.62)
seg(meg, A_("Sit_To_Stand.fbx"), FI0, FI1, 6, speed=1.35)
# tizzalar silkinishi (siqilib o'tirish): son suyaklariga COMBINE qo'shimcha burilish
bounce = {}
for k, side in ((0, "Left"), (1, "Right")):
    kf = []
    for f in range(HO0 - 2, FA1 + 3):
        a = R(7.0) * math.sin(2 * math.pi * 3.3 * f / 24.0 + k * math.pi)
        kf.append((f, (math.cos(a / 2), math.sin(a / 2), 0.0, 0.0)))
    bounce[f"mixamorig:{side}UpLeg"] = kf
nla_combine(meg, "knee_bounce", bounce, HO0 - 2)
headE = child_of_bone("meg_head", meg, "Head")
hipsE = child_of_bone("meg_hips", meg, "Hips")
# organlar uchun barqaror fazo: Hips joylashuvi, burilish = root (X chap, Y tepa, Z old)
orgF = empty("orgF", (0, 0, 0))
cl = orgF.constraints.new("COPY_LOCATION"); cl.target = meg; cl.subtarget = "mixamorig:Hips"
orgF.rotation_euler = (R(90), 0, 0)

# ---- rentgen nusxa ----
xray_body = P.xray_material("xray_body", col=(0.35, 0.75, 1.0), strength=1.1, base=0.01)
ghosts = []
for o in mmeshes:
    g = o.copy(); g.name = o.name + "_xray"; sc.collection.objects.link(g)
    g.animation_data_clear()
    for slot in g.material_slots: slot.link = "OBJECT"; slot.material = xray_body
    ghosts.append(g)
for g in ghosts: vis(g, X_SHOTS, recursive=False)
for o in mmeshes: vis(o, ROOM_SHOTS, recursive=False)

# ======================================================================
# 3) RENTGEN ORGANLAR (orgF fazosi: X chap, Y tepa, Z old; metr)
# ======================================================================
org = empty("organs", (0, 0, 0), orgF)
BL = Vector((0, -0.085, 0.05))                       # qovuq markazi
blad_m = organ_mat("blad_m", (0.95, 0.62, 0.55), emit=0.35, transp=0.6)
bladE = empty("bladE", tuple(BL), org); bladE.rotation_euler = (R(-90), 0, 0)   # mahalliy +Z -> Y (tepa)
blad = bladder_mesh("bladder", 0.03, bladE, blad_m)
xliq_m = liquid_mat("xliq", strength=2.2, alpha=0.85, scale=60.0)
liqE = empty("liqE", (0, 0, 0), bladE)
xliq = bladder_mesh("bladder_liq", 0.027, liqE, xliq_m)
# qovuq kattaligi (shar kabi shishadi), suyuqlik sathi (qolgan siydik)
XF0, XF1 = S["xfill"]; XR0, XR1 = S["xresid"]; XW0, XW1 = S["xwide"]; XB0, XB1 = S["xback"]; KI0, KI1 = S["kidney"]
SG0, SG1 = S["signal"]
bk = [(1, 0.85), (XF0, 0.85), (XF0 + 6, 0.95)]
for i, f in enumerate(range(XF0 + 10, XF1, 6)):
    t = (f - XF0) / (XF1 - XF0); bk.append((f, 0.95 + 0.75 * ease(min(1, t * 1.15)) + (0.03 if i % 2 else -0.02)))
bk += [(XF1, 1.72), (XR0, 1.72), (XR0 + 10, 1.25), (XR0 + 14, 1.3), (XR0 + 24, 1.1), (XR1, 1.08),
       (XW0, 1.55), (XB0, 1.55)]
for i, f in enumerate(range(XB0 + 4, XB1, 8)): bk += [(f, 1.38), (f + 4, 1.55)]
bk += [(XB1, 1.5), (KI1, 1.5), (SG0, 1.55), (END, 1.55)]
for f, s_ in sorted(bk): key(bladE, f, scale=(s_, s_, s_ * (1.0 if s_ < 1.2 else 1.05)))
ease_keys(bladE)
for f, sz, dz in ((1, 1.0, 0.0), (XR0 + 6, 1.0, 0.0), (XR0 + 20, 0.5, -0.0135), (XR1, 0.48, -0.014), (XW0, 1.0, 0.0)):
    key(liqE, f, loc=(0, 0, dz), scale=(1, 1, sz))
interp(liqE, "LINEAR")
val_key(blad_m, "burn", 1, 0.0); val_key(blad_m, "burn", XW0, 0.0); val_key(blad_m, "burn", XW0 + 10, 0.35); val_key(blad_m, "burn", SG0, 0.35); val_key(blad_m, "burn", SG0 + 1, 0.0)
# buyraklar
kid_m = organ_mat("kid_m", (0.62, 0.2, 0.18), emit=0.45, transp=0.45)
KID = {}
for side in (1, -1):
    kE = empty(f"kidE{side}", (side * 0.07, 0.175, -0.05), org); kE.rotation_euler = (0, 0, R(-side * 12))
    k_ = kidney_mesh(f"kidney{side}", side, kE, kid_m); k_.scale = (0.11, 0.11, 0.11)
    KID[side] = kE
for f, s_ in ((1, 1.0), (KI0 + 18, 1.0), (KI0 + 30, 1.12), (JIDDIY, 1.18), (JIDDIY + 3, 1.26), (KI1, 1.3), (SG0, 1.0)):
    for kE in KID.values(): key(kE, f, scale=(s_, s_, s_))
for kE in KID.values(): ease_keys(kE)
val_key(kid_m, "burn", 1, 0.0); val_key(kid_m, "burn", KI0 + 20, 0.0); val_key(kid_m, "burn", JIDDIY, 0.55); val_key(kid_m, "burn", JIDDIY + 4, 0.95)
val_key(kid_m, "burn", KI1, 1.0); val_key(kid_m, "burn", SG0, 0.0)
# siydik yo'llari (ureterlar): buyrak darvozasidan qovuqqa; u=0 buyrakda
ure_m = train_mat("ure_m", (1.0, 0.82, 0.15), count=5.0, base=0.5, alpha=0.55)
for side in (1, -1):
    pts = [(side * 0.048, 0.165, -0.04), (side * 0.045, 0.12, -0.035), (side * 0.05, 0.05, -0.02), (side * 0.045, -0.01, -0.005),
           (side * 0.03, -0.06, 0.02), (side * 0.012, -0.075, 0.035)]
    P.tube(f"ureter{side}", catmull(pts, 0.008), 0.0032, ure_m, org)
P.tube("urethra", catmull([(0, -0.1, 0.055), (0, -0.125, 0.06), (0, -0.15, 0.058)], 0.006), 0.003, ure_m, org)
# fazaning kalitlari: oddiy holatda impulslar pastga (sekin), XB0 dan boshlab tepaga (tez)
for f, ph in ((1, 0.0), (XB0, -14.0), (KI1, -14.0 + 20.0), (END, -14.0 + 20.0 + 3.0)):
    val_key(ure_m, "phase", f, ph)
interp(ure_m.node_tree, "LINEAR")
for f, a in ((1, 0.35), (XB0, 0.35), (XB0 + 2, 1.3), (KI1, 1.3), (SG0, 0.25)): val_key(ure_m, "amp", f, a)
# buyrak ichiga kirgan suyuqlik (porlovchi sariq dog')
for side, kE in KID.items():
    o = sphere(f"kid_pool{side}", 0.012, (0, 0, 0), xliq_m, sub=3, parent=kE, world=False); o.location = (-side * 0.008, 0, 0)
    for f, s_ in ((1, 0.01), (KI0 + 10, 0.01), (KI0 + 30, 0.8), (KI1, 1.5), (SG0, 0.01)): key(o, f, scale=(s_ * 0.8, s_ * 1.6, s_ * 0.8))
# orqa miya nervi + miya (signal)
nerve_m = P.pulse_material("nerve_m", (0.5, 0.75, 1.0), base_emit=0.3, pulse_col=(0.6, 0.85, 1.0), width=0.08)
NP = [(0, -0.07, 0.02), (0, -0.04, -0.05), (0, 0.02, -0.085), (0, 0.12, -0.09), (0, 0.24, -0.075), (0, 0.34, -0.06),
      (0, 0.44, -0.045), (0, 0.5, -0.03), (0, 0.56, -0.015)]
nerve = P.tube("nerve", catmull(NP, 0.01), 0.0028, nerve_m, org)
val_key(nerve_m, "pos", 1, -0.1); val_key(nerve_m, "pos", SG0 + 3, -0.1); val_key(nerve_m, "pos", SG0 + 22, 1.15)
interp(nerve_m.node_tree, "LINEAR")
brain, brain_m = P.build_brain("brain", headE, 0.085)
brain.rotation_euler = (R(-90), 0, 0); brain.location = (0, 0.1, 0.0)
val_key(brain_m, "glow", 1, 0.3); val_key(brain_m, "glow", SG0 + 20, 0.3); val_key(brain_m, "glow", SG0 + 23, 6.0); val_key(brain_m, "glow", SG1, 3.0)
vis(org, X_SHOTS)
vis(nerve, [(SG0, SG1)], recursive=False); vis(brain, [(SG0, SG1)])
tg = P.tube_group()
for n in tg.nodes:
    if n.bl_idname == "GeometryNodeResampleCurve": n.inputs["Count"].default_value = 160
    if n.bl_idname == "GeometryNodeCurvePrimitiveCircle": n.inputs["Resolution"].default_value = 16

# ======================================================================
# 4) STUDIYA (-40,0,0): ikki stakan + "shar" qovuq
# ======================================================================
STU = Vector((-40, 0, 0))
stu = empty("stu", tuple(STU))
plane("stu_floor", (8, 8), tuple(STU), mat("stu_floor_m", (0.015, 0.015, 0.018), 0.12, coat=1.0), parent=stu)
plane("stu_back", (8, 3), tuple(STU + Vector((0, 1.1, 1.5))), mat("stu_back_m", (0.02, 0.022, 0.03), 0.7), rot=(90, 0, 0), parent=stu)
GL0, GL1 = S["glass"]
sbE = empty("stu_bladE", tuple(STU + Vector((0, 0.02, 0.2))), None)
sblad_m = organ_mat("sblad_m", (0.95, 0.6, 0.55), emit=0.25, transp=0.35)
sblad = bladder_mesh("stu_bladder", 0.1, sbE, sblad_m)
sliq = bladder_mesh("stu_bladder_liq", 0.09, sbE, liquid_mat("sliq", strength=1.2, alpha=0.8, scale=14.0))
for f, s_ in ((1, 0.55), (GL0, 0.55), (GL0 + 4, 0.6)):
    key(sbE, f, scale=(s_,) * 3)
for i, f in enumerate(range(GL0 + 10, GL1 - 6, 6)):
    t = (f - GL0) / (GL1 - GL0); s_ = 0.6 + 0.68 * ease(t)
    key(sbE, f, scale=(s_ * (1.02 if i % 2 else 0.99), s_ * (1.02 if i % 2 else 0.99), s_ * (0.98 if i % 2 else 1.02)))
key(sbE, GL1, scale=(1.3, 1.3, 1.32))
ease_keys(sbE)
sbE.parent = stu; sbE.matrix_parent_inverse = stu.matrix_world.inverted()
val_key(sblad_m, "burn", 1, 0.0); val_key(sblad_m, "burn", GL1 - 20, 0.0); val_key(sblad_m, "burn", GL1, 0.25)
# tarang qovuq tomirlari (ko'rinadigan qizil chiziqlar): sirtdagi noise ingichka chiziqlar
GLX = 0.28; GH = 0.2; GR = 0.055
stu_glass_m = mat("stu_glass_m", (1.0, 1.0, 1.0), 0.02, trans=1.0)
sliq_m = liquid_mat("glass_liq", strength=1.3, alpha=0.9, scale=30.0)
levels = []
for sx in (-1, 1):
    p = STU + Vector((sx * GLX, 0.0, 0.0))
    open_glass(f"stu_glass{sx}", GR, GH, tuple(p), glass_m, stu)
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=GR - 0.003, depth=1.0, location=(0, 0, 0.5)); lq = bpy.context.object
    lq.name = f"stu_liq{sx}"; bpy.ops.object.transform_apply(location=True); lq.data.materials.append(sliq_m)
    for p_ in lq.data.polygons: p_.use_smooth = True
    lq.location = tuple(p + Vector((0, 0, 0.003))); lq.parent = None
    for f, h in ((1, 0.18), (STAKAN + 6, 0.18), (GL1 - 8, 0.014), (GL1, 0.012)):
        key(lq, f, scale=(1, 1, h))
    for fc in fcurves(lq):
        for k in fc.keyframe_points: k.interpolation = "LINEAR"
    levels.append(lq)
    # oqim: stakan tubidan qovuqqa (u=0 stakanda)
    pts = [(sx * GLX, 0, 0.02), (sx * GLX, 0, 0.22), (sx * 0.25, 0, 0.32), (sx * 0.15, 0, 0.36), (sx * 0.05, 0, 0.32)]
    st = P.tube(f"stream{sx}", catmull([tuple(STU + Vector(q)) for q in pts], 0.006), 0.0055, None)
    st.data.materials.clear()
    levels.append(st)
stream_m = train_mat("stream_m", (1.0, 0.8, 0.12), count=9.0, base=0.25, alpha=0.45)
for o in levels:
    if o.name.startswith("stream"): o.data.materials.append(stream_m)
for f, ph in ((1, 0.0), (GL1, -14.0)): val_key(stream_m, "phase", f, ph)
interp(stream_m.node_tree, "LINEAR")
for f, a in ((1, 0.0), (STAKAN + 4, 0.0), (STAKAN + 9, 1.0), (GL1 - 8, 1.0), (GL1, 0.2)): val_key(stream_m, "amp", f, a)
vis(stu, STU_SHOTS); vis(sbE, STU_SHOTS)
for o in levels: vis(o, STU_SHOTS)
# stakan va qovuq oqimlari faqat oqim boshlangach
for o in levels:
    if o.name.startswith("stream"): vis(o, [(STAKAN + 4, GL1)])

# ======================================================================
# 5) MUSHAK KESIMI (60,0,0): qovuq devori tolalari cho'ziladi
# ======================================================================
SEC = Vector((60, 0, 0))
sec = empty("sec", tuple(SEC))
plane("sec_floor", (8, 8), tuple(SEC + Vector((0, 0, -0.35))), mat("sec_floor_m", (0.01, 0.006, 0.006), 0.3, coat=0.6), parent=sec)
mE = empty("musE", (0, 0, 0))
def muscle_mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; b = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord"); wv = N.new("ShaderNodeTexWave"); wv.bands_direction = "X"
    wv.inputs["Scale"].default_value = 60.0; wv.inputs["Distortion"].default_value = 3.0; wv.inputs["Detail"].default_value = 3
    L.new(tc.outputs["Object"], wv.inputs["Vector"])
    weak = value_node(m, "weak", 0.0)
    cr = N.new("ShaderNodeValToRGB"); L.new(wv.outputs["Fac"], cr.inputs[0])
    cr.color_ramp.elements[0].color = (0.42, 0.04, 0.05, 1); cr.color_ramp.elements[1].color = (0.85, 0.22, 0.2, 1)
    c2 = N.new("ShaderNodeMix"); c2.data_type = "RGBA"; L.new(weak, c2.inputs["Factor"]); L.new(cr.outputs[0], c2.inputs[6])
    c2.inputs[7].default_value = (0.88, 0.62, 0.56, 1)
    L.new(c2.outputs[2], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.35
    b.inputs["Subsurface Weight"].default_value = 0.35; b.inputs["Subsurface Scale"].default_value = 0.01
    b.inputs["Coat Weight"].default_value = 0.7
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.4; L.new(wv.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs[0], b.inputs["Normal"])
    return m
mus_m = muscle_mat("muscle")
rm = random.Random(9)
FIB = []
for row in range(5):
    for col in range(4):
        z = 0.06 + row * 0.085 + rm.uniform(-0.01, 0.01); y = -0.22 + col * 0.09
        ph = rm.uniform(0, 6.28); amp = rm.uniform(0.008, 0.018)
        pts = [(-0.85 + i * 0.1, y + amp * math.cos(i * 0.9 + ph) * 0.5, z + amp * math.sin(i * 1.1 + ph)) for i in range(18)]
        o = P.tube(f"fiber{row}_{col}", pts, 0.036 + rm.uniform(-0.004, 0.004), mus_m, mE)
        FIB.append(o)
uro_m = mat("urothelium", (0.98, 0.72, 0.68), 0.25, sss=0.5, sss_scale=0.01, coat=1.0)
box("uro", (1.75, 0.55, 0.07), (0, -0.09, 0.5), uro_m, parent=mE)
box("serosa", (1.75, 0.55, 0.04), (0, -0.09, -0.01), mat("serosa", (0.85, 0.6, 0.5), 0.4, sss=0.3, sss_scale=0.01), parent=mE)
box("mus_back", (1.75, 0.08, 0.5), (0, 0.17, 0.25), mat("mus_back_m", (0.35, 0.05, 0.05), 0.5, sss=0.2, sss_scale=0.01), parent=mE)
# tepada bosayotgan siydik qatlami
uliq = box("mus_urine", (1.75, 0.55, 0.3), (0, -0.09, 0.69), liquid_mat("mus_urine_m", strength=0.7, alpha=0.65, scale=4.0), parent=mE)
MU0, MU1 = S["muscle"]
for f, sx, sz in ((1, 1.0, 1.0), (MU0 + 8, 1.0, 1.0), (MU1 - 10, 1.6, 0.55), (MU1, 1.65, 0.52)):
    key(mE, f, scale=(sx, 1.0, sz))
ease_keys(mE)
val_key(mus_m, "weak", 1, 0.0); val_key(mus_m, "weak", MU0 + 14, 0.0); val_key(mus_m, "weak", MU1 - 6, 0.75)
mE.location = tuple(SEC); mE.parent = sec; mE.matrix_parent_inverse = sec.matrix_world.inverted()
vis(sec, MUS_SHOTS); vis(mE, MUS_SHOTS)

# ======================================================================
# 6) QOVUQ ICHI (0,80,0): burmali g'or + sariq ko'l + bakteriyalar
# ======================================================================
CAVE = Vector((0, 80, 0))
cave_root = empty("cave_root", tuple(CAVE))
bpy.ops.mesh.primitive_uv_sphere_add(segments=180, ring_count=90, radius=1.0, location=(0, 0, 0))
cave = bpy.context.object; cave.name = "cave"
cave.scale = (3.0, 1.9, 1.6); bpy.ops.object.transform_apply(scale=True)
bm_ = bmesh.new(); bm_.from_mesh(cave.data); bmesh.ops.reverse_faces(bm_, faces=bm_.faces); bm_.to_mesh(cave.data); bm_.free()
for p_ in cave.data.polygons: p_.use_smooth = True
ruga = bpy.data.textures.new("trab", "MARBLE"); ruga.marble_type = "SHARP"; ruga.noise_basis_2 = "SIN"
ruga.turbulence = 5.0; ruga.noise_scale = 0.45; ruga.noise_depth = 2
d = cave.modifiers.new("rug", "DISPLACE"); d.texture = ruga; d.texture_coords = "LOCAL"; d.strength = -0.22; d.mid_level = 0.5
def cave_material():
    m = bpy.data.materials.new("cave_wall"); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    b = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord"); obj = tc.outputs["Object"]
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2.5; nz.inputs["Detail"].default_value = 6; L.new(obj, nz.inputs[0])
    cr = N.new("ShaderNodeValToRGB"); L.new(nz.outputs["Fac"], cr.inputs[0])
    cr.color_ramp.elements[0].color = (0.75, 0.33, 0.3, 1); cr.color_ramp.elements[1].color = (1.0, 0.68, 0.62, 1)
    vn = N.new("ShaderNodeTexNoise"); vn.inputs["Scale"].default_value = 1.6; vn.inputs["Distortion"].default_value = 0.8; L.new(obj, vn.inputs[0])
    vr = N.new("ShaderNodeMapRange"); L.new(vn.outputs["Fac"], vr.inputs["Value"]); vr.inputs["From Min"].default_value = 0.48; vr.inputs["From Max"].default_value = 0.5
    vr2 = N.new("ShaderNodeMapRange"); L.new(vn.outputs["Fac"], vr2.inputs["Value"]); vr2.inputs["From Min"].default_value = 0.52; vr2.inputs["From Max"].default_value = 0.5
    vein = P.math_n(N, L, "MULTIPLY", vr.outputs[0], vr2.outputs[0])
    c1 = N.new("ShaderNodeMix"); c1.data_type = "RGBA"; L.new(vein, c1.inputs["Factor"]); L.new(cr.outputs[0], c1.inputs[6])
    c1.inputs[7].default_value = (0.45, 0.03, 0.05, 1)
    burn = value_node(m, "burn", 0.0)
    c2 = N.new("ShaderNodeMix"); c2.data_type = "RGBA"; L.new(burn, c2.inputs["Factor"]); L.new(c1.outputs[2], c2.inputs[6])
    c2.inputs[7].default_value = (0.8, 0.04, 0.03, 1)
    L.new(c2.outputs[2], b.inputs["Base Color"])
    b.inputs["Emission Color"].default_value = (1.0, 0.08, 0.03, 1)
    L.new(P.math_n(N, L, "MULTIPLY", burn, P.math_n(N, L, "MULTIPLY", nz.outputs["Fac"], 1.2)), b.inputs["Emission Strength"])
    b.inputs["Roughness"].default_value = 0.3; b.inputs["Coat Weight"].default_value = 1.0; b.inputs["Coat Roughness"].default_value = 0.03
    b.inputs["Subsurface Weight"].default_value = 0.3; b.inputs["Subsurface Scale"].default_value = 0.03
    b.inputs["Subsurface Radius"].default_value = (1.0, 0.3, 0.2)
    bn = N.new("ShaderNodeTexNoise"); bn.inputs["Scale"].default_value = 30; bn.inputs["Detail"].default_value = 8; L.new(obj, bn.inputs[0])
    bmp = N.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = 0.25; bmp.inputs["Distance"].default_value = 0.01
    L.new(bn.outputs["Fac"], bmp.inputs["Height"]); L.new(bmp.outputs[0], b.inputs["Normal"])
    return m
cave_m = cave_material(); cave.data.materials.append(cave_m); cave.parent = cave_root
CA0, CA1 = S["cave"]; BA0, BA1 = S["bact"]
val_key(cave_m, "burn", 1, 0.0); val_key(cave_m, "burn", BA0 + 10, 0.0); val_key(cave_m, "burn", BA1, 0.5)
POOL_Z = -0.75
pool_m = liquid_mat("pool_urine", strength=0.45, alpha=0.92, scale=2.5, col0=(0.5, 0.26, 0.01), col1=(0.95, 0.68, 0.08))
pool = plane("pool", (6.2, 3.8), (0, 0, 0), pool_m); pool.parent = cave_root; pool.location = (0, 0, POOL_Z)
rc = random.Random(5)
for i in range(40):
    o = sphere(f"cmote{i}", rc.uniform(0.005, 0.012), (0, 0, 0), glow_mat("cmote_m", (1.0, 0.85, 0.4), 4.0) if i == 0 else bpy.data.materials["cmote_m"], sub=1, parent=cave_root, world=False)
    p0 = Vector((rc.uniform(-2.4, 2.4), rc.uniform(-1.1, 1.1), rc.uniform(-0.6, 0.6)))
    key(o, CA0, loc=tuple(p0)); key(o, BA1, loc=tuple(p0 + Vector((rc.uniform(-0.1, 0.1), 0, 0.2))))
    interp(o, "LINEAR", "location")
# bakteriyalar: tayoqchalar, har ~7 kadrda bo'linadi
def bact_material():
    m = bpy.data.materials.new("bact"); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; b = N["Principled BSDF"]
    oi = N.new("ShaderNodeObjectInfo")
    c = N.new("ShaderNodeMix"); c.data_type = "RGBA"; L.new(oi.outputs["Random"], c.inputs["Factor"])
    c.inputs[6].default_value = (0.08, 0.38, 0.04, 1); c.inputs[7].default_value = (0.03, 0.28, 0.16, 1)
    L.new(c.outputs[2], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.3; b.inputs["Coat Weight"].default_value = 1.0
    b.inputs["Subsurface Weight"].default_value = 0.5; b.inputs["Subsurface Scale"].default_value = 0.004
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.3
    b.inputs["Emission Color"].default_value = (0.5, 1.0, 0.3, 1)
    L.new(P.math_n(N, L, "MULTIPLY", lw.outputs["Facing"], 0.9), b.inputs["Emission Strength"])
    tc = N.new("ShaderNodeTexCoord"); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 90; L.new(tc.outputs["Object"], nz.inputs[0])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.3; L.new(nz.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs[0], b.inputs["Normal"])
    return m
bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=1.0, location=(0, 0, 0)); bme = bpy.context.object
for v in bme.data.vertices:
    v.co.x *= 0.011; v.co.y *= 0.011
    v.co.z = (v.co.z * 0.011) + (0.018 if v.co.z > 0 else -0.018)
for p_ in bme.data.polygons: p_.use_smooth = True
bact_me = bme.data; bact_me.materials.append(bact_material()); bpy.data.objects.remove(bme)
BC = Vector((0.6, -0.4, POOL_Z + 0.009))            # koloniya markazi (g'or mahalliy)
rb = random.Random(21)
cells = []                                           # (pos, angle, appear_frame, parent_pos)
for i in range(5):
    a = rb.uniform(0, 6.28); pp = BC + Vector((rb.uniform(-0.12, 0.12), rb.uniform(-0.12, 0.12), 0))
    cells.append((pp, a, 1, pp))
t = BA0 - 2
while len(cells) < 150 and t < BA1 - 4:
    t += 6
    for (pp, a, f0, _) in list(cells):
        if len(cells) >= 150: break
        a2 = a + rb.uniform(-0.8, 0.8); dv = Vector((math.cos(a2), math.sin(a2), 0)) * rb.uniform(0.05, 0.065)
        q = pp + dv
        if (q - BC).length > 0.55: q = pp - dv
        cells.append((q, a2 + rb.uniform(-0.4, 0.4), t + rb.randint(0, 4), pp))
bact_objs = []
for i, (pos, a, f0, pp) in enumerate(cells):
    o = bpy.data.objects.new(f"bact{i}", bact_me); sc.collection.objects.link(o); o.parent = cave_root
    o.rotation_euler = (R(90), 0, a + math.pi / 2)
    if f0 > 1:
        key(o, 1, loc=tuple(pp), scale=(0.01,) * 3); key(o, f0, loc=tuple(pp), scale=(0.3, 0.3, 0.3))
        key(o, f0 + 5, loc=tuple(pos), scale=(1, 1, 1))
    else:
        o.location = pos
    bact_objs.append(o)
print("bakteriyalar:", len(bact_objs))
vis(cave_root, CAVE_SHOTS)

# ======================================================================
# 7) KAMERALAR
# ======================================================================
def at(obj, f, local=(0, 0, 0)):
    sc.frame_set(f); return Vector(tuple(obj.matrix_world @ Vector(local)))
def follow(name, obj, local, f0, f1, step=2):
    t_ = empty(name, (0, 0, 0))
    for f in range(f0, f1 + 1, step): key(t_, f, loc=tuple(at(obj, f, local)))
    return t_
# 1 ilgak: poldan tizzalar -> qoringa push-in
hT = empty("hookT", (0, 0, 0))
key(hT, HO0, loc=(SEAT.x - 0.36, SEAT.y - 0.05, 0.52)); key(hT, HO1, loc=(SEAT.x - 0.1, SEAT.y, 0.74))
c = shot_cam("hook", (0, 0, 0), hT, 16, 4.0, focus=hT)
path_keys(c, ((HO0, (SEAT.x - 0.02, SEAT.y - 1.45, 0.12)), (HO1, (SEAT.x - 0.08, SEAT.y - 0.62, 0.45))))
for fc in fcurves(c):
    for k in fc.keyframe_points: k.interpolation = "QUAD"; k.easing = "EASE_IN"
lens_keys(c, ((HO0, 15), (HO1, 21)))
shake(c, HO0, HO1, 0.004, 1, decay=False)
# 2 yuz: f/2, sekin push-in
fT = follow("faceT", headE, (0, 0.07, 0.06), FA0, FA1)
h0 = at(headE, FA0, (0, 0.07, 0.06))
c = shot_cam("face", (0, 0, 0), fT, 55, 2.0, focus=fT)
path_keys(c, ((FA0, tuple(h0 + Vector((-0.66, -0.26, 0.05)))), (FA1, tuple(h0 + Vector((-0.5, -0.17, 0.03))))))
interp(c, "LINEAR", "location")
# 3 rentgen: qovuq shishadi, crash zoom
def og(f, local): return at(orgF, f, local)
xT = empty("xfillT", tuple(og(XF0 + 30, tuple(BL))))
b0 = Vector(xT.location)
c = shot_cam("xfill", (0, 0, 0), xT, 24, 4.0, focus=xT)
path_keys(c, ((XF0, tuple(b0 + Vector((0.2, -0.85, 0.06)))), (XF1, tuple(b0 + Vector((0.1, -0.52, 0.02))))))
lens_keys(c, ((XF0, 22), (XF0 + 3, 40), (XF0 + 6, 52), (XF1, 58)))
shake(c, XF0 + 3, XF0 + 14, 0.01, 2)
# 4 studiya: past burchak, aylanma
sT = empty("stuT", tuple(STU + Vector((0, 0.02, 0.2))))
c = shot_cam("glass", (0, 0, 0), sT, 24, 5.6, focus=sT, clip=0.005)
orbit(c, GL0, GL1, tuple(STU + Vector((0, 0.02, 0.0))), 1.3, 1.1, -28, 22, 0.12, 0.2)
# 5 kunlar: yonlama siljish
dT = empty("daysT", (SEAT.x - 0.45, SEAT.y - 0.1, 0.9))
c = shot_cam("days", (0, 0, 0), dT, 22, 4.0, focus=dT)
path_keys(c, ((DA0, (SEAT.x + 0.85, SEAT.y - 1.7, 1.35)), (DA1, (SEAT.x + 0.35, SEAT.y - 1.85, 1.25))))
interp(c, "LINEAR", "location")
# 6 mushak: past burchak, yonlama siljish
mT = empty("musT", tuple(SEC + Vector((0, -0.25, 0.3))))
c = shot_cam("muscle", (0, 0, 0), mT, 28, 5.6, focus=mT)
path_keys(c, ((MU0, tuple(SEC + Vector((-0.6, -1.25, 0.42)))), (MU1, tuple(SEC + Vector((0.4, -1.35, 0.5))))))
interp(c, "LINEAR", "location")
# 7 qolgan siydik: yondan aylanma
c0 = og((XR0 + XR1) // 2, tuple(BL)); rT = empty("residT", tuple(c0))
c = shot_cam("xresid", (0, 0, 0), rT, 45, 4.0, focus=rT)
orbit(c, XR0, XR1, tuple(c0), 0.5, 0.42, 70, 25, 0.06, 0.02)
# 8 g'or: bo'ylab uchish
cT = empty("caveT", (0, 0, 0))
c = shot_cam("cave", (0, 0, 0), cT, 18, 8.0, focus=2.0, clip=0.01)
for f, p, t_ in ((CA0, (-2.2, 0.35, 0.3), (0.6, -0.2, -0.55)), (CA1, (-0.5, 0.05, 0.05), (1.6, -0.4, -0.75))):
    key(c, f, loc=tuple(CAVE + Vector(p))); key(cT, f, loc=tuple(CAVE + Vector(t_)))
interp(c, "LINEAR", "location"); interp(cT, "LINEAR", "location")
lens_keys(c, ((CA0, 16), (CA1, 20)))
# 9 bakteriyalar: makro, crash zoom
bT = empty("bactT", tuple(CAVE + BC + Vector((0, 0, 0.02))))
c = shot_cam("bact", (0, 0, 0), bT, 26, 5.6, focus=bT, clip=0.005)
path_keys(c, ((BA0, tuple(CAVE + BC + Vector((-0.45, -0.75, 0.5)))), (BA1, tuple(CAVE + BC + Vector((-0.3, -0.55, 0.36))))))
lens_keys(c, ((BA0, 24), (BA0 + 3, 34), (BA0 + 6, 40), (BA1, 46)))
shake(c, BA0 + 2, BA0 + 12, 0.008, 9)
# 10 og'riq: past burchak, qo'l kamerasi
pT = follow("painT", headE, (0, -0.15, 0.05), PA0, PA1)
c = shot_cam("pain", (0, 0, 0), pT, 20, 3.5, focus=pT)
path_keys(c, ((PA0, (SEAT.x - 0.35, SEAT.y - 0.95, 0.5)), (PA1, (SEAT.x - 0.28, SEAT.y - 0.75, 0.58))))
lens_keys(c, ((PA0, 18), (PA0 + 3, 24), (PA1, 26)))
shake(c, PA0 + 2, PA1, 0.012, 10, decay=False)
# 11 keng rentgen: past burchakdan ko'tariladi
w0 = og((XW0 + XW1) // 2, (0, 0.05, 0)); wT = empty("xwideT", tuple(w0))
c = shot_cam("xwide", (0, 0, 0), wT, 28, 5.0, focus=wT)
path_keys(c, ((XW0, tuple(w0 + Vector((0.3, -1.05, -0.45)))), (XW1, tuple(w0 + Vector((0.18, -0.9, -0.12))))))
interp(c, "LINEAR", "location")
# 12 orqaga oqim: yondan-orqadan, siydik yo'llari
k0 = og((XB0 + XB1) // 2, (0.03, 0.03, -0.01)); kbT = empty("xbackT", tuple(k0))
c = shot_cam("xback", (0, 0, 0), kbT, 34, 5.0, focus=kbT)
path_keys(c, ((XB0, tuple(k0 + Vector((0.6, 0.05, -0.02)))), (XB1, tuple(k0 + Vector((0.5, 0.2, 0.06))))))
interp(c, "LINEAR", "location")
# 13 buyrak: orqadan, "jiddiy" da crash zoom
kk = og((KI0 + KI1) // 2, (0.07, 0.175, -0.05)); kT = empty("kidT", tuple(kk))
c = shot_cam("kidney", (0, 0, 0), kT, 40, 4.0, focus=kT)
path_keys(c, ((KI0, tuple(kk + Vector((0.5, 0.62, 0.08)))), (JIDDIY, tuple(kk + Vector((0.38, 0.5, 0.05)))), (KI1, tuple(kk + Vector((0.34, 0.46, 0.04))))))
lens_keys(c, ((KI0, 24), (JIDDIY - 1, 27), (JIDDIY + 2, 38), (KI1, 40)))
shake(c, JIDDIY, JIDDIY + 14, 0.006, 13)
# 14 signal: qovuqdan miyaga, kamera nishoni impuls bilan ko'tariladi
gT = empty("sigT", (0, 0, 0))
for f, loc in ((SG0, (0, 0.05, 0)), (SG0 + 22, (0, 0.5, 0)), (SG1, (0, 0.6, 0.02))):
    key(gT, f, loc=tuple(og(f, loc)))
ease_keys(gT)
g0 = og(SG0, (0, 0.25, 0))
c = shot_cam("signal", (0, 0, 0), gT, 30, 4.0, focus=gT)
path_keys(c, ((SG0, tuple(g0 + Vector((0.4, -1.4, -0.3)))), (SG1, tuple(g0 + Vector((0.3, -1.25, 0.15))))))
interp(c, "LINEAR", "location")
# 15 final: past burchak 16 mm, turayotgan Megan, kamera chekinadi
fiT = follow("finalT", headE, (0, -0.1, 0.0), FI0, FI1)
c = shot_cam("final", (0, 0, 0), fiT, 16, 4.0, focus=fiT)
path_keys(c, ((FI0, (SEAT.x - 0.55, SEAT.y - 0.85, 0.22)), (FI1, (SEAT.x - 0.35, SEAT.y - 1.3, 0.28))))
shake(c, FI0 + 2, FI0 + 14, 0.015, 15)
for f, n in SHOTS:
    sc.timeline_markers.new(n, frame=f).camera = CAMS[n]
sc.camera = CAMS["hook"]

# ======================================================================
# 8) YORUG'LIK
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
WCOL = {"x": (0.002, 0.004, 0.012), "stu": (0.001, 0.001, 0.0015), "cave": (0.02, 0.004, 0.003), "mus": (0.004, 0.002, 0.002)}
KIND = {"hook": "room", "face": "room", "days": "room", "pain": "room", "final": "room",
        "xfill": "x", "xresid": "x", "xwide": "x", "xback": "x", "kidney": "x", "signal": "x",
        "glass": "stu", "muscle": "mus", "cave": "cave", "bact": "cave"}
def set_world(f, kind):
    s1, s2 = (0.35, 0.0) if kind == "room" else (0.0, 1.0)
    for bgn, v in ((bg_sky, s1), (bg_dk, s2)):
        bgn.inputs[1].default_value = v; bgn.inputs[1].keyframe_insert("default_value", frame=f)
    bg_dk.inputs[0].default_value = (*WCOL.get(kind, (0, 0, 0)), 1); bg_dk.inputs[0].keyframe_insert("default_value", frame=f)
for f, n in SHOTS: set_world(f, KIND[n])
interp(w.node_tree, "CONSTANT")
# xona: deraza quyoshi (chapdan, -X) + iliq to'ldiruvchi
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sc.collection.objects.link(sun)
sun.data.angle = R(2.0); sun.data.color = (1.0, 0.9, 0.78); sun.rotation_euler = (R(58), 0, R(-75))
for f, e in lights_for(ROOM_SHOTS, 3.5): sun.data.energy = e; sun.data.keyframe_insert("energy", frame=f)
for f in range(DA0, DA1 + 1, 8):
    for ff, e, col in ((f, 4.5, (1.0, 0.85, 0.65)), (f + 4, 0.05, (0.4, 0.5, 1.0))):
        sun.data.energy = e; sun.data.keyframe_insert("energy", frame=ff)
        sun.data.color = col; sun.data.keyframe_insert("color", frame=ff)
sun.data.energy = 0; sun.data.keyframe_insert("energy", frame=DA1 + 1); sun.data.color = (1.0, 0.9, 0.78); sun.data.keyframe_insert("color", frame=DA1 + 1)
for a, b in rng("pain", "final"):
    sun.data.energy = 3.5; sun.data.keyframe_insert("energy", frame=a); sun.data.energy = 0.0; sun.data.keyframe_insert("energy", frame=b + 1)
interp(sun.data, "CONSTANT")
for f in range(DA0, DA1 + 1, 8):
    win_glass.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 3.0
    win_glass.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
    win_glass.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.08
    win_glass.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].keyframe_insert("default_value", frame=f + 4)
win_glass.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 3.0
win_glass.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].keyframe_insert("default_value", frame=DA1 + 1)
interp(win_glass.node_tree, "CONSTANT")
chestT = empty("chestT", (SEAT.x - 0.1, SEAT.y, 0.95))
area("room_key", (SEAT.x - 1.0, SEAT.y - 0.6, 1.9), 1.3, (1.0, 0.9, 0.8), lights_for(ROOM_SHOTS, 170.0), target=chestT)
area("room_fill", (SEAT.x + 1.2, SEAT.y - 1.6, 1.4), 1.2, (0.85, 0.9, 1.0), lights_for(ROOM_SHOTS, 80.0), target=chestT)
area("room_rim", (SEAT.x + 0.9, SEAT.y + 1.1, 2.0), 0.8, (1.0, 0.75, 0.5), lights_for(ROOM_SHOTS, 120.0), target=chestT)
area("room_under", (SEAT.x - 0.4, SEAT.y - 1.0, 0.25), 0.8, (1.0, 0.9, 0.8), lights_for(rng("hook"), 25.0), target=chestT)
area("pain_red", (SEAT.x - 0.6, SEAT.y - 0.9, 0.5), 1.0, (1.0, 0.06, 0.03), [(1, 0), (PA0 + 5, 380), (PA0 + 9, 110), (PA0 + 22, 320), (PA0 + 27, 90), (PA1 + 1, 0)], target=chestT)
# rentgen
XC = Vector((STAND[0], STAND[1], 1.0))
xTgt = empty("xTgt", tuple(XC))
area("x_rim", tuple(XC + Vector((-0.8, 1.4, 0.5))), 1.0, (0.3, 0.6, 1.0), lights_for(X_SHOTS, 30.0), target=xTgt)
area("x_key", tuple(XC + Vector((0.6, -0.8, 0.4))), 0.8, (1.0, 0.92, 0.88), lights_for(X_SHOTS, 18.0), target=xTgt)
area("x_red", tuple(XC + Vector((0.4, -0.6, 0.1))), 0.8, (1.0, 0.08, 0.03), [(1, 0), (XW0, 45), (KI1 + 1, 0)], target=xTgt)
point("x_kidglow", tuple(Vector(kk) + Vector((0.08, 0.1, 0))), 0.05, (1.0, 0.1, 0.03), [(1, 0), (JIDDIY, 0), (JIDDIY + 1, 6), (KI1 + 1, 0)])
# studiya
area("stu_key", tuple(STU + Vector((-0.6, -0.7, 0.9))), 0.8, (1.0, 0.95, 0.9), lights_for(STU_SHOTS, 60.0), target=sT)
area("stu_rim", tuple(STU + Vector((0.6, 0.7, 0.7))), 0.8, (1.0, 0.75, 0.4), lights_for(STU_SHOTS, 80.0), target=sT)
area("stu_strip", tuple(STU + Vector((0.0, 0.5, 0.9))), 1.0, (0.7, 0.8, 1.0), lights_for(STU_SHOTS, 25.0), target=sT, shape=(1.2, 0.08))
# mushak
area("mus_key", tuple(SEC + Vector((-1.0, -1.6, 1.6))), 1.6, (1.0, 0.92, 0.88), lights_for(MUS_SHOTS, 160.0), target=mT)
area("mus_rim", tuple(SEC + Vector((1.2, 1.2, 1.4))), 1.2, (1.0, 0.8, 0.3), lights_for(MUS_SHOTS, 180.0), target=mT)
area("mus_fill", tuple(SEC + Vector((1.5, -1.4, 0.3))), 1.0, (0.55, 0.7, 1.0), lights_for(MUS_SHOTS, 70.0), target=mT)
# g'or
cl1 = area("cave_key", tuple(CAVE + Vector((-1.0, -0.6, 0.6))), 1.2, (1.0, 0.9, 0.85), lights_for(CAVE_SHOTS, 35.0), target=cT)
cl2 = area("cave_key2", tuple(CAVE + Vector((1.2, -0.5, 0.6))), 1.0, (1.0, 0.75, 0.7), lights_for(CAVE_SHOTS, 25.0), target=bT)
point("cave_pool", tuple(CAVE + Vector((0.2, 0, POOL_Z + 0.25))), 0.6, (1.0, 0.8, 0.2), lights_for(CAVE_SHOTS, 35.0))
point("cave_pool2", tuple(CAVE + Vector((-1.6, 0, POOL_Z + 0.25))), 0.6, (1.0, 0.8, 0.2), lights_for(CAVE_SHOTS, 25.0))
cl3 = area("bact_top", tuple(CAVE + BC + Vector((-0.3, -0.4, 0.7))), 0.6, (0.9, 1.0, 0.85), lights_for(rng("bact"), 14.0), target=bT)

for l_ in (cl1, cl2, cl3): l_.visible_glossy = False        # suyuqlikda to'rtburchak aks bermasin
stu_lights = [o for o in bpy.data.objects if o.name.startswith("stu_") and o.type == "LIGHT"]
for l_ in stu_lights: l_.visible_glossy = False

# ======================================================================
# 9) RENDER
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
