# Qoshiq va orbitadagi uy — Zack D. Films uslubida 28.4 s video (682 kadr, 24 fps, 9:16) + logo kartasi (montaj.sh).
# Ovoz: foydalanuvchining o'zbekcha ovozi (Whisper bilan matnga o'girilgan, STORYBOARD.md).
# Asos: zack_test/qarsak/qarsak.py (yordamchilar, kameralar) + mixchar.py; yomg'ir GN qulf.py: precip (+ "shift" bilan to'xtash).
# Assetlar: zack_test/tools/get_qoshiq.sh
# Render: OUT=/tmp/claude-0/frames/ SAMPLES=8 PCT=40 /tmp/claude-0/bvenv/bin/python -I zack_test/qoshiq/qoshiq.py --render
# Sinov:  FRAMES=20,70,120,230,300 PCT=35 OUT=/tmp/claude-0/test/ ... --render
#
# Joylar (dunyo koordinatasi):
#   HOVLI    — (0,0,0): uy (BlenderKit d72f1565) old tomoni -Y da, tom tizmasi X o'qi bo'ylab; bog' -Y tomonda.
#   OSMON    — hovli ustida: suv ustuni (tom ustidan 300 m gacha), yo'ldosh z≈130 da uriladi.
#   OSHXONA  — K = (300, 0, 0): plita, qozon, yog'och qoshiq.
#   KOINOT   — SP = (5000, 0, 0): stansiya, kosmonavt; Yer markazi SP + (0, 0, -3400), radiusi 3000 m.
import bpy, bmesh, math, sys, os, random, json
HERE = os.path.dirname(os.path.abspath(__file__))
ZT = os.path.dirname(HERE)
sys.path.insert(0, ZT)
from mathutils import Vector, Matrix, Euler
import mixchar as mc

R = math.radians
OUT = os.environ.get("OUT", "/tmp/claude-0/frames/")
PH = os.environ.get("PH_DIR", "/tmp/claude-0/assets/ph/")
BK = os.environ.get("BK_DIR", "/tmp/claude-0/assets/bk/")
EARTH = os.environ.get("EARTH_DIR", "/tmp/claude-0/assets/earth/")
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = 24
END = 682
sc.frame_start, sc.frame_end = 1, END

# ---------------- kadrlar (ovoz so'zlariga bog'langan, STORYBOARD.md) ----------------
SHOTS = [(1, "boil"), (35, "spoon"), (93, "storm"), (131, "flood"), (182, "roof"), (254, "stop"), (336, "rise"),
         (400, "sat"), (470, "sink"), (496, "space"), (535, "cast"), (573, "snag"), (630, "lift"), (657, "orbit")]
S = {}
for i, (f, n) in enumerate(SHOTS):
    S[n] = (f, (SHOTS[i + 1][0] - 1) if i + 1 < len(SHOTS) else END)
def rng(*names): return [S[n] for n in names]
KITCHEN = rng("boil", "spoon")
YARD = rng("storm", "flood", "roof", "stop", "rise", "snag", "lift")
SKY = rng("sat", "sink")
SPACE = rng("space", "cast", "orbit")
SPOON_LAND = 45          # oshxona qoshig'i ("qo'ysangiz" 1.82 s)
ROOF_LAND = 221          # ulkan qoshiq tomga ("qoshiqni" 9.18 s)
RAIN_STOP = 282          # "aynan" 11.7 s
SAT_HIT = 466            # "urilib" 19.42 s
SNAG = 605               # "ilintirib" 25.2 s
LIFT0 = 632              # uy uziladi
FLASHES = [97, 104, 160, 636]  # chaqmoq

# ---------------- yordamchilar (qarsak.py dan) ----------------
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

def mat(name, col, rough=0.5, metal=0.0, emit=0.0, alpha=1.0, coat=0.0, sss=0.0, trans=0.0, ior=1.45, emit_col=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal; b.inputs["Alpha"].default_value = alpha
    b.inputs["Coat Weight"].default_value = coat; b.inputs["Subsurface Weight"].default_value = sss
    b.inputs["Transmission Weight"].default_value = trans; b.inputs["IOR"].default_value = ior
    if sss: b.inputs["Subsurface Scale"].default_value = 0.01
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

def cyl(name, r, depth, loc, m, rot=(0, 0, 0), parent=None, verts=32, r2=None):
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=(0, 0, 0))
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r2, depth=depth, location=(0, 0, 0))
    o = bpy.context.object; o.name = name; o.data.materials.append(m)
    o.location = loc; o.rotation_euler = [R(a) for a in rot]
    for p in o.data.polygons: p.use_smooth = True
    if parent: o.parent = parent
    return o

def sphere(name, r, loc, m, parent=None, sub=3, scale=None):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r, location=(0, 0, 0))
    o = bpy.context.object; o.name = name; o.data.materials.append(m); o.location = loc
    for p in o.data.polygons: p.use_smooth = True
    if scale: o.scale = scale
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
    root = empty(os.path.basename(path).split(".")[0] + "_grp", (0, 0, 0))
    for o in new:
        if o.parent is None: o.parent = root
    root.location = loc
    root.rotation_euler.z = R(rot_z); root.scale = scale if isinstance(scale, tuple) else (scale,) * 3
    return root, new

def noisy(o, strength=0.05, scale=0.5, coords="LOCAL", obj=None, kind="CLOUDS"):
    t = bpy.data.textures.new(o.name + "_n", kind)
    if kind == "CLOUDS": t.noise_scale = scale
    else: t.noise_scale = scale
    d = o.modifiers.new("d", "DISPLACE"); d.texture = t; d.strength = strength; d.texture_coords = coords
    if obj: d.texture_coords_object = obj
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

def point(name, loc, r, col, keys, linear=False):
    l = bpy.data.objects.new(name, bpy.data.lights.new(name, "POINT")); sc.collection.objects.link(l)
    l.data.shadow_soft_size = r; l.data.color = col; l.location = loc; l.visible_camera = False
    for f, e in keys: l.data.energy = e; l.data.keyframe_insert("energy", frame=f)
    interp(l.data, "LINEAR" if linear else "CONSTANT")
    return l

def sun(name, rot, col, keys, angle=2.0, linear=False):
    l = bpy.data.objects.new(name, bpy.data.lights.new(name, "SUN")); sc.collection.objects.link(l)
    l.rotation_euler = [R(a) for a in rot]; l.data.color = col; l.data.angle = R(angle)
    for f, e in keys: l.data.energy = e; l.data.keyframe_insert("energy", frame=f)
    interp(l.data, "LINEAR" if linear else "CONSTANT")
    return l

def lights_for(ranges, energy):
    keys = [(1, 0)]
    for a, b in ranges: keys += [(a, energy), (b + 1, 0)]
    return keys

def ease(t): return t * t * (3 - 2 * t)
def V(*a): return Vector(a)
def lerp(a, b, t): return a + (b - a) * t
def eo(t, k=3.0): return 1 - (1 - max(0.0, min(1.0, t))) ** k      # ease-out
def ei(t, k=3.0): return max(0.0, min(1.0, t)) ** k                  # ease-in
def clamp01(x): return max(0.0, min(1.0, x))

def mesh_obj(name, verts, faces, m, parent=None):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); me.materials.append(m)
    if parent: o.parent = parent
    return o

def water_mat(name, absorb=0.01, col=(0.55, 0.8, 0.95), rough=0.03, scatter=0.0, volume=True):
    m = bpy.data.materials.new(name); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links; b = N["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Transmission Weight"].default_value = 1.0; b.inputs["IOR"].default_value = 1.33
    out = N["Material Output"]
    va = N.new("ShaderNodeVolumeAbsorption"); va.inputs["Color"].default_value = (0.25, 0.65, 0.85, 1); va.inputs["Density"].default_value = absorb
    if not volume: pass
    elif scatter:
        vs = N.new("ShaderNodeVolumeScatter"); vs.inputs["Color"].default_value = (0.6, 0.85, 1.0, 1); vs.inputs["Density"].default_value = scatter
        ad = N.new("ShaderNodeAddShader"); L.new(va.outputs[0], ad.inputs[0]); L.new(vs.outputs[0], ad.inputs[1]); L.new(ad.outputs[0], out.inputs["Volume"])
    else:
        L.new(va.outputs[0], out.inputs["Volume"])
    if not volume:
        b.inputs["Transmission Weight"].default_value = 0.0; b.inputs["Coat Weight"].default_value = 1.0
    # sirt to'lqinlari: animatsiyali Noise bump (W ni kalitlaymiz)
    tc = N.new("ShaderNodeTexCoord"); nz = N.new("ShaderNodeTexNoise"); nz.noise_dimensions = "4D"
    nz.inputs["Scale"].default_value = 0.6; nz.inputs["Detail"].default_value = 6
    L.new(tc.outputs["Object"], nz.inputs["Vector"])
    bm = N.new("ShaderNodeBump"); bm.inputs["Strength"].default_value = 0.25; L.new(nz.outputs["Fac"], bm.inputs["Height"])
    L.new(bm.outputs[0], b.inputs["Normal"])
    nz.inputs["W"].default_value = 0.0; nz.inputs["W"].keyframe_insert("default_value", frame=1)
    nz.inputs["W"].default_value = 40.0; nz.inputs["W"].keyframe_insert("default_value", frame=END + 1)
    interp(m.node_tree, "LINEAR")
    return m

# ======================================================================
# 1) OSHXONA (K): plita, qozon, ko'pik, bug', yog'och qoshiq
# ======================================================================
K = V(300, 0, 0)
kit = []
def K_(o): kit.append(o); return o
TOP = 0.92
K_(box("counter", (2.6, 0.75, TOP - 0.04), K + V(0, 0.05, (TOP - 0.04) / 2), mat("cab", (0.18, 0.2, 0.22), 0.45), bevel=0.01))
K_(box("ctop", (2.7, 0.8, 0.04), K + V(0, 0.05, TOP - 0.02), pbr("marble", "marble_01", 1.2), bevel=0.004))
K_(plane("kwall", (4.0, 3.0), K + V(0, 0.45, 1.5), pbr("kplaster", "painted_plaster_wall", 0.8, tint=(0.35, 0.42, 0.45)), rot=(90, 0, 0)))
tile = mat("tile", (0.2, 0.32, 0.35), 0.12, coat=0.6)
K_(box("backsplash", (2.7, 0.02, 0.55), K + V(0, 0.44, TOP + 0.27), tile))
GLASS_TOP = TOP + 0.006
K_(box("cooktop", (0.62, 0.52, 0.012), K + V(0, -0.02, TOP + 0.0), mat("ceran", (0.01, 0.01, 0.012), 0.08, coat=1.0)))
# gaz gorelka: halqa + ko'k olov (miltillaydi)
burn = mat("burner", (0.05, 0.05, 0.05), 0.4, metal=0.8)
POT = K + V(0, -0.02, GLASS_TOP + 0.012)
bpy.ops.mesh.primitive_torus_add(major_radius=0.06, minor_radius=0.008, location=tuple(POT + V(0, 0, -0.006)))
K_(bpy.context.object).data.materials.append(burn)
flame = bpy.data.materials.new("flame"); flame.use_nodes = True
fN = flame.node_tree.nodes; fL = flame.node_tree.links
em = fN.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.25, 0.45, 1.0, 1); em.inputs["Strength"].default_value = 18
tr = fN.new("ShaderNodeBsdfTransparent"); mx = fN.new("ShaderNodeMixShader")
lw = fN.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.35
fL.new(lw.outputs["Facing"], mx.inputs[0]); fL.new(em.outputs[0], mx.inputs[1]); fL.new(tr.outputs[0], mx.inputs[2])
fL.new(mx.outputs[0], fN["Material Output"].inputs["Surface"]); fN.remove(fN["Principled BSDF"])
for i in range(18):
    a = 2 * math.pi * i / 18
    c = cyl(f"fl{i}", 0.006, 0.03, POT + V(0.066 * math.cos(a), 0.066 * math.sin(a), 0.004), flame, verts=8, r2=0.0005)
    c.rotation_euler = (R(25) * -math.sin(a), R(25) * math.cos(a), 0); K_(c)
    for f in range(1, S["spoon"][1] + 2, 3):
        c.scale = (1, 1, random.uniform(0.75, 1.3)); c.keyframe_insert("scale", frame=f)
# qozon (qopqog'i olib tashlanadi)
pot_root, pot_new = import_gltf(BK + "167ce761_u.glb", tuple(POT))
_kill = [o for o in pot_new if o.type == "MESH" and o.name.startswith("Lid")]
pot_new = [o for o in pot_new if o not in _kill]
for o in _kill: bpy.data.objects.remove(o, do_unlink=True)
K_(pot_root)
RIM = POT.z + 0.114
PR = 0.085                 # ichki radius (pufakchalar devordan chiqmasin)
LEVEL = POT.z + 0.07
# ko'pik: yarim sfera (GN: o'lcham boshqaruvchi bo'sh ob'ekt masshtabidan) + sirtida minglab pufakchalar
bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=1.0, location=(0, 0, 0))
foam = bpy.context.object; foam.name = "foam"
bm = bmesh.new(); bm.from_mesh(foam.data)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < 0.1], context="VERTS"); bm.to_mesh(foam.data); bm.free()
for p in foam.data.polygons: p.use_smooth = True
foam_m = mat("foam", (0.95, 0.96, 0.95), 0.25, sss=0.3, coat=0.7)
bub_k = mat("foam_bub", (0.97, 0.98, 1.0), 0.08, sss=0.2, coat=1.0, trans=0.35)
foam.data.materials.append(foam_m); foam.location = (POT.x, POT.y, LEVEL)
fctl = empty("foam_ctl", (0, 0, 0))
fng = bpy.data.node_groups.new("foam_gn", "GeometryNodeTree")
fng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
fng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
FN = fng.nodes; FL = fng.links
fgi = FN.new("NodeGroupInput"); fgo = FN.new("NodeGroupOutput")
foi = FN.new("GeometryNodeObjectInfo"); foi.inputs["Object"].default_value = fctl
fpos = FN.new("GeometryNodeInputPosition")
fvm = FN.new("ShaderNodeVectorMath"); fvm.operation = "MULTIPLY"; FL.new(fpos.outputs[0], fvm.inputs[0]); FL.new(foi.outputs["Scale"], fvm.inputs[1])
fsp = FN.new("GeometryNodeSetPosition"); FL.new(fgi.outputs[0], fsp.inputs["Geometry"]); FL.new(fvm.outputs[0], fsp.inputs["Position"])
fsm1 = FN.new("GeometryNodeSetMaterial"); fsm1.inputs["Material"].default_value = foam_m; FL.new(fsp.outputs[0], fsm1.inputs["Geometry"])
fdp = FN.new("GeometryNodeDistributePointsOnFaces"); fdp.inputs["Density"].default_value = 70000; FL.new(fsp.outputs[0], fdp.inputs["Mesh"])
fico = FN.new("GeometryNodeMeshIcoSphere"); fico.inputs["Radius"].default_value = 1.0; fico.inputs["Subdivisions"].default_value = 2
fiop = FN.new("GeometryNodeInstanceOnPoints"); FL.new(fdp.outputs["Points"], fiop.inputs["Points"]); FL.new(fico.outputs["Mesh"], fiop.inputs["Instance"])
frs = FN.new("FunctionNodeRandomValue"); frs.data_type = "FLOAT"
_fi = [x for x in frs.inputs if x.type == "VALUE"]; _fi[0].default_value = 0.0018; _fi[1].default_value = 0.0065
FL.new([x for x in frs.outputs if x.type == "VALUE"][0], fiop.inputs["Scale"])
frl = FN.new("GeometryNodeRealizeInstances"); FL.new(fiop.outputs[0], frl.inputs[0])
fsm2 = FN.new("GeometryNodeSetMaterial"); fsm2.inputs["Material"].default_value = bub_k; FL.new(frl.outputs[0], fsm2.inputs["Geometry"])
fj = FN.new("GeometryNodeJoinGeometry"); FL.new(fsm2.outputs[0], fj.inputs[0]); FL.new(fsm1.outputs[0], fj.inputs[0])
FL.new(fj.outputs[0], fgo.inputs[0])
fmod = foam.modifiers.new("gn", "NODES"); fmod.node_group = fng; fmod.show_viewport = False
foam.data.materials.append(bub_k)
K_(foam)
def foam_h(f):
    """ko'pik balandligi (LEVEL dan, metr) va radius masshtabi; qoshiq osti = RIM + 0.002"""
    TOUCH = RIM + 0.002 - LEVEL
    if f < 35:      # boil: tez ko'tarilib, chetdan toshay deydi
        return 0.012 + 0.083 * eo((f - 1) / 33, 1.8), 1.0
    if f < SPOON_LAND:
        return 0.095 + 0.004 * math.sin(f * 0.9), 1.0
    if f < SPOON_LAND + 8:   # qoshiq tushdi: ko'pik qoshiq ostigacha cho'kadi
        return lerp(0.095, TOUCH - 0.002, eo((f - SPOON_LAND) / 8, 2.5)), 1.0
    if f < 82:
        return lerp(TOUCH - 0.002, 0.022, ease((f - SPOON_LAND - 8) / (82 - SPOON_LAND - 8))) + 0.002 * math.sin(f * 1.1), 1.0
    return 0.022 + 0.004 * math.sin(f * 0.7), 1.0
for f in range(1, S["spoon"][1] + 2):
    h, s_ = foam_h(f)
    fctl.scale = (PR * s_, PR * s_, max(0.004, h)); fctl.keyframe_insert("scale", frame=f)
# qaynayotgan suv sirti (ko'pik ostida)
wsurf = cyl("boilwater", PR, 0.004, (POT.x, POT.y, LEVEL), water_mat("potw", 0.5, volume=False), verts=48); K_(wsurf)
# bug': hajmli kub (noise, yuqoriga suriladi)
steam = box("steam", (0.36, 0.36, 0.5), POT + V(0, 0, 0.115 + 0.25), mat("tmp", (1, 1, 1)))
sm = bpy.data.materials.new("steam_m"); sm.use_nodes = True; sN = sm.node_tree.nodes; sL = sm.node_tree.links
sN.remove(sN["Principled BSDF"])
pv = sN.new("ShaderNodeVolumePrincipled"); pv.inputs["Color"].default_value = (0.95, 0.96, 1.0, 1)
stc = sN.new("ShaderNodeTexCoord"); smp = sN.new("ShaderNodeMapping"); snz = sN.new("ShaderNodeTexNoise")
snz.inputs["Scale"].default_value = 7.0; snz.inputs["Detail"].default_value = 4
sL.new(stc.outputs["Object"], smp.inputs[0]); sL.new(smp.outputs[0], snz.inputs["Vector"])
smp.inputs["Location"].default_value = (0, 0, 0); smp.inputs["Location"].keyframe_insert("default_value", frame=1)
smp.inputs["Location"].default_value = (0, 0, -0.9); smp.inputs["Location"].keyframe_insert("default_value", frame=S["spoon"][1] + 1)
# zichlik = noise chegarasi * (pastdan tepaga so'nish) * (markazdan so'nish)
grad = sN.new("ShaderNodeTexGradient"); grad.gradient_type = "SPHERICAL"
sp = sN.new("ShaderNodeSeparateXYZ"); sL.new(stc.outputs["Object"], sp.inputs[0])
mr = sN.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.45; mr.inputs["From Max"].default_value = 0.75
sL.new(snz.outputs["Fac"], mr.inputs["Value"])
mz = sN.new("ShaderNodeMapRange"); mz.inputs["From Min"].default_value = 0.25; mz.inputs["From Max"].default_value = -0.25
sL.new(sp.outputs["Z"], mz.inputs["Value"])
gw = sN.new("ShaderNodeMath"); gw.operation = "MULTIPLY"; sL.new(mr.outputs[0], gw.inputs[0]); sL.new(mz.outputs[0], gw.inputs[1])
gs = sN.new("ShaderNodeMath"); gs.operation = "MULTIPLY"; sL.new(gw.outputs[0], gs.inputs[0]); gs.inputs[1].default_value = 4.0
sL.new(gs.outputs[0], pv.inputs["Density"]); sL.new(pv.outputs[0], sN["Material Output"].inputs["Volume"])
steam.data.materials[0] = sm; K_(steam)
# yog'och qoshiq (b8d32ddb): uzun o'q +Y, dastasi +Y tomonda. Qozon ustida X o'qi bo'ylab yotadi.
ks_root, ks_new = import_gltf(BK + "b8d32ddb_u.glb", (0, 0, 0))
ks = empty("kspoon", tuple(POT + V(0, 0, 0.3)))
ks_root.parent = ks; ks_root.location = (0, -0.055, 0)       # qoshiq markazi (y 0.055) qozon markaziga
ks_root.rotation_euler = (0, 0, 0)
ks.rotation_euler = (0, 0, R(-90))
REST = POT + V(-0.03, 0, 0) + V(0, 0, 0.0) ; REST.z = RIM + 0.018
for f, z, rx, ry in ((1, RIM + 0.35, 0, -25), (SPOON_LAND - 7, RIM + 0.14, 0, -18), (SPOON_LAND, REST.z, 0, 0),
                     (SPOON_LAND + 2, REST.z + 0.008, 0, 2.5), (SPOON_LAND + 4, REST.z, 0, -1), (SPOON_LAND + 6, REST.z, 0, 0)):
    ks.location = (REST.x, REST.y, z); ks.rotation_euler = (R(rx), R(ry), R(-90))
    ks.keyframe_insert("location", frame=f); ks.keyframe_insert("rotation_euler", frame=f)
K_(ks)

# ======================================================================
# 2) HOVLI: yer (uy ostida "chuqur"), bog', daraxtlar, uy, ulkan qoshiq
# ======================================================================
yard = []
def Y_(o): yard.append(o); return o
HOUSE = empty("HOUSE", (0, 0, 0))                 # uy va unga bog'liq hamma narsa (ko'tarilganda birga)
grass = pbr("grass", "aerial_grass_rock", 0.18, tint=(0.55, 0.85, 0.45))
mud = pbr("mud", "brown_mud_leaves_01", 0.35)
HX0, HX1, HY0, HY1 = -11.5, 12.5, -10.5, 10.5      # uy poydevori (tuproq bo'lagi) chegarasi
BIGL = 400
for nm, x0, x1, y0, y1 in (("gW", -BIGL, HX0, -BIGL, BIGL), ("gE", HX1, BIGL, -BIGL, BIGL),
                           ("gS", HX0, HX1, -BIGL, HY0), ("gN", HX0, HX1, HY1, BIGL)):
    Y_(plane(nm, (x1 - x0, y1 - y0), ((x0 + x1) / 2, (y0 + y1) / 2, 0), grass))
# chuqur (uy uzilgandan keyin ko'rinadi)
pit = box("pit", (HX1 - HX0, HY1 - HY0, 0.2), ((HX0 + HX1) / 2, (HY0 + HY1) / 2, -2.6), mud); Y_(pit)
for nm, sz, lc in (("pW", (0.2, HY1 - HY0, 2.6), (HX0, 0, -1.3)), ("pE", (0.2, HY1 - HY0, 2.6), (HX1, 0, -1.3)),
                   ("pS", (HX1 - HX0, 0.2, 2.6), ((HX0 + HX1) / 2, HY0, -1.3)), ("pN", (HX1 - HX0, 0.2, 2.6), ((HX0 + HX1) / 2, HY1, -1.3))):
    Y_(box(nm, sz, lc, mud))
# uy bilan birga ko'tariladigan tuproq bo'lagi (pasti notekis)
bpy.ops.mesh.primitive_cube_add(location=(0, 0, 0)); chunk = bpy.context.object; chunk.name = "chunk"
chunk.scale = ((HX1 - HX0 - 0.1) / 2, (HY1 - HY0 - 0.1) / 2, 1.25); bpy.ops.object.transform_apply(scale=True)
bmc = bmesh.new(); bmc.from_mesh(chunk.data)
bmesh.ops.subdivide_edges(bmc, edges=bmc.edges[:], cuts=12, use_grid_fill=True)
for v in bmc.verts:
    if v.co.z < 1.2: v.co.z -= random.uniform(0.0, 1.4) * (1.25 - v.co.z) / 2.5; v.co.x *= random.uniform(0.94, 1.0); v.co.y *= random.uniform(0.94, 1.0)
bmc.to_mesh(chunk.data); bmc.free()
chunk.location = ((HX0 + HX1) / 2, (HY0 + HY1) / 2, -1.25 - 0.005); chunk.data.materials.append(mud); chunk.parent = HOUSE
ctop = plane("chunk_top", (HX1 - HX0 - 0.1, HY1 - HY0 - 0.1), ((HX0 + HX1) / 2, (HY0 + HY1) / 2, 0.0), grass, parent=HOUSE)
# uy
house_root, house_new = import_gltf(BK + "d72f1565_u.glb", (0, 0, 0))
_kill = [o for o in house_new if o.type == "MESH" and (o.name.startswith("Plane.024") or (len(o.data.vertices) > 60000 and "roof" not in o.name))]
house_new = [o for o in house_new if o not in _kill]
for o in _kill: bpy.data.objects.remove(o, do_unlink=True)
house_root.parent = HOUSE
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
def roof_z(x, y):
    hit = sc.ray_cast(dg, V(x, y, 60), V(0, 0, -1))
    return hit[1].z if hit[0] else 0.0
RIDGE = sorted(roof_z(x, 0.0) for x in (-2, 0, 2, 4, 6))[2]
print("RIDGE", RIDGE, [round(roof_z(x, 0), 2) for x in (-8, -4, 0, 4, 8, 10)], "porch", roof_z(1.3, -7.0), roof_z(1.3, -5.5))
PORCH_Z = roof_z(1.3, -7.5)
# qo'shni uylar: mesh'ni ulashgan nusxalar (Cycles instancing), ko'cha (asfalt) va ko'p daraxt
NB = []
for i, (x, y, rz) in enumerate(((-40, 0, 0), (42, 2, 0), (-82, -2, 0), (84, 0, 0), (-38, -70, 180), (40, -72, 180), (0, -71, 180), (-80, -70, 180))):
    e = empty(f"nb{i}", (x, y, 0)); e.rotation_euler.z = R(rz); NB.append(e)
    mp = {}
    for o in house_new:
        c = o.copy(); sc.collection.objects.link(c); mp[o] = c
    for o, c in mp.items():
        c.parent = mp.get(o.parent, e)
        if c.parent is e: c.matrix_parent_inverse = Matrix.Identity(4)
    Y_(e)
asph = pbr("asphalt", "asphalt_02", 0.25)
Y_(plane("road", (400, 9.0), (0, -36, 0.02), asph))
Y_(plane("sidewalk", (400, 2.5), (0, -30.5, 0.04), pbr("walk", "concrete_pavement", 0.5)))
Y_(plane("drive", (2.2, 6), (1.3, -28.5, 0.03), pbr("pave2", "concrete_pavement", 0.6)))
# ulkan yog'och qoshiq (x60 = 16.7 m), tizma bo'ylab, dastasi +X tomonda
GS = 60.0
gs_root, gs_new = import_gltf(BK + "b8d32ddb_u.glb", (0, 0, 0))
GSP = empty("giant_spoon", (0, 0, 0), HOUSE)
gs_root.parent = GSP; gs_root.location = (0, 0, 0); gs_root.scale = (GS,) * 3
GSP.rotation_euler = (0, 0, R(-90))
SP_REST = V(-1.5, 0.0, RIDGE + 0.016 * GS * 0.7)
HANDLE_L = V(-1.5 + 0.17 * GS, 0.0, SP_REST.z + 0.2)          # dasta uchiga yaqin (HOUSE fazosida)
for f, z, ry in ((S["roof"][0], SP_REST.z + 70, 6), (ROOF_LAND - 10, SP_REST.z + 14, 2), (ROOF_LAND, SP_REST.z, 0),
                 (ROOF_LAND + 2, SP_REST.z + 0.25, -0.6), (ROOF_LAND + 5, SP_REST.z, 0.2), (ROOF_LAND + 8, SP_REST.z, 0)):
    GSP.location = (SP_REST.x, SP_REST.y, z); GSP.rotation_euler = (0, R(ry), R(-90))
    GSP.keyframe_insert("location", frame=f); GSP.keyframe_insert("rotation_euler", frame=f)
for fc in fcurves(GSP):
    for k in fc.keyframe_points:
        if k.co.x < ROOF_LAND: k.interpolation = "QUAD"; k.easing = "EASE_IN"
# qoshiq tagidagi yelim tomchilari (sariq, osilib turadi)
glue = mat("glue", (1.0, 0.85, 0.35), 0.15, sss=0.4, coat=1.0, trans=0.3)
for i in range(9):
    g = sphere(f"glue{i}", 0.25, (random.uniform(-0.6, 0.6), random.uniform(-2.0, 9.0), -1.0), glue, parent=GSP, sub=2,
               scale=(1, 1, random.uniform(1.5, 3.0)))
# bog': to'shamalar, butalar, gullar, panjara, daraxtlar
leaf = pbr("leafm", "aerial_grass_rock", 2.5, tint=(0.35, 0.75, 0.3))
for i in range(26):
    x = random.uniform(-14, 15); y = random.uniform(-24, -12.5)
    if abs(x - 1.3) < 4.5: continue
    b = sphere(f"bush{i}", random.uniform(0.5, 1.0), (x, y, 0.2), leaf, sub=3); noisy(b, 0.35, 0.4); Y_(b)
for i in range(3):
    Y_(box(f"bed{i}", (5.5, 1.4, 0.18), (-9 + i * 9.5 if i != 1 else 7.5, -12.0, 0.06), mud))
flower_cols = [(0.9, 0.1, 0.12), (1.0, 0.75, 0.1), (0.8, 0.3, 0.9), (1.0, 1.0, 1.0)]
for i in range(70):
    x = random.uniform(-12, 11); y = random.uniform(-12.6, -11.4)
    if abs(x - 1.3) < 2.2: continue
    st = cyl(f"stem{i}", 0.01, 0.4, (x, y, 0.32), leaf, verts=6); Y_(st)
    Y_(sphere(f"fl{i}", 0.07, (x, y, 0.53), mat(f"flc{i}", random.choice(flower_cols), 0.5, sss=0.2), sub=1))
wood_m = pbr("fence", "wood_table_001", 1.0, tint=(1.0, 1.0, 1.0))
for i in range(36):
    x = -17 + i * 1.0
    if abs(x - 1.3) < 1.6: continue
    Y_(box(f"post{i}", (0.1, 0.06, 1.0), (x, -26, 0.5), mat("white", (0.9, 0.9, 0.88), 0.5)))
Y_(box("rail1", (36, 0.05, 0.08), (0.5, -26.04, 0.75), mat("white2", (0.9, 0.9, 0.88), 0.5)))
Y_(box("rail2", (36, 0.05, 0.08), (0.5, -26.04, 0.35), mat("white3", (0.9, 0.9, 0.88), 0.5)))
bark = mat("bark", (0.18, 0.12, 0.08), 0.8)
TREES = [(-22, -8, 9), (-20, 14, 11), (24, -6, 10), (22, 16, 8), (-30, -26, 12), (32, -26, 9), (-8, 26, 10), (10, 28, 12)]
_tr = random.Random(11)
while len(TREES) < 40:
    x, y = _tr.uniform(-110, 110), _tr.uniform(-100, 60)
    if abs(y + 36) < 9 or (abs(x) < 16 and abs(y) < 28) or any(abs(x - nx) < 14 and abs(y - ny) < 12 for nx, ny in ((-40, 0), (42, 2), (-82, -2), (84, 0), (-38, -70), (40, -72), (0, -71), (-80, -70))): continue
    TREES.append((x, y, _tr.uniform(7, 13)))
for i, (x, y, h) in enumerate(TREES):
    Y_(cyl(f"trunk{i}", 0.35, h * 0.55, (x, y, h * 0.27), bark, verts=10))
    c = sphere(f"crown{i}", h * 0.32, (x, y, h * 0.72), leaf, sub=3, scale=(1, 1, 1.15)); noisy(c, h * 0.12, 0.35); Y_(c)
# yo'lak (eshikka)
Y_(plane("path", (2.2, 16), (1.3, -18, 0.012), pbr("pave", "concrete_pavement", 0.6)))

# --- suv bosishi: hovli suvi (sathi ko'tariladi) ---
flood_m = water_mat("flood", 0.6, col=(0.12, 0.11, 0.08), rough=0.04, volume=False)
flood = plane("flood", (800, 800), (0, 0, -0.1), flood_m); Y_(flood)
for f, z in ((1, -0.1), (S["flood"][0], 0.02), (S["flood"][1], 0.32), (S["stop"][1], 0.36)):
    flood.location.z = z; flood.keyframe_insert("location", index=2, frame=f)
interp(flood, "LINEAR")

# --- yomg'ir (GN): tomchilar tushadi; "shift" bilan: to'xtash kadridan keyin uy ustidagi tomchilar FLOOR da qoladi/yo'qoladi ---
def precip(name, region, count, speed, shape, m, t0, dur, seed=1, floor=None, ts=0.0, foot=None):
    (x0, x1), (y0, y1), (z0, z1) = region
    Hc = (z1 - z0) + speed * dur
    ng = bpy.data.node_groups.new(name, "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N = ng.nodes; L = ng.links
    go = N.new("NodeGroupOutput"); N.new("NodeGroupInput")
    pts = N.new("GeometryNodePoints"); pts.inputs["Count"].default_value = count
    idx = N.new("GeometryNodeInputIndex")
    rv = N.new("FunctionNodeRandomValue"); rv.data_type = "FLOAT_VECTOR"
    vin = [s for s in rv.inputs if s.type == "VECTOR"]
    vin[0].default_value = (x0, y0, 0.0); vin[1].default_value = (x1, y1, 1.0)
    L.new(idx.outputs[0], rv.inputs["ID"]); rv.inputs["Seed"].default_value = seed
    vout = [s for s in rv.outputs if s.type == "VECTOR"][0]
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(vout, sep.inputs[0])
    tm = N.new("GeometryNodeInputSceneTime")
    def M_(op, a, b=None):
        n = N.new("ShaderNodeMath"); n.operation = op
        for i, x in enumerate((a, b)):
            if x is None: continue
            if isinstance(x, (int, float)): n.inputs[i].default_value = x
            else: L.new(x, n.inputs[i])
        return n.outputs[0]
    t = M_("SUBTRACT", tm.outputs["Seconds"], t0)
    zstart = M_("ADD", z0, M_("MULTIPLY", sep.outputs["Z"], Hc))
    z = M_("SUBTRACT", zstart, M_("MULTIPLY", t, speed))
    x = sep.outputs["X"]; y = sep.outputs["Y"]
    gone = None
    if floor is not None:
        z_ts = M_("SUBTRACT", zstart, (ts - t0) * speed)                 # to'xtash paytidagi balandlik
        above = M_("GREATER_THAN", z_ts, floor)
        (fx0, fx1), (fy0, fy1) = foot
        inx = M_("MULTIPLY", M_("GREATER_THAN", x, fx0), M_("LESS_THAN", x, fx1))
        iny = M_("MULTIPLY", M_("GREATER_THAN", y, fy0), M_("LESS_THAN", y, fy1))
        mask = M_("MULTIPLY", above, M_("MULTIPLY", inx, iny))
        gone = M_("MULTIPLY", mask, M_("LESS_THAN", z, floor + 0.05))   # shiftga yetgan tomchi -> yo'qoladi
        z = M_("ADD", z, M_("MULTIPLY", mask, M_("SUBTRACT", M_("MAXIMUM", z, floor), z)))
    cb = N.new("ShaderNodeCombineXYZ"); L.new(x, cb.inputs[0]); L.new(y, cb.inputs[1]); L.new(z, cb.inputs[2])
    L.new(cb.outputs[0], pts.inputs["Position"])
    sh = N.new("GeometryNodeMeshCylinder"); sh.inputs["Vertices"].default_value = 5
    sh.inputs["Radius"].default_value = shape[0]; sh.inputs["Depth"].default_value = shape[1]
    ins = N.new("GeometryNodeInstanceOnPoints"); L.new(pts.outputs[0], ins.inputs["Points"]); L.new(sh.outputs["Mesh"], ins.inputs["Instance"])
    rs = N.new("FunctionNodeRandomValue"); rs.data_type = "FLOAT"
    fin = [s for s in rs.inputs if s.type == "VALUE"]; fin[0].default_value = 0.5; fin[1].default_value = 1.3
    L.new(idx.outputs[0], rs.inputs["ID"])
    scl = [s for s in rs.outputs if s.type == "VALUE"][0]
    if gone is not None: scl = M_("MULTIPLY", scl, M_("SUBTRACT", 1.0, gone))
    L.new(scl, ins.inputs["Scale"])
    re = N.new("GeometryNodeRealizeInstances"); L.new(ins.outputs[0], re.inputs[0])
    smn = N.new("GeometryNodeSetMaterial"); smn.inputs["Material"].default_value = m; L.new(re.outputs[0], smn.inputs["Geometry"])
    L.new(smn.outputs[0], go.inputs[0])
    me = bpy.data.meshes.new(name); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    mod = o.modifiers.new("gn", "NODES"); mod.node_group = ng; mod.show_viewport = False
    return o
rain_m = mat("rain", (0.9, 0.95, 1.0), 0.05, trans=0.8, emit=0.35, emit_col=(0.75, 0.85, 1.0))
CEIL = SP_REST.z + 1.6                     # suv "shifti" (qoshiq ustida)
FOOT = ((HX0 - 2, HX1 + 2), (HY0 - 1, HY1 + 1))
a0, _ = S["storm"]; _, b0 = S["roof"]
rain1 = precip("rain1", ((-45, 45), (-60, 30), (0.0, 45)), 90000, 11.0, (0.0045, 0.55), rain_m, (a0 - 1) / 24, (b0 - a0 + 2) / 24, seed=3)
vis(rain1, rng("storm", "flood", "roof"))
a1, _ = S["stop"]; _, b1 = S["snag"]
rain2 = precip("rain2", ((-45, 45), (-55, 30), (0.0, 40)), 80000, 11.0, (0.0045, 0.55), rain_m, (a1 - 1) / 24, (b1 - a1 + 2) / 24,
               seed=4, floor=CEIL, ts=(RAIN_STOP - 1) / 24, foot=FOOT)
vis(rain2, rng("stop", "snag"))
a2, b2 = S["lift"]
rain3 = precip("rain3", ((-45, 45), (-60, 30), (-5.0, 70)), 90000, 11.0, (0.0045, 0.55), rain_m, (a2 - 1) / 24, (b2 - a2 + 2) / 24, seed=5)
vis(rain3, rng("lift"))

# --- suv ustuni (uy ustida, tubi CEIL da; balandligi scale z bilan) ---
WX0, WX1, WY0, WY1 = HX0 - 2, HX1 + 2, HY0 - 1, HY1 + 1
bpy.ops.mesh.primitive_cube_add(location=(0, 0, 0)); WAT = bpy.context.object; WAT.name = "water_column"
WAT.scale = ((WX1 - WX0) / 2, (WY1 - WY0) / 2, 1.0); bpy.ops.object.transform_apply(scale=True)
bmw = bmesh.new(); bmw.from_mesh(WAT.data)
bmesh.ops.subdivide_edges(bmw, edges=[e for e in bmw.edges if abs(e.verts[0].co.z - e.verts[1].co.z) > 1.0], cuts=95)
bmw.to_mesh(WAT.data); bmw.free()
WS = [(v.co.z + 1.0) / 2.0 for v in WAT.data.vertices]          # 0 (tub) .. 1 (tepa)
for i, v in enumerate(WAT.data.vertices): v.co.z = WS[i] * 0.02          # pivot pastda; asosiy balandlik 2 sm
WAT.shape_key_add(name="Basis", from_mix=False)
kb = WAT.shape_key_add(name="tall", from_mix=False); kb.value = 0.0
HMAX = 300.0
for i, v in enumerate(WAT.data.vertices): kb.data[i].co.z = WS[i] * (0.02 + HMAX)
ss = WAT.modifiers.new("ss", "SUBSURF"); ss.levels = ss.render_levels = 4; ss.subdivision_type = "SIMPLE"; ss.show_viewport = False
wdrift = empty("wat_drift", (0, 0, 0))
key(wdrift, 1, loc=(0, 0, 0)); key(wdrift, END + 1, loc=(3, 2, -14)); interp(wdrift, "LINEAR")
noisy(WAT, 1.0, 4.0, coords="OBJECT", obj=wdrift)
wd = WAT.modifiers["d"]
for f, st in ((1, 0.0), (RAIN_STOP, 0.0), (S["stop"][1], 0.6), (S["rise"][0] + 20, 2.2)):
    wd.strength = st; wd.keyframe_insert("strength", frame=f)
for p in WAT.data.polygons: p.use_smooth = True
WAT.data.materials.append(water_mat("column", 0.012, scatter=0.0015))
WAT.location = ((WX0 + WX1) / 2, (WY0 + WY1) / 2, CEIL)
WAT.visible_shadow = False                       # ostidagi uy/qoshiq qop-qora soyada qolmasin
def wkey(f, h): kb.value = max(0.0, (h - 0.02) / HMAX); kb.keyframe_insert("value", frame=f)
wkey(1, 0.02); wkey(RAIN_STOP, 0.02); wkey(S["stop"][1], 3.2)
for i in range(0, 9):
    f = S["rise"][0] + int((S["rise"][1] - S["rise"][0]) * i / 8); wkey(f, 3.2 + 296.8 * ei(i / 8, 1.6))
wkey(S["sat"][0], 300.0)
interp(WAT.data.shape_keys, "LINEAR")
vis(WAT, rng("stop", "rise", "sat", "sink", "snag"))

# --- tomchi sachrashlari (ballistik), qoshiq zarbi va yo'ldosh zarbi uchun ---
drop_m = mat("drop", (0.85, 0.92, 1.0), 0.05, trans=0.8, emit=0.6, emit_col=(0.8, 0.9, 1.0))
def splash(name, center, f0, n, v0, up, spread, size, dur=22, g=9.8, normal=V(0, 0, 1), ranges=None):
    objs = []
    rnd = random.Random(hash(name) & 0xffff)
    for i in range(n):
        a = rnd.uniform(0, 2 * math.pi)
        d = V(math.cos(a), math.sin(a), 0) * rnd.uniform(0.3, 1.0) * spread
        vel = d * v0 + normal * up * rnd.uniform(0.5, 1.2) + V(rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)) * v0 * 0.15
        o = sphere(f"{name}{i}", size * rnd.uniform(0.5, 1.4), tuple(center), drop_m, sub=1)
        o.scale = (1, 1, 1)
        for k in range(0, dur + 1, 2):
            t = k / 24.0
            p = center + vel * t + V(0, 0, -0.5 * g * t * t)
            o.location = p; o.keyframe_insert("location", frame=f0 + k)
            s = 1.0 if k < dur - 6 else max(0.01, (dur - k) / 6)
            sv = vel + V(0, 0, -g * t)
            o.scale = (s, s, s * (1 + min(3.0, sv.length * 0.08))); o.keyframe_insert("scale", frame=f0 + k)
        o.scale = (0.01,) * 3; o.keyframe_insert("scale", frame=f0 - 1)
        objs.append(o)
        if ranges: vis(o, ranges)
    return objs

splash("roofsplash", V(3.0, 0, RIDGE + 0.6), ROOF_LAND, 60, 7.0, 6.0, 1.0, 0.12, dur=20, ranges=rng("roof"))
# ======================================================================
# 3) YO'LDOSH (eed181f3) — suv ustuniga uriladi, cho'kadi
# ======================================================================
sat_root, sat_new = import_gltf(BK + "eed181f3_u.glb", (0, 0, 0))
SAT = empty("SAT", (0, 0, 0)); sat_root.parent = SAT; sat_root.location = (0, 0, -3.95); sat_root.scale = (0.9,) * 3
SAT_Z = 130.0
HITX = WX0 + 0.5
S0, S1 = S["sat"]
for f in range(S0, S1 + 1):
    if f <= SAT_HIT:
        u = (f - SAT_HIT) / 24.0
        x = HITX + 46.0 * u; z = SAT_Z - 2.0 * u
        rot = (70 + 8 * u, 15 * u, 90 + 20 * u)
    else:
        u = (f - SAT_HIT) / 24.0
        x = HITX + 46.0 * 0.35 * (1 - math.exp(-u / 0.35)); z = SAT_Z - 1.5 * u
        rot = (70 + 30 * u, 12 * u, 90 + 35 * u)
    key(SAT, f, loc=(x, 0.0, z), rot=rot)
K0, K1 = S["sink"]
X_IN = HITX + 46.0 * 0.35 * (1 - math.exp(-(S1 - SAT_HIT) / 24.0 / 0.35))
for f in range(K0, K1 + 1):
    u = (f - K0) / 24.0
    key(SAT, f, loc=(X_IN + 0.6 * u, 0.0, SAT_Z - 2.0 - 2.4 * u), rot=(100 + 25 * u, 10 + 8 * u, 120 + 18 * u))
vis(SAT, rng("sat", "sink"))
sp_sat = splash("satsplash", V(HITX - 0.6, 0, SAT_Z), SAT_HIT, 70, 9.0, 3.0, 1.0, 0.18, dur=24, normal=V(-1, 0, 0.3).normalized(),
                ranges=rng("sat"))
# zarb halqasi (ko'pik toj) — suv yuzasi bo'ylab tarqaladi
foam_ring_m = mat("foamring", (0.95, 0.97, 1.0), 0.3, sss=0.3, trans=0.3)
bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.12, location=(HITX - 0.15, 0, SAT_Z), rotation=(0, R(90), 0))
ring = bpy.context.object; ring.name = "satring"; ring.data.materials.append(foam_ring_m)
key(ring, SAT_HIT - 1, scale=0.01); key(ring, SAT_HIT, scale=1.0); key(ring, SAT_HIT + 12, scale=(1, 6, 6)); key(ring, S1, scale=(1, 7.5, 7.5))
vis(ring, rng("sat"))
# suv ostidagi pufakchalar (yo'ldosh ortidan ko'tariladi)
bub_m = mat("bubble", (0.9, 0.97, 1.0), 0.02, trans=1.0, ior=1.0, emit=0.15, emit_col=(0.7, 0.9, 1.0))
bubbles = []
for i in range(90):
    b = sphere(f"bub{i}", random.uniform(0.04, 0.16), (0, 0, 0), bub_m, sub=2)
    off = V(random.uniform(-2.2, 2.2), random.uniform(-2.2, 2.2), random.uniform(-3.5, 1.0))
    sp = random.uniform(0.8, 2.2); ph = random.uniform(0, 6)
    for f in range(K0, K1 + 1, 2):
        u = (f - K0) / 24.0
        base = V(X_IN + 0.6 * u, 0, SAT_Z - 2.0 - 2.4 * u)
        p = base + off + V(0.25 * math.sin(ph + u * 6), 0.25 * math.cos(ph + u * 5), sp * u + 1.0)
        b.location = p; b.keyframe_insert("location", frame=f)
    vis(b, rng("sink")); bubbles.append(b)

# ======================================================================
# 4) KOINOT (SP): Yer, yulduzlar (dunyo), stansiya, kosmonavt maydonchasi
# ======================================================================
SP = V(5000, 0, 0)
spc = []
def P_(o): spc.append(o); return o
ER = 3000.0; EC = SP + V(0, 0, -3150)
earth_m = bpy.data.materials.new("earth"); earth_m.use_nodes = True
eN = earth_m.node_tree.nodes; eL = earth_m.node_tree.links; eb = eN["Principled BSDF"]
et = eN.new("ShaderNodeTexImage"); et.image = bpy.data.images.load(EARTH + "earth_day.jpg")
etc = eN.new("ShaderNodeTexCoord"); eL.new(etc.outputs["UV"], et.inputs[0])
eL.new(et.outputs[0], eb.inputs["Base Color"]); eb.inputs["Roughness"].default_value = 0.6
eb.inputs["Emission Color"].default_value = (1, 1, 1, 1); eL.new(et.outputs[0], eb.inputs["Emission Color"]); eb.inputs["Emission Strength"].default_value = 0.08
bpy.ops.mesh.primitive_uv_sphere_add(segments=128, ring_count=64, radius=ER, location=tuple(EC))
earth = bpy.context.object; earth.name = "earth"; earth.data.materials.append(earth_m)
for p in earth.data.polygons: p.use_smooth = True
earth.rotation_euler = (R(20), R(-30), R(200)); P_(earth)
cloud_m = bpy.data.materials.new("clouds"); cloud_m.use_nodes = True
cN = cloud_m.node_tree.nodes; cL = cloud_m.node_tree.links; cb_ = cN["Principled BSDF"]
ct = cN.new("ShaderNodeTexImage"); ct.image = bpy.data.images.load(EARTH + "earth_clouds.jpg")
ct.image.colorspace_settings.name = "Non-Color"
ctc = cN.new("ShaderNodeTexCoord"); cL.new(ctc.outputs["UV"], ct.inputs[0])
cb_.inputs["Base Color"].default_value = (1, 1, 1, 1); cb_.inputs["Roughness"].default_value = 0.9
cL.new(ct.outputs[0], cb_.inputs["Alpha"])
bpy.ops.mesh.primitive_uv_sphere_add(segments=128, ring_count=64, radius=ER + 8, location=tuple(EC))
clouds = bpy.context.object; clouds.name = "clouds"; clouds.data.materials.append(cloud_m)
for p in clouds.data.polygons: p.use_smooth = True
clouds.rotation_euler = earth.rotation_euler.copy(); P_(clouds)
key(clouds, 1, rot=(20, -30, 200)); key(clouds, END + 1, rot=(20, -30, 201.5)); interp(clouds, "LINEAR")
# atmosfera: chetida ko'k nur (Layer Weight) — shaffof qobiq
atm = bpy.data.materials.new("atmos"); atm.use_nodes = True; aN = atm.node_tree.nodes; aL = atm.node_tree.links
aN.remove(aN["Principled BSDF"])
ae = aN.new("ShaderNodeEmission"); ae.inputs["Color"].default_value = (0.3, 0.6, 1.0, 1); ae.inputs["Strength"].default_value = 3.0
at = aN.new("ShaderNodeBsdfTransparent"); amx = aN.new("ShaderNodeMixShader")
alw = aN.new("ShaderNodeLayerWeight"); alw.inputs["Blend"].default_value = 0.25
apw = aN.new("ShaderNodeMath"); apw.operation = "POWER"; aL.new(alw.outputs["Facing"], apw.inputs[0]); apw.inputs[1].default_value = 3.0
aL.new(apw.outputs[0], amx.inputs[0]); aL.new(at.outputs[0], amx.inputs[1]); aL.new(ae.outputs[0], amx.inputs[2])
aL.new(amx.outputs[0], aN["Material Output"].inputs["Surface"])
bpy.ops.mesh.primitive_uv_sphere_add(segments=128, ring_count=64, radius=ER + 40, location=tuple(EC))
atmo = bpy.context.object; atmo.name = "atmo"; atmo.data.materials.append(atm)
for p in atmo.data.polygons: p.use_smooth = True
P_(atmo)
# stansiya: modul (X o'qi), truss, quyosh panellari, maydoncha (-Y tomonda)
white_foil = mat("stfoil", (0.85, 0.85, 0.82), 0.45)
nzb = white_foil.node_tree.nodes.new("ShaderNodeTexNoise"); nzb.inputs["Scale"].default_value = 3.0
bmp = white_foil.node_tree.nodes.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = 0.15
white_foil.node_tree.links.new(nzb.outputs["Fac"], bmp.inputs["Height"])
white_foil.node_tree.links.new(bmp.outputs[0], white_foil.node_tree.nodes["Principled BSDF"].inputs["Normal"])
gold_foil = mat("goldfoil", (1.0, 0.72, 0.3), 0.35, metal=1.0)
metal_m = mat("stmetal", (0.6, 0.6, 0.62), 0.3, metal=1.0)
panel = mat("panel", (0.02, 0.05, 0.2), 0.25, metal=0.6, coat=0.8)
brick = panel.node_tree.nodes.new("ShaderNodeTexBrick"); brick.inputs["Scale"].default_value = 18.0
brick.inputs["Color1"].default_value = (0.02, 0.05, 0.22, 1); brick.inputs["Color2"].default_value = (0.03, 0.08, 0.3, 1)
brick.inputs["Mortar"].default_value = (0.6, 0.6, 0.65, 1); brick.inputs["Mortar Size"].default_value = 0.015
brick.offset = 0.0
panel.node_tree.links.new(brick.outputs["Color"], panel.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
P_(cyl("module", 2.2, 12.0, SP, white_foil, rot=(0, 90, 0), verts=48))
P_(cyl("module2", 1.6, 6.0, SP + V(-9.0, 0, 0), white_foil, rot=(0, 90, 0), verts=48))
P_(cyl("node", 2.4, 2.0, SP + V(6.5, 0, 0), gold_foil, rot=(0, 90, 0), verts=48))
for i in range(-5, 6, 2):
    P_(cyl(f"ribs{i}", 2.25, 0.12, SP + V(i, 0, 0), metal_m, rot=(0, 90, 0), verts=48))
P_(box("truss", (0.5, 0.5, 36.0), SP + V(1.0, 0, 0), metal_m, rot=(90, 0, 0)))
for sy in (-1, 1):
    for k in range(2):
        P_(box(f"sp{sy}{k}", (4.5, 9.0, 0.06), SP + V(1.0 + (k - 0.5) * 4.9, sy * 13.0, 0.0), panel))
# maydoncha modul ostida (kosmonavt Yerga qarab qarmoq tashlaydi)
DZ = -6.0
P_(box("deck", (3.2, 2.4, 0.12), SP + V(0.5, -1.4, DZ), metal_m, bevel=0.02))
for i in range(5):
    P_(cyl(f"rail{i}", 0.03, 1.0, SP + V(-1.0 + i * 0.75, -2.55, DZ + 0.55), metal_m, verts=8))
P_(cyl("railtop", 0.035, 3.2, SP + V(0.5, -2.55, DZ + 1.05), metal_m, rot=(0, 90, 0), verts=8))
for sx in (-1.0, 2.0):
    P_(cyl(f"strut{sx}", 0.06, 4.0, SP + V(sx, -0.4, DZ + 2.0), metal_m, verts=10))
P_(cyl("hatch", 0.9, 0.2, SP + V(0.5, 0.0, -2.15), metal_m, verts=32))
for i, (dx, dz) in enumerate(((-3, 1.4), (3.5, -1.2), (-6, 0.5))):
    P_(cyl(f"win{i}", 0.25, 0.08, SP + V(dx, -2.2, dz), mat(f"winm{i}", (0.05, 0.08, 0.1), 0.05, emit=2.0, emit_col=(1.0, 0.85, 0.6)),
           rot=(90, 0, 0), verts=24))
DECK_Z = SP.z + DZ + 0.06

# ======================================================================
# 5) QAHRAMONLAR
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
def HP(arm, f, off, bone="Head"):
    sc.frame_set(f)
    M = arm.matrix_world @ arm.pose.bones["mixamorig:" + bone].matrix
    o = M.translation; x = M.col[0].xyz.normalized(); y = M.col[1].xyz.normalized(); z = M.col[2].xyz.normalized()
    return o + x * off[0] + y * off[1] + z * off[2]
def place(root, f, loc, rz=0.0):
    key(root, f, loc=tuple(loc), rot=(0, 0, rz))
def face(a, b):
    d = Vector(b) - Vector(a); return math.degrees(math.atan2(d.x, -d.y))
def additive(arm, name, bone, keys):
    ad = arm.animation_data; act = bpy.data.actions.new(name)
    prev = ad.action
    ad.action = act
    pb = arm.pose.bones["mixamorig:" + bone]; pb.rotation_mode = "QUATERNION"
    for f, e in keys:
        pb.rotation_quaternion = Euler([R(a) for a in e]).to_quaternion(); pb.keyframe_insert("rotation_quaternion", frame=f)
    ad.action = prev
    tr = ad.nla_tracks.new(); tr.name = name; st = tr.strips.new(name, int(keys[0][0]), act)
    if hasattr(st, "action_slot") and act.slots: st.action_slot = act.slots[0]
    st.blend_type = "COMBINE"; st.extrapolation = "NOTHING"
    return st
def recolor(mesh, col, k=0.85):
    """teksturani oq/rangli tomonga aralashtirish (skafandr)"""
    for i, m in enumerate(mesh.data.materials):
        m2 = m.copy(); m2.name = m.name + "_suit"; mesh.data.materials[i] = m2
        N = m2.node_tree.nodes; L = m2.node_tree.links; b = N.get("Principled BSDF")
        if not b: continue
        if not b.inputs["Base Color"].links: b.inputs["Base Color"].default_value = (*col, 1); continue
        src = b.inputs["Base Color"].links[0].from_socket
        mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs["Factor"].default_value = k
        L.new(src, mx.inputs[6]); mx.inputs[7].default_value = (*col, 1); L.new(mx.outputs[2], b.inputs["Base Color"])

# --- Brian (uy egasi): HOUSE ga bog'langan (uy ko'tarilganda ayvonda birga ketadi) ---
broot, brian, bms = load("Brian", "Brian.fbx")
broot.parent = HOUSE
aTer = A_("Terrified.fbx"); aRea = A_("Reacting.fbx"); aSur = A_("Surprised.fbx"); aChe = A_("Cheering.fbx")
aLook = A_("Looking_Around.fbx"); aIdle = A_("Standing_Idle.fbx")
PORCH = V(1.3, -7.2, PORCH_Z)
LAWN = V(1.3, -17.5, 0.012)
place(broot, 1, PORCH, 0)
place(broot, S["flood"][0], PORCH, -10)
place(broot, S["roof"][0], LAWN, face(LAWN, (0, 0, 0)))
place(broot, S["stop"][0], LAWN + V(-1.0, 1.5, 0), face(LAWN, (2, 0, 0)))
place(broot, S["lift"][0], PORCH, -5)
interp(broot, "CONSTANT")
strip(brian, aTer, S["storm"][0], S["flood"][1], speed=1.0)
strip(brian, aIdle, S["roof"][0], ROOF_LAND + 1, speed=1.0)
strip(brian, aChe, ROOF_LAND + 2, S["roof"][1], speed=1.0)
strip(brian, aSur, S["stop"][0], S["stop"][1], speed=0.8)
strip(brian, aLook, S["rise"][0], S["snag"][1], speed=1.0)
strip(brian, aTer, S["lift"][0], END, speed=1.2)
# "stop" kadrida boshini tepaga ko'tarib qaraydi
additive(brian, "lookup_neck", "Neck", [(S["stop"][0], (-22, 0, 0)), (S["stop"][1], (-22, 0, 0)), (S["stop"][1] + 1, (0, 0, 0))])
additive(brian, "lookup_head", "Head", [(S["stop"][0], (-28, 0, 0)), (S["stop"][1], (-28, 0, 0)), (S["stop"][1] + 1, (0, 0, 0))])
vis(broot, rng("storm", "flood", "roof", "stop", "lift", "orbit"))

# --- Kosmonavt: Swat (oq skafandr) + oltin shlem + ryukzak ---
aroot, astro, ams = load("Astro", "Swat.fbx")
for m_ in ams: recolor(m_, (0.92, 0.92, 0.9), 0.85)
aFC = A_("Fishing_Cast.fbx"); aFI = A_("Fishing_Idle.fbx")
ASTRO = V(SP.x + 0.5, SP.y - 1.5, DECK_Z)
place(aroot, 1, ASTRO, 0); interp(aroot, "CONSTANT")
# Fishing_Cast: o'ng qo'l eng tez harakat qiladigan kadr (otish) -> CAST_F ga tushsin
tmp = mc.add_strip(astro, aFC, 1, speed=1.0, blend=0, hold=True)
best, bestf = 0, 1; prev = None
for f in range(1, 200):
    p = W(astro, "RightHand", f)
    if prev is not None and (p - prev).length > best: best, bestf = (p - prev).length, f
    prev = p
astro.animation_data.nla_tracks.remove(astro.animation_data.nla_tracks[-1])
CAST_F = 550
print("CAST peak", bestf, best)
cast_start = CAST_F - bestf + 1
strip(astro, aFI, 1, cast_start - 1, speed=1.0)
cs = mc.add_strip(astro, aFC, cast_start, speed=1.0, blend=0, hold=True); cs.blend_in = cs.blend_out = 0
aroot.hide_render = False
helmet = mat("visor", (1.0, 0.75, 0.35), 0.04, metal=1.0, coat=1.0)
shell = mat("helmshell", (0.95, 0.95, 0.93), 0.35)
hE = empty("helmE", (0, 0, 0)); c_ = hE.constraints.new("CHILD_OF"); c_.target = astro; c_.subtarget = "mixamorig:Head"
c_.use_scale_x = c_.use_scale_y = c_.use_scale_z = False; c_.inverse_matrix = Matrix.Identity(4)
hs = sphere("helmet_shell", 0.2, (0, 0.09, -0.01), shell, parent=hE, sub=4)
hv = sphere("helmet_visor", 0.175, (0, 0.085, 0.045), helmet, parent=hE, sub=4, scale=(0.95, 0.85, 0.85))
bE = empty("packE", (0, 0, 0)); c2 = bE.constraints.new("CHILD_OF"); c2.target = astro; c2.subtarget = "mixamorig:Spine2"
c2.use_scale_x = c2.use_scale_y = c2.use_scale_z = False; c2.inverse_matrix = Matrix.Identity(4)
pack = box("backpack", (0.42, 0.55, 0.22), (0, 0.02, -0.2), shell, parent=bE, bevel=0.03)
# qarmoq: dasta o'ng qo'lda (RightHand fazosi); uchida bo'sh ob'ekt (ip shu yerdan)
rod_root, rod_new = import_gltf(BK + "d9a1b75a_u.glb", (0, 0, 0))
# qarmoq yo'nalishi har kadrda bilakdan hisoblanadi: mushtdan bilak chizig'i bo'ylab, biroz tepaga
rE = empty("rodE", (0, 0, 0)); rE.rotation_mode = "QUATERNION"
rod_root.parent = rE; rod_root.location = (0, 0.82, 0); rod_root.rotation_euler = (0, 0, R(180))   # modelda dasta +Y da (y≈0.82), uchi -Y
tipE = empty("rod_tip", (0, -1.29, 0.0), rod_root)
ROD_UP = float(os.environ.get("ROD_UP", "0.25"))
for f in list(range(S["space"][0], S["cast"][1] + 1)) + list(range(S["orbit"][0], S["orbit"][1] + 1)):
    hand = W(astro, "RightHand", f); fore = W(astro, "RightForeArm", f)
    d_arm = (hand - fore).normalized()
    d = (d_arm + V(0, 0, ROD_UP) + V(0, -0.9, 0)).normalized()
    rE.location = hand + d_arm * 0.06; rE.rotation_quaternion = V(0, 1, 0).rotation_difference(d)
    rE.keyframe_insert("location", frame=f); rE.keyframe_insert("rotation_quaternion", frame=f)
for o in [aroot, hE, bE, rE]: vis(o, SPACE)
# ilgak (J shakl): ulkan (1.4 m), kumush
hook_m = mat("hook", (0.9, 0.9, 0.92), 0.25, metal=1.0, emit=0.15, emit_col=(0.8, 0.85, 0.9))
HOOK = empty("HOOK", (0, 0, 0)); HOOK.scale = (2.2,) * 3
shank = cyl("shank", 0.045, 1.4, (0, 0, 0.7), hook_m, parent=HOOK, verts=16)
bpy.ops.mesh.primitive_torus_add(major_radius=0.32, minor_radius=0.045, major_segments=40, minor_segments=12, location=(0, 0, 0))
bend = bpy.context.object; bend.name = "bend"
bmh = bmesh.new(); bmh.from_mesh(bend.data)
bmesh.ops.delete(bmh, geom=[v for v in bmh.verts if v.co.y > 0.02], context="VERTS"); bmh.to_mesh(bend.data); bmh.free()
bend.data.materials.append(hook_m); bend.rotation_euler = (R(90), 0, 0); bend.location = (0.32, 0, 0.0); bend.parent = HOOK
for p in bend.data.polygons: p.use_smooth = True
point_ = cyl("hookpt", 0.045, 0.45, (0.64, 0, 0.2), hook_m, parent=HOOK, verts=16, r2=0.005)
eye = None
bpy.ops.mesh.primitive_torus_add(major_radius=0.09, minor_radius=0.025, location=(0, 0, 1.45), rotation=(R(90), 0, 0))
eye = bpy.context.object; eye.data.materials.append(hook_m); eye.parent = HOOK
line_m = mat("line", (0.9, 0.9, 0.95), 0.3, emit=0.8, emit_col=(0.9, 0.95, 1.0))
upline = cyl("upline", 0.012, 600, (0, 0, 1.5 + 300), line_m, parent=HOOK, verts=6)
# ilgak harakati (snag): suv shiftidan tushadi, dastaga ilinadi, tortiladi
H0 = HANDLE_L + V(-2.5, -0.7 * 2.2 / 2.2 * 1.0, 0)          # dastadagi ilinish nuqtasi
s0, s1 = S["snag"]
for f in range(s0, s1 + 1):
    if f < SNAG:
        u = (f - s0) / (SNAG - s0)
        p = H0 + V(-0.6 * (1 - u), -0.9 * (1 - u), 11.0 * (1 - eo(u, 2.0)) + 0.35)
        rz = 30 * (1 - u); rx = 6 * math.sin(f * 0.4) * (1 - u)
    else:
        u = (f - SNAG) / 24.0
        p = H0 + V(0.15 * u, 0, 0.35 - 0.6 * clamp01(u * 6) + 1.2 * ei(clamp01(u * 1.2), 2))
        rz = 0; rx = 0
    key(HOOK, f, loc=tuple(p), rot=(rx, 0, rz + 90))
vis(HOOK, rng("snag"))
# --- uy ko'tarilishi (lift) va orbitada osilishi (orbit) ---
l0, l1 = S["lift"]
key(HOUSE, 1, loc=(0, 0, 0), rot=(0, 0, 0)); key(HOUSE, LIFT0, loc=(0, 0, 0), rot=(0, 0, 0))
for f in range(LIFT0 + 1, l1 + 1):
    u = (f - LIFT0) / 24.0
    key(HOUSE, f, loc=(0.4 * u, 0, 1.2 * u + 22 * u * u), rot=(2.5 * math.sin(u * 7) * u, -9 * clamp01(u * 1.5), 0))
# orbitada: uy dastasidan ilingan holda stansiya ostida osilib turadi
HANG = SP + V(6.0, -22.0, -62.0)        # dasta ilinish nuqtasi (dunyo)
o0, o1 = S["orbit"]
for f in range(o0, o1 + 1):
    u = (f - o0) / 24.0
    rot = Euler((R(4 * math.sin(u * 1.3)), R(-24 + 2 * math.sin(u * 0.9)), R(12 + 6 * u)))
    Mr = rot.to_matrix()
    hp = HANDLE_L + V(-2.5, 0, 0.6)
    loc = HANG + V(0, 0, 1.2 * u) - Mr @ hp
    HOUSE.location = loc; HOUSE.rotation_euler = rot
    HOUSE.keyframe_insert("location", frame=f); HOUSE.keyframe_insert("rotation_euler", frame=f)
interp(HOUSE, "LINEAR")
for fc in fcurves(HOUSE):
    for k in fc.keyframe_points:
        if int(k.co.x) in (1, l1, o1): k.interpolation = "CONSTANT"
# --- qarmoq ipi (kosmosda): POLY egri, nuqtalari har kadr kalitlanadi ---
cu = bpy.data.curves.new("fline", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.012; cu.bevel_resolution = 1
NP = 14
spl = cu.splines.new("POLY"); spl.points.add(NP - 1)
fline = bpy.data.objects.new("fline", cu); sc.collection.objects.link(fline); cu.materials.append(line_m)
def set_line(f, a, b, sag):
    for i in range(NP):
        s = i / (NP - 1)
        p = a.lerp(b, s) + V(0, 0, -sag * 4 * s * (1 - s))
        spl.points[i].co = (*p, 1.0); spl.points[i].keyframe_insert("co", frame=f)
c0, c1 = S["cast"]
for f in list(range(S["space"][0], c1 + 1)) + list(range(o0, o1 + 1)):
    sc.frame_set(f)
    tip = tipE.matrix_world.translation.copy()
    if f >= o0:
        u = (f - o0) / 24.0
        b = HANG + V(0, 0, 1.2 * u); set_line(f, tip, b, 0.5); continue
    if f < CAST_F - 2:
        set_line(f, tip, tip + V(0, -0.1, -0.6), 0.02)               # ip qarmoq uchidan osilib turadi
    else:
        u = (f - CAST_F + 2) / 24.0
        far = tip + V(0, -14 * u - 2, 12 * u - 30 * u * u * 1.6)
        set_line(f, tip, far, 0.2 + 1.5 * u)
vis(fline, SPACE)

# ======================================================================
# 6) KAMERALAR
# ======================================================================
CAMS = {}
def camera(name, lens, fstop=None, clip=0.02, clip_end=400):
    d = bpy.data.cameras.new(name); d.lens = lens; d.sensor_fit = "VERTICAL"; d.sensor_height = 24; d.clip_start = clip
    d.clip_end = clip_end
    c = bpy.data.objects.new(name, d); sc.collection.objects.link(c)
    if fstop: d.dof.use_dof = True; d.dof.aperture_fstop = fstop
    return c
_prev = {}
def look(c, f, pos, tgt, roll=0.0, focus=None):
    pos = Vector(pos); tgt = Vector(tgt)
    q = (tgt - pos).to_track_quat("-Z", "Y")
    if roll: q = q @ Euler((0, 0, R(roll))).to_quaternion()
    e = q.to_euler("XYZ", _prev[c.name]) if c.name in _prev else q.to_euler()
    _prev[c.name] = e.copy()
    c.location = pos; c.rotation_euler = e
    c.keyframe_insert("location", frame=f); c.keyframe_insert("rotation_euler", frame=f)
    if focus is not None and c.data.dof.use_dof:
        c.data.dof.focus_distance = (Vector(focus) - pos).length; c.data.keyframe_insert("dof.focus_distance", frame=f)
def shot(name, lens, fn, fstop=None, clip=0.02, lens_keys=None, shake=0.0, shake_frames=(), seed=1, roll=None, clip_end=400):
    a, b = S[name]; c = camera("cam_" + name, lens, fstop, clip, clip_end); CAMS[name] = c
    rnd = random.Random(seed)
    for f in range(a, b + 1):
        t = (f - a) / max(1, b - a)
        pos, tgt, foc = fn(f, t)
        amp = 0.0
        for kf, sh in shake_frames:
            if 0 <= f - kf < 10: amp = max(amp, shake * sh * (1 - (f - kf) / 10) ** 2)
        if amp: pos = pos + V(rnd.uniform(-amp, amp), rnd.uniform(-amp, amp), rnd.uniform(-amp, amp))
        look(c, f, pos, tgt, roll=(roll(t) if roll else 0.0), focus=foc)
    if lens_keys:
        for t, l in lens_keys: c.data.lens = l; c.data.keyframe_insert("lens", frame=int(a + t * (b - a)))
    return c

PC = POT + V(0, 0, 0.1)
# 1 boil: tepadan crash zoom-in (kamera tushadi + lens kattalashadi)
def f_boil(f, t):
    u = eo(t * 1.6, 3.5)
    pos = PC + lerp(V(0.3, -0.7, 1.9), V(0.04, -0.42, 0.5), u)
    return pos, PC + V(0, 0.0, -0.02), PC
shot("boil", 24, f_boil, fstop=4.0, lens_keys=[(0, 16), (0.25, 34), (1.0, 38)], shake=0.004, shake_frames=[(6, 1)], seed=2)
# 2 spoon: makro, past burchak, sekin orbit
def f_spoon(f, t):
    a = R(-110 + 28 * t)
    pos = V(POT.x + 0.62 * math.cos(a), POT.y + 0.62 * math.sin(a), RIM + 0.26 - 0.05 * t)
    return pos, V(POT.x - 0.015, POT.y, RIM - 0.005), V(POT.x, POT.y - 0.02, RIM + 0.01)
shot("spoon", 38, f_spoon, fstop=4.0, shake=0.002, shake_frames=[(SPOON_LAND, 1)], seed=3)
# 3 storm: dron orbit, keng
def f_storm(f, t):
    a = R(-130 + 25 * t)
    pos = V(1 + 46 * math.cos(a), 46 * math.sin(a), 22 - 4 * t)
    return pos, V(0.5, -2, 3.5), None
shot("storm", 18, f_storm, seed=4)
# 4 flood: yer sathida, past burchak, push-in (Brian ayvonda)
def f_flood(f, t):
    pos = lerp(V(-1.6, -23.0, 0.55), V(-0.6, -15.5, 0.7), eo(t, 2))   # butasiz yo'lak (|x-1.3|<4.5)
    return pos, PORCH + V(0, 0, 1.3), PORCH + V(0, 0, 1.3)
shot("flood", 20, f_flood, fstop=4.0, seed=5)
# 5 roof: kran yuqoridan pastga, keng; qoshiq tushganda silkinish
def f_roof(f, t):
    pos = lerp(V(18, -36, 38), V(14, -27, 14), eo(t, 2.2))
    tgt = lerp(V(1, 0, 14), V(1, 0, RIDGE), eo(t, 2.0))
    return pos, tgt, None
shot("roof", 22, f_roof, shake=0.5, shake_frames=[(ROOF_LAND, 1)], seed=6)
# 6 stop: hovlidan tepaga, past burchak, sekin tilt (Brian old planda)
def f_stop(f, t):
    pos = lerp(V(3.6, -22.0, 0.5), V(3.4, -20.5, 0.8), t)
    tgt = lerp(V(1.0, -3.0, 6.0), V(1.0, -2.0, CEIL + 2.0), eo(t, 2))
    return pos, tgt, None
shot("stop", 16, f_stop, seed=7)
# 7 rise: dron orqaga-yuqoriga uchadi
def f_rise(f, t):
    u = eo(t, 1.6)
    pos = lerp(V(30, -55, 20), V(110, -260, 140), u)
    tgt = lerp(V(0.5, 0, 15), V(0.5, 0, 110), u)
    return pos, tgt, None
shot("rise", 24, f_rise, seed=8, clip=0.1, clip_end=2000)
# 8 sat: yo'ldosh bilan tracking, keyin zarb
def sat_pos(f):
    sc.frame_set(f); return SAT.matrix_world.translation.copy()
def f_sat(f, t):
    p = sat_pos(min(f, SAT_HIT))
    pos = p + V(-11 + 3 * t, -21.0, 3.0 - 1.0 * t)
    return pos, p + V(9, 2, -1.5), None
shot("sat", 28, f_sat, shake=1.2, shake_frames=[(SAT_HIT, 1)], seed=9, clip=0.1, clip_end=1500)
# 9 sink: suv ichida, yo'ldosh yonida
def f_sink(f, t):
    p = sat_pos(f)
    pos = p + V(-4.0 + 1.0 * t, -10.2, 2.0)
    return pos, p + V(0, 0, -0.5), p
shot("sink", 24, f_sink, fstop=5.6, seed=10, clip=0.05, clip_end=600)
# 10 space: keng plan, Yer pastda, sekin dolly
def f_space(f, t):
    pos = SP + lerp(V(-24, -40, 0), V(-18, -34, -2), t)
    return pos, SP + V(0, -1.5, -5.5), None
shot("space", 24, f_space, seed=11, clip=0.1, clip_end=12000)
# 11 cast: o'rta plan, past burchak, orbit
AST_C = ASTRO + V(0, 0, 1.1)
def f_cast(f, t):
    a = R(-28 + 20 * t)
    pos = AST_C + V(4.2 * math.sin(a), -4.2 * math.cos(a), 1.6 - 0.4 * t)
    return pos, AST_C + V(0, -0.8, -0.5), AST_C
shot("cast", 26, f_cast, fstop=4.0, seed=12, clip=0.05, clip_end=12000)
# 12 snag: tom darajasida, dastaga yaqin
def f_snag(f, t):
    pos = H0 + V(-5.5 + 1.0 * t, -8.5 + 1.0 * t, -0.4)
    return pos, H0 + V(0, 0, 0.9), H0
shot("snag", 32, f_snag, fstop=2.8, shake=0.06, shake_frames=[(SNAG, 1)], seed=13)
# 13 lift: yerdan past burchak, kamera silkinadi
def f_lift(f, t):
    pos = V(4.0, -24.2, 0.55)
    sc.frame_set(f); hc = HOUSE.matrix_world @ V(0.5, 0, 3.0)
    return pos, lerp(V(0.5, 0, 4.0), hc, 0.85), None
shot("lift", 16, f_lift, shake=0.25, shake_frames=[(LIFT0, 1), (LIFT0 + 8, 0.7)], seed=14, clip_end=600)
# 14 orbit: koinot, keng, pull-out
def f_orbit(f, t):
    mid = SP + V(4, -14, -34)
    pos = mid + lerp(V(70, -95, -8), V(95, -125, -2), eo(t, 1.5))
    return pos, mid + V(0, 0, -6), None
shot("orbit", 40, f_orbit, seed=15, clip=0.1, clip_end=12000)
for f, n in SHOTS:
    m = sc.timeline_markers.new(n, frame=f); m.camera = CAMS[n]
sc.camera = CAMS["boil"]

# ======================================================================
# 7) YORUG'LIK VA DUNYO
# ======================================================================
w = bpy.data.worlds.new("world"); sc.world = w; w.use_nodes = True
WN = w.node_tree.nodes; WL = w.node_tree.links
bg = WN["Background"]
env = WN.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(PH + "kloofendal_48d_partly_cloudy_puresky.hdr")
tint = WN.new("ShaderNodeMix"); tint.data_type = "RGBA"; tint.blend_type = "MULTIPLY"; tint.inputs["Factor"].default_value = 1.0
WL.new(env.outputs[0], tint.inputs[6]); WL.new(tint.outputs[2], bg.inputs[0])
stars = WN.new("ShaderNodeTexEnvironment"); stars.image = bpy.data.images.load(EARTH + "stars.jpg")
bg2 = WN.new("ShaderNodeBackground"); WL.new(stars.outputs[0], bg2.inputs[0]); bg2.inputs[1].default_value = 0.35
wmix = WN.new("ShaderNodeMixShader"); WL.new(bg.outputs[0], wmix.inputs[1]); WL.new(bg2.outputs[0], wmix.inputs[2])
WL.new(wmix.outputs[0], WN["World Output"].inputs["Surface"])
for f, n in SHOTS:
    spc_ = n in ("space", "cast", "orbit")
    col = (0.32, 0.36, 0.45)                       # bo'ronli osmon
    st = 0.55
    if n in ("boil", "spoon"): col, st = (0.6, 0.65, 0.75), 0.08
    if n in ("rise", "sat"): col, st = (0.55, 0.6, 0.7), 0.8
    if n == "sink": col, st = (0.35, 0.6, 0.8), 0.9
    tint.inputs[7].default_value = (*col, 1); tint.inputs[7].keyframe_insert("default_value", frame=f)
    bg.inputs[1].default_value = st; bg.inputs[1].keyframe_insert("default_value", frame=f)
    wmix.inputs[0].default_value = 1.0 if spc_ else 0.0; wmix.inputs[0].keyframe_insert("default_value", frame=f)
interp(w.node_tree, "CONSTANT")
# --- oshxona ---
kT = empty("kT", tuple(PC))
area("k_key", tuple(PC + V(-0.6, -0.5, 0.9)), 0.6, (1.0, 0.86, 0.7), lights_for(KITCHEN, 26), target=kT)
area("k_rim", tuple(PC + V(0.5, 0.35, 0.5)), 0.4, (0.6, 0.75, 1.0), lights_for(KITCHEN, 12), target=kT)
area("k_fill", tuple(PC + V(0.4, -1.0, 0.4)), 1.0, (0.8, 0.85, 1.0), lights_for(KITCHEN, 5), target=kT)
point("k_flame", tuple(POT + V(0, 0, -0.002)), 0.05, (0.3, 0.5, 1.0), lights_for(KITCHEN, 3))
area("k_win", tuple(K + V(0.9, 0.3, 1.8)), 1.2, (0.85, 0.9, 1.0), lights_for(KITCHEN, 14), target=kT)
# --- hovli: bo'ronli kun ---
sun("y_sun", (40, 10, -35), (0.75, 0.82, 1.0), lights_for(YARD, 1.2))
sun("y_sun_bright", (40, 10, -35), (1.0, 0.95, 0.88), lights_for(SKY, 3.0))
hTgt = empty("hTgt", (0.5, -3, 3))
area("y_fill", (-10, -30, 12), 12.0, (0.7, 0.78, 1.0), lights_for(rng("flood", "stop"), 2500), target=hTgt)
area("snag_key", tuple(H0 + V(-5, -6, 4)), 3.0, (0.85, 0.9, 1.0), lights_for(rng("snag"), 900), target=empty("snT", tuple(H0)))
area("brian_key", tuple(PORCH + V(-2.0, -3.0, 3.0)), 1.5, (1.0, 0.85, 0.7), lights_for(rng("flood"), 300), target=empty("brT", tuple(PORCH + V(0, 0, 1.4))))
point("porch_lamp", tuple(PORCH + V(0.9, 1.5, 2.5)), 0.15, (1.0, 0.75, 0.45), lights_for(rng("flood", "storm", "lift"), 180))
# chaqmoq: qisqa kuchli chaqnashlar
lk = [(1, 0)]
for fl in FLASHES: lk += [(fl, 0), (fl + 1, 18), (fl + 2, 3), (fl + 3, 14), (fl + 5, 0)]
ltn = sun("lightning", (25, -15, 20), (0.8, 0.85, 1.0), lk, angle=8)
# --- suv ostida: tepadan nur ---
sink_l = area("sink_key", (0, 0, 0), 6.0, (0.6, 0.85, 1.0), lights_for(rng("sink"), 4000))
sink_l.location = (X_IN, -2, SAT_Z + 8); sink_l.rotation_euler = (0, 0, 0)
sg = point("sink_glow", (X_IN + 3, 6, SAT_Z - 1), 1.0, (0.4, 0.75, 1.0), lights_for(rng("sink"), 2500))
for l_ in (sink_l, sg): l_.visible_transmission = False; l_.visible_glossy = False
# --- koinot: quyosh (kuchli, yon tomondan) ---
sun("sp_sun", (60, 0, 65), (1.0, 0.97, 0.92), lights_for(SPACE, 5.0), angle=0.6)
area("astro_fill", tuple(ASTRO + V(-2.5, -3.0, 2.0)), 1.5, (0.55, 0.7, 1.0), lights_for(rng("cast", "space"), 120), target=empty("asT", tuple(AST_C)))

# ======================================================================
# 8) KO'RINISH VA RENDER
# ======================================================================
for o in kit: vis(o, KITCHEN, recursive=(o.type == "EMPTY"))
for o in pot_new: vis(o, KITCHEN)
for o in yard: vis(o, YARD, recursive=False)
for e in NB: vis(e, YARD)
for o in (pit,): pass
vis(chunk, YARD + rng("orbit"), recursive=False); vis(ctop, YARD + rng("orbit"), recursive=False)
vis(house_root, YARD + rng("orbit"))
vis(GSP, YARD + rng("orbit"))
vis(flood, rng("storm", "flood", "roof", "stop", "snag", "lift"), recursive=False)
for o in spc: vis(o, SPACE, recursive=False)
ev = os.environ.get("EVENTS")
if ev:
    json.dump({"shots": SHOTS, "end": END, "spoon_land": SPOON_LAND, "roof_land": ROOF_LAND, "rain_stop": RAIN_STOP,
               "sat_hit": SAT_HIT, "snag": SNAG, "lift": LIFT0, "cast": CAST_F, "flashes": FLASHES}, open(ev, "w"))
r = sc.render
r.engine = "CYCLES"; sc.cycles.device = "CPU"
sc.cycles.samples = int(os.environ.get("SAMPLES", 8)); sc.cycles.use_adaptive_sampling = True
sc.cycles.use_denoising = True; sc.cycles.max_bounces = 6; sc.cycles.transmission_bounces = 6; sc.cycles.transparent_max_bounces = 16
sc.cycles.volume_bounces = 0; sc.cycles.volume_step_rate = 4.0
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
if os.environ.get("DEBUG"):
    dg = bpy.context.evaluated_depsgraph_get()
    for f in map(int, os.environ["DEBUG"].split(",")):
        sc.frame_set(f); cam = sc.camera
        print("DBG", f, cam.name, tuple(round(x, 2) for x in cam.matrix_world.translation),
              "fwd", tuple(round(x, 2) for x in (cam.matrix_world.to_3x3() @ V(0, 0, -1))))
        hit = sc.ray_cast(bpy.context.evaluated_depsgraph_get(), cam.matrix_world.translation, cam.matrix_world.to_3x3() @ V(0, 0, -1))
        print("  hit", hit[0], hit[4].name if hit[4] else None, round((hit[1] - cam.matrix_world.translation).length, 2) if hit[0] else None)
