# Sovuqda tish taqillashi — Zack D. Films uslubida 31.9 s video (765 kadr, 24 fps, 9:16).
# Asos: zack_test/scene3.py + mixchar.py; yordamchilar titroq/helpers.py (dengiz.py dan), egri chiziq/miya: burish/parts.py.
# Kadr rejasi: STORYBOARD.md. Assetlar: zack_test/tools/get_titroq.sh (+ gltf-transform copy bosh suyagi uchun, CLAUDE.md)
# Render: OUT=/tmp/claude-0/frames/ SAMPLES=8 PCT=40 python -I zack_test/titroq/titroq.py --render
# Sinov:  FRAMES=20,60,95,130,180 PCT=30 OUT=/tmp/claude-0/test/ ... --render
import bpy, math, sys, os, random, bmesh, json
HERE = os.path.dirname(os.path.abspath(__file__))
ZT = os.path.dirname(HERE)
sys.path.insert(0, ZT); sys.path.insert(0, os.path.join(ZT, "burish"))
from mathutils import Vector, Matrix, Euler, Quaternion
import mixchar as mc

R = math.radians
OUT = os.environ.get("OUT", "/tmp/claude-0/frames/")
PH = os.environ.get("PH_DIR", "/tmp/claude-0/assets/ph/")
BK = os.environ.get("BK_DIR", "/tmp/claude-0/assets/bk/")
random.seed(11)
bpy.ops.wm.read_factory_settings(use_empty=True)
import parts as P
P.VIEWPORT_OFF = True
sc = bpy.context.scene
sc.render.fps = 24
END = 765
sc.frame_start, sc.frame_end = 1, END
exec(open(os.path.join(HERE, "helpers.py")).read())

# ---------------- kadrlar (ovoz so'zlariga bog'langan: kadr = round(t*24)+1, STORYBOARD.md) ----------------
SHOTS = [(1, "hook"), (39, "shiver"), (77, "face"), (113, "teeth"), (151, "alarm"), (207, "thermo"), (276, "brain"),
         (331, "fibers"), (405, "heat"), (469, "gym"), (528, "jaw"), (578, "jaw2"), (628, "hit"), (666, "hit2"), (701, "final")]
S = {}
for i, (f, n) in enumerate(SHOTS):
    S[n] = (f, (SHOTS[i + 1][0] - 1) if i + 1 < len(SHOTS) else END)
def rng(*names): return [S[n] for n in names]
STN = ("hook", "shiver", "face", "thermo", "final")
XRN = ("alarm", "brain", "heat", "jaw", "jaw2")
MTN = ("teeth", "hit", "hit2")
FBN = ("fibers",)
GYN = ("gym",)
STR = rng(*STN); XR = rng(*XRN); MTR = rng(*MTN); FBR = rng(*FBN); GYR = rng(*GYN)
F_XAVF = 241        # "xavfli" (10.0 s)
F_MIYA = 285        # "miyangiz" (11.82 s)
F_ISSIQ = 437       # "issiqlik" (18.16 s)
F_JAG = 528         # "jag'" (21.96 s)
F_TEZ = 591         # "tezroq" (24.58 s)
F_URIL = 691        # "urilib" (28.74 s)
F_TAQ = 733         # "taqillashini" (30.5 s)

# ======================================================================
# 1) QORLI PARK (tun): qor qoplami, archalar, fonar, skameyka, yog'ayotgan qor (GN)
# ======================================================================
street = []
def S_(o): street.append(o); return o
snow_m = pbr("snow", "snow_02", 0.5, tint=(0.92, 0.96, 1.05))
_b = snow_m.node_tree.nodes["Principled BSDF"]; _b.inputs["Subsurface Weight"].default_value = 0.25
_b.inputs["Subsurface Scale"].default_value = 0.02
ground = S_(plane("ground", (90, 90), (0, 0, 0), snow_m))
bpy.context.view_layer.objects.active = ground
_s = ground.modifiers.new("sub", "SUBSURF"); _s.subdivision_type = "SIMPLE"; _s.levels = 2; _s.render_levels = 7
_tx = bpy.data.textures.new("snow_bumps", "CLOUDS"); _tx.noise_scale = 1.4
_d = ground.modifiers.new("bumps", "DISPLACE"); _d.texture = _tx; _d.strength = 0.07; _d.mid_level = 0.55; _d.texture_coords = "GLOBAL"
for p in ground.data.polygons: p.use_smooth = True

def ph_model(name, loc, rot_z=0.0, scale=1.0):
    g = import_gltf(f"{PH}{name}/{name}.gltf", loc, rot_z, scale)
    for o in [g] + list(g.children_recursive): S_(o)
    return g
LAMP = V(-1.15, 0.75, 0)
ph_model("street_lamp_01", tuple(LAMP), rot_z=90)
BENCH = V(1.0, 1.5, 0)
ph_model("painted_wooden_bench", tuple(BENCH), rot_z=180)
snowcap_m = mat("snowcap", (0.9, 0.93, 1.0), 0.6, sss=0.3)
S_(box("bench_snow", (1.1, 0.42, 0.035), tuple(BENCH + V(0, 0, 0.47)), snowcap_m, bevel=0.015))
# archalar: paketdagi 3 xil archaning nusxalari (mesh ulashiladi)
_before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=f"{PH}fir_tree_01/fir_tree_01.gltf")
firs = [o for o in bpy.data.objects if o not in _before and o.type == "MESH"]
fir_src = []
for o in firs:
    bpy.context.view_layer.update()
    c = sum((o.matrix_world @ Vector(b) for b in o.bound_box), Vector()) / 8
    fir_src.append((o, Vector((c.x, c.y, 0))))
TREES = [(-3.5, 4.5), (3.8, 5.5), (-6.5, 1.0), (6.0, 0.5), (-2.0, 9.0), (1.5, 8.0), (-8.5, 7.0), (8.0, 8.5), (-5.0, -3.0),
         (5.5, -4.0), (-10, -1), (10, -1.5), (0.5, 14), (-4, 15), (6, 15), (-12, 10), (12, 11), (-7, -9), (8, -10), (-14, 3)]
rr = random.Random(3)
for i, (x, y) in enumerate(TREES):
    src, c = fir_src[i % len(fir_src)]
    t = src.copy(); sc.collection.objects.link(t); t.parent = None
    s_ = rr.uniform(0.32, 0.5)
    t.matrix_world = Matrix.Translation(Vector((x, y, -0.05))) @ Matrix.Rotation(R(rr.uniform(0, 360)), 4, "Z") @ Matrix.Scale(s_, 4) @ Matrix.Translation(-c) @ src.matrix_world
    S_(t)
for o in firs: bpy.data.objects.remove(o, do_unlink=True)
for o in [o for o in bpy.data.objects if o not in _before and o.type == "EMPTY" and not o.children]:
    bpy.data.objects.remove(o, do_unlink=True)
# yog'ayotgan qor: har zarra butun video davomida bir marta tushadi (aylantirilmaydi, CLAUDE.md)
def snowfall(name, center, half, H, speed, count, r=0.007):
    ng = bpy.data.node_groups.new(name, "GeometryNodeTree"); I = ng.interface
    I.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    I.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N = ng.nodes; L = ng.links; go = N.new("NodeGroupOutput")
    pts = N.new("GeometryNodePoints"); pts.inputs["Count"].default_value = count
    rv = N.new("FunctionNodeRandomValue"); rv.data_type = "FLOAT_VECTOR"
    top = H + speed * (END / 24.0 + 1)
    rv.inputs["Min"].default_value = (-half, -half, 0.0); rv.inputs["Max"].default_value = (half, half, top)
    L.new(rv.outputs["Value"], pts.inputs["Position"])
    st = N.new("GeometryNodeInputSceneTime")
    fall = P.math_n(N, L, "MULTIPLY", st.outputs["Seconds"], -speed)
    idx = N.new("GeometryNodeInputIndex")
    ph = P.math_n(N, L, "MULTIPLY", idx.outputs[0], 0.37)
    sway = P.math_n(N, L, "MULTIPLY", P.math_n(N, L, "SINE", P.math_n(N, L, "ADD", P.math_n(N, L, "MULTIPLY", st.outputs["Seconds"], 1.3), ph)), 0.12)
    wind = P.math_n(N, L, "MULTIPLY", st.outputs["Seconds"], 0.35)
    cv = N.new("ShaderNodeCombineXYZ"); L.new(P.math_n(N, L, "ADD", sway, wind), cv.inputs[0]); L.new(fall, cv.inputs[2])
    sp = N.new("GeometryNodeSetPosition"); L.new(pts.outputs[0], sp.inputs["Geometry"]); L.new(cv.outputs[0], sp.inputs["Offset"])
    ico = N.new("GeometryNodeMeshIcoSphere"); ico.inputs["Radius"].default_value = r; ico.inputs["Subdivisions"].default_value = 1
    rs = N.new("FunctionNodeRandomValue"); rs.data_type = "FLOAT"; rs.inputs["Min"].default_value = 0.5; rs.inputs["Max"].default_value = 1.5
    iop = N.new("GeometryNodeInstanceOnPoints"); L.new(sp.outputs[0], iop.inputs["Points"]); L.new(ico.outputs["Mesh"], iop.inputs["Instance"])
    L.new(rs.outputs["Value"], iop.inputs["Scale"])
    sm = N.new("GeometryNodeSetMaterial"); sm.inputs["Material"].default_value = mat(name + "_m", (0.95, 0.97, 1.0), 0.5, emit=0.25, sss=0.5)
    L.new(iop.outputs[0], sm.inputs["Geometry"]); L.new(sm.outputs[0], go.inputs[0])
    me = bpy.data.meshes.new(name); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    o.location = center; md = o.modifiers.new("gn", "NODES"); md.node_group = ng      # t=0 da z = 0..top, har zarra pastga
    return o
snow = S_(snowfall("snowfall", (0, -1.0, 0), 8.0, 7.0, 0.85, 26000))

# ======================================================================
# 2) MEGAN: o'zini quchoqlab titraydi (Standing_Idle + IK + qo'shimcha titroq), sport zalida Jumping_Jacks
# ======================================================================
mroot, meg, mmeshes = mc.load_character("meg", "Megan.fbx"); sc.render.fps = 24
soften(mmeshes, 0.5)
IDLE = A_("Breathing_Idle.fbx"); JJ = A_("Jumping_Jacks.fbx")
strip(meg, IDLE, 1, repeat=span(IDLE, END + 10))
G0, G1 = S["gym"]
strip(meg, JJ, G0 - 6, repeat=span(JJ, G1 - G0 + 14), speed=1.15, bi=4, bo=4)
sc.frame_set(1); bpy.context.view_layer.update()
headE = child_of_bone("meg_head", meg, "Head")
hipsE = child_of_bone("meg_hips", meg, "Hips")
sp2E = child_of_bone("meg_sp2", meg, "Spine2")
faceT = empty("faceT", (0.0, 0.075, 0.12), headE)          # ko'zlar orasi/burun (Head: X chap, Y tepa, Z old)
mouthT = empty("mouthT", (0.0, 0.02, 0.13), headE)
# o'zini quchoqlash: bilaklar (ForeArm uchi) qarama-qarshi yelkaga, IK nishonlari ko'krak (Spine2) fazosida
def bone_world(b, f=1):
    sc.frame_set(f); bpy.context.view_layer.update()
    l_, q_, _ = (meg.matrix_world @ meg.pose.bones["mixamorig:" + b].matrix).decompose()   # masshtab (0.01) olib tashlanadi
    return Matrix.LocRotScale(l_, q_, None)
HUG = {"Left": Vector((-0.17, -0.12, 1.22)), "Right": Vector((0.17, -0.075, 1.16))}   # dunyoda (yuz -Y, qahramon chapi +X)
POLE = {"Left": Vector((0.45, -0.25, 0.85)), "Right": Vector((-0.45, -0.2, 0.85))}
M2 = bone_world("Spine2").inverted()
ik_cons = []
for side in ("Left", "Right"):
    tgt = empty(f"hug_{side}", tuple(M2 @ HUG[side]), sp2E)
    pole = empty(f"pole_{side}", tuple(M2 @ POLE[side]), sp2E)
    for f in range(1, END + 1, 3):                                  # ishqalash: yuqoriga-pastga
        tgt.location = (M2 @ (HUG[side] + Vector((0, 0, 0.025 * math.sin(f * 0.55 + (0 if side == "Left" else 1.6)))))); tgt.keyframe_insert("location", frame=f)
    ik = meg.pose.bones[f"mixamorig:{side}ForeArm"].constraints.new("IK")
    ik.target = tgt; ik.chain_count = 2; ik.use_tail = True
    ik.pole_target = pole; ik.pole_angle = R(float(os.environ.get("POLE_A", -90)))
    ik_cons.append(ik)
    for f, v in ((1, 1.0), (G0 - 7, 1.0), (G0 - 2, 0.0), (G1 + 1, 0.0), (G1 + 3, 1.0)):
        ik.influence = v; ik.keyframe_insert("influence", frame=f)
# titroq: Spine/Neck/Head ga har kadr tasodifiy burilish (alohida harakat, NLA COMBINE) + egilgan "sovuq" holat
def shiver_action():
    a = bpy.data.actions.new("shiver"); a.use_fake_user = True
    meg.animation_data.action = a
    rnd = random.Random(5)
    BONES = {"Spine": 1.2, "Spine1": 1.6, "Spine2": 1.6, "Neck": 2.0, "Head": 2.4, "LeftShoulder": 2.5, "RightShoulder": 2.5}
    HUNCH = {"Spine": 3.0, "Spine1": 4.0, "Spine2": 4.0, "Neck": 3.0, "Head": 6.0, "LeftShoulder": 0.0, "RightShoulder": 0.0}
    for f in range(1, END + 2):
        amp = 0.0 if G0 - 4 <= f <= G1 + 2 else (1.6 if f >= S["final"][0] else 1.0)
        hunch = 0.0 if G0 - 4 <= f <= G1 + 2 else 1.0
        for b, k in BONES.items():
            pb = meg.pose.bones["mixamorig:" + b]; pb.rotation_mode = "QUATERNION"
            q = Quaternion((1, 0, 0), R(HUNCH[b] * hunch + amp * k * rnd.uniform(-1, 1))) @ \
                Quaternion((0, 0, 1), R(amp * k * rnd.uniform(-1, 1))) @ Quaternion((0, 1, 0), R(amp * k * 0.6 * rnd.uniform(-1, 1)))
            pb.rotation_quaternion = q; pb.keyframe_insert("rotation_quaternion", frame=f)
    meg.animation_data.action = None
    return a
SHV = shiver_action()
tr_ = meg.animation_data.nla_tracks.new(); tr_.name = "shiver"
ss_ = tr_.strips.new("shiver", 1, SHV)
if SHV.slots: ss_.action_slot = SHV.slots[0]
ss_.blend_type = "COMBINE"; ss_.extrapolation = "HOLD"
# butun tana (root) titrashi — kichik siljish
for f in range(1, END + 2):
    a_ = 0.0 if G0 - 4 <= f <= G1 + 2 else 0.0025
    mroot.location = (random.uniform(-a_, a_), random.uniform(-a_, a_), 0); mroot.keyframe_insert("location", frame=f)
# og'izdan bug' (nafas): shaffof bulutchalar
breath_m = bpy.data.materials.new("breath"); breath_m.use_nodes = True
_N = breath_m.node_tree.nodes; _L = breath_m.node_tree.links; _bb = _N["Principled BSDF"]
_bb.inputs["Base Color"].default_value = (0.9, 0.93, 1.0, 1); _bb.inputs["Roughness"].default_value = 1.0
_tc = _N.new("ShaderNodeTexCoord"); _nz = _N.new("ShaderNodeTexNoise"); _nz.inputs["Scale"].default_value = 3.0; _nz.inputs["Detail"].default_value = 6
_L.new(_tc.outputs["Object"], _nz.inputs["Vector"])
_lw = _N.new("ShaderNodeLayerWeight"); _lw.inputs["Blend"].default_value = 0.5
_ba = value_node(breath_m, "a", 0.5)
_al = P.math_n(_N, _L, "MULTIPLY", P.math_n(_N, _L, "MULTIPLY", P.math_n(_N, _L, "POWER", _nz.outputs["Fac"], 2.2), P.math_n(_N, _L, "SUBTRACT", 1.0, _lw.outputs["Facing"])), _ba)
_L.new(P.math_n(_N, _L, "MULTIPLY", _al, 1.6, clamp=True), _bb.inputs["Alpha"])
puffs = []
BREATH_F = list(range(30, 150, 28)) + list(range(700, 766, 22))
for i, f0 in enumerate(BREATH_F):
    m_ = breath_m.copy(); m_.name = f"breath{i}"
    p_ = sphere(f"puff{i}", 0.05, (0, 0, 0), m_, sub=3)
    sc.frame_set(f0); bpy.context.view_layer.update()
    mw = headE.matrix_world; mp = mouthT.matrix_world.translation.copy()
    fwd = Vector(mw.col[2][:3]).normalized(); up = Vector((0, 0, 1))
    for f, t_ in ((f0 - 1, None), (f0, 0.0), (f0 + 8, 0.35), (f0 + 22, 1.0)):
        if t_ is None:
            key(p_, f, loc=tuple(mp), scale=0.01); val_key(m_, "a", f, 0.0); continue
        key(p_, f, loc=tuple(mp + fwd * (0.02 + 0.28 * t_) + up * (0.05 * t_) + Vector((0.03 * t_, 0, 0))), scale=0.25 + 2.6 * t_)
        val_key(m_, "a", f, 0.6 * (1 - t_) ** 1.5 if t_ > 0 else 0.05)
    puffs.append(p_)
for p_ in puffs: vis(p_, STR, recursive=False)

# ======================================================================
# 3) RENTGEN: shaffof Megan (ko'k = sovuq -> to'q sariq = isish), bosh suyagi, miya, asablar, chaynov mushaklari, jag'
# ======================================================================
xbody = xr_dry_mat("xr_body")
ghosts = []
for o in mmeshes:
    if not any(k in o.name for k in ("Body", "Shirt", "Pants")): continue
    g = o.copy(); g.name = o.name + "_xray"; sc.collection.objects.link(g)
    g.animation_data_clear()
    for slot in g.material_slots: slot.link = "OBJECT"; slot.material = xbody
    ghosts.append(g)
for g in ghosts: vis(g, XR, recursive=False)
for o in mmeshes: vis(o, STR + GYR, recursive=False)
H0, H1 = S["heat"]
val_key(xbody, "dry", 1, 0.0); val_key(xbody, "dry", H0 + 6, 0.0); val_key(xbody, "dry", H1 - 6, 1.0)
val_key(xbody, "dry", S["jaw"][0], 0.0)
val_key(xbody, "glow", 1, 1.3)
SKULL = BK + "49c13194_u.glb"
SK_S = float(os.environ.get("SK_S", 0.8)); SK_Y = float(os.environ.get("SK_Y", -0.012)); SK_Z = float(os.environ.get("SK_Z", 0.034))
skm = bone_mat("xr_bone")
if os.path.exists(SKULL) and not os.environ.get("NOSKULL"):
    skullE = empty("skullE", (0, SK_Y, SK_Z), headE); skullE.rotation_euler = (R(-90), 0, 0); skullE.scale = (SK_S,) * 3
    _before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=SKULL)
    for o in [o for o in bpy.data.objects if o not in _before]:
        if o.type == "MESH" and o.name.startswith("Text"): bpy.data.objects.remove(o, do_unlink=True)
    for o in [o for o in bpy.data.objects if o not in _before]:
        if o.parent is None: o.parent = skullE
        if o.type == "MESH": o.data.materials.clear(); o.data.materials.append(skm)
    vis(skullE, XR)
xb_m = brain_mat2("xbrain_m", 0.6)
brainE = empty("brainE", (0, 0.095, 0.015), headE)
xbrain, _ = P.build_brain("xbrain", brainE, size=float(os.environ.get("BR_S", 0.074)))
xbrain.rotation_euler = (R(-90), 0, 0)
for o in xbrain.children_recursive:
    if o.type == "MESH": o.data.materials.clear(); o.data.materials.append(xb_m)
vis(brainE, XR)
A0, A1 = S["alarm"]; B0, B1 = S["brain"]
# signal: miya qizil miltillaydi (alarm), keyin miya yonib buyruq yuboradi (brain)
val_key(xb_m, "red", 1, 0.0); val_key(xb_m, "glow", 1, 0.6)
for f in range(A0, A1 + 1, 6):
    val_key(xb_m, "red", f, 1.0); val_key(xb_m, "glow", f, 3.0); val_key(xb_m, "glow", f + 3, 0.8)
val_key(xb_m, "red", A1 + 1, 0.0); val_key(xb_m, "glow", A1 + 1, 0.8)
val_key(xb_m, "glow", F_MIYA - 1, 0.8); val_key(xb_m, "glow", F_MIYA, 4.0); val_key(xb_m, "glow", B1, 2.0); val_key(xb_m, "glow", H0, 0.8)
for fc in mc._fcurves(xb_m.node_tree.animation_data.action):
    for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"
# asablar: umurtqa va qo'l-oyoqlar bo'ylab (suyak fazosida Y = suyak yo'nalishi), impulslar miyadan pastga
def bone_len(b):
    mw = meg.matrix_world; bb = meg.data.bones["mixamorig:" + b]
    return (mw @ bb.tail_local - mw @ bb.head_local).length
nerve_ms = []; nerves = []
def nerve(bone, down, off=(0, 0, 0), r=0.0035):
    L_ = bone_len(bone); e = child_of_bone("n_" + bone, meg, bone)
    m = train_mat("nm_" + bone, col=(0.5, 0.42, 0.1), pcol=(1.0, 0.9, 0.45)); nerve_ms.append((m, down))
    t = P.tube("nerve_" + bone, [(off[0], 0, off[2]), (off[0], L_ * 0.5, off[2]), (off[0], L_, off[2])], r, m, e, taper=[1.0] * 3)
    nerves.append(t); return t
for b in ("Spine", "Spine1", "Spine2", "Neck"): nerve(b, -1, (0, 0, -0.045), 0.006)
for s_ in ("Left", "Right"):
    for b in ("Shoulder", "Arm", "ForeArm", "UpLeg", "Leg"): nerve(s_ + b, 1)
for t_ in nerves: vis(t_, XR, recursive=False)
def train(m, f_on, f_off, count, speed, amp=25.0, glow=0.5):
    val_key(m, "count", 1, count); val_key(m, "amp", 1, 0.0); val_key(m, "phase", 1, 0.0); val_key(m, "glow", 1, glow)
    for a, b in zip(f_on, f_off):
        val_key(m, "amp", a - 1, 0.0); val_key(m, "amp", a, amp); val_key(m, "amp", b, amp); val_key(m, "amp", b + 1, 0.0)
    val_key(m, "phase", f_on[0], 0.0); val_key(m, "phase", END + 1, (END + 1 - f_on[0]) * speed)
    for fc in mc._fcurves(m.node_tree.animation_data.action):
        mode = "LINEAR" if 'nodes["phase"]' in fc.data_path else "CONSTANT"
        for kp in fc.keyframe_points: kp.interpolation = mode
for i, (m, d) in enumerate(nerve_ms):
    train(m, [F_MIYA + 2 + (i % 4), H0], [B1, H1], 3.0, 0.11 * d, amp=16.0, glow=0.05)
# chaynov mushaklari (masseter): yonoqda, Head fazosida; "jag'" dan juda tez pulslaydi
mas_m = None   # fiber_mat (6-bo'lim) dan keyin beriladi
masseters = []
for sx in (1, -1):
    e = empty(f"masE{sx}", (sx * 0.057, 0.0, 0.07), headE); e.rotation_euler = (R(-20), 0, R(sx * 5))
    m_ = sphere(f"masseter{sx}", 0.02, (0, 0, 0), mat("tmp", (1, 0, 0)), scale=(0.3, 1.7, 0.7), sub=4, parent=e)
    masseters.append(e)
for e in masseters: vis(e, rng("jaw", "jaw2"))
masT = empty("masT", (0.056, 0.0, 0.06), headE)
headT = empty("headT", (0.0, 0.06, 0.03), headE)

# ======================================================================
# 4) TISHLAR (protsedural): yuqori/pastki jag' qatori, milklar, til. 10x kattalikda "studiya"da (x=40) va
#    1x rentgen boshda (Head fazosi). Pastki jag' orqadagi sharnir atrofida tez-tez yopilib-ochiladi.
# ======================================================================
enamel = bpy.data.materials.new("enamel"); enamel.use_nodes = True
_e = enamel.node_tree.nodes["Principled BSDF"]
_e.inputs["Base Color"].default_value = (0.93, 0.9, 0.82, 1); _e.inputs["Roughness"].default_value = 0.18
_e.inputs["Subsurface Weight"].default_value = 0.35; _e.inputs["Subsurface Scale"].default_value = 0.01
_e.inputs["Subsurface Radius"].default_value = (1.0, 0.8, 0.6); _e.inputs["Coat Weight"].default_value = 0.6
gum_m = mat("gum", (0.62, 0.16, 0.2), 0.25, coat=0.8, sss=0.4)
gum_m.node_tree.nodes["Principled BSDF"].inputs["Subsurface Scale"].default_value = 0.02
tongue_m = mat("tongue", (0.7, 0.22, 0.25), 0.35, coat=0.7, sss=0.5)
TW = [0.085, 0.068, 0.078, 0.07, 0.068, 0.102, 0.096]          # markazdan: kesuvchi, yon kesuvchi, qoziq, 2 kichik, 2 katta oziq
TH_ = [0.105, 0.095, 0.11, 0.085, 0.08, 0.072, 0.068]
TD = [0.065, 0.06, 0.075, 0.08, 0.085, 0.1, 0.1]
def arch_pts(n=400, W=0.255, D=0.33):
    """yoy: x = W*s, y = -D*(1-s^2)... (old -Y); yoy uzunligi bo'yicha jadval"""
    pts = []
    for i in range(n + 1):
        s = -1 + 2 * i / n
        pts.append(Vector((W * math.sin(s * 1.45) / math.sin(1.45), -D * math.cos(s * 1.35) + D * 0.25, 0)))
    return pts
ARCH = arch_pts()
_acc = [0.0]
for a, b in zip(ARCH, ARCH[1:]): _acc.append(_acc[-1] + (b - a).length)
MID = _acc[-1] / 2
def at_len(l):
    for i in range(len(_acc) - 1):
        if _acc[i] <= l <= _acc[i + 1]:
            t = (l - _acc[i]) / (_acc[i + 1] - _acc[i]); p = ARCH[i].lerp(ARCH[i + 1], t)
            tan = (ARCH[i + 1] - ARCH[i]).normalized(); return p, tan
    return ARCH[-1], (ARCH[-1] - ARCH[-2]).normalized()
def tooth_mesh(name, w, h, d, kind, m, upper_):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0)); o = bpy.context.object; o.name = name
    o.scale = (w, d, h); bpy.ops.object.transform_apply(scale=True)
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=4, use_grid_fill=True)
    for v in bm.verts:
        tz = min(1.0, max(0.0, (v.co.z + h / 2) / h))   # 0 = tish uchi (okklyuziya), 1 = milk tomoni
        if kind == "inc":
            v.co.y *= 0.45 + 0.55 * tz            # kesuvchi qirra yupqa
        elif kind == "can":
            v.co.x *= 0.35 + 0.65 * tz ** 0.6     # o'tkir uch
            v.co.y *= 0.6 + 0.4 * tz
        else:
            if tz < 0.15:                         # do'mboqchalar
                v.co.z -= 0.012 * (math.cos(v.co.x / w * 2 * math.pi * 1.0) * math.cos(v.co.y / d * 2 * math.pi * 1.0))
        v.co.x *= 0.92 + 0.08 * tz; v.co.z += h / 2           # uchi z=0 da, ildiz tomoni +z
        if upper_: v.co.z = -v.co.z                            # yuqori tishlar pastga qaraydi
    bm.to_mesh(o.data); bm.free()
    if upper_:
        o.data.flip_normals()
    sub = o.modifiers.new("s", "SUBSURF"); sub.levels = 1; sub.render_levels = 2
    for p in o.data.polygons: p.use_smooth = True
    o.data.materials.append(m)
    return o
def build_mouth(name, root, tooth_m, gum_mat, with_gum=True, with_jawbone=False, bone_m=None):
    upper = empty(name + "_up", (0, 0, 0), root)
    hinge = empty(name + "_hinge", (0, 0.33, 0.12), root)              # chakka-pastki jag' bo'g'imi (orqada, yuqorida)
    lower = empty(name + "_low", (0, -0.33, -0.12), hinge)             # pastki jag' (sharnir atrofida aylanadi)
    for jaw, up_ in ((upper, True), (lower, False)):
        for side in (-1, 1):
            l = MID - side * 0.0                                      # markazdan boshlab
            pos = 0.0
            for i, (w, h, d) in enumerate(zip(TW, TH_, TD)):
                w_ = w * (0.92 if not up_ and i < 2 else 1.0)          # pastki kesuvchilar ingichkaroq
                c = MID + side * (pos + w_ / 2 + 0.003)
                pos += w_ + 0.004
                p, tan = at_len(c)
                kind = "inc" if i < 2 else "can" if i == 2 else "mol"
                t = tooth_mesh(f"{name}_t{'u' if up_ else 'l'}{side}{i}", w_, h * (1.05 if up_ else 0.95), d, kind, tooth_m, up_)
                t.parent = jaw
                off = Vector((0, 0, 0.004 if up_ else -0.004))
                if not up_: p = p * 0.965                               # pastki yoy biroz ichkarida
                t.location = p + off
                t.rotation_euler = (R(-6 if up_ else 4) if i < 3 else 0, 0, math.atan2(tan.y, tan.x))
        if with_gum:
            pts = [at_len(MID + s * MID * 0.86)[0] * (1.0 if up_ else 0.965) for s in (-1, -0.66, -0.33, 0, 0.33, 0.66, 1)]
            z = 0.1 if up_ else -0.1
            g = P.tube(f"{name}_gum{'u' if up_ else 'l'}", [(p.x, p.y + 0.012, z) for p in pts], 0.075, gum_mat, jaw, taper=[0.8, 1, 1, 1, 1, 1, 0.8])
            g.scale = (1.0, 1.0, 0.85)
        if with_jawbone and not up_:
            pts = [at_len(MID + s * MID * 0.98)[0] * 0.965 for s in (-1, -0.5, 0, 0.5, 1)]
            P.tube(f"{name}_mand", [(p.x, p.y, -0.17) for p in pts], 0.07, bone_m, jaw, taper=[1, 1, 1.1, 1, 1])
            for sx in (-1, 1):                                         # shoxlari: orqadan yuqoriga, sharnirga
                p0 = at_len(MID + sx * MID * 0.98)[0] * 0.965
                P.tube(f"{name}_ramus{sx}", [(p0.x, p0.y, -0.17), (p0.x * 1.02, p0.y + 0.08, -0.05), (p0.x * 1.0, 0.33, 0.12)], 0.055, bone_m, jaw, taper=[1, 0.9, 0.7])
    return upper, hinge, lower
# studiya (x=40): 10x katta
MTH = V(40, 0, 0)
mouthS = empty("mouthS", tuple(MTH))
upS, hingeS, lowS = build_mouth("mS", mouthS, enamel, gum_m)
tongue = sphere("tongue", 0.2, (0, 0.0, -0.06), tongue_m, scale=(0.95, 1.05, 0.35), sub=4, parent=lowS)
cav_m = mat("cavity", (0.12, 0.015, 0.02), 0.6, sss=0.2)
cav = sphere("cavity", 1.0, (0, 0.25, 0), cav_m, scale=(0.9, 1.0, 0.75), sub=4, parent=mouthS)
for p in cav.data.polygons: p.use_smooth = True
cav.data.flip_normals()
_cut = cav.modifiers.new("open", "BOOLEAN")
cutter = box("cav_cut", (3, 1.6, 3), tuple(MTH + V(0, -1.0, 0)), mat("x", (0, 0, 0)))
_cut.object = cutter; _cut.operation = "DIFFERENCE"; cutter.hide_render = True; cutter.hide_viewport = True
# rentgen bosh ichida: 1x (Head fazosi; tish modeli -Y old, +Z tepa -> rotation (-90,0,0))
mouthH = empty("mouthH", (0, -0.006, 0.084), headE); mouthH.rotation_euler = (R(-90), 0, 0); mouthH.scale = (0.1,) * 3
tooth_x = bone_mat("xr_tooth"); val_key(tooth_x, "glow", 1, 1.8)
upH, hingeH, lowH = build_mouth("mH", mouthH, tooth_x, None, with_gum=False, with_jawbone=bool(os.environ.get("JAWBONE", "1") == "1"), bone_m=skm)
vis(mouthS, MTR); vis(mouthH, XR)
# tishlar taqillashi: pastki jag' ochiladi (+X burilish) va yuqoriga uriladi. Urilish kadrlari -> SFX
HITS = []
def chatter(f0, f1, period, open_deg):
    f = f0
    while f <= f1:
        for h in (hingeS, hingeH):
            h.rotation_euler = (R(open_deg), 0, 0); h.keyframe_insert("rotation_euler", frame=f)
            h.rotation_euler = (0, 0, 0); h.keyframe_insert("rotation_euler", frame=f + period // 2)
        HITS.append(f + period // 2); f += period
for h in (hingeS, hingeH):
    h.rotation_euler = (R(3), 0, 0); h.keyframe_insert("rotation_euler", frame=1)
chatter(100, 205, 4, 6.0)
chatter(528, 627, 4, 5.0)
chatter(628, 665, 6, 9.0)
chatter(666, 700, 4, 7.0)
for h in (hingeS, hingeH): interp(h, "LINEAR")
json.dump({"hits": HITS}, open(os.environ.get("EVENTS", "/tmp/claude-0/titroq_events.json"), "w"))
# tishlar orasidan sovuq "bug'" zarrachalari (studiya)
frost_m = mat("frost", (0.85, 0.92, 1.0), 0.3, emit=0.6, alpha=0.6)
rf = random.Random(8)
for i in range(30):
    p_ = sphere(f"frost{i}", rf.uniform(0.002, 0.005), (0, 0, 0), frost_m, sub=1, parent=mouthS)
    x0 = rf.uniform(-0.4, 0.4); z0 = rf.uniform(-0.25, 0.3); y0 = rf.uniform(-0.9, -0.3)
    for f in (100, 210, 620, 705):
        p_.location = (x0 + 0.05 * math.sin(f * 0.05 + i), y0, z0 + 0.0004 * f * (1 if i % 2 else -1) * 0.2); p_.keyframe_insert("location", frame=f)
    vis(p_, MTR, recursive=False)

# ======================================================================
# 5) TERMOMETR: qorga sanchilgan, qizil ustun 37 -> 34 °C ga tushadi
# ======================================================================
THP = V(0.42, -0.72, 0)
thE = empty("thermoE", tuple(THP)); thE.rotation_euler = (R(4), R(-5), R(-10))
def zT(t): return 0.06 + (t - 30) * (0.23 / 12)
board_m = mat("board", (0.92, 0.93, 0.95), 0.3, coat=0.3)
box("th_board", (0.06, 0.01, 0.36), (0, 0.012, 0.15), board_m, parent=thE, bevel=0.008)
tglass = mat("th_glass", (0.95, 0.97, 1.0), 0.03, trans=1.0); tglass.node_tree.nodes["Principled BSDF"].inputs["IOR"].default_value = 1.08
cyl("th_tube", 0.0075, 0.29, (0, 0, 0.165), tglass, parent=thE, verts=24)
red_m = mat("th_red", (0.8, 0.02, 0.02), 0.2, emit=0.4)
sphere("th_bulb", 0.011, (0, 0, 0.03), red_m, parent=thE)
col_ = cyl("th_col", 0.0032, 1.0, (0, 0, 0.5), red_m, verts=16)
origin_bottom(col_); col_.location = (0, 0, 0)
colE = empty("th_colE", (0, 0, 0.035), thE); col_.parent = colE
tick_m = mat("tick", (0.05, 0.05, 0.06), 0.5)
num_m = mat("num", (0.05, 0.05, 0.06), 0.5)
for i in range(0, 25):
    t = 30 + i * 0.5; big = (i % 2 == 0)
    box(f"tick{i}", (0.014 if big else 0.008, 0.002, 0.0011), (0.0125 + (0.007 if big else 0.004), 0.006, zT(t)), tick_m, parent=thE)
    if i % 4 == 0:
        text_obj(f"num{i}", str(int(t)), (-0.019, 0.006, zT(t)), (90, 0, 0), 0.011, num_m, parent=thE)
text_obj("degC", "°C", (0, 0.006, 0.315), (90, 0, 0), 0.012, num_m, parent=thE)
danger_m = mat("danger", (1.0, 0.05, 0.03), 0.4, emit=0.0)
box("danger_band", (0.006, 0.002, zT(35) - zT(30)), (-0.0105, 0.0065, (zT(30) + zT(35)) / 2), danger_m, parent=thE)
T0_, T1_ = S["thermo"]
for f, t in ((1, 37.0), (T0_ + 4, 36.8), (T0_ + 22, 36.0), (F_XAVF - 2, 35.2), (F_XAVF + 6, 34.6), (T1_, 34.1)):
    colE.scale = (1, 1, zT(t) - 0.035); colE.keyframe_insert("scale", frame=f)
interp(colE, "LINEAR")
_db = danger_m.node_tree.nodes["Principled BSDF"]
for f, e in ((1, 0.0), (F_XAVF - 1, 0.0), (F_XAVF, 6.0), (F_XAVF + 4, 1.0), (F_XAVF + 8, 6.0), (F_XAVF + 12, 1.0), (F_XAVF + 16, 5.0), (T1_, 2.0)):
    _db.inputs["Emission Strength"].default_value = e; _db.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
interp(danger_m.node_tree, "CONSTANT")
for o in [thE] + list(thE.children_recursive): S_(o)

# ======================================================================
# 6) MUSHAK TOLALARI (mikro dunyo, x=-40): tolalar to'plami tez qisqarib-bo'shashadi, asab impulslari
# ======================================================================
FIB = V(-40, 0, 1)
def fiber_mat(name, scale=9.0, direction="X"):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.3; b.inputs["Coat Weight"].default_value = 0.7
    b.inputs["Subsurface Weight"].default_value = 0.4; b.inputs["Subsurface Scale"].default_value = 0.01
    tc = N.new("ShaderNodeTexCoord"); wv = N.new("ShaderNodeTexWave"); wv.wave_type = "BANDS"; wv.bands_direction = direction
    wv.inputs["Scale"].default_value = scale; wv.inputs["Distortion"].default_value = 1.5; wv.inputs["Detail"].default_value = 2
    L.new(tc.outputs["Object"], wv.inputs["Vector"])
    cr = N.new("ShaderNodeMix"); cr.data_type = "RGBA"; cr.inputs[6].default_value = (0.32, 0.02, 0.03, 1); cr.inputs[7].default_value = (0.75, 0.16, 0.15, 1)
    L.new(wv.outputs["Fac"], cr.inputs["Factor"]); L.new(cr.outputs[2], b.inputs["Base Color"])
    gl = value_node(m, "glow", 0.0); b.inputs["Emission Color"].default_value = (1.0, 0.25, 0.12, 1)
    L.new(P.math_n(N, L, "MULTIPLY", wv.outputs["Fac"], gl), b.inputs["Emission Strength"])
    return m
fib_m = fiber_mat("fiber")
mas_m = fiber_mat("masseter_m", 400.0, "Y")
mas_m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.92
for e in masseters:
    for o in e.children: o.data.materials.clear(); o.data.materials.append(mas_m)
J0 = S["jaw"][0]; J1 = S["jaw2"][1]
val_key(mas_m, "glow", 1, 0.0); val_key(mas_m, "glow", J0 - 1, 0.0)
for f in range(J0, J1 + 1):
    period = 4 if f < F_TEZ else 3
    on = (f - J0) % period < period // 2 + (period % 2)
    val_key(mas_m, "glow", f, 2.2 if on else 0.4)
    for e in masseters:
        e.scale = (1.3, 0.9, 1.12) if on else (1.0, 1.0, 1.0); e.keyframe_insert("scale", frame=f)
for fc in mc._fcurves(mas_m.node_tree.animation_data.action):
    for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"
bundle = empty("bundle", tuple(FIB))
k_ = 0
rf = random.Random(4)
for q in range(-2, 3):
    for r_ in range(-2, 3):
        if abs(q + r_) > 2: continue
        y = 0.16 * (q + r_ / 2); z = 0.16 * (r_ * math.sqrt(3) / 2)
        c = cyl(f"fib{k_}", 0.068, 3.6, (rf.uniform(-0.1, 0.1) + 0.35 * (q - r_) / 4, y, z), fib_m, rot=(0, 90, 0), parent=bundle, verts=28)
        c.rotation_euler.z = R(rf.uniform(-2, 2)); k_ += 1

F0, F1 = S["fibers"]
for f in range(1, END + 1, 3):
    on = F0 <= f <= F1 + 3 and ((f - F0) // 3) % 2 == 0
    bundle.scale = (0.84, 1.08, 1.08) if on else (1.0, 1.0, 1.0); bundle.keyframe_insert("scale", frame=f)
    val_key(fib_m, "glow", f, 1.6 if on else 0.15)
interp(bundle, "LINEAR")
nerve_f = train_mat("fib_nerve", col=(0.6, 0.5, 0.15), pcol=(1.0, 0.92, 0.5))
nfs = []
for j, (y0, z0) in enumerate(((0.0, 0.16), (0.16, 0.08), (-0.16, 0.08))):
    nfs.append(P.tube(f"fnerve{j}", [(-0.3 + 0.2 * j, 0.6 + 0.3 * j, 1.6), (-0.15 + 0.2 * j, 0.3, 0.9), (0.2 * j, y0, z0 + 0.1)], 0.022, nerve_f, bundle, taper=[1, 1, 0.7]))
train(nerve_f, [F0 - 2], [F1 + 2], 1.0, 1 / 6.0, amp=30.0, glow=0.2)
dust_m = mat("dust", (1.0, 0.7, 0.6), 0.5, emit=1.0)
for i in range(45):
    d_ = sphere(f"dust{i}", rf.uniform(0.006, 0.02), tuple(FIB + V(rf.uniform(-2.5, 2.5), rf.uniform(-2.5, 1.5), rf.uniform(-1.2, 1.4))), dust_m, sub=1)
    vis(d_, FBR, recursive=False)
vis(bundle, FBR)

# ======================================================================
# 7) SPORT ZALI (x=0, faqat "gym" kadrida): rezina pol, devor, gantellar, shift chiroqlari
# ======================================================================
gym = []
def G_(o): gym.append(o); return o
G_(plane("gym_floor", (10, 10), (0, 1, 0.002), pbr("rubber", "rubber_tiles", 1.0, tint=(0.6, 0.6, 0.65))))
wall_m = pbr("gwall", "painted_plaster_wall", 1.0, tint=(0.55, 0.6, 0.7))
G_(plane("gym_back", (10, 3.4), (0, 4.0, 1.7), wall_m, rot=(90, 0, 0)))
G_(plane("gym_left", (10, 3.4), (-4.0, 1, 1.7), wall_m, rot=(90, 0, 90)))
G_(plane("gym_right", (10, 3.4), (4.0, 1, 1.7), wall_m, rot=(90, 0, -90)))
G_(plane("gym_ceil", (10, 10), (0, 1, 3.4), mat("ceil", (0.2, 0.2, 0.22), 0.8), rot=(180, 0, 0)))
mirror = G_(plane("gym_mirror", (6, 2.0), (0, 3.98, 1.3), mat("mirror", (0.9, 0.9, 0.92), 0.02, metal=1.0), rot=(90, 0, 0)))
rack_m = mat("rack", (0.08, 0.08, 0.09), 0.4, metal=0.8)
db_m = mat("dumbbell", (0.03, 0.03, 0.035), 0.35, metal=0.3)
G_(box("rack", (2.4, 0.5, 0.06), (-2.2, 3.4, 0.7), rack_m))
for i in range(6):
    x = -3.2 + i * 0.4
    for dx in (-0.12, 0.12): G_(cyl(f"db{i}{dx}", 0.055 + 0.01 * i, 0.06, (x + dx, 3.4, 0.79 + 0.01 * i), db_m, rot=(0, 90, 0), verts=16))
    G_(cyl(f"dbh{i}", 0.015, 0.26, (x, 3.4, 0.79 + 0.01 * i), rack_m, rot=(0, 90, 0), verts=10))
kb_m = mat("kettle", (0.6, 0.08, 0.05), 0.4)
for i, x in enumerate((1.8, 2.3, 2.8)):
    G_(sphere(f"kb{i}", 0.13, (x, 3.2, 0.13), kb_m))
mat_m = mat("yogamat", (0.1, 0.35, 0.6), 0.7)
G_(box("yoga", (0.7, 1.8, 0.01), (2.4, 1.2, 0.005), mat_m))
lamp_em = mat("gym_lamp", (1, 1, 1), 0.5, emit=8.0)
for x in (-2, 0, 2):
    for y in (-1, 1.5):
        G_(box(f"gl{x}{y}", (1.2, 0.18, 0.03), (x, y, 3.38), lamp_em))
for o in gym: vis(o, GYR, recursive=False)

# ======================================================================
# 8) KAMERALAR
# ======================================================================
chestT = empty("chestT", (0, 0.1, 0.0), sp2E)
FC = lambda f: wpos(faceT, f)
# 1 ILGAK: dron balanddan Megan tomon sho'ng'iydi, qor orasidan
h0, h1 = S["hook"]
c = free_cam("hook", 18, 4.0, focus=chestT)
def _hook(f):
    t = ease((f - h0) / (h1 - h0)) * 0.6 + 0.4 * (f - h0) / (h1 - h0)
    return V(3.2, -10.5, 9.5).lerp(V(0.75, -2.5, 1.05), t)
cam_keys(c, h0, h1, _hook, lambda f: V(0, 0, 1.25 - 0.15 * (f - h0) / (h1 - h0)), lambda f: -14 + 14 * (f - h0) / (h1 - h0))
lens_keys(c, [(h0, 16), (h1, 22)])
# 2 titroq: past burchak, keng ob'ektiv, qo'l kamerasi silkinishi
s0, s1 = S["shiver"]
c = abs_cam("shiver", [(s0, V(-0.55, -1.75, 0.28)), (s1, V(-0.38, -1.45, 0.32))], [(s0, V(0, 0, 1.15)), (s1, V(0, 0, 1.25))], 16, 4.0)
shake(c, s0, s1, 0.01, seed=2, decay=False)
# 3 yuz: yaqin plan, DOF (fon xira)
f0_, f1_ = S["face"]
c = rel_cam("face", faceT, 50, 1.8, [(f0_, V(0.2, -0.68, -0.06)), (f1_, V(0.12, -0.5, -0.05))])
shake(c, f0_, f1_, 0.004, seed=3, decay=False)
# 4 tishlar (studiya): old tomondan, sekin push-in
t0, t1 = S["teeth"]
c = abs_cam("teeth", [(t0, MTH + V(0.35, -1.25, 0.1)), (t1, MTH + V(0.15, -0.95, 0.04))], [(t0, MTH + V(0, -0.25, -0.01)), (t1, MTH + V(0, -0.26, 0.0))], 35, 3.5)
shake(c, t0, t1, 0.006, seed=4, decay=False)
# 5 signal: rentgen, aylanma
a0, a1 = S["alarm"]
c = free_cam("alarm", 24, 4.0, focus=chestT)
CW = {f: wpos(chestT, f) for f in range(a0, a1 + 1)}
cam_keys(c, a0, a1, lambda f: CW[f] + V(1.7 * math.sin(R(-45 + 1.6 * (f - a0))), -1.7 * math.cos(R(-45 + 1.6 * (f - a0))), 0.35 - 0.004 * (f - a0)),
         lambda f: CW[f] + V(0, 0, 0.15))
# 6 termometr: makro, Megan oyoqlari orqada xira
th0, th1 = S["thermo"]
TC = THP + V(0, 0, 0.15)
c = abs_cam("thermo", [(th0, TC + V(0.12, -0.5, 0.06)), (th1, TC + V(0.05, -0.3, 0.03))], [(th0, TC + V(0, 0, 0.02)), (th1, TC + V(0, 0, -0.03))], 50, 2.8)
shake(c, F_XAVF, F_XAVF + 8, 0.008, seed=6)
# 7 miya -> asablar: boshdan pastga kran
b0, b1 = S["brain"]
HW = {f: wpos(headT, f) for f in range(b0, b1 + 1)}
c = free_cam("brain", 30, 4.0, focus=headT)
def _br(f):
    t = ease((f - b0) / (b1 - b0))
    return HW[f] + V(0.42, -0.55, 0.12).lerp(V(1.0, -1.9, -0.55), t)
cam_keys(c, b0, b1, _br, lambda f: HW[f] + V(0, 0, -0.75 * ease((f - b0) / (b1 - b0))))
lens_keys(c, [(b0, 32), (b1, 24)])
# 8 mushak tolalari: aylanib push-in
fb0, fb1 = S["fibers"]
c = free_cam("fibers", 26, 4.0, focus=bundle)
cam_keys(c, fb0, fb1, lambda f: FIB + V(2.6 * math.sin(R(-30 + 0.5 * (f - fb0))), -2.6 * math.cos(R(-30 + 0.5 * (f - fb0))) + 0.012 * (f - fb0), 0.7 - 0.004 * (f - fb0)),
         lambda f: FIB + V(0, 0, 0.05))
c.data.dof.focus_object = None; c.data.dof.focus_distance = 2.4
# 9 isish: rentgen butun tana, keng aylanma
c = free_cam("heat", 22, 5.6, focus=chestT)
HB = V(0, 0, 0.95)
cam_keys(c, H0, H1, lambda f: HB + V(2.5 * math.sin(R(15 + 0.9 * (f - H0))), -2.5 * math.cos(R(15 + 0.9 * (f - H0))), 0.2 + 0.006 * (f - H0)),
         lambda f: HB + V(0, 0, 0.05))
# 10 sport zali: past burchak, keng
c = abs_cam("gym", [(G0, V(1.1, -2.7, 0.3)), (G1, V(0.8, -2.25, 0.36))], [(G0, V(0, 0, 1.05)), (G1, V(0, 0, 1.1))], 16, 5.6)
# 11 jag': rentgen bosh yondan (qahramon chapidan)
j0, j1 = S["jaw"]
c = rel_cam("jaw", headT, 35, 4.0, [(j0, V(0.6, -0.28, 0.02)), (j1, V(0.42, -0.2, 0.0))])
# 12 jag' 2: chaynov mushagiga yaqinlashish, "tezroq" da crash zoom
k0, k1 = S["jaw2"]
c = rel_cam("jaw2", masT, 35, 3.2, [(k0, V(0.3, -0.26, -0.02)), (F_TEZ - 1, V(0.25, -0.22, -0.02)), (F_TEZ + 3, V(0.17, -0.14, -0.01)), (k1, V(0.15, -0.12, -0.01))])
lens_keys(c, [(k0, 35), (F_TEZ - 1, 38), (F_TEZ + 3, 48), (k1, 50)])
shake(c, F_TEZ, F_TEZ + 8, 0.006, seed=12)
# 13 urilish: tishlar yondan (studiya)
u0, u1 = S["hit"]
c = abs_cam("hit", [(u0, MTH + V(1.05, -0.55, 0.05)), (u1, MTH + V(0.85, -0.45, 0.02))], [(u0, MTH + V(0, -0.22, -0.02)), (u1, MTH + V(0, -0.2, 0.0))], 40, 4.0)
# 14 urilish 2: old-pastdan, crash zoom
v0, v1 = S["hit2"]
c = abs_cam("hit2", [(v0, MTH + V(-0.15, -1.1, -0.18)), (v1, MTH + V(-0.08, -0.85, -0.12))], [(v0, MTH + V(0, -0.27, -0.02)), (v1, MTH + V(0, -0.27, 0.0))], 30, 4.0)
lens_keys(c, [(v0, 30), (v1, 42)])
# 15 final: yuzdan orqaga tez chekinish, qor bo'roni
z0_, z1_ = S["final"]
FW = wpos(faceT, z0_)
c = abs_cam("final", [(z0_, FW + V(0.06, -0.34, -0.02)), (z0_ + 20, FW + V(0.12, -0.6, -0.05)), (z1_, FW + V(1.6, -5.0, 1.5))],
            [(z0_, FW), (z0_ + 20, FW + V(0, 0, -0.05)), (z1_, V(0, 0, 1.0))], 45, 2.2)
lens_keys(c, [(z0_, 45), (z0_ + 20, 40), (z1_, 20)])
shake(c, z0_, z1_, 0.006, seed=15, decay=False)
# urilishlarda kamera silkinishi (studiya kadrlari)
for hf in HITS:
    for n in ("teeth", "hit", "hit2"):
        a_, b_ = S[n]
        if a_ <= hf <= b_ - 1:
            cam = CAMS[n]; sc.frame_set(hf); p = cam.location.copy()
            cam.location = p + V(0.004, 0, 0.006); cam.keyframe_insert("location", frame=hf)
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
# 9) YORUG'LIK VA FON
# ======================================================================
for o in street: vis(o, STR, recursive=False)
w = bpy.data.worlds.new("world"); sc.world = w; w.use_nodes = True
N = w.node_tree.nodes; L = w.node_tree.links
out = N["World Output"]; N.remove(N["Background"])
env = N.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(PH + "snowy_forest.hdr")
mp = N.new("ShaderNodeMapping"); tc = N.new("ShaderNodeTexCoord"); mp.inputs["Rotation"].default_value = (0, 0, R(float(os.environ.get("HDRI_ROT", 0))))
L.new(tc.outputs["Generated"], mp.inputs[0]); L.new(mp.outputs[0], env.inputs[0])
tint = N.new("ShaderNodeMix"); tint.data_type = "RGBA"; tint.blend_type = "MULTIPLY"; tint.inputs["Factor"].default_value = 1.0
L.new(env.outputs[0], tint.inputs[6]); tint.inputs[7].default_value = (0.45, 0.6, 1.0, 1)
bg_env = N.new("ShaderNodeBackground"); L.new(tint.outputs[2], bg_env.inputs[0])
bg_col = N.new("ShaderNodeBackground")
a1_ = N.new("ShaderNodeAddShader"); L.new(bg_env.outputs[0], a1_.inputs[0]); L.new(bg_col.outputs[0], a1_.inputs[1]); L.new(a1_.outputs[0], out.inputs["Surface"])
WORLD = {"st": (float(os.environ.get("ENV_S", 0.35)), (0, 0, 0), 0.0), "xr": (0.0, (0.003, 0.008, 0.022), 1.0),
         "mt": (0.0, (0.03, 0.006, 0.008), 1.0), "fb": (0.0, (0.05, 0.004, 0.003), 1.0), "gy": (0.0, (0.1, 0.1, 0.11), 0.4)}
def world_of(n):
    return "st" if n in STN else "xr" if n in XRN else "mt" if n in MTN else "fb" if n in FBN else "gy"
for f, n in SHOTS:
    es, col, cs = WORLD[world_of(n)]
    bg_env.inputs[1].default_value = es; bg_env.inputs[1].keyframe_insert("default_value", frame=f)
    bg_col.inputs[0].default_value = (*col, 1); bg_col.inputs[0].keyframe_insert("default_value", frame=f)
    bg_col.inputs[1].default_value = cs; bg_col.inputs[1].keyframe_insert("default_value", frame=f)
interp(w.node_tree, "CONSTANT")
# ko'cha: fonar (iliq), oy (sovuq ko'k), yuz uchun yumshoq kalit
point("lampL", tuple(LAMP + V(0.0, -0.3, 3.62)), 0.12, (1.0, 0.72, 0.42), lights_for(STR, float(os.environ.get("LAMP_W", 900))))
lb = mat("lamp_bulb", (1.0, 0.8, 0.5), 0.5, emit=25.0)
S_(sphere("lamp_glow", 0.07, tuple(LAMP + V(0.0, -0.3, 3.66)), lb)); vis(street[-1], STR, recursive=False)
moon = bpy.data.objects.new("moon", bpy.data.lights.new("moon", "SUN")); sc.collection.objects.link(moon)
moon.data.angle = R(2); moon.data.color = (0.55, 0.7, 1.0); moon.rotation_euler = (R(55), 0, R(150))
for f, e in lights_for(STR, float(os.environ.get("MOON_W", 0.8))): moon.data.energy = e; moon.data.keyframe_insert("energy", frame=f)
interp(moon.data, "CONSTANT")
FT = empty("faceKeyT"); cl2 = FT.constraints.new("COPY_LOCATION"); cl2.target = faceT
area("s_face", (-0.9, -1.4, 1.9), 1.0, (1.0, 0.78, 0.55), lights_for(rng("face", "final", "shiver"), 22.0), target=FT)
area("s_rim", (0.8, 1.3, 2.0), 1.2, (0.5, 0.7, 1.0), lights_for(STR, 40.0), target=FT)
TT = empty("thermoT", tuple(THP + V(0, 0, 0.15)))
area("t_key", tuple(THP + V(-0.4, -0.5, 0.5)), 0.4, (1.0, 0.85, 0.7), lights_for(rng("thermo"), 8.0), target=TT)
# rentgen
HT = empty("xrT"); clh = HT.constraints.new("COPY_LOCATION"); clh.target = chestT
area("X_key", (1.4, -1.6, 2.0), 1.2, (0.8, 0.9, 1.0), lights_for(XR, 30.0), target=HT)
area("X_rim", (-1.2, 1.2, 1.6), 1.2, (0.3, 0.55, 1.0), lights_for(XR, 35.0), target=HT)
alarm_l = point("alarm", (0, -0.3, 1.9), 0.3, (1.0, 0.05, 0.03), [(1, 0)])
for f in range(a0, a1 + 1, 6):
    alarm_l.data.energy = 60.0; alarm_l.data.keyframe_insert("energy", frame=f)
    alarm_l.data.energy = 5.0; alarm_l.data.keyframe_insert("energy", frame=f + 3)
alarm_l.data.energy = 0.0; alarm_l.data.keyframe_insert("energy", frame=a1 + 1)
interp(alarm_l.data, "CONSTANT")
heat_l = point("heatL", (0, -0.6, 1.1), 0.5, (1.0, 0.45, 0.1), [(1, 0)], const=False)
for f, e in ((H0, 0), (H0 + 8, 0), (H1, 90.0), (H1 + 1, 0)): heat_l.data.energy = e; heat_l.data.keyframe_insert("energy", frame=f)
# issiqlik uchqunlari (isish kadri): tanadan yuqoriga ko'tariladi
spark_m = mat("spark", (1.0, 0.5, 0.15), 0.5, emit=6.0)
rs = random.Random(9)
for i in range(70):
    p_ = sphere(f"spark{i}", rs.uniform(0.006, 0.014), (0, 0, 0), spark_m, sub=1)
    x0 = rs.uniform(-0.3, 0.3); y0 = rs.uniform(-0.18, 0.18); z0 = rs.uniform(0.3, 1.5); fs = rs.randint(H0, H1 - 20)
    key(p_, fs, loc=(x0, y0, z0)); key(p_, fs + 30, loc=(x0 * 1.6, y0 * 1.6 - 0.1, z0 + rs.uniform(0.4, 0.9)))
    vis(p_, [(max(fs, F_ISSIQ - 10), min(fs + 30, H1))], recursive=False)
# tish studiyasi
MT_ = empty("mthT", tuple(MTH + V(0, -0.2, 0)))
area("m_key", tuple(MTH + V(-0.8, -1.4, 1.2)), 1.0, (1.0, 0.95, 0.9), lights_for(MTR, 60.0), target=MT_)
area("m_rim", tuple(MTH + V(1.0, 0.4, 0.6)), 1.0, (0.5, 0.7, 1.0), lights_for(MTR, 70.0), target=MT_)
area("m_low", tuple(MTH + V(0.2, -1.0, -0.9)), 1.0, (1.0, 0.4, 0.35), lights_for(MTR, 25.0), target=MT_)
# mushak tolalari
MT2 = empty("fibT", tuple(FIB))
area("F_key", tuple(FIB + V(-2.0, -3.0, 3.0)), 3.0, (1.0, 0.75, 0.65), lights_for(FBR, 700.0), target=MT2)
area("F_rim", tuple(FIB + V(2.5, 3.0, 1.5)), 3.0, (0.5, 0.7, 1.0), lights_for(FBR, 600.0), target=MT2)
# sport zali
GT = empty("gymT", (0, 0, 1.0))
area("g_key", (-1.5, -1.8, 3.0), 2.0, (1.0, 0.95, 0.9), lights_for(GYR, 260.0), target=GT)
area("g_top", (0.5, 1.0, 3.3), 3.0, (0.9, 0.95, 1.0), lights_for(GYR, 300.0), target=GT)

# ======================================================================
# 10) RENDER
# ======================================================================
r = sc.render
r.engine = "CYCLES"; sc.cycles.device = "CPU"
sc.cycles.samples = int(os.environ.get("SAMPLES", 8)); sc.cycles.use_adaptive_sampling = True
sc.cycles.use_denoising = True; sc.cycles.max_bounces = 10; sc.cycles.transparent_max_bounces = 32; sc.cycles.transmission_bounces = 10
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
