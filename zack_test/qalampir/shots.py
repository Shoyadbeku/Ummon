"""Achchiq qalampir videosi kadrlari (global kadr raqamlari ovoz bilan bir xil vaqt o'qida, 24 fps)."""
import math

import bpy
from mathutils import Vector

import common as C
import kitchen as K
import mixchar as M

SHOTS = {
    1: (1, 33), 2: (34, 78), 3: (79, 98), 4: (99, 170), 5: (171, 228), 6: (229, 294), 7: (295, 345),
    8: (346, 400), 9: (401, 490), 10: (491, 543), 11: (544, 594), 12: (595, 632), 13: (633, 668),
}
KITCHEN_SHOTS = (1, 2, 3, 4, 9, 10, 11, 13)
MACRO_EXPOSURE = {5: -1.3, 6: -1.2, 7: -1.0, 8: -0.4, 12: -1.2}
BITE = 28            # 1-kadrda qalampir tishlanadigan kadr
FIRE_ON = 40         # 2-kadrda olov otilib chiqadi


# ------------------------------------------------------------------ yordamchilar
_EYE = {}


def face_point(arm, f, kind="eye"):
    """Kiprik (Eyelashes) meshidan: 'eye' — o'ng ko'z, 'leye' — chap, 'face' — burun atrofi."""
    sc = bpy.context.scene
    sc.frame_set(int(f))
    lash = next(o for o in bpy.data.objects if o.name.endswith("_Eyelashes"))
    dg = bpy.context.evaluated_depsgraph_get()
    e = lash.evaluated_get(dg)
    mw = e.matrix_world
    pts = [mw @ v.co for v in e.data.vertices]
    if "split" not in _EYE:
        xs = sorted(p.x for p in pts)
        mid = (xs[0] + xs[-1]) / 2
        _EYE["R"] = [i for i, p in enumerate(pts) if p.x > mid]
        _EYE["L"] = [i for i, p in enumerate(pts) if p.x <= mid]
        _EYE["split"] = True
    r = sum((pts[i] for i in _EYE["R"]), Vector()) / len(_EYE["R"])
    l = sum((pts[i] for i in _EYE["L"]), Vector()) / len(_EYE["L"])
    down = Vector((0, 0, -0.006))
    if kind == "eye":
        return r + down
    if kind == "leye":
        return l + down
    return (r + l) / 2 + Vector((0, 0.005, -0.03))


def megan(anims, mouth=True):
    root, arm, meshes = K.add_megan(anims, mouth=mouth)
    return root, arm


def tear_mat(name="Tear"):
    """Ko'z yoshi / ter tomchisi: teri rangidagi, juda silliq, kuchli yaltiroq (coat) bo'rtiq.
    Shaffof variantlar (transmission / transparent) teri ustida kulrang halqa yoki metall munchoq bo'lib chiqdi."""
    m = C.principled(name, (0.85, 0.6, 0.52), rough=0.04, coat=1.0, sss=0.2, sss_radius=(1, 0.4, 0.3), sss_scale=0.002)
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Coat Roughness"].default_value = 0.0
    p.inputs["Specular IOR Level"].default_value = 0.5
    p.inputs["Coat Weight"].default_value = 0.6
    return m


def _skin_points(arm, frame):
    body = K.body_of()
    sc = bpy.context.scene
    sc.frame_set(frame)
    dg = bpy.context.evaluated_depsgraph_get()
    e = body.evaluated_get(dg)
    mw = e.matrix_world
    return [mw @ v.co for v in e.data.vertices]


def tears(arm, frame, start, n=2):
    """Ikkala ko'zdan yonoq bo'ylab oqadigan ko'z yosh tomchilari. Yo'l Head fazosida yuz yuzasidan
    olinadi (Megan ko'z markazi Head (±0.033, 0.088, 0.135)), tomchilar boshga bog'langan."""
    pts = _skin_points(arm, frame)
    HMi = K.head_matrix(arm).inverted()
    loc = [HMi @ p for p in pts]
    anc = K.head_anchor(arm, "MouthAnchor")
    water = tear_mat()
    out = []
    for side in (1, -1):
        for i in range(n):
            x0 = side * (0.03 + 0.006 * i)
            path = []
            y = 0.074
            while y > 0.0:
                x = x0 + side * (0.074 - y) * 0.12
                cand = [p for p in loc if abs(p.y - y) < 0.004 and abs(p.x - x) < 0.004 and p.z > 0.08]
                if cand:
                    path.append(max(cand, key=lambda p: p.z) + Vector((0, 0, 0.0018)))
                y -= 0.005
            if len(path) < 3:
                continue
            bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=16, ring_count=8)
            d = bpy.context.object
            d.name = f"Tear{side}_{i}"
            d.parent = anc
            C.assign(d, water)
            C.smooth(d)
            s0 = start + i * 14 + (0 if side > 0 else 6)
            for j, p in enumerate(path):
                f = s0 + 40 * (j / (len(path) - 1)) ** 1.5
                d.location = p
                d.keyframe_insert("location", frame=f)
            d.scale = (0.0001,) * 3
            d.keyframe_insert("scale", frame=s0 - 1)
            d.scale = (0.0032, 0.0055, 0.0022)
            d.keyframe_insert("scale", frame=s0 + 4)
            # orqasida nam iz (yupqa cho'zinchoq yaltiroq chiziq)
            out.append(d)
    return out


def sweat(arm, frame, start, n=14, seed=3):
    """Peshona va chakkalarda ter tomchilari: kattalashib paydo bo'ladi, bir nechtasi pastga oqadi.
    Tomchilar Head ga bog'langan (bosh bilan birga harakatlanadi)."""
    import random
    rng = random.Random(seed)
    pts = _skin_points(arm, frame)
    HM = K.head_matrix(arm)
    HMi = HM.inverted()
    loc = [HMi @ p for p in pts]
    # peshona: Head y 0.09..0.15, old yuza (z > 0.08), |x| < 0.06; chakka: |x| 0.06..0.08
    fore = [p for p in loc if 0.112 < p.y < 0.135 and p.z > 0.1 and abs(p.x) < 0.055]   # qoshdan yuqori peshona
    anc = K.head_anchor(arm, "MouthAnchor")
    water = tear_mat("Sweat")
    drops = []
    for i in range(n):
        p = rng.choice(fore)
        nrm = (p - Vector((0, 0.06, 0.0))).normalized()
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=14, ring_count=7)
        d = bpy.context.object
        d.name = f"Sweat{i}"
        d.parent = anc
        d.location = p + nrm * 0.0008
        d.rotation_euler = nrm.to_track_quat("Z", "Y").to_euler()
        r = rng.uniform(0.0022, 0.0036)
        C.assign(d, water)
        C.smooth(d)
        t0 = start + rng.randint(0, 30)
        d.scale = (0.0001,) * 3
        d.keyframe_insert("scale", frame=t0)
        d.scale = (r, r, r * 0.55)
        d.keyframe_insert("scale", frame=t0 + 18)
        if i % 4 == 0:      # oqib tushadi
            d.keyframe_insert("location", frame=t0 + 22)
            d.location = d.location + Vector((0, -0.035, 0.004))
            d.keyframe_insert("location", frame=t0 + 50)
        drops.append(d)
    return drops


def face_key(arm, f, side=1):
    """Yuzga yumshoq yoritgich (ko'z/ter yaltirashi uchun)."""
    hd = K.head_point(arm, f, (0, 0.06, 0.12))
    kl = C.area_light("FaceKey", hd + Vector((0.35 * side, 0.45, 0.25)), (0, 0, 0), 0.35, 12, color=(1, 0.96, 0.9))
    C.look_at(kl, hd)
    kl.visible_camera = False
    return kl


# ------------------------------------------------------------------ build
def build(shot):
    C.setup_render(576, 1024, samples=10)
    sc = bpy.context.scene
    sc.render.use_persistent_data = False
    sc.render.motion_blur_position = "START"
    _EYE.clear()
    a, b = SHOTS[shot]
    if shot in KITCHEN_SHOTS:
        K.build_room()
        globals()[f"shot{shot:02d}"](a, b)
        if shot in (2, 3, 11):
            sc.view_settings.exposure = -0.6        # yorug' oshxonada olov ajralib tursin
    else:
        import macro
        getattr(macro, f"shot{shot:02d}")(a, b)
        sc.view_settings.exposure = MACRO_EXPOSURE.get(shot, -1.0)   # makro sahnalar yorqin emissiyali
    sc.frame_start, sc.frame_end = a, b
    return sc


def shot01(a, b):
    """HOOK: stol darajasidan 16 mm, oldinda qalampirlar, Megan qalampirni og'ziga olib borib tishlaydi."""
    root, arm = megan([("Drinking", BITE - 96, 1.0, "HOLD", 0, 0)])
    pep = K.pepper_in_hand(arm)
    K.bite_cutter(pep, BITE)
    K.jaw_keys([(1, 0.0), (BITE - 6, 0.0), (BITE - 2, 0.8), (BITE, 0.0), (b, 0.0)])
    p = K.PLATE
    hd = K.head_point(arm, BITE, (0, 0.03, 0.1))
    cam = C.camera(lens=16, fstop=2.8)
    # yuqori shkaflar (y > -0.03, z > 1.5) va muzlatkich (x > 0.86) dan tashqarida
    # kamera qalampirlar ortida, deyarli gorizontal qaraydi: tepada shkaf tagi (z 1.7) kadrga kirmasin
    C.cam_path(cam, [(a, Vector((0.62, 0.18, 1.06))), (b, Vector((0.5, 0.06, 1.1)))],
               [(a, Vector((0.34, -0.5, 1.02))), (BITE, Vector((0.31, -0.6, 1.2))),
                (b, Vector((0.3, -0.62, 1.24)))], handheld=0.01, seed=1)
    cam.data.dof.focus_object = bpy.data.objects[cam.name + "_tgt"]
    C.lens_anim(cam, [(a, 18), (b, 24)])
    face_key(arm, BITE)
    return cam


def shot02(a, b):
    """Yuz yaqin plan: og'iz ochiladi, olov otilib chiqadi; 85 mm orbit."""
    root, arm = megan([("Drinking", a - 6, 1.6, "HOLD", 0, 0, (136, 200)),
                       ("Breathing_Idle", a + 30, 1.0, "HOLD", 10, 0)])
    pep = K.pepper_in_hand(arm)
    K.bite_cutter(pep, a - 10)
    K.jaw_keys([(a, 0.2), (FIRE_ON - 3, 0.3), (FIRE_ON, 1.0), (b, 1.0)])
    K.mouth_fire(arm, [(a, 0.0), (FIRE_ON - 1, 0.0), (FIRE_ON + 3, 1.3), (FIRE_ON + 10, 1.0), (b, 1.1)], a, b)
    face = face_point(arm, a + 20, "face")
    cam = C.camera(lens=45, fstop=2.8)
    # yon-old tomondan: olov tili kadr bo'ylab ko'rinsin (to'g'ridan oldda kameraga kirib xira dog' bo'ladi)
    C.cam_path(cam, [(a, face + Vector((-0.5, 0.4, 0.04))), (b, face + Vector((-0.38, 0.5, 0.0)))],
               [(a, face + Vector((0.0, 0.04, 0.0))), (FIRE_ON + 6, face + Vector((0.0, 0.08, 0.02))),
                (b, face + Vector((0.01, 0.08, 0.02)))], handheld=0.004, seed=2)
    cam.data.dof.focus_distance = (cam.location - face).length
    face_key(arm, a + 20, -1)
    return cam


def shot03(a, b):
    """Poldan 14 mm: qo'llar boshda, og'izdan olov alangasi. Whip-pan bilan kiradi."""
    root, arm = megan([("Standing_Yell_2", a - 12, 1.0, "HOLD", 0, 0, (24, 75))])
    K.jaw_keys([(a, 1.0), (b, 1.0)])
    K.mouth_fire(arm, [(a, 1.3), (b, 1.3)], a - 20, b, length=0.75, radius=0.22)
    hd = M.bone_head_world(arm, "mixamorig:Head", a + 8)
    cam = C.camera(lens=16, fstop=4.0)
    C.cam_path(cam, [(a, Vector((-0.5, -0.45, 0.85))), (b, Vector((-0.38, -0.5, 0.8)))],
               [(a, hd + Vector((-0.6, -0.5, -0.3))), (a + 5, hd + Vector((0, 0.12, -0.05))), (b, hd + Vector((0, 0.18, -0.02)))],
               handheld=0.012, seed=3)
    cam.data.dof.focus_object = bpy.data.objects[cam.name + "_tgt"]
    return cam


def shot04(a, b):
    """Olov muzlaydi va so'nadi; og'izda termometr — 36.6°C. Yon profil, sekin push-in."""
    root, arm = megan([("Breathing_Idle", a - 40, 1.0, "HOLD", 0, 0)])
    FREEZE = a + 10
    K.jaw_keys([(a, 1.0), (FREEZE + 14, 1.0), (FREEZE + 20, 0.35), (b, 0.35)])
    cone, pv, power = K.mouth_fire(arm, [(a, 1.1), (FREEZE, 1.1), (FREEZE + 12, 0.0), (b, 0.0)], a, FREEZE)
    th = K.thermometer(arm)
    th.scale = (0.001,) * 3
    th.keyframe_insert("scale", frame=FREEZE + 15)
    th.scale = (1, 1, 1)
    th.keyframe_insert("scale", frame=FREEZE + 20)
    hd = K.head_point(arm, FREEZE + 20, (0, 0.0, 0.2))
    lb = K.label("36.6°C", hd + Vector((0.0, 0.06, 0.13)), size=0.05, rot=(math.radians(90), 0, math.radians(-90)))
    lb.scale = (0.001,) * 3
    lb.keyframe_insert("scale", frame=FREEZE + 22)
    lb.scale = (1, 1, 1)
    lb.keyframe_insert("scale", frame=FREEZE + 27)
    # sovuq ko'k yorug'lik paydo bo'ladi
    cl = C.area_light("Cool", hd + Vector((-0.5, 0.4, 0.3)), (0, 0, 0), 0.8, 0, color=(0.55, 0.75, 1.0))
    C.look_at(cl, hd)
    cl.visible_camera = False
    for f, e in [(a, 0), (FREEZE, 0), (FREEZE + 12, 40), (b, 40)]:
        cl.data.energy = e
        cl.data.keyframe_insert("energy", frame=f)
    face = face_point(arm, a + 30, "face")
    cam = C.camera(lens=50, fstop=2.2)
    C.cam_path(cam, [(a, face + Vector((-0.75, 0.12, 0.02))), (b, face + Vector((-0.5, 0.12, 0.0)))],
               [(a, face + Vector((0, 0.08, -0.02))), (b, face + Vector((0, 0.1, -0.02)))], handheld=0.003, seed=4)
    cam.data.dof.focus_object = bpy.data.objects[cam.name + "_tgt"]
    face_key(arm, a + 30)
    return cam


def shot09(a, b):
    """Megan peshonasini artadi, ter tomchilari paydo bo'ladi. Past burchakdan orbit -> yuzga push."""
    root, arm = megan([("Wiping_Sweat", a + 2, 0.8, "HOLD", 0, 0)], mouth=False)
    sweat(arm, a, a - 8, n=16)
    hd = K.head_point(arm, a + 10, (0, 0.05, 0.1))
    # peshona egilgan: oxirgi kalitlar Head fazosida (yuz oldida, biroz pastdan)
    c1 = K.head_point(arm, a + 45, (-0.2, -0.08, 0.5))
    c2 = K.head_point(arm, b, (-0.1, -0.05, 0.38))
    t1 = K.head_point(arm, a + 45, (0, 0.08, 0.1))
    t2 = K.head_point(arm, b, (0, 0.09, 0.11))
    cam = C.camera(lens=35, fstop=2.4)
    C.cam_path(cam, [(a, hd + Vector((-0.6, 0.35, -0.5))), (a + 45, c1), (b, c2)],
               [(a, hd + Vector((0, 0, -0.1))), (a + 45, t1), (b, t2)], handheld=0.004, seed=9)
    cam.data.dof.focus_object = bpy.data.objects[cam.name + "_tgt"]
    C.lens_anim(cam, [(a, 30), (b, 50)])
    face_key(arm, a + 40)
    return cam


def shot10(a, b):
    """Ko'z juda yaqin: ko'zlardan yonoq bo'ylab yosh oqadi, kamera tomchi bilan pastga tilt."""
    root, arm = megan([("Breathing_Idle", a - 60, 1.0, "HOLD", 0, 0)], mouth=False)
    tears(arm, a + 10, a - 6)
    sweat(arm, a + 10, a - 60, n=10, seed=5)
    eye = K.head_point(arm, a + 20, (-0.033, 0.085, 0.14))
    cheek = K.head_point(arm, a + 20, (-0.03, 0.04, 0.14))
    kl = C.area_light("TearKey", eye + Vector((0.3, 0.35, 0.25)), (0, 0, 0), 0.3, 8, color=(1, 0.97, 0.92))
    C.look_at(kl, eye)
    kl.visible_camera = False
    cam = C.camera(lens=85, fstop=3.5)
    C.cam_path(cam, [(a, eye + Vector((0.16, 0.36, 0.03))), (b, eye + Vector((0.13, 0.34, -0.02)))],
               [(a, eye + Vector((0, 0, -0.01))), (b, (eye + cheek) / 2)], handheld=0.003, seed=10)
    cam.data.dof.focus_object = bpy.data.objects[cam.name + "_tgt"]
    return cam


DRINK_SPEED = 2.0


def shot11(a, b):
    """Suv ichadi — stakanni tushirishi bilan og'izdan yana olov chiqadi."""
    st = a - int(80 / DRINK_SPEED)
    root, arm = megan([("Drinking", st, DRINK_SPEED, "HOLD", 0, 0)])
    g = K.glass("WaterGlass", "water")
    K.glass_follow(arm, g, a - 2, b + 1)
    down = st + int(150 / DRINK_SPEED)
    K.jaw_keys([(a, 0.0), (down - 2, 0.0), (down + 3, 1.0), (b, 1.0)])
    K.mouth_fire(arm, [(a, 0.0), (down, 0.0), (down + 4, 1.3), (b, 1.1)], a, b)
    hd = K.head_point(arm, a + 10, (0, 0.03, 0.1))
    cam = C.camera(lens=28, fstop=2.4)
    C.cam_path(cam, [(a, hd + Vector((-0.75, 0.4, -0.3))), (b, hd + Vector((-0.45, 0.4, -0.12)))],
               [(a, hd + Vector((0, 0, -0.15))), (b, hd + Vector((0, 0.1, -0.05)))], handheld=0.005, seed=11)
    cam.data.dof.focus_object = bpy.data.objects[cam.name + "_tgt"]
    face_key(arm, a + 10)
    return cam


def shot13(a, b):
    """Sut stakanini ushlab yengil tortadi, stolda qatiq. Orbit + pull-back."""
    # Drinking boshidagi 1–60 kadrlar: stakanni ko'krak oldida xotirjam ushlab turadi
    root, arm = megan([("Drinking", a - 4, 0.8, "HOLD", 0, 0, (1, 60))], mouth=False)
    g = K.glass("MilkGlass", "milk", level=0.45)
    K.glass_follow(arm, g, a - 2, b + 1)
    K.yogurt_bowl(Vector((0.2, -0.22, K.TOP)))
    hd = M.bone_head_world(arm, "mixamorig:Head", a + 10)
    cam = C.camera(lens=22, fstop=2.8)
    # oldinda qatiq va sut, orqada yengil tortgan Megan; kamera orqaga va tepaga chekinadi
    C.cam_path(cam, [(a, Vector((0.42, 0.05, 1.04))), (b, Vector((0.52, 0.16, 1.16)))],
               [(a, Vector((0.3, -0.5, 1.12))), (b, Vector((0.3, -0.62, 1.22)))], handheld=0.005, seed=13)
    C.lens_anim(cam, [(a, 24), (b, 18)])
    cam.data.dof.focus_object = bpy.data.objects[cam.name + "_tgt"]
    face_key(arm, a + 10)
    return cam
