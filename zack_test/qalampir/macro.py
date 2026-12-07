"""Makro / ichki kadrlar: 05 (qalampir ichi, kapsaitsin), 06 (til retseptorlari), 07 (nerv tolalari),
08 (miya trevogasi), 12 (sut kapsaitsinni yuvib ketadi). Sahnalar kattalashtirilgan masshtabda.
Yordamchilar piyoz/macro.py dan."""
import math
import random

import bpy
from mathutils import Vector

import common as C
import kitchen as K
import mixchar as M


# ------------------------------------------------------------------ umumiy
def dome(color, strength=1.0, r=40.0, noise=None):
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


def cyl_between(name, p, q, r, mat):
    d = Vector(q) - Vector(p)
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d.length, vertices=10)
    o = bpy.context.object
    o.name = name
    o.location = (Vector(p) + Vector(q)) / 2
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    C.assign(o, mat)
    C.smooth(o)
    return o


# ------------------------------------------------------------------ kapsaitsin molekulasi
_MOLMAT = {}


def mol_mats():
    if not _MOLMAT:
        _MOLMAT["C"] = C.principled("AtomC", (1.0, 0.45, 0.05), rough=0.25, emission=(1.0, 0.4, 0.05), emit_strength=1.5, coat=0.6)
        _MOLMAT["O"] = C.principled("AtomO", (1.0, 0.12, 0.05), rough=0.25, emission=(1.0, 0.1, 0.03), emit_strength=1.8, coat=0.6)
        _MOLMAT["N"] = C.principled("AtomN", (1.0, 0.85, 0.2), rough=0.25, emission=(1.0, 0.8, 0.2), emit_strength=1.8, coat=0.6)
        _MOLMAT["bond"] = C.principled("Bond", (1.0, 0.75, 0.4), rough=0.3, emission=(1.0, 0.6, 0.2), emit_strength=1.0)
    return _MOLMAT


def molecule(name, scale=1.0):
    """Stilize kapsaitsin: benzol halqasi (+OH, OCH3), amid guruhi va uzun uglevodorod zanjiri.
    Origin — halqa markazi; molekula XY tekisligida, zanjir +X tomonda. Bitta mesh (tez)."""
    mm = mol_mats()
    atoms = []
    bonds = []
    ring = [Vector((math.cos(i * math.pi / 3), math.sin(i * math.pi / 3), 0)) * 0.42 for i in range(6)]
    for p in ring:
        atoms.append((p, "C"))
    for i in range(6):
        bonds.append((ring[i], ring[(i + 1) % 6]))
    o1 = ring[2] * 1.9
    o2 = ring[3] * 1.9
    atoms += [(o1, "O"), (o2, "O")]
    bonds += [(ring[2], o1), (ring[3], o2)]
    prev = ring[0]
    pts = []
    x = prev.x
    for k in range(9):
        x += 0.36
        p = Vector((x, (0.22 if k % 2 else -0.22), 0.0))
        pts.append(p)
    kinds = ["C", "N", "C", "C", "C", "C", "C", "C", "C"]
    for p, kd in zip(pts, kinds):
        atoms.append((p, kd))
        bonds.append((prev, p))
        prev = p
    ox = pts[2] + Vector((0, 0.5, 0.0))
    atoms.append((ox, "O"))
    bonds.append((pts[2], ox))
    objs = []
    for i, (p, kd) in enumerate(atoms):
        r = {"C": 0.16, "O": 0.17, "N": 0.17}[kd]
        objs.append(sphere(f"{name}_a{i}", p * scale, r * scale, mm[kd], seg=14))
    for i, (p, q) in enumerate(bonds):
        objs.append(cyl_between(f"{name}_b{i}", p * scale, q * scale, 0.045 * scale, mm["bond"]))
    for o in bpy.context.selected_objects:
        o.select_set(False)
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    mol = bpy.context.object
    mol.name = name
    mol.data.transform(mol.matrix_world)       # origin -> (0,0,0) (halqa markazi)
    mol.matrix_world.identity()
    return mol


# ------------------------------------------------------------------ 05: qalampir ichi
def pepper_shell(L=14.0, R=1.6, n=64, m=32):
    """Uzunasiga kesilgan qalampir (kanoe shakli): ichki yuzasi yuqoriga ochiq. X bo'ylab, uchi +X."""
    import bmesh
    me = bpy.data.meshes.new("Shell")
    bm = bmesh.new()
    rows = []
    for i in range(n + 1):
        t = i / n
        x = -L / 2 + L * t
        r = R * (math.sin(math.pi * min(1.0, t * 1.15)) ** 0.6 if t < 0.87 else max(0.02, (1 - t) / 0.13 * 0.45))
        r = max(r, 0.03)
        row = []
        for j in range(m + 1):
            a = math.pi + math.pi * j / m          # pastki yarim doira
            row.append(bm.verts.new((x, math.cos(a) * r * -1, math.sin(a) * r * 0.85)))
        rows.append(row)
    for i in range(n):
        for j in range(m):
            bm.faces.new((rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]))
    bm.to_mesh(me)
    bm.free()
    o = C.link(bpy.data.objects.new("Shell", me))
    C.smooth(o)
    sol = o.modifiers.new("Solid", "SOLIDIFY")
    sol.thickness = 0.18
    sol.offset = 1.0
    C.subsurf(o, 1)
    return o


def shot05(a, b):
    """Kesilgan qalampir ichi: qizil devorlar, oq tomir (platsenta), urug'lar; kapsaitsin molekulalari ko'tariladi."""
    rng = random.Random(5)
    C.setup_render(576, 1024, samples=10)
    dome((0.25, 0.06, 0.03), 0.5, noise=0.2)
    shell = pepper_shell()
    flesh = sss_mat("Flesh", (0.75, 0.06, 0.02), sss=0.5, radius=(1, 0.25, 0.15), scale=0.15, rough=0.2, coat=0.8)
    C.add_noise_color(flesh, (0.85, 0.12, 0.03), (0.6, 0.03, 0.02), scale=1.5, bump=0.15, bump_scale=12)
    C.assign(shell, flesh)
    # platsenta (oq tomir) — markazda, stem (-X) tomonda qalinroq
    pl = sss_mat("Placenta", (0.95, 0.88, 0.7), sss=0.6, radius=(1, 0.9, 0.6), scale=0.2, rough=0.4)
    C.add_noise_color(pl, (0.97, 0.92, 0.75), (0.9, 0.78, 0.55), scale=4, bump=0.3, bump_scale=20)
    path = [(-6.5, 0, -0.95), (-4.5, 0.05, -0.9), (-2.0, -0.05, -1.05), (1.0, 0.04, -1.15), (4.0, 0, -1.0)]
    core = tube("Placenta", path, 0.32, pl)
    core.data.bevel_resolution = 4
    # urug'lar: yassi krem disklar platsenta atrofida
    seedm = sss_mat("Seed", (0.95, 0.85, 0.55), sss=0.4, radius=(1, 0.9, 0.5), scale=0.1, rough=0.35)
    for i in range(70):
        t = rng.uniform(0.0, 1.0)
        x = -6.0 + 9.5 * t
        a = rng.uniform(0, 2 * math.pi)
        zc = -1.0 - 0.1 * math.sin(t * 3)
        nrm = Vector((0, math.cos(a), math.sin(a)))
        p = Vector((x, 0, zc + 0.05)) + nrm * 0.33
        s = sphere("Seed", p, 0.13, seedm, seg=16, scale=(1.0, 0.85, 0.3))
        s.rotation_euler = nrm.to_track_quat("Z", "X").to_euler()       # yassi tomoni platsentaga yopishgan
    # kapsaitsin molekulalari platsentadan chiqib, yuqoriga suzadi
    mols = []
    for i in range(16):
        mo = molecule(f"Mol{i}", scale=0.55)
        x = rng.uniform(-5.5, 3.5)
        p0 = Vector((x, rng.uniform(-0.3, 0.3), -0.9))
        t0 = a - 30 + rng.randint(0, 60)
        t1 = t0 + 70
        mo.location = p0
        mo.rotation_euler = (rng.uniform(0, 6), rng.uniform(0, 6), rng.uniform(0, 6))
        mo.keyframe_insert("location", frame=t0)
        mo.keyframe_insert("rotation_euler", frame=t0)
        mo.location = p0 + Vector((rng.uniform(-0.6, 0.6), rng.uniform(-1.0, 1.0), rng.uniform(2.0, 3.2)))
        mo.rotation_euler = tuple(v + rng.uniform(-2, 2) for v in mo.rotation_euler)
        mo.keyframe_insert("location", frame=t1)
        mo.keyframe_insert("rotation_euler", frame=t1)
        key_vis(mo, t0 + 2, None, s_on=(1, 1, 1))
        mols.append(mo)
    # platsentaning molekula chiqadigan joyida to'q sariq porlash
    p = pl.node_tree.nodes["Principled BSDF"]
    p.inputs["Emission Color"].default_value = (1.0, 0.45, 0.05, 1)
    for f, v in [(a, 0.15), (a + 20, 0.5), (b, 0.35)]:
        p.inputs["Emission Strength"].default_value = v
        p.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
    C.area_light("Key", (2.0, -4.0, 5.0), (math.radians(40), 0, math.radians(25)), 4.0, 2500, color=(1, 0.92, 0.85))
    C.area_light("Fill", (-6.0, 3.0, 3.0), (math.radians(60), 0, math.radians(-120)), 4.0, 900, color=(1.0, 0.7, 0.5))
    cam = C.camera(lens=24, fstop=2.8)
    C.cam_path(cam, [(a, (-7.8, -1.2, 2.2)), (a + 25, (-5.2, -0.5, 0.6)), (b, (-1.4, 0.45, 0.25))],
               [(a, (-4.0, 0.0, -0.7)), (a + 25, (-2.5, 0.0, -0.6)), (b, (1.5, 0.0, -0.2))], handheld=0.006, seed=5)
    cam.data.dof.focus_object = bpy.data.objects[cam.name + "_tgt"]
    return cam


# ------------------------------------------------------------------ 06 / 12: til yuzasi
RECEPTORS = [(-1.6, 0.6), (-0.6, -0.3), (0.3, 0.7), (1.0, -0.5), (1.9, 0.4), (2.8, -0.3), (-2.4, -0.5),
             (3.6, 0.6), (-0.9, 1.4), (1.5, 1.5), (0.4, -1.4), (-1.9, -1.6)]


def tongue_bed(seed=6):
    """Til yuzasi: pushti nam to'qima, so'rg'ichlar (filiform tukchalar + fungiform do'ngchalar)."""
    rng = random.Random(seed)
    dome((0.35, 0.08, 0.1), 0.5, noise=0.25)
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=120, y_subdivisions=120, size=14)
    bed = bpy.context.object
    bed.name = "TongueBed"
    C.displace(bed, "CLOUDS", size=0.6, strength=0.25)
    tm = sss_mat("TongueSurf", (0.75, 0.25, 0.3), sss=0.5, radius=(1, 0.3, 0.25), scale=0.2, rough=0.3, coat=0.7)
    C.add_noise_color(tm, (0.82, 0.32, 0.36), (0.6, 0.15, 0.2), scale=3, bump=0.4, bump_scale=30)
    C.assign(bed, tm)
    C.smooth(bed)
    pap = sss_mat("Papilla", (0.85, 0.4, 0.42), sss=0.6, radius=(1, 0.35, 0.3), scale=0.15, rough=0.25, coat=0.8)
    fil = sss_mat("Filiform", (0.9, 0.7, 0.7), sss=0.4, radius=(1, 0.5, 0.4), scale=0.1, rough=0.45)
    rec_xy = [Vector((x, y, 0)) for x, y in RECEPTORS]
    for i in range(170):
        p = Vector((rng.uniform(-6, 6), rng.uniform(-6, 6), 0))
        if any((p - r).length < 0.5 for r in rec_xy):
            continue
        if rng.random() < 0.25:
            sphere("Fung", p + Vector((0, 0, 0.05)), 0.32, pap, seg=20, scale=(1, 1, 0.75))
        else:
            bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=0.09, radius2=0.03, depth=0.45, location=p + Vector((0, 0, 0.2)))
            c = bpy.context.object
            c.rotation_euler = (rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3), 0)
            C.assign(c, fil)
            C.smooth(c)
    return bed


def receptor(i, pos):
    """TRPV1 retseptor-kanal: to'rtta bo'lakli halqa, markazida teshik. Emissiya 'Glow' qiymati bilan."""
    m = bpy.data.materials.new(f"Rec{i}")
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (0.45, 0.65, 0.95, 1)
    p.inputs["Roughness"].default_value = 0.3
    p.inputs["Coat Weight"].default_value = 0.6
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs[6].default_value = (0.3, 0.6, 1.0, 1)
    mix.inputs[7].default_value = (1.0, 0.12, 0.03, 1)
    red = nt.nodes.new("ShaderNodeValue")
    red.name = "Red"
    nt.links.new(red.outputs[0], mix.inputs[0])
    nt.links.new(mix.outputs[2], p.inputs["Emission Color"])
    glow = nt.nodes.new("ShaderNodeValue")
    glow.name = "Glow"
    glow.outputs[0].default_value = 0.6
    nt.links.new(glow.outputs[0], p.inputs["Emission Strength"])
    root = C.link(bpy.data.objects.new(f"Receptor{i}", None))
    root.location = pos
    for k in range(4):
        ang = k * math.pi / 2 + math.pi / 4
        s = sphere(f"Rec{i}_{k}", (0, 0, 0), 0.17, m, seg=16, scale=(1, 1, 1.9))
        s.parent = root
        s.location = (math.cos(ang) * 0.17, math.sin(ang) * 0.17, 0.22)
    return root, red, glow


def _key_val(node, keys):
    for f, v in keys:
        node.outputs[0].default_value = v
        node.outputs[0].keyframe_insert("default_value", frame=f)


def tongue_scene(a, b, dock0, dock_span, activated=False):
    """Til, retseptorlar va molekulalar. dock0..dock0+dock_span da molekulalar retseptorlarga kiradi.
    activated=True — hammasi allaqachon qizil (12-kadr uchun)."""
    rng = random.Random(7)
    C.setup_render(576, 1024, samples=10)
    tongue_bed()
    recs = []
    for i, (x, y) in enumerate(RECEPTORS):
        root, red, glow = receptor(i, Vector((x, y, 0.08)))
        t = dock0 + int(dock_span * i / len(RECEPTORS)) + rng.randint(-3, 3)
        mo = molecule(f"Mol{i}", scale=0.5)
        dock = root.location + Vector((0, 0, 0.42))
        start = dock + Vector((rng.uniform(-1.5, 1.5), rng.uniform(-1.5, 1.5), rng.uniform(2.5, 3.5)))
        r0 = Vector((rng.uniform(0, 6), rng.uniform(0, 6), rng.uniform(0, 6)))
        rd = Vector((math.radians(90), 0, rng.uniform(0, 6)))      # tik holatda "kalit"dek kiradi
        if activated:
            mo.location, mo.rotation_euler = dock, rd
            _key_val(red, [(a, 1.0)])
            _key_val(glow, [(a, 6.0)])
        else:
            mo.location, mo.rotation_euler = start, r0
            mo.keyframe_insert("location", frame=t - 30)
            mo.keyframe_insert("rotation_euler", frame=t - 30)
            mo.location, mo.rotation_euler = dock, rd
            mo.keyframe_insert("location", frame=t)
            mo.keyframe_insert("rotation_euler", frame=t)
            _key_val(red, [(t - 1, 0.0), (t + 3, 1.0)])
            _key_val(glow, [(t - 1, 0.6), (t + 2, 14.0), (t + 10, 6.0)])
        recs.append((root, red, glow, mo, t))
    return recs


def surface_flames(recs, power_of, a, b):
    """Faol retseptorlar ustida kichik olov tillari (soxta "yonish")."""
    out = []
    for i, (root, red, glow, mo, t) in enumerate(recs):
        bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.12, radius2=0.45, depth=1.1)
        c = bpy.context.object
        c.name = f"SFire{i}"
        c.location = root.location + Vector((0, 0, 0.75))
        mat, power = K.fire_material(f"SFire{i}Mat", power_of(t), [(a - 30, 0.0), (b, -2.6 * (b - a + 30) / 24)],
                                     [(a - 30, i * 3.0), (b, i * 3.0 + (b - a + 30) / 24 * 1.6)])
        for fc in M._fcurves(mat.node_tree.animation_data.action):
            for k in fc.keyframe_points:
                k.interpolation = "LINEAR"
        C.assign(c, mat)
        c.visible_shadow = False
        out.append((c, power))
    sc = bpy.context.scene
    sc.cycles.volume_step_rate = 2.0
    sc.cycles.volume_bounces = 0
    return out


def tongue_lights():
    C.area_light("Key", (3.0, -5.0, 6.0), (math.radians(40), 0, math.radians(30)), 5.0, 1800, color=(1, 0.92, 0.88))
    C.area_light("Rim", (-4.0, 6.0, 2.5), (math.radians(-70), 0, math.radians(200)), 5.0, 1400, color=(1.0, 0.6, 0.6))


def shot06(a, b):
    """Til yuzasi: molekulalar retseptorlarga kiradi, retseptorlar qizil yonadi, soxta olov tillari."""
    recs = tongue_scene(a, b, a + 8, 44)
    surface_flames(recs, lambda t: [(t, 0.0), (t + 6, 0.9), (t + 30, 0.7)], a, b)
    tongue_lights()
    cam = C.camera(lens=35, fstop=2.8)
    C.cam_path(cam, [(a, (-4.2, -4.5, 1.6)), (b, (1.2, -3.6, 1.1))],
               [(a, (-1.6, 0.2, 0.4)), (b, (1.8, 0.2, 0.5))], handheld=0.005, seed=6)
    cam.data.dof.focus_object = bpy.data.objects[cam.name + "_tgt"]
    return cam


def shot12(a, b):
    """Sut: oq kasein sharchalari oqib kelib, kapsaitsinni retseptorlardan yulib ketadi; qizil -> ko'k, olov so'nadi."""
    rng = random.Random(12)
    recs = tongue_scene(a, b, a, 1, activated=True)
    wash = {}
    for i, (root, red, glow, mo, t) in enumerate(recs):
        wash[i] = a + 6 + int((root.location.x + 3.0) / 7.0 * 26)    # chapdan o'ngga sut to'lqini
    flames = surface_flames(recs, lambda t: [(a, 0.8)], a, b)
    for i, (c, power) in enumerate(flames):
        tw = wash[i]
        _key_val(power, [(tw, 0.8), (tw + 5, 0.0)])
    milk = sss_mat("MilkBlob", (0.95, 0.94, 0.9), sss=0.7, radius=(1, 0.95, 0.85), scale=0.3, rough=0.15, coat=0.5)
    # sut "to'lqini": chapdan o'ngga siljiydigan katta oq yuzalar
    for k in range(3):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=48, ring_count=24)
        w = bpy.context.object
        w.name = f"MilkWave{k}"
        w.scale = (3.0, 5.5, 0.55 + 0.1 * k)
        C.assign(w, milk)
        C.smooth(w)
        C.displace(w, "CLOUDS", size=0.5, strength=0.25, name=f"MW{k}")
        for f, x in [(a - 2, -9.5 - k * 1.2), (b, 1.2 - k * 1.6)]:
            w.location = (x, (k - 1) * 1.2, 0.05)
            w.keyframe_insert("location", frame=f)
        for fc in M._fcurves(w.animation_data.action):
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"
    # kasein sharchalari: to'lqin oldida dumalaydi, molekulani "yopishtirib" olib ketadi
    for i, (root, red, glow, mo, t) in enumerate(recs):
        tw = wash[i]
        dock = mo.location.copy()
        ball = sphere(f"Casein{i}", dock + Vector((-2.5, 0, 0.3)), 0.38, milk, seg=24)
        C.displace(ball, "CLOUDS", size=0.15, strength=0.08, name=f"Cs{i}")
        ball.keyframe_insert("location", frame=tw - 12)
        ball.location = dock + Vector((-0.1, 0, 0.1))
        ball.keyframe_insert("location", frame=tw)
        up = dock + Vector((1.8 + rng.uniform(0, 1), rng.uniform(-0.6, 0.6), 1.6 + rng.uniform(0, 1)))
        ball.location = up
        ball.keyframe_insert("location", frame=tw + 18)
        mo.keyframe_insert("location", frame=tw)
        mo.location = up + Vector((0.2, 0, 0.35))
        mo.keyframe_insert("location", frame=tw + 18)
        mo.keyframe_insert("rotation_euler", frame=tw)
        mo.rotation_euler = (mo.rotation_euler.x + 1.2, 0.6, mo.rotation_euler.z + 1.5)
        mo.keyframe_insert("rotation_euler", frame=tw + 18)
        _key_val(red, [(tw, 1.0), (tw + 6, 0.0)])
        _key_val(glow, [(tw, 6.0), (tw + 6, 1.2)])
    tongue_lights()
    cam = C.camera(lens=35, fstop=2.8)
    C.cam_path(cam, [(a, (-3.6, -4.6, 1.8)), (b, (0.8, -4.0, 1.3))],
               [(a, (-1.8, 0.0, 0.4)), (b, (1.6, 0.0, 0.6))], handheld=0.005, seed=12)
    cam.data.dof.focus_object = bpy.data.objects[cam.name + "_tgt"]
    return cam


# ------------------------------------------------------------------ 07: nerv tolalari
def nerve_mat():
    m = sss_mat("Nerve", (0.95, 0.78, 0.6), sss=0.6, radius=(1, 0.5, 0.3), scale=0.1, rough=0.3, coat=0.4)
    C.add_noise_color(m, (0.98, 0.85, 0.65), (0.85, 0.55, 0.45), scale=6, bump=0.3, bump_scale=40)
    return m


def shot07(a, b):
    """Nerv tolalari ichida qizil impulslar miya tomon yuguradi; kamera tolalar orasidan uchadi."""
    rng = random.Random(8)
    C.setup_render(576, 1024, samples=10)
    dome((0.3, 0.03, 0.05), 0.8, r=30, noise=0.3)
    nm = nerve_mat()
    pm, pe = emit_mat("Pulse", (1.0, 0.12, 0.03), 40.0)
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
        for j in range(2):
            k = rng.randint(1, 6)
            p0 = Vector(pts[k])
            br = [tuple(p0), tuple(p0 + Vector((rng.uniform(-0.8, 0.8), 0.7, rng.uniform(-0.8, 0.8)))),
                  tuple(p0 + Vector((rng.uniform(-1.5, 1.5), 1.6, rng.uniform(-1.5, 1.5))))]
            tube(f"B{i}_{j}", br, 0.035, nm)
    for i, cv in enumerate(curves):
        for k in range(4):
            s = sphere("Pulse", (0, 0, 0), 0.17, pm, seg=12, scale=(1, 3.0, 1))
            f0 = a - 20 + rng.randint(0, b - a)
            follow(s, cv, f0, f0 + 18, 0.0, 1.0)
            c = s.constraints[-1]
            c.use_curve_follow = True
            c.forward_axis = "FORWARD_Y"
    p = nm.node_tree.nodes["Principled BSDF"]
    p.inputs["Emission Color"].default_value = (1.0, 0.15, 0.05, 1)
    for f, v in [(a, 0.1), (a + 10, 0.5), (a + 20, 0.15), (a + 32, 0.7), (a + 44, 0.2), (b, 0.6)]:
        p.inputs["Emission Strength"].default_value = v
        p.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
    C.area_light("Key", (2.5, -4.0, 3.0), (math.radians(50), 0, math.radians(30)), 3.0, 900, color=(1, 0.8, 0.7))
    C.area_light("Back", (-1.0, 8.0, 1.0), (math.radians(-90), 0, 0), 4.0, 1500, color=(1, 0.3, 0.2))
    cam = C.camera(lens=24, fstop=2.8)
    C.cam_path(cam, [(a, (0.35, -7.5, 0.2)), (b, (-0.1, -1.0, -0.15))],
               [(a, (0.2, 0, 0.0)), (b, (-0.2, 5, 0.1))], handheld=0.006, seed=8)
    cam.data.dof.focus_distance = 2.5
    # piyoz tajribasi: kamera N14 ichidan o'tadi — yashiramiz
    for o in bpy.data.objects:
        hit = o.name == "N14" or o.name.startswith("B14_") or any(
            getattr(c, "target", None) and c.target.name == "N14" for c in o.constraints)
        if hit:
            o.hide_render = o.hide_viewport = True
    return cam


# ------------------------------------------------------------------ 08: miya trevogasi
def shot08(a, b):
    """Miya qizil "trevoga" bilan miltillaydi (sirena), pastdan signal uchqunlari keladi. Tez orbit."""
    C.setup_render(576, 1024, samples=10)
    dome((0.06, 0.02, 0.05), 0.8, r=40, noise=0.2)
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
    p.inputs["Emission Color"].default_value = (1.0, 0.06, 0.02, 1)
    keys = [(a, 0.0), (a + 6, 0.0)]
    f = a + 8
    while f < b:          # sirena: ~0.5 s davrli pulsatsiya
        keys += [(f, 5.0), (f + 6, 0.4)]
        f += 12
    for fr, v in keys:
        p.inputs["Emission Strength"].default_value = v
        p.inputs["Emission Strength"].keyframe_insert("default_value", frame=fr)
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
    sphere("Cerebellum", (0, 0.72, -0.55), 0.38, bm, seg=48, scale=(1.3, 0.8, 0.6))
    # pastdan (tildan) keladigan nerv miya ostiga kirib ketadi; qizil signal uchqunlari
    nm = nerve_mat()
    path = [(1.2, -2.4, -2.2), (0.8, -1.4, -1.2), (0.35, -0.6, -0.55), (0.15, -0.2, -0.3)]
    nerve = tube("Nerve", path, 0.025, nm)
    pm, pe = emit_mat("Signal", (1.0, 0.15, 0.04), 60.0)
    for k in range(6):
        s = sphere("Sig", (0, 0, 0), 0.06, pm, seg=12, scale=(1, 2.5, 1))
        f0 = a - 6 + k * 9
        follow(s, nerve, f0, f0 + 12, 0.0, 1.0)
        s.constraints[-1].use_curve_follow = True
        s.constraints[-1].forward_axis = "FORWARD_Y"
        key_vis(s, f0, f0 + 13, s_on=(1, 2.5, 1))
    # trevoga chirog'i: qizil, miltillaydi
    l = bpy.data.lights.new("Alarm", "POINT")
    l.color = (1.0, 0.1, 0.05)
    lo = C.link(bpy.data.objects.new("Alarm", l))
    lo.location = (0, -0.5, 1.6)
    lo.visible_camera = False
    for fr, v in keys:
        l.energy = v * 150
        l.keyframe_insert("energy", frame=fr)
    C.area_light("Key", (2.5, -2.5, 2.5), (math.radians(50), 0, math.radians(45)), 2.5, 500, color=(1, 0.88, 0.85))
    C.area_light("Rim", (-2.5, 2.5, 1.5), (math.radians(-60), 0, math.radians(-135)), 3.0, 900, color=(1.0, 0.3, 0.3))
    cam = C.camera(lens=30, fstop=2.8)
    pts = []
    for i in range(5):
        ang = math.radians(-60 + 70 * i / 4)
        pts.append((a + (b - a) * i / 4, (math.sin(ang) * 3.6, -math.cos(ang) * 3.6, 0.8 - 0.25 * i)))
    C.cam_path(cam, pts, [(a, (0, -0.2, -0.3)), (b, (0, 0, 0))], handheld=0.006, seed=8)
    cam.data.dof.focus_object = bpy.data.objects[cam.name + "_tgt"]
    return cam
