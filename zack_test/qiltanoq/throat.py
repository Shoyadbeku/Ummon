"""Qizilo'ngach makro dunyosi (dunyo boshi atrofida, masshtab ~x50: lumen radiusi R = 0.5 ≈ 1 sm).

Tunnel Z o'qi bo'ylab (ovqat -Z ga tushadi). Devor: ichki shilliq qavat (pushti, nam), shilliq osti (och),
mushak qavati (to'q qizil tolali), tashqi parda. Kesim (cutaway) varianti -Y tomonda ochiq — kamera shu tomonda.
Qiltanoq devorga THB burchakda qadalgan (o'ng-orqa devor), uchi lumen ichida tepaga qaragan.

Holatlar (shader qiymatlari, kalitlanadi): scratch_t (tirnalish izi uzunligi 0..1), inflame (yallig'lanish 0..1),
pulse (qizil yonib-o'chish), blood_t (qon izi uzunligi 0..1).
"""
import math
import random

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

import common as C

R = 0.5            # lumen radiusi
RO = 0.78          # devor tashqi radiusi
THB = math.radians(-31)     # qiltanoq qadalgan burchak (+X dan): kesim cheti (-35°) yonida — kesim yuzida ko'rinadi
ZB = 0.0                    # qiltanoq qadalgan balandlik
SLIDE = 0.6                 # 08-kadrda qiltanoq devor bo'ylab pastga sirpanadi
BONE_L = 0.95
P0 = Vector((R * math.cos(THB), R * math.sin(THB), ZB))
RAD = Vector((math.cos(THB), math.sin(THB), 0))
W = Vector((RO * math.cos(THB), RO * math.sin(THB), ZB - SLIDE))     # teshilish chiqish nuqtasi (tashqi yuza)
VALS = {}


# ------------------------------------------------------------------ shader yordamchisi
class NB:
    def __init__(self, mat):
        self.nt = mat.node_tree
        self.N = self.nt.nodes
        self.L = self.nt.links

    def n(self, t, **kw):
        x = self.N.new(t)
        for k, v in kw.items():
            setattr(x, k, v)
        return x

    def math(self, op, a, b=None, clamp=False):
        x = self.n("ShaderNodeMath", operation=op, use_clamp=clamp)
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                x.inputs[i].default_value = v
            else:
                self.L.new(v, x.inputs[i])
        return x.outputs[0]

    def vmath(self, op, a, b=None):
        x = self.n("ShaderNodeVectorMath", operation=op)
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (tuple, list, Vector)):
                x.inputs[i].default_value = tuple(v)
            else:
                self.L.new(v, x.inputs[i])
        out = x.outputs["Value"] if op in ("DOT_PRODUCT", "LENGTH", "DISTANCE") else x.outputs["Vector"]
        return out

    def value(self, name, v=0.0):
        x = self.n("ShaderNodeValue", name=name, label=name)
        x.outputs[0].default_value = v
        return x.outputs[0]

    def mix(self, fac, a, b):
        x = self.n("ShaderNodeMix", data_type="RGBA")
        self.L.new(fac, x.inputs["Factor"]) if not isinstance(fac, (int, float)) else None
        for sock, v in ((x.inputs[6], a), (x.inputs[7], b)):
            if isinstance(v, (tuple, list)):
                sock.default_value = (*v, 1) if len(v) == 3 else v
            else:
                self.L.new(v, sock)
        return x.outputs[2]

    def smooth(self, a, b, x):
        """smoothstep(a, b, x) — Map Range SMOOTHSTEP."""
        m = self.n("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP")
        m.inputs["From Min"].default_value = a
        m.inputs["From Max"].default_value = b
        self.L.new(x, m.inputs["Value"])
        return m.outputs[0]


def key_val(mat, name, keys, interp="BEZIER"):
    nd = mat.node_tree.nodes[name]
    for f, v in keys:
        nd.outputs[0].default_value = v
        nd.outputs[0].keyframe_insert("default_value", frame=f)
    ad = mat.node_tree.animation_data
    if ad and ad.action and interp != "BEZIER":
        import mixchar as M
        for fc in M._fcurves(ad.action):
            for k in fc.keyframe_points:
                k.interpolation = interp


def seg_mask(nb, P, A, D, t, w0, w1):
    """P nuqtadan [A, A + t*D] kesmagacha masofa -> 1 (kesmada) .. 0 (w1 dan uzoqda)."""
    v = nb.vmath("SUBTRACT", P, A)
    s = nb.math("DIVIDE", nb.vmath("DOT_PRODUCT", v, D), D.dot(D))
    s = nb.math("MINIMUM", nb.math("MAXIMUM", s, 0.0), t)
    sc = nb.n("ShaderNodeVectorMath", operation="SCALE")
    sc.inputs[0].default_value = tuple(D)
    nb.L.new(s, sc.inputs["Scale"])
    q = nb.vmath("ADD", sc.outputs["Vector"], A)
    d = nb.vmath("DISTANCE", P, q)
    m = nb.math("SUBTRACT", 1.0, nb.smooth(w0, w1, d))
    on = nb.math("GREATER_THAN", t, 0.002)
    return nb.math("MULTIPLY", m, on)


# ------------------------------------------------------------------ devor materiali
def wall_material(name="EsoWall"):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nb = NB(m)
    p = nb.N["Principled BSDF"]
    tc = nb.n("ShaderNodeTexCoord")
    P = tc.outputs["Object"]
    sep = nb.n("ShaderNodeSeparateXYZ")
    nb.L.new(P, sep.inputs[0])
    rad = nb.math("SQRT", nb.math("ADD", nb.math("MULTIPLY", sep.outputs[0], sep.outputs[0]),
                                  nb.math("MULTIPLY", sep.outputs[1], sep.outputs[1])))
    ang = nb.math("ARCTAN2", sep.outputs[1], sep.outputs[0])
    # qavatlar (radius bo'yicha)
    mr = nb.n("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = R - 0.03
    mr.inputs["From Max"].default_value = RO
    nb.L.new(rad, mr.inputs["Value"])
    ramp = nb.n("ShaderNodeValToRGB")
    nb.L.new(mr.outputs[0], ramp.inputs[0])
    cr = ramp.color_ramp
    cr.interpolation = "LINEAR"
    cr.elements[0].position = 0.0
    cr.elements[0].color = (0.62, 0.2, 0.22, 1)          # shilliq qavat
    cr.elements[1].position = 0.2
    cr.elements[1].color = (0.7, 0.3, 0.3, 1)
    for pos, col in [(0.27, (0.86, 0.66, 0.55, 1)), (0.38, (0.84, 0.6, 0.5, 1)), (0.43, (0.36, 0.04, 0.05, 1)),
                     (0.9, (0.42, 0.06, 0.07, 1)), (0.95, (0.6, 0.16, 0.15, 1)), (1.0, (0.62, 0.2, 0.18, 1))]:
        e = cr.elements.new(pos)
        e.color = col
    # mushak tolalari: ichki yarmi aylana (z bo'ylab chiziq), tashqi yarmi bo'ylama (burchak bo'ylab)
    fib1 = nb.math("SINE", nb.math("MULTIPLY", sep.outputs[2], 90.0))
    nzf = nb.n("ShaderNodeTexNoise")
    nzf.inputs["Scale"].default_value = 3.0
    nb.L.new(P, nzf.inputs["Vector"])
    fib2 = nb.math("SINE", nb.math("ADD", nb.math("MULTIPLY", ang, 110.0), nb.math("MULTIPLY", nzf.outputs["Fac"], 6.0)))
    outer = nb.smooth(R + 0.38 * (RO - R), R + 0.42 * (RO - R), rad)
    fib = nb.n("ShaderNodeMix", data_type="FLOAT")
    nb.L.new(outer, fib.inputs["Factor"])
    nb.L.new(fib1, fib.inputs[2])
    nb.L.new(fib2, fib.inputs[3])
    musc = nb.smooth(R + 0.12, R + 0.15, rad)
    fibv = nb.math("MULTIPLY", nb.math("MULTIPLY", fib.outputs[0], 0.5), musc)
    fibv = nb.math("MULTIPLY", fibv, nb.math("SUBTRACT", 1.0, nb.math("MULTIPLY", nb.smooth(RO - 0.03, RO - 0.01, rad), 0.6)))
    # shovqin + qon tomirlari (Voronoi qirralari) shilliq qavatda
    nz = nb.n("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 6.0
    nz.inputs["Detail"].default_value = 8.0
    nb.L.new(P, nz.inputs["Vector"])
    # tomirlar: shovqin bilan buzilgan koordinatada Voronoi qirralari (kafel ko'rinmasin)
    nzv = nb.n("ShaderNodeTexNoise")
    nzv.inputs["Scale"].default_value = 2.5
    nzv.inputs["Detail"].default_value = 3.0
    nb.L.new(P, nzv.inputs["Vector"])
    scl = nb.n("ShaderNodeVectorMath", operation="SCALE")
    nb.L.new(nzv.outputs["Color"], scl.inputs[0])
    scl.inputs["Scale"].default_value = 0.3
    dist = nb.vmath("ADD", P, scl.outputs["Vector"])
    vor = nb.n("ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE")
    vor.inputs["Scale"].default_value = 3.2
    vor.inputs["Randomness"].default_value = 1.0
    nb.L.new(dist, vor.inputs["Vector"])
    vor2 = nb.n("ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE")
    vor2.inputs["Scale"].default_value = 9.0
    nb.L.new(dist, vor2.inputs["Vector"])
    vein = nb.math("MAXIMUM", nb.math("SUBTRACT", 1.0, nb.smooth(0.0, 0.012, vor.outputs["Distance"])),
                   nb.math("MULTIPLY", nb.math("SUBTRACT", 1.0, nb.smooth(0.0, 0.008, vor2.outputs["Distance"])), 0.5))
    inner = nb.math("SUBTRACT", 1.0, nb.smooth(R + 0.06, R + 0.09, rad))
    outs = nb.smooth(RO - 0.03, RO - 0.01, rad)
    vein = nb.math("MULTIPLY", nb.math("MULTIPLY", vein, nb.math("MAXIMUM", inner, outs)), 0.45)
    base = nb.mix(nb.math("MULTIPLY", nz.outputs["Fac"], 0.5), ramp.outputs[0], (0.5, 0.12, 0.14))
    base = nb.mix(vein, base, (0.3, 0.02, 0.07))
    base = nb.mix(fibv, base, (0.15, 0.01, 0.015))
    # --- tirnalish izi (qiltanoq sirpangan yo'l)
    A = P0 + Vector((0, 0, 0.03))
    D = Vector((0, 0, -SLIDE))
    st = nb.value("scratch_t", 0.0)
    scr = seg_mask(nb, P, A, D, st, 0.012, 0.045)
    scr = nb.math("MULTIPLY", scr, inner)
    base = nb.mix(scr, base, (0.55, 0.0, 0.01))
    # --- yallig'lanish (W atrofida)
    inf = nb.value("inflame", 0.0)
    pul = nb.value("pulse", 0.0)
    dw = nb.vmath("DISTANCE", P, tuple(W))
    infm = nb.math("MULTIPLY", nb.math("SUBTRACT", 1.0, nb.smooth(0.0, 1.0, nb.math("DIVIDE", dw,
                   nb.math("ADD", nb.math("MULTIPLY", inf, 0.9), 0.001)))), nb.math("MINIMUM", nb.math("MULTIPLY", inf, 3.0), 1.0))
    base = nb.mix(infm, base, (0.75, 0.02, 0.02))
    # --- qon izi (W dan pastga, ichki va tashqi yuzada)
    bt = nb.value("blood_t", 0.0)
    bl1 = seg_mask(nb, P, W, Vector((0, 0, -1.4)), bt, 0.02, 0.06)
    Wi = Vector((R * math.cos(THB), R * math.sin(THB), ZB - SLIDE))
    bl2 = seg_mask(nb, P, Wi, Vector((0, 0, -1.2)), bt, 0.02, 0.07)
    blood = nb.math("MAXIMUM", bl1, bl2)
    base = nb.mix(blood, base, (0.16, 0.0, 0.004))
    nb.L.new(base, p.inputs["Base Color"])
    # yaltiroq nam yuza, SSS
    p.inputs["Roughness"].default_value = 0.32
    p.inputs["Coat Weight"].default_value = 1.0
    p.inputs["Coat Roughness"].default_value = 0.04
    nb.L.new(nb.math("ADD", nb.math("MULTIPLY", inner, 0.7), 0.1), p.inputs["Coat Weight"])
    p.inputs["Subsurface Weight"].default_value = 0.35
    p.inputs["Subsurface Radius"].default_value = (1.0, 0.3, 0.2)
    p.inputs["Subsurface Scale"].default_value = 0.02
    if hasattr(p, "subsurface_method"):
        p.subsurface_method = "BURLEY"
    # emissiya: yallig'lanish pulsatsiyasi + tirnalish qizilligi
    em = nb.math("ADD", nb.math("MULTIPLY", nb.math("MULTIPLY", infm, pul), 2.2), nb.math("MULTIPLY", scr, 0.35))
    p.inputs["Emission Color"].default_value = (1.0, 0.05, 0.02, 1)
    nb.L.new(em, p.inputs["Emission Strength"])
    # bump: burmalar shovqini + tirnalish o'yig'i + tolalar
    h = nb.math("ADD", nb.math("MULTIPLY", nz.outputs["Fac"], 0.6), nb.math("MULTIPLY", scr, -1.2))
    h = nb.math("ADD", h, nb.math("MULTIPLY", fibv, 0.6))
    h = nb.math("ADD", h, nb.math("MULTIPLY", infm, 0.5))
    bp = nb.n("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.35
    bp.inputs["Distance"].default_value = 0.02
    nb.L.new(h, bp.inputs["Height"])
    nb.L.new(bp.outputs[0], p.inputs["Normal"])
    nb.L.new(bp.outputs[0], p.inputs["Coat Normal"])
    return m


# ------------------------------------------------------------------ tunnel
def r_in(t, z):
    return R * (1.0 + 0.07 * math.sin(7 * t + 0.4) + 0.025 * math.sin(3 * t + 2.0 * z))


def r_out(t, z):
    return RO + 0.015 * math.sin(5 * t + 1.3 * z)


def build_tube(cut=True, z0=-4.5, z1=4.5, rows=150, name="Eso", gap=(-145, -35)):
    """cut=True: gap (gradus) oralig'i kesilgan (sukut: -Y tomonda). Ichki vertekslar 'inner' guruhida (luqma bo'rtmasi uchun)."""
    if cut:
        a0, a1 = math.radians(gap[1]), math.radians(gap[0] + 360)
        nseg = 120
        ths = [a0 + (a1 - a0) * i / nseg for i in range(nseg + 1)]
    else:
        nseg = 144
        ths = [2 * math.pi * i / nseg for i in range(nseg)]
    zs = [z0 + (z1 - z0) * j / rows for j in range(rows + 1)]
    bm = bmesh.new()
    inner, outer = [], []
    for z in zs:
        inner.append([bm.verts.new((r_in(t, z) * math.cos(t), r_in(t, z) * math.sin(t), z)) for t in ths])
        outer.append([bm.verts.new((r_out(t, z) * math.cos(t), r_out(t, z) * math.sin(t), z)) for t in ths])
    nt = len(ths)
    rng = range(nt - 1) if cut else range(nt)
    for j in range(rows):
        for i in rng:
            k = (i + 1) % nt
            bm.faces.new((inner[j][i], inner[j + 1][i], inner[j + 1][k], inner[j][k]))      # normal ichkariga
            bm.faces.new((outer[j][i], outer[j][k], outer[j + 1][k], outer[j + 1][i]))
    if cut:     # kesim yuzlari (alohida vertekslar: keskin qirra)
        for i, sgn in ((0, 1), (nt - 1, -1)):
            t = ths[i]
            col = []
            for z in zs:
                row = []
                for s in range(6):
                    rr = r_in(t, z) + (r_out(t, z) - r_in(t, z)) * s / 5
                    row.append(bm.verts.new((rr * math.cos(t), rr * math.sin(t), z)))
                col.append(row)
            for j in range(rows):
                for s in range(5):
                    q = (col[j][s], col[j][s + 1], col[j + 1][s + 1], col[j + 1][s])
                    bm.faces.new(q if sgn > 0 else q[::-1])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = C.link(bpy.data.objects.new(name, me))
    for p in me.polygons:
        p.use_smooth = True
    vg = o.vertex_groups.new(name="inner")
    n_in = len(zs) * nt
    # bmesh vertekslari tartib bilan: har z qatorida avval inner, keyin outer
    ids = []
    for j in range(len(zs)):
        base = j * 2 * nt
        ids += list(range(base, base + nt))
    vg.add(ids, 1.0, "REPLACE")
    o["n_in"] = n_in
    C.assign(o, wall_material())
    return o


def bulge(tube, driver_obj, strength=-0.16, name="Bulge"):
    """Luqma o'tayotgan joyda lumen kengayadi: sferik BLEND tekstura driver_obj koordinatasida."""
    t = bpy.data.textures.new(name, "BLEND")
    t.progression = "SPHERICAL"
    m = tube.modifiers.new(name, "DISPLACE")
    m.texture = t
    m.texture_coords = "OBJECT"
    m.texture_coords_object = driver_obj
    m.direction = "NORMAL"
    m.mid_level = 0.0
    m.strength = strength
    m.vertex_group = "inner"
    return m


def swell(tube, center, radius, keys, name="Swell"):
    """Yallig'langan joy shishadi (ichki va tashqi yuza bir xil — devor qalinlashadi)."""
    e = C.link(bpy.data.objects.new(name + "_c", None))
    e.location = center
    e.scale = (radius,) * 3
    t = bpy.data.textures.new(name, "BLEND")
    t.progression = "SPHERICAL"
    m = tube.modifiers.new(name, "DISPLACE")
    m.texture = t
    m.texture_coords = "OBJECT"
    m.texture_coords_object = e
    m.direction = "NORMAL"
    m.mid_level = 0.0
    for f, v in keys:
        m.strength = v
        m.keyframe_insert("strength", frame=f)
    return m


# ------------------------------------------------------------------ qiltanoq
def bone_material():
    m = C.principled("FishBone", (0.93, 0.9, 0.82), rough=0.22, sss=0.6, sss_radius=(1, 0.9, 0.7), sss_scale=0.03, coat=0.6)
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Transmission Weight"].default_value = 0.25
    p.inputs["Emission Color"].default_value = (1.0, 0.95, 0.85, 1)
    p.inputs["Emission Strength"].default_value = 0.0
    return m


def bone_mesh(name="Qiltanoq", L=BONE_L, r=0.03, curve=0.08):
    """Ingichka egilgan igna: origin = qadaladigan uchi, uzunasi +X; ikkala uchi o'tkir."""
    bm = bmesh.new()
    n, k = 40, 10
    rings = []
    for i in range(n + 1):
        s = i / n
        x = L * s
        y = curve * math.sin(math.pi * s) * 0.6
        z = curve * (s * s - s)
        rr = r * (math.sin(math.pi * min(max(s, 0.02), 0.98)) ** 0.55)
        if s < 0.5:
            rr *= 0.75 + 0.5 * s
        ring = []
        for j in range(k):
            a = 2 * math.pi * j / k
            ring.append(bm.verts.new((x, y + rr * math.cos(a), z + rr * math.sin(a))))
        rings.append(ring)
    for i in range(n):
        for j in range(k):
            jj = (j + 1) % k
            bm.faces.new((rings[i][j], rings[i][jj], rings[i + 1][jj], rings[i + 1][j]))
    tip0 = bm.verts.new((-0.004, 0, 0))
    tip1 = bm.verts.new((L + 0.004, curve * 0, 0))
    for j in range(k):
        jj = (j + 1) % k
        bm.faces.new((tip0, rings[0][jj], rings[0][j]))
        bm.faces.new((tip1, rings[n][j], rings[n][jj]))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = C.link(bpy.data.objects.new(name, me))
    C.smooth(o)
    C.assign(o, bone_material())
    return o


def bone_rig(free_dir=None, depth=0.12):
    """Qiltanoq: pivot (bo'sh ob'ekt) qadalish nuqtasida; bola qiltanoq pivot fazosida -X bo'ylab
    devorga 'depth' qadar botgan. Pivot burilishi = qiltanoq yo'nalishi (+X = lumen ichiga qaragan erkin uchi)."""
    piv = C.link(bpy.data.objects.new("BonePivot", None))
    piv.location = P0
    piv.rotation_mode = "QUATERNION"
    set_dir(piv, free_dir or bone_dir(0.0))
    b = bone_mesh()
    b.parent = piv
    b.location = (-depth, 0, 0)
    return piv, b


def bone_dir(tilt):
    """tilt 0: erkin uchi lumen ichiga va tepaga (~41°); 1: bosilgan — pastga va devorga yaqin."""
    a = Vector((-0.75, 0.66))
    b = Vector((-0.86, -0.5))
    v = a.lerp(b, tilt).normalized()
    # radial tashkil etuvchisi ichkariga (-RAD), z tashkil etuvchisi v.y
    d = (-RAD) * abs(v.x) + Vector((0, 0, v.y))
    return d.normalized()


def set_dir(piv, d, f=None):
    piv.rotation_quaternion = Vector((1, 0, 0)).rotation_difference(d)
    if f is not None:
        piv.keyframe_insert("rotation_quaternion", frame=f)


# ------------------------------------------------------------------ non luqmasi
def bolus(name="Bolus", r=0.52):
    bpy.ops.mesh.primitive_ico_sphere_add(radius=1.0, subdivisions=5)
    o = bpy.context.object
    o.name = name
    o.scale = (r, r * 0.97, r * 1.45)
    C.displace(o, "CLOUDS", size=0.35, strength=0.12, depth=3, coords="LOCAL", name=name + "_lumps")
    C.displace(o, "VORONOI", size=0.12, strength=0.04, coords="LOCAL", name=name + "_crumb")
    m = C.principled("BreadBolus", (0.82, 0.66, 0.44), rough=0.55, sss=0.25, sss_radius=(1, 0.8, 0.5), sss_scale=0.03, coat=0.35)
    C.add_noise_color(m, (0.86, 0.72, 0.5), (0.62, 0.42, 0.22), scale=5, bump=0.6, bump_scale=40)
    C.assign(o, m)
    C.smooth(o)
    return o


def move_bolus(b, keys):
    for f, z in keys:
        b.location = (0, 0, z)
        b.keyframe_insert("location", frame=f)


# ------------------------------------------------------------------ qon tomchilari
def blood_material():
    m = C.principled("Blood", (0.2, 0.0, 0.005), rough=0.08, sss=0.3, sss_radius=(1, 0.1, 0.05), sss_scale=0.01, coat=1.0)
    return m


def blood_drops(start, end, n=10, seed=4):
    rng = random.Random(seed)
    mat = blood_material()
    out = []
    for i in range(n):
        inside = i % 2 == 0
        base = (Vector((R * math.cos(THB), R * math.sin(THB), ZB - SLIDE)) - RAD * 0.03) if inside else W + RAD * 0.03
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=16, ring_count=8)
        d = bpy.context.object
        d.name = f"BloodDrop{i}"
        C.assign(d, mat)
        C.smooth(d)
        t0 = start + rng.randint(0, max(1, (end - start) // 2))
        dz = rng.uniform(0.5, 1.3)
        side = Vector((-RAD.y, RAD.x, 0)) * rng.uniform(-0.12, 0.12)
        r = rng.uniform(0.016, 0.028)
        d.location = base + side
        d.scale = (0.001,) * 3
        d.keyframe_insert("scale", frame=t0)
        d.keyframe_insert("location", frame=t0)
        d.scale = (r, r, r * 1.3)
        d.keyframe_insert("scale", frame=t0 + 6)
        d.keyframe_insert("location", frame=t0 + 6)
        d.location = base + side + Vector((0, 0, -dz))
        d.scale = (r * 0.8, r * 0.8, r * 2.2)
        d.keyframe_insert("location", frame=end + 10)
        d.keyframe_insert("scale", frame=end + 10)
        out.append(d)
    return out


# ------------------------------------------------------------------ endoskop qisqichi
def forceps():
    """Qora egiluvchan endoskop naychasi + uchidagi chiroq + ikki jag'li metall qisqich.
    Origin = naycha uchi, naycha +Z ga cho'ziladi, jag'lar -Z ga qaragan."""
    root = C.link(bpy.data.objects.new("Scope", None))
    blk = C.principled("ScopeBlack", (0.015, 0.015, 0.018), rough=0.35, coat=0.6)
    met = C.principled("Steel", (0.8, 0.8, 0.82), rough=0.18)
    met.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 1.0
    bpy.ops.mesh.primitive_cylinder_add(radius=0.17, depth=6.0, vertices=48)
    t = bpy.context.object
    t.name = "ScopeTube"
    t.parent = root
    t.location = (0, 0, 3.0)
    C.assign(t, blk)
    C.smooth(t)
    # uchidagi halqa va chiroq "ko'zlari"
    bpy.ops.mesh.primitive_torus_add(major_radius=0.165, minor_radius=0.018, major_segments=48, minor_segments=8)
    rg = bpy.context.object
    rg.parent = root
    C.assign(rg, met)
    led = C.principled("LED", (1, 1, 1), emission=(1.0, 0.96, 0.9), emit_strength=3.0)
    for k, (x, y) in enumerate([(0.09, 0.05), (-0.09, 0.05)]):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.035, depth=0.01, vertices=24)
        l = bpy.context.object
        l.name = f"LED{k}"
        l.parent = root
        l.location = (x, y, -0.004)
        C.assign(l, led)
    lens = C.principled("ScopeLens", (0.02, 0.03, 0.06), rough=0.02, coat=1.0)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.045, depth=0.01, vertices=24)
    ln = bpy.context.object
    ln.parent = root
    ln.location = (0.0, -0.08, -0.004)
    C.assign(ln, lens)
    # qisqich: ingichka sim + ikki jag' (pivot atrofida ochiladi)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.025, depth=0.5, vertices=16)
    w = bpy.context.object
    w.parent = root
    w.location = (0, -0.0, -0.25)
    C.assign(w, met)
    jaws = []
    for sgn in (1, -1):
        piv = C.link(bpy.data.objects.new(f"JawPiv{sgn}", None))
        piv.parent = root
        piv.location = (0, 0, -0.5)
        bpy.ops.mesh.primitive_cube_add(size=1)
        j = bpy.context.object
        j.name = f"Jaw{sgn}"
        j.parent = piv
        j.scale = (0.022, 0.045, 0.16)
        j.location = (sgn * 0.022, 0, -0.16)
        bev = j.modifiers.new("Bev", "BEVEL")
        bev.width = 0.01
        bev.segments = 2
        C.assign(j, met)
        jaws.append((sgn, piv))
    return root, jaws


def jaw_open(jaws, f, deg):
    for sgn, piv in jaws:
        piv.rotation_euler = (0, math.radians(sgn * deg), 0)
        piv.keyframe_insert("rotation_euler", frame=f)


# ------------------------------------------------------------------ dunyo va yorug'lik
def world_dark(col=(0.004, 0.006, 0.012)):
    C.world_color(col, 1.0)


def lights_cut(cam_side=Vector((0, -1, 0)), key=60.0, rim=120.0):
    """Kesim kadrlari: studiya yorug'i — oldindan yumshoq kalit, orqadan qizil-pushti rim, tepadan."""
    k = C.area_light("CutKey", Vector((-1.6, -3.2, 2.0)), (0, 0, 0), 2.0, key * 6, color=(1.0, 0.93, 0.88))
    C.look_at(k, Vector((0, 0, 0)))
    r = C.area_light("CutRim", Vector((2.5, 2.5, 1.0)), (0, 0, 0), 2.0, rim * 6, color=(1.0, 0.5, 0.45))
    C.look_at(r, Vector((0, 0, 0)))
    f = C.area_light("CutFill", Vector((2.8, -2.0, -1.5)), (0, 0, 0), 1.5, key * 2.5, color=(0.6, 0.75, 1.0))
    C.look_at(f, Vector((0, 0, 0)))
    for o in (k, r, f):
        o.visible_camera = False
    return k, r, f


def lights_inside(cam, top=True):
    """Tunnel ichi: kamera yonida endoskop chirog'i + uzoqda iliq yorug'lik."""
    pl = C.point_light("ScopeKey", cam.location + Vector((0.05, -0.05, 0.0)), 30.0, color=(1.0, 0.92, 0.85), radius=0.35)
    pl.visible_camera = False
    c = pl.constraints.new("COPY_LOCATION")
    c.target = cam
    c.use_offset = False
    far = C.point_light("FarGlow", Vector((0, 0, -3.5)), 15.0, color=(1.0, 0.45, 0.35), radius=0.3)
    far.visible_camera = False
    if top:
        tl = C.point_light("TopGlow", Vector((0, 0, 3.6)), 30.0, color=(1.0, 0.75, 0.6), radius=0.3)
        tl.visible_camera = False
    return pl
