# Kim kimdan ko'chiryapti? — Zack D. Films uslubida 29.75 s video (714 kadr, 24 fps, 9:16) + logo kartasi (montaj.sh).
# Ovoz: foydalanuvchining o'zbekcha ovozi (Whisper bilan matnga o'girilgan, STORYBOARD.md).
# Asos: zack_test/stul/stul.py (yordamchilar, kameralar) + mixchar.py. Assetlar: zack_test/tools/get_kochirish.sh,
# qog'oz teksturalari: kochirish/paper_tex.py -> /tmp/claude-0/assets/paper/
# Render: OUT=/tmp/claude-0/frames/ SAMPLES=8 PCT=40 /tmp/claude-0/bvenv/bin/python -I zack_test/kochirish/kochirish.py --render
# Sinov:  FRAMES=20,80,300,450,700 PCT=35 OUT=/tmp/claude-0/test/ ... --render
# Voqealar (tovush uchun): EVENTS=/tmp/claude-0/kochirish_events.json ; kamera tekshiruvi: CHECK=1
#
# Joy: sinfxona. Doska -Y devorda (y=-3.7), derazalar +X devorda. O'quvchilar -Y ga (doskaga) qaraydi (Mixamo rot 0).
# Lewis ("siz") partasi (0.35, 0.5), David (Jamol) partasi (-0.35, 0.5) — Lewis'ning o'ng tomonida (-X).
import bpy, math, sys, os, random, json
HERE = os.path.dirname(os.path.abspath(__file__))
ZT = os.path.dirname(HERE)
sys.path.insert(0, ZT)
from mathutils import Vector, Matrix, Euler
import mixchar as mc

R = math.radians
OUT = os.environ.get("OUT", "/tmp/claude-0/frames/")
PH = os.environ.get("PH_DIR", "/tmp/claude-0/assets/ph/")
PAPER = os.environ.get("PAPER_DIR", "/tmp/claude-0/assets/paper/")
FONT = os.environ.get("HAND_FONT", "/tmp/claude-0/assets/fonts/Caveat.ttf")
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = 24
END = 714
sc.frame_start, sc.frame_end = 1, END

# ---------------- kadrlar (ovoz so'zlariga bog'langan, STORYBOARD.md) ----------------
SHOTS = [(1, "lean"), (46, "caught"), (73, "away"), (117, "xato"), (142, "seen"), (217, "steps"), (256, "name"),
         (318, "walk"), (370, "submit"), (396, "call"), (466, "raise"), (496, "both"), (536, "lookJ"), (557, "lookT"),
         (587, "lower"), (636, "lower2"), (662, "who")]
S = {}
for i, (f, n) in enumerate(SHOTS):
    S[n] = (f, (SHOTS[i + 1][0] - 1) if i + 1 < len(SHOTS) else END)
def rng(*names): return [S[n] for n in names]

# ---------------- yordamchilar (kino.py dan) ----------------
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

def mat(name, col, rough=0.5, metal=0.0, emit=0.0, alpha=1.0, coat=0.0, sheen=0.0, emit_col=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal; b.inputs["Alpha"].default_value = alpha
    b.inputs["Coat Weight"].default_value = coat; b.inputs["Sheen Weight"].default_value = sheen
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

def cyl(name, r, depth, loc, m, rot=(0, 0, 0), parent=None, verts=32):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=(0, 0, 0))
    o = bpy.context.object; o.name = name; o.data.materials.append(m)
    o.location = loc; o.rotation_euler = [R(a) for a in rot]
    for p in o.data.polygons: p.use_smooth = True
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
    root = empty(os.path.basename(path).split(".")[0] + "_grp", loc)
    for o in new:
        if o.parent is None: o.parent = root
    root.rotation_euler.z = R(rot_z); root.scale = scale if isinstance(scale, tuple) else (scale,) * 3
    return root

def noisy(o, strength=0.05, scale=0.5):
    t = bpy.data.textures.new(o.name + "_n", "CLOUDS"); t.noise_scale = scale
    d = o.modifiers.new("d", "DISPLACE"); d.texture = t; d.strength = strength; d.texture_coords = "LOCAL"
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

def point(name, loc, r, col, keys):
    l = bpy.data.objects.new(name, bpy.data.lights.new(name, "POINT")); sc.collection.objects.link(l)
    l.data.shadow_soft_size = r; l.data.color = col; l.location = loc; l.visible_camera = False
    for f, e in keys: l.data.energy = e; l.data.keyframe_insert("energy", frame=f)
    interp(l.data, "CONSTANT")
    return l

def spot(name, loc, target, col, keys, angle=50, blend=0.6, r=0.05):
    l = bpy.data.objects.new(name, bpy.data.lights.new(name, "SPOT")); sc.collection.objects.link(l)
    l.data.spot_size = R(angle); l.data.spot_blend = blend; l.data.color = col; l.location = loc
    l.data.shadow_soft_size = r; l.visible_camera = False
    for f, e in keys: l.data.energy = e; l.data.keyframe_insert("energy", frame=f)
    interp(l.data, "CONSTANT")
    t = l.constraints.new("TRACK_TO"); t.target = target; t.track_axis = "TRACK_NEGATIVE_Z"; t.up_axis = "UP_Y"
    return l

def lights_for(ranges, energy):
    keys = [(1, 0)]
    for a, b in ranges: keys += [(a, energy), (b + 1, 0)]
    return keys

def ease(t): return t * t * (3 - 2 * t)
def V(*a): return Vector(a)
def lerp(a, b, t): return a + (b - a) * t
def join(parts, name):
    for p in parts:
        bpy.context.view_layer.objects.active = p
        for m in list(p.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.ops.object.select_all(action="DESELECT")
    for p in parts: p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    o = bpy.context.object; o.name = name
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return o


def import_ph(aid, loc, rot_z=0.0, scale=1.0):
    return import_gltf(os.path.join(PH, aid, aid + ".gltf"), loc, rot_z, scale)
def A_(f, inplace=True):
    a = mc.load_action(f, inplace); sc.render.fps = 24; return a
def strip(arm, act, start, end, speed=1.0, src=None):
    s = mc.add_strip(arm, act, start, speed=speed, blend=0, hold=False, src=src)
    n = end - start + 1
    ln = ((s.action_frame_end - s.action_frame_start) * s.scale)
    s.repeat = max(0.05, n / ln)
    s.blend_in = s.blend_out = 0; s.use_auto_blend = False
    return s
def strip_once(arm, act, start, end, speed, src):
    """bir marta o'ynaydi; end gacha oxirgi pozani ushlab turadi"""
    s = mc.add_strip(arm, act, start, speed=speed, blend=0, hold=False, src=src)
    s.blend_in = s.blend_out = 0; s.use_auto_blend = False
    e1 = int(start + (src[1] - src[0]) * s.scale) + 1
    if e1 < end:
        h = mc.add_strip(arm, act, e1, speed=1.0, blend=0, hold=False, src=(src[1] - 1, src[1]))
        h.blend_in = h.blend_out = 0; h.use_auto_blend = False
        h.repeat = max(1.0, (end - e1 + 1) / h.scale)
    return s
def load(name, file, scale=1.0):
    root, arm, ms = mc.load_character(name, file); sc.render.fps = 24
    root.scale = (scale,) * 3
    return root, arm, ms
def W(arm, b, f):
    sc.frame_set(f); return arm.matrix_world @ arm.pose.bones["mixamorig:" + b].head
def HP(arm, f, off, bone="Head"):
    """Head fazosidagi nuqta (X chap, Y tepa, Z old; metr) -> dunyo"""
    sc.frame_set(f)
    M = arm.matrix_world @ arm.pose.bones["mixamorig:" + bone].matrix
    o = M.translation; x = M.col[0].xyz.normalized(); y = M.col[1].xyz.normalized(); z = M.col[2].xyz.normalized()
    return o + x * off[0] + y * off[1] + z * off[2]
def place(root, f, loc, rz=0.0):
    key(root, f, loc=tuple(loc), rot=(0, 0, rz))
def face(a, b):
    """a -> b yo'nalishiga qaratish uchun root z burilishi (gradus); qahramon rot 0 da -Y ga qaraydi."""
    d = Vector(b) - Vector(a); return math.degrees(math.atan2(d.x, -d.y))
def wrap(a): return (a + 180) % 360 - 180
def additive(arm, name, bone, keys):
    """keys: [(f, (rx, ry, rz) gradus)] — bone ga qo'shimcha burilish (quaternion, NLA COMBINE)."""
    ad = arm.animation_data; act = bpy.data.actions.new(name)
    prev = ad.action; prev_slot = ad.action_slot if prev else None
    ad.action = act
    pb = arm.pose.bones["mixamorig:" + bone]; pb.rotation_mode = "QUATERNION"
    for f, e in keys:
        pb.rotation_quaternion = Euler([R(a) for a in e]).to_quaternion(); pb.keyframe_insert("rotation_quaternion", frame=f)
    ad.action = prev
    if prev and prev_slot: ad.action_slot = prev_slot
    tr = ad.nla_tracks.new(); tr.name = name; st = tr.strips.new(name, int(keys[0][0]), act)
    if hasattr(st, "action_slot") and act.slots: st.action_slot = act.slots[0]
    st.blend_type = "COMBINE"; st.extrapolation = "NOTHING"
    return st
UPPER = ("Shoulder", "Arm", "ForeArm", "Hand")
def upper_only(act, name):
    a2 = act.copy(); a2.name = name
    for fc in list(mc._fcurves(a2)):
        bn = fc.data_path.split('"')[1] if '"' in fc.data_path else ""
        if not any(k in bn for k in UPPER): mc._channelbag_remove(a2, fc)
    return a2
def bend(arm, name, f0, f1, amt=1.0, ramp=8):
    """oldinga engashish (yel chiqarish pozasi): umurtqa X bo'yicha"""
    for bn, a in (("Spine", 38), ("Spine1", 22), ("Spine2", 14), ("Neck", -18)):
        additive(arm, f"{name}_{bn}_{f0}", bn, [(f0, (0, 0, 0)), (f0 + ramp, (a * amt, 0, 0)), (f1, (a * amt, 0, 0)), (f1 + 1, (0, 0, 0))])

def copy_tree(grp, loc, rot_z=0.0, scale=(1, 1, 1)):
    """import qilingan guruhning nusxasi (mesh ulashiladi — tez)"""
    root = empty(grp.name + "_c", loc); root.rotation_euler.z = R(rot_z); root.scale = scale
    for ch in grp.children:
        n = ch.copy(); sc.collection.objects.link(n); n.parent = root
    return root

# ======================================================================
# 1) SINFXONA
# ======================================================================
X0, X1, Y0, Y1, ZC = -3.5, 3.6, -3.7, 3.3, 3.0
CX, CY = (X0 + X1) / 2, (Y0 + Y1) / 2
floor_m = pbr("floor", "laminate_floor_02", 0.6, tint=(0.9, 0.82, 0.72))
wall_m = pbr("wall", "painted_plaster_wall", 0.5, tint=(0.95, 0.9, 0.78))
wall_low = pbr("wall_low", "painted_plaster_wall", 0.5, tint=(0.35, 0.55, 0.62))   # pastki panel: moviy-yashil
ceil_m = mat("ceil", (0.92, 0.92, 0.9), 0.8)
frame_m = mat("frame_m", (0.75, 0.75, 0.74), 0.35, metal=0.7)
box("floor", (X1 - X0 + 2, Y1 - Y0 + 2, 0.1), (CX, CY, -0.05), floor_m)
box("ceil", (X1 - X0 + 2, Y1 - Y0 + 2, 0.1), (CX, CY, ZC + 0.05), ceil_m)
for nm, sz, loc in (("wallW", (0.2, Y1 - Y0 + 0.4, ZC), (X0 - 0.1, CY, ZC / 2)),
                    ("wallN", (X1 - X0 + 0.4, 0.2, ZC), (CX, Y1 + 0.1, ZC / 2)),
                    ("wallS", (X1 - X0 + 0.4, 0.2, ZC), (CX, Y0 - 0.1, ZC / 2))):
    box(nm, sz, loc, wall_m)
# pastki panel (1 m) — ikki rangli maktab devori
box("dadoW", (0.02, Y1 - Y0, 1.0), (X0 + 0.01, CY, 0.5), wall_low)
box("dadoN", (X1 - X0, 0.02, 1.0), (CX, Y1 - 0.01, 0.5), wall_low)
box("dadoS", (X1 - X0, 0.02, 1.0), (CX, Y0 + 0.01, 0.5), wall_low)
# +X devor: derazalar (tashqarida HDRI)
WS0, WS1 = 0.95, 2.55
box("winLow", (0.2, Y1 - Y0, WS0), (X1 + 0.1, CY, WS0 / 2), wall_low)
box("winHigh", (0.2, Y1 - Y0, ZC - WS1), (X1 + 0.1, CY, (WS1 + ZC) / 2), wall_m)
box("sill", (0.3, Y1 - Y0, 0.04), (X1 + 0.02, CY, WS0 + 0.02), mat("sill_m", (0.9, 0.9, 0.88), 0.4))
for y in [Y0 + 0.04 + (Y1 - Y0 - 0.08) * i / 5 for i in range(6)]:
    box("mull", (0.14, 0.08, WS1 - WS0), (X1 + 0.05, y, (WS0 + WS1) / 2), frame_m)
box("winRail", (0.12, Y1 - Y0, 0.05), (X1 + 0.05, CY, 1.75), frame_m)
# doska (-Y devor)
BW, BH, BZ = 3.6, 1.25, 1.55
box("board_frame", (BW + 0.12, 0.05, BH + 0.12), (0, Y0 + 0.025, BZ), mat("bframe", (0.55, 0.42, 0.28), 0.5), bevel=0.01)
board_m = bpy.data.materials.new("board"); board_m.use_nodes = True
N = board_m.node_tree.nodes; L = board_m.node_tree.links; b = N["Principled BSDF"]
tcb = N.new("ShaderNodeTexCoord"); nzb = N.new("ShaderNodeTexNoise"); nzb.inputs["Scale"].default_value = 3.0; nzb.inputs["Detail"].default_value = 6
L.new(tcb.outputs["Object"], nzb.inputs["Vector"])
rb = N.new("ShaderNodeValToRGB"); rb.color_ramp.elements[0].color = (0.035, 0.11, 0.07, 1); rb.color_ramp.elements[1].color = (0.11, 0.2, 0.15, 1)
L.new(nzb.outputs["Fac"], rb.inputs[0]); L.new(rb.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.85
box("board", (BW, 0.02, BH), (0, Y0 + 0.055, BZ), board_m)
box("chalk_tray", (BW, 0.08, 0.03), (0, Y0 + 0.08, BZ - BH / 2 - 0.05), mat("tray", (0.55, 0.42, 0.28), 0.5))
chalk_m = mat("chalk", (0.92, 0.92, 0.88), 0.95, emit=0.25, emit_col=(0.9, 0.9, 0.85))
try:
    fnt = bpy.data.fonts.load(FONT)
except Exception:
    fnt = None
def chalk_text(txt, loc, size, align="CENTER"):
    cu = bpy.data.curves.new("txt", "FONT"); cu.body = txt; cu.size = size; cu.align_x = align; cu.align_y = "CENTER"
    if fnt: cu.font = fnt
    cu.extrude = 0.0005
    o = bpy.data.objects.new("chalk_" + txt[:6], cu); sc.collection.objects.link(o)
    o.location = loc; o.rotation_euler = (R(90), 0, 0); o.data.materials.append(chalk_m)
    return o
chalk_text("NAZORAT ISHI", (0, Y0 + 0.07, BZ + 0.38), 0.26)
chalk_text("19-dekabr", (1.25, Y0 + 0.07, BZ + 0.45), 0.13)
chalk_text("a² + b² = c²", (-1.0, Y0 + 0.07, BZ - 0.05), 0.18)
chalk_text("2x + 5 = 15", (0.95, Y0 + 0.07, BZ - 0.08), 0.16)
chalk_text("Telefonlar o'chirilsin!", (0, Y0 + 0.07, BZ - 0.42), 0.12)
clk = import_ph("wall_clock", (0, Y0 + 0.01, 2.6), 180, 1.3)
for o in clk.children_recursive:
    if "second" in o.name:                      # sekundomer aylanadi
        o.rotation_mode = "XYZ"
        for f in (1, END):
            o.rotation_euler.y = R(-6 * (f - 1) / 24.0 * 1.0) if f > 1 else 0; o.keyframe_insert("rotation_euler", index=1, frame=f)
        interp(o, "LINEAR")
# devordagi plakatlar (-X devor)
def poster(txt, y, z, col, w=0.8, h=1.0):
    box("poster", (0.01, w, h), (X0 + 0.01, y, z), mat("poster_m", col, 0.7))
    cu = bpy.data.curves.new("ptxt", "FONT"); cu.body = txt; cu.size = 0.09; cu.align_x = "CENTER"; cu.align_y = "CENTER"
    o = bpy.data.objects.new("ptxt", cu); sc.collection.objects.link(o)
    o.location = (X0 + 0.02, y, z); o.rotation_euler = (R(90), 0, R(-90)); o.data.materials.append(mat("ptxt_m", (0.05, 0.05, 0.06), 0.6))
poster("PIFAGOR\nTEOREMASI\n\na² + b² = c²", -1.6, 1.75, (0.95, 0.85, 0.4))
poster("KO'PAYTIRISH\nJADVALI", 0.4, 1.75, (0.55, 0.78, 0.95))
poster("BILIM —\nKUCH", 2.2, 1.75, (0.95, 0.6, 0.5))
for p in ((X1 - 0.35, Y0 + 0.4), (X1 - 0.35, Y1 - 0.4), (X0 + 0.4, Y1 - 0.4)):
    import_ph("potted_plant_01", (p[0], p[1], 0), random.uniform(0, 360), 1.6)
# shift chiroq panellari
panel_m = mat("ceil_panel", (1, 1, 1), emit=5.0)
for x in (-1.9, 0.0, 1.9):
    for y in (-2.0, 0.2, 2.2):
        plane("cpanel", (1.2, 0.6), (x, y, ZC - 0.005), panel_m, rot=(180, 0, 0))

# partalar va stullar
DESK_ZS = 0.89                                    # 0.882 m balandlik -> 0.785 m
TOPZ = 0.882 * DESK_ZS
COLS = [-2.25, -1.55, -0.35, 0.35, 1.55, 2.25]
ROWS = [-0.9, 0.5, 1.9]
desk_src = import_ph("SchoolDesk_01", (0, 0, -50))
chair_src = import_ph("SchoolChair_01", (0, 0, -50))
DESKS = {}
for y in ROWS:
    for x in COLS:
        DESKS[(x, y)] = copy_tree(desk_src, (x, y, 0), 0, (1, 1, DESK_ZS))
        copy_tree(chair_src, (x, y + 0.5, 0), 0)
for g in (desk_src, chair_src):
    for o in [g] + list(g.children_recursive): o.hide_render = True
# o'qituvchi stoli
TD = V(0, -2.45, 0)
import_ph("WoodenTable_01", tuple(TD), 0, (1.0, 1.0, 1.35))
TTOP = 0.549 * 1.35
LD, DD = V(0.35, 0.5, 0), V(-0.35, 0.5, 0)       # Lewis va David partalari

# qog'ozlar
def img_mat(name, fn, rough=0.75):
    m = bpy.data.materials.new(name); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links; b = N["Principled BSDF"]
    t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(PAPER, fn))
    L.new(t.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = 0.25
    return m, N, L, b, t
m_jamol = img_mat("p_jamol", "test_jamol.png")[0]
m_blank = img_mat("p_blank", "test_blank.png")[0]
# Lewis varag'i: "Jamol" qo'lyozmasi chapdan o'ngga ochiladi (REVEAL 0..1)
m_lewis, N, L, b, tb = img_mat("p_lewis", "test_lewis.png")
NB = json.load(open(os.path.join(PAPER, "name_box.json")))
tn = N.new("ShaderNodeTexImage"); tn.image = bpy.data.images.load(os.path.join(PAPER, "name_jamol.png"))
uvn = N.new("ShaderNodeUVMap"); sepu = N.new("ShaderNodeSeparateXYZ"); L.new(uvn.outputs[0], sepu.inputs[0])
REV = N.new("ShaderNodeValue"); REV.name = "REVEAL"; REV.outputs[0].default_value = 0.0
thr = N.new("ShaderNodeMapRange"); thr.inputs[1].default_value = NB["u0"] - 0.01; thr.inputs[2].default_value = NB["u1"] + 0.005
L.new(REV.outputs[0], thr.inputs[0])
cmp_ = N.new("ShaderNodeMath"); cmp_.operation = "LESS_THAN"; L.new(sepu.outputs[0], cmp_.inputs[0])
thr.inputs[3].default_value = NB["u0"] - 0.01; thr.inputs[4].default_value = NB["u1"] + 0.005
L.new(thr.outputs[0], cmp_.inputs[1])
fac = N.new("ShaderNodeMath"); fac.operation = "MULTIPLY"; L.new(tn.outputs["Alpha"], fac.inputs[0]); L.new(cmp_.outputs[0], fac.inputs[1])
mixn = N.new("ShaderNodeMix"); mixn.data_type = "RGBA"; L.new(fac.outputs[0], mixn.inputs[0])
L.new(tb.outputs[0], mixn.inputs[6]); L.new(tn.outputs[0], mixn.inputs[7]); L.new(mixn.outputs[2], b.inputs["Base Color"])
PW, PHh = 0.21, 0.297
def paper_obj(name, m, loc, rz=180.0, parent=None):
    o = plane(name, (PW, PHh), (0, 0, 0), m)
    o.location = loc; o.rotation_euler = (0, 0, R(rz)); o.parent = parent
    return o
def paper_on(desk, m, name, dx=-0.05, dy=0.03, rz=0.0):
    return paper_obj(name, m, (desk.x + dx, desk.y + dy, TOPZ + 0.002), 180 + rz)
P_LEWIS = paper_on(LD, m_lewis, "paper_lewis", rz=4)
P_DAVID = paper_on(DD, m_jamol, "paper_david", rz=-6)
for (x, y) in DESKS:
    if abs(y - 0.5) < 1e-3 and abs(abs(x) - 0.35) < 1e-3: continue
    paper_on(V(x, y, 0), m_blank, f"paper_{x}_{y}", rz=random.uniform(-10, 10))
# qalam (protsedural): uchi (0,0,0), mahalliy +Z bo'ylab 0.17 m
def make_pencil(name):
    root = empty(name)
    body = cyl(name + "_b", 0.0038, 0.14, (0, 0, 0.022 + 0.07), mat("pencil_y", (0.95, 0.7, 0.08), 0.4, coat=0.4), parent=root, verts=6)
    bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.0038, radius2=0.0006, depth=0.02, location=(0, 0, 0))
    cone = bpy.context.object; cone.name = name + "_wood"; cone.data.materials.append(mat("wood_p", (0.85, 0.65, 0.45), 0.6))
    cone.location = (0, 0, 0.012); cone.rotation_euler = (R(180), 0, 0); cone.parent = root
    cyl(name + "_lead", 0.0009, 0.004, (0, 0, 0.002), mat("lead", (0.08, 0.08, 0.09), 0.35, metal=0.4), parent=root)
    cyl(name + "_fer", 0.0041, 0.012, (0, 0, 0.168), mat("ferrule", (0.75, 0.72, 0.65), 0.25, metal=1.0), parent=root)
    cyl(name + "_er", 0.0039, 0.012, (0, 0, 0.18), mat("eraser", (0.95, 0.5, 0.55), 0.8), parent=root)
    return root
PENCIL = make_pencil("pencil")
PENCIL_DESK = make_pencil("pencil_desk")          # boshqa kadrlarda partada yotadi
PENCIL_DESK.location = (LD.x + 0.12, LD.y - 0.02, TOPZ + 0.004); PENCIL_DESK.rotation_euler = (R(90), 0, R(70))

# ======================================================================
# 2) QAHRAMONLAR
# ======================================================================
IP = dict(inplace=False)
WRITE = A_("Writing.fbx", **IP); SIT4 = A_("Sitting_Idle_4.fbx", **IP); SIT3 = A_("Sitting_Idle_3.fbx", **IP)
TYPE = A_("Typing.fbx", **IP)
RAISE = A_("Hand_Raising.fbx"); TALK = A_("Talking.fbx"); THINK = A_("Thinking.fbx"); LOOKD = A_("Looking_Down.fbx")
WALK = A_("Walking.fbx"); IDLE = A_("Standing_Idle.fbx")
RAISE_UP = upper_only(RAISE, "Hand_Raising_upper")
# o'tirish: stul (parta + 0.5). Hips stul markazidan 0.02 m oldinda
HIPS_REL = {"write": V(0.05, -0.18, 0.61), "sit4": V(0.0, -0.04, 0.58), "sit3": None, "type": V(0.0, -0.03, 0.54)}
def seat(desk, kind, back=0.0):
    h = HIPS_REL[kind]
    return V(desk.x - h.x, desk.y + 0.5 - 0.02 - h.y + back, 0.61 - h.z)

# --- Lewis ("siz") ---
lroot, lewis, lms = load("lewis", "Lewis.fbx")
f_walk0, f_walk1 = S["walk"]; f_sub0, f_sub1 = S["submit"]
strip(lewis, WRITE, 1, f_walk0 - 1, 0.9)
place(lroot, 1, seat(LD, "write"))
# lean: o'ngga (Jamol qog'ozi tomon) engashadi va boshini buradi
def look_head(arm, rz, at_pos, target, f_on, f_off, ramp=8, frac=1.0, pf=1.0, base_z=1.15, name=""):
    d = target - (at_pos + V(0, 0, base_z))
    yaw = wrap(math.degrees(math.atan2(d.x, -d.y)) - rz) * frac
    yaw = max(-120, min(120, yaw))
    pitch = -math.degrees(math.atan2(d.z, math.hypot(d.x, d.y))) * pf
    for bn, k, kp in (("Spine2", 0.3, 0.0), ("Neck", 0.35, 0.15), ("Head", 0.35, 0.25)):
        additive(arm, f"{arm.name}_{bn}_{name}{f_on}", bn, [(f_on, (0, 0, 0)), (f_on + ramp, (pitch * kp, yaw * k, 0)), (f_off, (pitch * kp, yaw * k, 0)), (f_off + 1, (0, 0, 0))])
LSEAT = seat(LD, "write")
D_PAPER = V(*P_DAVID.location)
AWAY = 86                                          # "ko'zini olib qochadi": boshini keskin olib qochadi
LEAN = float(os.environ.get("LEAN", 1.0))
for bn, a in (("Spine", 9), ("Spine1", 7), ("Spine2", 5)):
    additive(lewis, f"lew_lean_{bn}", bn, [(1, (4, 0, -a * LEAN)), (AWAY - 1, (4, 0, -a * LEAN)), (AWAY + 3, (-3, 0, 2)), (S["seen"][1], (-3, 0, 2)), (S["seen"][1] + 1, (0, 0, 0))])
look_head(lewis, 0, LSEAT, D_PAPER, 1, AWAY - 1, ramp=1, frac=1.0, pf=0.6, name="cp")
# away: boshini chapga-tepaga (shift / oldinga) "hech narsa bo'lmagandek"
for bn, e in (("Neck", (-8, 14, 0)), ("Head", (-14, 20, 3))):
    additive(lewis, f"lew_away_{bn}", bn, [(AWAY - 1, (0, 0, 0)), (AWAY + 3, e), (S["seen"][1], e), (S["seen"][1] + 1, (0, 0, 0))])
# name: qalam bilan "Jamol" yozadi — o'ng qo'l qalamga IK
NAME_F0, NAME_F1 = 272, 312
pc = V(*P_LEWIS.location); prz = P_LEWIS.rotation_euler.z
def paper_pt(u, v):
    """varaq UV (0..1) -> dunyo nuqtasi"""
    lx, ly = (u - 0.5) * PW, (v - 0.5) * PHh
    c, s_ = math.cos(prz), math.sin(prz)
    return V(pc.x + c * lx - s_ * ly, pc.y + s_ * lx + c * ly, TOPZ + 0.003)
VB = NB["v0"] + 0.25 * (NB["v1"] - NB["v0"])
PDIR = V(-0.32, 0.42, 0.85).normalized()           # qalam uchidan tepasiga (o'ng qo'l)
PENCIL.rotation_mode = "QUATERNION"; PENCIL.rotation_quaternion = PDIR.to_track_quat("Z", "Y")
n0, n1 = S["name"]
WRIST = empty("wrist_tgt"); WR_OFF = V(*[float(x) for x in os.environ.get("WR_OFF", "-0.09,0.09,0.05").split(",")])   # bilak qalam uchidan o'ngda-orqada (Lewis o'ngi = -X)
for f in range(n0, n1 + 1):
    r_ = min(1, max(0, (f - NAME_F0) / (NAME_F1 - NAME_F0)))
    u = NB["u0"] + (NB["u1"] - NB["u0"]) * r_
    wig = 0.55 * math.sin((f - NAME_F0) * 1.9) if 0 < r_ < 1 else 0.0
    lift = 0.0 if 0 < r_ < 1 else 0.006
    p = paper_pt(u, VB + (NB["v1"] - NB["v0"]) * wig) + V(0, 0, lift)
    key(PENCIL, f, loc=tuple(p))
    key(WRIST, f, loc=tuple(p + WR_OFF))
    REV.outputs[0].default_value = r_; REV.outputs[0].keyframe_insert("default_value", frame=f)
REV.outputs[0].default_value = 1.0; REV.outputs[0].keyframe_insert("default_value", frame=n1 + 1)
interp(PENCIL, "LINEAR"); interp(WRIST, "LINEAR")
ik = lewis.pose.bones["mixamorig:RightForeArm"].constraints.new("IK"); ik.target = WRIST; ik.chain_count = 2; ik.use_tail = True
ik.influence = 0; ik.keyframe_insert("influence", frame=n0 - 1); ik.influence = 1; ik.keyframe_insert("influence", frame=n0)
ik.keyframe_insert("influence", frame=n1); ik.influence = 0; ik.keyframe_insert("influence", frame=n1 + 1)
TIPT = empty("tip_tgt"); TIPT.parent = PENCIL; TIPT.location = (0, 0, 0.0)
dt = lewis.pose.bones["mixamorig:RightHand"].constraints.new("DAMPED_TRACK"); dt.target = TIPT; dt.track_axis = "TRACK_Y"
dt.influence = 0; dt.keyframe_insert("influence", frame=n0 - 1); dt.influence = 0.85; dt.keyframe_insert("influence", frame=n0)
dt.keyframe_insert("influence", frame=n1); dt.influence = 0; dt.keyframe_insert("influence", frame=n1 + 1)
LEW_ACT = lewis.animation_data.action; LEW_SLOT = lewis.animation_data.action_slot if LEW_ACT else None
# barmoqlar qalamni ushlaydi (bukish)
vis(PENCIL, [S["name"]]); vis(PENCIL_DESK, [(1, n0 - 1)])
# walk: o'qituvchi stoliga yuradi (yo'lak x=0.95), qog'oz o'ng qo'lda
WP = [V(0.95, 0.75, 0), V(0.95, -1.05, 0), V(0.42, -1.78, 0)]
seglen = [(WP[i + 1] - WP[i]).length for i in range(2)]; TOT = sum(seglen)
strip(lewis, WALK, f_walk0, f_walk1, 1.0)
nW = f_walk1 - f_walk0
TURN_A = face(WP[1], WP[2])
for f in range(f_walk0, f_walk1 + 1):
    d = TOT * (f - f_walk0) / nW
    if d <= seglen[0]: p = lerp(WP[0], WP[1], d / seglen[0])
    else: p = lerp(WP[1], WP[2], (d - seglen[0]) / seglen[1])
    a = TURN_A * ease(min(1, max(0, (d - seglen[0] + 0.3) / 0.6)))
    key(lroot, f, loc=tuple(p), rot=(0, 0, a))
# submit: stol oldida (qadamni davom ettirib to'xtaydi)
place(lroot, f_sub0, WP[2] + V(0.0, -0.05, 0), TURN_A)
strip(lewis, IDLE, f_sub0, f_sub1, 0.8)
# call .. who: partasida o'tiradi (Sitting_Idle_4), qo'l ko'taradi/tushiradi
strip(lewis, SIT4, S["call"][0], END, 0.7)
place(lroot, S["call"][0], seat(LD, "sit4", 0.08))
LRAISE0 = 464; LRAISE_SP = 1.3
LOWER0 = 590; LOWER_SP = 0.62
def raise_lower(arm, r0, rsp, l0, lsp):
    s1 = mc.add_strip(arm, RAISE_UP, r0, speed=rsp, blend=0, hold=False, src=(1, 30))
    s1.blend_in = 4; s1.blend_out = 0; s1.use_auto_blend = False
    e1 = int(r0 + 29 * s1.scale) + 1
    h = mc.add_strip(arm, RAISE_UP, e1, speed=1.0, blend=0, hold=False, src=(30, 50))
    h.blend_in = h.blend_out = 0; h.use_auto_blend = False; h.repeat = max(1.0, (l0 - e1) / (20 * h.scale))
    s2 = mc.add_strip(arm, RAISE_UP, l0, speed=lsp, blend=0, hold=False, src=(50, 92))
    s2.blend_in = 0; s2.blend_out = 10; s2.use_auto_blend = False
    return int(r0 + (25 - 1) * s1.scale), int(l0 + 42 * s2.scale)
L_PEAK, L_DOWN = raise_lower(lewis, LRAISE0, LRAISE_SP, LOWER0, LOWER_SP)
LS4 = seat(LD, "sit4", 0.08)
# lookJ: Jamolga qaraydi; lookT: o'qituvchiga (kameraga) qaraydi
LJ = S["lookJ"][0] + 2; LT_ = S["lookT"][0] + 2
DFACE_EST = V(DD.x, DD.y + 0.55, 1.15)
for bn, e in (("Neck", (0, -22, 0)), ("Head", (2, -30, 0))):
    additive(lewis, f"lew_lj_{bn}", bn, [(LJ - 1, (0, 0, 0)), (LJ + 3, e), (LT_ - 1, e), (LT_ + 3, (-6, 0, 0)), (S["lower"][1], (-6, 0, 0)), (S["lower"][1] + 1, (0, 0, 0))])
lewis.animation_data.action = LEW_ACT
if LEW_ACT and LEW_SLOT: lewis.animation_data.action_slot = LEW_SLOT
interp(lroot, "CONSTANT")
for fc in fcurves(lroot):
    for k in fc.keyframe_points:
        if f_walk0 <= k.co.x < f_walk1: k.interpolation = "LINEAR"
# qog'oz: partada -> qo'lda -> stolga tushadi -> Kate qo'lida
vis(P_LEWIS, [(1, f_walk0 - 1)])
P_HAND = paper_obj("paper_hand", m_lewis, (0, 0, 0), 0)
ch_ = P_HAND.constraints.new("CHILD_OF"); ch_.target = lewis; ch_.subtarget = "mixamorig:RightHand"
ch_.use_scale_x = ch_.use_scale_y = ch_.use_scale_z = False; ch_.inverse_matrix = Matrix.Identity(4)
P_HAND.location = (0.0, 0.1, 0.03); P_HAND.rotation_euler = (R(90), 0, R(0))
REV.outputs[0].keyframe_insert("default_value", frame=END)
vis(P_HAND, [(f_walk0, f_sub0 + 1)])
SLAP = 377                                           # "topshiring" 15.68 s
P_DROP = paper_obj("paper_drop", m_lewis, (0, 0, 0), 0)
LAND = V(TD.x + 0.18, TD.y + 0.12, TTOP + 0.002)
for f in range(f_sub0, f_sub1 + 1):
    if f < SLAP:
        t = (f - f_sub0) / (SLAP - f_sub0); u = t * t
        p = lerp(LAND + V(0.05, 0.28, 0.32), LAND, u); rx = 35 * (1 - u); rz = 170 + 12 * (1 - u)
    else:
        k = f - SLAP; p = LAND + V(-0.004 * min(k, 3), -0.006 * min(k, 3), 0.004 * math.exp(-k / 1.5) * abs(math.sin(k * 1.8))); rx = 0; rz = 170 - 1.5 * min(k, 3)
    key(P_DROP, f, loc=tuple(p), rot=(rx, 0, rz))
vis(P_DROP, [(f_sub0 + 2, f_sub1), (S["who"][0], END)])
SLAP_DUST = LAND

# --- David (Jamol) ---
droot, david, dms = load("david", "David.fbx")
strip(david, WRITE, 1, S["call"][0] - 1, 1.05, src=(20, 150))
DSEAT = seat(DD, "write")
place(droot, 1, DSEAT)
SNAP = 50                                            # "qo'lga tushsangiz": boshini keskin Lewis'ga buradi
LFACE_EST = V(LD.x, LD.y + 0.3, 1.05)
for bn, e in (("Spine2", (-2, 8, 0)), ("Neck", (-4, 20, 0)), ("Head", (-6, 28, 0))):
    additive(david, f"dav_snap_{bn}", bn, [(SNAP - 1, (0, 0, 0)), (SNAP + 2, e), (S["seen"][1], e), (S["seen"][1] + 6, (0, 0, 0))])
strip(david, SIT4, S["call"][0], END, 0.75)
place(droot, S["call"][0], seat(DD, "sit4", 0.08))
DRAISE0 = 499; DLOWER0 = 640
D_PEAK, D_DOWN = raise_lower(david, DRAISE0, 1.2, DLOWER0, 0.75)
# lookJ: David ham Lewis'ga qaraydi; lookT: ikkalasi o'qituvchiga
for bn, e in (("Neck", (0, 18, 0)), ("Head", (2, 24, 0))):
    additive(david, f"dav_lj_{bn}", bn, [(LJ + 1, (0, 0, 0)), (LJ + 5, e), (LT_ + 1, e), (LT_ + 5, (-6, 0, 0)), (END, (-6, 0, 0))])
interp(droot, "CONSTANT")

# --- orqa fondagi o'quvchilar ---
EXTRA = [("megan", "Megan.fbx", V(1.55, -0.9, 0), "write", 0.8), ("jody", "Jody.fbx", V(-1.55, 0.5, 0), "type", 0.6),
         ("joe", "Joe.fbx", V(0.35, 1.9, 0), "write", 1.1)]
XP = {}
for nm, fl, dsk, kind, sp in EXTRA:
    rt, ar, _ = load(nm, fl); XP[nm] = (rt, ar)
    strip(ar, WRITE if kind == "write" else TYPE, 1, END, sp, src=(1, 150) if kind == "write" else (1, 490))
    place(rt, 1, seat(dsk, kind)); interp(rt, "CONSTANT")
    # who: hammasi bir-biriga qaraydi
    look_head(ar, 0, seat(dsk, kind), (LFACE_EST + DFACE_EST) / 2, S["who"][0] + random.randint(0, 6), END, ramp=10, frac=0.8, name="who")

# --- Kate (o'qituvchi) ---
kroot, kate, kms = load("kate", "Kate.fbx")
KPOS = V(TD.x - 0.1, TD.y - 0.55, 0)
place(kroot, 1, KPOS, 180)
strip(kate, LOOKD, 1, S["call"][0] - 1, 0.7)
strip(kate, TALK, S["call"][0], S["who"][0] - 1, 0.75)
strip(kate, THINK, S["who"][0], END, 0.9, src=(1, 70))
CALLUP = 444                                         # "chaqirganda": qog'ozdan boshini ko'taradi
for bn, e in (("Neck", (14, 0, 0)), ("Head", (20, 6, 0))):
    additive(kate, f"kate_read_{bn}", bn, [(S["call"][0], e), (CALLUP - 1, e), (CALLUP + 4, (-4, -4, 0)), (S["call"][1], (-4, -4, 0)), (S["call"][1] + 1, (0, 0, 0))])
# who: ikkala bola orasida boshini u yoq-bu yoqqa buradi
w0 = S["who"][0]
additive(kate, "kate_who", "Head", [(w0, (0, 0, 0)), (w0 + 8, (-6, 22, 4)), (w0 + 22, (-6, 22, 4)), (w0 + 30, (-6, -20, -4)), (w0 + 44, (-6, -20, -4)), (END, (-8, 8, 10))])
interp(kroot, "CONSTANT")
P_KATE = paper_obj("paper_kate", m_lewis, (0, 0, 0), 0)
ck = P_KATE.constraints.new("CHILD_OF"); ck.target = kate; ck.subtarget = "mixamorig:LeftHand"
ck.use_scale_x = ck.use_scale_y = ck.use_scale_z = False; ck.inverse_matrix = Matrix.Identity(4)
P_KATE.location = tuple(float(x) for x in os.environ.get("KP_LOC", "0.0,0.12,0.05").split(","))
P_KATE.rotation_euler = [R(float(x)) for x in os.environ.get("KP_ROT", "90,0,90").split(",")]
vis(P_KATE, [(S["call"][0], S["lower2"][1])])

def matte(objs):
    seen = set()
    for o in objs:
        for ms_ in o.children_recursive:
            if ms_.type != "MESH": continue
            for m in ms_.data.materials:
                if not m or m.name in seen or not m.node_tree: continue
                seen.add(m.name); b = m.node_tree.nodes.get("Principled BSDF")
                if not b: continue
                b.inputs["Specular IOR Level"].default_value = min(b.inputs["Specular IOR Level"].default_value, 0.3)
                if not b.inputs["Roughness"].links: b.inputs["Roughness"].default_value = max(0.6, b.inputs["Roughness"].default_value)
                else:
                    lk = b.inputs["Roughness"].links[0]; mx = m.node_tree.nodes.new("ShaderNodeMath"); mx.operation = "MAXIMUM"
                    mx.inputs[1].default_value = 0.6; m.node_tree.links.new(lk.from_socket, mx.inputs[0]); m.node_tree.links.new(mx.outputs[0], b.inputs["Roughness"])
                b.inputs["Coat Weight"].default_value = 0.0
matte([lroot, droot, kroot] + [XP[n][0] for n in XP])

# submit: zarbdan chang zarrachalari
DUST = []
dmat = mat("dust", (0.9, 0.88, 0.82), 0.9, emit=0.4)
rd = random.Random(5)
for i in range(26):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.0012 + rd.random() * 0.0015, location=(0, 0, 0))
    o = bpy.context.object; o.data.materials.append(dmat)
    ang = rd.uniform(0, 2 * math.pi); sp = rd.uniform(0.25, 0.7); vz = rd.uniform(0.15, 0.6)
    st = LAND + V(math.cos(ang) * 0.11, math.sin(ang) * 0.15, 0.002)
    for k in range(0, f_sub1 - SLAP + 1):
        t = k / 24.0
        key(o, SLAP + k, loc=(st.x + math.cos(ang) * sp * t, st.y + math.sin(ang) * sp * t, st.z + vz * t - 0.6 * t * t))
    key(o, SLAP - 1, loc=tuple(st)); interp(o, "LINEAR")
    vis(o, [(SLAP, f_sub1)]); DUST.append(o)

# ======================================================================
# 3) KAMERALAR
# ======================================================================
CAMS = {}
def camera(name, lens, fstop=None, clip=0.02):
    d = bpy.data.cameras.new(name); d.lens = lens; d.sensor_fit = "VERTICAL"; d.sensor_height = 24; d.clip_start = clip
    d.clip_end = 300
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
def shot(name, lens, fn, fstop=None, clip=0.02, lens_keys=None, shake=0.0, shake_frames=(), seed=1, roll=None):
    a, b = S[name]; c = camera("cam_" + name, lens, fstop, clip); CAMS[name] = c
    rnd = random.Random(seed)
    for f in range(a, b + 1):
        t = (f - a) / max(1, b - a)
        pos, tgt, foc = fn(f, t)
        amp = 0.0
        for kf in shake_frames:
            if 0 <= f - kf < 10: amp = max(amp, shake * (1 - (f - kf) / 10) ** 2)
        if amp: pos = pos + V(rnd.uniform(-amp, amp), rnd.uniform(-amp, amp), rnd.uniform(-amp, amp))
        look(c, f, pos, tgt, roll=(roll(t) if roll else 0.0), focus=foc)
    if lens_keys:
        for t, l in lens_keys: c.data.lens = l; c.data.keyframe_insert("lens", frame=int(a + t * (b - a)))
    return c
def eo(t, k=3.0): return 1 - (1 - t) ** k
def ei(t, k=3.0): return t ** k
def seg(t, a, b): return min(1.0, max(0.0, (t - a) / (b - a)))

LF = lambda f: HP(lewis, f, (0, 0.08, 0.1))
DF = lambda f: HP(david, f, (0, 0.08, 0.1))
KF = lambda f: HP(kate, f, (0, 0.08, 0.1))
# 1 lean (HOOK): Jamol qog'ozi makrosidan crash pull-out -> Lewis engashib mo'ralayotgani
c0, c1 = S["lean"]
def f_lean(f, t):
    u = eo(seg(t, 0.06, 0.42), 2.6)
    near = D_PAPER + V(0.03, -0.05, 0.13)
    far = V(0.05, -0.75, 1.32)
    pos = lerp(near, far, u)
    tgt = lerp(D_PAPER + V(0.0, -0.01, 0), V(0.0, 0.7, 0.92), u)
    return pos, tgt, lerp(D_PAPER, LF(f), u)
shot("lean", 18, f_lean, fstop=4.0, seed=1, roll=lambda t: -8 + 8 * eo(t))
# 2 caught: Jamol yuziga crash zoom (boshini buradi)
def f_caught(f, t):
    d = DF(f); u = eo(min(1, max(0, (f - S["caught"][0]) / 6.0)), 2.5)
    pos = d + lerp(V(0.75, -1.25, 0.08), V(0.3, -0.62, 0.03), u)
    return pos, d, d
shot("caught", 50, f_caught, fstop=2.0, seed=2, shake=0.02, shake_frames=[SNAP + 2])
# 3 away: Lewis yuzi, orbit (orqada xira Jamol)
def f_away(f, t):
    m = LF(f); ang = R(30 - 25 * ease(t))
    pos = m + V(math.sin(ang) * 0.75, -math.cos(ang) * 0.75, -0.03)
    return pos, m + V(0, 0, -0.03), m
shot("away", 50, f_away, fstop=2.0, seed=3, shake=0.008, shake_frames=[AWAY + 2])
# 4 xato: crash zoom-in
x0, x1 = S["xato"]
def f_xato(f, t):
    m = LF(f); u = eo(min(1, (f - x0) / 5.0), 2.5)
    pos = m + lerp(V(0.25, -1.45, 0.05), V(0.05, -0.4, 0.02), u) + V(0, 0.04 * t, 0)
    return pos, m, m
shot("xato", 50, f_xato, fstop=2.0, seed=4, shake=0.02, shake_frames=[x0 + 5])
# 5 seen: Lewis o'ng yelkasi ortidan Jamol yuziga sekin push-in
def f_seen(f, t):
    l = LF(f); d = DF(f)
    pos = l + lerp(V(0.06, 0.42, 0.12), V(-0.06, 0.3, 0.08), ease(t))
    return pos, d, d
shot("seen", 45, f_seen, fstop=2.0, seed=5)
# 6 steps: shift burchagidan kran pastga (keng)
def f_steps(f, t):
    u = eo(t, 2)
    pos = lerp(V(3.1, -3.3, 2.75), V(2.5, -2.7, 1.85), u)
    return pos, lerp(V(0, 0.2, 0.5), V(0.1, 0.6, 0.95), u), V(0.3, 0.5, 1.0)
shot("steps", 16, f_steps, fstop=5.6, seed=6)
# 7 name: qog'oz makrosi, qalam "Jamol" yozadi
NAME_PT = paper_pt((NB["u0"] + NB["u1"]) / 2, (NB["v0"] + NB["v1"]) / 2)
def f_name(f, t):
    NC = V(*[float(x) for x in os.environ.get("NAMECAM", "0.04,0.1,0.26").split(",")])
    pos = NAME_PT + lerp(NC, NC * 0.85, ease(t))
    return pos, NAME_PT + V(-0.01 + 0.02 * t, 0.0, 0), NAME_PT
shot("name", 40, f_name, fstop=8.0, seed=7, clip=0.005)
# 8 walk: poldan past burchak, qog'oz ko'targan Lewis kameraga yuradi
def f_walk(f, t):
    h = W(lewis, "Hips", f)
    pos = lerp(V(1.45, -2.05, 0.22), V(1.3, -2.2, 0.26), ease(t))
    return pos, h + V(0, 0, 0.25), h
shot("walk", 16, f_walk, fstop=4.0, seed=8)
# 9 submit: stol usti makro, qog'oz zarb bilan tushadi
def f_submit(f, t):
    pos = LAND + lerp(V(0.38, -0.32, 0.07), V(0.32, -0.27, 0.065), ease(t))
    return pos, LAND + V(0, 0.02, 0.02), LAND
shot("submit", 24, f_submit, fstop=3.5, seed=9, clip=0.005, shake=0.02, shake_frames=[SLAP])
# 10 call: Kate o'rta plan, sekin push-in
def f_call(f, t):
    k = KF(f)
    pos = k + lerp(V(0.55, 1.25, -0.15), V(0.35, 0.85, -0.1), ease(t))
    return pos, k + V(0, 0, -0.12), k
shot("call", 45, f_call, fstop=2.2, seed=10)
# 11 raise: past burchak, Lewis qo'l ko'taradi
def f_raise(f, t):
    pos = lerp(V(1.1, -0.35, 0.55), V(1.0, -0.2, 0.62), ease(t))
    return pos, LS4 + V(-0.15, 0, 1.25), LF(f)
shot("raise", 20, f_raise, fstop=3.2, seed=11)
# 12 both: o'qituvchi yelkasi ortidan ikkala bola
BOYS = (LS4 + seat(DD, "sit4", 0.08)) / 2 + V(0, 0, 1.2)
def f_both(f, t):
    pos = lerp(V(-0.45, -3.35, 1.62), V(-0.38, -3.15, 1.6), ease(t))
    return pos, BOYS, BOYS
shot("both", 32, f_both, fstop=2.8, seed=12, lens_keys=[(0, 32), (1, 40)])
# 13 lookJ: Lewis yuzi, Jamolga buriladi
def f_lookJ(f, t):
    m = LF(LJ - 2)
    pos = m + lerp(V(-0.44, -0.3, 0.03), V(-0.4, -0.24, 0.03), ease(t))
    return pos, m, m
shot("lookJ", 40, f_lookJ, fstop=2.0, seed=13, shake=0.01, shake_frames=[LJ + 2])
# 14 lookT: o'qituvchi nuqtai nazaridan Lewis — kameraga qaraydi
def f_lookT(f, t):
    m = LF(f); src = KF(LT_) + V(0, 0.1, 0)
    pos = lerp(src, m, 0.25 + 0.2 * ease(t))
    return pos, m, m
shot("lookT", 70, f_lookT, fstop=2.0, seed=14, shake=0.01, shake_frames=[LT_ + 2])
# 15 lower: yon tomondan, qo'l sekin tushadi (orqada Jamol)
def f_lower(f, t):
    m = LF(f)
    pos = lerp(V(1.45, 0.95, 1.35), V(1.3, 0.9, 1.32), ease(t))
    return pos, lerp(m + V(0, 0, 0.15), m + V(0, 0, -0.05), ease(t)), m
shot("lower", 40, f_lower, fstop=2.8, seed=15)
# 16 lower2: Jamol yaqin plan
def f_lower2(f, t):
    d = DF(f)
    pos = d + lerp(V(-0.4, -0.75, 0.15), V(-0.3, -0.62, 0.12), ease(t))
    return pos, d + V(0, 0, 0.05), d
shot("lower2", 45, f_lower2, fstop=2.2, seed=16)
# 17 who: Kate orqasidan tepaga kran, ikkala bola bir xil pozada
def f_who(f, t):
    u = eo(t, 2)
    pos = lerp(V(0.35, -3.4, 1.7), V(0.2, -3.3, 2.65), u)
    return pos, lerp(BOYS + V(0, -0.8, 0.1), BOYS + V(0, -0.5, -0.4), u), BOYS
shot("who", 18, f_who, fstop=4.0, seed=17)
for f, n in SHOTS:
    mk = sc.timeline_markers.new(n, frame=f); mk.camera = CAMS[n]
sc.camera = CAMS["lean"]

# ======================================================================
# 4) YORUG'LIK
# ======================================================================
w = bpy.data.worlds.new("world"); sc.world = w; w.use_nodes = True
N = w.node_tree.nodes; L = w.node_tree.links; bg = N["Background"]
envt = N.new("ShaderNodeTexEnvironment"); envt.image = bpy.data.images.load(PH + "kloofendal_48d_partly_cloudy_puresky.hdr")
mpw = N.new("ShaderNodeMapping"); tcw = N.new("ShaderNodeTexCoord"); L.new(tcw.outputs["Generated"], mpw.inputs[0]); L.new(mpw.outputs[0], envt.inputs[0])
mpw.inputs["Rotation"].default_value = (0, 0, R(0))
L.new(envt.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 1.3
# quyosh derazadan (+X tomondan, iliq)
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sc.collection.objects.link(sun)
sun.data.energy = 3.5; sun.data.color = (1.0, 0.9, 0.75); sun.data.angle = R(2)
sun.rotation_euler = Euler((R(55), 0, R(-100)))
area("win_fill", (X1 - 0.3, CY, 1.75), 1.0, (0.85, 0.92, 1.0), [(1, 700)], shape=(Y1 - Y0, 1.6)).rotation_euler = (0, R(-90), 0)
for x in (-1.9, 0.0, 1.9):
    for y in (-2.0, 0.2, 2.2):
        area(f"ceilA{x}{y}", (x, y, ZC - 0.02), 1.0, (1.0, 0.96, 0.9), [(1, 110)], shape=(1.2, 0.6))
def target_e(name, p): return empty(name, tuple(p))
area("key_boys", (-1.4, -1.2, 2.3), 1.4, (1.0, 0.93, 0.85), lights_for(rng("lean", "caught", "away", "xato", "seen", "raise", "both", "lookJ", "lookT", "lower", "lower2"), 110),
     target=target_e("kbT", BOYS + V(0, 0, -0.2)))
area("rim_boys", (1.2, 2.6, 2.2), 1.0, (1.0, 0.8, 0.6), lights_for(rng("away", "xato", "seen", "lookJ", "lookT", "lower", "lower2"), 60), target=target_e("rbT", BOYS))
area("key_name", tuple(NAME_PT + V(0.3, -0.3, 0.45)), 0.5, (1.0, 0.92, 0.8), lights_for(rng("name"), 12), target=target_e("knT", NAME_PT))
area("key_kate", tuple(KPOS + V(1.0, 1.4, 2.0)), 1.0, (1.0, 0.92, 0.85), lights_for(rng("call", "who", "submit"), 90), target=target_e("kkT", KPOS + V(0, 0, 1.4)))
area("key_walk", (2.2, -0.8, 2.4), 1.2, (1.0, 0.92, 0.85), lights_for(rng("walk"), 100), target=target_e("kwT", V(0.8, -0.8, 1.0)))

# ======================================================================
# 5) RENDER
# ======================================================================
ev = os.environ.get("EVENTS")
if ev:
    json.dump({"shots": SHOTS, "end": END, "snap": SNAP, "away": AWAY, "name": [NAME_F0, NAME_F1], "slap": SLAP,
               "walk": [f_walk0, f_walk1], "call": CALLUP, "lraise": L_PEAK, "draise": D_PEAK, "lj": LJ, "lt": LT_,
               "lower": [LOWER0, L_DOWN], "dlower": [DLOWER0, D_DOWN]}, open(ev, "w"))
r = sc.render
r.engine = "CYCLES"; sc.cycles.device = "CPU"
sc.cycles.samples = int(os.environ.get("SAMPLES", 8)); sc.cycles.use_adaptive_sampling = True
sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5; sc.cycles.transparent_max_bounces = 16
sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
sc.cycles.light_sampling_threshold = 0.02
r.use_motion_blur = True; r.motion_blur_shutter = 0.5; r.motion_blur_position = "START"
r.resolution_x, r.resolution_y = 1080, 1920; r.resolution_percentage = int(os.environ.get("PCT", 40))
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Punchy"; sc.view_settings.exposure = float(os.environ.get("EXPO", 0.0))
r.image_settings.file_format = "PNG"; r.filepath = OUT
r.use_persistent_data = False
r.use_overwrite = False; r.use_placeholder = True

if os.environ.get("CHECK"):
    # kamera biror narsa ichida emasmi: har 3 kadrda, 6 yo'nalishda 0.12 m
    bad = []
    for f in range(1, END + 1, 3):
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); cam = sc.camera
        p = cam.matrix_world.translation
        for d in (V(1, 0, 0), V(-1, 0, 0), V(0, 1, 0), V(0, -1, 0), V(0, 0, 1), V(0, 0, -1)):
            h = sc.ray_cast(dg, p, d, distance=0.12 if cam.name not in ("cam_name", "cam_submit") else 0.02)
            if h[0]: bad.append((f, cam.name, h[4].name)); break
        h = sc.ray_cast(dg, p, cam.matrix_world.to_3x3() @ V(0, 0, -1))
        if h[0] and (h[1] - p).length < 0.25 and cam.name not in ("cam_name", "cam_submit"): bad.append((f, cam.name, "front:" + h[4].name))
    print("CHECK", bad if bad else "ok")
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
