# Telefon videosi uchun umumiy yordamchilar va protsedural narsalar: material, quti, shar, telefon (almashinadigan ekranlar bilan),
# axlat qopi (qora plastik, tugunli), tort, raqamli soat.
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix, Euler
R = math.radians

def sc(): return bpy.context.scene

def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None); sc().collection.objects.link(o); o.location = loc; o.parent = parent; return o

def mat(name, col, rough=0.5, metal=0.0, emit=0.0, alpha=1.0, coat=0.0, emit_col=None, spec=0.5, sheen=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal; b.inputs["Alpha"].default_value = alpha
    b.inputs["Coat Weight"].default_value = coat; b.inputs["Specular IOR Level"].default_value = spec
    b.inputs["Sheen Weight"].default_value = sheen
    if emit:
        b.inputs["Emission Color"].default_value = (*(emit_col or col), 1); b.inputs["Emission Strength"].default_value = emit
    return m

def pbr(name, PH, folder, scale=1.0, tint=None, proj="BOX"):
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

def box(name, size, loc, m, rot=(0, 0, 0), parent=None, bevel=0.0, seg=3):
    bpy.ops.mesh.primitive_cube_add(location=(0, 0, 0)); o = bpy.context.object
    o.name = name; o.scale = [s / 2 for s in size]; bpy.ops.object.transform_apply(scale=True)
    o.location = loc; o.rotation_euler = [R(a) for a in rot]
    if m: o.data.materials.append(m)
    if bevel:
        bv = o.modifiers.new("bv", "BEVEL"); bv.width = bevel; bv.segments = seg; bv.limit_method = "ANGLE"
        for p in o.data.polygons: p.use_smooth = True
        o.modifiers.new("wn", "WEIGHTED_NORMAL")
    if parent: o.parent = parent
    return o

def cyl(name, r, depth, loc, m, rot=(0, 0, 0), parent=None, verts=32):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=(0, 0, 0))
    o = bpy.context.object; o.name = name
    if m: o.data.materials.append(m)
    o.location = loc; o.rotation_euler = [R(a) for a in rot]
    for p in o.data.polygons: p.use_smooth = True
    if parent: o.parent = parent
    return o

def plane(name, size, loc, m, rot=(0, 0, 0), parent=None):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0)); o = bpy.context.object
    o.name = name; o.scale = (size[0], size[1], 1); bpy.ops.object.transform_apply(scale=True)
    o.location = loc; o.rotation_euler = [R(a) for a in rot]
    if m: o.data.materials.append(m)
    if parent: o.parent = parent
    return o

def sphere(name, r, loc, m, scale=(1, 1, 1), sub=3, parent=None):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r, location=(0, 0, 0))
    o = bpy.context.object; o.name = name; o.scale = scale; o.location = loc
    if m: o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = True
    if parent: o.parent = parent
    return o

def rod(name, p0, p1, r, m, parent=None):
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0
    o = cyl(name, r, d.length, tuple((p0 + p1) / 2), m, parent=parent, verts=8)
    o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("Z", "Y")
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

# ---------------- axlat qopi ----------------
_bag_m = None
def trash_bag(name, loc, s, M, seed=1, rot_z=0.0, lying=False):
    """Qora plastik qop (0.45 m baland * s), ustida bog'langan tugun. lying=True: yonboshlab yotgan (karavotda)."""
    global _bag_m
    if _bag_m is None:
        _bag_m = bpy.data.materials.new("bag_plastic"); _bag_m.use_nodes = True
        N = _bag_m.node_tree.nodes; L = _bag_m.node_tree.links; b = N["Principled BSDF"]
        b.inputs["Base Color"].default_value = (0.012, 0.012, 0.014, 1); b.inputs["Roughness"].default_value = 0.38
        b.inputs["Coat Weight"].default_value = 0.3; b.inputs["Coat Roughness"].default_value = 0.2
        tc = N.new("ShaderNodeTexCoord"); ns = N.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 18
        L.new(tc.outputs["Object"], ns.inputs["Vector"])
        bm_ = N.new("ShaderNodeBump"); bm_.inputs["Strength"].default_value = 0.35
        L.new(ns.outputs["Fac"], bm_.inputs["Height"]); L.new(bm_.outputs[0], b.inputs["Normal"])
    rnd = random.Random(seed)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=32, radius=0.22, location=(0, 0, 0))
    o = bpy.context.object; o.name = name
    for v in o.data.vertices:
        z = v.co.z
        k = 1.0 + 0.12 * math.sin(v.co.x * 23 + seed) * math.cos(v.co.y * 19) + 0.06 * math.sin(z * 31)
        if z > 0.08: k *= max(0.12, 1.0 - ((z - 0.08) / 0.14) ** 0.8 * 0.88)   # tepasi bog'langan bo'yinga torayadi
        v.co.x *= k; v.co.y *= k * 0.92
        if z < -0.15: v.co.z = -0.15 - (z + 0.15) * 0.3              # tagi yassi
        v.co.z += 0.15
    t = bpy.data.textures.new(name + "_wr", "VORONOI"); t.noise_scale = 0.05
    sub = o.modifiers.new("s", "SUBSURF"); sub.levels = 0; sub.render_levels = 1
    d = o.modifiers.new("wr", "DISPLACE"); d.texture = t; d.strength = 0.03; d.show_viewport = False
    for p in o.data.polygons: p.use_smooth = True
    o.data.materials.append(_bag_m)
    knot = sphere(name + "_knot", 0.032, (0, 0, 0.375), _bag_m, scale=(1.2, 1, 0.8), sub=2, parent=o)
    for i, a in enumerate((50, -55)):                                  # bog'langan uchlari (kichik, tugunga yopishgan)
        e = sphere(name + f"_ear{i}", 0.03, (0.022 * (1 if i else -1), 0, 0.392), _bag_m, scale=(0.55, 0.22, 0.8), sub=2, parent=o)
        e.rotation_euler = (0, R(a), 0)
    o.scale = (s, s, s); o.location = loc; o.rotation_euler = (R(90) if lying else 0, 0, R(rot_z))
    return o

def cake(loc, M):
    c = cyl("cake", 0.11, 0.09, (loc[0], loc[1], loc[2] + 0.045), M("cake", (0.95, 0.75, 0.82), 0.4))
    cyl("cake_top", 0.112, 0.015, (loc[0], loc[1], loc[2] + 0.095), M("icing", (1, 0.97, 0.95), 0.3))
    for i in range(3):
        a = R(i * 120)
        cyl("candle", 0.006, 0.05, (loc[0] + 0.05 * math.cos(a), loc[1] + 0.05 * math.sin(a), loc[2] + 0.125), M("cand", (0.3, 0.6, 1.0), 0.4))
        sphere("flame", 0.008, (loc[0] + 0.05 * math.cos(a), loc[1] + 0.05 * math.sin(a), loc[2] + 0.158), M("flame", (1, 0.6, 0.15), emit=12.0), scale=(1, 1, 1.6), sub=1)
    return c

# ---------------- telefon ----------------
PW, PHH, PD = 0.072, 0.152, 0.008          # kenglik, balandlik, qalinlik (m)
def screen_mat(name, img_path, strength=2.2, scroll=False):
    m = bpy.data.materials.new(name); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links; N.remove(N["Principled BSDF"])
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.name = "map"
    L.new(tc.outputs["UV"], mp.inputs[0])
    t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(img_path); t.extension = "CLIP" if not scroll else "REPEAT"
    t.interpolation = "Cubic"
    L.new(mp.outputs[0], t.inputs[0])
    em = N.new("ShaderNodeEmission"); em.name = "em"; L.new(t.outputs[0], em.inputs["Color"]); em.inputs["Strength"].default_value = strength
    # oyna yaltirashi: emissiya + glossy (Fresnel)
    gl = N.new("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = 0.05
    fr = N.new("ShaderNodeFresnel"); fr.inputs["IOR"].default_value = 1.5
    ad = N.new("ShaderNodeMixShader"); L.new(fr.outputs[0], ad.inputs[0]); L.new(em.outputs[0], ad.inputs[1]); L.new(gl.outputs[0], ad.inputs[2])
    L.new(ad.outputs[0], N["Material Output"].inputs["Surface"])
    return m

def build_phone(name, screens):
    """screens: {kalit: (rasm, scroll, ratio)} -> (root, {kalit: ekran ob'ekti}). Telefon mahalliy: +Z ekran tomoni, +Y tepa.
    ratio = rasm balandligi / ekran balandligi (scroll uchun UV y masshtabi)."""
    root = empty(name)
    body_m = mat(name + "_body", (0.02, 0.02, 0.025), 0.3, metal=0.6, coat=0.5)
    frame_m = mat(name + "_frame", (0.55, 0.56, 0.6), 0.25, metal=1.0)
    case = box(name + "_case", (PW, PHH, PD), (0, 0, 0), body_m, parent=root, bevel=0.006, seg=4)
    box(name + "_rim", (PW + 0.0012, PHH + 0.0012, PD * 0.55), (0, 0, 0), frame_m, parent=root, bevel=0.0062, seg=4)
    cam_m = mat(name + "_lens", (0.01, 0.01, 0.012), 0.05, spec=1.0)
    box(name + "_cambump", (0.026, 0.026, 0.002), (-0.018, 0.055, -PD / 2 - 0.001), body_m, parent=root, bevel=0.004)
    for dx, dy in ((-0.024, 0.061), (-0.012, 0.061), (-0.018, 0.049)):
        cyl(name + "_lensc", 0.0042, 0.0016, (dx, dy, -PD / 2 - 0.0025), cam_m, parent=root, verts=24)
    out = {}
    for i, (k, (img, scroll, ratio)) in enumerate(screens.items()):
        m = screen_mat(f"{name}_scr_{k}", img, scroll=scroll)
        p = plane(f"{name}_scr_{k}", (PW - 0.004, PHH - 0.005), (0, 0, PD / 2 + 0.0004 + i * 0.00002), m, parent=root)
        if scroll:
            # UV y: ekran rasmning 1/ratio qismini ko'rsatadi; "map" Location.y bilan aylantiriladi
            mp = m.node_tree.nodes["map"]; mp.inputs["Scale"].default_value = (1, 1 / ratio, 1)
        out[k] = p
    blk = mat(name + "_off", (0.0, 0.0, 0.0), 0.05, spec=1.0)
    p = plane(f"{name}_scr_off", (PW - 0.004, PHH - 0.005), (0, 0, PD / 2 + 0.0003), blk, parent=root)
    out["off"] = p
    # oldingi kamera teshigi ("dinamik orol")
    box(name + "_island", (0.018, 0.005, 0.0004), (0, PHH / 2 - 0.012, PD / 2 + 0.0008), mat(name + "_isl", (0, 0, 0), 0.2), parent=root, bevel=0.0024)
    return root, out

def digital_clock(name, loc, rot_z, M, text="03:00"):
    root = empty(name, loc); root.rotation_euler.z = R(rot_z)
    box(name + "_body", (0.2, 0.08, 0.09), (0, 0, 0.045), M(name + "_b", (0.02, 0.02, 0.022), 0.35), parent=root, bevel=0.01)
    box(name + "_face", (0.17, 0.004, 0.06), (0, -0.04, 0.047), M(name + "_f", (0.0, 0.0, 0.0), 0.05, spec=1.0), parent=root)
    bpy.ops.object.text_add(location=(0, 0, 0)); t = bpy.context.object; t.name = name + "_txt"
    t.data.body = text; t.data.align_x = "CENTER"; t.data.align_y = "CENTER"; t.data.size = 0.05; t.data.extrude = 0.0005
    f = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
    if os.path.exists(f): t.data.font = bpy.data.fonts.load(f)
    t.data.materials.append(M(name + "_led", (1.0, 0.08, 0.04), 0.3, emit=2.2))
    t.parent = root; t.location = (0, -0.0425, 0.047); t.rotation_euler = (R(90), 0, 0)
    return root
