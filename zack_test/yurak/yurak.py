# Singan yurak sindromi (Takotsubo) — Zack D. Films uslubida 31.5 s video (9:16, 24 fps, 757 kadr).
# Asos: zack_test/scene3.py + mixchar.py + quyosh/quyosh.py (yordamchilar, mehmonxona, kameralar)
# Assetlar: zack_test/tools/get_yurak.sh
# Render: OUT=/tmp/claude-0/frames/ SAMPLES=10 /tmp/claude-0/bvenv/bin/python -I zack_test/yurak/yurak.py --render
# Sinov:  FRAMES=10,45,140,280,400,500,570 PCT=35 ... --render
import bpy, bmesh, math, sys, os, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from mathutils import Vector, Matrix, Euler
import mixchar as mc
import time
T0 = time.time()
def tick(msg): print(f"[{time.time() - T0:5.0f}s] {msg}", flush=True)

R = math.radians
OUT = os.environ.get("OUT", "/tmp/claude-0/frames/")
PH = os.environ.get("PH_DIR", "/tmp/claude-0/assets/ph/")
HEART_GLB = os.environ.get("HEART", "/tmp/claude-0/assets/bk/652dce3c_u.glb")
random.seed(11)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = 24
END = 757
sc.frame_start, sc.frame_end = 1, END

# ---------------- kadrlar (ovoz so'zlariga bog'langan, kadr = t*24+1) ----------------
SHOTS = [(1, "hook"), (28, "cry"), (65, "alone"), (98, "heart"), (155, "broken"), (228, "phone"), (308, "vessel"),
         (365, "paral"), (443, "balloon"), (522, "infarct"), (607, "breath"), (663, "heal"), (717, "relief")]
S = {}
for i, (f, n) in enumerate(SHOTS):
    S[n] = (f, (SHOTS[i + 1][0] - 1) if i + 1 < len(SHOTS) else END)
def rng(*names): return [S[n] for n in names]
F_CRACK = 129        # "shikastlanishi" (5.34 s)
F_HIT = 259          # "zarba" (10.76 s)
F_SHAPE = 503        # "shakli o'zgaradi" (20.94 s)
F_PAIN = 600         # "og'riq" oldidan zarba
ROOM_SHOTS = rng("hook", "cry", "alone", "phone", "infarct", "breath", "relief")
HEART_SHOTS = rng("heart", "broken", "paral", "balloon", "heal")

# ---------------- yordamchilar ----------------
def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None); sc.collection.objects.link(o); o.location = loc
    if parent: o.parent = parent
    return o

def key(o, f, loc=None, rot=None, scale=None):
    if loc is not None: o.location = loc; o.keyframe_insert("location", frame=f)
    if rot is not None: o.rotation_euler = [R(a) for a in rot]; o.keyframe_insert("rotation_euler", frame=f)
    if scale is not None: o.scale = scale; o.keyframe_insert("scale", frame=f)

def fcurves(idb):
    ad = idb.animation_data
    if not ad or not ad.action: return []
    return mc._fcurves(ad.action)

def interp(idb, mode="LINEAR", path=None, easing=None):
    for fc in fcurves(idb):
        if path and not fc.data_path.startswith(path): continue
        for k in fc.keyframe_points:
            k.interpolation = mode
            if easing: k.easing = easing

def vis(o, ranges, recursive=True):
    objs = [o] + (list(o.children_recursive) if recursive else [])
    marks = sorted({1, END + 1} | {f for f, _ in SHOTS} | {a for a, b in ranges} | {b + 1 for a, b in ranges})
    for f in marks:
        on = any(a <= f <= b for a, b in ranges)
        for x in objs:
            x.hide_render = not on; x.keyframe_insert("hide_render", frame=f)
    for x in objs: interp(x, "CONSTANT", "hide_render")

def mat(name, col, rough=0.5, metal=0.0, emit=0.0, alpha=1.0, sss=0.0, coat=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal; b.inputs["Alpha"].default_value = alpha
    b.inputs["Coat Weight"].default_value = coat
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss; b.inputs["Subsurface Radius"].default_value = (1.0, 0.3, 0.2)
        b.inputs["Subsurface Scale"].default_value = 0.02
    if emit:
        b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = emit
    return m

def glow_mat(name, col, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    for n in list(N):
        if n.type != "OUTPUT_MATERIAL": N.remove(n)
    out = next(n for n in N if n.type == "OUTPUT_MATERIAL")
    em = N.new("ShaderNodeEmission"); em.inputs[0].default_value = (*col, 1); em.inputs[1].default_value = strength
    em.name = "EM"; L.new(em.outputs[0], out.inputs[0])
    return m

def key_em(m, f, v):
    s = m.node_tree.nodes["EM"].inputs[1]; s.default_value = v; s.keyframe_insert("default_value", frame=f)

def pbr(name, folder, scale=1.0, tint=None):
    m = bpy.data.materials.new(name); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links; b = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale,) * 3
    L.new(tc.outputs["Object"], mp.inputs[0])
    def img(fn, non_color=False):
        t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(PH, folder, fn))
        t.projection = "BOX"; t.projection_blend = 0.25
        if non_color: t.image.colorspace_settings.name = "Non-Color"
        L.new(mp.outputs[0], t.inputs[0]); return t
    d = img("diff.jpg")
    if tint:
        mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs["Factor"].default_value = 1.0
        L.new(d.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (*tint, 1); L.new(mx.outputs[2], b.inputs["Base Color"])
    else:
        L.new(d.outputs[0], b.inputs["Base Color"])
    r = img("rough.jpg", True); L.new(r.outputs[0], b.inputs["Roughness"])
    n = img("nor.jpg", True); nm = N.new("ShaderNodeNormalMap"); L.new(n.outputs[0], nm.inputs["Color"]); L.new(nm.outputs[0], b.inputs["Normal"])
    return m

def box(name, size, loc, m, rot=(0, 0, 0), parent=None):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=[R(a) for a in rot]); o = bpy.context.object
    o.name = name; o.scale = [s / 2 for s in size]; bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(m)
    if parent: o.parent = parent
    return o

def plane(name, size, loc, m, rot=(0, 0, 0), parent=None):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=[R(a) for a in rot]); o = bpy.context.object
    o.name = name; o.scale = (size[0], size[1], 1); bpy.ops.object.transform_apply(scale=True); o.data.materials.append(m)
    if parent: o.parent = parent
    return o

def import_glb(path, parent=None):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    for o in new:
        if o.parent is None and parent: o.parent = parent
    return new

def import_ph(model, parent, loc=(0, 0, 0), rz=0.0, scale=1.0):
    root = empty(model + "_root", loc, parent); root.rotation_euler = (0, 0, R(rz)); root.scale = (scale,) * 3
    import_glb(os.path.join(PH, model, model + ".gltf"), root)
    return root

def camera(name, loc, target, lens, fstop=None, focus=None):
    d = bpy.data.cameras.new(name); d.lens = lens; d.sensor_fit = "VERTICAL"; d.sensor_height = 24; d.clip_start = 0.01
    d.clip_end = 500
    c = bpy.data.objects.new(name, d); sc.collection.objects.link(c); c.location = loc
    if target is not None:
        t = c.constraints.new("TRACK_TO"); t.target = target; t.track_axis = "TRACK_NEGATIVE_Z"; t.up_axis = "UP_Y"
    if fstop:
        d.dof.use_dof = True; d.dof.aperture_fstop = fstop
        if isinstance(focus, (int, float)): d.dof.focus_distance = focus
        else: d.dof.focus_object = focus or target
    return c

def shake(cam, f0, f1, amp, seed=1, decay=True):
    rnd = random.Random(seed)
    fc = [fc for fc in fcurves(cam) if fc.data_path == "location"]
    for f in range(f0, f1):
        base = Vector([c.evaluate(f) for c in sorted(fc, key=lambda c: c.array_index)]) if fc else cam.location.copy()
        k = amp * ((1 - (f - f0) / (f1 - f0)) ** 2 if decay else 1.0)
        cam.location = base + Vector((rnd.uniform(-k, k), rnd.uniform(-k, k), rnd.uniform(-k, k)))
        cam.keyframe_insert("location", frame=f)

def lens_keys(cam, pairs):
    for f, l in pairs:
        cam.data.lens = l; cam.data.keyframe_insert("lens", frame=f)

def light(name, loc, size, col, keys, target=None, parent=None, kind="AREA"):
    l = bpy.data.objects.new(name, bpy.data.lights.new(name, kind)); sc.collection.objects.link(l)
    if kind == "AREA": l.data.size = size
    elif kind != "SUN": l.data.shadow_soft_size = size
    l.data.color = col; l.location = loc
    if parent: l.parent = parent
    for f, e in keys: l.data.energy = e; l.data.keyframe_insert("energy", frame=f)
    interp(l.data, "CONSTANT")
    if target is not None:
        t = l.constraints.new("TRACK_TO"); t.target = target; t.track_axis = "TRACK_NEGATIVE_Z"; t.up_axis = "UP_Y"
    return l

def lights_for(ranges, energy):
    keys = [(1, 0)]
    for a, b in ranges: keys += [(a, energy), (b + 1, 0)]
    return sorted(keys)

def vnode(N, name, v):
    n = N.new("ShaderNodeValue"); n.name = name; n.outputs[0].default_value = v; return n
def value_key(node, f, v):
    node.outputs[0].default_value = v; node.outputs[0].keyframe_insert("default_value", frame=f)
def mth(N, L, op, a, b=None, clamp=False):
    n = N.new("ShaderNodeMath"); n.operation = op; n.use_clamp = clamp
    for i, x in enumerate((a, b)):
        if x is None: continue
        if isinstance(x, (int, float)): n.inputs[i].default_value = x
        else: L.new(x, n.inputs[i])
    return n.outputs[0]
def maprange(N, L, x, a, b, c=0.0, d=1.0):
    n = N.new("ShaderNodeMapRange"); L.new(x, n.inputs[0])
    for i, v in zip((1, 2, 3, 4), (a, b, c, d)):
        if isinstance(v, (int, float)): n.inputs[i].default_value = v
        else: L.new(v, n.inputs[i])
    return n.outputs[0]

def proto_mesh(name, proto_bm, items, m):
    """bitta prototip (bmesh) dan ko'p nusxa: items = [(loc, rot_euler, scale_vec)] -> bitta mesh (from_pydata, tez)"""
    pv = [v.co.copy() for v in proto_bm.verts]; pf = [[v.index for v in f.verts] for f in proto_bm.faces]
    V, F = [], []
    for loc, rot, scl in items:
        M_ = Matrix.Translation(loc) @ Euler(rot).to_matrix().to_4x4() @ Matrix.Diagonal((*scl, 1))
        base = len(V); V += [tuple(M_ @ p) for p in pv]; F += [[base + i for i in f] for f in pf]
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.update()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); me.materials.append(m)
    return o

def ico_bm(sub=2, r=1.0):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r); bm.verts.index_update(); return bm

tick("1) MEHMONXONA")
# ======================================================================
# 1) MEHMONXONA (0, 0, 0): deraza g'arbda (x = -2.4)
# ======================================================================
M_plaster = pbr("plaster", "painted_plaster_wall", 0.6, tint=(0.9, 0.86, 0.8))
M_lam = pbr("laminate", "laminate_floor_02", 0.5)
room = empty("room")
plane("floor", (6, 6), (0, 0, 0), M_lam, parent=room)
plane("ceil", (6, 6), (0, 0, 2.7), mat("ceil", (0.85, 0.84, 0.8), 0.9), rot=(180, 0, 0), parent=room)
for nm, sz, loc, rot in (("wall_n", (6, 2.7), (0, 2.2, 1.35), (90, 0, 0)), ("wall_s", (6, 2.7), (0, -2.6, 1.35), (90, 0, 0)),
                         ("wall_e", (6, 2.7), (2.4, 0, 1.35), (90, 0, 90))):
    plane(nm, sz, loc, M_plaster, rot=rot, parent=room)
for nm, sz, loc in (("wall_w1", (6, 0.9), (-2.4, 0, 0.45)), ("wall_w2", (6, 0.6), (-2.4, 0, 2.4)),
                    ("wall_w3", (1.8, 1.2), (-2.4, -1.7, 1.5)), ("wall_w4", (1.4, 1.2), (-2.4, 1.5, 1.5))):
    plane(nm, (sz[0], sz[1]), loc, M_plaster, rot=(90, 0, 90), parent=room)
M_wframe = mat("wframe", (0.9, 0.9, 0.88), 0.4)
for nm, sz, loc in (("wf_t", (0.08, 1.6, 0.08), (-2.4, 0.0, 2.1)), ("wf_b", (0.14, 1.6, 0.08), (-2.4, 0.0, 0.9)),
                    ("wf_m", (0.08, 0.06, 1.2), (-2.4, 0.0, 1.5))):
    box(nm, sz, loc, M_wframe, parent=room)
M_curt = mat("curtain", (0.32, 0.3, 0.28), 0.95)
for y in (-1.0, 0.98):
    box("curtain", (0.05, 0.36, 2.45), (-2.32, y, 1.32), M_curt, parent=room)
M_winsky = glow_mat("win_sky", (1.0, 0.95, 0.88), 2.5)
win_sky = plane("win_sky", (1.6, 1.2), (-2.7, 0.0, 1.5), M_winsky, rot=(90, 0, 90), parent=room)
sofa = import_ph("Sofa_01", room, (0.2, 1.65, 0), 0)
plant = import_ph("potted_plant_01", room, (1.6, 1.75, 0), 0, 1.2)
pframe = import_ph("fancy_picture_frame_01", room, (0.2, 2.17, 1.6), 0, 1.6); pframe.rotation_euler = (R(90), 0, 0)
table = import_ph("modern_coffee_table_01", room, (0.25, 0.85, 0), 0)
# devordagi soat va polka (fonda "hayot" bo'lsin)
M_dark = mat("darkwood", (0.12, 0.07, 0.04), 0.45)
box("shelf", (0.9, 0.25, 0.03), (2.37 - 0.12, -0.6, 1.5), M_dark, rot=(0, 0, 90), parent=room)
for k, (c_, h_) in enumerate((((0.5, 0.1, 0.08), 0.22), ((0.1, 0.25, 0.4), 0.18), ((0.8, 0.7, 0.4), 0.25))):
    box(f"book{k}", (0.15, 0.04, h_), (2.25, -0.85 + k * 0.06, 1.515 + h_ / 2), mat(f"bk{k}", c_, 0.6), parent=room)
vis(room, ROOM_SHOTS)

tick("2) QAHRAMON: Kate")
# ======================================================================
# 2) QAHRAMON: Kate (ona yoshidagi ayol)
# ======================================================================
kroot, kate, kmeshes = mc.load_character("kate", "Kate.fbx")
for o in kmeshes:
    for m in o.data.materials:
        if not m or not m.use_nodes: continue
        for n in m.node_tree.nodes:
            if n.type == "BSDF_PRINCIPLED":
                for l in list(n.inputs["Specular IOR Level"].links): m.node_tree.links.remove(l)
                n.inputs["Specular IOR Level"].default_value = 0.3
                if "hair" not in m.name.lower():
                    for l in list(n.inputs["Roughness"].links): m.node_tree.links.remove(l)
                    n.inputs["Roughness"].default_value = 0.6
                n.inputs["Coat Weight"].default_value = 0.0
A = lambda f, inplace=True: mc.load_action(f, inplace)
def at(root, f, loc, rz):
    root.location = loc; root.rotation_euler = (0, 0, R(rz))
    root.keyframe_insert("location", frame=f); root.keyframe_insert("rotation_euler", frame=f)
P_MID = Vector((0.5, -0.35, 0)); P_WIN = Vector((-1.75, -0.35, 0))
POS = {"hook": (P_MID, 0), "cry": (P_WIN, 100), "alone": (P_WIN, -95), "phone": (P_MID, 25),
       "infarct": (P_MID, 0), "breath": (P_MID, -10), "relief": (P_WIN, 20)}
at(kroot, 1, tuple(P_MID), 0)
for n, (p, rz) in POS.items(): at(kroot, S[n][0], tuple(p), rz)
interp(kroot, "CONSTANT")
vis(kroot, ROOM_SHOTS)
for o in kmeshes: vis(o, ROOM_SHOTS, False)
# NLA: har bir kadrning harakati yangi trekda (keyingisi oldingisini bosadi)
def strip(act, f, **k):
    k.setdefault("blend", 0); return mc.add_strip(kate, A(act), f, **k)
strip("Sad_Idle.fbx", 1, src=(20, 121))                                 # ilgak: + IK bilan ko'krakni changallash (pastda)
strip("Crying.fbx", S["cry"][0] - 12, speed=1.1)                       # yig'i (qo'llar yuzga ~25-kadrda)
strip("Sad_Idle.fbx", S["alone"][0], repeat=2.0)
strip("Pacing_And_Talking_On_A_Phone.fbx", S["phone"][0], src=(330, 420), speed=1.0)
strip("Hit_Reaction_6.fbx", F_HIT - 3, speed=0.85, blend=3)            # "zarba": bukilib qoladi
strip("Sad_Idle.fbx", S["infarct"][0], src=(1, 121))
strip("Sad_Idle.fbx", S["breath"][0], src=(40, 121))
strip("Relieved_Sigh.fbx", S["relief"][0], speed=1.0)

def bone_empty(name, arm, bone, loc=(0, 0, 0)):
    e = empty(name)
    c = e.constraints.new("CHILD_OF"); c.target = arm; c.subtarget = "mixamorig:" + bone
    c.use_scale_x = c.use_scale_y = c.use_scale_z = False; c.inverse_matrix = Matrix.Identity(4)
    if loc != (0, 0, 0): return empty(name + "_off", loc, e)
    return e
khead = bone_empty("k_head", kate, "Head")
kface = empty("k_face", (0, 0.08, 0.09), khead)
kchest = bone_empty("k_chest", kate, "Spine2")
kchestF = empty("k_chestF", (0, 0.05, 0.14), kchest)
# telefon (o'ng qo'lda), "zarba"da qo'ldan tushib ketadi
M_phone = mat("phone", (0.02, 0.02, 0.025), 0.2, coat=1.0)
M_screen = glow_mat("screen", (0.5, 0.7, 1.0), 1.2)
khand = bone_empty("k_hand", kate, "RightHand")
ph_hold = empty("phone_hold", (0.0, 0.085, 0.03), khand); ph_hold.rotation_euler = (R(0), 0, R(0))
box("phone_body", (0.072, 0.15, 0.009), (0, 0, 0), M_phone, parent=ph_hold)
plane("phone_scr", (0.066, 0.14), (0, 0, 0.0047), M_screen, parent=ph_hold)
vis(ph_hold, [(S["phone"][0], F_HIT)])

# --- ko'krakni changallash: qo'llarga IK (nishon ko'krak oldida) + umurtqa oldinga egiladi (COMBINE qatlam) ---
CLUTCH = [(1, 4, S["hook"][1]), (S["infarct"][0] + 24, S["infarct"][0] + 32, S["breath"][1])]   # (boshlanish, to'liq, tugash)
for side, off in (("Right", (-0.035, 0.0, 0.17)), ("Left", (0.07, -0.06, 0.18))):
    tgt = empty(f"clutch_{side}", off, kchest)
    ik = kate.pose.bones[f"mixamorig:{side}ForeArm"].constraints.new("IK")
    ik.target = tgt; ik.chain_count = 2; ik.use_tail = True
    ks = [(1, 0.0)]
    for a, b, e in CLUTCH:
        ks += [(a - 1, 0.0), (b, 1.0), (e, 1.0), (e + 1, 0.0)]
    ks = sorted(set(k for k in ks if k[0] >= 1))
    for f, v in ks: ik.influence = v; ik.keyframe_insert("influence", frame=f)
def pose_layer(arm, name, keys, start):
    ad = arm.animation_data; prev = ad.action
    act = bpy.data.actions.new(name); ad.action = act
    for bn, ks in keys.items():
        pb = arm.pose.bones["mixamorig:" + bn]; pb.rotation_mode = "QUATERNION"
        for f, e in ks:
            pb.rotation_quaternion = Euler([R(a) for a in e]).to_quaternion()
            pb.keyframe_insert("rotation_quaternion", frame=f)
            pb.rotation_quaternion = (1, 0, 0, 0)
    ad.action = prev
    tr = ad.nla_tracks.new(); tr.name = name
    s_ = tr.strips.new(name, int(start), act)
    if hasattr(s_, "action_slot") and act.slots: s_.action_slot = act.slots[0]
    s_.blend_type = "COMBINE"; s_.extrapolation = "HOLD"
    return s_
z0 = (0, 0, 0)
bend = {"Spine": [(1, z0)], "Spine1": [(1, z0)], "Neck": [(1, z0)], "Head": [(1, z0)]}
BEND = {"Spine": 12, "Spine1": 14, "Neck": 6, "Head": -4}
for a, b, e in CLUTCH:
    for bn, deg in BEND.items():
        bend[bn] += [(max(1, a - 1), z0), (b + 2, (deg, 0, 0))]
        # og'riqli nafas: har 14 kadrda egilish biroz chuqurlashadi
        for f in range(b + 9, e, 14): bend[bn] += [(f, (deg * 1.25, 0, 0)), (f + 7, (deg, 0, 0))]
        bend[bn] += [(e, (deg, 0, 0)), (e + 1, z0)]
for bn in bend: bend[bn] = sorted({f: v for f, v in bend[bn]}.items())
pose_layer(kate, "clutch_bend", bend, 1)

def world_pos(o, f):
    sc.frame_set(f); bpy.context.view_layer.update(); return o.matrix_world.translation.copy()
def world_mat(o, f):
    sc.frame_set(f); bpy.context.view_layer.update(); return o.matrix_world.copy()

tick("3) YURAK SAHNASI")
# ======================================================================
# 3) YURAK (x = 40): BlenderKit "Stylized Human Heart", x10 masshtab (0.8 m)
# ======================================================================
HS = Vector((40.0, 0, 0))
hroot = empty("heart_root", tuple(HS + Vector((0, 0, 0.55))))
hobjs = [o for o in import_glb(HEART_GLB) if o.type == "MESH"]
heart = hobjs[0]
for o in hobjs[1:]: bpy.data.objects.remove(o, do_unlink=True)
heart.parent = None; heart.location = (0, 0, 0); heart.rotation_euler = (0, 0, 0); heart.scale = (10, 10, 10)
bpy.context.view_layer.objects.active = heart; heart.select_set(True)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); heart.select_set(False)
heart.parent = hroot
for p in heart.data.polygons: p.use_smooth = True
hv = heart.data.vertices
H_Z0 = min(v.co.z for v in hv); H_Z1 = max(v.co.z for v in hv); HH = H_Z1 - H_Z0
H_RX = max(abs(v.co.x) for v in hv); H_RY = max(abs(v.co.y) for v in hv)
tick(f"   yurak: {len(hv)} uch, balandlik {HH:.3f}, rx {H_RX:.3f} ry {H_RY:.3f}")
def sstep(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
# shape key'lar: asos (bazal qism) va cho'qqi (apikal) qisqarishi, cho'qqining shar bo'lib shishishi (takotsubo)
heart.shape_key_add(name="Basis", from_mix=False)
kb_base = heart.shape_key_add(name="beat_base", from_mix=False); kb_base.value = 0
kb_apex = heart.shape_key_add(name="beat_apex", from_mix=False); kb_apex.value = 0
kb_ball = heart.shape_key_add(name="balloon", from_mix=False); kb_ball.value = 0
ZC = H_Z0 + 0.55 * HH
BR = 0.36 * HH; BZ = H_Z0 + 0.30 * HH          # shar markazi va radiusi (normallashtirilgan koordinatada)
for i, v in enumerate(hv):
    co = v.co.copy(); zt = (co.z - H_Z0) / HH
    wb = sstep(0.38, 0.62, zt)                    # 1 = tepa (bazal), 0 = pastki (apikal)
    for kb, w in ((kb_base, wb * (1 - sstep(0.85, 1.0, zt))), (kb_apex, 1 - wb)):
        s = 0.085 * w
        kb.data[i].co = Vector((co.x * (1 - s), co.y * (1 - s), co.z + (ZC - co.z) * s * 0.5))
    # shishish: normallashtirilgan (ellips) radiusni shar profiligacha kengaytirish
    nx, ny = co.x / H_RX, co.y / H_RY; r = math.hypot(nx, ny)
    dz = (co.z - BZ) / HH
    rt = math.sqrt(max(0.0, (BR / HH) ** 2 - dz * dz)) / (BR / HH) * 0.98 if abs(dz) < BR / HH else 0.0
    w = 1 - sstep(0.42, 0.68, zt)
    nr = r + w * max(0.0, rt - r)
    if r > 1e-4:
        f_ = nr / r; nco = Vector((co.x * f_, co.y * f_, co.z))
    else:
        nco = co.copy()
    nco.z -= w * 0.05 * HH * (1 - sstep(0.0, 0.3, zt))       # cho'qqi pastga dumaloqlanadi
    kb_ball.data[i].co = nco
heart.modifiers.new("sub", "SUBSURF").levels = 1

# yurak materiali: asl tekstura + nam yaltiroq + falaj (ko'kimtir) + yorilish (yonib turgan darz) + adrenalin (sariq)
hm = heart.data.materials[0]; N = hm.node_tree.nodes; L = hm.node_tree.links
bsdf = next(n for n in N if n.type == "BSDF_PRINCIPLED"); teximg = next(n for n in N if n.type == "TEX_IMAGE")
bsdf.inputs["Coat Weight"].default_value = 0.6; bsdf.inputs["Coat Roughness"].default_value = 0.15
bsdf.inputs["Subsurface Weight"].default_value = 0.25; bsdf.inputs["Subsurface Radius"].default_value = (1.0, 0.25, 0.15)
bsdf.inputs["Subsurface Scale"].default_value = 0.03
for l in list(bsdf.inputs["Roughness"].links): L.remove(l)
bsdf.inputs["Roughness"].default_value = 0.35
tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sep.inputs[0])
zt_ = maprange(N, L, sep.outputs["Z"], H_Z0, H_Z1)
v_par = vnode(N, "paral", 0.0); v_crack = vnode(N, "crack", 0.0); v_grow = vnode(N, "crack_grow", 0.0)
v_adr = vnode(N, "adren", 0.0); v_heal = vnode(N, "heal", 0.0)
lower = maprange(N, L, zt_, 0.62, 0.40)          # pastki qism maskasi (1 pastda)
# falaj: kulrang-ko'k, xira
pmask = mth(N, L, "MULTIPLY", lower, v_par.outputs[0])
mxp = N.new("ShaderNodeMix"); mxp.data_type = "RGBA"; L.new(mth(N, L, "MULTIPLY", pmask, 0.8), mxp.inputs["Factor"])
L.new(teximg.outputs[0], mxp.inputs[6]); mxp.inputs[7].default_value = (0.07, 0.075, 0.1, 1)
# yorilish chizig'i: x ~ shovqin(z)
nz = N.new("ShaderNodeTexNoise"); nz.noise_dimensions = "1D"; nz.inputs["Scale"].default_value = 7.0
nz.inputs["Detail"].default_value = 3.0; L.new(sep.outputs["Z"], nz.inputs["W"])
off = mth(N, L, "MULTIPLY", mth(N, L, "SUBTRACT", nz.outputs["Fac"], 0.5), 0.35)
dx = mth(N, L, "ABSOLUTE", mth(N, L, "SUBTRACT", sep.outputs["X"], mth(N, L, "ADD", off, 0.01)))
line = maprange(N, L, dx, 0.012, 0.0)
glowl = maprange(N, L, dx, 0.06, 0.0)
growm = maprange(N, L, zt_, mth(N, L, "SUBTRACT", 1.05, v_grow.outputs[0]), mth(N, L, "SUBTRACT", 1.10, v_grow.outputs[0]))
cr = mth(N, L, "MULTIPLY", mth(N, L, "MULTIPLY", line, growm), v_crack.outputs[0])
crg = mth(N, L, "MULTIPLY", mth(N, L, "MULTIPLY", mth(N, L, "POWER", glowl, 3.0), growm), v_crack.outputs[0])
mxc = N.new("ShaderNodeMix"); mxc.data_type = "RGBA"; L.new(mth(N, L, "MULTIPLY", crg, 0.7), mxc.inputs["Factor"])
L.new(mxp.outputs[2], mxc.inputs[6]); mxc.inputs[7].default_value = (0.04, 0.005, 0.003, 1)
L.new(mxc.outputs[2], bsdf.inputs["Base Color"])
# emissiya: darz (olovrang) + adrenalin (sariq, pastki qismda dog'lar)
nz2 = N.new("ShaderNodeTexNoise"); nz2.inputs["Scale"].default_value = 18.0; L.new(tc.outputs["Object"], nz2.inputs["Vector"])
adm = mth(N, L, "MULTIPLY", mth(N, L, "MULTIPLY", maprange(N, L, nz2.outputs["Fac"], 0.6, 0.8), lower), v_adr.outputs[0])
emc = N.new("ShaderNodeMix"); emc.data_type = "RGBA"; L.new(mth(N, L, "GREATER_THAN", adm, cr), emc.inputs["Factor"])
emc.inputs[6].default_value = (1.0, 0.28, 0.05, 1); emc.inputs[7].default_value = (1.0, 0.8, 0.1, 1)
L.new(emc.outputs[2], bsdf.inputs["Emission Color"])
L.new(mth(N, L, "ADD", mth(N, L, "MULTIPLY", cr, 14.0), mth(N, L, "MULTIPLY", adm, 2.0)), bsdf.inputs["Emission Strength"])
# shifo: iliq yorqinlik (kontrast qizil)
heal_mult = mth(N, L, "ADD", 1.0, mth(N, L, "MULTIPLY", v_heal.outputs[0], 0.25))
hcol = N.new("ShaderNodeMix"); hcol.data_type = "RGBA"; hcol.blend_type = "MULTIPLY"; hcol.inputs["Factor"].default_value = 1.0
L.new(mxc.outputs[2], hcol.inputs[6]); hcol.inputs[7].default_value = (1.15, 0.95, 0.92, 1)
L.new(v_heal.outputs[0], hcol.inputs["Factor"]); L.new(hcol.outputs[2], bsdf.inputs["Base Color"])

# kalitlar
H = {n: N[n] for n in ("paral", "crack", "crack_grow", "adren", "heal")}
for f, v in ((1, 0), (F_CRACK - 1, 0), (F_CRACK, 1), (S["broken"][1], 1), (S["broken"][1] + 1, 0)): value_key(H["crack"], f, v)
for f, v in ((1, 0), (F_CRACK, 0.05), (F_CRACK + 8, 0.75), (S["heart"][1], 0.85), (S["broken"][0], 1.1), (S["broken"][1], 1.1)): value_key(H["crack_grow"], f, v)
P0 = S["paral"][0]
for f, v in ((1, 0), (P0 + 8, 0), (P0 + 30, 0.7), (P0 + 45, 1), (S["heal"][0], 1), (S["heal"][0] + 34, 0)): value_key(H["paral"], f, v)
for f, v in ((1, 0), (P0, 0), (P0 + 10, 1), (P0 + 45, 1), (S["balloon"][0], 0.4), (S["balloon"][1], 0.2), (S["heal"][0], 0.1), (S["heal"][0] + 20, 0)): value_key(H["adren"], f, v)
for f, v in ((1, 0), (S["heal"][0] + 5, 0), (S["heal"][0] + 40, 1)): value_key(H["heal"], f, v)
interp(hm.node_tree, "BEZIER")

# yurak urishi: har kadrga kalit (lub-dub)
def lubdub(ph):
    return math.exp(-((ph - 0.12) / 0.07) ** 2) + 0.55 * math.exp(-((ph - 0.36) / 0.07) ** 2)
B0, B1 = S["balloon"]; HL0 = S["heal"][0]
phase = 0.0
for f in range(1, END + 1):
    period = 19.0
    if P0 <= f < HL0: period = 13.0                  # adrenalin: tez urish
    if S["heal"][0] <= f: period = 21.0
    phase = (phase + 1.0 / period) % 1.0
    b = lubdub(phase)
    amp_base = 1.0; amp_apex = 1.0
    if P0 + 20 <= f < HL0: amp_apex = max(0.0, 1 - (f - P0 - 20) / 20)
    if HL0 <= f: amp_apex = min(1.0, (f - HL0) / 30)
    kb_base.value = b * amp_base; kb_base.keyframe_insert("value", frame=f)
    kb_apex.value = b * amp_apex * (1 - 0.6 * kb_ball.value); kb_apex.keyframe_insert("value", frame=f)
for f, v in ((1, 0), (B0 + 8, 0), (F_SHAPE - 4, 1.0), (HL0 + 4, 1.0), (HL0 + 40, 0)):
    kb_ball.value = v; kb_ball.keyframe_insert("value", frame=f)
for fc in mc._fcurves(heart.data.shape_keys.animation_data.action):
    if "balloon" in fc.data_path:
        for k in fc.keyframe_points: k.interpolation = "BEZIER"
# shishishga mos ravishda urish amplitudasini qayta hisoblash (balloon qiymati endi ma'lum)
fcb = next(fc for fc in mc._fcurves(heart.data.shape_keys.animation_data.action) if "balloon" in fc.data_path)
fca = next(fc for fc in mc._fcurves(heart.data.shape_keys.animation_data.action) if "beat_apex" in fc.data_path)
for k in fca.keyframe_points:
    k.co.y *= (1 - 0.8 * fcb.evaluate(k.co.x))
# yurak sekin aylanadi
key(hroot, 1, rot=(0, 0, -8)); key(hroot, END, rot=(0, 0, 28)); interp(hroot, "LINEAR")

# takotsubo — yapon sopol "sakkizoyoq tuzog'i" idishi (aylantirilgan profil)
def lathe(name, prof, m, seg=64):
    V, F = [], []
    n = len(prof)
    for s in range(seg):
        a = 2 * math.pi * s / seg
        for r, z in prof: V.append((r * math.cos(a), r * math.sin(a), z))
    for s in range(seg):
        s2 = (s + 1) % seg
        for i in range(n - 1):
            F.append([s * n + i, s2 * n + i, s2 * n + i + 1, s * n + i + 1])
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.update()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); me.materials.append(m)
    o.modifiers.new("sub", "SUBSURF").levels = 1
    return o
M_clay = mat("clay", (0.3, 0.14, 0.08), 0.95)
nzc = M_clay.node_tree.nodes.new("ShaderNodeTexNoise"); nzc.inputs["Scale"].default_value = 30
bpc = M_clay.node_tree.nodes.new("ShaderNodeBump"); bpc.inputs["Strength"].default_value = 0.6
M_clay.node_tree.links.new(nzc.outputs["Fac"], bpc.inputs["Height"])
M_clay.node_tree.links.new(bpc.outputs[0], M_clay.node_tree.nodes["Principled BSDF"].inputs["Normal"])
PROF = [(0.0, 0.0), (0.12, 0.005), (0.2, 0.03), (0.25, 0.09), (0.265, 0.17), (0.25, 0.25), (0.2, 0.33), (0.13, 0.4),
        (0.085, 0.45), (0.075, 0.5), (0.085, 0.54), (0.1, 0.56), (0.095, 0.575), (0.07, 0.565), (0.06, 0.5), (0.065, 0.42)]
POT_LOC = HS + Vector((0.72, 0.05, 0.55))
pot = lathe("takotsubo", PROF, M_clay); pot.location = POT_LOC
rope = bpy.data.meshes.new("rope")
bpy.ops.mesh.primitive_torus_add(major_radius=0.085, minor_radius=0.012, location=tuple(POT_LOC + Vector((0, 0, 0.47))))
rp = bpy.context.object; rp.name = "rope"; rp.data.materials.append(mat("rope", (0.55, 0.45, 0.3), 0.9)); rp.parent = None
for o in (pot, rp):
    key(o, 1, scale=(0.0001,) * 3); key(o, F_SHAPE, scale=(0.0001,) * 3); key(o, F_SHAPE + 10, scale=(1.08,) * 3); key(o, F_SHAPE + 13, scale=(1,) * 3)
    vis(o, rng("balloon"), False)
rp.location = POT_LOC + Vector((0, 0, 0.47)); key(rp, F_SHAPE, loc=tuple(POT_LOC + Vector((0, 0, 0.47 * 0.0001))))
key(rp, F_SHAPE + 10, loc=tuple(POT_LOC + Vector((0, 0, 0.47 * 1.08)))); key(rp, F_SHAPE + 13, loc=tuple(POT_LOC + Vector((0, 0, 0.47))))

# fon: suzib yurgan zarralar (bokeh), qorong'i to'q qizil
M_speck = glow_mat("speck", (1.0, 0.35, 0.25), 3.0)
rnd = random.Random(3)
items = []
for k in range(260):
    a = rnd.uniform(0, 2 * math.pi); d = rnd.uniform(1.2, 6.0)
    items.append((HS + Vector((math.cos(a) * d, math.sin(a) * d, rnd.uniform(-1.0, 3.2))), (0, 0, 0), (rnd.uniform(0.006, 0.018),) * 3))
specks = proto_mesh("specks", ico_bm(1), items, M_speck)
key(specks, 1, rot=(0, 0, 0)); key(specks, END, rot=(0, 0, 25)); interp(specks, "LINEAR")
specks.location = (0, 0, 0)
# adrenalin zarralari yurakni o'rab oladi (falaj kadri)
M_adr = glow_mat("adrenaline", (1.0, 0.75, 0.08), 0.0)
items = []
for k in range(420):
    a = rnd.uniform(0, 2 * math.pi); d = rnd.uniform(0.35, 1.3); z = rnd.uniform(-0.2, 0.9)
    items.append((Vector((math.cos(a) * d, math.sin(a) * d, z)), (0, 0, 0), (rnd.uniform(0.006, 0.016),) * 3))
adr = proto_mesh("adr_swarm", ico_bm(1), items, M_adr)
adr.location = HS + Vector((0, 0, 0.55))
key(adr, 1, rot=(0, 0, 0), scale=(2.2, 2.2, 1.6)); key(adr, P0, rot=(0, 0, 0), scale=(2.2, 2.2, 1.6))
key(adr, P0 + 45, rot=(0, 0, 160), scale=(0.62, 0.62, 0.8)); key(adr, B1, rot=(0, 0, 330), scale=(0.55, 0.55, 0.75))
for f, v in ((1, 0), (P0, 0.0), (P0 + 6, 9.0), (P0 + 45, 6.0), (B0, 2.0), (B1, 0.8)): key_em(M_adr, f, v)
vis(adr, rng("paral", "balloon"))

tick("4) QON TOMIRI")
# ======================================================================
# 4) QON TOMIRI (x = 80): ichida uchish, qon tanachalari va adrenalin
# ======================================================================
VS = Vector((80.0, 0, 1.0))
TUBE_R = 0.55; TUBE_L = 24.0
bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=TUBE_R, depth=TUBE_L, end_fill_type="NOTHING",
                                    location=tuple(VS + Vector((0, TUBE_L / 2 - 2, 0))), rotation=(R(90), 0, 0))
tube = bpy.context.object; tube.name = "vessel"
bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.mesh.subdivide(number_cuts=40); bpy.ops.mesh.flip_normals(); bpy.ops.object.mode_set(mode="OBJECT")
for p in tube.data.polygons: p.use_smooth = True
d_ = tube.modifiers.new("disp", "DISPLACE"); tx = bpy.data.textures.new("vtex", "CLOUDS"); tx.noise_scale = 0.6; d_.texture = tx; d_.strength = 0.08
M_wall = mat("vessel_wall", (0.55, 0.06, 0.05), 0.3, sss=0.4, coat=0.8)
Nw = M_wall.node_tree.nodes; Lw = M_wall.node_tree.links
nzw = Nw.new("ShaderNodeTexNoise"); nzw.inputs["Scale"].default_value = 6; nzw.inputs["Detail"].default_value = 8
bpw = Nw.new("ShaderNodeBump"); bpw.inputs["Strength"].default_value = 0.4
Lw.new(nzw.outputs["Fac"], bpw.inputs["Height"]); Lw.new(bpw.outputs[0], Nw["Principled BSDF"].inputs["Normal"])
crw = Nw.new("ShaderNodeValToRGB"); crw.color_ramp.elements[0].color = (0.35, 0.03, 0.03, 1); crw.color_ramp.elements[1].color = (0.75, 0.15, 0.12, 1)
Lw.new(nzw.outputs["Fac"], crw.inputs[0]); Lw.new(crw.outputs[0], Nw["Principled BSDF"].inputs["Base Color"])
tube.data.materials.append(M_wall)
# qon tanachalari: ikki tomoni botiq disk (aylantirilgan profil)
def rbc_bm():
    prof = [(0.0, 0.18), (0.35, 0.22), (0.7, 0.36), (0.92, 0.3), (1.0, 0.0), (0.92, -0.3), (0.7, -0.36), (0.35, -0.22), (0.0, -0.18)]
    bm = bmesh.new(); seg = 24; rings = []
    for s in range(seg):
        a = 2 * math.pi * s / seg
        rings.append([bm.verts.new((r * math.cos(a), r * math.sin(a), z)) for r, z in prof])
    for s in range(seg):
        r1, r2 = rings[s], rings[(s + 1) % seg]
        for i in range(len(prof) - 1):
            bm.faces.new((r1[i], r2[i], r2[i + 1], r1[i + 1]))
    bm.verts.index_update(); return bm
M_rbc = mat("rbc", (0.6, 0.02, 0.02), 0.35, sss=0.5, coat=0.5)
items = []
for k in range(330):
    a = rnd.uniform(0, 2 * math.pi); d = math.sqrt(rnd.uniform(0, 1)) * (TUBE_R - 0.12)
    items.append((Vector((math.cos(a) * d, rnd.uniform(-2, TUBE_L + 4), math.sin(a) * d)),
                  (rnd.uniform(0, 6.3), rnd.uniform(0, 6.3), rnd.uniform(0, 6.3)), (0.075,) * 3))
rbc = proto_mesh("rbc", rbc_bm(), items, M_rbc)
V0, V1 = S["vessel"]
key(rbc, V0, loc=tuple(VS + Vector((0, -3, 0)))); key(rbc, V1 + 1, loc=tuple(VS + Vector((0, -0.8, 0)))); interp(rbc, "LINEAR")
M_adr2 = glow_mat("adrenaline2", (1.0, 0.72, 0.06), 0.0)
items = []
for k in range(500):
    a = rnd.uniform(0, 2 * math.pi); d = math.sqrt(rnd.uniform(0, 1)) * (TUBE_R - 0.08)
    items.append((Vector((math.cos(a) * d, rnd.uniform(2, TUBE_L + 20), math.sin(a) * d)), (0, 0, 0), (rnd.uniform(0.01, 0.022),) * 3))
adr2 = proto_mesh("adr_flood", ico_bm(1), items, M_adr2)
key(adr2, V0, loc=tuple(VS + Vector((0, 8, 0)))); key(adr2, V1 + 1, loc=tuple(VS + Vector((0, -14, 0)))); interp(adr2, "LINEAR")
for f, v in ((1, 0), (V0, 2.0), (V0 + 14, 10.0), (V1, 12.0)): key_em(M_adr2, f, v)
for o in (tube, rbc, adr2): vis(o, rng("vessel"), False)

tick("5) KAMERALAR")
# ======================================================================
# 5) KAMERALAR
# ======================================================================
CAMS = {}
def shot_cam(name, *a, **k):
    c = camera("cam_" + name, *a, **k); CAMS[name] = c; return c
def cam_path(c, pairs):
    for f, loc in pairs: key(c, f, loc=tuple(loc))

# 1 ilgak: past burchak 16 mm, crash zoom + silkinish
f0, f1 = S["hook"]
c = shot_cam("hook", (0, 0, 0), kchestF, 14, 2.8)
cam_path(c, [(1, P_MID + Vector((0.55, -2.2, 0.28))), (7, P_MID + Vector((0.32, -1.15, 0.42))), (f1 + 1, P_MID + Vector((0.28, -1.0, 0.45)))])
interp(c, "BEZIER", "location", "EASE_OUT")
lens_keys(c, [(1, 14), (7, 20), (f1 + 1, 22)])
shake(c, 6, f1 + 1, 0.035, seed=2)
# 2 yig'i: yuzga yaqin plan 75 mm, f/1.8, push-in
f0, f1 = S["cry"]
hp = world_pos(kface, f0 + 18)
c = shot_cam("cry", (0, 0, 0), kface, 75, 1.8)
dirc = Vector((math.cos(R(100 - 90 - 25)), math.sin(R(100 - 90 - 25)), 0))   # ayolning old tomoni (+X ga yaqin)
cam_path(c, [(f0, hp + Vector((1.35, -0.55, -0.02))), (f1 + 1, hp + Vector((1.05, -0.42, -0.0)))])
# 3 yolg'iz: divan orqasidan keng plan, yon tomonga dolly
f0, f1 = S["alone"]
t_alone = empty("t_alone", tuple(P_WIN + Vector((0, 0, 1.25))))
c = shot_cam("alone", (0, 0, 0), t_alone, 22, 4.0)
cam_path(c, [(f0, Vector((1.75, 1.55, 1.55))), (f1 + 1, Vector((1.65, 0.75, 1.45)))])
# 6 telefon: o'rta plan, yon tomondan dolly, "zarba"da silkinish + crash-in
f0, f1 = S["phone"]
t_ph = empty("t_phone"); key(t_ph, f0, loc=tuple(P_MID + Vector((0, 0, 1.45)))); key(t_ph, F_HIT, loc=tuple(P_MID + Vector((0, 0, 1.45))))
key(t_ph, F_HIT + 14, loc=tuple(P_MID + Vector((0, 0.05, 1.1)))); key(t_ph, f1 + 1, loc=tuple(P_MID + Vector((0, 0.05, 1.05))))
c = shot_cam("phone", (0, 0, 0), t_ph, 35, 2.8)
cam_path(c, [(f0, P_MID + Vector((1.25, -1.25, 1.5))), (F_HIT, P_MID + Vector((0.95, -1.35, 1.45))),
             (F_HIT + 5, P_MID + Vector((0.95, -1.5, 1.25))), (f1 + 1, P_MID + Vector((0.9, -1.45, 1.1)))])
lens_keys(c, [(f0, 35), (F_HIT, 35), (F_HIT + 5, 28)])
shake(c, F_HIT, F_HIT + 22, 0.03, seed=5)
# 10 infarkt: past burchak keng ob'ektiv, dolly-in, silkinish
f0, f1 = S["infarct"]
c = shot_cam("infarct", (0, 0, 0), kchestF, 16, 3.2)
cam_path(c, [(f0, P_MID + Vector((-0.55, -1.8, 0.3))), (f1 + 1, P_MID + Vector((-0.35, -1.05, 0.42)))])
shake(c, f0 + 28, f1 + 1, 0.022, seed=7, decay=False)
# 11 nafas: yuzga yaqin plan, qo'lda silkinish
f0, f1 = S["breath"]
hp = world_pos(kface, f0 + 25)
c = shot_cam("breath", (0, 0, 0), kface, 55, 2.0)
cam_path(c, [(f0, hp + Vector((0.3, -0.8, -0.42))), (f1 + 1, hp + Vector((0.22, -0.66, -0.36)))])
shake(c, f0, f1 + 1, 0.012, seed=9, decay=False)
# 13 yengillik: past burchakdan crane, quyoshli deraza
f0, f1 = S["relief"]
hp = world_pos(kface, f0 + 20)
c = shot_cam("relief", (0, 0, 0), kface, 26, 2.8)
cam_path(c, [(f0, P_WIN + Vector((0.95, -1.35, 0.45))), (f1 + 1, P_WIN + Vector((0.85, -1.15, 1.25)))])

# yurak kadrlari
HC = HS + Vector((0, 0, 0.55 + 0.42))
t_h = empty("t_heart", tuple(HC))
# 4 yurak: push-in, "shikastlanishi"da crash zoom
f0, f1 = S["heart"]
c = shot_cam("heart", (0, 0, 0), t_h, 50, 4.0)
cam_path(c, [(f0, HC + Vector((0.2, -4.2, 0.35))), (F_CRACK, HC + Vector((0.12, -2.7, 0.2))),
             (F_CRACK + 5, HC + Vector((0.08, -1.75, 0.1))), (f1 + 1, HC + Vector((0.06, -1.6, 0.08)))])
shake(c, F_CRACK, F_CRACK + 18, 0.05, seed=3)
# 5 singan: aylanma
f0, f1 = S["broken"]
c = shot_cam("broken", (0, 0, 0), t_h, 40, 3.2)
for i, f in enumerate(range(f0, f1 + 2, 6)):
    a = R(-120 + 70 * (f - f0) / (f1 + 1 - f0)); rr = 2.0 - 0.3 * (f - f0) / (f1 + 1 - f0)
    key(c, f, loc=tuple(HC + Vector((math.cos(a) * rr, math.sin(a) * rr, 0.5 - 0.35 * (f - f0) / (f1 - f0)))))
# 8 falaj: pastdan 3/4, sekin push
f0, f1 = S["paral"]
t_p = empty("t_paral", tuple(HC + Vector((0, 0, -0.15))))
c = shot_cam("paral", (0, 0, 0), t_p, 32, 3.5)
cam_path(c, [(f0, HC + Vector((1.5, -2.2, -0.75))), (f1 + 1, HC + Vector((1.0, -1.6, -0.55)))])
# 9 shishish: old tomondan, keyin orqaga va idishni ko'rsatish
f0, f1 = S["balloon"]
t_b = empty("t_ball"); key(t_b, f0, loc=tuple(HC + Vector((0, 0, -0.15)))); key(t_b, F_SHAPE - 2, loc=tuple(HC + Vector((0, 0, -0.15))))
key(t_b, F_SHAPE + 10, loc=tuple(HC + Vector((0.36, 0.0, -0.2)))); interp(t_b, "BEZIER", "location", "EASE_IN_OUT")
c = shot_cam("balloon", (0, 0, 0), t_b, 38, 5.6)
lens_keys(c, [(f0, 38), (F_SHAPE - 2, 38), (F_SHAPE + 10, 26)])
cam_path(c, [(f0, HC + Vector((-0.35, -1.65, -0.1))), (F_SHAPE - 2, HC + Vector((-0.25, -1.55, -0.05))),
             (F_SHAPE + 10, HC + Vector((0.36, -2.85, 0.15))), (f1 + 1, HC + Vector((0.36, -2.7, 0.12)))])
# 12 shifo: teskari aylanma, iliq
f0, f1 = S["heal"]
c = shot_cam("heal", (0, 0, 0), t_h, 42, 3.5)
for f in range(f0, f1 + 2, 6):
    a = R(-50 - 45 * (f - f0) / (f1 + 1 - f0))
    key(c, f, loc=tuple(HC + Vector((math.cos(a) * 1.9, math.sin(a) * 1.9, -0.25 + 0.4 * (f - f0) / (f1 - f0)))))
# 7 tomir ichida uchish
f0, f1 = S["vessel"]
t_v = empty("t_vessel")
key(t_v, f0, loc=tuple(VS + Vector((0.05, 6, 0.0)))); key(t_v, f1 + 1, loc=tuple(VS + Vector((-0.05, 14, 0.05)))); interp(t_v, "LINEAR")
c = shot_cam("vessel", (0, 0, 0), t_v, 16, 2.8, focus=1.4)
cam_path(c, [(f0, VS + Vector((0.12, 0.0, -0.08))), (f1 + 1, VS + Vector((-0.1, 7.5, 0.1)))]); interp(c, "LINEAR", "location")
shake(c, f0, f1 + 1, 0.012, seed=11, decay=False)
vlight = light("vessel_light", (0, 0.4, 0.15), 0.1, (1.0, 0.85, 0.75), lights_for(rng("vessel"), 25), parent=c, kind="POINT")
vlight2 = light("vessel_glow", (0, 3.0, 0), 0.3, (1.0, 0.7, 0.15), lights_for(rng("vessel"), 60), parent=c, kind="POINT")

for f, n in SHOTS:
    sc.timeline_markers.new(n, frame=f).camera = CAMS[n]
sc.camera = CAMS["hook"]
for cname in ("hook", "infarct", "breath", "relief", "cry", "phone"):
    interp(CAMS[cname], "BEZIER", "location", "EASE_IN_OUT") if cname in ("cry", "relief") else None

tick("6) YORUG'LIK")
# ======================================================================
# 6) YORUG'LIK
# ======================================================================
w = bpy.data.worlds.new("world"); sc.world = w; w.use_nodes = True
Nw = w.node_tree.nodes; Lw = w.node_tree.links
tcw = Nw.new("ShaderNodeTexCoord"); mpw = Nw.new("ShaderNodeMapping"); mpw.inputs["Rotation"].default_value = (0, 0, R(-90))
Lw.new(tcw.outputs["Generated"], mpw.inputs[0])
env1 = Nw.new("ShaderNodeTexEnvironment"); env1.image = bpy.data.images.load(PH + "kloofendal_48d_partly_cloudy_puresky.hdr")
Lw.new(mpw.outputs[0], env1.inputs[0])
wm = Nw.new("ShaderNodeMix"); wm.data_type = "RGBA"; Lw.new(env1.outputs[0], wm.inputs[6]); wm.inputs[7].default_value = (0.012, 0.002, 0.002, 1)
bg = Nw["Background"]; Lw.new(wm.outputs[2], bg.inputs[0])
for f, n in SHOTS:
    dark = n in ("heart", "broken", "paral", "balloon", "heal", "vessel")
    bg.inputs[1].default_value = 1.0; bg.inputs[1].keyframe_insert("default_value", frame=f)
    wm.inputs["Factor"].default_value = 1.0 if dark else 0.0; wm.inputs["Factor"].keyframe_insert("default_value", frame=f)
interp(w.node_tree, "CONSTANT")

# mehmonxona: deraza (kayfiyatga qarab rang), ichki chiroq, quyosh (faqat oxirida)
COOL = (0.7, 0.8, 1.0); WARM = (1.0, 0.85, 0.65)
win = light("win", (-2.3, 0.0, 1.55), 1.4, COOL, lights_for(ROOM_SHOTS, 260)); win.rotation_euler = (0, R(-90), 0)
lamp = light("lamp", (1.2, 0.2, 2.55), 0.8, (1, 0.8, 0.55), lights_for(ROOM_SHOTS, 90))
for f, n in SHOTS:
    col = WARM if n == "relief" else ((1.0, 0.92, 0.85) if n in ("hook", "infarct", "breath", "phone") else COOL)
    win.data.color = col; win.data.keyframe_insert("color", frame=f)
    key_em(M_winsky, f, 4.0 if n == "relief" else 2.2)
interp(win.data, "CONSTANT"); interp(M_winsky.node_tree, "CONSTANT")
for f, e in ((S["alone"][0], 140), (S["alone"][1] + 1, 0), (S["cry"][0], 60), (S["cry"][1] + 1, 0)):
    lamp.data.energy = e; lamp.data.keyframe_insert("energy", frame=f)
lamp.data.energy = 90; lamp.data.keyframe_insert("energy", frame=S["phone"][0])
interp(lamp.data, "CONSTANT")
sun = light("sun", (0, 0, 5), 0, (1.0, 0.88, 0.7), lights_for(rng("relief"), 6.0), kind="SUN")
sun.rotation_euler = Vector((1.0, -0.15, -0.55)).normalized().to_track_quat("-Z", "Y").to_euler()
sun.data.angle = R(1.5)
# yuz uchun yumshoq to'ldiruvchi yorug'lik
light("face_fill", tuple(P_MID + Vector((0.9, -1.6, 1.9))), 1.0, (1.0, 0.9, 0.8), lights_for(rng("hook", "phone", "infarct", "breath"), 70), target=kface)
light("rim", tuple(P_MID + Vector((-0.8, 1.6, 2.1))), 0.8, (0.8, 0.85, 1.0), lights_for(rng("hook", "phone", "infarct", "breath"), 90), target=kface)
light("cry_fill", tuple(P_WIN + Vector((1.3, -1.0, 1.7))), 0.8, (0.8, 0.85, 1.0), lights_for(rng("cry"), 35), target=kface)
light("relief_fill", tuple(P_WIN + Vector((1.2, -1.2, 1.2))), 1.0, (1.0, 0.85, 0.7), lights_for(rng("relief"), 25), target=kface)
# ko'krakdagi qizil "urish" (infarkt kadrlari, ilgak)
chest_l = light("chest_pulse", (0, 0, 0), 0.05, (1.0, 0.08, 0.04), [(1, 0)], parent=kchestF, kind="POINT")
chest_l.location = (0, 0.06, 0.0)
for f in range(1, END + 1):
    on = any(a <= f <= b for a, b in rng("hook", "infarct"))
    ph_ = ((f % 17) / 17.0)
    chest_l.data.energy = (14 * lubdub(ph_) + 1.0) if on else 0
    chest_l.data.keyframe_insert("energy", frame=f)

# yurak: studiya yorug'ligi
HK = lambda e: lights_for(HEART_SHOTS, e)
hkey = light("h_key", tuple(HC + Vector((-1.8, -2.2, 1.6))), 1.6, (1.0, 0.9, 0.82), HK(260), target=t_h)
hrim = light("h_rim", tuple(HC + Vector((1.8, 1.8, 1.2))), 1.2, (0.55, 0.65, 1.0), HK(320), target=t_h)
hfill = light("h_fill", tuple(HC + Vector((1.8, -1.6, -0.9))), 1.4, (1.0, 0.4, 0.3), HK(90), target=t_h)
hback = light("h_back", tuple(HC + Vector((-1.2, 2.2, -0.2))), 1.2, (1.0, 0.25, 0.15), HK(200), target=t_h)
for f, e in ((S["paral"][0], 200), (S["balloon"][0], 220), (S["heal"][0], 380), (S["heal"][1] + 1, 0)):
    hkey.data.energy = e; hkey.data.keyframe_insert("energy", frame=f)
for f, col in ((1, (1.0, 0.9, 0.82)), (S["paral"][0], (0.85, 0.9, 1.0)), (S["heal"][0], (1.0, 0.82, 0.6))):
    hkey.data.color = col; hkey.data.keyframe_insert("color", frame=f)
interp(hkey.data, "CONSTANT")
crack_l = light("crack_light", tuple(HC + Vector((0, -0.35, 0))), 0.1, (1.0, 0.35, 0.08),
                [(1, 0), (F_CRACK, 0), (F_CRACK + 1, 200), (F_CRACK + 10, 40), (S["broken"][1] + 1, 0)], kind="POINT")
for f in range(S["broken"][0], S["broken"][1] + 1, 3):
    crack_l.data.energy = 30 + 25 * lubdub(((f * 1.0) % 19) / 19); crack_l.data.keyframe_insert("energy", frame=f)
interp(crack_l.data, "CONSTANT")
adr_l = light("adr_light", tuple(HC + Vector((0.6, -0.6, -0.3))), 0.2, (1.0, 0.75, 0.15),
              [(1, 0), (S["paral"][0], 60), (S["balloon"][0], 25), (S["balloon"][1] + 1, 0)], kind="POINT")

tick("7) RENDER")
# ======================================================================
# 7) RENDER
# ======================================================================
r = sc.render
r.engine = "CYCLES"; sc.cycles.device = "CPU"
sc.cycles.samples = int(os.environ.get("SAMPLES", 10)); sc.cycles.use_adaptive_sampling = True
sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5; sc.cycles.transparent_max_bounces = 8
sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
r.use_motion_blur = True; r.motion_blur_shutter = 0.5; r.motion_blur_position = "START"
r.resolution_x, r.resolution_y = 1080, 1920; r.resolution_percentage = int(os.environ.get("PCT", 50))
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Punchy"; sc.view_settings.exposure = -0.1
r.image_settings.file_format = "PNG"; r.filepath = OUT
r.use_persistent_data = True
r.use_overwrite = False; r.use_placeholder = True
sc.frame_set(1)
tick("tayyor")

if os.environ.get("SAVE"):
    bpy.ops.wm.save_as_mainfile(filepath=os.environ["SAVE"])
if "--render" in sys.argv:
    fs = os.environ.get("FRAMES")
    if fs:
        for f in map(int, fs.split(",")):
            sc.frame_set(f); r.filepath = f"{OUT}test_{f:04d}.png"; r.use_overwrite = True; bpy.ops.render.render(write_still=True)
            tick(f"kadr {f}")
    else:
        a, b_ = map(int, os.environ.get("RANGE", f"1,{END}").split(","))
        sc.frame_start, sc.frame_end = a, b_
        bpy.ops.render.render(animation=True)
