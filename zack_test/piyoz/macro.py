"""Makro / ichki kadrlar: 02 (piyoz hujayralari), 05–06 (ko'z yuzasi), 08 (nerv tolalari), 09 (miya).

Makro sahnalar "katta" masshtabda quriladi (1 birlik ≈ 1 m, lekin ob'ektlar kattalashtirilgan),
shuning uchun DOF va kamera masofalari oddiy qiymatlarda ishlaydi.
"""
import math
import random

import bpy
from mathutils import Vector

import common as C
import mixchar as M


# ------------------------------------------------------------------ umumiy
def dome(color, strength=1.0, r=40.0, noise=None):
    """Ochiq makro sahnalarda ufq qora ko'rinmasin: atrofni emissiyali gumbaz bilan yopamiz."""
    C.world_color(color, strength * 0.3)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=48, ring_count=24)
    d = bpy.context.object
    d.name = "Dome"
    m = bpy.data.materials.new("DomeMat")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = strength
    if noise:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = noise
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].color = (*[c * 0.3 for c in color], 1)
        ramp.color_ramp.elements[1].color = (*color, 1)
        nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], em.inputs["Color"])
    else:
        em.inputs["Color"].default_value = (*color, 1)
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    C.assign(d, m)
    d.visible_shadow = False
    return d


def emit_mat(name, color, strength):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color, 1)
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m, em


def sphere(name, loc, r, mat, seg=24, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=seg, ring_count=seg // 2, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = scale
    C.assign(o, mat)
    C.smooth(o)
    return o


def key_vis(o, f_on, f_off=None, s_on=None):
    """Ob'ektni f_on da paydo qiladi (masshtab 0 -> s_on), f_off da yo'qotadi."""
    s_on = s_on or tuple(o.scale)
    o.scale = (0, 0, 0)
    o.keyframe_insert("scale", frame=f_on - 1)
    o.scale = s_on
    o.keyframe_insert("scale", frame=f_on + 1)
    if f_off:
        o.keyframe_insert("scale", frame=f_off - 1)
        o.scale = (0, 0, 0)
        o.keyframe_insert("scale", frame=f_off + 1)


def tube(name, pts, radius, mat, res=6):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = radius
    cu.bevel_resolution = 3
    cu.resolution_u = res
    cu.use_fill_caps = True
    sp = cu.splines.new("NURBS")
    sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts):
        p.co = (*q, 1)
    sp.use_endpoint_u = True
    sp.order_u = 4
    o = C.link(bpy.data.objects.new(name, cu))
    o.data.materials.append(mat)
    return o


def follow(o, curve, f0, f1, offset_from=0.0, offset_to=1.0):
    """o ni egri chiziq bo'ylab f0..f1 da harakatlantiradi (Follow Path, offset_factor)."""
    c = o.constraints.new("FOLLOW_PATH")
    c.target = curve
    c.use_fixed_location = True
    c.offset_factor = offset_from
    c.keyframe_insert("offset_factor", frame=f0)
    c.offset_factor = offset_to
    c.keyframe_insert("offset_factor", frame=f1)
    o.location = (0, 0, 0)
    return c


def sss_mat(name, color, sss=0.6, radius=(1, 0.4, 0.3), scale=0.05, rough=0.35, coat=0.0):
    return C.principled(name, color, rough=rough, sss=sss, sss_radius=radius, sss_scale=scale, coat=coat)


# ------------------------------------------------------------------ 02: piyoz hujayralari
def shot02(a, b):
    """Makro: kesim yuzasidagi shaffof hujayralar yorilib, sharbat tomchilari sachraydi."""
    rng = random.Random(2)
    C.setup_render(576, 1024, samples=10)
    dome((0.35, 0.28, 0.15), 0.6, noise=0.2)
    # asos: hujayra to'ri (Voronoi) — kremsimon, yarim shaffof
    bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 0, 0))
    base = bpy.context.object
    base.name = "CellBed"
    m = sss_mat("Flesh", (0.93, 0.9, 0.72), sss=0.5, radius=(1, 0.9, 0.5), scale=0.08, rough=0.15, coat=0.8)
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0, 2.2, 1.0)    # cho'zinchoq hujayralar
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    vo = nt.nodes.new("ShaderNodeTexVoronoi")
    vo.feature = "DISTANCE_TO_EDGE"
    vo.inputs["Scale"].default_value = 5.0
    nt.links.new(mp.outputs["Vector"], vo.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[1].position = 0.08
    ramp.color_ramp.elements[0].color = (0.55, 0.5, 0.25, 1)
    ramp.color_ramp.elements[1].color = (0.95, 0.93, 0.78, 1)
    nt.links.new(vo.outputs["Distance"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], p.inputs["Base Color"])
    bm = nt.nodes.new("ShaderNodeBump")
    bm.inputs["Strength"].default_value = 0.6
    bm.inputs["Distance"].default_value = 0.05
    nt.links.new(vo.outputs["Distance"], bm.inputs["Height"])
    nt.links.new(bm.outputs["Normal"], p.inputs["Normal"])
    C.assign(base, m)

    # hujayra pufakchalari (to'r markazlarida taxminan): yoriladi -> tomchilar + gaz puflari
    memb = sss_mat("Membrane", (0.96, 0.94, 0.8), sss=0.8, radius=(1, 0.9, 0.6), scale=0.08, rough=0.08, coat=1.0)
    juice = C.principled("Juice", (0.95, 0.95, 0.85), rough=0.0, transmission=1.0, ior=1.33)
    puffm, puffe = emit_mat("Puff", (0.6, 0.95, 0.35), 0.8)
    cells = []
    for i in range(-5, 6):
        for j in range(-4, 9):
            x = i * 0.2 + (0.1 if j % 2 else 0) + rng.uniform(-0.03, 0.03)
            y = j * 0.42 * 0.5 + rng.uniform(-0.03, 0.03)
            if abs(x) > 1.1:
                continue
            s = rng.uniform(0.75, 1.1)
            c = sphere(f"Cell{i}_{j}", (x, y, 0.0), 0.1, memb, seg=20, scale=(0.9 * s, 1.9 * s, 0.45 * s))
            cells.append(c)
    # yorilish vaqti: kamera yaqinidagilar oldin
    for c in cells:
        t = a + 4 + int((c.location.y + 0.8) * 9 + rng.uniform(0, 14))
        if t > b - 2:
            continue
        sc0 = tuple(c.scale)
        c.keyframe_insert("scale", frame=t - 3)
        c.scale = tuple(v * 1.18 for v in sc0)
        c.keyframe_insert("scale", frame=t)
        c.scale = (sc0[0] * 1.3, sc0[1] * 1.3, 0.0)
        c.keyframe_insert("scale", frame=t + 1)
        c.scale = (0, 0, 0)
        c.keyframe_insert("scale", frame=t + 2)
        # tomchilar (ballistik)
        for k in range(rng.randint(3, 6)):
            d = sphere("Drop", c.location, rng.uniform(0.012, 0.025), juice, seg=12)
            v = Vector((rng.uniform(-0.6, 0.6), rng.uniform(-0.6, 0.6), rng.uniform(0.8, 1.8)))
            d.scale = (0, 0, 0)
            d.keyframe_insert("scale", frame=t - 1)
            for f in range(t, min(b, t + 30) + 1):
                tt = (f - t) / 24.0
                pos = c.location + Vector((0, 0, 0.04)) + v * tt + Vector((0, 0, -4.9 * tt * tt))
                if pos.z < 0.01:
                    pos.z = 0.01
                d.location = pos
                d.keyframe_insert("location", frame=f)
                d.scale = (1, 1, 1.25)
                d.keyframe_insert("scale", frame=f)
        # ko'zga ko'rinmas gaz "pufi" — och-yashil, ko'tariladi va so'nadi
        pf = sphere("Puff", c.location + Vector((0, 0, 0.05)), 0.02, puffm, seg=12)
        pf.scale = (0, 0, 0)
        pf.keyframe_insert("scale", frame=t)
        pf.scale = (1, 1, 1)
        pf.keyframe_insert("scale", frame=t + 4)
        pf.location.z += 0.0
        pf.keyframe_insert("location", frame=t)
        pf.location.z += 0.5
        pf.scale = (1.6, 1.6, 1.6)
        pf.keyframe_insert("location", frame=t + 24)
        pf.keyframe_insert("scale", frame=t + 18)
        pf.scale = (0, 0, 0)
        pf.keyframe_insert("scale", frame=t + 26)
    for c in cells:
        c.data.materials.clear()
        c.data.materials.append(memb)

    # pichoq tig'i: kadr boshida yuzadan sirpanib o'tadi (kesish izi)
    steel = C.principled("Steel", (0.9, 0.9, 0.92), rough=0.1)
    steel.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 1.0
    bpy.ops.mesh.primitive_cube_add(size=1)
    bl = bpy.context.object
    bl.name = "Blade"
    bl.scale = (6, 0.04, 1.4)
    C.assign(bl, steel)
    bl.rotation_euler = (math.radians(8), 0, 0)
    for f, y, z in [(a, -0.4, 0.75), (a + 6, -0.1, 0.72), (a + 12, 2.0, 3.5)]:
        bl.location = (0, y, z)
        bl.keyframe_insert("location", frame=f)

    C.area_light("Key", (1.5, -2.0, 2.5), (math.radians(45), 0, math.radians(35)), 2.0, 700, color=(1.0, 0.92, 0.8))
    C.area_light("Rim", (-1.0, 3.0, 1.2), (math.radians(-70), 0, math.radians(180 + 20)), 2.0, 900,
                 color=(1.0, 0.85, 0.6))
    cam = C.camera(lens=35, fstop=1.6)
    C.cam_path(cam, [(a, (0.9, -1.6, 0.55)), (b, (-0.5, -1.2, 0.38))],
               [(a, (0.2, 0.0, 0.0)), (b, (-0.15, 0.3, 0.0))], handheld=0.006, seed=21)
    cam.data.dof.focus_object = bpy.data.objects[cam.name + "_tgt"]
    return cam


# ------------------------------------------------------------------ 05–06: ko'z
def iris_mat(r=0.46):
    m = bpy.data.materials.new("Iris")
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    p.inputs["Roughness"].default_value = 0.4
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    ang = nt.nodes.new("ShaderNodeMath")
    ang.operation = "ARCTAN2"
    nt.links.new(sep.outputs["X"], ang.inputs[0])
    nt.links.new(sep.outputs["Y"], ang.inputs[1])    # silindrning lokal XY tekisligi
    ln = nt.nodes.new("ShaderNodeVectorMath")
    ln.operation = "LENGTH"
    cx = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(sep.outputs["X"], cx.inputs["X"])
    nt.links.new(sep.outputs["Y"], cx.inputs["Y"])
    sc_ = nt.nodes.new("ShaderNodeVectorMath")
    sc_.operation = "SCALE"
    sc_.inputs["Scale"].default_value = 1.0 / r
    nt.links.new(cx.outputs[0], sc_.inputs[0])
    nt.links.new(sc_.outputs[0], ln.inputs[0])
    vec = nt.nodes.new("ShaderNodeCombineXYZ")
    a2 = nt.nodes.new("ShaderNodeMath")
    a2.operation = "MULTIPLY"
    a2.inputs[1].default_value = 14.0
    nt.links.new(ang.outputs[0], a2.inputs[0])
    r2 = nt.nodes.new("ShaderNodeMath")
    r2.operation = "MULTIPLY"
    r2.inputs[1].default_value = 3.0
    nt.links.new(ln.outputs["Value"], r2.inputs[0])
    nt.links.new(a2.outputs[0], vec.inputs["X"])
    nt.links.new(r2.outputs[0], vec.inputs["Y"])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 2.5
    nz.inputs["Detail"].default_value = 10
    nt.links.new(vec.outputs[0], nz.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    e = ramp.color_ramp.elements
    e[0].color = (0.12, 0.07, 0.02, 1)
    e[1].color = (0.75, 0.52, 0.18, 1)
    e.new(0.5).color = (0.28, 0.5, 0.2, 1)
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    # qorachiq va limbus halqasi
    rr = nt.nodes.new("ShaderNodeValToRGB")
    f = rr.color_ramp.elements
    f[0].position, f[1].position = 0.28, 0.31
    f[0].color = (0, 0, 0, 1)
    f[1].color = (1, 1, 1, 1)
    g = f.new(0.93)
    g.color = (1, 1, 1, 1)
    h = f.new(1.0)
    h.color = (0.1, 0.1, 0.1, 1)
    nt.links.new(ln.outputs["Value"], rr.inputs["Fac"])
    mul = nt.nodes.new("ShaderNodeMix")
    mul.data_type = "RGBA"
    mul.blend_type = "MULTIPLY"
    mul.inputs[0].default_value = 1.0
    nt.links.new(ramp.outputs["Color"], mul.inputs[6])
    nt.links.new(rr.outputs["Color"], mul.inputs[7])
    nt.links.new(mul.outputs[2], p.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.4
    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], p.inputs["Normal"])
    return m


def sclera_mat(red=0.0):
    m = sss_mat("Sclera", (0.95, 0.9, 0.86), sss=0.3, radius=(1, 0.5, 0.4), scale=0.1, rough=0.25)
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nzd = nt.nodes.new("ShaderNodeTexNoise")
    nzd.inputs["Scale"].default_value = 2.0
    nt.links.new(tc.outputs["Object"], nzd.inputs["Vector"])
    vo = nt.nodes.new("ShaderNodeTexVoronoi")
    vo.feature = "DISTANCE_TO_EDGE"
    vo.inputs["Scale"].default_value = 3.0
    mixv = nt.nodes.new("ShaderNodeMix")
    mixv.data_type = "VECTOR"
    mixv.inputs[0].default_value = 0.35
    nt.links.new(tc.outputs["Object"], mixv.inputs[4])
    nt.links.new(nzd.outputs["Color"], mixv.inputs[5])
    nt.links.new(mixv.outputs[1], vo.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    e = ramp.color_ramp.elements
    e[0].position, e[1].position = 0.0, 0.03
    e[0].color = (0.6, 0.05, 0.04, 1)
    e[1].color = (0.95, 0.9, 0.86, 1)
    nt.links.new(vo.outputs["Distance"], ramp.inputs["Fac"])
    # qizarish (kislota ta'siri): ramp chegarasi animatsiya qilinadi
    nt.links.new(ramp.outputs["Color"], p.inputs["Base Color"])
    return m, e[1]


def build_eye():
    dome((0.25, 0.12, 0.1), 0.5, noise=0.15)
    sc_m, sc_hi = sclera_mat()
    eye = sphere("Eyeball", (0, 0, 0), 1.0, sc_m, seg=64)
    # old tomonda iris uchun teshik (aks holda iris oq qism ichida qoladi)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.47, depth=1.0, location=(0, -1.0, 0), rotation=(math.radians(90), 0, 0))
    hole = bpy.context.object
    hole.hide_render = True
    hole.hide_viewport = True
    hm = eye.modifiers.new("Hole", "BOOLEAN")
    hm.object = hole
    hm.operation = "DIFFERENCE"
    bpy.context.scene.cycles.transmission_bounces = 8
    bpy.context.scene.cycles.max_bounces = 8
    # ko'z -Y tomonga qaraydi
    bpy.ops.mesh.primitive_cylinder_add(radius=0.46, depth=0.02, vertices=96)
    iris = bpy.context.object
    iris.name = "Iris"
    iris.rotation_euler = (math.radians(90), 0, 0)
    iris.location = (0, -0.88, 0)
    C.assign(iris, iris_mat())
    # shox parda: bo'rtib turgan shisha qopqoq + ko'z yoshi qatlami (coat)
    cornea_m = C.principled("Cornea", (1, 1, 1), rough=0.0, transmission=1.0, ior=1.376, coat=1.0)
    co = sphere("Cornea", (0, -0.42, 0), 0.62, cornea_m, seg=64)
    bm = co.modifiers.new("Cut", "BOOLEAN")
    bpy.ops.mesh.primitive_cube_add(size=2, location=(0, 0.45, 0))
    cut = bpy.context.object
    cut.hide_render = True
    cut.hide_viewport = True
    bm.object = cut
    bm.operation = "DIFFERENCE"
    # qovoqlar: teri torusi (bodomsimon)
    skin = sss_mat("Lid", (0.78, 0.5, 0.42), sss=0.5, radius=(1, 0.4, 0.25), scale=0.15, rough=0.45)
    for nm, z, sz in (("LidUp", 0.62, 1.0), ("LidDn", -0.62, 0.8)):
        bpy.ops.mesh.primitive_torus_add(major_radius=1.05, minor_radius=0.32, major_segments=64, minor_segments=24)
        t = bpy.context.object
        t.name = nm
        t.rotation_euler = (0, 0, 0)
        t.scale = (1.15, 1.0, 0.55 * sz)
        t.location = (0, -0.15, z)
        C.assign(t, skin)
        C.smooth(t)
    C.area_light("Key", (1.5, -3.0, 2.0), (math.radians(55), 0, math.radians(25)), 1.5, 600, color=(1, 0.95, 0.88))
    C.area_light("Soft", (-2.5, -2.5, -0.5), (math.radians(95), 0, math.radians(-45)), 3.0, 250, color=(0.85, 0.9, 1.0))
    return eye, sc_hi


def gas_landing(a, b, n=60, seed=5, land_from=None):
    """Gaz zarrachalari kamera tomondan uchib kelib, ko'z yuzasiga qo'nadi va tomchiga aylanadi.
    Qaytaradi: qo'ngan tomchilar ro'yxati."""
    rng = random.Random(seed)
    gm, ge = emit_mat("GasP", (0.6, 0.95, 0.4), 2.0)
    wm = C.principled("TearDrop", (1, 1, 1), rough=0.0, transmission=1.0, ior=1.33, coat=1.0)
    drops = []
    for i in range(n):
        # yuzadagi nuqta (old yarim shar, iris atrofida)
        th = rng.uniform(0, 2 * math.pi)
        ph = rng.uniform(0.05, 0.75)
        nrm = Vector((math.sin(ph) * math.cos(th), -math.cos(ph), math.sin(ph) * math.sin(th) * 0.7)).normalized()
        surf = nrm * (1.0 + (0.12 if ph < 0.5 else 0.01))   # shox parda bo'rtig'i
        start = surf + nrm * rng.uniform(1.5, 3.0) + Vector((rng.uniform(-0.5, 0.5), 0, rng.uniform(-0.3, 0.6)))
        t0 = (land_from or a) + rng.randint(-20, 40)
        t1 = t0 + rng.randint(14, 24)
        g = sphere("Gas", start, rng.uniform(0.015, 0.03), gm, seg=10)
        g.keyframe_insert("location", frame=t0)
        g.location = surf
        g.keyframe_insert("location", frame=t1)
        g.keyframe_insert("scale", frame=t1)
        g.scale = (0, 0, 0)
        g.keyframe_insert("scale", frame=t1 + 3)
        d = sphere("Drop", surf, rng.uniform(0.025, 0.045), wm, seg=16)
        d.scale = (0, 0, 0)
        d.keyframe_insert("scale", frame=t1)
        d.scale = (1, 1, 0.35)
        d.keyframe_insert("scale", frame=t1 + 4)
        d.rotation_euler = nrm.to_track_quat("Z", "Y").to_euler()
        drops.append((d, t1))
    return drops, wm


def shot05(a, b):
    """Ekstremal makro: nam ko'z yuzasi, gaz zarrachalari ko'z yoshi qatlamiga tushadi."""
    C.setup_render(576, 1024, samples=10)
    eye, sc_hi = build_eye()
    gas_landing(a, b)
    cam = C.camera(lens=50, fstop=2.0)
    C.cam_path(cam, [(a, (1.2, -3.4, 0.5)), (b, (0.5, -2.5, 0.2))],
               [(a, (0.1, -0.9, 0.05)), (b, (0.0, -1.0, 0.0))], handheld=0.004, seed=5)
    cam.data.dof.focus_object = bpy.data.objects[cam.name + "_tgt"]
    return cam


def shot06(a, b):
    """Tomchilar sariq-yashil kislotaga aylanadi va pufaklaydi; oq qism qizaradi. Tez push-in."""
    C.setup_render(576, 1024, samples=10)
    eye, sc_hi = build_eye()
    drops, wm = gas_landing(a, b, n=70, seed=5, land_from=a - 40)
    # tomchi materiali: shaffof -> sariq-yashil emissiya (kislota)
    p = wm.node_tree.nodes["Principled BSDF"]
    for f, col, em in [(a, (1, 1, 1), 0.0), (a + 18, (0.85, 1.0, 0.2), 0.5), (b, (0.8, 1.0, 0.1), 0.9)]:
        p.inputs["Base Color"].default_value = (*col, 1)
        p.inputs["Base Color"].keyframe_insert("default_value", frame=f)
        p.inputs["Emission Color"].default_value = (*col, 1)
        p.inputs["Emission Color"].keyframe_insert("default_value", frame=f)
        p.inputs["Emission Strength"].default_value = em
        p.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
        p.inputs["Transmission Weight"].default_value = 1.0 - em * 0.2
        p.inputs["Transmission Weight"].keyframe_insert("default_value", frame=f)
    # oq qism qizaradi (tomirlar kengayadi)
    nt = bpy.data.materials["Sclera"].node_tree
    ramp = next(n for n in nt.nodes if n.type == "VALTORGB")
    for f, pos in [(a, 0.03), (b, 0.1)]:
        ramp.color_ramp.elements[1].position = pos
        nt.keyframe_insert(f'nodes["{ramp.name}"].color_ramp.elements[1].position', frame=f)
    # mayda pufakchalar (shishish)
    rng = random.Random(9)
    bub = C.principled("Bubble", (1, 1, 0.8), rough=0.0, transmission=1.0, ior=1.1)
    for d, t1 in drops[:40]:
        for k in range(2):
            t = a + rng.randint(6, b - a - 8)
            q = sphere("Bub", d.location, rng.uniform(0.008, 0.016), bub, seg=8)
            nrm = d.location.normalized()
            q.scale = (0, 0, 0)
            q.keyframe_insert("scale", frame=t)
            q.scale = (1, 1, 1)
            q.keyframe_insert("scale", frame=t + 3)
            q.keyframe_insert("location", frame=t)
            q.location = d.location + nrm * 0.15
            q.keyframe_insert("location", frame=t + 10)
            q.keyframe_insert("scale", frame=t + 9)
            q.scale = (0, 0, 0)
            q.keyframe_insert("scale", frame=t + 11)
    cam = C.camera(lens=50, fstop=2.0)
    C.cam_path(cam, [(a, (-0.9, -2.9, 0.4)), (b, (-0.3, -1.75, 0.15))],
               [(a, (0.0, -1.0, 0.1)), (b, (0.15, -1.05, 0.12))], handheld=0.005, seed=6)
    cam.rotation_mode = "XYZ"
    cam.data.dof.focus_object = bpy.data.objects[cam.name + "_tgt"]
    return cam


# ------------------------------------------------------------------ 08: nerv tolalari
def nerve_mat():
    m = sss_mat("Nerve", (0.95, 0.78, 0.6), sss=0.6, radius=(1, 0.5, 0.3), scale=0.1, rough=0.3, coat=0.4)
    C.add_noise_color(m, (0.98, 0.85, 0.65), (0.85, 0.55, 0.45), scale=6, bump=0.3, bump_scale=40)
    return m


def shot08(a, b):
    """Ko'z ichidagi nerv tolalari: qizil-to'q sariq impulslar yuguradi, kamera orasidan uchadi."""
    rng = random.Random(8)
    C.setup_render(576, 1024, samples=10)
    dome((0.35, 0.05, 0.04), 0.8, r=30, noise=0.3)
    nm = nerve_mat()
    pm, pe = emit_mat("Pulse", (1.0, 0.45, 0.1), 40.0)
    curves = []
    for i in range(16):
        x0, z0 = rng.uniform(-1.6, 1.6), rng.uniform(-1.4, 1.4)
        pts = []
        for k in range(9):
            y = -6 + k * 1.8
            pts.append((x0 + math.sin(k * 0.9 + i) * 0.35 + rng.uniform(-0.15, 0.15), y,
                        z0 + math.cos(k * 0.7 + i * 2) * 0.3 + rng.uniform(-0.15, 0.15)))
        cv = tube(f"N{i}", pts, rng.uniform(0.06, 0.14), nm)
        curves.append(cv)
        # shoxchalar
        for j in range(2):
            k = rng.randint(1, 6)
            p0 = Vector(pts[k])
            br = [tuple(p0), tuple(p0 + Vector((rng.uniform(-0.8, 0.8), 0.7, rng.uniform(-0.8, 0.8)))),
                  tuple(p0 + Vector((rng.uniform(-1.5, 1.5), 1.6, rng.uniform(-1.5, 1.5))))]
            tube(f"B{i}_{j}", br, 0.035, nm)
    # impulslar: har tolada 2–3 ta yorqin "uchqun" egri bo'ylab yuguradi
    for i, cv in enumerate(curves):
        for k in range(3):
            s = sphere("Pulse", (0, 0, 0), 0.17, pm, seg=12, scale=(1, 3.0, 1))
            f0 = a - 20 + rng.randint(0, b - a)
            follow(s, cv, f0, f0 + 22, 0.0, 1.0)
            c = s.constraints[-1]
            c.use_curve_follow = True
            c.forward_axis = "FORWARD_Y"
    # tolalar ham impuls paytida yengil porlaydi: emissiya
    p = nm.node_tree.nodes["Principled BSDF"]
    p.inputs["Emission Color"].default_value = (1.0, 0.35, 0.1, 1)
    for f, v in [(a, 0.0), (a + 10, 0.4), (a + 20, 0.1), (a + 32, 0.6), (a + 44, 0.15), (b, 0.5)]:
        p.inputs["Emission Strength"].default_value = v
        p.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
    C.area_light("Key", (2.5, -4.0, 3.0), (math.radians(50), 0, math.radians(30)), 3.0, 900, color=(1, 0.8, 0.7))
    C.area_light("Back", (-1.0, 8.0, 1.0), (math.radians(-90), 0, 0), 4.0, 1500, color=(1, 0.5, 0.3))
    cam = C.camera(lens=24, fstop=2.8)
    C.cam_path(cam, [(a, (0.35, -7.5, 0.2)), (b, (-0.1, -1.0, -0.15))],
               [(a, (0.2, 0, 0.0)), (b, (-0.2, 5, 0.1))], handheld=0.006, seed=8)
    cam.data.dof.focus_distance = 2.5
    # kamera yo'li N14 tolasi ichidan o'tadi (kadrlar ~444–457 bir xil rang): uni va impulslarini yashiramiz
    for o in bpy.data.objects:
        hit = o.name == "N14" or o.name.startswith("B14_") or any(
            getattr(c, "target", None) and c.target.name == "N14" for c in o.constraints)
        if hit:
            o.hide_render = o.hide_viewport = True
    return cam


# ------------------------------------------------------------------ 09: miya
def shot09(a, b):
    """Miya buyruq beradi: pushti burmali miya, signal ko'ruv nervi bo'ylab ko'z yosh beziga yuguradi."""
    rng = random.Random(9)
    C.setup_render(576, 1024, samples=10)
    dome((0.03, 0.05, 0.12), 0.8, r=40, noise=0.2)
    bm = sss_mat("Brain", (0.85, 0.55, 0.55), sss=0.6, radius=(1, 0.35, 0.3), scale=0.08, rough=0.35, coat=0.5)
    nt = bm.node_tree
    p = nt.nodes["Principled BSDF"]
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.42
    ramp.color_ramp.elements[1].position = 0.6
    ramp.color_ramp.elements[0].color = (0.35, 0.12, 0.14, 1)
    ramp.color_ramp.elements[1].color = (0.9, 0.62, 0.6, 1)
    nt.links.new(geo.outputs["Pointiness"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], p.inputs["Base Color"])
    # signal paytida porlash
    p.inputs["Emission Color"].default_value = (0.4, 0.7, 1.0, 1)
    sig = a + 18
    for f, v in [(a, 0.0), (sig - 4, 0.0), (sig, 2.5), (sig + 10, 0.4), (b, 0.2)]:
        p.inputs["Emission Strength"].default_value = v
        p.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
    hemis = []
    for side in (-1, 1):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=6, radius=1.0)
        h = bpy.context.object
        h.name = f"Hemi{side}"
        h.scale = (0.58, 1.05, 0.7)
        h.location = (side * 0.29, 0, 0)
        t = bpy.data.textures.new(f"Gyri{side}", "MARBLE")
        t.marble_type = "SHARP"
        t.noise_basis_2 = "SIN"
        t.turbulence = 12.0
        t.noise_scale = 0.2
        t.noise_depth = 3
        d = h.modifiers.new("Gyri", "DISPLACE")
        d.texture = t
        d.strength = 0.12
        d.mid_level = 0.5
        d.texture_coords = "LOCAL"
        C.subsurf(h, 1)
        C.assign(h, bm)
        C.smooth(h)
        hemis.append(h)
    # miyacha va miya ustuni
    cb = sphere("Cerebellum", (0, 0.72, -0.55), 0.38, bm, seg=48, scale=(1.3, 0.8, 0.6))
    bpy.ops.mesh.primitive_cylinder_add(radius=0.14, depth=0.5, location=(0, 0.4, -0.7))
    st = bpy.context.object
    st.rotation_euler = (math.radians(-20), 0, 0)
    C.assign(st, bm)
    # ko'ruv nervi -> ko'z, ko'z yosh bezi
    nm = nerve_mat()
    eye_pos = Vector((0.55, -2.6, -0.35))
    path = [(0.18, -0.6, -0.45), (0.3, -1.2, -0.5), (0.45, -1.9, -0.42), tuple(eye_pos + Vector((0, 0.35, 0)))]
    nerve = tube("OpticNerve", path, 0.06, nm)
    sm, _ = sclera_mat()
    ey = sphere("Eye", eye_pos, 0.32, sm, seg=48)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.15, depth=0.01, vertices=64)
    ir = bpy.context.object
    ir.rotation_euler = (math.radians(90), 0, 0)
    ir.location = eye_pos + Vector((0, -0.31, 0))
    C.assign(ir, iris_mat(0.15))
    gland_m, gland_e = emit_mat("Gland", (0.3, 0.7, 1.0), 0.0)
    gl = sphere("Gland", eye_pos + Vector((0.28, 0.05, 0.25)), 0.11, gland_m, seg=24, scale=(1.3, 0.8, 0.6))
    arrive = sig + 26
    for f, v in [(a, 0.0), (arrive - 2, 0.0), (arrive + 2, 8.0), (b, 4.0)]:
        gland_e.inputs["Strength"].default_value = v
        gland_e.inputs["Strength"].keyframe_insert("default_value", frame=f)
    # signal: yorqin uchqunlar nerv bo'ylab miya -> ko'z
    pm, pe = emit_mat("Signal", (0.5, 0.85, 1.0), 60.0)
    for k in range(4):
        s = sphere("Sig", (0, 0, 0), 0.07, pm, seg=12, scale=(1, 2.5, 1))
        follow(s, nerve, sig + k * 3, arrive + k * 3, 0.0, 1.0)
        s.constraints[-1].use_curve_follow = True
        s.constraints[-1].forward_axis = "FORWARD_Y"
        key_vis(s, sig + k * 3, arrive + k * 3 + 1, s_on=(1, 2.5, 1))
    # ko'z yoshi tomchilari: bez porlagach ko'z ustidan oqadi
    wm = C.principled("TearW", (1, 1, 1), rough=0.0, transmission=1.0, ior=1.33)
    for k in range(5):
        t0 = arrive + 4 + k * 4
        d = sphere("TearD", eye_pos + Vector((0.12 - 0.05 * k, -0.3, -0.1)), 0.035, wm, seg=12, scale=(1, 1, 1.4))
        d.keyframe_insert("location", frame=t0)
        d.location.z -= 0.9
        d.keyframe_insert("location", frame=t0 + 20)
        key_vis(d, t0, None, s_on=(1, 1, 1.4))
    C.area_light("Key", (2.5, -2.5, 2.5), (math.radians(50), 0, math.radians(45)), 2.5, 700, color=(1, 0.88, 0.85))
    C.area_light("Rim", (-2.5, 2.5, 1.5), (math.radians(-60), 0, math.radians(-135)), 3.0, 1200, color=(0.4, 0.6, 1.0))
    cam = C.camera(lens=35, fstop=2.8)
    C.cam_path(cam, [(a, (3.2, -2.8, 1.4)), (sig + 6, (2.6, -3.4, 0.6)), (b, (1.6, -4.2, -0.1))],
               [(a, (0, 0, 0)), (sig + 6, (0.2, -0.8, -0.2)), (b, eye_pos + Vector((0, 0.5, 0)))],
               handheld=0.005, seed=9)
    cam.data.dof.focus_object = bpy.data.objects[cam.name + "_tgt"]
    return cam
