# Okeanda sho'r dengiz suvini ichish — Zack D. Films uslubida 29.9 s video (718 kadr, 24 fps, 9:16).
# Asos: zack_test/scene3.py + mixchar.py; yordamchilar zack_test/aylanish/aylanish.py dan (rentgen, kamera, materiallar);
# egri chiziqlar/miya: zack_test/burish/parts.py. Kadr rejasi: STORYBOARD.md
# Assetlar: zack_test/tools/get_dengiz.sh (+ bosh suyagi: bk_get.sh "female skull" 49c13194, gltf-transform copy)
# Render: OUT=/tmp/claude-0/frames/ SAMPLES=8 PCT=38 python -I zack_test/dengiz/dengiz.py --render
# Sinov:  FRAMES=20,70,100,190,300 PCT=30 OUT=/tmp/claude-0/test/ ... --render
import bpy, math, sys, os, random, bmesh
HERE = os.path.dirname(os.path.abspath(__file__))
ZT = os.path.dirname(HERE)
sys.path.insert(0, ZT); sys.path.insert(0, os.path.join(ZT, "burish")); sys.path.insert(0, HERE)
from mathutils import Vector, Matrix, Euler, Quaternion
import mixchar as mc

R = math.radians
OUT = os.environ.get("OUT", "/tmp/claude-0/frames/")
PH = os.environ.get("PH_DIR", "/tmp/claude-0/assets/ph/")
BK = os.environ.get("BK_DIR", "/tmp/claude-0/assets/bk/")
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
import parts as P
P.VIEWPORT_OFF = True
sc = bpy.context.scene
sc.render.fps = 24
END = 718
sc.frame_start, sc.frame_end = 1, END

# ---------------- kadrlar (ovoz so'zlariga bog'langan: kadr = round(t*24)+1, STORYBOARD.md) ----------------
SHOTS = [(1, "hook"), (31, "thirst"), (59, "scoop"), (83, "drink"), (125, "doom"), (151, "beakers"), (222, "heaps"),
         (248, "xin"), (276, "cell"), (331, "sponge"), (353, "shrink"), (400, "kidney"), (456, "compare"),
         (516, "bladder"), (551, "thirst2"), (601, "dehyd"), (633, "slump"), (659, "brain")]
S = {}
for i, (f, n) in enumerate(SHOTS):
    S[n] = (f, (SHOTS[i + 1][0] - 1) if i + 1 < len(SHOTS) else END)
def rng(*names): return [S[n] for n in names]
OCN = ("hook", "thirst", "scoop", "drink", "doom", "thirst2", "slump")
LABN = ("beakers", "heaps", "compare")
XRN = ("xin", "kidney", "bladder", "dehyd", "brain")
MICN = ("cell", "shrink")
SPGN = ("sponge",)
OCR = rng(*OCN); LABR = rng(*LABN); XR = rng(*XRN); MICR = rng(*MICN); SPGR = rng(*SPGN)
F_HALOK = 128       # "halok"
F_KOP = 238         # "ko'p"
F_GUBKA = 336       # "gubka"
F_TASH = 354        # "tashqariga"
F_KOPROQ = 495      # "ko'proq"
F_KESKIN = 624      # "keskin"
F_SUVSIZ = 638      # "suvsizlanadi"
F_MIYA = 660        # "miya"
F_QURIY = 688       # "quriy"

# ---------------- yordamchilar (qovoq.py dan) ----------------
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

def frames_vis(o, frames, lo=1, hi=END):
    """faqat berilgan kadrlarda ko'rinadi (chaqmoq/uchqun miltillashi)"""
    fs = set(frames)
    prev = None
    for f in range(lo, hi + 2):
        on = f in fs
        if on != prev:
            o.hide_render = not on; o.keyframe_insert("hide_render", frame=f); prev = on
    interp(o, "CONSTANT", "hide_render")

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
    bpy.ops.mesh.primitive_cube_add(location=(0, 0, 0)); o = bpy.context.object      # (0,0,0) da: transform_apply joylashuvni ham yozadi
    o.name = name; o.scale = [s / 2 for s in size]; bpy.ops.object.transform_apply(scale=True)
    o.location = loc; o.rotation_euler = [R(a) for a in rot]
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
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0)); o = bpy.context.object
    o.name = name; o.scale = (size[0], size[1], 1); bpy.ops.object.transform_apply(scale=True); o.data.materials.append(m)
    o.location = loc; o.rotation_euler = [R(a) for a in rot]     # transform_apply joylashuvni ham mesh'ga yozib yuboradi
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

def orbit(cam, f0, f1, center, r0, r1, a0, a1, z0, z1, step=2):
    for f in list(range(f0, f1 + 1, step)) + [f1]:
        t = (f - f0) / max(1, f1 - f0); t = t * t * (3 - 2 * t) * 0.5 + t * 0.5
        a = R(a0 + (a1 - a0) * t); rr = r0 + (r1 - r0) * t
        key(cam, f, loc=tuple(Vector(center) + Vector((rr * math.sin(a), -rr * math.cos(a), z0 + (z1 - z0) * t))))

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

def ease(t): return t * t * (3 - 2 * t)

# ---------------- rentgen / impuls materiallari (qovoq.py dan) ----------------
def xr_mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    out = N["Material Output"]; N.remove(N["Principled BSDF"])
    gl = value_node(m, "glow", 1.2)
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.35
    fac = P.math_n(N, L, "POWER", lw.outputs["Facing"], 1.6)
    em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.35, 0.75, 1.0, 1)
    L.new(P.math_n(N, L, "ADD", P.math_n(N, L, "MULTIPLY", fac, gl), 0.015), em.inputs["Strength"])
    tr = N.new("ShaderNodeBsdfTransparent")
    mx = N.new("ShaderNodeMixShader"); L.new(P.math_n(N, L, "ADD", P.math_n(N, L, "MULTIPLY", fac, 0.6), 0.04, clamp=True), mx.inputs[0])
    L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0])
    return m
def brain_mat2(name, glow=0.6):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    b = N["Principled BSDF"]; b.inputs["Subsurface Weight"].default_value = 0.5; b.inputs["Subsurface Scale"].default_value = 0.004
    b.inputs["Coat Weight"].default_value = 0.6; b.inputs["Coat Roughness"].default_value = 0.15; b.inputs["Roughness"].default_value = 0.4
    gl = value_node(m, "glow", glow); red = value_node(m, "red", 0.0)
    tc = N.new("ShaderNodeTexCoord"); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 30.0; nz.inputs["Detail"].default_value = 4
    L.new(tc.outputs["Object"], nz.inputs["Vector"])
    base = N.new("ShaderNodeMix"); base.data_type = "RGBA"; base.inputs[6].default_value = (0.78, 0.42, 0.45, 1); base.inputs[7].default_value = (0.92, 0.6, 0.6, 1)
    L.new(nz.outputs["Fac"], base.inputs["Factor"]); L.new(base.outputs[2], b.inputs["Base Color"])
    c2 = N.new("ShaderNodeMix"); c2.data_type = "RGBA"; c2.inputs[6].default_value = (1.0, 0.55, 0.65, 1); c2.inputs[7].default_value = (1.0, 0.04, 0.02, 1)
    L.new(red, c2.inputs["Factor"]); L.new(c2.outputs[2], b.inputs["Emission Color"])
    fl = P.math_n(N, L, "POWER", nz.outputs["Fac"], 4.0)
    L.new(P.math_n(N, L, "MULTIPLY", P.math_n(N, L, "ADD", fl, 0.15), gl), b.inputs["Emission Strength"])
    return m
def assign(root, m):
    for o in root.children_recursive:
        if o.type == "MESH": o.data.materials.clear(); o.data.materials.append(m)
def train_mat(name, col=(0.25, 0.55, 1.0), pcol=(0.6, 0.85, 1.0)):
    """egri bo'ylab impulslar poyezdi: 'count' ta impuls, 'phase' oshgan sari oldinga yuradi, 'amp' yorqinlik"""
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    b = N["Principled BSDF"]; b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = 0.35
    ua = N.new("ShaderNodeAttribute"); ua.attribute_name = "u"
    cnt = value_node(m, "count", 1.0); ph = value_node(m, "phase", -1.0); amp = value_node(m, "amp", 0.0); gl = value_node(m, "glow", 0.4)
    x = P.math_n(N, L, "FRACT", P.math_n(N, L, "SUBTRACT", P.math_n(N, L, "MULTIPLY", ua.outputs["Fac"], cnt), ph))
    d = P.math_n(N, L, "ABSOLUTE", P.math_n(N, L, "SUBTRACT", x, 0.5))
    p = P.math_n(N, L, "POWER", P.math_n(N, L, "SUBTRACT", 1.0, P.math_n(N, L, "DIVIDE", d, 0.12), clamp=True), 2.0)
    L.new(P.math_n(N, L, "ADD", P.math_n(N, L, "MULTIPLY", p, amp), gl), b.inputs["Emission Strength"])
    b.inputs["Emission Color"].default_value = (*pcol, 1)
    return m

def V(*a): return Vector(a)
def text_obj(name, body, loc, rot, size, m, parent=None):
    cu = bpy.data.curves.new(name, "FONT"); cu.body = body; cu.size = size; cu.align_x = "CENTER"; cu.align_y = "CENTER"
    cu.extrude = 0.00005; cu.space_line = 0.9
    o = bpy.data.objects.new(name, cu); sc.collection.objects.link(o); o.parent = parent
    o.location = loc; o.rotation_euler = [R(a) for a in rot]; cu.materials.append(m)
    return o
def ckey(idb, mode="CONSTANT", path=None): interp(idb, mode, path)

def look_quat(loc, tgt, roll=0.0):
    q = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y")
    return q @ Quaternion((0, 0, 1), R(roll))
def cam_keys(cam, f0, f1, loc_fn, tgt_fn, roll_fn=lambda f: 0.0, step=1):
    """kamera joylashuvi va burilishini har kadrda hisoblab kalitlaydi (roll = gollandcha qiyshayish)"""
    cam.rotation_mode = "QUATERNION"; prev = None
    for f in list(range(f0, f1 + 1, step)) + ([f1] if (f1 - f0) % step else []):
        p = Vector(loc_fn(f)); q = look_quat(p, tgt_fn(f), roll_fn(f))
        if prev is not None and prev.dot(q) < 0: q.negate()
        prev = q
        cam.location = p; cam.keyframe_insert("location", frame=f)
        cam.rotation_quaternion = q; cam.keyframe_insert("rotation_quaternion", frame=f)
def free_cam(name, lens, fstop=None, focus=None, clip=0.01):
    c = shot_cam(name, (0, 0, 0), None, lens, fstop, focus=focus, clip=clip)
    return c
def wpos(o, f):
    sc.frame_set(f); bpy.context.view_layer.update(); return o.matrix_world.translation.copy()

def rel_cam(name, target, lens, fstop, offsets, track=None, clip=0.003):
    e = empty(name + "_rig"); c_ = e.constraints.new("COPY_LOCATION"); c_.target = target
    c = shot_cam(name, (0, 0, 0), track or target, lens, fstop, focus=track or target, clip=clip)
    c.parent = e
    path_keys(c, offsets)
    return c
def abs_cam(name, pts, tgt_pts, lens, fstop, clip=0.002):
    t = empty(name + "_t"); path_keys(t, tgt_pts)
    c = shot_cam(name, (0, 0, 0), t, lens, fstop, focus=t, clip=clip); path_keys(c, pts)
    return c
def lerp_keys(pairs, f):
    """[(kadr, qiymat)...] bo'yicha silliq (ease) interpolatsiya"""
    if f <= pairs[0][0]: return pairs[0][1]
    for (a, va), (b, vb) in zip(pairs, pairs[1:]):
        if a <= f <= b:
            t = ease((f - a) / max(1, b - a))
            return va + (vb - va) * t if not isinstance(va, Vector) else va.lerp(vb, t)
    return pairs[-1][1]
def no_caps(o, top=True, bottom=False):
    """silindr qopqoqlarini o'chirish (koordinata bo'yicha: face.normal ga ishonma)"""
    bm = bmesh.new(); bm.from_mesh(o.data)
    zs = [v.co.z for v in bm.verts]; z0, z1 = min(zs), max(zs)
    kill = [f for f in bm.faces if len(f.verts) > 4 and ((top and all(abs(v.co.z - z1) < 1e-5 for v in f.verts)) or
                                                          (bottom and all(abs(v.co.z - z0) < 1e-5 for v in f.verts)))]
    bmesh.ops.delete(bm, geom=kill, context="FACES"); bm.to_mesh(o.data); bm.free()
def origin_bottom(o):
    zs = [v.co.z for v in o.data.vertices]; z0 = min(zs)
    for v in o.data.vertices: v.co.z -= z0
def wiggle(o, f0, f1, base_loc, amp, seed, step=3, rot_amp=0.0):
    rnd = random.Random(seed); ph = [rnd.uniform(0, 6.28) for _ in range(6)]
    for f in list(range(f0, f1 + 1, step)) + [f1]:
        t = f * 0.08
        o.location = Vector(base_loc) + Vector((amp * math.sin(t + ph[0]), amp * math.sin(0.8 * t + ph[1]), amp * math.sin(1.1 * t + ph[2])))
        o.keyframe_insert("location", frame=f)
        if rot_amp:
            o.rotation_euler = (rot_amp * math.sin(0.5 * t + ph[3]), rot_amp * math.sin(0.6 * t + ph[4]), rot_amp * math.sin(0.4 * t + ph[5]))
            o.keyframe_insert("rotation_euler", frame=f)

# ======================================================================
# 1) OKEAN: cheksiz ochiq dengiz (Ocean modifier), yog'och sol, ustun va yirtiq mato
# ======================================================================
ocean_objs = []
def O_(o): ocean_objs.append(o); return o
def sea_mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.035; b.inputs["IOR"].default_value = 1.333
    b.inputs["Specular IOR Level"].default_value = 0.6
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.6
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"
    mx.inputs[6].default_value = (0.004, 0.04, 0.065, 1); mx.inputs[7].default_value = (0.002, 0.012, 0.03, 1)
    L.new(lw.outputs["Facing"], mx.inputs["Factor"]); L.new(mx.outputs[2], b.inputs["Base Color"])
    b.inputs["Subsurface Weight"].default_value = 0.0
    return m
SEA = sea_mat("sea")
bpy.ops.mesh.primitive_plane_add(size=2, location=(0, 0, 0)); ocean = O_(bpy.context.object); ocean.name = "ocean"
om = ocean.modifiers.new("ocean", "OCEAN")
om.geometry_mode = "GENERATE"; om.spatial_size = 14; om.repeat_x = om.repeat_y = 12
om.resolution = int(os.environ.get("OCRES", 13)); om.viewport_resolution = 4
om.wave_scale = 0.4; om.choppiness = 1.1; om.wind_velocity = 5.0; om.wave_alignment = 0.2; om.random_seed = 3
om.use_normals = True
for f in (1, END + 1):
    om.time = f / 24.0; om.keyframe_insert("time", frame=f)
interp(ocean, "LINEAR")
ocean.data.materials.append(SEA)
ocean.location = (-14 * 12 / 2, -14 * 12 / 2, 0)
for p in ocean.data.polygons: p.use_smooth = True
O_(plane("horizon", (6000, 6000), (0, 0, -0.12), SEA))
# sol: 7 ta xoda (Y bo'ylab), 2 ta ko'ndalang taxta, arqon halqalari, ustun + yirtiq mato
raftE = empty("raftE", (0, 0, 0))
wood = pbr("logs", "weathered_brown_planks", 1.6, tint=(0.9, 0.82, 0.7))
wood2 = pbr("planks", "wood_planks", 2.0, tint=(0.75, 0.68, 0.6))
rope_m = mat("rope", (0.55, 0.45, 0.3), 0.9)
NL, LR = 7, 0.105
for i in range(NL):
    x = (i - (NL - 1) / 2) * (2 * LR + 0.01)
    lg = cyl(f"log{i}", LR, 2.5 + 0.12 * math.sin(i * 2.1), (x, 0.03 * math.sin(i * 1.7), 0.06), wood, rot=(90, 0, 0), parent=raftE, verts=20)
    lg.rotation_euler.y = R(3 * math.sin(i * 3.1))
RW = NL * (2 * LR + 0.01) / 2
DECK = LR + 0.11
for y in (-0.85, 0.85):
    box(f"beam{y}", (2 * RW + 0.12, 0.16, 0.05), (0, y, LR + 0.08), wood2, parent=raftE, bevel=0.01)
    for i in range(NL):
        x = (i - (NL - 1) / 2) * (2 * LR + 0.01)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.06, minor_radius=0.012, location=(x, y + 0.11, LR * 0.6 + 0.06), rotation=(0, R(90), 0))
        t_ = bpy.context.object; t_.data.materials.append(rope_m); t_.parent = raftE; t_.scale = (1, 1, 1.3)
mast = cyl("mast", 0.025, 1.7, (-RW + 0.12, 0.95, 0.85 + LR), wood2, parent=raftE, verts=12)
mast.rotation_euler = (R(-4), R(6), 0)
cloth_m = mat("cloth", (0.75, 0.68, 0.55), 0.85, sss=0.1); cloth_m.use_backface_culling = False
cl_ = plane("cloth", (0.55, 0.38), (-RW + 0.12 - 0.02, 0.95 - 0.28, 1.5 + LR), cloth_m, rot=(90, 0, 90), parent=raftE)
bpy.context.view_layer.objects.active = cl_
sub = cl_.modifiers.new("sub", "SUBSURF"); sub.levels = sub.render_levels = 3; sub.subdivision_type = "SIMPLE"
wv = cl_.modifiers.new("wave", "WAVE"); wv.height = 0.035; wv.width = 0.18; wv.speed = 0.06; wv.narrowness = 1.2
wv.time_offset = 0; wv.start_position_x = -0.3
# bo'sh shisha (suvsiz) va arqon bo'lagi — sol ustida
glass_m = mat("bottle", (0.6, 0.8, 0.7), 0.05, trans=1.0)
bt = cyl("bottle", 0.035, 0.22, (-0.35, -0.55, DECK + 0.035), glass_m, rot=(0, 90, 20), parent=raftE, verts=16)
cyl("bottle_neck", 0.013, 0.07, (-0.21, -0.5, DECK + 0.035), glass_m, rot=(0, 90, 20), parent=raftE, verts=12)
# solning chayqalishi (to'lqinlarda)
for f in range(1, END + 2, 3):
    t = f / 24.0
    raftE.location = (0, 0, 0.035 * math.sin(2 * math.pi * t / 2.9) - 0.02)
    raftE.rotation_euler = (R(2.6 * math.sin(2 * math.pi * t / 2.3)), R(2.0 * math.sin(2 * math.pi * t / 3.4 + 1.0)), R(0.5 * math.sin(t * 0.4)))
    raftE.keyframe_insert("location", frame=f); raftE.keyframe_insert("rotation_euler", frame=f)
interp(raftE, "LINEAR")
for o in [raftE] + list(raftE.children_recursive): O_(o)

# ======================================================================
# 2) BRIAN: sol ustida o'tiradi (Sitting_Idle), engashib suv oladi (IK + umurtqa egilishi), ichadi (Drinking —
#    faqat tana yuqorisi), boshini changallaydi (Sitting_Disbelief_2 — tana yuqorisi), holsizlanadi (Sitting_Dazed)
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
broot, bri, bmeshes = mc.load_character("bri", "Brian.fbx"); sc.render.fps = 24
soften(bmeshes, 0.5)
def A_(f, inplace=True):
    a = mc.load_action(f, inplace); sc.render.fps = 24; return a
def strip(arm, act, start, repeat=1.0, speed=1.0, src=None, bi=0, bo=0, hold=False, blend="REPLACE"):
    s = mc.add_strip(arm, act, start, repeat=repeat, speed=speed, blend=0, hold=hold, src=src)
    s.use_auto_blend = False; s.blend_in = bi; s.blend_out = bo; s.blend_type = blend
    return s
def span(act, n, src=None, speed=1.0):
    a, b = src or act.frame_range
    return n * speed / ((b - a) * 0.8)
LOWER = ("Hips", "UpLeg", "Leg", "Foot", "Toe")
def upper(act):
    """harakat nusxasi: Hips va oyoq kanallari o'chirilgan (o'tirgan holatga tik turgan harakatni berish)"""
    a = act.copy(); a.name = act.name + "_upper"; a.use_fake_user = True
    for fc in list(mc._fcurves(a)):
        if any(f'mixamorig:{k}' in fc.data_path for k in LOWER) and "Spine" not in fc.data_path:
            mc._channelbag_remove(a, fc)
    return a
broot.parent = raftE
BRI = Vector((0.36, 0.12, DECK - 0.01))
broot.location = BRI; broot.rotation_euler = (0, 0, R(8))
SIT = A_("Sitting_Idle.fbx"); DRINK = upper(A_("Drinking.fbx")); GRAB = upper(A_("Sitting_Disbelief_2.fbx"))
DAZE = A_("Sitting_Dazed.fbx")
strip(bri, SIT, 1, repeat=span(SIT, END + 10))
strip(bri, DRINK, 83, src=(61, 168), speed=1.25, bi=4, bo=8)          # 30fps 85 da qo'l og'izda, 115–145 bosh orqaga
strip(bri, GRAB, 546, src=(18, 112), speed=1.0, bi=6, bo=6)            # qo'llar boshda ~ 560–620
strip(bri, DAZE, 628, src=(1, 120), speed=1.0, bi=10, bo=0, hold=True)   # holsizlanib suyanadi
# engashish: umurtqani chapga (+X, suv tomonga) egish — COMBINE trekida qo'shimcha burilish
def lean_action(name, keys, bones=("Spine", "Spine1", "Spine2")):
    a = bpy.data.actions.new(name); a.use_fake_user = True
    bri.animation_data.action = a
    for f, deg_side, deg_fwd in keys:
        for b in bones:
            pb = bri.pose.bones["mixamorig:" + b]; pb.rotation_mode = "QUATERNION"
            q = Quaternion((0, 0, 1), R(deg_side / len(bones))) @ Quaternion((1, 0, 0), R(deg_fwd / len(bones)))
            pb.rotation_quaternion = q; pb.keyframe_insert("rotation_quaternion", frame=f)
    bri.animation_data.action = None
    return a
LEAN_SIGN = float(os.environ.get("LEAN_SIGN", -1.0))
LEAN = lean_action("lean", [(1, 0, 0), (54, 0, 0), (62, 48 * LEAN_SIGN, 18), (80, 48 * LEAN_SIGN, 18), (90, 0, 0), (END, 0, 0)])
tr_ = bri.animation_data.nla_tracks.new(); tr_.name = "lean"
ls_ = tr_.strips.new("lean", 1, LEAN)
if LEAN.slots: ls_.action_slot = LEAN.slots[0]
ls_.blend_type = "COMBINE"; ls_.extrapolation = "HOLD"
headE = child_of_bone("bri_head", bri, "Head")
hipsE = child_of_bone("bri_hips", bri, "Hips")
lhE = child_of_bone("bri_lh", bri, "LeftHand")
faceT = empty("faceT", (0.0, 0.07, 0.12), headE)            # ko'zlar oldi (Head: X chap, Y tepa, Z old)
mouthT = empty("mouthT", (0.0, 0.01, 0.13), headE)
# konserva bankasi: chap qo'lda (CHILD_OF -> bo'sh ob'ekt; banka o'qi qo'lning X o'qi bo'ylab)
tin_m = mat("tin", (0.62, 0.6, 0.58), 0.32, metal=1.0)
lab_m_ = mat("tin_label", (0.55, 0.08, 0.05), 0.6)
canE = empty("canE", (0.0, 0.075, 0.035), lhE); canE.rotation_euler = (0, R(90), 0)
can = cyl("can", 0.034, 0.105, (0, 0, 0), tin_m, parent=canE, verts=24); no_caps(can)
sol = can.modifiers.new("sol", "SOLIDIFY"); sol.thickness = 0.0015
cyl("can_label", 0.0345, 0.06, (0, 0, -0.005), lab_m_, parent=canE, verts=24)
can_water = cyl("can_water", 0.032, 0.002, (0, 0, 0.03), P.water_material("canw", (0.75, 0.9, 0.95)), parent=canE, verts=24)
# IK: chap qo'l suvga yetadi (59–82-kadrlar)
scoopT = empty("scoopT", (0, 0, 0))
ik = bri.pose.bones["mixamorig:LeftForeArm"].constraints.new("IK"); ik.target = scoopT; ik.chain_count = 2; ik.use_tail = True
for f, v in ((1, 0.0), (55, 0.0), (62, 1.0), (79, 1.0), (86, 0.0)):
    ik.influence = v; ik.keyframe_insert("influence", frame=f)
sw = (RW + 0.18, BRI.y - 0.28)
for f, z in ((55, 0.4), (62, 0.05), (68, -0.05), (73, -0.05), (79, 0.25)):
    scoopT.location = (sw[0], sw[1] + 0.02 * (f - 55) / 24, z); scoopT.keyframe_insert("location", frame=f)
for o in bmeshes: vis(o, OCR, recursive=False)
vis(canE, OCR)

# ======================================================================
# 3) RENTGEN: shaffof Brian (ko'k "suv" nuri -> quriganda to'q sariq/qizil), bosh suyagi, miya, oshqozon,
#    yurak, tomirlar (oq tuz impulslari), buyraklar, siydik yo'llari, siydik pufagi
# ======================================================================
def xr_dry_mat(name):
    """rentgen tana: 'dry' 0 -> ko'k (suvga to'la), 1 -> to'q sariq/qizil (suvsiz); shovqin bilan dog'-dog' o'tadi"""
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    out = N["Material Output"]; N.remove(N["Principled BSDF"])
    gl = value_node(m, "glow", 1.3); dry = value_node(m, "dry", 0.0)
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.35
    fac = P.math_n(N, L, "POWER", lw.outputs["Facing"], 1.5)
    tc = N.new("ShaderNodeTexCoord"); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.0; nz.inputs["Detail"].default_value = 3
    L.new(tc.outputs["Object"], nz.inputs["Vector"])
    k = P.math_n(N, L, "SUBTRACT", P.math_n(N, L, "MULTIPLY", dry, 1.8), nz.outputs["Fac"])
    k = P.math_n(N, L, "MULTIPLY", k, 3.0, clamp=True)
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = (0.3, 0.72, 1.0, 1); mx.inputs[7].default_value = (1.0, 0.32, 0.06, 1)
    L.new(k, mx.inputs["Factor"])
    em = N.new("ShaderNodeEmission"); L.new(mx.outputs[2], em.inputs["Color"])
    L.new(P.math_n(N, L, "ADD", P.math_n(N, L, "MULTIPLY", fac, gl), 0.02), em.inputs["Strength"])
    tr = N.new("ShaderNodeBsdfTransparent")
    mx2 = N.new("ShaderNodeMixShader"); L.new(P.math_n(N, L, "ADD", P.math_n(N, L, "MULTIPLY", fac, 0.6), 0.04, clamp=True), mx2.inputs[0])
    L.new(tr.outputs[0], mx2.inputs[1]); L.new(em.outputs[0], mx2.inputs[2]); L.new(mx2.outputs[0], out.inputs[0])
    return m
xbody = xr_dry_mat("xr_body")
ghosts = []
for o in bmeshes:
    if "Eyelash" in o.name or "Sneakers" in o.name: continue
    g = o.copy(); g.name = o.name + "_xray"; sc.collection.objects.link(g)
    g.animation_data_clear()
    for slot in g.material_slots: slot.link = "OBJECT"; slot.material = xbody
    ghosts.append(g)
for g in ghosts: vis(g, XR, recursive=False)
for o in bmeshes: vis(o, OCR, recursive=False)
val_key(xbody, "dry", 1, 0.0); val_key(xbody, "dry", F_KESKIN - 6, 0.0); val_key(xbody, "dry", S["dehyd"][1], 1.0)
val_key(xbody, "glow", 1, 1.3); val_key(xbody, "glow", S["dehyd"][1], 1.6)
def bone_mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    out = N["Material Output"]; N.remove(N["Principled BSDF"])
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.5
    fac = P.math_n(N, L, "POWER", lw.outputs["Facing"], 1.2)
    gl = value_node(m, "glow", 1.3)
    em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.82, 0.92, 1.0, 1)
    L.new(P.math_n(N, L, "ADD", P.math_n(N, L, "MULTIPLY", fac, gl), 0.05), em.inputs["Strength"])
    tr = N.new("ShaderNodeBsdfTransparent")
    mx = N.new("ShaderNodeMixShader"); L.new(P.math_n(N, L, "ADD", P.math_n(N, L, "MULTIPLY", fac, 0.6), 0.06, clamp=True), mx.inputs[0])
    L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0])
    return m
SKULL = BK + "49c13194_u.glb"
SK_S = float(os.environ.get("SK_S", 0.88)); SK_Y = float(os.environ.get("SK_Y", -0.02)); SK_Z = float(os.environ.get("SK_Z", 0.03))
if os.path.exists(SKULL) and not os.environ.get("NOSKULL"):
    skullE = empty("skullE", (0, SK_Y, SK_Z), headE); skullE.rotation_euler = (R(-90), 0, 0); skullE.scale = (SK_S,) * 3
    _before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=SKULL)
    for o in [o for o in bpy.data.objects if o not in _before]:
        if o.type == "MESH" and o.name.startswith("Text"): bpy.data.objects.remove(o, do_unlink=True)
    skm = bone_mat("xr_bone")
    for o in [o for o in bpy.data.objects if o not in _before]:
        if o.parent is None: o.parent = skullE
        if o.type == "MESH": o.data.materials.clear(); o.data.materials.append(skm)
    vis(skullE, XR)
def glow_mat(name, col, strength=2.0, alpha=0.85):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    b = N["Principled BSDF"]; b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = 0.3
    b.inputs["Coat Weight"].default_value = 0.5; b.inputs["Emission Color"].default_value = (*col, 1)
    gl = value_node(m, "glow", strength)
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.4
    L.new(P.math_n(N, L, "MULTIPLY", P.math_n(N, L, "ADD", lw.outputs["Facing"], 0.35), gl), b.inputs["Emission Strength"])
    b.inputs["Alpha"].default_value = alpha
    return m
# miya: pushti -> quriganda jigarrang, bujmaygan ("dry")
def brain_dry_mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    b = N["Principled BSDF"]; b.inputs["Subsurface Weight"].default_value = 0.4; b.inputs["Subsurface Scale"].default_value = 0.004
    b.inputs["Coat Weight"].default_value = 0.6; b.inputs["Coat Roughness"].default_value = 0.15; b.inputs["Roughness"].default_value = 0.4
    gl = value_node(m, "glow", 0.9); dry = value_node(m, "dry", 0.0)
    tc = N.new("ShaderNodeTexCoord"); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 30.0; nz.inputs["Detail"].default_value = 4
    L.new(tc.outputs["Object"], nz.inputs["Vector"])
    base = N.new("ShaderNodeMix"); base.data_type = "RGBA"; base.inputs[6].default_value = (0.8, 0.42, 0.45, 1); base.inputs[7].default_value = (0.95, 0.62, 0.62, 1)
    L.new(nz.outputs["Fac"], base.inputs["Factor"])
    d = N.new("ShaderNodeMix"); d.data_type = "RGBA"; L.new(base.outputs[2], d.inputs[6]); d.inputs[7].default_value = (0.28, 0.12, 0.06, 1)
    L.new(dry, d.inputs["Factor"]); L.new(d.outputs[2], b.inputs["Base Color"])
    e = N.new("ShaderNodeMix"); e.data_type = "RGBA"; e.inputs[6].default_value = (1.0, 0.55, 0.65, 1); e.inputs[7].default_value = (1.0, 0.12, 0.03, 1)
    L.new(dry, e.inputs["Factor"]); L.new(e.outputs[2], b.inputs["Emission Color"])
    fl = P.math_n(N, L, "POWER", nz.outputs["Fac"], 4.0)
    L.new(P.math_n(N, L, "MULTIPLY", P.math_n(N, L, "ADD", fl, 0.15), gl), b.inputs["Emission Strength"])
    return m
xb_m = brain_dry_mat("xbrain_m")
brainE = empty("brainE", (0, 0.1, 0.02), headE)
xbrain, _ = P.build_brain("xbrain", brainE, size=float(os.environ.get("BR_S", 0.082)))
xbrain.rotation_euler = (R(-90), 0, 0)
for o in xbrain.children_recursive:
    if o.type == "MESH":
        o.data.materials.clear(); o.data.materials.append(xb_m)
        dsp = o.modifiers.new("dry", "DISPLACE"); tx = bpy.data.textures.get("brain_dry") or bpy.data.textures.new("brain_dry", "CLOUDS")
        tx.noise_scale = 0.012; dsp.texture = tx; dsp.texture_coords = "OBJECT"; dsp.mid_level = 0.6
        for f, v in ((1, 0.0), (F_QURIY - 14, 0.0), (END, 0.006)): dsp.strength = v; dsp.keyframe_insert("strength", frame=f)
vis(brainE, XR)
BR0, BR1 = S["brain"]
for f, s_ in ((1, 1.0), (F_MIYA + 6, 1.0), (F_QURIY, 0.9), (END, 0.8)):
    brainE.scale = (s_,) * 3; brainE.keyframe_insert("scale", frame=f)
for f, v in ((1, 0.0), (F_MIYA + 6, 0.0), (F_QURIY + 4, 0.7), (END, 1.0)): val_key(xb_m, "dry", f, v)
for f, v in ((1, 0.9), (F_QURIY - 1, 0.9), (F_QURIY, 3.5), (F_QURIY + 4, 1.2), (END, 0.6)): val_key(xb_m, "glow", f, v)
# organlar (Hips fazosi: X chap, Y tepa, Z old)
spine2E = child_of_bone("bri_sp2", bri, "Spine2")
stom_m = glow_mat("stom_m", (0.95, 0.75, 0.7), 0.6, alpha=0.9)
stom = sphere("stomach", 0.06, (0.05, 0.25, 0.06), stom_m, scale=(1.25, 0.8, 0.75), parent=hipsE); stom.rotation_euler = (0, 0, R(-25))
heart = sphere("heart", 0.045, (0.03, 0.08, 0.07), glow_mat("heart_m", (1.0, 0.15, 0.12), 1.2), scale=(0.9, 1.1, 0.9), parent=spine2E)
kid_m = glow_mat("kid_m", (0.75, 0.25, 0.12), 0.6)
kids = []
for sx_ in (1, -1):
    k_ = sphere(f"kidney{sx_}", 0.05, (sx_ * 0.065, 0.17, -0.045), kid_m, scale=(0.55, 1.0, 0.42), parent=hipsE)
    k_.rotation_euler = (0, 0, R(sx_ * 12)); kids.append(k_)
blad_m = glow_mat("blad_m", (1.0, 0.82, 0.15), 0.5, alpha=0.85)
blad = sphere("bladder", 0.04, (0, -0.02, 0.075), blad_m, parent=hipsE)
for f, s_ in ((1, 0.45), (S["bladder"][0], 0.45), (S["bladder"][1], 1.25), (END, 1.25)):
    blad.scale = (s_, s_ * 0.85, s_); blad.keyframe_insert("scale", frame=f)
val_key(blad_m, "glow", 1, 0.5); val_key(blad_m, "glow", S["bladder"][0] + 6, 0.8); val_key(blad_m, "glow", S["bladder"][1], 3.0)
KD0, KD1 = S["kidney"]
for f in range(KD0, KD1 + 1, 4):
    val_key(kid_m, "glow", f, 3.5 if (f - KD0) // 4 % 2 == 0 else 1.8)
val_key(kid_m, "glow", 1, 0.6); val_key(kid_m, "glow", KD0 - 1, 0.6)
val_key(kid_m, "glow", S["bladder"][0], 2.5); val_key(kid_m, "glow", END, 2.0)
for fc in mc._fcurves(kid_m.node_tree.animation_data.action):
    for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"
val_key(stom_m, "glow", 1, 0.6); val_key(stom_m, "glow", S["xin"][0] + 2, 0.6); val_key(stom_m, "glow", S["xin"][0] + 6, 6.0)
val_key(stom_m, "glow", S["xin"][1], 2.5); val_key(stom_m, "glow", S["kidney"][0], 1.0)
ORG = [stom, heart, blad] + kids
for o in ORG: vis(o, XR, recursive=False)
# tomirlar: har suyak bo'ylab (suyak fazosida Y = suyak yo'nalishi), oq tuz impulslari yuradi
def bone_len(b):
    mw = bri.matrix_world; bb = bri.data.bones["mixamorig:" + b]
    return (mw @ bb.tail_local - mw @ bb.head_local).length
vessel_ms = []; vessels = []
def vessel(bone, off=(0, 0, 0), r=0.0045):
    L_ = bone_len(bone); e = child_of_bone("v_" + bone, bri, bone)
    m = train_mat("vm_" + bone, col=(0.55, 0.04, 0.05), pcol=(1.0, 1.0, 1.0)); vessel_ms.append(m)
    t = P.tube("vessel_" + bone, [(off[0], 0, off[2]), (off[0], L_ * 0.5, off[2]), (off[0], L_, off[2])], r, m, e, taper=[1.0] * 3)
    vessels.append(t); return t
for b in ("Spine", "Spine1", "Spine2", "Neck"): vessel(b, (0, 0, -0.03), 0.0065)
for s_ in ("Left", "Right"):
    for b in ("Shoulder", "Arm", "ForeArm", "UpLeg", "Leg"): vessel(s_ + b)
# siydik yo'llari (buyrak -> pufak) va oshqozon -> qon (Hips fazosi)
ure_ms = []
for sx_ in (1, -1):
    m = train_mat(f"ure{sx_}", col=(0.8, 0.6, 0.15), pcol=(1.0, 0.85, 0.2)); ure_ms.append(m)
    vessels.append(P.tube(f"ureter{sx_}", [(sx_ * 0.06, 0.13, -0.04), (sx_ * 0.05, 0.06, -0.01), (sx_ * 0.03, 0.01, 0.05), (sx_ * 0.01, -0.01, 0.07)],
                          0.0035, m, hipsE, taper=[1.0] * 4))
for t_ in vessels: vis(t_, XR, recursive=False)
def train(m, f_on, f_off, count, speed, amp=25.0, glow=0.5):
    val_key(m, "count", 1, count); val_key(m, "amp", 1, 0.0); val_key(m, "phase", 1, 0.0); val_key(m, "glow", 1, glow)
    for a, b in zip(f_on, f_off):
        val_key(m, "amp", a - 1, 0.0); val_key(m, "amp", a, amp); val_key(m, "amp", b, amp); val_key(m, "amp", b + 1, 0.0)
    val_key(m, "phase", f_on[0], 0.0); val_key(m, "phase", END + 1, (END + 1 - f_on[0]) * speed)
    for fc in mc._fcurves(m.node_tree.animation_data.action):
        mode = "LINEAR" if 'nodes["phase"]' in fc.data_path else "CONSTANT"
        for kp in fc.keyframe_points: kp.interpolation = mode
XI0, XI1 = S["xin"]
for i, m in enumerate(vessel_ms):
    train(m, [XI0 + 6 + (i % 4) * 2, KD0], [XI1, S["kidney"][1]], 3.0, 0.09, amp=18.0, glow=0.03)
for m in ure_ms: train(m, [S["bladder"][0]], [S["bladder"][1]], 3.0, 0.12, amp=20.0, glow=0.4)
# buyraklarga oqib kiradigan tuz zarralari (oq), 400–455
salt_px = mat("salt_px", (1, 1, 1), 0.3, emit=6.0)
for sx_ in (1, -1):
    for j in range(7):
        p_ = sphere(f"kpx{sx_}_{j}", 0.0045, (0, 0, 0), salt_px, sub=1, parent=hipsE)
        a_ = Vector((sx_ * 0.0, 0.17 + 0.05 * math.sin(j), -0.02)); b_ = Vector((sx_ * 0.065, 0.17, -0.045))
        for k in range(3):
            f0 = KD0 + 4 + j * 6 + k * 18
            if f0 + 12 > KD1: break
            key(p_, f0, loc=tuple(a_ + Vector((0, 0.03 * (k - 1), 0)))); key(p_, f0 + 12, loc=tuple(b_))
        vis(p_, rng("kidney"), recursive=False)

# ======================================================================
# 4) LABORATORIYA: ikki stakan (dengiz suvi 3.5% / qon 0.9%), tuz kristallari, tuz uyumlari;
#    "ICHILDI" / "SARFLANDI" stakanlari
# ======================================================================
LAB = V(-60.0, 0.0, 0.0)
lab_objs = []
def L_(o): lab_objs.append(o); return o
table_m = mat("lab_table", (0.035, 0.045, 0.06), 0.18, coat=0.6)
L_(plane("lab_table", (6, 6), tuple(LAB), table_m))
# orqa fon (siklorama): egilgan tekislik
bd_m = mat("lab_bd", (0.03, 0.055, 0.1), 0.8)
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0)); bd = L_(bpy.context.object); bd.name = "lab_bd"
bm = bmesh.new(); bm.from_mesh(bd.data)
bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=30, use_grid_fill=True); bm.to_mesh(bd.data); bm.free()
for v in bd.data.vertices:
    u = v.co.y + 0.5; x = v.co.x * 8
    a = u * math.pi / 2
    v.co = Vector((x, 0.8 + 1.6 * math.sin(a), 1.6 * (1 - math.cos(a))))
bd.location = tuple(LAB + V(0, 0, 0.001)); bd.data.materials.append(bd_m)
for p in bd.data.polygons: p.use_smooth = True
glass_lab = mat("lab_glass", (0.95, 0.98, 1.0), 0.02, trans=1.0); glass_lab.node_tree.nodes["Principled BSDF"].inputs["IOR"].default_value = 1.06
def liquid_mat(name, col, alpha=0.65, emit=0.3):
    m = mat(name, col, 0.08, alpha=alpha, emit=emit, coat=0.4)
    return m
def beaker(name, loc, h=0.26, r=0.09, liq=None, level=0.18, label=None, lab_col=(0.05, 0.05, 0.06)):
    e = L_(empty(name, tuple(loc)))
    g = cyl(name + "_glass", r, h, (0, 0, h / 2), glass_lab, parent=e, verts=40); no_caps(g); L_(g)
    rim = L_(cyl(name + "_rim", r + 0.002, 0.006, (0, 0, h - 0.003), glass_lab, parent=e, verts=40))
    lq = None
    if liq:
        lq = cyl(name + "_liq", r - 0.004, 1.0, (0, 0, 0), liq, parent=e, verts=40); origin_bottom(lq); L_(lq)
        lq.location = (0, 0, 0.003); lq.scale = (1, 1, level)
    if label:
        tm = mat(name + "_txt", lab_col, 0.5, emit=0.2)
        t = text_obj(name + "_label", label, (0, -r - 0.004, h * 0.62), (90, 0, 0), 0.019, tm, parent=e); L_(t)
    return e, lq
SEA_L = liquid_mat("sea_liq", (0.05, 0.42, 0.55), 0.6, 0.25)
BLOOD_L = liquid_mat("blood_liq", (0.42, 0.01, 0.015), 0.75, 0.15)
SEA_POS = LAB + V(-0.17, 0, 0); BLD_POS = LAB + V(0.17, 0, 0)
bkS, lqS = beaker("bk_sea", SEA_POS, liq=SEA_L, level=0.19, label="DENGIZ SUVI\n3.5% tuz", lab_col=(0.95, 0.97, 1.0))
bkB, lqB = beaker("bk_blood", BLD_POS, liq=BLOOD_L, level=0.19, label="QON\n0.9% tuz", lab_col=(0.95, 0.97, 1.0))
# tuz kristallari (stakan ichida cho'kadi): dengizda 26 ta, qonda 6 ta
salt_m = mat("salt", (0.95, 0.96, 0.98), 0.18, trans=0.25, emit=0.35, coat=0.6)
def crystals(parent, n, seed, f0, f1, top=0.2, r=0.07):
    rnd = random.Random(seed); out = []
    for i in range(n):
        s_ = rnd.uniform(0.007, 0.013)
        c_ = box(f"{parent.name}_cr{i}", (s_, s_, s_), (0, 0, 0), salt_m, parent=parent); L_(c_)
        x, y = rnd.uniform(-r, r) * 0.8, rnd.uniform(-r, r) * 0.8
        fa = f0 + rnd.randint(0, 25); fb = min(f1, fa + rnd.randint(30, 50))
        key(c_, f0 - 1, loc=(x, y, top + 0.05), rot=(0, 0, 0)); key(c_, fa, loc=(x, y, top + 0.01), rot=(0, 0, 0))
        key(c_, fb, loc=(x * 0.9, y * 0.9, 0.01 + s_ / 2 + rnd.uniform(0, 0.01)), rot=(rnd.uniform(0, 90), rnd.uniform(0, 90), rnd.uniform(0, 180)))
        out.append(c_)
    return out
BK0, BK1 = S["beakers"]
crystals(bkS, 26, 1, BK0 - 8, BK0 + 60); crystals(bkB, 6, 2, BK0 - 8, BK0 + 60)
# tuz uyumlari: stakanlar oldida o'sadi (dengizniki ~4 barobar)
def heap_mat(name):
    m = mat(name, (0.93, 0.94, 0.96), 0.35, sss=0.3, emit=0.15)
    N = m.node_tree.nodes; L = m.node_tree.links; b = N["Principled BSDF"]
    b.inputs["Subsurface Scale"].default_value = 0.002
    tc = N.new("ShaderNodeTexCoord"); vo = N.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 900.0
    L.new(tc.outputs["Generated"], vo.inputs["Vector"])
    bp_ = N.new("ShaderNodeBump"); bp_.inputs["Strength"].default_value = 0.8; L.new(vo.outputs["Distance"], bp_.inputs["Height"]); L.new(bp_.outputs[0], b.inputs["Normal"])
    return m
heap_m = heap_mat("heap_m")
def salt_heap(name, loc, h, r, f0, f1):
    bpy.ops.mesh.primitive_cone_add(vertices=64, radius1=1.0, radius2=0.0, depth=1.0, location=(0, 0, 0))
    o = bpy.context.object; o.name = name; L_(o)
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=6, use_grid_fill=True); bm.to_mesh(o.data); bm.free()
    origin_bottom(o)
    for v in o.data.vertices:          # yumaloq cho'qqi
        rr = math.hypot(v.co.x, v.co.y); v.co.z = max(0.0, 1.0 - rr ** 1.6) if rr <= 1 else 0
    dsp = o.modifiers.new("grain", "DISPLACE"); tx = bpy.data.textures.new(name + "_tx", "CLOUDS"); tx.noise_scale = 0.035
    tx.noise_type = "HARD_NOISE"; dsp.texture = tx; dsp.strength = 0.07; dsp.texture_coords = "OBJECT"
    o.data.materials.append(heap_m)
    for p in o.data.polygons: p.use_smooth = True
    o.location = tuple(loc)
    key(o, 1, scale=(0.001, 0.001, 0.001)); key(o, f0, scale=(r * 0.3, r * 0.3, 0.001))
    key(o, f1, scale=(r, r, h)); key(o, END, scale=(r, r, h))
    return o
HP0, HP1 = S["heaps"]
heapS = salt_heap("heap_sea", SEA_POS + V(0, -0.2, 0), 0.2, 0.11, HP0, F_KOP + 2)
heapB = salt_heap("heap_blood", BLD_POS + V(0, -0.2, 0), 0.05, 0.06, HP0, HP0 + 10)
# "ichgan suvdan ko'ra ko'proq": ICHILDI (ko'k, 40%) va SARFLANDI (sariq) undan baland to'ladi
CMP = LAB + V(0.0, 1.4, 0)
WAT_L = liquid_mat("water_liq", (0.25, 0.6, 0.95), 0.55, 0.25)
URI_L = liquid_mat("uri_liq", (0.95, 0.72, 0.08), 0.7, 0.35)
CP0, CP1 = S["compare"]
bkW, lqW = beaker("bk_drank", CMP + V(-0.16, 0, 0), liq=WAT_L, level=0.09, label="ICHILDI", lab_col=(0.95, 0.97, 1.0))
bkU, lqU = beaker("bk_spent", CMP + V(0.16, 0, 0), liq=URI_L, level=0.001, label="SARFLANDI", lab_col=(0.95, 0.97, 1.0))
for f, lv in ((1, 0.001), (CP0 + 8, 0.001), (F_KOPROQ, 0.12), (CP1, 0.2)):
    lqU.scale = (1, 1, lv); lqU.keyframe_insert("scale", frame=f)
mark_m = mat("mark", (1.0, 0.1, 0.05), 0.4, emit=3.0)
mark = L_(box("level_mark", (0.56, 0.004, 0.004), tuple(CMP + V(0, -0.095, 0.093)), mark_m))
for o in lab_objs:
    if o.name.startswith(("lab_table", "lab_bd")): vis(o, LABR, recursive=False)
    elif o.name.startswith(("bk_drank", "bk_spent", "level_mark")): vis(o, rng("compare"), recursive=False)
    else: vis(o, rng("beakers", "heaps"), recursive=False)

# ======================================================================
# 5) MIKRO DUNYO (qon tomiri ichi): eritrotsitlar, tuz kristallari, ko'k suv tomchilariga to'la hujayra —
#    suv tuz tomonga chiqib ketadi, hujayra bujmayib kichrayadi
# ======================================================================
MIC = V(60.0, 0.0, 2.0)
mic_objs = []
def M_(o): mic_objs.append(o); return o
CE0, CE1 = S["cell"]; SH0, SH1 = S["shrink"]
wall_mic = mat("vessel_wall", (0.5, 0.06, 0.06), 0.5, sss=0.4, emit=0.08, emit_col=(0.6, 0.1, 0.08))
vw = M_(cyl("vessel_wall", 5.0, 40.0, tuple(MIC), wall_mic, rot=(0, 90, 0), verts=64))
for p in vw.data.polygons: p.use_smooth = True
vwd = vw.modifiers.new("bumps", "DISPLACE"); vtx = bpy.data.textures.new("vw_tx", "CLOUDS"); vtx.noise_scale = 1.2
vwd.texture = vtx; vwd.strength = 0.4
vws = vw.modifiers.new("sub", "SUBSURF"); vws.levels = vws.render_levels = 2
vw.modifiers.move(1, 0)
def rbc_mesh():
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=24, radius=1.0); o = bpy.context.object
    for v in o.data.vertices:
        r2 = min(1.0, v.co.x ** 2 + v.co.y ** 2)
        z = 0.5 * math.sqrt(max(0.0, 1 - r2)) * (0.14 + 2.0 * r2 - 1.12 * r2 * r2)
        v.co.z = math.copysign(max(z, 0.035), v.co.z)
    for p in o.data.polygons: p.use_smooth = True
    me = o.data; bpy.data.objects.remove(o, do_unlink=True); return me
RBC_ME = rbc_mesh()
rbc_m = mat("rbc", (0.62, 0.03, 0.03), 0.35, sss=0.6, coat=0.4, emit=0.05)
rbc_m.node_tree.nodes["Principled BSDF"].inputs["Subsurface Scale"].default_value = 0.08
rnd = random.Random(5)
for i in range(70):
    o = bpy.data.objects.new(f"rbc{i}", RBC_ME); sc.collection.objects.link(o); o.data.materials.append(rbc_m) if not o.data.materials else None
    while True:
        p = Vector((rnd.uniform(-14, 9), rnd.uniform(-4.2, 4.2), rnd.uniform(-4.2, 4.2)))
        if p.y ** 2 + p.z ** 2 < 4.2 ** 2 and (p - V(0, 0, 0)).length > 2.4: break
    s_ = rnd.uniform(0.38, 0.5); o.scale = (s_, s_, s_)
    base = MIC + p
    rot0 = (rnd.uniform(0, 6.3), rnd.uniform(0, 6.3), rnd.uniform(0, 6.3))
    for f in (CE0 - 2, SH1 + 2):
        dt = f - CE0
        o.location = base + V(0.035 * dt, 0, 0); o.rotation_euler = (rot0[0] + 0.01 * dt, rot0[1] + 0.006 * dt, rot0[2]); o.keyframe_insert("location", frame=f)
        o.keyframe_insert("rotation_euler", frame=f)
    interp(o, "LINEAR"); M_(o)
# hujayra: membrana (shaffof pushti, chetlari yorqin), yadro, ichida ko'k suv tomchilari
def memb_mat(name, col=(0.95, 0.55, 0.5), base=0.12, edge=0.7, emit=0.3):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    out = N["Material Output"]; N.remove(N["Principled BSDF"])
    b = N.new("ShaderNodeBsdfPrincipled"); b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = 0.25
    b.inputs["Coat Weight"].default_value = 0.8; b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = emit
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.3
    fac = P.math_n(N, L, "ADD", P.math_n(N, L, "MULTIPLY", lw.outputs["Facing"], edge), base, clamp=True)
    tr = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader")
    L.new(fac, mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(b.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0])
    return m
cellE = M_(empty("cellE", tuple(MIC)))
cm_ = memb_mat("cell_memb", (1.0, 0.62, 0.55), 0.1, 0.75, 0.35)
cell = sphere("cell", 1.6, (0, 0, 0), cm_, sub=5, parent=cellE); M_(cell)
cd_ = cell.modifiers.new("wrinkle", "DISPLACE"); ctx = bpy.data.textures.new("cell_tx", "CLOUDS"); ctx.noise_scale = 0.35; ctx.noise_depth = 2
cd_.texture = ctx; cd_.texture_coords = "OBJECT"; cd_.mid_level = 0.5
for f, v in ((1, 0.02), (F_TASH + 4, 0.02), (SH1, 0.32)): cd_.strength = v; cd_.keyframe_insert("strength", frame=f)
for f, s_ in ((1, 1.0), (F_TASH + 4, 1.0), (SH1, 0.66)):
    cellE.scale = (s_, s_ * 1.02, s_ * 0.97); cellE.keyframe_insert("scale", frame=f)
nuc = M_(sphere("nucleus", 0.45, (0.25, 0.1, -0.1), mat("nuc", (0.35, 0.12, 0.45), 0.3, sss=0.3, emit=0.5), sub=4, parent=cellE))
wdrop_m = mat("wdrop", (0.04, 0.32, 1.0), 0.05, emit=0.7, coat=1.0, alpha=0.9)
rnd = random.Random(9)
salts = []
for i in range(30):                      # tuz kristallari hujayra atrofida suzadi
    while True:
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)))
        if 0.3 < d.length <= 1: break
    d.normalize(); p = MIC + d * rnd.uniform(2.1, 3.4)
    s_ = rnd.uniform(0.26, 0.42)
    c_ = M_(box(f"msalt{i}", (s_, s_, s_), tuple(p), salt_m, bevel=0.012))
    wiggle(c_, CE0 - 2, SH1 + 2, p, 0.08, i, step=4, rot_amp=0.6)
    salts.append(p)
for i in range(55):                      # suv tomchilari: hujayra ichida, keyin tashqariga — tuz tomon
    while True:
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)))
        if d.length <= 1: break
    pin = d * 1.25
    if (pin - V(0.25, 0.1, -0.1)).length < 0.55: pin = pin + (pin - V(0.25, 0.1, -0.1)).normalized() * 0.4
    r_ = rnd.uniform(0.07, 0.12)
    w_ = M_(sphere(f"wdrop{i}", r_, (0, 0, 0), wdrop_m, sub=3, parent=None))
    tgt = min(salts, key=lambda s: (s - (MIC + pin)).length)
    tgt = tgt + (MIC + pin - tgt).normalized() * 0.22
    f_out = F_TASH + 2 + int(i * 0.75)
    for f in (CE0 - 2, f_out):
        w_.location = MIC + pin + V(0.03 * math.sin(i + f * 0.05), 0.03 * math.cos(i * 1.3 + f * 0.05), 0); w_.keyframe_insert("location", frame=f)
    w_.location = (MIC + pin).lerp(tgt, 0.55) + (MIC + pin - MIC).normalized() * 0.4; w_.keyframe_insert("location", frame=f_out + 10)
    w_.location = tgt; w_.keyframe_insert("location", frame=f_out + 22)
    key(w_, f_out + 18, scale=1.0); key(w_, f_out + 26, scale=0.6)
for o in mic_objs: vis(o, MICR, recursive=False)

# ======================================================================
# 6) GUBKA: sariq gubka siqiladi, suv oqib chiqadi
# ======================================================================
SPG = V(-60.0, -12.0, 0.0)
spg_objs = []
def G_(o): spg_objs.append(o); return o
SG0, SG1 = S["sponge"]
G_(plane("spg_table", (8, 8), tuple(SPG), mat("spg_table", (0.07, 0.09, 0.12), 0.25, coat=0.6)))
G_(plane("spg_bd", (8, 4), tuple(SPG + V(0, 1.2, 1.5)), mat("spg_bd", (0.05, 0.07, 0.1), 0.8), rot=(90, 0, 0)))
def sponge_mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.75; b.inputs["Subsurface Weight"].default_value = 0.2
    tc = N.new("ShaderNodeTexCoord"); vo = N.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 60.0
    vo.feature = "DISTANCE_TO_EDGE"; L.new(tc.outputs["Object"], vo.inputs["Vector"])
    rmp = N.new("ShaderNodeMapRange"); rmp.inputs["From Min"].default_value = 0.0; rmp.inputs["From Max"].default_value = 0.12
    L.new(vo.outputs["Distance"], rmp.inputs["Value"])
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = (0.35, 0.18, 0.0, 1); mx.inputs[7].default_value = (0.95, 0.72, 0.08, 1)
    L.new(rmp.outputs[0], mx.inputs["Factor"]); L.new(mx.outputs[2], b.inputs["Base Color"])
    bp_ = N.new("ShaderNodeBump"); bp_.inputs["Strength"].default_value = 0.9; bp_.inputs["Distance"].default_value = 0.004
    L.new(rmp.outputs[0], bp_.inputs["Height"]); L.new(bp_.outputs[0], b.inputs["Normal"])
    b.inputs["Coat Weight"].default_value = 0.5; b.inputs["Coat Roughness"].default_value = 0.1   # ho'l
    return m
spE = G_(empty("spongeE", tuple(SPG)))
sp_ = box("sponge", (0.34, 0.22, 0.12), (0, 0, 0), sponge_mat("sponge_m"), parent=spE, bevel=0.025); G_(sp_)
origin_bottom(sp_)
for f, sz, sxy in ((1, 1.0, 1.0), (SG0 + 3, 1.0, 1.0), (F_GUBKA + 6, 0.48, 1.12), (SG1, 0.42, 1.14)):
    spE.scale = (sxy, sxy, sz); spE.keyframe_insert("scale", frame=f)
# (shisha press kadrni to'sib qo'ydi — gubka o'zi siqiladi)
pud = G_(cyl("puddle", 1.0, 0.002, tuple(SPG + V(0, 0, 0.001)), mat("puddle_w", (0.3, 0.45, 0.6), 0.02, alpha=0.35, coat=1.0), verts=48))
for f, s_ in ((1, 0.001), (SG0 + 5, 0.12), (SG1, 0.42)):
    pud.scale = (s_ * 1.2, s_, 1); pud.keyframe_insert("scale", frame=f)
dropm = P.water_material("sp_drop", (0.85, 0.95, 1.0))
rnd = random.Random(21)
for i in range(40):
    side = rnd.choice((-1, 1)); ax = rnd.random() < 0.6
    p0 = V(side * 0.18 * 1.1, rnd.uniform(-0.1, 0.1), rnd.uniform(0.02, 0.06)) if ax else V(rnd.uniform(-0.17, 0.17), side * 0.12 * 1.1, rnd.uniform(0.02, 0.06))
    vdir = V(p0.x, p0.y, 0).normalized()
    d_ = G_(P.droplet(f"spd{i}", (0, 0, 0), rnd.uniform(0.006, 0.012), None, dropm, squash=1.0))
    f0 = SG0 + 3 + rnd.randint(0, 14)
    for k in range(0, 9):
        t = k / 24.0
        pos = SPG + p0 + vdir * (0.35 * t) + V(0, 0, -4.9 * t * t)
        if pos.z < SPG.z + 0.004: pos.z = SPG.z + 0.004
        d_.location = pos; d_.keyframe_insert("location", frame=f0 + k)
    key(d_, f0 - 1, scale=0.001); key(d_, f0, scale=1.0)
for o in spg_objs: vis(o, SPGR, recursive=False)

# ======================================================================
# 7) KAMERALAR (har kadrda harakat: dron sho'ng'ishi, crash zoom, push-in, aylanma, qo'l kamerasi silkinishi)
# ======================================================================
RC = V(0, 0, 0.45)                     # sol markazi (odam bilan)
kidT = empty("kidT", (0, 0.17, -0.05), hipsE)
bladT = empty("bladT", (0, -0.02, 0.075), hipsE)
torsoT = empty("torsoT", (0, 0.2, 0.0), hipsE)
brainT = empty("brainT", (0, 0.0, 0.0), brainE)
# 1 ILGAK: dron 30 m dan aylanib solga sho'ng'iydi
H0, H1 = S["hook"]
c = free_cam("hook", 20, 2.8, focus=hipsE)
def _hook(f):
    t = (f - H0) / (H1 - H0); t = 1 - (1 - t) ** 2.2
    a = R(-70 + 95 * t); r_ = 16.0 - 12.6 * t; z = 30.0 - 27.4 * t
    return RC + V(r_ * math.sin(a), -r_ * math.cos(a), z)
cam_keys(c, H0, H1, _hook, lambda f: RC + V(0, 0, -0.1), lambda f: -18 + 22 * (f - H0) / (H1 - H0))
lens_keys(c, [(H0, 18), (H1, 22)])
# 2 chanqoq: yuzga yaqin plan, past burchak, quyosh orqada; qo'l kamerasi
T0, T1 = S["thirst"]
c = rel_cam("thirst", faceT, 38, 2.0, [(T0, V(0.22, -0.62, -0.22)), (T1, V(0.12, -0.36, -0.12))])
shake(c, T0, T1, 0.006, seed=2, decay=False)
# 3 suv olish: suv sathidan, banka dengizga botiriladi
SC0, SC1 = S["scoop"]
SWP = V(sw[0], sw[1], 0.0)
c = abs_cam("scoop", [(SC0, SWP + V(0.9, -0.85, 0.48)), (SC1, SWP + V(0.66, -0.62, 0.36))], [(SC0, SWP + V(-0.22, 0.12, 0.18)), (SC1, SWP + V(-0.1, 0.05, 0.04))], 30, 3.5)
shake(c, SC0, SC1, 0.004, seed=3, decay=False)
# 4 ichish: past burchak, yondan; sekin push-in
DR0, DR1 = S["drink"]
c = rel_cam("drink", mouthT, 32, 2.4, [(DR0, V(0.55, -0.55, -0.42)), (DR1, V(0.36, -0.4, -0.3))])
shake(c, DR0, DR1, 0.004, seed=4, decay=False)
# 5 halok: crash zoom-out — yuzdan osmonga, ummon o'rtasida nuqtadek sol
DM0, DM1 = S["doom"]
FD = wpos(faceT, DM0)
c = abs_cam("doom", [(DM0, FD + V(0.1, -0.5, 0.05)), (DM0 + 5, FD + V(0.6, -2.6, 3.0)), (DM1, FD + V(3.0, -10.0, 34.0))],
            [(DM0, FD), (DM0 + 5, FD + V(0, 0, -0.2)), (DM1, RC)], 26, 4.0)
lens_keys(c, [(DM0, 30), (DM1, 18)]); shake(c, F_HALOK, F_HALOK + 8, 0.05, seed=5)
# 6 stakanlar: yonlab suriladi (dengiz -> qon)
c = abs_cam("beakers", [(BK0, SEA_POS + V(-0.06, -0.85, 0.24)), (BK1, BLD_POS + V(0.05, -0.85, 0.2))],
            [(BK0, SEA_POS + V(0, 0, 0.13)), (BK1, BLD_POS + V(0, 0, 0.13))], 30, 5.6)
# 7 tuz uyumlari: past burchak, kran yuqoriga; "ko'p" da silkinish
c = abs_cam("heaps", [(HP0, LAB + V(0.12, -1.25, 0.05)), (HP1, LAB + V(0.02, -1.05, 0.2))],
            [(HP0, LAB + V(-0.03, -0.15, 0.1)), (HP1, LAB + V(-0.03, -0.1, 0.13))], 22, 5.6)
shake(c, F_KOP, F_KOP + 8, 0.01, seed=7)
# 8 rentgen: tana atrofida aylanma, oshqozon yonadi
c = free_cam("xin", 26, 4.0, focus=torsoT)
TW = {f: wpos(torsoT, f) for f in range(XI0, XI1 + 1)}
cam_keys(c, XI0, XI1, lambda f: TW[f] + V(1.35 * math.sin(R(-50 + 2.2 * (f - XI0))), -1.35 * math.cos(R(-50 + 2.2 * (f - XI0))), 0.25 - 0.004 * (f - XI0)),
         lambda f: TW[f] + V(0, 0, 0.05))
# 9 hujayra: eritrotsitlar orasidan push-in
c = abs_cam("cell", [(CE0, MIC + V(-13.0, 0.9, 0.5)), (CE1, MIC + V(-4.2, 0.6, 0.35))], [(CE0, MIC + V(0, 0.2, 0)), (CE1, MIC)], 24, 2.8)
c.data.clip_start = 0.01
# 10 gubka: yaqin, DOF
c = abs_cam("sponge", [(SG0, SPG + V(0.55, -0.85, 0.55)), (SG1, SPG + V(0.45, -0.7, 0.45))], [(SG0, SPG + V(0, 0, 0.05)), (SG1, SPG + V(0, 0, 0.03))], 35, 5.6)
shake(c, F_GUBKA + 4, F_GUBKA + 10, 0.006, seed=10)
# 11 hujayra bujmayadi: aylanma
c = free_cam("shrink", 26, 4.0, focus=cellE)
cam_keys(c, SH0, SH1, lambda f: MIC + V(4.4 * math.sin(R(25 + 1.1 * (f - SH0))), -4.4 * math.cos(R(25 + 1.1 * (f - SH0))), 0.8 - 0.01 * (f - SH0)),
         lambda f: MIC + V(0, 0, 0.1))
c.data.dof.focus_distance = 4.4; c.data.dof.focus_object = None
# 12 buyraklar: orqadan, push-in
c = rel_cam("kidney", kidT, 32, 4.0, [(KD0, V(0.55, 0.75, 0.2)), (KD1, V(0.22, 0.45, 0.1))])
# 13 ICHILDI / SARFLANDI
c = abs_cam("compare", [(CP0, CMP + V(-0.05, -1.05, 0.17)), (CP1, CMP + V(0.03, -0.92, 0.18))], [(CP0, CMP + V(0, 0, 0.17)), (CP1, CMP + V(0.01, 0, 0.17))], 27, 5.6)
shake(c, F_KOPROQ, F_KOPROQ + 6, 0.006, seed=13)
# 14 siydik pufagi: oldidan-pastdan
BL0, BL1 = S["bladder"]
c = rel_cam("bladder", bladT, 32, 4.0, [(BL0, V(0.38, -0.6, 0.12)), (BL1, V(0.2, -0.42, 0.14))])
# 15 chanqoq kuchayadi: yuz, kuchli qo'l kamerasi
TH0, TH1 = S["thirst2"]
c = rel_cam("thirst2", faceT, 30, 2.2, [(TH0, V(-0.25, -0.6, -0.12)), (TH1, V(-0.12, -0.4, -0.18))])
shake(c, TH0, TH1, 0.012, seed=15, decay=False)
# 16 suvsizlanish: rentgen, keng, tez aylanma
DH0, DH1 = S["dehyd"]
c = free_cam("dehyd", 22, 5.6, focus=torsoT)
TW2 = {f: wpos(torsoT, f) for f in range(DH0, DH1 + 1)}
cam_keys(c, DH0, DH1, lambda f: TW2[f] + V(1.9 * math.sin(R(-35 + 2.4 * (f - DH0))), -1.9 * math.cos(R(-35 + 2.4 * (f - DH0))), 0.75 - 0.01 * (f - DH0)),
         lambda f: TW2[f] + V(0, 0, -0.05))
shake(c, F_KESKIN, F_KESKIN + 8, 0.02, seed=16)
# 17 holsizlanadi: okean, past burchak, keng
SL0, SL1 = S["slump"]
c = abs_cam("slump", [(SL0, RC + V(1.7, -1.9, 0.3)), (SL1, RC + V(1.3, -1.45, 0.25))], [(SL0, RC + V(0.2, 0.1, 0.0)), (SL1, RC + V(0.25, 0.15, -0.1))], 18, 5.6)
# 18 miya quriydi: rentgen bosh, crash zoom
c = rel_cam("brain", brainT, 30, 4.0, [(BR0, V(0.55, -0.5, 0.16)), (F_QURIY - 1, V(0.44, -0.4, 0.13)), (F_QURIY + 3, V(0.32, -0.29, 0.09)), (BR1, V(0.29, -0.26, 0.08))])
lens_keys(c, [(BR0, 28), (F_QURIY - 1, 31), (F_QURIY + 3, 38), (BR1, 40)]); shake(c, F_QURIY, F_QURIY + 12, 0.01, seed=18)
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
for o in ocean_objs: vis(o, OCR, recursive=False)
w = bpy.data.worlds.new("world"); sc.world = w; w.use_nodes = True
N = w.node_tree.nodes; L = w.node_tree.links
out = N["World Output"]; N.remove(N["Background"])
env = N.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(PH + "kloofendal_48d_partly_cloudy_puresky.hdr")
mp = N.new("ShaderNodeMapping"); tc = N.new("ShaderNodeTexCoord"); mp.inputs["Rotation"].default_value = (0, 0, R(float(os.environ.get("HDRI_ROT", 200))))
L.new(tc.outputs["Generated"], mp.inputs[0]); L.new(mp.outputs[0], env.inputs[0])
bg_env = N.new("ShaderNodeBackground"); L.new(env.outputs[0], bg_env.inputs[0])
bg_col = N.new("ShaderNodeBackground")
a1 = N.new("ShaderNodeAddShader"); L.new(bg_env.outputs[0], a1.inputs[0]); L.new(bg_col.outputs[0], a1.inputs[1]); L.new(a1.outputs[0], out.inputs["Surface"])
WORLD = {"ocn": (1.2, (0, 0, 0), 0.0), "xr": (0.0, (0.003, 0.008, 0.022), 1.0), "lab": (0.0, (0.05, 0.07, 0.1), 0.3),
         "mic": (0.0, (0.05, 0.004, 0.003), 1.0), "spg": (0.0, (0.2, 0.25, 0.32), 0.25)}
def world_of(n):
    return "ocn" if n in OCN else "xr" if n in XRN else "lab" if n in LABN else "mic" if n in MICN else "spg"
for f, n in SHOTS:
    es, col, cs = WORLD[world_of(n)]
    bg_env.inputs[1].default_value = es; bg_env.inputs[1].keyframe_insert("default_value", frame=f)
    bg_col.inputs[0].default_value = (*col, 1); bg_col.inputs[0].keyframe_insert("default_value", frame=f)
    bg_col.inputs[1].default_value = cs; bg_col.inputs[1].keyframe_insert("default_value", frame=f)
interp(w.node_tree, "CONSTANT")
# okean: jazirama quyosh (odam orqasidan-yondan), ozgina to'ldiruvchi
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sc.collection.objects.link(sun)
sun.data.angle = R(1.2); sun.data.color = (1.0, 0.94, 0.84)
sun.rotation_euler = (R(float(os.environ.get("SUN_EL", 38))), 0, R(float(os.environ.get("SUN_AZ", 160))))
skeys = lights_for(OCR, 5.5)
for f, e in skeys: sun.data.energy = e; sun.data.keyframe_insert("energy", frame=f)
for f in range(TH0, TH1 + 1, 3):                       # jazirama: quyosh kuchayadi
    sun.data.energy = 5.5 + 3.5 * (f - TH0) / (TH1 - TH0); sun.data.keyframe_insert("energy", frame=f)
interp(sun.data, "CONSTANT")
FT = empty("faceKeyT"); cl2 = FT.constraints.new("COPY_LOCATION"); cl2.target = faceT
area("o_face", (0.9, -1.8, 1.4), 1.5, (1.0, 0.9, 0.8), lights_for(rng("thirst", "drink", "thirst2"), 18.0), target=FT)
# rentgen
HT = empty("xrT"); clh = HT.constraints.new("COPY_LOCATION"); clh.target = torsoT
area("X_key", (1.4, -1.6, 2.0), 1.2, (0.8, 0.9, 1.0), lights_for(XR, 30.0), target=HT)
area("X_rim", (-1.2, 1.2, 1.6), 1.2, (0.3, 0.55, 1.0), lights_for(XR, 35.0), target=HT)
# laboratoriya
LT = empty("labT", tuple(LAB + V(0, 0.4, 0.1)))
area("L_key", tuple(LAB + V(-0.9, -1.0, 1.4)), 1.2, (1.0, 0.95, 0.9), lights_for(LABR, 110.0), target=LT)
area("L_rim", tuple(LAB + V(0.6, 1.8, 0.9)), 1.4, (0.6, 0.8, 1.0), lights_for(LABR, 160.0), target=LT)
area("L_fill", tuple(LAB + V(1.2, -1.2, 0.6)), 1.5, (1.0, 0.9, 0.85), lights_for(LABR, 40.0), target=LT)
# mikro dunyo
MT = empty("micT", tuple(MIC))
area("M_key", tuple(MIC + V(-2.0, -3.0, 3.0)), 3.0, (1.0, 0.75, 0.65), lights_for(MICR, 900.0), target=MT)
area("M_rim", tuple(MIC + V(2.5, 3.0, 1.5)), 3.0, (0.5, 0.7, 1.0), lights_for(MICR, 700.0), target=MT)
area("M_back", tuple(MIC + V(-8.0, 0.0, 2.5)), 4.0, (1.0, 0.4, 0.3), lights_for(MICR, 600.0), target=MT)
# gubka
GT = empty("spgT", tuple(SPG + V(0, 0, 0.05)))
area("G_key", tuple(SPG + V(-0.6, -0.7, 0.9)), 0.8, (1.0, 0.95, 0.9), lights_for(SPGR, 70.0), target=GT)
area("G_rim", tuple(SPG + V(0.4, 0.8, 0.5)), 0.8, (0.6, 0.8, 1.0), lights_for(SPGR, 90.0), target=GT)

# ======================================================================
# 9) RENDER
# ======================================================================
r = sc.render
r.engine = "CYCLES"; sc.cycles.device = "CPU"
sc.cycles.samples = int(os.environ.get("SAMPLES", 8)); sc.cycles.use_adaptive_sampling = True
sc.cycles.use_denoising = True; sc.cycles.max_bounces = 12; sc.cycles.transparent_max_bounces = 32; sc.cycles.transmission_bounces = 12
sc.cycles.volume_bounces = 0
sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
r.use_motion_blur = True; r.motion_blur_shutter = 0.5; r.motion_blur_position = "START"
r.resolution_x, r.resolution_y = 1080, 1920; r.resolution_percentage = int(os.environ.get("PCT", 38))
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
