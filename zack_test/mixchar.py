# Mixamo qahramon + harakatlarni (FBX) Blender'ga yuklash va NLA orqali ketma-ket ulash
import bpy, os
ASSETS = os.environ.get("MIXAMO_DIR", "/tmp/claude-0/assets/mixamo/")
MIXAMO_FPS = 30.0

def _fcurves(act):
    if hasattr(act, "layers") and act.layers:
        return [fc for l in act.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]
    return list(act.fcurves)

def _channelbag_remove(act, fc):
    if hasattr(act, "layers") and act.layers:
        for l in act.layers:
            for s in l.strips:
                for cb in s.channelbags:
                    if fc in cb.fcurves[:]:
                        cb.fcurves.remove(fc); return
    else:
        act.fcurves.remove(fc)

def load_character(name, file):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=os.path.join(ASSETS, "chars", file), automatic_bone_orientation=False)
    new = [o for o in bpy.data.objects if o not in before]
    arm = next(o for o in new if o.type == "ARMATURE")
    arm.name = name
    root = bpy.data.objects.new(name + "_root", None); bpy.context.scene.collection.objects.link(root)
    arm.parent = root
    for o in new:
        if o.type == "MESH":
            o.name = f"{name}_{o.name.split('_', 1)[-1]}"
            for p in o.data.polygons: p.use_smooth = True
    arm.animation_data_create()
    arm.animation_data.action = None          # FBX ichidagi T-poza harakati NLA ni bosib qo'ymasin
    return root, arm, [o for o in new if o.type == "MESH"]

_cache = {}
def load_action(file, inplace=True):
    key = (file, inplace)
    if key in _cache: return _cache[key]
    before_o = set(bpy.data.objects); before_a = set(bpy.data.actions)
    bpy.ops.import_scene.fbx(filepath=os.path.join(ASSETS, "anims", file))
    act = next(a for a in bpy.data.actions if a not in before_a)
    act.name = os.path.splitext(file)[0] + ("_inplace" if inplace else "")
    act.use_fake_user = True
    for o in [o for o in bpy.data.objects if o not in before_o]:
        bpy.data.objects.remove(o, do_unlink=True)
    if inplace:
        for fc in list(_fcurves(act)):
            if fc.data_path == 'pose.bones["mixamorig:Hips"].location' and fc.array_index in (0, 2):
                _channelbag_remove(act, fc)
    _cache[key] = act
    return act

def add_strip(arm, act, start, *, repeat=1.0, speed=1.0, blend=4, src=None, hold=True):
    """act'ni start kadrdan boshlab qo'yadi. speed=1 => asl tezlik (30fps -> 24fps hisobga olinadi)."""
    ad = arm.animation_data
    tr = ad.nla_tracks.new(); tr.name = act.name
    s = tr.strips.new(act.name, int(start), act)
    if hasattr(s, "action_slot") and act.slots:
        s.action_slot = act.slots[0]
    if src:
        s.action_frame_start, s.action_frame_end = src
    s.scale = (bpy.context.scene.render.fps / MIXAMO_FPS) / speed
    s.repeat = repeat
    s.influence = 1.0
    s.blend_in = blend if len(ad.nla_tracks) > 1 else 0
    s.extrapolation = "HOLD_FORWARD" if hold else "NOTHING"
    return s


# ---------------------------------------------------------------- piyoz/qalampir uslubidagi yordamchilar
# (to'liq yo'l bilan ishlaydi; Hips X/Z siljishi o'chirilmaydi, 15% gacha kamaytiriladi)
from mathutils import Matrix, Vector  # noqa: E402


def import_character(path, name="Char"):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=path, use_anim=False)
    new = [o for o in bpy.data.objects if o not in before]
    arm = next(o for o in new if o.type == "ARMATURE")
    arm.name = name
    root = bpy.data.objects.new(name + "_root", None)
    bpy.context.scene.collection.objects.link(root)
    arm.parent = root
    fix_materials(new)
    bpy.context.scene.render.fps = 24        # FBX importi sahnani 30 fps ga o'tkazadi
    return root, arm, [o for o in new if o.type == "MESH"]


def fix_materials(objs):
    """Mixamo FBX materiallari juda yaltiroq keladi — terini yumshatamiz."""
    for o in objs:
        if o.type != "MESH":
            continue
        for slot in o.material_slots:
            m = slot.material
            if not m or not m.node_tree:
                continue
            p = m.node_tree.nodes.get("Principled BSDF")
            if not p:
                continue
            for l in list(p.inputs["Roughness"].links):
                m.node_tree.links.remove(l)
            p.inputs["Roughness"].default_value = 0.55
            p.inputs["Specular IOR Level"].default_value = 0.35
            if "body" in m.name.lower():
                p.inputs["Subsurface Weight"].default_value = 0.08
                p.inputs["Subsurface Radius"].default_value = (1.0, 0.35, 0.2)
                p.inputs["Subsurface Scale"].default_value = 0.01


def load_action_path(path):
    """Animatsiya FBX dan action ni olib, keraksiz armaturani o'chiradi (to'liq yo'l)."""
    before_o = set(bpy.data.objects)
    before_a = set(bpy.data.actions)
    bpy.ops.import_scene.fbx(filepath=path)
    act = next(a for a in bpy.data.actions if a not in before_a and a.frame_range[1] > 2)
    act.use_fake_user = True
    for o in [o for o in bpy.data.objects if o not in before_o]:
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.context.scene.render.fps = 24
    return act


def apply_action(arm, act, start=1, speed=1.0, strip_root_xy=True):
    """Action ni NLA strip sifatida qo'yadi. speed=1 => Mixamo kadri = sahna kadri."""
    if strip_root_xy and not act.get("_flat"):
        _flatten_root(act)
        act["_flat"] = True
    ad = arm.animation_data or arm.animation_data_create()
    ad.action = None
    track = ad.nla_tracks.new()
    strip = track.strips.new(act.name, int(start), act)
    strip.scale = 1.0 / speed
    strip.extrapolation = "HOLD"
    if hasattr(strip, "action_slot") and len(act.slots):
        strip.action_slot = act.slots[0]
    return strip


def _flatten_root(act):
    for fc in _fcurves(act):
        if fc.data_path.endswith('"mixamorig:Hips"].location') and fc.array_index in (0, 2):
            v0 = fc.keyframe_points[0].co[1] if len(fc.keyframe_points) else 0
            for k in fc.keyframe_points:
                k.co[1] = v0 + (k.co[1] - v0) * 0.15
                k.handle_left[1] = k.co[1]
                k.handle_right[1] = k.co[1]


def bone_world(arm, bone, frame):
    sc = bpy.context.scene
    sc.frame_set(int(frame), subframe=frame - int(frame))
    pb = arm.pose.bones[bone]
    return arm.matrix_world @ pb.matrix


def bone_head_world(arm, bone, frame):
    return bone_world(arm, bone, frame).to_translation()
