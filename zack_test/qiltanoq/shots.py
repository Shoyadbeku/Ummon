"""Qiltanoq videosi kadrlari (global kadr raqamlari ovoz bilan bir xil vaqt o'qida, 24 fps). Reja: STORYBOARD.md"""
import math

import bpy
from mathutils import Vector

import common as C
import kitchen as K
import mixchar as M
import props as PR

SHOTS = {
    1: (1, 36), 2: (37, 60), 3: (61, 96), 4: (97, 146), 5: (147, 187), 6: (188, 243), 7: (244, 302),
    8: (303, 374), 9: (375, 428), 10: (429, 464), 11: (465, 498), 12: (499, 540), 13: (541, 573),
    14: (574, 616), 15: (617, 671),
}
KITCHEN_SHOTS = (1, 2, 3, 4, 12, 13, 14)
XRAY_SHOTS = (5, 11)
EXPOSURE = {5: -0.4, 11: -0.4, 6: -0.3, 7: -0.2, 8: -0.2, 9: -0.2, 10: -0.3, 15: -0.3}
BITE = 30            # 1-kadrda baliq og'izga
STUCK = 41           # 2-kadrda qadaladi (silkinish)
GULP = 132           # 4-kadrda yutish


# ------------------------------------------------------------------ yordamchilar
_EYE = {}


def face_point(arm, f, kind="face"):
    """Kiprik meshidan yuz nuqtasi (qalampir/shots.py dan)."""
    sc = bpy.context.scene
    sc.frame_set(int(f))
    lash = next(o for o in bpy.data.objects if o.name.endswith("_Eyelashes"))
    dg = bpy.context.evaluated_depsgraph_get()
    e = lash.evaluated_get(dg)
    mw = e.matrix_world
    pts = [mw @ v.co for v in e.data.vertices]
    xs = sorted(p.x for p in pts)
    mid = (xs[0] + xs[-1]) / 2
    r = [p for p in pts if p.x > mid]
    l = [p for p in pts if p.x <= mid]
    r = sum(r, Vector()) / len(r)
    l = sum(l, Vector()) / len(l)
    if kind == "eye":
        return r + Vector((0, 0, -0.006))
    return (r + l) / 2 + Vector((0, 0.005, -0.03))


def megan(anims, mouth=True):
    root, arm, meshes = K.add_megan(anims, mouth=mouth)
    return root, arm, meshes


def face_key(arm, f, side=1, power=12):
    hd = K.head_point(arm, f, (0, 0.06, 0.12))
    kl = C.area_light("FaceKey", hd + Vector((0.35 * side, 0.45, 0.25)), (0, 0, 0), 0.35, power, color=(1, 0.96, 0.9))
    C.look_at(kl, hd)
    kl.visible_camera = False
    return kl


def vis_keys(o, keys):
    """[(kadr, ko'rinadimi)] — hide_render kalitlari (CONSTANT)."""
    for f, v in keys:
        o.hide_render = not v
        o.keyframe_insert("hide_render", frame=f)
    for fc in M._fcurves(o.animation_data.action):
        if fc.data_path == "hide_render":
            for k in fc.keyframe_points:
                k.interpolation = "CONSTANT"


def scale_keys(o, keys):
    """Asl masshtabga nisbatan (s = ko'paytuvchi)."""
    base = o.get("_s0") or tuple(o.scale)
    o["_s0"] = base
    for f, s in keys:
        o.scale = tuple(b * s for b in base)
        o.keyframe_insert("scale", frame=f)


def jolt(cam, f, amp=0.02, seed=1):
    """Zarba silkinishi: f kadrdan keyin kamera joylashuviga qisqa tebranish qo'shadi."""
    import random
    rng = random.Random(seed)
    sc = bpy.context.scene
    base = {}
    for df in (0, 1, 3, 5, 8):
        sc.frame_set(f + df)
        base[df] = cam.location.copy()
    for df, k in ((1, 1.0), (3, -0.6), (5, 0.3)):
        cam.location = base[df] + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))) * amp * k
        cam.keyframe_insert("location", frame=f + df)
    for df in (0, 8):
        cam.location = base[df]
        cam.keyframe_insert("location", frame=f + df)


def chew(a, b, start, period=7, amp=0.55):
    keys = [(a, 0.0), (start, 0.0)]
    f = start
    while f + period <= b:
        keys += [(f + period // 2, amp), (f + period, 0.05)]
        f += period
    K.jaw_keys(keys)


# ------------------------------------------------------------------ build
def build(shot):
    C.setup_render(576, 1024, samples=10)
    sc = bpy.context.scene
    sc.render.use_persistent_data = False
    sc.render.motion_blur_position = "START"
    a, b = SHOTS[shot]
    if shot in KITCHEN_SHOTS:
        K.build_room()
    globals()[f"shot{shot:02d}"](a, b)
    sc.view_settings.exposure = EXPOSURE.get(shot, 0.0)
    sc.frame_start, sc.frame_end = a, b
    return sc


# ================================================================== OSHXONA
def shot01(a, b):
    """HOOK: oldinda yarmi yeyilgan baliq, orqada Megan baliq bo'lagini og'ziga soladi. 16 mm, past, push-in."""
    root, arm, _ = megan([("Drinking", BITE - 96, 1.0, "HOLD", 0, 0)])
    bite = PR.fish_bite_in_hand(arm)
    scale_keys(bite, [(BITE - 1, 1.0), (BITE + 2, 0.001)])
    chew(a, b + 1, BITE + 2)
    hd = K.head_point(arm, BITE, (0, 0.03, 0.1))
    fish = PR.FISH_LOC + Vector((0, 0, 0.03))
    cam = C.camera(lens=16, fstop=2.8)
    # kamera baliq ortida (stol orqa tomonida), stol darajasidan Meganga qaraydi
    C.cam_path(cam, [(a, Vector((0.2, 0.12, 1.09))), (b, Vector((0.21, 0.0, 1.1)))],
               [(a, fish + Vector((0, -0.12, 0.06))), (BITE - 6, fish.lerp(hd, 0.3)), (b, fish.lerp(hd, 0.38))], handheld=0.01, seed=1)
    fo = C.link(bpy.data.objects.new("Focus01", None))
    for fr, p in [(a, fish), (a + 12, fish), (a + 22, hd), (b, hd)]:
        fo.location = p
        fo.keyframe_insert("location", frame=fr)
    cam.data.dof.focus_object = bpy.data.objects[cam.name + "_tgt"]
    cam.data.dof.focus_object = fo
    C.lens_anim(cam, [(a, 16), (b, 20)])
    face_key(arm, BITE)
    return cam


def shot02(a, b):
    """Yuz yaqin plan: qadaladi — silkinish, ko'zlar katta, o'ng qo'l tomoqni ushlaydi. Crash-zoom."""
    root, arm, _ = megan([("Breathing_Idle", a - 60, 1.0, "HOLD", 0, 0)])
    PR.throat_grab(arm, [(a, 0.0), (STUCK + 1, 0.0), (STUCK + 9, 1.0), (b, 1.0)])
    PR.overlay_bends(arm, [(a, 0, 0, 0), (STUCK - 1, 0, 0, 0), (STUCK + 2, 6, 8, 12), (STUCK + 6, 3, 5, 8),
                           (STUCK + 12, 5, 6, 9), (b, 4, 5, 8)])
    K.jaw_keys([(a, 0.1), (STUCK, 0.1), (STUCK + 2, 0.9), (STUCK + 8, 0.6), (b, 0.7)])
    face = face_point(arm, STUCK + 8)
    neck = K.head_point(arm, STUCK + 8, (0, -0.08, 0.06))
    cam = C.camera(lens=40, fstop=2.0)
    C.cam_path(cam, [(a, face + Vector((-0.45, 0.62, -0.1))), (b, face + Vector((-0.32, 0.5, -0.1)))],
               [(a, face.lerp(neck, 0.3)), (b, face.lerp(neck, 0.45))], handheld=0.004, seed=2)
    C.lens_anim(cam, [(a, 40), (STUCK, 42), (STUCK + 4, 62), (b, 66)])
    jolt(cam, STUCK, 0.01, 2)
    cam.data.dof.focus_object = bpy.data.objects[cam.name + "_tgt"]
    face_key(arm, a + 10, -1)
    return cam


def shot03(a, b):
    """Non bo'lagini oladi: oldinda o'zbek noni (rack focus), o'ng qo'l tomoqda. 20 mm, past burchak."""
    root, arm, _ = megan([("Drinking", a - 40, 1.0, "HOLD", 0, 0)])
    PR.throat_grab(arm, [(a, 1.0), (b, 1.0)])
    PR.overlay_bends(arm, [(a, 4, 5, 8), (b, 3, 4, 6)])
    br = PR.torn_bread_in_hand(arm)
    K.jaw_keys([(a, 0.5), (b, 0.4)])
    non = PR.NON_LOC + Vector((0, 0, 0.03))
    hd = K.head_point(arm, b - 10, (0, 0.0, 0.1))
    cam = C.camera(lens=20, fstop=2.2)
    C.cam_path(cam, [(a, Vector((0.78, 0.08, 1.0))), (b, Vector((0.7, 0.0, 1.06)))],
               [(a, non.lerp(hd, 0.3)), (b, non.lerp(hd, 0.7))], handheld=0.008, seed=3)
    tgt = bpy.data.objects[cam.name + "_tgt"]
    # rack focus: avval non, keyin Megan
    f = C.link(bpy.data.objects.new("Focus03", None))
    for fr, p in [(a, non), (a + 12, non), (a + 22, hd), (b, hd)]:
        f.location = p
        f.keyframe_insert("location", frame=fr)
    cam.data.dof.focus_object = f
    face_key(arm, a + 20)
    return cam


def shot04(a, b):
    """Non bo'lagini og'ziga tiqadi, chaynaydi, zo'r berib yutadi. 35 mm, 3/4 yondan orbit."""
    st = a - 90
    root, arm, _ = megan([("Drinking", st, 1.0, "HOLD", 0, 0, (1, 135)),
                          ("Breathing_Idle", st + 135, 1.0, "HOLD", 8, 0)])
    PR.throat_grab(arm, [(a, 1.0), (a + 14, 1.0), (a + 26, 0.0), (b, 0.0)])
    br = PR.torn_bread_in_hand(arm)
    into = st + 98
    scale_keys(br, [(into - 2, 1.0), (into + 3, 0.001)])
    chew(a, GULP - 8, into + 2, period=6, amp=0.7)
    K.jaw_keys([(GULP - 6, 0.0), (b, 0.0)])
    PR.overlay_bends(arm, [(a, 2, 3, 4)] + PR.gulp_keys(GULP) + [(b, 0, 0, 0)])
    hd = K.head_point(arm, into, (0, 0.0, 0.1))
    cam = C.camera(lens=35, fstop=2.2)
    C.cam_path(cam, [(a, hd + Vector((-0.6, 0.55, -0.25))), (b, hd + Vector((-0.15, 0.62, -0.18)))],
               [(a, hd + Vector((0, 0, -0.08))), (b, hd + Vector((0, 0.02, -0.1)))], handheld=0.005, seed=4)
    cam.data.dof.focus_object = bpy.data.objects[cam.name + "_tgt"]
    face_key(arm, into)
    return cam


def shot12(a, b):
    """Oldinda non, orqada Megan "yo'q" deb bosh chayqaydi; rack focus nondan Meganga. 28 mm, past push-in."""
    root, arm, _ = megan([("Annoyed_Head_Shake", a - 15, 1.0, "HOLD", 0, 0)], mouth=False)
    non = PR.NON_LOC + Vector((0, 0, 0.03))
    hd = K.head_point(arm, a + 20, (0, 0.0, 0.1))
    cam = C.camera(lens=24, fstop=2.0)
    C.cam_path(cam, [(a, Vector((0.72, 0.1, 1.0))), (b, Vector((0.66, 0.02, 1.05)))],
               [(a, non.lerp(hd, 0.35)), (b, non.lerp(hd, 0.6))], handheld=0.006, seed=12)
    f = C.link(bpy.data.objects.new("Focus12", None))
    for fr, p in [(a, non), (a + 10, non), (a + 20, hd), (b, hd)]:
        f.location = p
        f.keyframe_insert("location", frame=fr)
    cam.data.dof.focus_object = f
    C.lens_anim(cam, [(a, 24), (b, 30)])
    face_key(arm, a + 20)
    return cam


DRINK_SPEED = 2.0


def shot13(a, b):
    """Iliq suvni qultum-qultum ichadi. 35 mm yondan, push-in."""
    st = a - int(80 / DRINK_SPEED)
    root, arm, _ = megan([("Drinking", st, DRINK_SPEED, "HOLD", 0, 0)])
    g = K.glass("WarmWater", "water", level=0.6)
    K.glass_follow(arm, g, a - 2, b + 1)
    PR.overlay_bends(arm, [(a, 0, 0, 0), (a + 12, 0, 1, 2), (a + 15, 0, 3, 4), (a + 20, 0, 1, 2), (a + 25, 0, 3, 4), (b, 0, 1, 1)])
    hd = K.head_point(arm, a + 10, (0, 0.03, 0.1))
    cam = C.camera(lens=35, fstop=2.4)
    C.cam_path(cam, [(a, hd + Vector((0.42, 0.3, -0.2))), (b, hd + Vector((0.3, 0.34, -0.06)))],
               [(a, hd + Vector((0, 0, -0.12))), (b, hd + Vector((0, 0.03, -0.05)))], handheld=0.005, seed=13)
    cam.data.dof.focus_object = bpy.data.objects[cam.name + "_tgt"]
    face_key(arm, a + 10)
    return cam


COUGHS = (583, 595, 607)


def shot14(a, b):
    """Musht og'izda, yengil yo'taladi (3 silkinish). 50 mm, yuzga yaqin orbit."""
    # Drinking: qo'l og'iz oldida (~96–126) — sekin, stakansiz (musht)
    root, arm, _ = megan([("Drinking", a - 14, 0.5, "HOLD", 0, 0, (88, 126))])
    keys = [(a, 0, 0, 0)]
    jk = [(a, 0.0)]
    for c in COUGHS:
        keys += PR.cough_keys(c, 1.0)
        jk += [(c - 1, 0.0), (c + 1, 0.8), (c + 6, 0.1)]
    PR.overlay_bends(arm, keys + [(b, 0, 0, 0)])
    K.jaw_keys(jk + [(b, 0.0)])
    # mushtga barmoqlar bukiladi
    for fn in ("Index", "Middle", "Ring", "Pinky"):
        for k in (1, 2, 3):
            nm = f"mixamorig:LeftHand{fn}{k}"
            if nm in arm.pose.bones:
                pb = arm.pose.bones[nm]
                t = pb.constraints.new("LIMIT_ROTATION")
                t.use_limit_x = True
                t.min_x = t.max_x = math.radians(70)
                t.owner_space = "LOCAL"
    face = face_point(arm, COUGHS[1])
    cam = C.camera(lens=50, fstop=2.2)
    C.cam_path(cam, [(a, face + Vector((-0.5, 0.55, -0.05))), (b, face + Vector((-0.25, 0.68, -0.02)))],
               [(a, face + Vector((0, 0, -0.03))), (b, face + Vector((0, 0, -0.03)))], handheld=0.004, seed=14)
    for i, c in enumerate(COUGHS):     # yo'talda kamera ham silkinadi
        jolt(cam, c, 0.012, i)
    cam.data.dof.focus_object = bpy.data.objects[cam.name + "_tgt"]
    face_key(arm, a + 10)
    return cam


# ================================================================== RENTGEN
def _xray_base(a, b):
    import xray as X
    X.xray_world()
    root, arm, meshes = megan([("Breathing_Idle", a - 80, 1.0, "HOLD", 0, 0)])
    X.xray_megan(meshes)
    neck, fb, glow, fbm = X.organs(arm)
    rim = C.area_light("XRim", Vector((-0.5, -0.4, 2.2)), (0, 0, 0), 1.0, 60, color=(0.3, 0.6, 1.0))
    C.look_at(rim, Vector((0.33, -0.95, 1.45)))
    rim.visible_camera = False
    k = C.area_light("XKey", Vector((1.3, -0.4, 1.7)), (0, 0, 0), 0.8, 25, color=(1.0, 0.9, 0.9))
    C.look_at(k, Vector((0.33, -0.95, 1.45)))
    k.visible_camera = False
    return arm, neck, fb, glow, fbm


def shot05(a, b):
    """Rentgen: bo'yinda qiltanoq qizil 'ogohlantirish' bilan miltillaydi. Yon profildan push-in."""
    import xray as X
    arm, neck, fb, glow, fbm = _xray_base(a, b)
    X.pulse_emit(fbm, [(a, 6.0), (a + 8, 6.0), (a + 12, 25.0), (a + 18, 8.0), (a + 26, 25.0), (a + 32, 8.0), (b, 20.0)])
    scale_keys(glow, [(a, 0.001), (a + 10, 0.001), (a + 13, 0.02), (a + 19, 0.011), (a + 27, 0.022), (a + 33, 0.012), (b, 0.02)])
    bpy.context.scene.frame_set(a + 10)
    bpy.context.view_layer.update()
    nk = neck.matrix_world @ Vector((0, 0.05, 0.03))
    cam = C.camera(lens=50, fstop=4.0)
    C.cam_path(cam, [(a, nk + Vector((1.0, 0.35, 0.12))), (b, nk + Vector((0.5, 0.18, 0.04)))],
               [(a, nk + Vector((0, 0, 0.06))), (b, nk)], handheld=0.003, seed=5)
    cam.data.dof.focus_object = bpy.data.objects[cam.name + "_tgt"]
    return cam


def shot11(a, b):
    """Rentgen bo'yin: qizilo'ngach atrofida qizil dog' tarqaladi va yonib-o'chadi (qon ketish). Tez push-in."""
    import xray as X
    arm, neck, fb, glow, fbm = _xray_base(a, b)
    X.pulse_emit(fbm, [(a, 10.0), (b, 10.0)])
    g = glow.active_material.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    for f, s, e in [(a, 0.012, 3), (a + 8, 0.02, 6), (a + 14, 0.024, 3), (a + 20, 0.03, 7), (a + 26, 0.033, 3), (b, 0.036, 6)]:
        glow.scale = (s, s * 1.4, s)
        glow.keyframe_insert("scale", frame=f)
        g.default_value = e
        g.keyframe_insert("default_value", frame=f)
    bpy.context.scene.frame_set(a + 10)
    bpy.context.view_layer.update()
    nk = neck.matrix_world @ Vector((0, 0.05, 0.03))
    cam = C.camera(lens=50, fstop=4.0)
    C.cam_path(cam, [(a, nk + Vector((0.75, 0.55, 0.2))), (b, nk + Vector((0.32, 0.28, 0.06)))],
               [(a, nk + Vector((0, 0, 0.04))), (b, nk)], handheld=0.004, seed=11)
    cam.data.dof.focus_object = bpy.data.objects[cam.name + "_tgt"]
    return cam


# ================================================================== MAKRO: qizilo'ngach
def _macro(cut=True, through_bone=False):
    import throat as T
    T.world_dark()
    if through_bone:
        g = math.degrees(T.THB)
        tube = T.build_tube(cut=True, gap=(g - 110, g))
    else:
        tube = T.build_tube(cut=cut)
    return T, tube


def shot06(a, b):
    """Tunnel ichi (pastdan tepaga): non luqmasi tushib kelib, qiltanoq yonidan siqilib o'tadi; qiltanoq joyida qoladi."""
    T, tube = _macro(cut=False)
    piv, bone = T.bone_rig()
    bol = T.bolus()
    PASS = a + 30
    T.move_bolus(bol, [(a, 3.6), (PASS, 0.3), (b, -2.6)])
    T.bulge(tube, bol, strength=-0.18)
    # luqma tegganda qiltanoq egiladi va qaytadi (joyida qoladi)
    T.set_dir(piv, T.bone_dir(0.0), a)
    T.set_dir(piv, T.bone_dir(0.0), PASS - 10)
    T.set_dir(piv, T.bone_dir(0.85), PASS)
    T.set_dir(piv, T.bone_dir(0.9), PASS + 10)
    T.set_dir(piv, T.bone_dir(0.2), PASS + 16)
    T.set_dir(piv, T.bone_dir(0.25), b)
    cam = C.camera(lens=18, fstop=8.0)
    cam.data.clip_start = 0.01
    C.cam_path(cam, [(a, Vector((-0.12, -0.08, -2.4))), (b, Vector((-0.08, -0.05, -1.55)))],
               [(a, Vector((0.1, 0.05, 0.4))), (PASS, Vector((0.12, 0.05, 0.2))), (b, Vector((0.05, 0.0, 1.5)))], handheld=0.006, seed=6)
    cam.data.dof.focus_object = piv
    T.lights_inside(cam)
    return cam


def shot07(a, b):
    """Kesim: luqma qiltanoqni yon tomonga bosib devorga yotqizadi."""
    T, tube = _macro(cut=True)
    piv, bone = T.bone_rig()
    bol = T.bolus()
    T.move_bolus(bol, [(a, 2.4), (a + 30, 0.55), (b, -0.9)])
    T.bulge(tube, bol, strength=-0.18)
    T.set_dir(piv, T.bone_dir(0.0), a)
    T.set_dir(piv, T.bone_dir(0.0), a + 18)
    T.set_dir(piv, T.bone_dir(1.0), a + 36)
    T.set_dir(piv, T.bone_dir(1.0), b)
    bone.location = (-0.12, 0, 0)
    bone.keyframe_insert("location", frame=a + 26)
    bone.location = (-0.2, 0, 0)
    bone.keyframe_insert("location", frame=a + 40)
    cam = C.camera(lens=24, fstop=5.6)
    C.cam_path(cam, [(a, Vector((-1.2, -2.6, 0.9))), (b, Vector((-0.4, -2.4, 0.45)))],
               [(a, Vector((0.2, 0.1, 0.3))), (b, Vector((0.3, 0.1, 0.0)))], handheld=0.004, seed=7)
    cam.data.dof.focus_object = piv
    T.lights_cut()
    return cam


def shot08(a, b):
    """Qiltanoq devorga chuqur kiradi va pastga sirpanib qizil tirnalish izi qoldiradi."""
    T, tube = _macro(cut=True)
    piv, bone = T.bone_rig(free_dir=T.bone_dir(1.0), depth=0.2)
    bol = T.bolus()
    T.move_bolus(bol, [(a, -0.6), (b, -3.2)])
    T.bulge(tube, bol, strength=-0.18)
    s0, s1 = a + 10, b - 14
    for f, z, d in [(a, 0.0, 0.2), (s0, 0.0, 0.22), (s1, -T.SLIDE, 0.34), (b, -T.SLIDE, 0.36)]:
        piv.location = T.P0 + Vector((0, 0, z))
        piv.keyframe_insert("location", frame=f)
        bone.location = (-d, 0, 0)
        bone.keyframe_insert("location", frame=f)
    m = tube.active_material
    T.key_val(m, "scratch_t", [(a, 0.0), (s0, 0.0), (s1, 1.0), (b, 1.0)])
    mid = T.P0 + Vector((0, 0, -T.SLIDE * 0.5))
    cam = C.camera(lens=35, fstop=4.0)
    C.cam_path(cam, [(a, Vector((-0.55, -1.75, 0.35))), (b, Vector((-0.45, -1.55, -0.55)))],
               [(a, T.P0 + Vector((-0.1, 0, 0.0))), (b, T.P0 + Vector((-0.1, 0, -T.SLIDE)))], handheld=0.004, seed=8)
    cam.data.dof.focus_object = bpy.data.objects[cam.name + "_tgt"]
    T.lights_cut()
    return cam


PIERCE = 397          # "teshib" (16.70 s)


def shot09(a, b):
    """Kesim (tekislik qiltanoq orqali): qiltanoq devor qavatlarini teshib tashqariga chiqadi. Zarba + silkinish."""
    T, tube = _macro(cut=True)
    piv, bone = T.bone_rig(free_dir=T.bone_dir(1.0), depth=0.36)
    piv.location = T.P0 + Vector((0, 0, -T.SLIDE))
    m = tube.active_material
    T.key_val(m, "scratch_t", [(a, 1.0)])
    for f, d in [(a, 0.36), (PIERCE - 6, 0.4), (PIERCE, 0.62), (PIERCE + 4, 0.6), (b, 0.62)]:
        bone.location = (-d, 0, 0)
        bone.keyframe_insert("location", frame=f)
    T.key_val(m, "inflame", [(a, 0.0), (PIERCE, 0.0), (PIERCE + 4, 0.12), (b, 0.18)])
    T.key_val(m, "pulse", [(a, 0.0), (PIERCE, 0.0), (PIERCE + 2, 2.5), (PIERCE + 10, 0.6), (b, 0.8)])
    w = T.W
    cam = C.camera(lens=28, fstop=4.0)
    # kesim yonidan va tashqi yuzadan: teshilish chiqish nuqtasi kadr markazida
    # kesim yuzi (-35°) normali bo'shliq tomonga: (sin, -cos); biroz tashqariga burilgan
    ca = math.radians(-35)
    side = (Vector((math.sin(ca), -math.cos(ca), 0)) + T.RAD * 0.45).normalized()
    mid = T.P0.lerp(w, 0.5) + Vector((0, 0, -0.1))
    C.cam_path(cam, [(a, mid + side * 2.0 + Vector((0, 0, 0.45))), (b, mid + side * 1.4 + Vector((0, 0, 0.2)))],
               [(a, mid + Vector((0, 0, 0.1))), (b, mid)], handheld=0.004, seed=9)
    jolt(cam, PIERCE, 0.06, 9)
    tgt = bpy.data.objects[cam.name + "_tgt"]
    cam.data.dof.focus_object = tgt
    T.lights_cut()
    # zarba nuri
    fl = C.point_light("PierceFlash", w + T.RAD * 0.15, 0.0, color=(1.0, 0.3, 0.2), radius=0.1)
    fl.visible_camera = False
    for f, e in [(a, 0), (PIERCE - 1, 0), (PIERCE + 1, 60), (PIERCE + 8, 0)]:
        fl.data.energy = e
        fl.data.keyframe_insert("energy", frame=f)
    return cam


def shot10(a, b):
    """Teshik atrofi shishadi, qizarib yonib-o'chadi; qon tomchilari sizib chiqadi. Sekin orbit."""
    T, tube = _macro(cut=True)
    piv, bone = T.bone_rig(free_dir=T.bone_dir(1.0), depth=0.62)
    piv.location = T.P0 + Vector((0, 0, -T.SLIDE))
    m = tube.active_material
    T.key_val(m, "scratch_t", [(a, 1.0)])
    T.key_val(m, "inflame", [(a, 0.2), (b, 0.75)])
    pk = [(a, 0.5)]
    for i, f in enumerate(range(a + 4, b + 1, 8)):
        pk += [(f, 2.4), (f + 4, 0.5)]
    T.key_val(m, "pulse", pk)
    T.key_val(m, "blood_t", [(a, 0.0), (a + 8, 0.05), (b, 0.45)])
    T.swell(tube, T.W - T.RAD * 0.12, 0.55, [(a, 0.0), (b, 0.09)])
    T.blood_drops(a + 4, b, n=8)
    w = T.W
    cam = C.camera(lens=35, fstop=4.0)
    ca = math.radians(-35)
    side = Vector((math.sin(ca), -math.cos(ca), 0))
    out = T.RAD
    C.cam_path(cam, [(a, w + side * 1.4 + Vector((0, 0, 0.3))), (a + 18, w + (side + out).normalized() * 1.3 + Vector((0, 0, 0.1))),
                     (b, w + (side * 0.4 + out).normalized() * 1.2)],
               [(a, w - out * 0.15 + Vector((0, 0, -0.1))), (b, w + Vector((0, 0, -0.25)))], handheld=0.003, seed=10)
    cam.data.dof.focus_object = bpy.data.objects[cam.name + "_tgt"]
    T.lights_cut()
    return cam


def shot15(a, b):
    """Tunnel ichi: tepadan endoskop qisqichi tushadi, qiltanoqni ushlab sug'urib oladi."""
    T, tube = _macro(cut=False)
    piv, bone = T.bone_rig()
    root, jaws = T.forceps()
    tip = T.P0 + T.bone_dir(0.0) * (T.BONE_L - 0.12) * 0.82          # qiltanoqning erkin uchi yaqini
    GRAB = a + 26
    PULL = a + 34
    root.location = Vector((0, 0, 3.8))
    root.keyframe_insert("location", frame=a)
    root.location = tip + Vector((0, 0, 0.62))
    root.keyframe_insert("location", frame=GRAB - 4)
    root.keyframe_insert("location", frame=PULL)
    root.location = Vector((0.0, 0.0, 4.2))
    root.keyframe_insert("location", frame=b + 6)
    T.jaw_open(jaws, a, 4)
    T.jaw_open(jaws, GRAB - 12, 28)
    T.jaw_open(jaws, GRAB - 2, 28)
    T.jaw_open(jaws, GRAB + 2, 3)
    T.jaw_open(jaws, b, 3)
    # ushlangach qiltanoq qisqich bilan birga chiqadi
    bone.keyframe_insert("location", frame=PULL)
    piv.keyframe_insert("location", frame=PULL)
    piv.keyframe_insert("rotation_quaternion", frame=PULL)
    T.set_dir(piv, Vector((0, 0, 1)), PULL + 8)
    piv.location = Vector((0, 0, 4.0))
    piv.keyframe_insert("location", frame=b + 6)
    cam = C.camera(lens=24, fstop=8.0)
    cam.data.clip_start = 0.01
    C.cam_path(cam, [(a, Vector((-0.12, 0.1, -0.45))), (b, Vector((-0.08, 0.06, -1.3)))],
               [(a, tip + Vector((0, 0, 0.1))), (GRAB, tip), (b, Vector((0.0, 0.0, 1.6)))], handheld=0.005, seed=15)
    cam.data.dof.focus_object = piv
    T.lights_inside(cam, top=False)
    return cam
