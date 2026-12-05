# Oshqozondagi kapalaklar — Zack D. Films uslubida 31 s video (746 kadr, 24 fps, 9:16).
# Asos: zack_test/scene3.py + mixchar.py; yordamchilar zack_test/ishqalash/ishqalash.py dan (kamera, rentgen, impuls poyezdi),
# egri chiziqlar/miya: zack_test/burish/parts.py
# Assetlar: zack_test/tools/get_kapalak.sh
# Render: OUT=/tmp/claude-0/frames/ SAMPLES=8 PCT=40 /tmp/claude-0/bvenv/bin/python -I zack_test/kapalak/kapalak.py --render
# Sinov:  FRAMES=30,120,300,420,600 PCT=35 OUT=/tmp/claude-0/test/ ... --render
import bpy, math, sys, os, random, bmesh
HERE = os.path.dirname(os.path.abspath(__file__))
ZT = os.path.dirname(HERE)
sys.path.insert(0, ZT); sys.path.insert(0, os.path.join(ZT, "burish")); sys.path.insert(0, HERE)
from mathutils import Vector, Matrix, Euler, Quaternion
from mathutils.bvhtree import BVHTree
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
END = 746
sc.frame_start, sc.frame_end = 1, END

# ---------------- kadrlar (ovoz so'zlariga bog'langan, STORYBOARD.md) ----------------
SHOTS = [(1, "hook"), (45, "belly"), (95, "bfly"), (151, "feel"), (172, "brain"), (250, "hall"), (290, "amyg"), (333, "fight"),
         (398, "drain"), (460, "limbs"), (505, "digest"), (555, "run"), (586, "pale"), (657, "nerves"), (689, "final")]
S = {}
for i, (f, n) in enumerate(SHOTS):
    S[n] = (f, (SHOTS[i + 1][0] - 1) if i + 1 < len(SHOTS) else END)
def rng(*names): return [S[n] for n in names]
STAGEN = ("hook", "belly", "feel", "hall", "final")
MEGN = ("hook", "belly", "feel", "final")
XRN = ("brain", "amyg", "fight", "limbs")
RUNN = ("run",)
STON = ("bfly", "drain", "digest", "pale", "nerves")
STAGE = rng(*STAGEN); MEGR = rng(*MEGN); XR = rng(*XRN); RUNR = rng(*RUNN); STO_R = rng(*STON)
F_BURISH = 142      # "burishish"
F_XAVF = 209        # "xavfga"
F_TAHDID = 302      # "tahdid"
F_YOQADI = 379      # "yoqadi"
F_HAYDA = 481       # "haydaladi" (mushaklar)
F_OVQAT = 530       # "ovqat" — hazm to'xtaydi
F_KESKIN = 613      # "keskin"
F_BEZOVTA = 667     # "bezovtalanib"
F_OPEN = 702        # parda ochiladi
F_WALK = 712        # Megan mikrofonga yuradi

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
def A_(f, inplace=True):
    a = mc.load_action(f, inplace); sc.render.fps = 24; return a
LOWER = ("Hips", "UpLeg", "Leg", "Foot", "ToeBase", "Toe_End")
def upper(act, drop=()):
    a = act.copy(); a.name = act.name + "_upper" + "".join(drop); a.use_fake_user = True
    for fc in list(mc._fcurves(a)):
        b = fc.data_path.split('"')[1] if '"' in fc.data_path else ""
        if any(b.endswith(s) for s in LOWER) or any(d in b for d in drop): mc._channelbag_remove(a, fc)
    return a
def strip(arm, act, start, repeat=1.0, speed=1.0, src=None, bi=0, bo=0, infl=None, rev=False):
    s = mc.add_strip(arm, act, start, repeat=repeat, speed=speed, blend=0, hold=False, src=src)
    s.use_auto_blend = False; s.blend_in = bi; s.blend_out = bo; s.use_reverse = rev
    if infl is not None:
        s.use_animated_influence = True; s.influence = infl; s.keyframe_insert("influence", frame=start)
    return s
def span(act, n, src=None):
    a, b = src or act.frame_range
    return n / ((b - a) * 0.8)
def place(root, f, loc, rot=0.0):
    root.location = loc; root.rotation_euler = (0, 0, R(rot))
    for p in ("location", "rotation_euler"): root.keyframe_insert(p, frame=f)


def box(name, size, loc, m, rot=(0, 0, 0), parent=None, bevel=0.0):
    """(0,0,0) da yasab, keyin joylash (bu bpy'da transform_apply joylashuvni mesh'ga yozadi — CLAUDE.md)"""
    bpy.ops.mesh.primitive_cube_add(location=(0, 0, 0)); o = bpy.context.object
    o.name = name; o.scale = [s / 2 for s in size]; bpy.ops.object.transform_apply(scale=True)
    o.location = loc; o.rotation_euler = [R(a) for a in rot]
    o.data.materials.append(m)
    if bevel:
        bv = o.modifiers.new("bv", "BEVEL"); bv.width = bevel; bv.segments = 3
        for p in o.data.polygons: p.use_smooth = True
    if parent: o.parent = parent
    return o

def rig(name, target):
    e = empty(name + "_rig"); c = e.constraints.new("COPY_LOCATION"); c.target = target; return e
def rel_cam(name, target, lens, fstop, offsets, track=None, clip=0.003):
    r_ = rig(name, target)
    c = shot_cam(name, (0, 0, 0), track or target, lens, fstop, focus=track or target, clip=clip)
    c.parent = r_
    path_keys(c, offsets)
    return c
def abs_cam(name, pts, tgt_pts, lens, fstop, clip=0.002):
    t = empty(name + "_t"); path_keys(t, tgt_pts)
    c = shot_cam(name, (0, 0, 0), t, lens, fstop, focus=t, clip=clip); path_keys(c, pts)
    return c

def glow_mat(name, col, glow=1.0, opac=0.55, base=0.3):
    """rentgen ichidagi a'zo: chetlari yorqin, yarim shaffof; 'glow' qiymati kalitlanadi"""
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    out = N["Material Output"]; N.remove(N["Principled BSDF"])
    gl = value_node(m, "glow", glow)
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.4
    fac = P.math_n(N, L, "POWER", lw.outputs["Facing"], 1.3)
    em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*col, 1)
    L.new(P.math_n(N, L, "MULTIPLY", P.math_n(N, L, "ADD", P.math_n(N, L, "MULTIPLY", fac, 1.6), base), gl), em.inputs["Strength"])
    tr = N.new("ShaderNodeBsdfTransparent")
    mx = N.new("ShaderNodeMixShader"); L.new(P.math_n(N, L, "ADD", P.math_n(N, L, "MULTIPLY", fac, opac), 0.3, clamp=True), mx.inputs[0])
    L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0])
    return m

def import_into(path, parent, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0, m=None, drop=()):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    g = empty(os.path.basename(path).split(".")[0] + "_g", loc, parent); g.rotation_euler = [R(a) for a in rot]
    g.scale = (scale,) * 3 if not isinstance(scale, tuple) else scale
    for o in new:
        if o.parent is None: o.parent = g
        if o.type == "MESH" and m is not None: o.data.materials.clear(); o.data.materials.append(m)
    return g, new

def blen(b): return meg.pose.bones["mixamorig:" + b].bone.length * meg.matrix_world.to_scale()[0]

# ======================================================================
# 1) SAHNA: pol, yopiq qizil parda (tirqish), sahna orti, zal, tomoshabinlar, mikrofon
# ======================================================================
stage_objs = []
def G_(o): stage_objs.append(o); return o
SY0, SY1 = -2.8, 4.5
floor_m = pbr("stagefloor", "laminate_floor_02", 0.6, tint=(0.62, 0.45, 0.33))
G_(plane("stage_floor", (14, SY1 - SY0), (0, (SY0 + SY1) / 2, 0), floor_m))
G_(box("stage_lip", (14, 0.12, 1.0), (0, SY0 - 0.06, -0.5), mat("lip", (0.03, 0.025, 0.022), 0.5)))
wall_m = pbr("bwall", "painted_plaster_wall", 0.5, tint=(0.42, 0.4, 0.44))
G_(box("back_wall", (14, 0.2, 7), (0, SY1 + 0.1, 3.5), wall_m))
for sx in (-1, 1):
    G_(box(f"side_wall{sx}", (0.2, SY1 - SY0 + 0.5, 7), (sx * 7.1, (SY0 + SY1) / 2, 3.5), wall_m))
G_(box("ceil_bs", (14.4, SY1 - SY0, 0.2), (0, (SY0 + SY1) / 2, 7.1), mat("ceil_k", (0.02, 0.02, 0.02), 0.9)))
# sahna orti jihozlari (Poly Haven)
G_(import_gltf(PH + "Sofa_01/Sofa_01.gltf", (-3.4, 3.7, 0), 0, 1.0))
G_(import_gltf(PH + "modern_coffee_table_01/modern_coffee_table_01.gltf", (-3.4, 2.7, 0), 0, 1.0))
G_(import_gltf(PH + "potted_plant_01/potted_plant_01.gltf", (-5.2, 4.0, 0), 20, 1.3))
G_(import_gltf(PH + "potted_plant_01/potted_plant_01.gltf", (2.2, 4.0, 0), 70, 1.1))
G_(import_gltf(PH + "fancy_picture_frame_01/fancy_picture_frame_01.gltf", (-3.4, SY1 - 0.03, 1.75), 0, 1.4))
G_(import_gltf(PH + "fancy_picture_frame_01/fancy_picture_frame_01.gltf", (0.6, SY1 - 0.03, 1.9), 0, 1.1))
case_m = mat("case", (0.025, 0.025, 0.028), 0.45); metal_m = mat("case_metal", (0.7, 0.7, 0.72), 0.3, metal=1.0)
for i, (x, y, z, sz) in enumerate(((3.6, 2.6, 0, (1.0, 0.6, 0.7)), (3.6, 2.6, 0.7, (0.9, 0.55, 0.55)), (4.8, 2.9, 0, (0.8, 0.8, 1.0)))):
    G_(box(f"case{i}", sz, (x, y, z + sz[2] / 2), case_m, bevel=0.01))
    for dz in (0.02, sz[2] - 0.02):
        G_(box(f"case{i}_trim{dz}", (sz[0] + 0.01, sz[1] + 0.01, 0.025), (x, y, z + dz), metal_m))
rope_m = mat("rope", (0.55, 0.45, 0.32), 0.9)
for i in range(7):
    G_(cyl(f"rope{i}", 0.012, 7, (6.6, 1.0 + 0.18 * i, 3.5), rope_m, verts=8))
bulb_m = mat("bulb", (1.0, 0.75, 0.45), 0.3, emit=25.0)
for i, x in enumerate((-4.5, -2.0, 1.5, 4.5)):
    G_(sphere(f"bulb{i}", 0.05, (x, 3.6, 2.9), bulb_m, sub=2))
    G_(cyl(f"bulbw{i}", 0.004, 4.0, (x, 3.6, 4.95), mat("wire", (0.01, 0.01, 0.01), 0.5), verts=6))
# qizil baxmal parda (ikki yarim, o'rtada tirqish)
velvet = bpy.data.materials.new("velvet"); velvet.use_nodes = True
b_ = velvet.node_tree.nodes["Principled BSDF"]
b_.inputs["Base Color"].default_value = (0.32, 0.012, 0.02, 1); b_.inputs["Roughness"].default_value = 0.85
b_.inputs["Sheen Weight"].default_value = 1.0; b_.inputs["Sheen Tint"].default_value = (1.0, 0.35, 0.35, 1)
b_.inputs["Sheen Roughness"].default_value = 0.35
CUR_Y, CUR_H, GAP = -0.9, 6.6, 0.11
def curtain(name, w, sgn):
    nx, nz = int(w * 70), 10
    bm = bmesh.new(); rows = []
    for j in range(nz + 1):
        z = CUR_H * j / nz; row = []
        for i in range(nx + 1):
            x = w * i / nx
            ph = 2 * math.pi * x / 0.34
            y = 0.065 * math.sin(ph + 0.7 * math.sin(x * 3.1)) * (1 + 0.35 * (1 - z / CUR_H))
            row.append(bm.verts.new((sgn * x, y, z)))
        rows.append(row)
    for j in range(nz):
        for i in range(nx):
            bm.faces.new((rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); me.materials.append(velvet)
    return o
curL = G_(curtain("curtain_L", 6.6, -1)); curR = G_(curtain("curtain_R", 6.6, 1))
curL.location = (-GAP, CUR_Y, 0.005); curR.location = (GAP, CUR_Y, 0.005)
for f, d in ((1, 0.0), (F_OPEN, 0.0), (F_OPEN + 32, 3.2)):
    curL.location.x = -GAP - d; curR.location.x = GAP + d
    curL.keyframe_insert("location", frame=f); curR.keyframe_insert("location", frame=f)
for fc in fcurves(curL) + fcurves(curR):
    for k in fc.keyframe_points: k.interpolation = "BEZIER"
G_(box("valance", (14.4, 0.25, 1.0), (0, CUR_Y - 0.15, 6.1), velvet))
# mikrofon (BlenderKit 828ee6c4) parda oldida
micg, _ = import_into(BK + "828ee6c4_u.glb", None, (0.0, -2.05, 0), (0, 0, 180), 1.0)
G_(micg)
# zal: pog'onali qatorlar, kreslolar, tomoshabin siluetlari, telefon ekranlari, EXIT belgilari
HZ = -1.0
carpet_m = mat("carpet", (0.06, 0.012, 0.015), 0.95)
G_(plane("hall_floor", (20, 24), (0, SY0 - 12, HZ), carpet_m))
for sx in (-1, 1):
    G_(box(f"hall_wall{sx}", (0.3, 24, 9), (sx * 9.5, SY0 - 12, HZ + 4.5), mat("hall_wall", (0.03, 0.025, 0.03), 0.8)))
G_(box("hall_ceil", (19, 24, 0.3), (0, SY0 - 12, 7.6), mat("hall_ceil", (0.01, 0.01, 0.012), 0.9)))
seat_m = mat("seat", (0.11, 0.008, 0.014), 0.8, sss=0.0)
people_m = mat("people", (0.012, 0.01, 0.011), 0.5)
hair_m = mat("people_hair", (0.015, 0.01, 0.008), 0.4)
phone_m = mat("phone", (0.7, 0.85, 1.0), 0.3, emit=6.0)
def _joined(name, parts):
    objs = []
    for (kind, sz, loc, m_) in parts:
        if kind == "box": objs.append(box(name + "_p", sz, loc, m_))
        else:
            o = sphere(name + "_p", 1.0, loc, m_, scale=sz, sub=2); bpy.context.view_layer.objects.active = o
            bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.ops.object.transform_apply(scale=True)
            objs.append(o)
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join()
    o = bpy.context.object; o.name = name
    bpy.ops.object.select_all(action="DESELECT")
    return o
seat_proto = _joined("seat_proto", [("box", (0.52, 0.5, 0.12), (0, 0, 0.45), seat_m), ("box", (0.52, 0.1, 0.62), (0, 0.27, 0.72), seat_m),
                                    ("box", (0.06, 0.5, 0.25), (0.28, 0, 0.6), seat_m)])
person_proto = _joined("person_proto", [("sph", (0.21, 0.13, 0.24), (0, 0.05, 0.86), people_m), ("sph", (0.085, 0.1, 0.11), (0, 0.04, 1.2), people_m),
                                        ("sph", (0.09, 0.095, 0.1), (0, 0.07, 1.23), hair_m)])
rp = random.Random(21)
NROW, NSEAT = 13, 16
for i in range(NROW):
    y = SY0 - 1.3 - 1.0 * i; z = HZ + 0.26 * i
    if i: G_(box(f"riser{i}", (18.5, 1.0, 0.26 * i), (0, y, HZ + 0.13 * i), carpet_m))
    for j in range(NSEAT):
        x = -7.6 + j * 1.0 + (0.5 if i % 2 else 0)
        s_ = seat_proto.copy(); s_.name = f"seat{i}_{j}"; sc.collection.objects.link(s_); s_.location = (x, y, z); G_(s_)
        if rp.random() < 0.8:
            p_ = person_proto.copy(); p_.name = f"person{i}_{j}"; sc.collection.objects.link(p_)
            p_.location = (x + rp.uniform(-0.05, 0.05), y - 0.05, z + rp.uniform(-0.04, 0.06))
            p_.rotation_euler = (rp.uniform(-0.08, 0.08), 0, rp.uniform(-0.25, 0.25)); s_k = rp.uniform(0.9, 1.08); p_.scale = (s_k,) * 3
            G_(p_)
            if rp.random() < 0.07:
                G_(box(f"phone{i}_{j}", (0.07, 0.006, 0.13), (x, y - 0.32, z + 1.05), phone_m, rot=(-15, 0, 0)))
G_(seat_proto); G_(person_proto); seat_proto.location = (0, 30, -20); person_proto.location = (0, 30, -20)
exit_m = mat("exit", (0.2, 1.0, 0.35), 0.4, emit=6.0)
for sx in (-1, 1):
    for y in (SY0 - 4, SY0 - 13):
        G_(box(f"exit{sx}{y}", (0.05, 0.5, 0.2), (sx * 9.3, y, HZ + 3.0), exit_m))
# projektor nurlari (soxta hajmli konuslar)
def beam_mat(name, col, k):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    out = N["Material Output"]; N.remove(N["Principled BSDF"])
    tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Generated"], sep.inputs[0])
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.5
    edge = P.math_n(N, L, "POWER", lw.outputs["Facing"], 2.0)
    core = P.math_n(N, L, "SUBTRACT", 1.0, edge, clamp=True)
    g = P.math_n(N, L, "POWER", sep.outputs["Z"], 1.5)                 # konus uchida (projektor) yorqin
    st = P.math_n(N, L, "MULTIPLY", P.math_n(N, L, "MULTIPLY", core, g), k)
    em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*col, 1); L.new(st, em.inputs["Strength"])
    tr = N.new("ShaderNodeBsdfTransparent"); ad = N.new("ShaderNodeAddShader")
    L.new(tr.outputs[0], ad.inputs[0]); L.new(em.outputs[0], ad.inputs[1]); L.new(ad.outputs[0], out.inputs[0])
    return m
def beam(name, src, tgt, r_end, m):
    d = Vector(tgt) - Vector(src); Lb = d.length
    bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=r_end, radius2=0.12, depth=Lb, location=(0, 0, 0))
    o = bpy.context.object; o.name = name; o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = True
    o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(-d)
    o.location = (Vector(src) + Vector(tgt)) / 2
    o.visible_shadow = False; o.visible_diffuse = False; o.visible_glossy = False
    return o
bm_m = beam_mat("beam_m", (1.0, 0.9, 0.75), 0.35)
SPOTS = [((-4.5, -10.5, 6.2), (0.0, -1.6, 0.6)), ((4.5, -10.5, 6.2), (0.0, -1.6, 0.6)), ((0.0, -12.0, 6.8), (0.0, -0.9, 1.0))]
beams = [G_(beam(f"beam{i}", s_, t_, 1.4 if i < 2 else 1.1, bm_m)) for i, (s_, t_) in enumerate(SPOTS)]
spot_m = mat("spot_lens", (1.0, 0.95, 0.85), 0.2, emit=60.0)
for i, (s_, t_) in enumerate(SPOTS):
    G_(sphere(f"spot_lens{i}", 0.14, s_, spot_m, scale=(1, 1, 1), sub=2))

# ======================================================================
# 2) MEGAN: asabiy turish (Nervously_Look_Around), qo'llar qoringa (IK), yugurish, mikrofonga yurish
# ======================================================================
mroot, meg, mmeshes = mc.load_character("meg", "Megan.fbx"); sc.render.fps = 24
soften(mmeshes, 0.48)
XRP = V(30.0, 0.0, 0.0); RUNP = V(60.0, 6.0, 0.0)
NER = A_("Nervously_Look_Around.fbx")
strip(meg, NER, 1, repeat=span(NER, END + 6))
RUNA = A_("Run_Forward.fbx")
RU0, RU1 = S["run"]
strip(meg, RUNA, RU0 - 3, repeat=span(RUNA, RU1 - RU0 + 8))
WALK = A_("Female_Walk.fbx")
strip(meg, WALK, F_WALK, repeat=span(WALK, END - F_WALK + 6), bi=10)
# yurish tezligi: asl (inplace=False) harakatdagi Hips siljishidan
_wf = A_("Female_Walk.fbx", inplace=False)
_d = 0.0
for fc in mc._fcurves(_wf):
    if fc.data_path == 'pose.bones["mixamorig:Hips"].location' and fc.array_index in (1, 2):
        a_, b_ = _wf.frame_range; _d = max(_d, abs(fc.evaluate(b_) - fc.evaluate(a_)))
WALK_V = _d * meg.matrix_world.to_scale()[0] / ((_wf.frame_range[1] - _wf.frame_range[0]) / 30.0)
if not (0.6 < WALK_V < 2.0): WALK_V = 1.2
RUN_V = 3.6
print("WALK_V", WALK_V)
place(mroot, 1, (0, 0, 0), 0)
place(mroot, S["brain"][0], tuple(XRP), 0)
place(mroot, RU0, tuple(RUNP), 0)
place(mroot, RU1, tuple(RUNP + V(0, -RUN_V * (RU1 - RU0) / 24, 0)), 0)
place(mroot, RU1 + 1, (0, 0, 0), 0)
place(mroot, F_WALK, (0, 0, 0), 0)
place(mroot, END + 2, (0, -WALK_V * (END + 2 - F_WALK) / 24, 0), 0)
for fc in fcurves(mroot):
    for k in fc.keyframe_points:
        k.interpolation = "LINEAR" if int(k.co.x) in (RU0, F_WALK) else "CONSTANT"
for o in mmeshes:
    if "Sneakers" in o.name or "Pants" in o.name or "Shirt" in o.name or "Hair" in o.name or "Body" in o.name or "Eyelash" in o.name:
        vis(o, MEGR, recursive=False)

headE = child_of_bone("meg_head", meg, "Head")
spineE = child_of_bone("meg_spine", meg, "Spine")
sp2E = child_of_bone("meg_spine2", meg, "Spine2")
hipsE = child_of_bone("meg_hips", meg, "Hips")
faceT = empty("faceT", (0.0, 0.075, 0.11), headE)
bellyT = empty("bellyT", (0.02, 0.03, 0.12), spineE)
# qo'llar qoringa: ForeArm IK (bilak nishoni) + Hand DAMPED_TRACK (barmoqlar ichkariga) + LOCKED_TRACK (kaft qoringa)
IK_IN = float(os.environ.get("IK_IN", 0.10)); POLE_A = float(os.environ.get("POLE_A", -90))
ik_cons = []
for side, sx in (("Left", 1), ("Right", -1)):
    tgt = empty(f"ik_{side}", (sx * 0.125, 0.04 if sx > 0 else -0.01, IK_IN), spineE)
    pole = empty(f"pole_{side}", (sx * 0.5, 0.05, -0.45), spineE)
    pb = meg.pose.bones[f"mixamorig:{side}ForeArm"]
    c = pb.constraints.new("IK"); c.target = tgt; c.pole_target = pole; c.pole_angle = R(POLE_A); c.chain_count = 2; c.use_tail = True
    hb = meg.pose.bones[f"mixamorig:{side}Hand"]
    fing = empty(f"fing_{side}", (-sx * 0.04, 0.03 if sx > 0 else -0.02, 0.15), spineE)
    inner = empty(f"inner_{side}", (sx * 0.02, 0.02, -0.05), spineE)
    d = hb.constraints.new("DAMPED_TRACK"); d.target = fing; d.track_axis = "TRACK_Y"
    lk = hb.constraints.new("LOCKED_TRACK"); lk.target = inner; lk.track_axis = "TRACK_Z"; lk.lock_axis = "LOCK_Y"
    ik_cons += [c, d, lk]
B0 = S["belly"][0]
for f, v in ((1, 0.0), (B0 + 12, 0.0), (B0 + 30, 1.0), (RU0 - 1, 1.0), (RU0, 0.0), (RU1, 0.0), (RU1 + 1, 1.0), (F_WALK - 4, 1.0), (F_WALK + 10, 0.0)):
    for c in ik_cons:
        c.influence = v; c.keyframe_insert("influence", frame=f)
for c in ik_cons:
    fcp = c.id_data.animation_data.action if c.id_data.animation_data else None
for fc in fcurves(meg):
    if "influence" in fc.data_path:
        for k in fc.keyframe_points:
            k.interpolation = "CONSTANT" if int(k.co.x) in (RU0 - 1, RU1) else "BEZIER"

def wpos(o, f):
    sc.frame_set(f); bpy.context.view_layer.update(); return o.matrix_world.translation.copy()
FACE = {n: wpos(faceT, (a + b) // 2) for n, (a, b) in S.items()}
BELLY = {n: wpos(bellyT, (a + b) // 2) for n, (a, b) in S.items()}
print("FACE", {k: tuple(round(x, 3) for x in v) for k, v in FACE.items()})

# ======================================================================
# 3) RENTGEN TANA: shaffof Megan, miya + bodomsimon tana, yurak, orqa miya, arteriyalar, mushaklar, oshqozon
# ======================================================================
XRA = XR + RUNR
xbody = xr_mat("xr_body")
ghosts = []
for o in mmeshes:
    if "Eyelash" in o.name or "Sneakers" in o.name: continue
    g = o.copy(); g.name = o.name + "_xray"; sc.collection.objects.link(g)
    g.animation_data_clear()
    for slot in g.material_slots: slot.link = "OBJECT"; slot.material = xbody
    ghosts.append(g)
for g in ghosts: vis(g, XRA, recursive=False)
for o in mmeshes: vis(o, MEGR, recursive=False)
xr_objs = []
def X_(o): xr_objs.append(o); return o
# miya
xb_m = brain_mat2("xbrain_m", 0.8)
xbrain, _ = P.build_brain("xbrain", headE, size=0.074)
xbrain.location = (0, 0.11, 0.03); xbrain.rotation_euler = (R(-90), 0, 0)
for o in xbrain.children_recursive:
    if o.type == "MESH": o.data.materials.clear(); o.data.materials.append(xb_m)
X_(xbrain)
val_key(xb_m, "glow", 1, 0.8); val_key(xb_m, "red", 1, 0.0)
BR0, BR1 = S["brain"]
val_key(xb_m, "glow", BR0 + 10, 0.8); val_key(xb_m, "glow", BR0 + 30, 2.5)
val_key(xb_m, "glow", F_XAVF - 1, 2.5); val_key(xb_m, "glow", F_XAVF, 9.0); val_key(xb_m, "red", F_XAVF - 1, 0.0); val_key(xb_m, "red", F_XAVF, 0.55)
val_key(xb_m, "glow", F_XAVF + 10, 3.0); val_key(xb_m, "glow", BR1, 3.0)
val_key(xb_m, "red", S["amyg"][0], 0.3); val_key(xb_m, "glow", S["amyg"][0], 2.0)
for f in range(F_TAHDID, S["fight"][1], 6):
    val_key(xb_m, "glow", f, 6.0); val_key(xb_m, "glow", f + 3, 2.0)
val_key(xb_m, "red", F_TAHDID - 1, 0.3); val_key(xb_m, "red", F_TAHDID, 1.0)
for fc in mc._fcurves(xb_m.node_tree.animation_data.action):
    for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
amyg_m = glow_mat("amyg_m", (1.0, 0.08, 0.04), 0.6, opac=0.8, base=0.6)
for sx in (1, -1):
    X_(sphere(f"amyg{sx}", 1.0, (sx * 0.021, 0.078, 0.02), amyg_m, scale=(0.0055, 0.006, 0.01), sub=3, parent=headE))
val_key(amyg_m, "glow", 1, 0.6); val_key(amyg_m, "glow", S["amyg"][0], 1.5)
f = F_TAHDID
while f < S["fight"][1]:
    val_key(amyg_m, "glow", f, 14.0); val_key(amyg_m, "glow", f + 4, 3.0); f += 8
ckey(amyg_m.node_tree, "LINEAR")
# signal halqalari (bodomsimon tanadan tarqaladi)
ring_m = glow_mat("ring_m", (1.0, 0.1, 0.05), 3.0, opac=0.9, base=0.8)
for k in range(3):
    bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.025, major_segments=64, minor_segments=8, location=(0, 0, 0))
    rg = bpy.context.object; rg.name = f"ring{k}"; rg.data.materials.append(ring_m)
    rg.parent = headE; rg.location = (0, 0.078, 0.02)
    f0 = F_TAHDID + 6 * k
    for f, s_ in ((1, 0.001), (f0 - 1, 0.001), (f0, 0.02), (f0 + 14, 0.2)):
        rg.scale = (s_,) * 3; rg.keyframe_insert("scale", frame=f)
    vis(rg, [(f0, f0 + 14)])
# yurak (BlenderKit 652dce3c)
heart_m = glow_mat("heart_m", (1.0, 0.12, 0.08), 1.0, opac=0.85, base=0.7)
heartE = empty("heartE", (0.018, -0.105, 0.035), sp2E)
hg, _ = import_into(BK + "652dce3c_u.glb", heartE, (0, 0, 0), (-90, 0, 18), 1.65, heart_m)
X_(heartE)
f = 1; beat = []
while f < END:
    fast = f >= F_YOQADI - 30
    per = 10 if f >= F_YOQADI else (14 if fast else 19)
    beat.append(f); f += per
for f in beat:
    heartE.scale = (1, 1, 1); heartE.keyframe_insert("scale", frame=f)
    heartE.scale = (1.14, 1.14, 1.14); heartE.keyframe_insert("scale", frame=f + 2)
    heartE.scale = (0.96, 0.96, 0.96); heartE.keyframe_insert("scale", frame=f + 5)
val_key(heart_m, "glow", 1, 1.0)
for f in beat:
    if f >= S["fight"][0]:
        val_key(heart_m, "glow", f, 1.0); val_key(heart_m, "glow", f + 2, 4.0 if f >= F_YOQADI else 2.5); val_key(heart_m, "glow", f + 5, 1.2)
# oshqozon (kichik, tana ichida) — BlenderKit 1855ece9
stom_xm = glow_mat("stom_xm", (1.0, 0.5, 0.38), 1.0, opac=0.6, base=0.35)
stE = empty("stomachE", (0.03, -0.035, 0.035), spineE)
sg, _ = import_into(BK + "1855ece9_u.glb", stE, (0, 0, 0), (-90, 0, 0), 0.58, stom_xm)
X_(stE)
# orqa miya (har suyakda bir bo'lak) — impulslar pastga yuradi
cord_m = train_mat("cord_m", col=(0.9, 0.7, 0.35), pcol=(1.0, 0.65, 0.2))
for bn in ("Neck", "Spine2", "Spine1", "Spine", "Hips"):
    e = child_of_bone(f"cordE_{bn}", meg, bn); Lb = blen(bn)
    X_(P.tube(f"cord_{bn}", [(0, 0, -0.05), (0, Lb * 0.5, -0.052), (0, Lb + 0.004, -0.05)], 0.006, cord_m, e))
FI0, FI1 = S["fight"]
val_key(cord_m, "count", 1, 2.0); val_key(cord_m, "glow", 1, 0.5); val_key(cord_m, "amp", 1, 0.0); val_key(cord_m, "phase", 1, 0.0)
val_key(cord_m, "amp", FI0 + 4, 0.0); val_key(cord_m, "amp", FI0 + 10, 20.0); val_key(cord_m, "phase", FI0 + 4, 0.0)
val_key(cord_m, "phase", FI1 + 1, -(FI1 + 1 - FI0 - 4) / 5.0); val_key(cord_m, "amp", FI1 + 1, 20.0); val_key(cord_m, "amp", FI1 + 2, 0.0)
for fc in mc._fcurves(cord_m.node_tree.animation_data.action):
    for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
# arteriyalar: aorta (umurtqa oldida), qo'l va oyoqlarga; mushaklar (qip-qizil yonadi)
art_m = train_mat("art_m", col=(0.55, 0.02, 0.02), pcol=(1.0, 0.12, 0.05))
def art(bn, pts, r):
    e = child_of_bone(f"artE_{bn}_{len(xr_objs)}", meg, bn)
    return X_(P.tube(f"art_{bn}_{len(xr_objs)}", pts, r * 0.6, art_m, e))
for bn in ("Spine2", "Spine1", "Spine"):
    Lb = blen(bn); art(bn, [(0.012, Lb + 0.003, 0.0), (0.012, Lb * 0.5, 0.004), (0.012, -0.003, 0.0)], 0.007)
for sx in (1, -1):
    s_ = "Left" if sx > 0 else "Right"
    art("Hips", [(0.012 * sx, 0.0, 0.0), (0.05 * sx, -0.03, 0.01), (0.089 * sx, -0.052, 0.005)], 0.006)
    for bn, r in ((f"{s_}Shoulder", 0.005), (f"{s_}Arm", 0.0045), (f"{s_}ForeArm", 0.004), (f"{s_}UpLeg", 0.0055), (f"{s_}Leg", 0.0048)):
        Lb = blen(bn); art(bn, [(0, -0.004, 0), (0.004, Lb * 0.5, 0.004), (0, Lb + 0.004, 0)], r)
    art(f"{s_}Foot", [(0, -0.004, 0), (0, blen(f"{s_}Foot") * 0.8, 0)], 0.0035)
    art(f"{s_}Hand", [(0, -0.004, 0), (0, 0.06, 0)], 0.003)
val_key(art_m, "count", 1, 3.0); val_key(art_m, "glow", 1, 0.6); val_key(art_m, "amp", 1, 0.0); val_key(art_m, "phase", 1, 0.0)
LI0, LI1 = S["limbs"]
val_key(art_m, "glow", LI0, 0.8); val_key(art_m, "amp", LI0, 0.0); val_key(art_m, "phase", LI0, 0.0)
val_key(art_m, "amp", LI0 + 6, 30.0); val_key(art_m, "glow", F_HAYDA, 1.0); val_key(art_m, "glow", F_HAYDA + 6, 4.0)
val_key(art_m, "phase", RU1 + 1, (RU1 + 1 - LI0) / 6.0)
for fc in mc._fcurves(art_m.node_tree.animation_data.action):
    for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
musc_m = glow_mat("musc_m", (1.0, 0.06, 0.04), 0.3, opac=0.7, base=0.5)
MUSC = []
for sx in (1, -1):
    s_ = "Left" if sx > 0 else "Right"
    for bn, loc, scl in ((f"{s_}UpLeg", (0, 0.2, 0.035), (0.058, 0.16, 0.06)), (f"{s_}UpLeg", (0, 0.22, -0.03), (0.05, 0.15, 0.05)),
                         (f"{s_}Leg", (0, 0.13, -0.035), (0.042, 0.12, 0.045)),
                         (f"{s_}Arm", (-0.018, 0.13, 0), (0.035, 0.1, 0.035)), (f"{s_}ForeArm", (0, 0.09, 0), (0.03, 0.09, 0.03))):
        e = child_of_bone(f"muscE_{bn}_{len(MUSC)}", meg, bn)
        MUSC.append(X_(sphere(f"musc_{bn}_{len(MUSC)}", 1.0, loc, musc_m, scale=scl, sub=3, parent=e)))
val_key(musc_m, "glow", 1, 0.25); val_key(musc_m, "glow", F_HAYDA - 4, 0.25); val_key(musc_m, "glow", F_HAYDA + 8, 3.5)
val_key(musc_m, "glow", RU1, 4.0)
for fc in mc._fcurves(musc_m.node_tree.animation_data.action):
    for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
# "kurash yoki qoch" — butun tana qizil chaqnaydi
xb_nodes = xbody.node_tree.nodes
em_body = next(n for n in xb_nodes if n.type == "EMISSION")
for f, c_ in ((1, (0.35, 0.75, 1.0)), (F_YOQADI - 1, (0.35, 0.75, 1.0)), (F_YOQADI, (1.0, 0.25, 0.15)), (F_YOQADI + 16, (0.75, 0.55, 0.9)),
              (S["drain"][0], (0.35, 0.75, 1.0))):
    em_body.inputs["Color"].default_value = (*c_, 1); em_body.inputs["Color"].keyframe_insert("default_value", frame=f)
for o in list(xr_objs): vis(o, XRA)
# yugurish poli: qorong'i, nurli to'r chiziqlari (harakatni ko'rsatadi)
grid_m = bpy.data.materials.new("grid"); grid_m.use_nodes = True
N = grid_m.node_tree.nodes; L = grid_m.node_tree.links; gb = N["Principled BSDF"]
gb.inputs["Base Color"].default_value = (0.01, 0.015, 0.025, 1); gb.inputs["Roughness"].default_value = 0.3
tcg = N.new("ShaderNodeTexCoord"); sepg = N.new("ShaderNodeSeparateXYZ"); L.new(tcg.outputs["Object"], sepg.inputs[0])
def _ln(a):
    return P.math_n(N, L, "LESS_THAN", P.math_n(N, L, "ABSOLUTE", P.math_n(N, L, "SUBTRACT", P.math_n(N, L, "FRACT", a), 0.5)), 0.015)
lines_ = P.math_n(N, L, "MAXIMUM", _ln(sepg.outputs["X"]), _ln(sepg.outputs["Y"]))
gb.inputs["Emission Color"].default_value = (0.25, 0.6, 1.0, 1)
L.new(P.math_n(N, L, "MULTIPLY", lines_, 2.5), gb.inputs["Emission Strength"])
gp = plane("run_floor", (8, 30), tuple(RUNP + V(0, -6, 0)), grid_m); vis(gp, RUNR)
gp2 = plane("xr_floor", (8, 8), tuple(XRP), grid_m); vis(gp2, XR)

# ======================================================================
# 4) OSHQOZON STUDIYASI: katta oshqozon (shaffof/rentgen <-> haqiqiy), tomirlar, nervlar, kapalaklar, ovqat
# ======================================================================
STO = V(0.0, 40.0, 0.7)
sto_objs = []
def T_(o): sto_objs.append(o); return o
def stomach_mat():
    m = bpy.data.materials.new("stom_hero"); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    out = N["Material Output"]; b = N["Principled BSDF"]
    xr = value_node(m, "xr", 1.0); blood = value_node(m, "blood", 1.0); nerve = value_node(m, "nerve", 0.0); nw = value_node(m, "nw", 0.0)
    tc = N.new("ShaderNodeTexCoord")
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 9.0; nz.inputs["Detail"].default_value = 6
    L.new(tc.outputs["Object"], nz.inputs["Vector"])
    # tomirlar: buralgan Voronoi qirralari
    warp = N.new("ShaderNodeMix"); warp.data_type = "VECTOR"; warp.inputs["Factor"].default_value = 0.35
    L.new(tc.outputs["Object"], warp.inputs[4]); L.new(nz.outputs["Color"], warp.inputs[5])
    vo = N.new("ShaderNodeTexVoronoi"); vo.feature = "DISTANCE_TO_EDGE"; vo.inputs["Scale"].default_value = 14.0
    L.new(warp.outputs[1], vo.inputs["Vector"])
    vein = P.math_n(N, L, "SUBTRACT", 1.0, P.math_n(N, L, "DIVIDE", vo.outputs["Distance"], 0.035), clamp=True)
    vo2 = N.new("ShaderNodeTexVoronoi"); vo2.feature = "DISTANCE_TO_EDGE"; vo2.inputs["Scale"].default_value = 33.0
    L.new(warp.outputs[1], vo2.inputs["Vector"])
    vein2 = P.math_n(N, L, "SUBTRACT", 1.0, P.math_n(N, L, "DIVIDE", vo2.outputs["Distance"], 0.03), clamp=True)
    veins = P.math_n(N, L, "MAXIMUM", vein, P.math_n(N, L, "MULTIPLY", vein2, 0.6))
    healthy = N.new("ShaderNodeMix"); healthy.data_type = "RGBA"
    healthy.inputs[6].default_value = (0.62, 0.13, 0.11, 1); healthy.inputs[7].default_value = (0.8, 0.26, 0.22, 1)
    L.new(nz.outputs["Fac"], healthy.inputs["Factor"])
    pale = N.new("ShaderNodeMix"); pale.data_type = "RGBA"
    pale.inputs[6].default_value = (0.78, 0.72, 0.66, 1); pale.inputs[7].default_value = (0.86, 0.8, 0.74, 1)
    L.new(nz.outputs["Fac"], pale.inputs["Factor"])
    tis = N.new("ShaderNodeMix"); tis.data_type = "RGBA"; L.new(blood, tis.inputs["Factor"]); L.new(pale.outputs[2], tis.inputs[6]); L.new(healthy.outputs[2], tis.inputs[7])
    vcol = N.new("ShaderNodeMix"); vcol.data_type = "RGBA"; L.new(blood, vcol.inputs["Factor"])
    vcol.inputs[6].default_value = (0.45, 0.42, 0.5, 1); vcol.inputs[7].default_value = (0.35, 0.01, 0.02, 1)
    col = N.new("ShaderNodeMix"); col.data_type = "RGBA"; L.new(veins, col.inputs["Factor"]); L.new(tis.outputs[2], col.inputs[6]); L.new(vcol.outputs[2], col.inputs[7])
    L.new(col.outputs[2], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.32; b.inputs["Coat Weight"].default_value = 0.35; b.inputs["Coat Roughness"].default_value = 0.15
    b.inputs["Subsurface Weight"].default_value = 0.15; b.inputs["Subsurface Scale"].default_value = 0.01
    bmp = N.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = 0.25; L.new(P.math_n(N, L, "ADD", nz.outputs["Fac"], P.math_n(N, L, "MULTIPLY", veins, 0.6)), bmp.inputs["Height"])
    L.new(bmp.outputs[0], b.inputs["Normal"])
    # nervlar: ingichka sariq chiziqlar, miltillaydi
    nz4 = N.new("ShaderNodeTexNoise"); nz4.noise_dimensions = "4D"; nz4.inputs["Scale"].default_value = 6.0
    L.new(tc.outputs["Object"], nz4.inputs["Vector"]); L.new(nw, nz4.inputs["W"])
    vo3 = N.new("ShaderNodeTexVoronoi"); vo3.feature = "DISTANCE_TO_EDGE"; vo3.inputs["Scale"].default_value = 22.0
    w3 = N.new("ShaderNodeMix"); w3.data_type = "VECTOR"; w3.inputs["Factor"].default_value = 0.5
    L.new(tc.outputs["Object"], w3.inputs[4]); L.new(nz4.outputs["Color"], w3.inputs[5]); L.new(w3.outputs[1], vo3.inputs["Vector"])
    nline = P.math_n(N, L, "SUBTRACT", 1.0, P.math_n(N, L, "DIVIDE", vo3.outputs["Distance"], 0.04), clamp=True)
    fl = P.math_n(N, L, "POWER", nz4.outputs["Fac"], 3.0)
    L.new(P.math_n(N, L, "MULTIPLY", P.math_n(N, L, "MULTIPLY", nline, P.math_n(N, L, "ADD", P.math_n(N, L, "MULTIPLY", fl, 6.0), 0.2)), nerve), b.inputs["Emission Strength"])
    b.inputs["Emission Color"].default_value = (1.0, 0.8, 0.2, 1)
    # rentgen (shaffof) rejimi
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.4
    fac = P.math_n(N, L, "POWER", lw.outputs["Facing"], 1.4)
    em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (1.0, 0.45, 0.4, 1)
    L.new(P.math_n(N, L, "ADD", P.math_n(N, L, "MULTIPLY", fac, 2.2), P.math_n(N, L, "MULTIPLY", veins, 0.8)), em.inputs["Strength"])
    tr = N.new("ShaderNodeBsdfTransparent")
    mxx = N.new("ShaderNodeMixShader"); L.new(P.math_n(N, L, "ADD", P.math_n(N, L, "MULTIPLY", fac, 0.6), 0.1, clamp=True), mxx.inputs[0])
    L.new(tr.outputs[0], mxx.inputs[1]); L.new(em.outputs[0], mxx.inputs[2])
    mm = N.new("ShaderNodeMixShader"); L.new(xr, mm.inputs[0]); L.new(b.outputs[0], mm.inputs[1]); L.new(mxx.outputs[0], mm.inputs[2])
    L.new(mm.outputs[0], out.inputs[0])
    return m
stom_m = stomach_mat()
stoE = T_(empty("stoE", tuple(STO)))
sq = empty("sto_sq", (0, 0, 0.1), stoE)
sh, sh_new = import_into(BK + "1855ece9_u.glb", sq, (0, 0, -0.1), (0, 0, 0), 1.0, stom_m)
smesh = next(o for o in sh_new if o.type == "MESH")
ss_ = smesh.modifiers.new("sub", "SUBSURF"); ss_.levels = 1; ss_.render_levels = 2
for p in smesh.data.polygons: p.use_smooth = True
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
_me = smesh.evaluated_get(dg).to_mesh()
_mw = smesh.matrix_world.copy()
_verts = [_mw @ v.co for v in _me.vertices]
_polys = [tuple(p.vertices) for p in _me.polygons]
smesh.evaluated_get(dg).to_mesh_clear()
BVH = BVHTree.FromPolygons(_verts, _polys)
low = [v for v in _verts if v.z < STO.z + 0.21]
SC_ = sum(low, Vector()) / len(low)                   # oshqozon tanasi markazi (dunyo)
SX_ = (min(v.x for v in low), max(v.x for v in low)); SZ_ = (min(v.z for v in low), max(v.z for v in low))
print("STO centre", SC_, SX_, SZ_)
def front(x, z):
    hit = BVH.ray_cast(Vector((x, STO.y - 1.0, z)), Vector((0, 1, 0)))
    return hit
# tomirlar (3D): sirt bo'ylab, keyin kadrdan tashqariga
sart_m = train_mat("sart_m", col=(0.5, 0.02, 0.03), pcol=(1.0, 0.15, 0.08))
SVESS = []
def surf_path(pts2d, out_dir, r):
    pts = []
    for (x, z) in pts2d:
        h = front(x, z)
        if h[0] is not None: pts.append(h[0] + h[1] * 0.004)
    if len(pts) < 2: return None
    last = pts[-1]
    for k in (1, 2, 3): pts.append(last + Vector(out_dir) * 0.12 * k)
    pts = [tuple(p - STO) for p in pts]
    o = T_(P.tube(f"svess{len(SVESS)}", pts, r, sart_m, stoE)); SVESS.append(o); return o
cx, cz = SC_.x, SC_.z
w_ = SX_[1] - SX_[0]; h_ = SZ_[1] - SZ_[0]
for k, t in enumerate((0.15, 0.32, 0.5, 0.68, 0.85)):
    z = SZ_[0] + h_ * t
    xs = [SX_[0] + w_ * u for u in (0.95, 0.75, 0.55, 0.35, 0.15)]
    surf_path([(x, z + 0.012 * math.sin(i * 1.7 + k)) for i, x in enumerate(xs)], (-1, -0.4, 0.4 if k > 2 else -0.4), 0.0028)
surf_path([(SX_[1] - 0.012, SZ_[0] + h_ * t) for t in (0.1, 0.3, 0.5, 0.7, 0.9)] + [(SX_[1] - 0.03, SZ_[1] + 0.02)], (0.6, -0.3, 0.8), 0.004)
surf_path([(cx + 0.005 * math.sin(t * 6), SZ_[0] + h_ * t) for t in (0.05, 0.25, 0.45, 0.65, 0.85, 1.0)], (0.3, -0.5, 1.0), 0.0035)
for f, v in ((1, 0.0),):
    val_key(sart_m, "count", f, 3.0); val_key(sart_m, "amp", f, 0.0); val_key(sart_m, "glow", f, 0.4); val_key(sart_m, "phase", f, 0.0)
DR0, DR1 = S["drain"]
val_key(sart_m, "amp", DR0, 0.0); val_key(sart_m, "phase", DR0, 0.0); val_key(sart_m, "amp", DR0 + 6, 25.0); val_key(sart_m, "glow", DR0, 0.6)
val_key(sart_m, "glow", DR1, 0.15); val_key(sart_m, "phase", DR1 + 1, (DR1 + 1 - DR0) / 7.0); val_key(sart_m, "amp", DR1 + 1, 0.0)
PA0, PA1 = S["pale"]
val_key(sart_m, "amp", PA0, 4.0); val_key(sart_m, "phase", PA0, 0.0); val_key(sart_m, "glow", PA0, 0.3)
val_key(sart_m, "amp", F_KESKIN, 4.0); val_key(sart_m, "amp", F_KESKIN + 8, 0.0); val_key(sart_m, "glow", F_KESKIN + 8, 0.0)
val_key(sart_m, "phase", PA1 + 1, (PA1 + 1 - PA0) / 16.0)
for fc in mc._fcurves(sart_m.node_tree.animation_data.action):
    for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
for o in SVESS:
    P.tube_r(o, 1, o["r0"]); P.tube_r(o, F_KESKIN, o["r0"]); P.tube_r(o, F_KESKIN + 8, o["r0"] * 0.45)
# nervlar (3D): sirt bo'ylab ingichka sariq tolalar, impulslar
snerv_m = train_mat("snerv_m", col=(0.7, 0.45, 0.08), pcol=(1.0, 0.55, 0.05))
SNERV = []
rnv = random.Random(77)
for k in range(9):
    z0 = SZ_[0] + h_ * rnv.uniform(0.15, 0.85); x0 = SX_[0] + w_ * rnv.uniform(0.3, 0.9)
    pts2 = []; x, z = x0, z0; a = rnv.uniform(0, 6.28)
    for i in range(9):
        pts2.append((x, z)); a += rnv.uniform(-0.6, 0.6); x += 0.018 * math.cos(a); z += 0.018 * math.sin(a)
    pts = []
    for (x, z) in pts2:
        h = front(x, z)
        if h[0] is not None: pts.append(tuple(h[0] + h[1] * 0.0025 - STO))
    if len(pts) >= 3:
        o = T_(P.tube(f"snerv{k}", pts, 0.0013, snerv_m, stoE)); SNERV.append(o)
val_key(snerv_m, "count", 1, 2.0); val_key(snerv_m, "glow", 1, 0.2); val_key(snerv_m, "amp", 1, 0.0); val_key(snerv_m, "phase", 1, 0.0)
val_key(snerv_m, "amp", S["nerves"][0], 3.0); val_key(snerv_m, "phase", S["nerves"][0], 0.0)
val_key(snerv_m, "amp", F_BEZOVTA, 12.0); val_key(snerv_m, "glow", F_BEZOVTA, 1.0)
val_key(snerv_m, "phase", S["nerves"][1] + 1, (S["nerves"][1] + 1 - S["nerves"][0]) / 4.0)
for fc in mc._fcurves(snerv_m.node_tree.animation_data.action):
    for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
# material rejimlari (kadrlar bo'yicha)
def sk(name, f, v): val_key(stom_m, name, f, v)
for n, xr_v in (("bfly", 1.0), ("drain", 0.0), ("digest", 1.0), ("pale", 0.0), ("nerves", 0.0)):
    sk("xr", S[n][0], xr_v)
sk("xr", 1, 1.0)
sk("blood", 1, 1.0); sk("blood", DR0, 1.0); sk("blood", DR1, 0.6); sk("blood", PA0, 0.6); sk("blood", F_KESKIN, 0.55)
sk("blood", F_KESKIN + 8, 0.0)
sk("nerve", 1, 0.0); sk("nerve", PA1, 0.0)
NE0, NE1 = S["nerves"]
rn = random.Random(5)
for f in range(NE0, NE1 + 2, 2):
    sk("nerve", f, rn.uniform(2.0, 6.0) if f >= F_BEZOVTA - 4 else rn.uniform(0.6, 1.5))
sk("nw", 1, 0.0); sk("nw", NE0, 0.0); sk("nw", NE1 + 1, 6.0)
for fc in mc._fcurves(stom_m.node_tree.animation_data.action):
    for kp in fc.keyframe_points:
        kp.interpolation = "CONSTANT" if 'nodes["xr"]' in fc.data_path else "LINEAR"
# siqilish/titrash (sq bo'sh ob'ekti oshqozon tanasi markazida)
sq.location = tuple(SC_ - STO); sh.location = tuple(-(SC_ - STO))
def sqk(f, s_, rz=0.0):
    sq.scale = s_; sq.keyframe_insert("scale", frame=f); sq.rotation_euler = (0, 0, R(rz)); sq.keyframe_insert("rotation_euler", frame=f)
sqk(1, (1, 1, 1))
BF0, BF1 = S["bfly"]
sqk(F_BURISH - 2, (1, 1, 1)); sqk(F_BURISH + 3, (0.84, 1.06, 0.82), 7); sqk(F_BURISH + 7, (0.9, 1.03, 0.88), -4); sqk(BF1, (0.92, 1.02, 0.9), 2)
sqk(BF1 + 1, (1, 1, 1))
DI0, DI1 = S["digest"]
for f in range(DI0, DI1 + 1, 6):
    a_ = 1.0 if f < F_OVQAT else max(0.0, 1 - (f - F_OVQAT) / 10)
    k_ = math.sin((f - DI0) * 0.55)
    sqk(f, (1 + 0.04 * k_ * a_, 1, 1 - 0.05 * k_ * a_))
sqk(DI1 + 1, (1, 1, 1))
for f in range(NE0, NE1 + 1, 2):
    j = 0.035 if f >= F_BEZOVTA else 0.012
    sqk(f, (1 + rn.uniform(-j, j), 1 + rn.uniform(-j, j), 1 + rn.uniform(-j, j)), rn.uniform(-2, 2) * (j / 0.012))
sqk(NE1 + 1, (1, 1, 1))
# kapalaklar (BlenderKit 6355fedd, 567ff6ab — CC0): qanotlar driver bilan qoqiladi
BFLY = []
def butterfly(kind, name, scale, parent=None, seed=0):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=BK + kind + "_u.glb")
    new = [o for o in bpy.data.objects if o not in before]
    body = next(o for o in new if o.parent is None)
    root = empty(name, (0, 0, 0), parent); root.rotation_mode = "QUATERNION"
    body.parent = root; root.scale = (scale,) * 3
    rb = random.Random(seed); sp = rb.uniform(0.9, 1.25); ph = rb.uniform(0, 6.28)
    for w in [o for o in new if o.parent == body]:
        cx_ = sum((Vector(c) for c in w.bound_box), Vector()).x / 8 + w.location.x
        pv = empty(name + "_" + w.name + "_pv", (0, 0, 0), body)
        w.parent = pv
        s_ = 1 if cx_ > 0 else -1
        fc = pv.driver_add("rotation_euler", 1); fc.driver.type = "SCRIPTED"
        fc.driver.expression = f"{-s_}*(0.35+0.85*sin(frame*{sp:.3f}+{ph:.2f}))"
    BFLY.append(root)
    return root
def fly(root, f0, f1, centre, rad, seed, step=5, head=Vector((0, -1, 0))):
    rf = random.Random(seed); pts = []
    for f in list(range(f0, f1 + 1, step)) + [f1 + step]:
        d = Vector((rf.uniform(-1, 1), rf.uniform(-1, 1), rf.uniform(-1, 1)))
        if d.length > 1: d.normalize()
        pts.append((f, Vector(centre) + Vector((d.x * rad[0], d.y * rad[1], d.z * rad[2]))))
    for i, (f, p) in enumerate(pts):
        nxt = pts[min(i + 1, len(pts) - 1)][1]; dv = (nxt - p) if (nxt - p).length > 1e-5 else Vector((1, 0, 0))
        dv.z *= 0.3
        root.location = p; root.keyframe_insert("location", frame=f)
        root.rotation_quaternion = head.rotation_difference(dv.normalized()); root.keyframe_insert("rotation_quaternion", frame=f)
inner_c = tuple(SC_ - STO)
BF_IN = []
for k in range(6):
    b = butterfly("6355fedd" if k % 2 else "567ff6ab", f"bf_in{k}", 0.9, stoE, seed=k)
    fly(b, BF0 - 5, BF1 + 5, inner_c, (w_ * 0.22, 0.025, h_ * 0.2), seed=10 + k, step=9)
    T_(b); BF_IN.append(b)
# ovqat bo'laklari, pufakchalar (hazm) — "ovqat" dan keyin to'xtaydi
food_ms = [mat("food1", (0.55, 0.32, 0.12), 0.6, sss=0.2), mat("food2", (0.62, 0.55, 0.2), 0.6, sss=0.2), mat("food3", (0.3, 0.42, 0.12), 0.6, sss=0.2)]
fz = bpy.data.textures.new("food_n", "CLOUDS"); fz.noise_scale = 0.4
FOOD = []
rf_ = random.Random(31)
foodE = T_(empty("foodE", inner_c, stoE))
for k in range(16):
    o = sphere(f"food{k}", 1.0, (0, 0, 0), rf_.choice(food_ms), sub=2, parent=foodE)
    s_ = rf_.uniform(0.007, 0.014); o.scale = (s_ * rf_.uniform(0.8, 1.3), s_, s_ * rf_.uniform(0.7, 1.1))
    d = o.modifiers.new("d", "DISPLACE"); d.texture = fz; d.strength = 0.35
    r0 = rf_.uniform(0.015, w_ * 0.28); a0 = rf_.uniform(0, 6.28); y0 = rf_.uniform(-0.025, 0.025); wspd = rf_.uniform(0.08, 0.16)
    ang = a0
    for f in range(DI0 - 2, DI1 + 3, 2):
        v_ = 1.0 if f < F_OVQAT else max(0.0, 1 - (f - F_OVQAT) / 9.0)
        ang += wspd * v_
        o.location = (r0 * math.cos(ang), y0, r0 * 0.75 * math.sin(ang)); o.keyframe_insert("location", frame=f)
        o.rotation_euler = (ang * 1.3, ang * 0.7, 0); o.keyframe_insert("rotation_euler", frame=f)
    FOOD.append(o)
acid_m = mat("acid", (0.8, 0.9, 0.3), 0.1, emit=1.5, emit_col=(0.7, 0.9, 0.25))
for k in range(26):
    o = sphere(f"bub{k}", rf_.uniform(0.0015, 0.003), (0, 0, 0), acid_m, sub=1, parent=foodE)
    x0 = rf_.uniform(-w_ * 0.3, w_ * 0.3); y0 = rf_.uniform(-0.03, 0.03); z0 = -h_ * 0.35; zz = z0 + rf_.uniform(0, h_ * 0.5)
    for f in range(DI0 - 2, DI1 + 3, 3):
        v_ = 1.0 if f < F_OVQAT else max(0.0, 1 - (f - F_OVQAT) / 9.0)
        zz += 0.004 * v_
        if zz > h_ * 0.3: zz = z0
        o.location = (x0, y0, zz); o.keyframe_insert("location", frame=f)
    FOOD.append(o)
for o in sto_objs: vis(o, STO_R)
vis(foodE, [S["digest"]])           # otadan keyin (CLAUDE.md: vis qayta yozadi)
for b in BF_IN: vis(b, [S["bfly"]])
for o in SVESS: vis(o, rng("drain", "pale", "nerves"), recursive=False)
for o in SNERV: vis(o, rng("nerves"), recursive=False)
# sahnadagi kapalaklar (yakuniy kadr): qorni atrofida
for k in range(5):
    b = butterfly("567ff6ab" if k % 2 else "6355fedd", f"bf_out{k}", 1.8, bellyT, seed=50 + k)
    fly(b, S["final"][0] - 5, END + 5, (0.0, 0.05, 0.12), (0.22, 0.25, 0.14), seed=60 + k, step=8)
    vis(b, [S["final"]])

# ======================================================================
# 5) KAMERALAR
# ======================================================================
H0, H1 = S["hook"]; FP = FACE["hook"]
c = abs_cam("hook", [(H0, FP + V(0.6, -0.6, -1.25)), (H1, FP + V(0.36, -0.5, -1.05))],
            [(H0, FP + V(0, 0, -0.3)), (H1, FP + V(0, 0, -0.18))], 16, 2.8)
lens_keys(c, [(H0, 15), (H1, 18)])
B0, B1 = S["belly"]; FB = FACE["belly"]; BB = BELLY["belly"]
c = abs_cam("belly", [(B0, FB + V(0.28, -0.66, 0.02)), (B0 + 20, FB + V(0.24, -0.58, 0.0)), (B0 + 36, BB + V(0.85, -0.42, 0.3)), (B1, BB + V(0.78, -0.4, 0.26))],
            [(B0, FB), (B0 + 20, FB + V(0, 0, -0.02)), (B0 + 36, BB + V(0, 0, 0.12)), (B1, BB + V(0, 0, 0.12))], 45, 2.0)
c = abs_cam("bfly", [(BF0, SC_ + V(0.18, -0.85, 0.18)), (BF0 + 6, SC_ + V(0.07, -0.38, 0.06)), (BF1, SC_ + V(-0.12, -0.34, 0.02))],
            [(BF0, SC_), (BF1, SC_ + V(0, 0, 0.01))], 30, 9.0)
lens_keys(c, [(BF0, 24), (BF0 + 6, 32), (BF1, 34)]); shake(c, F_BURISH, F_BURISH + 12, 0.012, seed=3)
FE0, FE1 = S["feel"]; BFe = BELLY["feel"]
c = abs_cam("feel", [(FE0, BFe + V(0.62, -0.55, -0.7)), (FE1, BFe + V(0.5, -0.5, -0.62))], [(FE0, BFe + V(0, 0, 0.22)), (FE1, BFe + V(0, 0, 0.24))], 17, 2.8)
shake(c, FE0, FE1, 0.012, seed=8, decay=False)
FBr = FACE["brain"]; BBr = BELLY["brain"]
c = abs_cam("brain", [(BR0, BBr + V(0.55, -1.25, 0.1)), (BR0 + 30, FBr + V(0.45, -0.95, -0.1)), (BR1, FBr + V(0.2, -0.48, 0.03))],
            [(BR0, BBr + V(0, 0, 0.15)), (BR0 + 30, FBr + V(0, 0, -0.05)), (BR1, FBr + V(0, 0.08, 0.0))], 26, 4.0)
lens_keys(c, [(BR0, 24), (BR1, 34)]); shake(c, F_XAVF, F_XAVF + 10, 0.01, seed=5)
HA0, HA1 = S["hall"]
c = abs_cam("hall", [(HA0, V(0.0, -0.42, 1.6)), (HA1, V(0.0, -0.72, 1.52))], [(HA0, V(0, -10, 0.4)), (HA1, V(0, -10, 0.2))], 24, 2.0)
c.data.dof.focus_object = None; c.data.dof.focus_distance = 9.0
shake(c, HA0, HA1, 0.004, seed=11, decay=False)
AM0, AM1 = S["amyg"]
amygT = empty("amygT", (0, 0.085, 0.02), headE)
c = rel_cam("amyg", amygT, 28, 4.0, [(AM0, V(0.85, -0.45, 0.16)), (F_TAHDID - 1, V(0.62, -0.36, 0.12)), (F_TAHDID + 2, V(0.36, -0.2, 0.07)), (AM1, V(0.33, -0.17, 0.06))])
lens_keys(c, [(AM0, 26), (F_TAHDID - 1, 30), (F_TAHDID + 2, 40), (AM1, 42)]); shake(c, F_TAHDID, F_TAHDID + 12, 0.01, seed=7)
CENF = XRP + V(0, 0, 1.0)
c = abs_cam("fight", [], [(FI0, CENF + V(0, 0, 0.25)), (FI1, CENF + V(0, 0, 0.3))], 18, 5.6)
orbit(c, FI0, FI1, CENF, 1.55, 1.2, -35, 30, -0.7, -0.55)
shake(c, F_YOQADI, F_YOQADI + 12, 0.02, seed=9)
c = abs_cam("drain", [], [(DR0, SC_ + V(0, 0, 0.02)), (DR1, SC_ + V(0, 0, 0.03))], 32, 5.6)
orbit(c, DR0, DR1, SC_, 0.62, 0.48, 25, -20, 0.08, 0.03)
c = abs_cam("limbs", [(LI0, XRP + V(0.65, -1.9, 1.5)), (LI1, XRP + V(0.55, -1.7, 0.55))], [(LI0, XRP + V(0, 0, 1.25)), (LI1, XRP + V(0, 0, 0.6))], 22, 5.6)
c = abs_cam("digest", [(DI0, SC_ + V(0.06, -0.62, 0.12)), (DI1, SC_ + V(0.02, -0.3, 0.04))], [(DI0, SC_), (DI1, SC_)], 34, 8.0)
c = rel_cam("run", hipsE, 18, 4.0, [(RU0, V(0.95, -1.3, -0.65)), (RU1, V(0.6, -1.0, -0.7))])
c = abs_cam("pale", [(PA0, SC_ + V(-0.36, -0.5, 0.12)), (PA1, SC_ + V(-0.2, -0.32, 0.05))], [(PA0, SC_), (PA1, SC_)], 34, 5.6)
_h = front(SC_.x + 0.02, SC_.z + 0.01); SP = _h[0] if _h[0] is not None else SC_ + V(0, -0.07, 0); SN = _h[1] if _h[0] is not None else V(0, -1, 0)
c = abs_cam("nerves", [(NE0, SP + SN * 0.24 + V(0.06, 0, 0.05)), (NE1, SP + SN * 0.16 + V(0.03, 0, 0.03))], [(NE0, SP), (NE1, SP)], 40, 8.0)
shake(c, F_BEZOVTA, NE1, 0.004, seed=14, decay=False)
FN0, FN1 = S["final"]; BFn = wpos(bellyT, FN0); FFn = wpos(faceT, FN0)
c = abs_cam("final", [(FN0, BFn + V(0.55, -0.75, 0.15)), (F_OPEN + 2, BFn + V(0.75, -1.4, 0.0)), (FN1, V(0.6, -4.0, 0.45))],
            [(FN0, BFn + V(0, 0, 0.1)), (F_OPEN + 2, BFn + V(0, 0, 0.3)), (FN1, V(0, -1.6, 1.25))], 26, 2.8)
lens_keys(c, [(FN0, 32), (F_OPEN + 2, 26), (FN1, 18)])
for n, cam in CAMS.items():
    for fc in fcurves(cam):
        for k in fc.keyframe_points:
            if k.interpolation == "BEZIER" and n not in ("final",): k.interpolation = "LINEAR"
    for fc in fcurves(cam.data):
        for k in fc.keyframe_points: k.interpolation = "LINEAR"
for f, n in SHOTS:
    sc.timeline_markers.new(n, frame=f).camera = CAMS[n]
sc.camera = CAMS["hook"]

# ======================================================================
# 6) YORUG'LIK VA FON
# ======================================================================
w = bpy.data.worlds.new("world"); sc.world = w; w.use_nodes = True
N = w.node_tree.nodes; L = w.node_tree.links
out = N["World Output"]; N.remove(N["Background"])
env = N.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(PH + "kloofendal_48d_partly_cloudy_puresky.hdr")
bg_env = N.new("ShaderNodeBackground"); L.new(env.outputs[0], bg_env.inputs[0])
bg_col = N.new("ShaderNodeBackground")
lp = N.new("ShaderNodeLightPath")
mxw = N.new("ShaderNodeMixShader"); L.new(lp.outputs["Is Camera Ray"], mxw.inputs[0])
L.new(bg_env.outputs[0], mxw.inputs[1]); L.new(bg_col.outputs[0], mxw.inputs[2]); L.new(mxw.outputs[0], out.inputs["Surface"])
WORLD = {"stage": (0.0, (0.003, 0.002, 0.003), 1.0), "xr": (0.02, (0.004, 0.012, 0.035), 1.0), "run": (0.02, (0.004, 0.01, 0.03), 1.0),
         "sto": (0.05, (0.03, 0.004, 0.012), 1.0)}
def world_of(n):
    return "stage" if n in STAGEN else "xr" if n in XRN else "run" if n in RUNN else "sto"
for f, n in SHOTS:
    es, col, cs = WORLD[world_of(n)]
    bg_env.inputs[1].default_value = es; bg_env.inputs[1].keyframe_insert("default_value", frame=f)
    bg_col.inputs[0].default_value = (*col, 1); bg_col.inputs[0].keyframe_insert("default_value", frame=f)
    bg_col.inputs[1].default_value = cs; bg_col.inputs[1].keyframe_insert("default_value", frame=f)
interp(w.node_tree, "CONSTANT")
def spot(name, loc, tgt, energy_keys, size=25, blend=0.35, col=(1.0, 0.92, 0.8)):
    l = bpy.data.objects.new(name, bpy.data.lights.new(name, "SPOT")); sc.collection.objects.link(l)
    l.data.spot_size = R(size); l.data.spot_blend = blend; l.data.color = col; l.data.shadow_soft_size = 0.15; l.location = loc
    l.visible_camera = False
    t = l.constraints.new("TRACK_TO"); t.target = empty(name + "_t", tgt); t.track_axis = "TRACK_NEGATIVE_Z"; t.up_axis = "UP_Y"
    for f, e in energy_keys: l.data.energy = e; l.data.keyframe_insert("energy", frame=f)
    interp(l.data, "CONSTANT")
    return l
FT = empty("faceKeyT"); cl_ = FT.constraints.new("COPY_LOCATION"); cl_.target = faceT
BT = empty("bellyKeyT"); cl_ = BT.constraints.new("COPY_LOCATION"); cl_.target = bellyT
# sahna: parda tirqishidan projektor, zal projektorlari, sahna orti chiroqlari
spot("spot_gap", (0.0, -12.0, 6.8), (0.0, 0.0, 1.3), lights_for(STAGE, 30000.0), size=14, blend=0.4)
for i, (s_, t_) in enumerate(SPOTS[:2]):
    spot(f"spot_side{i}", s_, t_, lights_for(STAGE, 16000.0), size=18, blend=0.3)
area("bs_top", (-1.0, 2.6, 4.2), 3.0, (1.0, 0.72, 0.45), lights_for(STAGE, 220.0), target=empty("bsT", (0, 1.5, 0)))
area("bs_blue", (5.0, 0.8, 2.6), 1.2, (0.45, 0.6, 1.0), lights_for(STAGE, 90.0), target=BT)
area("bs_rim", (-0.6, 1.7, 2.5), 0.8, (1.0, 0.78, 0.55), lights_for(MEGR, 90.0), target=FT)
area("face_fill", (0.9, -0.5, 1.6), 0.6, (1.0, 0.85, 0.75), lights_for(rng("belly", "feel", "hook"), 22.0), target=FT)
for i, x in enumerate((-4.5, -2.0, 1.5, 4.5)):
    point(f"bulbL{i}", (x, 3.6, 2.82), 0.05, (1.0, 0.7, 0.4), lights_for(STAGE, 25.0))
area("hall_amb", (0.0, -12.0, 7.0), 10.0, (0.35, 0.45, 0.8), lights_for(STAGE, 60.0), target=empty("hallT", (0, -12, 0)))
area("hall_spill", (0.0, -2.2, 1.2), 5.0, (1.0, 0.75, 0.55), lights_for(STAGE, 260.0), target=empty("spillT", (0, -8, 0)))
# rentgen va yugurish
HT = empty("xrT"); clh = HT.constraints.new("COPY_LOCATION"); clh.target = sp2E
area("X_key", tuple(XRP + V(1.6, -1.6, 2.4)), 1.2, (0.8, 0.9, 1.0), lights_for(XR, 60.0), target=HT)
area("X_rim", tuple(XRP + V(-1.2, 1.2, 2.2)), 1.2, (0.3, 0.55, 1.0), lights_for(XR, 60.0), target=HT)
RT = empty("runT"); clr = RT.constraints.new("COPY_LOCATION"); clr.target = hipsE
area("R_rim", tuple(RUNP + V(-1.5, -3.0, 3.0)), 3.0, (0.4, 0.6, 1.0), lights_for(RUNR, 120.0), target=RT)
# oshqozon studiyasi
STT = empty("stoT", tuple(SC_))
area("S_key", tuple(SC_ + V(0.45, -0.55, 0.5)), 0.5, (1.0, 0.93, 0.85), lights_for(STO_R, 24.0), target=STT)
area("S_fill", tuple(SC_ + V(-0.55, -0.4, -0.15)), 0.6, (1.0, 0.75, 0.7), lights_for(STO_R, 9.0), target=STT)
area("S_rim", tuple(SC_ + V(0.0, 0.6, 0.45)), 0.6, (0.6, 0.75, 1.0), lights_for(STO_R, 35.0), target=STT)
point("S_inner", tuple(SC_), 0.02, (1.0, 0.6, 0.35), lights_for(rng("bfly", "digest"), 1.2))

for o in stage_objs: vis(o, STAGE)

# ======================================================================
# 7) RENDER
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
