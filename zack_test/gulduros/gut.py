# gulduros.py ning davomi (exec bilan): rentgen qorin, ichak tunneli, bo'sh oshqozon ichi, halqalar, kameralar, yorug'lik, render.

# ======================================================================
# 3) PERISTALTIKA: egri chiziq -> quvur (GN). Qisqarish halqasi: radius *= 1 - Depth*g + Bulge*g2,
#    g = exp(-((u-Phase)/Width)^2), g2 — halqa oldidagi bo'rtiq (itarilgan tarkib). "u" va "sq" (g) shader uchun saqlanadi.
# ======================================================================
_GUT = None
def gut_group():
    global _GUT
    if _GUT: return _GUT
    ng = bpy.data.node_groups.new("Gut", "GeometryNodeTree"); I = ng.interface
    I.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    for nm, v in (("Radius", 0.01), ("Phase", -1.0), ("Depth", 0.0), ("Width", 0.03), ("Bulge", 0.0)):
        s = I.new_socket(nm, in_out="INPUT", socket_type="NodeSocketFloat"); s.default_value = v
    for nm, v in (("Count", 128), ("Res", 16)):
        s = I.new_socket(nm, in_out="INPUT", socket_type="NodeSocketInt"); s.default_value = v
    I.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N = ng.nodes; L = ng.links; gi = N.new("NodeGroupInput"); go = N.new("NodeGroupOutput")
    rs = N.new("GeometryNodeResampleCurve"); L.new(gi.outputs["Geometry"], rs.inputs["Curve"]); L.new(gi.outputs["Count"], rs.inputs["Count"])
    par = N.new("GeometryNodeSplineParameter"); u = par.outputs["Factor"]
    d = M_(N, L, "DIVIDE", M_(N, L, "SUBTRACT", u, gi.outputs["Phase"]), gi.outputs["Width"])
    g = M_(N, L, "EXPONENT", M_(N, L, "MULTIPLY", M_(N, L, "MULTIPLY", d, d), -1.0))
    d2 = M_(N, L, "SUBTRACT", d, 1.5)
    g2 = M_(N, L, "EXPONENT", M_(N, L, "MULTIPLY", M_(N, L, "MULTIPLY", d2, d2), -1.0))
    fac = M_(N, L, "ADD", M_(N, L, "SUBTRACT", 1.0, M_(N, L, "MULTIPLY", g, gi.outputs["Depth"])), M_(N, L, "MULTIPLY", g2, gi.outputs["Bulge"]))
    st = N.new("GeometryNodeStoreNamedAttribute"); st.data_type = "FLOAT"; st.domain = "POINT"; st.inputs["Name"].default_value = "u"
    L.new(rs.outputs[0], st.inputs["Geometry"]); L.new(u, st.inputs["Value"])
    st2 = N.new("GeometryNodeStoreNamedAttribute"); st2.data_type = "FLOAT"; st2.domain = "POINT"; st2.inputs["Name"].default_value = "sq"
    L.new(st.outputs[0], st2.inputs["Geometry"]); L.new(g, st2.inputs["Value"])
    circ = N.new("GeometryNodeCurvePrimitiveCircle"); circ.inputs["Radius"].default_value = 1.0; L.new(gi.outputs["Res"], circ.inputs["Resolution"])
    rad = N.new("GeometryNodeInputRadius")
    scl = M_(N, L, "MULTIPLY", M_(N, L, "MULTIPLY", rad.outputs[0], gi.outputs["Radius"]), fac)
    cm = N.new("GeometryNodeCurveToMesh"); L.new(st2.outputs[0], cm.inputs["Curve"]); L.new(circ.outputs["Curve"], cm.inputs["Profile Curve"])
    L.new(scl, cm.inputs["Scale"]); cm.inputs["Fill Caps"].default_value = True
    sm = N.new("GeometryNodeSetShadeSmooth"); L.new(cm.outputs[0], sm.inputs["Geometry"]); L.new(sm.outputs[0], go.inputs[0])
    _GUT = ng
    return ng
def _gid(nm): return next(it.identifier for it in gut_group().interface.items_tree if getattr(it, "name", "") == nm and it.in_out == "INPUT")

def catmull(pts, rads, n=8):
    P_ = [Vector(p) for p in pts]; P_ = [P_[0] * 2 - P_[1]] + P_ + [P_[-1] * 2 - P_[-2]]
    Rr = [rads[0]] + list(rads) + [rads[-1]]
    out = []
    for i in range(1, len(P_) - 2):
        p0, p1, p2, p3 = P_[i - 1], P_[i], P_[i + 1], P_[i + 2]
        for k in range(n):
            t = k / n; t2 = t * t; t3 = t2 * t
            p = 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3)
            out.append((p, Rr[i] + (Rr[i + 1] - Rr[i]) * t))
    out.append((P_[-2], Rr[-2]))
    return out
class Path:
    """arc-length bo'yicha parametrlangan yo'l (GN 'Spline Parameter' ham uzunlik bo'yicha)"""
    def __init__(s, samples):
        s.p = [a for a, b in samples]; s.r = [b for a, b in samples]; s.c = [0.0]
        for i in range(1, len(s.p)): s.c.append(s.c[-1] + (s.p[i] - s.p[i - 1]).length)
        s.L = s.c[-1]
    def at(s, u):
        d = max(0.0, min(1.0, u)) * s.L
        for i in range(1, len(s.c)):
            if s.c[i] >= d:
                t = (d - s.c[i - 1]) / max(1e-9, s.c[i] - s.c[i - 1])
                return s.p[i - 1].lerp(s.p[i], t), s.r[i - 1] + (s.r[i] - s.r[i - 1]) * t, (s.p[i] - s.p[i - 1]).normalized()
        return s.p[-1], s.r[-1], (s.p[-1] - s.p[-2]).normalized()
PATHS = {}
def gut_tube(name, pts, rads, radius, m, parent=None, count=128, res=16, n=8):
    smp = catmull(pts, rads, n)
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"
    sp = cu.splines.new("POLY"); sp.points.add(len(smp) - 1)
    for i, (p, r) in enumerate(smp): sp.points[i].co = (*p, 1.0); sp.points[i].radius = r
    o = bpy.data.objects.new(name, cu); sc.collection.objects.link(o); o.parent = parent; cu.materials.append(m)
    md = o.modifiers.new("gut", "NODES"); md.node_group = gut_group(); md.show_viewport = False
    gs(o, Radius=radius, Count=count, Res=res)
    PATHS[name] = Path([(p, r * radius) for p, r in smp])
    return o
def gs(o, **kw):
    for k, v in kw.items(): P.set_mod(o, "gut", _gid(k), v)
def gk(o, f, **kw):
    for k, v in kw.items(): P.key_mod(o, "gut", _gid(k), f, v)

# ---------------- organ materiali (rentgen ichida: chetlari qalin, o'rtasi shaffof) ----------------
def organ_mat(name, col, ecol, stripes=60.0, alpha_min=0.35):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    out = N["Material Output"]; b = N["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.3; b.inputs["Coat Weight"].default_value = 0.6; b.inputs["Coat Roughness"].default_value = 0.1
    b.inputs["Subsurface Weight"].default_value = 0.3; b.inputs["Subsurface Scale"].default_value = 0.005
    glow = value_node(m, "glow", 0.6); amp = value_node(m, "amp", 0.0); musc = value_node(m, "musc", 0.0); clean = value_node(m, "clean", 0.0)
    ua = N.new("ShaderNodeAttribute"); ua.attribute_name = "u"; sq = N.new("ShaderNodeAttribute"); sq.attribute_name = "sq"
    # aylana mushak tolalari: u bo'ylab chiziqlar
    sw = M_(N, L, "POWER", M_(N, L, "ABSOLUTE", M_(N, L, "SINE", M_(N, L, "MULTIPLY", ua.outputs["Fac"], stripes * 6.2832))), 6.0)
    base = N.new("ShaderNodeMix"); base.data_type = "RGBA"; base.inputs[6].default_value = (*col, 1); base.inputs[7].default_value = (0.55, 0.02, 0.03, 1)
    L.new(M_(N, L, "MULTIPLY", sw, musc), base.inputs["Factor"]); L.new(base.outputs[2], b.inputs["Base Color"])
    ec = N.new("ShaderNodeMix"); ec.data_type = "RGBA"; ec.inputs[6].default_value = (*ecol, 1); ec.inputs[7].default_value = (0.1, 1.0, 0.75, 1)
    L.new(clean, ec.inputs["Factor"])
    ec2 = N.new("ShaderNodeMix"); ec2.data_type = "RGBA"; L.new(ec.outputs[2], ec2.inputs[6]); ec2.inputs[7].default_value = (1.0, 0.08, 0.04, 1)
    L.new(M_(N, L, "MULTIPLY", sw, musc), ec2.inputs["Factor"]); L.new(ec2.outputs[2], b.inputs["Emission Color"])
    e = M_(N, L, "ADD", glow, M_(N, L, "MULTIPLY", sq.outputs["Fac"], amp))
    e = M_(N, L, "ADD", e, M_(N, L, "MULTIPLY", M_(N, L, "MULTIPLY", sw, musc), 2.0))
    L.new(e, b.inputs["Emission Strength"])
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.45
    tr = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader")
    L.new(M_(N, L, "ADD", M_(N, L, "MULTIPLY", lw.outputs["Facing"], 1.0 - alpha_min), alpha_min, clamp=True), mx.inputs[0])
    L.new(tr.outputs[0], mx.inputs[1]); L.new(b.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0])
    return m
def xr_mat(name, col=(0.35, 0.75, 1.0)):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    out = N["Material Output"]; N.remove(N["Principled BSDF"])
    gl = value_node(m, "glow", 1.0)
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.35
    fac = M_(N, L, "POWER", lw.outputs["Facing"], 1.6)
    em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*col, 1)
    L.new(M_(N, L, "ADD", M_(N, L, "MULTIPLY", fac, gl), 0.012), em.inputs["Strength"])
    tr = N.new("ShaderNodeBsdfTransparent")
    mx = N.new("ShaderNodeMixShader"); L.new(M_(N, L, "ADD", M_(N, L, "MULTIPLY", fac, 0.55), 0.03, clamp=True), mx.inputs[0])
    L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0])
    return m
def bone_mat(name):
    m = xr_mat(name, (0.82, 0.92, 1.0)); val_key(m, "glow", 1, 1.3); return m

# ======================================================================
# 4) RENTGEN: shaffof Megan; Spine fazosida (X chap, Y tepa, Z old) oshqozon, o'n ikki barmoqli ichak, ingichka va yo'g'on ichak
# ======================================================================
xbody = xr_mat("xr_body")
ghosts = []
for o in mmeshes:
    if "Eyelash" in o.name or "Sneakers" in o.name: continue
    gh = o.copy(); gh.name = o.name + "_xray"; sc.collection.objects.link(gh)
    gh.animation_data_clear()
    for slot in gh.material_slots: slot.link = "OBJECT"; slot.material = xbody
    ghosts.append(gh)
for gh in ghosts: vis(gh, XR, recursive=False)
for o in mmeshes: vis(o, LIB, recursive=False)
xr_objs = []
def X_(o): xr_objs.append(o); return o
OS = float(os.environ.get("ORG_S", 1.0))          # organlar masshtabi
orgE = X_(empty("orgE", (0, 0, 0.0), spineE)); orgE.scale = (OS,) * 3
st_m = organ_mat("stomach_m", (0.85, 0.42, 0.38), (1.0, 0.45, 0.3), stripes=22.0, alpha_min=0.3)
si_m = organ_mat("small_int_m", (0.9, 0.55, 0.45), (1.0, 0.55, 0.35), stripes=90.0, alpha_min=0.45)
co_m = organ_mat("colon_m", (0.78, 0.5, 0.4), (1.0, 0.5, 0.3), stripes=40.0, alpha_min=0.35)
es_m = organ_mat("esoph_m", (0.85, 0.45, 0.4), (1.0, 0.45, 0.3), stripes=30.0, alpha_min=0.5)
# oshqozon: J shakli (kardiya -> fundus -> tana -> katta egrilik -> antrum -> pilorus)
STP = [(0.005, 0.215, 0.035), (0.05, 0.225, 0.045), (0.078, 0.18, 0.06), (0.078, 0.12, 0.07), (0.055, 0.075, 0.08), (0.01, 0.065, 0.085),
       (-0.035, 0.085, 0.08), (-0.055, 0.11, 0.07)]
STR = [0.45, 0.95, 1.0, 0.95, 0.85, 0.65, 0.42, 0.25]
stomach = X_(gut_tube("stomach", STP, STR, 0.042, st_m, orgE, count=96, res=24))
esoph = X_(gut_tube("esoph", [(0.0, 0.42, -0.02), (0.0, 0.33, 0.0), (0.002, 0.26, 0.02), (0.006, 0.22, 0.034)], [1, 1, 1, 1.2], 0.0075, es_m, orgE, count=32, res=12))
duo = X_(gut_tube("duo", [(-0.055, 0.11, 0.07), (-0.075, 0.09, 0.06), (-0.075, 0.045, 0.055), (-0.045, 0.03, 0.05), (-0.0, 0.035, 0.05), (0.03, 0.045, 0.06)],
                  [1] * 6, 0.011, si_m, orgE, count=48, res=12))
# ingichka ichak: qorin o'rtasida ilonizi qatlamlar
rs_ = random.Random(4); SIP = [(0.03, 0.045, 0.06)]
rows = 9
for k in range(rows):
    y = 0.03 - k * 0.019; xs_ = (-0.075, -0.025, 0.025, 0.075) if k % 2 == 0 else (0.075, 0.025, -0.025, -0.075)
    for j, x in enumerate(xs_):
        z = 0.055 + 0.022 * math.sin(j * 1.7 + k * 1.3) + rs_.uniform(-0.006, 0.006)
        SIP.append((x + rs_.uniform(-0.008, 0.008), y + rs_.uniform(-0.005, 0.005), z))
SIP.append((-0.085, -0.15, 0.05))
small = X_(gut_tube("small", SIP, [1] * len(SIP), 0.0105, si_m, orgE, count=420, res=12, n=6))
# yo'g'on ichak: ko'r ichak -> ko'tariluvchi -> ko'ndalang -> tushuvchi -> sigmasimon
COP = [(-0.09, -0.16, 0.05), (-0.11, -0.12, 0.045), (-0.115, -0.02, 0.04), (-0.11, 0.06, 0.05), (-0.08, 0.085, 0.075), (-0.02, 0.06, 0.095),
       (0.05, 0.065, 0.09), (0.1, 0.09, 0.06), (0.115, 0.03, 0.04), (0.115, -0.08, 0.04), (0.1, -0.16, 0.05), (0.04, -0.2, 0.06), (0.0, -0.22, 0.02)]
colon = X_(gut_tube("colon", COP, [1.3, 1.2, 1.1, 1.0, 1.0, 0.95, 0.95, 0.95, 0.9, 0.85, 0.8, 0.75, 0.7], 0.017, co_m, orgE, count=200, res=16))
# skelet: umurtqa, pastki qovurg'alar, chanoq (kontekst uchun)
skm = bone_mat("xr_bone")
X_(P.tube("spinecol", [(0, -0.28, -0.04), (0, -0.05, -0.05), (0, 0.2, -0.045), (0, 0.45, -0.035)], 0.014, skm, orgE))
for i in range(4):
    yb = 0.42 - i * 0.045; ax_ = 0.13 + 0.01 * i
    for sx in (1, -1):
        pts = []
        for k in range(9):
            th = 0.25 + (math.pi - 1.0 - 0.15 * i - 0.25) * k / 8
            pts.append((sx * ax_ * math.sin(th), yb - 0.09 * (th / math.pi) ** 1.5, 0.04 - 0.1 * math.cos(th)))
        X_(P.tube(f"rib{i}_{sx}", pts, 0.0045, skm, orgE))
for sx in (1, -1):
    X_(P.tube(f"ilium{sx}", [(sx * 0.03, -0.2, -0.04), (sx * 0.1, -0.14, -0.01), (sx * 0.14, -0.17, 0.04), (sx * 0.11, -0.25, 0.06), (sx * 0.05, -0.3, 0.07)],
              0.012, skm, orgE, taper=[1, 1.4, 1.2, 1, 0.8]))
# oshqozon ichidagi mayda qoldiqlar ("tozalash"): pilorusga va ichakka suriladi
deb_m = mat("xr_debris", (0.9, 0.75, 0.25), 0.5, emit=2.5, emit_col=(1.0, 0.75, 0.2))
gas_m = mat("xr_gas", (0.6, 0.9, 1.0), 0.2, emit=3.0, emit_col=(0.55, 0.9, 1.0))
XRT_ON = rng("stomach", "muscle", "wave", "clean")
stp = PATHS["stomach"]; dup = PATHS["duo"]
rp = random.Random(9); xr_debris = []
for k in range(26):
    gas = k % 3 == 0
    o = X_(sphere(f"xdeb{k}", 1.0, (0, 0, 0), gas_m if gas else deb_m, sub=2, parent=orgE))
    s_ = rp.uniform(0.0035, 0.007) * (1.3 if gas else 1.0); o.scale = (s_, s_ * rp.uniform(0.7, 1.0), s_ * rp.uniform(0.7, 1.0))
    u0 = rp.uniform(0.15, 0.85); spd = rp.uniform(0.0025, 0.0045); ang = rp.uniform(0, 6.28); rr = rp.uniform(0.0, 0.55)
    for f in range(S["stomach"][0] - 1, S["wave"][1] + 2, 2):
        t = f - S["stomach"][0]
        if f >= F_WAVE: t += (f - F_WAVE) * 3.0              # to'lqin itaradi
        u = u0 + spd * t
        pth = stp if u <= 1.0 else dup; uu = u if u <= 1.0 else min(1.0, (u - 1.0) * 1.5)
        c, r, tg = pth.at(uu)
        side = tg.cross(V(1, 0, 0)).normalized() if abs(tg.x) < 0.9 else tg.cross(V(0, 1, 0)).normalized(); up = tg.cross(side)
        o.location = c + (side * math.cos(ang + t * 0.05) + up * math.sin(ang + t * 0.05)) * r * rr * 0.7
        o.keyframe_insert("location", frame=f)
    xr_debris.append(o)
for o in xr_objs:
    if o in xr_debris: vis(o, XRT_ON, recursive=False)
    elif o is orgE: pass
    else: vis(o, XR, recursive=False)
vis(orgE, XR, recursive=False)

# --- peristaltika kalitlari ---
def wave(o, f0, f1, depth, width, bulge=0.25, p0=-0.1, p1=1.1):
    gk(o, f0 - 1, Phase=-1.0, Depth=0.0); gk(o, f0, Phase=p0, Depth=depth, Width=width, Bulge=bulge)
    gk(o, f1, Phase=p1, Depth=depth, Width=width, Bulge=bulge); gk(o, f1 + 1, Phase=-1.0, Depth=0.0)
for o in (stomach, duo, small, colon, esoph): gk(o, 1, Phase=-1.0, Depth=0.0, Width=0.05, Bulge=0.0)
ST0, ST1 = S["stomach"]; MU0, MU1 = S["muscle"]; WA0, WA1 = S["wave"]; CL0, CL1 = S["clean"]; XA0, XA1 = S["xray"]
wave(stomach, ST0 + 10, ST1 - 5, 0.35, 0.08)
wave(stomach, MU0 + 4, MU0 + 40, 0.45, 0.08); wave(small, MU0 + 30, MU1 + 2, 0.4, 0.02, p0=0.0, p1=0.35)
wave(stomach, WA0 - 2, WA0 + 12, 0.62, 0.09, bulge=0.3); wave(duo, WA0 + 8, WA0 + 16, 0.55, 0.15, bulge=0.3)
wave(small, WA0 + 12, WA1 + 1, 0.6, 0.02, bulge=0.35, p0=0.0, p1=0.6); wave(colon, WA0 + 6, WA1 + 1, 0.5, 0.05, bulge=0.3, p0=0.0, p1=0.8)
wave(small, CL0 + 2, CL1, 0.25, 0.03, bulge=0.15, p0=0.0, p1=1.05); wave(colon, CL0 + 10, CL1, 0.25, 0.06, bulge=0.15, p0=0.0, p1=1.05)
wave(stomach, CL0 - 2, CL0 + 20, 0.25, 0.1)
for o in (stomach, duo, small, colon, esoph):
    for fc in fcurves(o):
        for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
# materiallar: oshqozon yonadi (xray), mushaklar (muscle), qisqarish halqasi yorqin (wave), tozalash (clean, moviy-yashil)
for m in (st_m, si_m, co_m, es_m):
    val_key(m, "glow", 1, 0.5); val_key(m, "amp", 1, 3.0); val_key(m, "musc", 1, 0.0); val_key(m, "clean", 1, 0.0)
    val_key(m, "glow", XA0 + 4, 0.5); val_key(m, "glow", XA0 + 20, 1.2 if m is st_m else 0.7); val_key(m, "glow", ST1, 1.0 if m is st_m else 0.6)
    val_key(m, "musc", MU0 + 2, 0.0); val_key(m, "musc", MU0 + 22, 1.0); val_key(m, "musc", MU1, 1.0); val_key(m, "musc", MU1 + 1, 0.0)
    val_key(m, "amp", WA0 - 1, 3.0); val_key(m, "amp", WA0, 9.0); val_key(m, "amp", WA1, 9.0); val_key(m, "amp", WA1 + 1, 3.0)
    val_key(m, "clean", CL0 - 1, 0.0); val_key(m, "clean", CL0, 1.0); val_key(m, "amp", CL0, 14.0); val_key(m, "glow", CL0, 0.4)
    val_key(m, "glow", CL1, 0.9)
    interp(m.node_tree, "LINEAR")
for m in (xbody,):
    val_key(m, "glow", 1, 1.0); val_key(m, "glow", XA0, 3.0); val_key(m, "glow", XA0 + 8, 1.0)

# ======================================================================
# 5) TOVUSH HALQALARI: kengayuvchi shaffof sferalar (chetlari yonadi) — qorindan, oshqozon ichida
# ======================================================================
def shell_mat(name, col=(0.6, 0.9, 1.0), k=6.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    out = N["Material Output"]; N.remove(N["Principled BSDF"])
    fd = value_node(m, "fade", 0.0)
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.2
    fac = M_(N, L, "POWER", lw.outputs["Facing"], 3.0)
    em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*col, 1)
    L.new(M_(N, L, "MULTIPLY", M_(N, L, "MULTIPLY", fac, fd), k), em.inputs["Strength"])
    tr = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader")
    L.new(M_(N, L, "MULTIPLY", fac, fd), mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], out.inputs[0]); return m
def shells(name, center_fn, starts, dur, r0, r1, ranges, col=(0.6, 0.9, 1.0), k=6.0, squash=(1, 1, 1), parent=None):
    objs = []
    for i, f0 in enumerate(starts):
        m = shell_mat(f"{name}_m{i}", col, k)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1.0)
        o = bpy.context.object; o.name = f"{name}{i}"; o.data.materials.append(m)
        for p in o.data.polygons: p.use_smooth = True
        if parent: o.parent = parent
        for f in range(f0, f0 + dur + 1, 2):
            t = (f - f0) / dur; e = 1 - (1 - t) ** 2.2
            o.location = center_fn(f); o.keyframe_insert("location", frame=f)
            s_ = r0 + (r1 - r0) * e; o.scale = (s_ * squash[0], s_ * squash[1], s_ * squash[2]); o.keyframe_insert("scale", frame=f)
        val_key(m, "fade", f0 - 1, 0.0); val_key(m, "fade", f0, 1.0); val_key(m, "fade", f0 + int(dur * 0.4), 0.8); val_key(m, "fade", f0 + dur, 0.0)
        interp(m.node_tree, "LINEAR")
        vis(o, [(a, b) for a, b in ranges if b >= f0 and a <= f0 + dur])
        objs.append(o)
    return objs
RU0, RU1 = S["rumble"]
bpos = lambda f: wpos(bellyT, f)
_bp_cache = {}
def bpos_c(f):
    if f not in _bp_cache: _bp_cache[f] = wpos(bellyT, f)
    return _bp_cache[f]
shells("rshell", bpos_c, [40, 49, 58, F_GURGLE - 1, F_GURGLE + 3, F_GURGLE + 8], 16, 0.04, 0.36, [S["rumble"]], col=(0.4, 0.85, 1.0), k=9.0)
shells("lshell", bpos_c, [LO0 + 1, LO0 + 6, LO0 + 11, LO0 + 17, LO0 + 23], 22, 0.1, 5.0, [S["loud"]], col=(0.4, 0.85, 1.0), k=8.0)

# ======================================================================
# 6) ICHAK ICHI (tunnel): (0, 60, 0) da +Y bo'ylab, radius 1 m; kamera oqimga qarshi qaraydi (orqaga uchadi)
# ======================================================================
T0 = V(0.0, 60.0, 0.0)
tun_objs = []
def T_(o): tun_objs.append(o); return o
def tunnel_mat(name, L_len):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; b = N["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.25; b.inputs["Coat Weight"].default_value = 1.0; b.inputs["Coat Roughness"].default_value = 0.03
    b.inputs["Subsurface Weight"].default_value = 0.35; b.inputs["Subsurface Scale"].default_value = 0.05
    b.inputs["Subsurface Radius"].default_value = (1.0, 0.25, 0.15)
    ua = N.new("ShaderNodeAttribute"); ua.attribute_name = "u"; sq = N.new("ShaderNodeAttribute"); sq.attribute_name = "sq"
    tc = N.new("ShaderNodeTexCoord")
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.0; nz.inputs["Detail"].default_value = 6
    L.new(tc.outputs["Object"], nz.inputs["Vector"])
    # aylana burmalar (plicae): u * uzunlik / 0.4 m
    fold = M_(N, L, "POWER", M_(N, L, "ABSOLUTE", M_(N, L, "SINE", M_(N, L, "ADD", M_(N, L, "MULTIPLY", ua.outputs["Fac"], L_len / 0.45 * 3.1416),
                                                                                          M_(N, L, "MULTIPLY", nz.outputs["Fac"], 2.5)))), 0.6)
    vil = N.new("ShaderNodeTexNoise"); vil.inputs["Scale"].default_value = 90.0; vil.inputs["Detail"].default_value = 2
    L.new(tc.outputs["Object"], vil.inputs["Vector"])
    hgt = M_(N, L, "ADD", M_(N, L, "MULTIPLY", fold, 1.0), M_(N, L, "MULTIPLY", vil.outputs["Fac"], 0.25))
    bm_ = N.new("ShaderNodeBump"); bm_.inputs["Strength"].default_value = 0.7; bm_.inputs["Distance"].default_value = 0.05
    L.new(hgt, bm_.inputs["Height"]); L.new(bm_.outputs[0], b.inputs["Normal"])
    cr = N.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (0.42, 0.08, 0.1, 1); cr.color_ramp.elements[1].color = (0.95, 0.45, 0.42, 1)
    L.new(M_(N, L, "ADD", M_(N, L, "MULTIPLY", fold, 0.6), M_(N, L, "MULTIPLY", nz.outputs["Fac"], 0.4)), cr.inputs[0])
    L.new(cr.outputs[0], b.inputs["Base Color"])
    b.inputs["Emission Color"].default_value = (1.0, 0.2, 0.15, 1)
    amp = value_node(m, "amp", 0.0)
    L.new(M_(N, L, "ADD", 0.015, M_(N, L, "MULTIPLY", sq.outputs["Fac"], amp)), b.inputs["Emission Strength"])
    return m
TP = [tuple(T0 + V(0.3 * math.sin(i * 0.8), i * 2.5, 0.25 * math.sin(i * 0.55 + 1.0))) for i in range(13)]
TL = 30.0
tun_m = tunnel_mat("tunnel_m", TL)
tunnel = T_(gut_tube("tunnel", TP, [1] * 13, 1.0, tun_m, None, count=500, res=56, n=10))
tpath = PATHS["tunnel"]; TL = tpath.L
TU0, TU1 = S["tunnel"]; SQ0, SQ1 = S["squeeze"]
def cam_u(f):
    if f <= TU1: return 0.55 + (f - TU0) * 0.0009
    return 0.62 + (f - SQ0) * 0.0004
def ring_phase(f):     # siqish halqasi: "tunnel" da uzoqda, "squeeze" da kameraga yetib, o'tib ketadi
    if f < 452: return -1.0
    if f <= TU1: return 0.2 + (f - 452) * 0.004
    return cam_u(SQ0) - 0.09 + (f - SQ0) * 0.0062
gk(tunnel, 1, Phase=-1.0, Depth=0.0, Width=0.022, Bulge=0.08)
for f in range(TU0 - 1, SQ1 + 2):
    d_ = 0.8 if f >= SQ0 else 0.6
    gk(tunnel, f, Phase=ring_phase(f), Depth=d_, Width=0.022 if f >= SQ0 else 0.03, Bulge=0.08)
for fc in fcurves(tunnel):
    for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
val_key(tun_m, "amp", 1, 0.0); val_key(tun_m, "amp", 452, 0.4); val_key(tun_m, "amp", SQ0, 1.2); val_key(tun_m, "amp", SQ1, 1.2)
interp(tun_m.node_tree, "LINEAR")
def tfac(u, f):
    ph = ring_phase(f); w = 0.022 if f >= SQ0 else 0.03; dp = 0.8 if f >= SQ0 else 0.6
    if ph < -0.5: return 1.0
    d = (u - ph) / w; return 1 - dp * math.exp(-d * d) + 0.08 * math.exp(-(d - 1.5) ** 2)
def tframe(u):
    c, r, tg = tpath.at(u)
    side = tg.cross(V(0, 0, 1)).normalized(); up = side.cross(tg).normalized()
    return c, side, up, tg
# qoldiqlar (jigarrang-yashil bo'lakchalar) va gaz pufakchalari: oqim bo'ylab (+u), halqa yaqinida tezlashadi
deb_ms = [mat("tdeb0", (0.35, 0.25, 0.08), 0.4, coat=0.8, sss=0.2), mat("tdeb1", (0.5, 0.42, 0.12), 0.35, coat=0.8, sss=0.2),
          mat("tdeb2", (0.22, 0.28, 0.07), 0.4, coat=0.8)]
bub_m = mat("tbubble", (0.95, 0.97, 1.0), 0.02, trans=1.0, coat=1.0); bub_m.node_tree.nodes["Principled BSDF"].inputs["IOR"].default_value = 1.15
rt = random.Random(21)
TOBJ = []
for k in range(70):
    gas = k % 3 == 0
    if gas:
        o = T_(sphere(f"tgas{k}", 1.0, (0, 0, 0), bub_m, sub=3)); s_ = rt.uniform(0.06, 0.22); o.scale = (s_, s_ * rt.uniform(0.85, 1.0), s_)
    else:
        o = T_(sphere(f"tdeb{k}", 1.0, (0, 0, 0), rt.choice(deb_ms), sub=2)); s_ = rt.uniform(0.025, 0.09)
        o.scale = (s_ * rt.uniform(0.6, 1.4), s_ * rt.uniform(0.6, 1.4), s_ * rt.uniform(0.5, 1.0))
        dm = o.modifiers.new("d", "DISPLACE"); tx = bpy.data.textures.new(f"tdt{k}", "CLOUDS"); tx.noise_scale = 0.6; dm.texture = tx; dm.strength = 0.35
    o.rotation_euler = (rt.uniform(0, 6), rt.uniform(0, 6), rt.uniform(0, 6))
    TOBJ.append((o, rt.uniform(0.42, 0.75), rt.uniform(0.0012, 0.0026), rt.uniform(0, 6.283), rt.uniform(0.15, 0.7), gas))
for o, u0, spd, ang, rr, gas in TOBJ:
    u = u0
    for f in range(TU0 - 1, SQ1 + 2):
        ph = ring_phase(f)
        boost = 0.0
        if ph > -0.5 and u > ph - 0.01: boost = 0.012 * math.exp(-((u - ph - 0.03) / 0.03) ** 2)
        u += spd + boost
        if f >= SQ0 - 1 and u < ph + 0.005: u = ph + 0.005             # halqa hammasini oldinga suradi
        if f % 2 == 0 or f in (TU0, SQ0):
            c, side, up, tg = tframe(u)
            rmax = 0.82 * tfac(u, f) - (0.25 if gas else 0.1)
            r_ = min(rr, max(0.0, rmax))
            ang_ = ang + (0.7 if gas else 0.0) * math.sin(f * 0.05)
            o.location = c + (side * math.cos(ang_) + up * math.sin(ang_)) * r_; o.keyframe_insert("location", frame=f)
            o.rotation_euler.x += 0.03; o.keyframe_insert("rotation_euler", frame=f)
for o in tun_objs: vis(o, TUN, recursive=False)

# ======================================================================
# 7) BO'SH OSHQOZON ICHI: (0, 120, 0) da katta ho'l bo'shliq, burmalar (rugae), tubida suyuqlik, gaz pufagi, aks-sado sferalari
# ======================================================================
SC_ = V(0.0, 120.0, 0.0)
sto_objs = []
def S_(o): sto_objs.append(o); return o
def wall_mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; b = N["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.3; b.inputs["Coat Weight"].default_value = 1.0; b.inputs["Coat Roughness"].default_value = 0.04
    b.inputs["Subsurface Weight"].default_value = 0.3; b.inputs["Subsurface Scale"].default_value = 0.08
    b.inputs["Subsurface Radius"].default_value = (1.0, 0.25, 0.15)
    tc = N.new("ShaderNodeTexCoord"); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.6; nz.inputs["Detail"].default_value = 8
    L.new(tc.outputs["Object"], nz.inputs["Vector"])
    vor = N.new("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 18.0; L.new(tc.outputs["Object"], vor.inputs["Vector"])
    cr = N.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (0.38, 0.06, 0.07, 1); cr.color_ramp.elements[1].color = (0.92, 0.42, 0.38, 1)
    L.new(nz.outputs["Fac"], cr.inputs[0]); L.new(cr.outputs[0], b.inputs["Base Color"])
    bm_ = N.new("ShaderNodeBump"); bm_.inputs["Strength"].default_value = 0.35; bm_.inputs["Distance"].default_value = 0.03
    L.new(M_(N, L, "ADD", nz.outputs["Fac"], M_(N, L, "MULTIPLY", vor.outputs["Distance"], 0.4)), bm_.inputs["Height"]); L.new(bm_.outputs[0], b.inputs["Normal"])
    b.inputs["Emission Color"].default_value = (1.0, 0.25, 0.2, 1)
    gl = value_node(m, "glow", 0.03); L.new(gl, b.inputs["Emission Strength"])
    return m
sw_m = wall_mat("swall_m")
bpy.ops.mesh.primitive_uv_sphere_add(segments=128, ring_count=72, radius=1.0)
sw = S_(bpy.context.object); sw.name = "stomach_wall"; sw.location = SC_; sw.scale = (3.0, 4.2, 2.6)
for p in sw.data.polygons: p.use_smooth = True
sw.data.materials.append(sw_m)
tx = bpy.data.textures.new("rugae", "MARBLE"); tx.noise_scale = 0.9; tx.turbulence = 6.0; tx.marble_type = "SHARPER"; tx.noise_depth = 3
dm = sw.modifiers.new("rugae", "DISPLACE"); dm.texture = tx; dm.strength = 0.09; dm.mid_level = 0.5
tx2 = bpy.data.textures.new("rugae2", "CLOUDS"); tx2.noise_scale = 0.35
dm2 = sw.modifiers.new("bumps", "DISPLACE"); dm2.texture = tx2; dm2.strength = 0.05
LQ_Z = SC_.z - 1.75
lq_m = mat("liquid", (0.55, 0.5, 0.18), 0.03, trans=0.55, coat=1.0)
lq_m.node_tree.nodes["Principled BSDF"].inputs["IOR"].default_value = 1.33
bpy.ops.mesh.primitive_grid_add(x_subdivisions=160, y_subdivisions=200, size=1.0)
lq = S_(bpy.context.object); lq.name = "liquid"; lq.scale = (5.0, 7.0, 1.0); bpy.ops.object.transform_apply(scale=True)
lq.location = (SC_.x, SC_.y, LQ_Z); lq.data.materials.append(lq_m)
for p in lq.data.polygons: p.use_smooth = True
lqE = S_(empty("lq_tex", tuple(SC_)))
tx3 = bpy.data.textures.new("ripple", "CLOUDS"); tx3.noise_scale = 0.45
dm3 = lq.modifiers.new("ripple", "DISPLACE"); dm3.texture = tx3; dm3.strength = 0.05; dm3.texture_coords = "OBJECT"; dm3.texture_coords_object = lqE
key(lqE, S["empty"][0], loc=tuple(SC_)); key(lqE, S["echo"][1], loc=tuple(SC_ + V(0.9, 0.5, 0.6))); interp(lqE, "LINEAR")
# gaz pufagi suyuqlikdan chiqadi ("g'ulq"), keyin yorilib sachraydi
BB = SC_ + V(0.4, 0.6, 0.0); BB.z = LQ_Z
SL0, SL1 = S["slosh"]; F_POP = 606
bub2_m = mat("sbubble", (0.95, 0.95, 0.9), 0.02, trans=1.0, coat=1.0); bub2_m.node_tree.nodes["Principled BSDF"].inputs["IOR"].default_value = 1.2
big = S_(sphere("gasbig", 1.0, tuple(BB), bub2_m, sub=4))
for f, z, s_ in ((S["empty"][0], -0.5, 0.05), (SL0 + 2, -0.3, 0.15), (SL0 + 14, -0.05, 0.38), (F_POP - 3, 0.12, 0.5), (F_POP, 0.16, 0.56)):
    key(big, f, loc=tuple(BB + V(0, 0, z)), scale=(s_, s_, s_ * 0.92))
key(big, F_POP + 1, scale=0.001)
vis(big, [(S["empty"][0], F_POP)])
rb_ = random.Random(31)
spl_m = mat("splash", (0.6, 0.55, 0.22), 0.03, trans=0.5, coat=1.0)
for k in range(46):
    d_ = S_(sphere(f"drop{k}", rb_.uniform(0.015, 0.05), tuple(BB), spl_m, sub=2))
    ang = rb_.uniform(0, 6.283); vh = rb_.uniform(0.04, 0.12); vz = rb_.uniform(0.08, 0.2)
    for f in range(F_POP, S["echo"][1] + 2, 2):
        t = f - F_POP; z = 0.15 + vz * t - 0.006 * t * t
        if z < 0: z = 0.0
        d_.location = BB + V(math.cos(ang) * vh * t, math.sin(ang) * vh * t, z); d_.keyframe_insert("location", frame=f)
    vis(d_, [(F_POP, S["echo"][1])])
for k in range(22):                                   # mayda pufakchalar ko'tariladi
    sb = S_(sphere(f"sbub{k}", rb_.uniform(0.02, 0.06), (0, 0, 0), bub2_m, sub=2))
    x0 = BB + V(rb_.uniform(-0.8, 0.8), rb_.uniform(-0.8, 0.8), 0); f0 = rb_.randint(S["empty"][0], S["echo"][1] - 20)
    key(sb, S["empty"][0], loc=tuple(x0 + V(0, 0, -0.4))); key(sb, f0, loc=tuple(x0 + V(0, 0, -0.3))); key(sb, f0 + 20, loc=tuple(x0 + V(0, 0, 0.02)))
    key(sb, S["echo"][1], loc=tuple(x0 + V(0, 0, 0.02)))
echo_starts = [F_POP + 1, 624, 632, 640, 648, 656]
shells("eshell", lambda f: BB + V(0, 0, 0.2), echo_starts, 26, 0.2, 7.0, [S["slosh"], S["echo"]], col=(0.3, 0.8, 1.0), k=14.0)
# devor aks-sado: sfera devorga yetganda devor qizg'ish chaqnaydi
val_key(sw_m, "glow", 1, 0.03)
for f in echo_starts:
    val_key(sw_m, "glow", f + 12, 0.03); val_key(sw_m, "glow", f + 16, 0.25); val_key(sw_m, "glow", f + 22, 0.04)
interp(sw_m.node_tree, "LINEAR")
OWNVIS = {big.name} | {o.name for o in sto_objs if o.name.startswith("drop")}
for o in sto_objs:
    if o.name not in OWNVIS: vis(o, STO, recursive=False)
for o in lib_objs: vis(o, LIB)

# ======================================================================
# 8) KAMERALAR
# ======================================================================
def abs_cam(name, pts, tgt_pts, lens, fstop, clip=0.01, focus=None):
    t = empty(name + "_t"); path_keys(t, tgt_pts)
    c = shot_cam(name, (0, 0, 0), t, lens, fstop, focus=t, clip=clip); path_keys(c, pts)
    if focus is not None: c.data.dof.focus_object = None; c.data.dof.focus_distance = focus
    return c
def fr(n, k=0.5):
    a, b = S[n]; return int(a + (b - a) * k)
# 1 ILGAK: poldan keng ob'ektiv, tez push-in
H0, H1 = S["hook"]; FH = FACE["hook"]
c = abs_cam("hook", [(H0, V(-1.75, -0.2, 0.28)), (H0 + 12, V(-1.4, -0.22, 0.36)), (H1, V(-1.1, -0.26, 0.44))],
            [(H0, FH + V(0, 0, -0.25)), (H1, FH + V(0, 0, -0.12))], 16, 3.5)
# 2 qorin, yondan; "g'uldirab" da crash zoom
BR = BELLY["rumble"]
c = abs_cam("rumble", [(RU0, BR + V(-0.8, -0.16, 0.2)), (F_GURGLE - 2, BR + V(-0.62, -0.17, 0.16)), (F_GURGLE + 2, BR + V(-0.45, -0.17, 0.1)), (RU1, BR + V(-0.43, -0.17, 0.1))],
            [(RU0, BR + V(0, 0.02, 0.02)), (RU1, BR + V(0, 0.0, 0.0))], 28, 2.8)
lens_keys(c, [(RU0, 26), (F_GURGLE - 2, 30), (F_GURGLE + 2, 46), (RU1, 48)]); shake(c, F_GURGLE, RU1, 0.012, seed=2)
# 3 Kate o'giriladi
KA0_, KA1 = S["kate"]; KF = wpos(kfaceT, KA1)
c = abs_cam("kate", [(KA0_, KF + V(-0.7, -0.75, -0.02)), (KA1, KF + V(-0.55, -0.58, -0.02))], [(KA0_, KF + V(0.02, 0, 0)), (KA1, KF)], 45, 2.0)
shake(c, KA0_ + 5, KA1, 0.004, seed=3)
# 4 Megan yuzi
SH0_, SH1 = S["shame"]; FS_ = FACE["shame"]
c = abs_cam("shame", [(SH0_, FS_ + V(0.42, -0.55, -0.08)), (SH1, FS_ + V(0.32, -0.42, -0.1))], [(SH0_, FS_), (SH1, FS_ + V(0, 0, -0.02))], 55, 1.8)
# 5 qornini ushlaydi: aylanma
HU0, HU1 = S["hunger"]; HB = BELLY["hunger"]
c = abs_cam("hunger", [(HU0, HB + V(-0.95, -0.95, 0.2)), (fr("hunger"), HB + V(-0.25, -1.25, 0.15)), (HU1, HB + V(0.55, -1.05, 0.12))],
            [(HU0, HB + V(0, 0, 0.18)), (HU1, HB + V(0, 0, 0.15))], 30, 2.8)
# 6 rentgen: keng, aylanma push-in
XB = BELLY["xray"]
c = abs_cam("xray", [(XA0, XB + V(1.0, -1.7, 0.35)), (XA1, XB + V(0.35, -0.95, 0.15))], [(XA0, XB + V(0, 0.05, 0.12)), (XA1, XB + V(0, 0.05, 0.05))], 26, 5.6)
# 7 oshqozonga yaqin: yonlama siljish
SB = BELLY["stomach"]
c = abs_cam("stomach", [(ST0, SB + V(-0.12, -0.42, 0.12)), (ST1, SB + V(0.2, -0.38, 0.1))], [(ST0, SB + V(0.03, 0.08, 0.06)), (ST1, SB + V(0.02, 0.08, 0.04))], 32, 4.0)
# 8 mushaklar: oshqozondan ichaklarga pastga
MB = BELLY["muscle"]
c = abs_cam("muscle", [(MU0, MB + V(0.3, -0.42, 0.2)), (MU1, MB + V(-0.2, -0.45, -0.08))], [(MU0, MB + V(0.04, 0.08, 0.08)), (MU1, MB + V(0, 0.08, -0.08))], 30, 4.0)
# 9 tunnel: kamera oqimga qarshi qaraydi, sekin orqaga suriladi, qo'l kamerasi
def tc_(u, off=(0, 0)):
    c_, side, up, tg = tframe(u); return c_ + side * off[0] + up * off[1]
c = abs_cam("tunnel", [(f, tc_(cam_u(f), (0.12 * math.sin(f * 0.07), 0.15 + 0.06 * math.sin(f * 0.05)))) for f in range(TU0, TU1 + 1, 6)] + [(TU1, tc_(cam_u(TU1), (0, 0.15)))],
            [(f, tc_(cam_u(f) - 0.12, (0, -0.05))) for f in range(TU0, TU1 + 1, 6)] + [(TU1, tc_(cam_u(TU1) - 0.12, (0, -0.05)))], 18, 5.6)
shake(c, TU0, TU1, 0.012, seed=9, decay=False)
# 10 rentgen to'lqin: crash zoom
WB = BELLY["wave"]
c = abs_cam("wave", [(WA0, WB + V(0.55, -0.85, 0.25)), (WA0 + 4, WB + V(0.3, -0.52, 0.14)), (WA1, WB + V(0.22, -0.42, 0.1))],
            [(WA0, WB + V(0, 0.06, 0.05)), (WA1, WB + V(0.0, 0.07, 0.0))], 24, 4.0)
lens_keys(c, [(WA0, 22), (WA0 + 4, 32), (WA1, 36)]); shake(c, WA0 + 3, WA1, 0.006, seed=10)
# 11 siqilish: tunnel kameraga yopiladi
c = abs_cam("squeeze", [(f, tc_(cam_u(f), (0.0, 0.05))) for f in range(SQ0, SQ1 + 1, 3)] + [(SQ1, tc_(cam_u(SQ1), (0, 0.05)))],
            [(f, tc_(cam_u(f) - 0.1, (0, 0))) for f in range(SQ0, SQ1 + 1, 3)] + [(SQ1, tc_(cam_u(SQ1) - 0.1, (0, 0)))], 16, 8.0)
lens_keys(c, [(SQ0, 20), (F_SQZ, 16)]); shake(c, F_SQZ, SQ1, 0.05, seed=11)
# 12 bo'sh oshqozon: sekin kirib borish
EM0, EM1 = S["empty"]
c = abs_cam("empty", [(EM0, SC_ + V(-1.2, -3.4, 0.9)), (EM1, SC_ + V(-0.5, -2.5, 0.35))], [(EM0, BB + V(0, 0, 0.6)), (EM1, BB + V(0, 0, 0.3))], 16, 8.0)
# 13 g'ulq: past, yaqin
c = abs_cam("slosh", [(SL0, BB + V(-1.2, -1.5, 0.35)), (F_POP, BB + V(-0.85, -1.1, 0.25)), (SL1, BB + V(-0.95, -1.25, 0.3))], [(SL0, BB + V(0, 0, 0.15)), (SL1, BB + V(0, 0, 0.2))], 28, 4.0)
shake(c, F_POP, SL1, 0.03, seed=13)
# 14 aks-sado: tez orqaga chekinish, aylanish
EC0, EC1 = S["echo"]
c = abs_cam("echo", [(EC0, BB + V(-0.7, -1.4, 0.5)), (EC0 + 14, BB + V(-1.6, -2.8, 1.0)), (EC1, BB + V(-1.5, -3.6, 1.3))], [(EC0, BB + V(0, 0, 0.3)), (EC1, BB + V(0.3, 0.6, 0.2))], 14, 8.0)
# 15 baland eshitiladi: kutubxona keng plan, silkinish
LB = BELLY["loud"]
c = abs_cam("loud", [(LO0, V(-1.0, -1.8, 0.5)), (LO1, V(-0.75, -1.6, 0.58))], [(LO0, V(0.75, -0.1, 0.95)), (LO1, V(0.65, -0.1, 0.9))], 16, 4.0)
shake(c, LO0 + 1, LO1, 0.02, seed=15)
# 16 tozalash: rentgen, ichaklardan orqaga chekinish
CB = BELLY["clean"]
c = abs_cam("clean", [(CL0, CB + V(-0.18, -0.35, -0.02)), (CL1, CB + V(-0.55, -1.25, 0.25))], [(CL0, CB + V(0, 0.05, -0.03)), (CL1, CB + V(0, 0.05, 0.12))], 30, 5.6)
# 17 oxiri: past burchakdan sekin aylanma, kulayotgan Megan
EN0, EN1 = S["end"]; FE = FACE["end"]
c = abs_cam("end", [(EN0, V(-1.2, -0.12, 0.42)), (EN1, V(-1.0, -0.28, 0.52))], [(EN0, FE + V(0, 0, -0.25)), (EN1, FE + V(0.2, 0, -0.2))], 22, 3.2)
for n, cam in CAMS.items():
    for idb in (cam, cam.data, bpy.data.objects.get(f"{n}_t")):
        if idb is None: continue
        for fc in fcurves(idb):
            for k in fc.keyframe_points:
                if k.interpolation == "BEZIER": k.interpolation = "LINEAR"
for f, n in SHOTS:
    sc.timeline_markers.new(n, frame=f).camera = CAMS[n]
sc.camera = CAMS["hook"]

# ======================================================================
# 9) YORUG'LIK VA FON
# ======================================================================
w = bpy.data.worlds.new("world"); sc.world = w; w.use_nodes = True
N = w.node_tree.nodes; L = w.node_tree.links
out = N["World Output"]; N.remove(N["Background"])
env = N.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(PH + "kloofendal_48d_partly_cloudy_puresky.hdr")
mp = N.new("ShaderNodeMapping"); tco = N.new("ShaderNodeTexCoord"); mp.inputs["Rotation"].default_value = (0, 0, R(90))
L.new(tco.outputs["Generated"], mp.inputs[0]); L.new(mp.outputs[0], env.inputs[0])
bg_env = N.new("ShaderNodeBackground"); L.new(env.outputs[0], bg_env.inputs[0])
bg_col = N.new("ShaderNodeBackground")
a1 = N.new("ShaderNodeAddShader"); L.new(bg_env.outputs[0], a1.inputs[0]); L.new(bg_col.outputs[0], a1.inputs[1]); L.new(a1.outputs[0], out.inputs["Surface"])
WORLD = {"lib": (1.0, (0, 0, 0), 0.0), "xr": (0.0, (0.004, 0.01, 0.028), 1.0), "tun": (0.0, (0, 0, 0), 0.0), "sto": (0.0, (0.0, 0.0, 0.0), 0.0)}
def world_of(n): return "lib" if n in LIBN else "xr" if n in XRN else "tun" if n in TUNN else "sto"
for f, n in SHOTS:
    es, col, cs = WORLD[world_of(n)]
    bg_env.inputs[1].default_value = es; bg_env.inputs[1].keyframe_insert("default_value", frame=f)
    bg_col.inputs[0].default_value = (*col, 1); bg_col.inputs[0].keyframe_insert("default_value", frame=f)
    bg_col.inputs[1].default_value = cs; bg_col.inputs[1].keyframe_insert("default_value", frame=f)
interp(w.node_tree, "CONSTANT")
# kutubxona: chap derazalardan quyosh, derazalar oldida yumshoq yorug'lik, shiftdan to'ldirish, yuz uchun
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sc.collection.objects.link(sun)
sun.rotation_euler = V(0.75, 0.35, -0.6).normalized().to_track_quat("-Z", "Y").to_euler()
sun.data.angle = R(2.0); sun.data.color = (1.0, 0.9, 0.78)
for f, e in lights_for(LIB, 5.0): sun.data.energy = e; sun.data.keyframe_insert("energy", frame=f)
interp(sun.data, "CONSTANT")
for k, (a, b) in enumerate(WINS):
    area(f"win_soft{k}", (X0 + 0.2, (a + b) / 2, 1.9), 1.6, (0.88, 0.93, 1.0), lights_for(LIB, 90.0), target=empty(f"wsT{k}", (0.0, (a + b) / 2, 0.8)))
area("ceil_fill", (0.5, -0.5, 3.1), 3.0, (1.0, 0.92, 0.82), lights_for(LIB, 110.0), target=empty("cfT", (0.5, -0.5, 0)))
FT = empty("faceKeyT"); cl_ = FT.constraints.new("COPY_LOCATION"); cl_.target = faceT
area("face_fill", (0.9, -1.4, 1.5), 0.7, (1.0, 0.94, 0.88), lights_for(rng("shame", "hunger", "end", "rumble"), 22.0), target=FT)
KT = empty("kfaceKeyT"); cl_ = KT.constraints.new("COPY_LOCATION"); cl_.target = kfaceT
area("kate_fill", (1.0, -1.2, 1.6), 0.6, (1.0, 0.94, 0.88), lights_for([S["kate"]], 20.0), target=KT)
area("rim", (-0.6, 1.4, 1.9), 0.8, (0.85, 0.92, 1.0), lights_for(rng("shame", "kate", "hunger", "end"), 25.0), target=FT)
# rentgen
XT = empty("xrT", tuple(BELLY["xray"]))
area("X_key", tuple(BELLY["xray"] + V(-0.7, -1.5, 1.5)), 1.0, (0.8, 0.9, 1.0), lights_for(XR, 30.0), target=XT)
area("X_rim", tuple(BELLY["xray"] + V(0.9, 1.0, 1.2)), 1.0, (0.4, 0.6, 1.0), lights_for(XR, 30.0), target=XT)
area("X_fill", tuple(BELLY["xray"] + V(0.4, -1.0, -0.3)), 0.8, (1.0, 0.8, 0.7), lights_for(XR, 10.0), target=XT)
# tunnel: kamera bilan yuradigan "endoskop" chirog'i
for n in TUNN:
    point(f"endo_{n}", (0.08, -0.05, 0.05), 0.08, (1.0, 0.88, 0.8), lights_for([S[n]], 60.0), parent=CAMS[n])
    point(f"endo2_{n}", (0.0, 0.0, -1.2), 0.3, (1.0, 0.55, 0.5), lights_for([S[n]], 25.0), parent=CAMS[n])
# oshqozon ichi
point("sto_key", tuple(SC_ + V(-1.0, -2.0, 1.2)), 2.0, (1.0, 0.88, 0.78), lights_for(STO, 700.0))
point("sto_fill", tuple(SC_ + V(1.5, 1.8, 0.5)), 2.0, (1.0, 0.5, 0.45), lights_for(STO, 350.0))
point("sto_low", tuple(BB + V(-0.6, -0.8, 0.6)), 1.0, (1.0, 0.9, 0.8), lights_for(STO, 120.0))

# ======================================================================
# 10) RENDER
# ======================================================================
r = sc.render
r.engine = "CYCLES"; sc.cycles.device = "CPU"
sc.cycles.samples = int(os.environ.get("SAMPLES", 8)); sc.cycles.use_adaptive_sampling = True
sc.cycles.use_denoising = True; sc.cycles.max_bounces = 6; sc.cycles.transparent_max_bounces = 24; sc.cycles.transmission_bounces = 6
sc.cycles.glossy_bounces = 4; sc.cycles.volume_bounces = 0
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
