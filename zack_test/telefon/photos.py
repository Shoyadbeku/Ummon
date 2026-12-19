# Telefon ekranidagi "suratlar" (Blender, Cycles): chaqaloqlik surati (kichik Megan skameykada, sharlar bilan) va
# axlat qopi surati (trotuarda qora qop, telefon chirog'i bilan). Chiqish: /tmp/claude-0/telefon/{baby,trash}.png (540x1170).
# Ishga tushirish: /tmp/claude-0/bvenv/bin/python -I zack_test/telefon/photos.py
import bpy, math, sys, os, random
HERE = os.path.dirname(os.path.abspath(__file__)); ZT = os.path.dirname(HERE)
sys.path.insert(0, ZT); sys.path.insert(0, HERE)
from mathutils import Vector
import mixchar as mc
import props
R = math.radians
PH = os.environ.get("PH_DIR", "/tmp/claude-0/assets/ph/")
OUTD = "/tmp/claude-0/telefon/"; os.makedirs(OUTD, exist_ok=True)
WHICH = os.environ.get("WHICH", "baby,trash").split(",")

def base_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    r = sc.render; r.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 48; sc.cycles.use_denoising = True
    r.resolution_x, r.resolution_y = 540, 1170; r.resolution_percentage = 100
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Punchy"
    return sc

def cam(sc, loc, tgt, lens, fstop=None):
    d = bpy.data.cameras.new("c"); d.lens = lens; d.sensor_fit = "VERTICAL"; d.sensor_height = 24
    c = bpy.data.objects.new("c", d); sc.collection.objects.link(c); c.location = loc
    dd = (Vector(tgt) - Vector(loc)).normalized(); c.rotation_euler = dd.to_track_quat("-Z", "Y").to_euler()
    if fstop: d.dof.use_dof = True; d.dof.aperture_fstop = fstop; d.dof.focus_distance = (Vector(tgt) - Vector(loc)).length
    sc.camera = c; return c

def light(sc, kind, loc, energy, col=(1, 1, 1), size=1.0, tgt=None):
    l = bpy.data.objects.new(kind, bpy.data.lights.new(kind, kind)); sc.collection.objects.link(l)
    l.location = loc; l.data.energy = energy; l.data.color = col
    if kind == "AREA": l.data.size = size
    if tgt is not None:
        dd = (Vector(tgt) - Vector(loc)).normalized(); l.rotation_euler = dd.to_track_quat("-Z", "Y").to_euler()
    l.visible_camera = False
    return l

def world(sc, col, st):
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (*col, 1); w.node_tree.nodes["Background"].inputs[1].default_value = st

if "baby" in WHICH:
    sc = base_scene(); world(sc, (0.75, 0.85, 1.0), 0.8)
    M = props.mat
    props.plane("grass", (20, 20), (0, 0, 0), M("grass", (0.18, 0.42, 0.12), 0.9))
    props.plane("bg", (20, 8), (0, 4, 3), M("bgsky", (0.55, 0.75, 1.0), 0.9, emit=0.8), rot=(90, 0, 0))
    wood = M("bench", (0.55, 0.3, 0.15), 0.5)
    for i in range(3): props.box(f"slat{i}", (1.3, 0.09, 0.03), (0, -0.12 + i * 0.11, 0.3), wood, bevel=0.01)
    for i in range(2): props.box(f"back{i}", (1.3, 0.03, 0.09), (0, 0.13, 0.42 + i * 0.13), wood, bevel=0.01)
    for sx in (-0.55, 0.55): props.box("leg", (0.05, 0.3, 0.3), (sx, 0.0, 0.15), M("iron", (0.05, 0.05, 0.05), 0.4, metal=1))
    root, arm, ms = mc.load_character("kid", "Megan.fbx"); sc.render.fps = 24
    act = mc.load_action("Sitting_2.fbx", inplace=False); sc.render.fps = 24
    for fc in list(mc._fcurves(act)):
        if fc.data_path.endswith("scale"): mc._channelbag_remove(act, fc)
    arm.animation_data.action = act
    if act.slots: arm.animation_data.action_slot = act.slots[0]
    root.scale = (0.5,) * 3
    arm.pose.bones["mixamorig:Head"].scale = (1.45,) * 3
    sc.frame_set(40); bpy.context.view_layer.update()
    hips = arm.matrix_world @ arm.pose.bones["mixamorig:Hips"].head
    root.location = (0.0 - hips.x, -0.02 - (hips.y), 0.33 - (hips.z - 0.0) + 0.0)
    sc.frame_set(40); bpy.context.view_layer.update()
    hd = arm.matrix_world @ arm.pose.bones["mixamorig:Head"].head
    for m in ms:
        for s in m.material_slots:
            if s.material and "Principled BSDF" in s.material.node_tree.nodes:
                b = s.material.node_tree.nodes["Principled BSDF"]; b.inputs["Specular IOR Level"].default_value = 0.12 if "Body" not in m.name else 0.3
                if not b.inputs["Roughness"].is_linked: b.inputs["Roughness"].default_value = max(0.6, b.inputs["Roughness"].default_value)
    rnd = random.Random(3)
    cols = [(1, 0.15, 0.2), (1, 0.75, 0.1), (0.2, 0.55, 1), (0.9, 0.3, 0.9), (0.2, 0.85, 0.4)]
    for i in range(5):
        p = Vector((-0.55 + i * 0.27 + rnd.uniform(-0.05, 0.05), 0.2 + rnd.uniform(-0.1, 0.1), 1.25 + rnd.uniform(-0.1, 0.25)))
        props.sphere(f"bal{i}", 0.13, tuple(p), M(f"bal{i}", cols[i], 0.15, coat=1.0), scale=(1, 1, 1.18))
        props.rod("str", p - Vector((0, 0, 0.15)), Vector((0.45, -0.05, 0.62)), 0.002, M("str", (0.9, 0.9, 0.9), 0.5))
    props.cake((0.38, -0.1, 0.32), M)
    cam(sc, (0.1, -1.35, 0.72), (hd.x, hd.y, hd.z + 0.02), 30, fstop=2.8)
    light(sc, "SUN", (2, -3, 5), 3.5, (1, 0.93, 0.82), tgt=(0, 0, 0)).data.angle = R(4)
    light(sc, "AREA", (-1.0, -1.5, 1.2), 60, (1, 0.9, 0.85), 1.5, tgt=tuple(hd))
    sc.render.filepath = OUTD + "baby.png"; bpy.ops.render.render(write_still=True)

if "trash" in WHICH:
    sc = base_scene(); world(sc, (0.05, 0.06, 0.08), 0.4)
    M = props.mat
    props.plane("walk", (6, 6), (0, 0, 0), props.pbr("pave", PH, "concrete_pavement", 0.6))
    props.box("wall", (6, 0.2, 3), (0, 0.9, 1.5), props.pbr("brick", PH, "red_brick_03", 0.5))
    can = props.import_gltf(PH + "metal_trash_can/metal_trash_can.gltf", (0.55, 0.45, 0), 20, 0.8)
    props.trash_bag("bag", (-0.05, 0.05, 0), 1.0, M)
    props.trash_bag("bag2", (0.35, 0.3, 0), 0.75, M, seed=5)
    cam(sc, (0.15, -1.25, 0.85), (0.05, 0.1, 0.25), 30, fstop=4)
    light(sc, "AREA", (0.12, -1.15, 0.95), 70, (1, 0.97, 0.92), 0.12, tgt=(0, 0.1, 0.25))        # telefon chirog'i (flash)
    light(sc, "AREA", (-2, 0, 3), 30, (0.5, 0.6, 1.0), 2, tgt=(0, 0, 0))
    sc.render.filepath = OUTD + "trash.png"; bpy.ops.render.render(write_still=True)
print("photos ok")
