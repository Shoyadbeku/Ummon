"""Asalari chaqishi — Zack D. Films uslubidagi video sahnalari (16 kadr, global kadr raqamlari = ovoz vaqti, 24 fps).

Dunyolar: MAKRO (10x masshtab: teri, ari, nayza apparati, barmoqlar, karta), BOG' (Megan), YER (o'lgan ari),
KESIM (teri qatlamlari + ulkan nayza + zahar), TOMIR (qon tomiri ichi).
Har bir kadr alohida jarayonda quriladi (render_shot.py), shuning uchun dunyolar bir-biriga xalaqit bermaydi.
"""
import math
import os
import random

import bpy
import bmesh
from mathutils import Euler, Matrix, Vector

import common as C
import mixchar as M

A = os.environ.get("ZACK_ASSETS", "/tmp/claude-0/assets")
HDRI = f"{A}/ph/kloofendal_48d_partly_cloudy_puresky.hdr"


def BK(n):
    return f"{A}/bk/{n}"


def MX(*p):
    return os.path.join(A, "mixamo", *p)


SHOTS = {
    1: (1, 36), 2: (37, 86), 3: (87, 122), 4: (123, 160), 5: (161, 198), 6: (199, 259), 7: (260, 303),
    8: (304, 371), 9: (372, 433), 10: (434, 493), 11: (494, 545), 12: (546, 594), 13: (595, 645),
    14: (646, 683), 15: (684, 725), 16: (726, 787),
}
STING_F = 18          # 1-kadr: nayza teriga kiradigan kadr
TEAR_F = 244          # 6-kadr: qorin uzilib chiqadigan kadr ("uzilib")
P = Vector((0.0, 0.0, 0.0))   # makro dunyoda chaqish nuqtasi (teri ustida)
SKIN_R = 0.45         # bilak radiusi (10x: 4.5 sm)
SQUEEZE_F = 664       # 14-kadr: barmoqlar xaltachani siqadi
CARD_HIT = 752        # 16-kadr: karta nayzaga tegadi


def sstep(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def obj_from_bm(name, bm, mat=None):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = C.link(bpy.data.objects.new(name, me))
    if mat:
        o.data.materials.append(mat)
    return o


def key_vis(o, frame, visible):
    o.hide_render = not visible
    o.keyframe_insert("hide_render", frame=frame)
    o.hide_viewport = not visible
    o.keyframe_insert("hide_viewport", frame=frame)


def mat_val(mat, name, default):
    """Materialga kalitlanadigan Value tuguni."""
    v = mat.node_tree.nodes.new("ShaderNodeValue")
    v.name = name
    v.outputs[0].default_value = default
    return v


def key_node(node, keys):
    for f, val in keys:
        node.outputs[0].default_value = val
        node.outputs[0].keyframe_insert("default_value", frame=f)


def math_node(nt, op, a=None, b=None, clamp=False):
    n = nt.nodes.new("ShaderNodeMath")
    n.operation = op
    n.use_clamp = clamp
    for i, x in enumerate((a, b)):
        if x is None:
            continue
        if isinstance(x, (int, float)):
            n.inputs[i].default_value = x
        else:
            nt.links.new(x, n.inputs[i])
    return n.outputs[0]


# =====================================================================  MATERIALLAR
def skin_mat(name="Skin", center=P, red_keys=None, scale=1.0):
    """Bilak terisi (makro): rang dog'lari, ko'pburchak ajinlar (Voronoi chegarasi), g'ovaklar, yog'li yaltiroq.
    center atrofida qizarish/shish: 'Red' qiymati (0..1) kalitlanadi."""
    m = C.principled(name, (0.55, 0.33, 0.23), rough=0.5, sss=0.18, sss_radius=(1.0, 0.45, 0.28),
                     sss_scale=0.012 * scale, coat=0.05)
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    p.inputs["Coat Roughness"].default_value = 0.35
    p.inputs["Specular IOR Level"].default_value = 0.32
    tc = nt.nodes.new("ShaderNodeTexCoord")
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    co = tc.outputs["Object"]
    # rang
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 9 / scale
    nz.inputs["Detail"].default_value = 6
    nt.links.new(co, nz.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.46, 0.26, 0.17, 1)
    ramp.color_ramp.elements[1].color = (0.6, 0.37, 0.26, 1)
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    # sepkil
    fr = nt.nodes.new("ShaderNodeTexVoronoi")
    fr.inputs["Scale"].default_value = 14 / scale
    nt.links.new(co, fr.inputs["Vector"])
    frm = math_node(nt, "LESS_THAN", fr.outputs["Distance"], 0.06)
    mix_fr = nt.nodes.new("ShaderNodeMix")
    mix_fr.data_type = "RGBA"
    nt.links.new(math_node(nt, "MULTIPLY", frm, 0.35), mix_fr.inputs["Factor"])
    nt.links.new(ramp.outputs["Color"], mix_fr.inputs["A"])
    mix_fr.inputs["B"].default_value = (0.5, 0.3, 0.2, 1)
    base = mix_fr.outputs["Result"]
    # qizarish
    red = mat_val(m, "Red", 0.0)
    dist = nt.nodes.new("ShaderNodeVectorMath")
    dist.operation = "DISTANCE"
    nt.links.new(geo.outputs["Position"], dist.inputs[0])
    dist.inputs[1].default_value = center
    rad = math_node(nt, "MULTIPLY", red.outputs[0], 0.11 * scale)
    fall = math_node(nt, "DIVIDE", dist.outputs["Value"], math_node(nt, "ADD", rad, 0.0001))
    gauss = math_node(nt, "SUBTRACT", 1.0, math_node(nt, "POWER", fall, 2.0))
    gauss = math_node(nt, "MAXIMUM", gauss, 0.0)
    redf = math_node(nt, "MULTIPLY", gauss, math_node(nt, "MINIMUM", math_node(nt, "MULTIPLY", red.outputs[0], 1.0), 0.6))
    mix_r = nt.nodes.new("ShaderNodeMix")
    mix_r.data_type = "RGBA"
    nt.links.new(redf, mix_r.inputs["Factor"])
    nt.links.new(base, mix_r.inputs["A"])
    mix_r.inputs["B"].default_value = (0.66, 0.2, 0.17, 1)
    nt.links.new(mix_r.outputs["Result"], p.inputs["Base Color"])
    # bo'rtiq: ajinlar + g'ovaklar + mayda shovqin + shish
    vo = nt.nodes.new("ShaderNodeTexVoronoi")
    vo.feature = "DISTANCE_TO_EDGE"
    vo.inputs["Scale"].default_value = 48 / scale
    wv = nt.nodes.new("ShaderNodeTexNoise")
    wv.inputs["Scale"].default_value = 6 / scale
    wv.inputs["Detail"].default_value = 3
    mixv = nt.nodes.new("ShaderNodeMix")
    mixv.data_type = "VECTOR"
    mixv.inputs["Factor"].default_value = 0.08
    nt.links.new(co, mixv.inputs["A"])
    nt.links.new(wv.outputs["Color"], mixv.inputs["B"])
    nt.links.new(mixv.outputs["Result"], vo.inputs["Vector"])
    crease = math_node(nt, "MINIMUM", math_node(nt, "MULTIPLY", vo.outputs["Distance"], 30.0), 1.0)
    po = nt.nodes.new("ShaderNodeTexVoronoi")
    po.inputs["Scale"].default_value = 140 / scale
    nt.links.new(co, po.inputs["Vector"])
    pore = math_node(nt, "MINIMUM", math_node(nt, "MULTIPLY", po.outputs["Distance"], 4.0), 1.0)
    fine = nt.nodes.new("ShaderNodeTexNoise")
    fine.inputs["Scale"].default_value = 300 / scale
    nt.links.new(co, fine.inputs["Vector"])
    h = math_node(nt, "ADD", math_node(nt, "MULTIPLY", crease, 0.6), math_node(nt, "MULTIPLY", pore, 0.3))
    h = math_node(nt, "ADD", h, math_node(nt, "MULTIPLY", fine.outputs["Fac"], 0.15))
    h = math_node(nt, "ADD", h, math_node(nt, "MULTIPLY", redf, 1.5))
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.45
    bump.inputs["Distance"].default_value = 0.006 * scale
    nt.links.new(h, bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], p.inputs["Normal"])
    nt.links.new(bump.outputs["Normal"], p.inputs["Coat Normal"])
    if red_keys:
        key_node(red, red_keys)
    return m


def chitin_mat(name, color, rough=0.25):
    m = C.principled(name, color, rough=rough, coat=0.6, sss=0.15, sss_radius=(1, 0.6, 0.3), sss_scale=0.003)
    C.add_noise_color(m, color, tuple(c * 0.6 for c in color), scale=300, bump=0.15)
    return m


def sac_mat(name="VenomSac", scale=1.0):
    """Zahar xaltachasi: sutdek oq-sariq, yarim shaffof, ho'l yaltiroq, ingichka tomirlar."""
    m = C.principled(name, (0.85, 0.74, 0.5), rough=0.12, sss=0.9, sss_radius=(1.0, 0.85, 0.5),
                     sss_scale=0.006 * scale, coat=1.0, transmission=0.35, ior=1.35)
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    p.inputs["Coat Roughness"].default_value = 0.02
    tc = nt.nodes.new("ShaderNodeTexCoord")
    w = nt.nodes.new("ShaderNodeTexVoronoi")
    w.feature = "DISTANCE_TO_EDGE"
    w.inputs["Scale"].default_value = 160 / scale
    nt.links.new(tc.outputs["Object"], w.inputs["Vector"])
    lines = math_node(nt, "LESS_THAN", w.outputs["Distance"], 0.035)
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    nt.links.new(math_node(nt, "MULTIPLY", lines, 0.45), mx.inputs["Factor"])
    mx.inputs["A"].default_value = (0.86, 0.76, 0.52, 1)
    mx.inputs["B"].default_value = (0.75, 0.55, 0.35, 1)
    nt.links.new(mx.outputs["Result"], p.inputs["Base Color"])
    b = nt.nodes.new("ShaderNodeBump")
    b.inputs["Strength"].default_value = 0.25
    nt.links.new(lines, b.inputs["Height"])
    nt.links.new(b.outputs["Normal"], p.inputs["Normal"])
    return m


def tissue_mat(name="Tissue"):
    m = C.principled(name, (0.8, 0.62, 0.5), rough=0.1, sss=0.6, sss_radius=(1, 0.6, 0.5), sss_scale=0.003, coat=1.0,
                     transmission=0.4, ior=1.33)
    m.node_tree.nodes["Principled BSDF"].inputs["Coat Roughness"].default_value = 0.02
    return m


def rbc_obj(r):
    """Ikki tomoni botiq disk (qizil qon tanachasi)."""
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1)
    o = bpy.context.object
    for v in o.data.vertices:
        q = v.co.x ** 2 + v.co.y ** 2
        v.co.z *= 0.18 + 0.32 * min(1.0, q * 1.6) ** 1.5
    o.scale = (r, r, r)
    return o


def venom_mat(name="Venom", strength=6.0, color=(0.75, 1.0, 0.18)):
    m = C.principled(name, color, rough=0.1, emission=color, emit_strength=strength, coat=1.0)
    return m


# =====================================================================  MAKRO DUNYO
def macro_world(sun=True, red_keys=None, hairs=True, exposure=-0.35, warm=True):
    """10x masshtabdagi bilak (X o'qi bo'ylab silindr, ustki chizig'i z=0, y=0)."""
    C.world_hdri(HDRI, 0.9, rot=1.2)
    bpy.ops.mesh.primitive_cylinder_add(vertices=384, radius=SKIN_R, depth=6, location=(0, 0, 0))
    arm = bpy.context.object
    arm.name = "Forearm"
    arm.rotation_euler = (0, math.pi / 2, 0)
    arm.location = (0, 0, -SKIN_R)
    C.smooth(arm)
    C.assign(arm, skin_mat(red_keys=red_keys))
    if hairs:
        add_hairs(arm)
    # quyosh + yumshoq yoritgich
    if sun:
        s = bpy.data.lights.new("Sun", "SUN")
        s.energy = 2.6
        s.angle = math.radians(2.5)
        s.color = (1.0, 0.95, 0.86) if warm else (0.85, 0.9, 1.0)
        so = C.link(bpy.data.objects.new("Sun", s))
        so.rotation_euler = (math.radians(40), math.radians(-25), math.radians(30))
    fill = C.area_light("Fill", (-0.6, -0.8, 0.5), (0, 0, 0), 0.8, 40, color=(0.85, 0.9, 1.0))
    C.look_at(fill, (0, 0, 0))
    fill.visible_camera = False
    rim = C.area_light("Rim", (0.7, 0.6, 0.25), (0, 0, 0), 0.5, 30, color=(1, 0.9, 0.75))
    C.look_at(rim, (0, 0, 0.02))
    rim.visible_camera = False
    front = C.area_light("Front", (-0.5, -0.35, 0.3), (0, 0, 0), 0.3, 6, color=(1, 0.93, 0.85))
    C.look_at(front, (0, 0, 0.01))
    front.visible_camera = False
    bpy.context.scene.view_settings.exposure = exposure
    return arm


def add_hairs(arm, count=3500, seed=2):
    """Mayin bilak tuklari (zarracha hair): faqat ustki yarmida (vertex group)."""
    vg = arm.vertex_groups.new(name="top")
    mw = arm.matrix_world
    bpy.context.view_layer.update()
    for v in arm.data.vertices:
        w = mw @ v.co
        dens = sstep(-0.22, -0.05, w.z) * (0.15 + 0.85 * sstep(0.05, 0.16, math.hypot(w.x - P.x, w.y - P.y)))
        if dens > 0:
            vg.add([v.index], dens, "REPLACE")
    ps = arm.modifiers.new("Hair", "PARTICLE_SYSTEM").particle_system
    st = ps.settings
    st.type = "HAIR"
    st.count = count
    st.hair_length = 0.06
    st.use_advanced_hair = True
    st.emit_from = "FACE"
    st.use_emit_random = True
    st.normal_factor = 0.12
    st.object_align_factor = (0.0, 0.0, 1.0)   # mahalliy Z = bilak bo'ylab (dunyoda +X)
    st.factor_random = 0.25
    st.brownian_factor = 0.0
    st.root_radius = 1.0
    st.tip_radius = 0.15
    st.radius_scale = 0.00045
    st.use_close_tip = True
    st.display_step = 3
    st.render_step = 4
    st.child_type = "NONE"
    ps.seed = seed
    ps.vertex_group_density = "top"
    hm = C.principled("Hair", (0.16, 0.1, 0.06), rough=0.35, sss=0.0)
    hm.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 0.2
    arm.data.materials.append(hm)
    st.material = len(arm.data.materials)
    st.material_slot = hm.name
    return ps


# ---------------------------------------------------------------- ari
class Bee:
    """BlenderKit 'Honey bee' (11415f25), 10x. Bosh +X tomonda, oyoqlar z=0 da (rig lokal)."""

    CURL_BONES = ["body-back", "body-back.001", "body-back.002", "body-back.003", "body-back.004", "body-back.005"]

    def __init__(self, name="Bee"):
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=BK("11415f25_d.glb"))
        new = [o for o in bpy.data.objects if o not in before]
        for o in list(new):
            if o.name.startswith("Icosphere"):
                new.remove(o)
                bpy.data.objects.remove(o, do_unlink=True)
        self.objs = new
        self.arm = next(o for o in new if o.type == "ARMATURE")
        top = next(o for o in new if o.parent is None)
        for o in new:
            if o.type == "MESH" and o.name.startswith("Stachel"):
                o.hide_render = True
                o.hide_viewport = True
            if o.type == "MESH":
                for s in o.material_slots:     # ko'z/tuk materiallari juda yorqin bo'lmasin
                    pass
        self.rig = C.link(bpy.data.objects.new(name, None))
        self.rig.rotation_mode = "XYZ"
        top.parent = self.rig
        top.location = top.location * 10
        top.scale = top.scale * 10
        top.rotation_mode = "XYZ"
        r = top.rotation_euler.copy()
        top.rotation_euler = r
        top.matrix_basis = Matrix.Rotation(math.pi / 2, 4, "Z") @ top.matrix_basis
        for pb in self.arm.pose.bones:
            pb.rotation_mode = "XYZ"
        bpy.context.view_layer.update()
        zs = [(o.matrix_world @ Vector(c)).z for o in new if o.type == "MESH" and not o.hide_render for c in o.bound_box]
        top.location.z -= min(zs)
        bpy.context.view_layer.update()
        self.top = top

    # --- poza
    def curl(self, c, frame=None):
        for n in self.CURL_BONES:
            pb = self.arm.pose.bones[n]
            pb.rotation_euler[0] = -c
            if frame is not None:
                pb.keyframe_insert("rotation_euler", index=0, frame=frame)

    def tip(self):
        bpy.context.view_layer.update()
        return self.arm.matrix_world @ self.arm.pose.bones["Stachel"].head

    def wings(self, a, b, amp=1.0, seed=1):
        """Qanot qoqish: har kadrda yuqori/past (motion blur disk beradi)."""
        rng = random.Random(seed)
        for n, s in (("Flügel.L.001", 1), ("Flügel.R.001", 1), ("Flügel.L.002", 1), ("Flügel.R.002", 1)):
            pb = self.arm.pose.bones[n]
            for f in range(a, b + 1):
                up = (f % 2 == 0)
                pb.rotation_euler[0] = (0.9 if up else -0.7) * amp * s + rng.uniform(-0.1, 0.1)
                pb.keyframe_insert("rotation_euler", index=0, frame=f)
            fc = self._fc(f'pose.bones["{n}"].rotation_euler', 0)
            for k in fc.keyframe_points:
                k.interpolation = "LINEAR"

    def wings_rest(self, frame):
        for n in ("Flügel.L.001", "Flügel.R.001", "Flügel.L.002", "Flügel.R.002"):
            pb = self.arm.pose.bones[n]
            pb.rotation_euler[0] = 0
            pb.keyframe_insert("rotation_euler", index=0, frame=frame)

    def twitch(self, a, b, amt=0.15, every=3, seed=4, prefixes=("leg", "Leg", "Fühler")):
        rng = random.Random(seed)
        bones = [pb for pb in self.arm.pose.bones if pb.name.startswith(prefixes) and pb.name[-3:] in ("001", "002", "003")]
        for pb in bones:
            for f in range(a, b + 1, every):
                for i in (0, 2):
                    pb.rotation_euler[i] = rng.uniform(-amt, amt)
                    pb.keyframe_insert("rotation_euler", index=i, frame=f)

    def legs_curl(self, frame, amt):
        for pb in self.arm.pose.bones:
            if pb.name.lower().startswith("leg") and pb.name[-3:] in ("002", "003", "004"):
                pb.rotation_euler[0] = amt
                pb.keyframe_insert("rotation_euler", index=0, frame=frame)

    def _fc(self, path, idx):
        from mixchar import _fcurves
        for fc in _fcurves(self.arm.animation_data.action):
            if fc.data_path == path and fc.array_index == idx:
                return fc

    def key_rig(self, f, loc=None, rot=None):
        if loc is not None:
            self.rig.location = loc
            self.rig.keyframe_insert("location", frame=f)
        if rot is not None:
            self.rig.rotation_euler = rot
            self.rig.keyframe_insert("rotation_euler", frame=f)


def sting_pose(bee, target_z=0.004):
    """Qorinni egib, nayza uchi z ≈ target_z bo'ladigan egilish miqdorini topadi; rig'ni uchi P ga tushadigan qilib siljitadi."""
    best = 0.0
    for i in range(0, 80):
        c = i * 0.01
        bee.curl(c)
        if bee.tip().z <= target_z:
            best = c
            break
        best = c
    bee.curl(best)
    t = bee.tip()
    bee.rig.location += Vector((P.x - t.x, P.y - t.y, 0))
    bpy.context.view_layer.update()
    return best, bee.tip()


# ---------------------------------------------------------------- nayza apparati
def lancet_mesh(name, L, r0, n_barbs=9, barb=0.55, mat=None):
    """Arra tishli nayza: konus, uchi -Z da, asos (0,0,0). Ikki yonida (±X) orqaga qaragan ilmoqlar."""
    bm = bmesh.new()
    seg = 16
    rings = 40
    for j in range(rings + 1):
        t = j / rings
        z = -L * t
        r = r0 * (1 - t) ** 0.85 + r0 * 0.02
        for i in range(seg):
            a = 2 * math.pi * i / seg
            bm.verts.new((r * math.cos(a), r * math.sin(a) * 0.8, z))
    bm.verts.ensure_lookup_table()
    for j in range(rings):
        for i in range(seg):
            a = j * seg + i
            b = j * seg + (i + 1) % seg
            bm.faces.new((bm.verts[a], bm.verts[b], bm.verts[b + seg], bm.verts[a + seg]))
    last = [bm.verts[rings * seg + i] for i in range(seg)]
    tipv = bm.verts.new((0, 0, -L * 1.01))
    for i in range(seg):
        bm.faces.new((last[i], last[(i + 1) % seg], tipv))
    # ilmoqlar (barb): tishning uchi tepaga-tashqariga qaraydi
    for side in (1, -1):
        for k in range(n_barbs):
            t = 0.25 + 0.68 * k / max(1, n_barbs - 1)
            z = -L * t
            r = r0 * (1 - t) ** 0.85 + r0 * 0.02
            h = L * 0.06 * (1.15 - t * 0.5)
            w = r * 0.8
            o = r * 0.85
            v0 = bm.verts.new((side * o, -w * 0.5, z))
            v1 = bm.verts.new((side * o, w * 0.5, z))
            v2 = bm.verts.new((side * (o + r * barb * 2.2), 0, z + h))
            v3 = bm.verts.new((side * o, 0, z - h * 1.4))
            bm.faces.new((v0, v1, v2))
            bm.faces.new((v1, v3, v2))
            bm.faces.new((v3, v0, v2))
            bm.faces.new((v0, v3, v1))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = obj_from_bm(name, bm, mat)
    C.smooth(o)
    return o


def ellipsoid(name, loc, scale, mat, seg=32, rings=16, parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=1, location=(0, 0, 0))
    o = bpy.context.object
    o.name = name
    C.smooth(o)
    o.location = loc
    o.scale = scale
    C.assign(o, mat)
    if parent:
        o.parent = parent
    return o


def tube(name, pts, radius, mat, parent=None, res=6):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = radius
    cu.bevel_resolution = 2
    cu.use_fill_caps = True
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp.bezier_points, pts):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    sp.resolution_u = res
    o = C.link(bpy.data.objects.new(name, cu))
    o.data.materials.append(mat)
    if parent:
        o.parent = parent
    return o


class Sting:
    """Terida qoladigan apparat (10x): nayza + asos piyozchasi + muskul plastinkalari + zahar xaltachasi + uzilgan tolalar.
    Ildiz bo'sh ob'ekt — asos (nayza yuqori uchi); nayza -Z ga qaragan."""

    def __init__(self, name="Sting", scale=1.0, torn=True):
        s = scale
        self.root = C.link(bpy.data.objects.new(name, None))
        self.root.rotation_mode = "XYZ"
        ch = chitin_mat("Chitin", (0.32, 0.17, 0.06), rough=0.2)
        ch2 = chitin_mat("ChitinDark", (0.12, 0.06, 0.03), rough=0.25)
        # nayza (ichki bo'lagi siljiydi)
        self.lift = C.link(bpy.data.objects.new(name + "_lift", None))
        self.lift.parent = self.root
        self.lancet = lancet_mesh(name + "_Lancet", 0.032 * s, 0.0013 * s, mat=ch)
        self.lancet.parent = self.lift
        # asos piyozchasi
        self.bulb = ellipsoid(name + "_Bulb", (0, 0, 0.003 * s), (0.0032 * s, 0.0026 * s, 0.0045 * s), ch, parent=self.root)
        # muskul plastinkalari (yon tomonlarda, egik)
        self.plates = []
        for side in (1, -1):
            pl = ellipsoid(name + f"_Plate{side}", (side * 0.0028 * s, 0, 0.0048 * s),
                           (0.0016 * s, 0.0042 * s, 0.0058 * s), ch2, parent=self.root)
            pl.rotation_euler = (0, side * 0.18, 0)
            self.plates.append(pl)
        # zahar xaltachasi (yuqorida, biroz orqada)
        self.sac_piv = C.link(bpy.data.objects.new(name + "_sacpiv", None))
        self.sac_piv.parent = self.root
        self.sac_piv.location = (-0.0015 * s, 0, 0.0075 * s)
        self.sac = ellipsoid(name + "_Sac", (0, 0, 0.0055 * s), (0.0045 * s, 0.0042 * s, 0.0062 * s), sac_mat(scale=s),
                             parent=self.sac_piv)
        self.sac_base = Vector((-0.0015 * s, 0, 0.0075 * s))
        # uzilgan tolalar (ichak/to'qima)
        self.tis = tissue_mat()
        self.strands = []
        if torn:
            rng = random.Random(7)
            for i in range(7):
                a = rng.uniform(0, 2 * math.pi)
                p0 = Vector((-0.0015 * s + 0.004 * s * math.cos(a), 0.004 * s * math.sin(a), 0.014 * s))
                d = Vector((rng.uniform(-1, 0.4), rng.uniform(-1, 1), rng.uniform(0.5, 1.2))).normalized()
                pts = [p0, p0 + d * 0.003 * s + Vector((0, 0, 0.0015 * s)),
                       p0 + d * 0.007 * s + Vector((rng.uniform(-1, 1) * 0.002 * s, 0, -0.002 * s)),
                       p0 + d * 0.01 * s + Vector((0, rng.uniform(-1, 1) * 0.003 * s, -0.007 * s))]
                t = tube(name + f"_Strand{i}", pts, rng.uniform(0.00012, 0.00025) * s, self.tis, parent=self.root)
                self.strands.append(t)

    def pulse(self, a, b, period=11, amt=0.18, phase=0, lancet_step=0.0):
        """Xaltacha ritmik qisqarishi (yurakdek), plastinkalar tebranadi, nayza har zarbda chuqurroq kiradi."""
        sac = self.sac
        base = sac.scale.copy()
        f = a
        k = 0
        while f <= b + period:
            for df, sq in ((0, 0.0), (3, 1.0), (7, 0.25)):
                ff = f + df + phase
                q = 1 - amt * sq
                self.sac_piv.scale = (1 + amt * 0.5 * sq, 1 + amt * 0.5 * sq, q)
                self.sac_piv.keyframe_insert("scale", frame=ff)
                for side, pl in zip((1, -1), self.plates):
                    pl.rotation_euler = (0, side * (0.18 + 0.2 * sq), 0)
                    pl.keyframe_insert("rotation_euler", frame=ff)
            if lancet_step:
                self.lift.location.z = -lancet_step * k
                self.lift.keyframe_insert("location", frame=f + 2 + phase)
                self.lift.location.z = -lancet_step * (k + 1)
                self.lift.keyframe_insert("location", frame=f + 4 + phase)
            f += period
            k += 1
        return base


# =====================================================================  1-kadr: HOOK — chaqish
def macro_bee_sting(a, b, curl_keys=True):
    """Ari terida turadi; qorin egiladi; nayza STING_F da teriga kiradi. Apparat P da."""
    bee = Bee()
    c_full, tip = sting_pose(bee)
    base_loc = bee.rig.location.copy()
    st = Sting(torn=False)
    st.root.location = tip
    st.root.rotation_euler = (0, -0.25, 0)
    return bee, st, c_full, base_loc


def shot01(a, b):
    macro_world(red_keys=[(a, 0.0), (b, 0.08)])
    bee, st, c_full, base = macro_bee_sting(a, b)
    for o in [st.sac, st.bulb] + st.plates:      # xaltacha hali qorin ichida
        o.hide_render = o.hide_viewport = True
    bee.curl(0.05, frame=a)
    bee.curl(0.05, frame=STING_F - 12)
    bee.curl(c_full * 1.04, frame=STING_F - 2)
    bee.curl(c_full, frame=STING_F)
    bee.curl(c_full * 0.96, frame=STING_F + 6)
    bee.curl(c_full, frame=STING_F + 10)
    bee.curl(c_full * 0.96, frame=b)
    bee.twitch(a, b, amt=0.08, every=4)
    # ari tanasi chaqish paytida pastga "zarb" beradi
    bee.key_rig(a, loc=base + Vector((0, 0, 0.004)))
    bee.key_rig(STING_F - 3, loc=base + Vector((0.002, 0, 0.006)))
    bee.key_rig(STING_F, loc=base)
    bee.key_rig(b, loc=base)
    # nayza: uchi qorin ichidan otilib chiqadi (lift z +0.025 -> 0)
    st.lift.location.z = 0.03
    st.lift.keyframe_insert("location", frame=STING_F - 2)
    st.lift.location.z = 0.0
    st.lift.keyframe_insert("location", frame=STING_F + 1)
    # apparat ildizi STING_F gacha qorin uchiga ergashadi
    sc = bpy.context.scene
    for f in range(a, STING_F + 1):
        sc.frame_set(f)
        st.root.location = bee.tip()
        st.root.keyframe_insert("location", frame=f)
    sc.frame_set(a)
    cam = C.camera(lens=24, fstop=4.0)
    cam.data.clip_start = 0.002
    foc = C.link(bpy.data.objects.new("Focus", None))
    foc.location = (0.01, 0, 0.012)
    cam.data.dof.focus_object = foc
    C.cam_path(cam, [(a, Vector((-0.12, -0.2, 0.03))), (STING_F, Vector((-0.06, -0.12, 0.022))),
                     (b, Vector((-0.045, -0.095, 0.018)))],
               [(a, Vector((0.01, 0, 0.012))), (b, Vector((0.0, 0, 0.006)))], handheld=0.006, seed=1)
    # zarbada titrash
    cam_kick(cam, STING_F, 0.015)


def cam_kick(cam, f, amt):
    """Zarb kadrida kameraga keskin silkinish (location offset)."""
    ofs = C.link(bpy.data.objects.new("Kick", None))
    par = cam.parent
    cam.parent = ofs
    for ff, v in ((f - 1, 0), (f, amt), (f + 1, -amt * 0.7), (f + 2, amt * 0.4), (f + 4, 0)):
        ofs.location = (0, 0, v)
        ofs.keyframe_insert("location", frame=ff)


# =====================================================================  5–6-kadrlar: uchib ketishga urinish, uzilish
def shot_pull(a, b, cam_spec):
    macro_world(red_keys=[(a, 0.1), (b, 0.2)])
    bee, st, c_full, base = macro_bee_sting(a, b)
    st.lift.location.z = 0.0
    bee.curl(c_full, frame=a)
    bee.curl(c_full * 0.8, frame=TEAR_F - 10)
    bee.curl(c_full * 0.5, frame=TEAR_F + 4)
    bee.curl(0.15, frame=TEAR_F + 15)
    bee.wings(a, b, seed=3)
    bee.twitch(a, b, amt=0.25, every=2)
    tip0 = st.root.location.copy()
    # rig: tepaga va oldinga (+X) tortadi, burun tepaga ko'tariladi
    pitch = lambda d: (0, -d, 0)
    keys = [(a, base, 0.0), (a + 10, base + Vector((0.004, 0, 0.012)), 0.08),
            (a + 22, base + Vector((0.0, 0, 0.008)), 0.03),
            (a + 32, base + Vector((0.01, 0, 0.022)), 0.12),
            (TEAR_F - 30, base + Vector((0.006, 0, 0.02)), 0.08),
            (TEAR_F - 8, base + Vector((0.02, 0, 0.04)), 0.18),
            (TEAR_F, base + Vector((0.03, 0, 0.055)), 0.25),
            (TEAR_F + 3, base + Vector((0.06, 0.0, 0.1)), 0.2),
            (TEAR_F + 15, base + Vector((0.3, 0.05, 0.35)), 0.0)]
    for f, l, p in keys:
        if a - 40 <= f <= b + 20:
            bee.key_rig(f, loc=l, rot=pitch(p))
    # tolalar: apparat (fixed) va qorin uchi orasida cho'ziladi, TEAR_F da uziladi
    tipf = C.link(bpy.data.objects.new("TipF", None))
    cl = tipf.constraints.new("COPY_LOCATION")
    cl.target = bee.arm
    cl.subtarget = "Stachel"
    cl.head_tail = 0.0
    tis = tissue_mat("TissueS")
    rng = random.Random(5)
    links = []
    for i in range(5):
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.0011, radius2=0.0007, depth=1.0)
        for v in bm.verts:
            v.co = Vector((v.co.x, v.co.z + 0.5, v.co.y))   # Y bo'ylab 0..1
        o = obj_from_bm(f"Link{i}", bm, tis)
        C.smooth(o)
        o.parent = st.root
        o.location = st.sac_base + Vector((rng.uniform(-0.002, 0.002), rng.uniform(-0.002, 0.002), 0.008))
        stc = o.constraints.new("STRETCH_TO")
        stc.target = tipf
        stc.rest_length = 1.0
        stc.volume = "VOLUME_XZX"
        stc.bulge = 0.3
        key_vis(o, a, True)
        key_vis(o, TEAR_F, False)
        links.append(o)
    # xaltacha cho'ziladi (tortilish)
    sp = st.sac_piv
    sp.scale = (1, 1, 1)
    sp.keyframe_insert("scale", frame=TEAR_F - 30)
    sp.scale = (0.85, 0.85, 1.45)
    sp.keyframe_insert("scale", frame=TEAR_F)
    sp.scale = (1.05, 1.05, 0.9)
    sp.keyframe_insert("scale", frame=TEAR_F + 3)
    sp.scale = (1, 1, 1)
    sp.keyframe_insert("scale", frame=TEAR_F + 8)
    st.pulse(TEAR_F + 8, b, period=10)
    # uzilgan tolalar uzilishdan keyin paydo bo'ladi (osilib qoladi)
    for s_ in st.strands:
        key_vis(s_, a, False)
        key_vis(s_, TEAR_F, True)
    # ari qorni uchida yirtiq qoldiq
    rag = ellipsoid("Rag", (0, 0, 0), (0.0035, 0.0035, 0.003), tissue_mat("Rag"))
    rag.parent = tipf
    key_vis(rag, a, False)
    key_vis(rag, TEAR_F, True)
    # nayza asosi tortishda biroz ko'tariladi (teri cho'ziladi)
    r = st.root
    for f, dz in ((a, 0), (TEAR_F - 5, 0.004), (TEAR_F, 0.006), (TEAR_F + 2, -0.001), (TEAR_F + 6, 0)):
        r.location = tip0 + Vector((0, 0, dz))
        r.keyframe_insert("location", frame=f)
    cam_spec(a, b, bee, st)


def shot05(a, b):
    def cam(a, b, bee, st):
        c = C.camera(lens=28, fstop=4.5)
        c.data.clip_start = 0.002
        foc = C.link(bpy.data.objects.new("Focus", None))
        foc.location = (0.02, 0, 0.02)
        c.data.dof.focus_object = foc
        C.cam_path(c, [(a, Vector((0.0, -0.24, 0.015))), (b, Vector((0.05, -0.19, 0.03)))],
                   [(a, Vector((0.015, 0, 0.018))), (b, Vector((0.02, 0, 0.03)))], handheld=0.012, seed=5)
    shot_pull(a, b, cam)


def shot06(a, b):
    def cam(a, b, bee, st):
        c = C.camera(lens=35, fstop=4.0)
        c.data.clip_start = 0.002
        foc = C.link(bpy.data.objects.new("Focus", None))
        foc.location = (0.0, 0, 0.012)
        c.data.dof.focus_object = foc
        C.cam_path(c, [(a, Vector((-0.17, -0.13, 0.05))), (TEAR_F, Vector((-0.11, -0.085, 0.04))),
                       (TEAR_F + 4, Vector((-0.09, -0.07, 0.034))), (b, Vector((-0.075, -0.06, 0.03)))],
                   [(a, Vector((0.01, 0, 0.03))), (TEAR_F - 2, Vector((0.012, 0, 0.032))),
                    (TEAR_F + 6, Vector((0.0, 0, 0.01))), (b, Vector((0.0, 0, 0.008)))], handheld=0.008, seed=6)
        cam_kick(c, TEAR_F, 0.008)
    shot_pull(a, b, cam)


# =====================================================================  7-kadr: ari nobud bo'ladi (YER)
def ground_world():
    C.world_hdri(HDRI, 1.0, rot=2.4)
    bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 0, 0))
    g = bpy.context.object
    g.name = "Soil"
    sub = g.modifiers.new("Sub", "SUBSURF")
    sub.subdivision_type = "SIMPLE"
    sub.levels = sub.render_levels = 6
    C.displace(g, "CLOUDS", size=0.08, strength=0.02, depth=3, coords="GLOBAL")
    m = C.principled("SoilM", (0.22, 0.15, 0.09), rough=0.9)
    C.add_noise_color(m, (0.25, 0.17, 0.1), (0.1, 0.07, 0.04), scale=30, bump=0.6, bump_scale=200)
    C.assign(g, m)
    rng = random.Random(11)
    peb = C.principled("Pebble", (0.45, 0.42, 0.38), rough=0.6)
    C.add_noise_color(peb, (0.5, 0.47, 0.42), (0.3, 0.28, 0.25), scale=80, bump=0.4)
    for i in range(70):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1)
        p = bpy.context.object
        r = rng.uniform(0.004, 0.02)
        p.location = (rng.uniform(-0.6, 0.6), rng.uniform(-0.4, 0.8), 0)
        p.scale = (r, r * rng.uniform(0.6, 1), r * 0.5)
        p.rotation_euler = (0, 0, rng.uniform(0, 6))
        C.assign(p, peb)
        C.smooth(p)
    # o't barglari
    gm = C.principled("Grass", (0.18, 0.4, 0.08), rough=0.45, sss=0.2, sss_radius=(0.4, 1, 0.3), sss_scale=0.01)
    for i in range(60):
        L = rng.uniform(0.25, 0.7)
        x, y = rng.uniform(-0.8, 0.8), rng.uniform(0.05, 1.2)
        if abs(x) < 0.12 and y < 0.25:
            continue
        bm = bmesh.new()
        n = 8
        lean = rng.uniform(0.1, 0.5)
        ang = rng.uniform(0, 2 * math.pi)
        w0 = rng.uniform(0.012, 0.02)
        vs = []
        for k in range(n + 1):
            t = k / n
            w = w0 * (1 - t) + 0.0005
            off = Vector((math.cos(ang), math.sin(ang), 0)) * lean * L * t * t
            c = Vector((x, y, L * t * (1 - lean * 0.3 * t))) + off
            side = Vector((-math.sin(ang), math.cos(ang), 0)) * w
            vs.append((bm.verts.new(c - side), bm.verts.new(c + side)))
        for k in range(n):
            bm.faces.new((vs[k][0], vs[k][1], vs[k + 1][1], vs[k + 1][0]))
        o = obj_from_bm(f"Blade{i}", bm, gm)
        C.smooth(o)
    sun = bpy.data.lights.new("Sun", "SUN")
    sun.energy = 4.0
    sun.angle = math.radians(3)
    so = C.link(bpy.data.objects.new("Sun", sun))
    so.rotation_euler = (math.radians(45), math.radians(20), math.radians(-30))


def shot07(a, b):
    ground_world()
    bee = Bee()
    bee.curl(0.3, frame=a)
    # yiqilish: tepadan tushib, ag'dariladi, sakraydi, chalqancha qoladi
    land = a + 9
    bee.key_rig(a, loc=Vector((0.08, -0.02, 0.32)), rot=(0.4, 0.2, 0.3))
    bee.key_rig(land, loc=Vector((0.0, 0.0, 0.04)), rot=(1.9, 0.1, 0.5))
    bee.key_rig(land + 4, loc=Vector((-0.01, 0.0, 0.09)), rot=(2.6, 0.0, 0.6))
    # chalqancha: tana ustki qismi yerga tegadigan balandlik
    bee.rig.location = (0, 0, 0)
    bee.rig.rotation_euler = (math.pi, 0, 0.62)
    bpy.context.view_layer.update()
    zs = [(o.matrix_world @ Vector(c)).z for o in bee.objs if o.type == "MESH" and not o.hide_render
          and not o.name.lower().startswith(("flügel", "fl\u00fcgel")) for c in o.bound_box]
    zb = -min(zs) - 0.004
    bee.key_rig(land + 9, loc=Vector((-0.015, 0.0, zb)), rot=(math.pi, 0.0, 0.62))
    bee.key_rig(b, loc=Vector((-0.015, 0.0, zb)), rot=(math.pi, 0.02, 0.64))
    bee.wings(a, land, amp=0.6, seed=9)
    bee.wings_rest(land + 1)
    bee.twitch(land, land + 30, amt=0.35, every=2, seed=8)
    bee.legs_curl(land + 31, 0.0)
    bee.legs_curl(b, 0.5)
    bee.twitch(land + 32, b, amt=0.05, every=7, seed=9, prefixes=("Fühler",))
    # qorin uchida yirtiq
    tipf = C.link(bpy.data.objects.new("TipF", None))
    cl = tipf.constraints.new("COPY_LOCATION")
    cl.target = bee.arm
    cl.subtarget = "Stachel"
    rag = ellipsoid("Rag", (0, 0, 0), (0.004, 0.004, 0.0035), tissue_mat("Rag"))
    rag.parent = tipf
    c = C.camera(lens=50, fstop=3.2)
    c.data.clip_start = 0.002
    foc = C.link(bpy.data.objects.new("Focus", None))
    foc.location = (-0.015, 0, 0.03)
    c.data.dof.focus_object = foc
    C.cam_path(c, [(a, Vector((0.12, -0.36, 0.06))), (b, Vector((-0.12, -0.33, 0.035)))],
               [(a, Vector((0.02, 0, 0.06))), (land, Vector((-0.01, 0, 0.03))), (b, Vector((-0.015, 0, 0.03)))],
               handheld=0.006, seed=7)
    cam_kick(c, land, 0.006)


# =====================================================================  8–10, 13–14, 16: terida qolgan apparat
def embedded(red_keys, exposure=-0.35, warm=True, hairs=True):
    macro_world(red_keys=red_keys, exposure=exposure, warm=warm, hairs=hairs)
    bee = Bee()                      # faqat nayza uchi joylashuvini aniqlash uchun
    c_full, tip = sting_pose(bee)
    for o in bee.objs + [bee.rig]:
        bpy.data.objects.remove(o, do_unlink=True)
    st = Sting(torn=True)
    st.root.location = tip
    st.root.rotation_euler = (0, -0.25, 0)
    return st, tip


def focus_cam(lens, fstop, keys, tkeys, shake=0.006, seed=1):
    c = C.camera(lens=lens, fstop=fstop)
    c.data.clip_start = 0.001
    foc = C.link(bpy.data.objects.new("Focus", None))
    c.data.dof.focus_object = foc
    tgt = C.cam_path(c, keys, tkeys, handheld=shake, seed=seed)
    c.data.dof.focus_object = tgt
    return c


def shot08(a, b):
    st, tip = embedded([(a, 0.25), (b, 0.55)], exposure=-1.0, warm=False)
    st.pulse(a + 20, b, period=14, amt=0.1)
    focus_cam(40, 3.5, [(a, Vector((-0.2, -0.26, 0.09))), (b, Vector((-0.08, -0.11, 0.045)))],
              [(a, tip + Vector((0, 0, 0.0))), (b, tip + Vector((0, 0, 0.005)))], seed=8)


def shot09(a, b):
    st, tip = embedded([(a, 0.55), (b, 0.7)])
    st.pulse(a, b, period=12, amt=0.14)
    c = tip + Vector((0, 0, 0.008))
    keys = []
    for i, f in enumerate(range(a, b + 1, 10)):
        ang = math.radians(-120 + 70 * (f - a) / (b - a))
        keys.append((f, c + Vector((0.085 * math.cos(ang), 0.085 * math.sin(ang), 0.03 - 0.012 * (f - a) / (b - a)))))
    focus_cam(50, 4.0, keys, [(a, c), (b, c)], seed=9)


def shot10(a, b):
    st, tip = embedded([(a, 0.7), (b, 0.85)], exposure=-0.4)
    st.pulse(a, b, period=10, amt=0.22, lancet_step=0.0006)
    c = tip + Vector((0, 0, 0.009))
    focus_cam(85, 5.6, [(a, c + Vector((0.03, -0.1, 0.02))), (b, c + Vector((-0.01, -0.075, 0.012)))],
              [(a, c), (b, c + Vector((0, 0, -0.002)))], shake=0.004, seed=10)


# ---------------------------------------------------------------- barmoqlar
def finger_mat():
    m = skin_mat("FingerSkin", center=Vector((99, 99, 99)))
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    # barmoq izi: halqali to'lqinlar (ikkinchi bump)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.wave_type = "RINGS"
    wv.rings_direction = "SPHERICAL"
    wv.inputs["Scale"].default_value = 18
    wv.inputs["Distortion"].default_value = 4
    wv.inputs["Detail"].default_value = 2
    nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
    b2 = nt.nodes.new("ShaderNodeBump")
    b2.inputs["Strength"].default_value = 0.5
    old = p.inputs["Normal"].links[0].from_node
    nt.links.new(wv.outputs["Fac"], b2.inputs["Height"])
    nt.links.new(old.outputs["Normal"], b2.inputs["Normal"])
    nt.links.new(b2.outputs["Normal"], p.inputs["Normal"])
    return m


FINGER_CONTACT = Vector((0.07, 0.0, -0.06))   # barmoq lokal fazosida yostiqcha nuqtasi


def finger(name, side):
    """Barmoq uchi (10x: eni ~0.16). Lokal +X — uchi, lokal -Z — yostiqcha (barmoq izi), +Z — tirnoq.
    side=+1: -Y tomonda turib +Y ga qaraydi; side=-1: aksincha. Barmoqlar tepadan 30° bilan tushadi."""
    root = C.link(bpy.data.objects.new(name, None))
    root.rotation_mode = "QUATERNION"
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=1)
    f = bpy.context.object
    f.name = name + "_Pad"
    bm = bmesh.new()
    bm.from_mesh(f.data)
    for v in bm.verts:
        if v.co.x < 0:                         # orqa qismi uzun silindr
            v.co.x *= 4.0
        if v.co.z < 0:                         # yostiqcha biroz yassi va keng
            v.co.z *= 0.85
    bm.to_mesh(f.data)
    bm.free()
    f.scale = (0.11, 0.08, 0.072)
    f.parent = root
    C.smooth(f)
    C.assign(f, finger_mat())
    nail = C.principled("Nail", (0.85, 0.66, 0.62), rough=0.15, sss=0.5, sss_scale=0.01, coat=0.8)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1)
    n = bpy.context.object
    n.name = name + "_Nail"
    n.scale = (0.085, 0.058, 0.012)
    n.location = (-0.03, 0, 0.066)
    n.rotation_euler = (0, 0.1, 0)
    n.parent = root
    C.smooth(n)
    C.assign(n, nail)
    # yo'nalish: lokal X -> pastga, yostiqcha (-Z) -> sheriq barmoq tomon
    if side > 0:
        Mb = Matrix(((0, 1, 0), (0, 0, -1), (-1, 0, 0))).transposed()   # ustunlar: X,Y,Z
        X, Y, Z = Vector((0, 0, -1)), Vector((1, 0, 0)), Vector((0, -1, 0))
        tilt = math.radians(30)
    else:
        X, Y, Z = Vector((0, 0, -1)), Vector((-1, 0, 0)), Vector((0, 1, 0))
        tilt = math.radians(-30)
    m3 = Matrix((X, Y, Z)).transposed()
    m3 = Matrix.Rotation(tilt, 3, "X") @ m3
    root.rotation_quaternion = m3.to_quaternion()
    root["m3"] = [list(r) for r in m3]
    return root


def place_finger(fo, target, gap, side, frame):
    """Yostiqcha nuqtasi target + (0, -side*gap, 0) ga tushadigan qilib barmoq ildizini kalitlaydi."""
    m3 = Matrix(fo["m3"])
    fo.location = target + Vector((0, -side * gap, 0)) - m3 @ FINGER_CONTACT
    fo.keyframe_insert("location", frame=frame)


def shot13(a, b):
    st, tip = embedded([(a, 0.85), (b, 0.9)])
    st.pulse(a, b, period=11, amt=0.16)
    s = tip + Vector((-0.0015, 0, 0.011))
    fl = finger("FingerL", 1)
    fr = finger("FingerR", -1)
    for fo, sd in ((fl, 1), (fr, -1)):
        for f, g, dz in ((a, 0.2, 0.18), (a + 30, 0.05, 0.03), (b, 0.016, 0.0)):
            place_finger(fo, s + Vector((0, 0, dz)), g, sd, f)
    focus_cam(28, 4.0, [(a, s + Vector((-0.3, -0.07, 0.02))), (b, s + Vector((-0.22, -0.03, 0.03)))],
              [(a, s + Vector((0, 0, 0.03))), (b, s)], seed=13)


def shot14(a, b):
    st, tip = embedded([(a, 0.9), (b, 1.0)])
    s = tip + Vector((-0.0015, 0, 0.011))
    fl = finger("FingerL", 1)
    fr = finger("FingerR", -1)
    for fo, sd in ((fl, 1), (fr, -1)):
        for f, g in ((a, 0.016), (SQUEEZE_F, 0.0045), (SQUEEZE_F + 6, 0.0018), (b, 0.0016)):
            place_finger(fo, s, g, sd, f)
    sp = st.sac_piv
    for f, sc in ((a, (1, 1, 1)), (SQUEEZE_F, (1, 0.95, 1)), (SQUEEZE_F + 6, (1.5, 0.4, 0.75)),
                  (b, (1.55, 0.36, 0.72))):
        sp.scale = sc
        sp.keyframe_insert("scale", frame=f)
    # nayza zarbda chuqurroq kiradi
    st.lift.location.z = 0
    st.lift.keyframe_insert("location", frame=SQUEEZE_F + 2)
    st.lift.location.z = -0.004
    st.lift.keyframe_insert("location", frame=SQUEEZE_F + 6)
    c = focus_cam(50, 5.6, [(a, s + Vector((-0.17, -0.05, 0.035))), (b, s + Vector((-0.13, -0.025, 0.025)))],
                  [(a, s), (b, s + Vector((0, 0, -0.003)))], seed=14)
    cam_kick(c, SQUEEZE_F + 5, 0.004)


def card():
    """Oddiy plastik karta (10x: 0.856 x 0.54 x 0.0076), brendsiz: to'q ko'k, oltin chip."""
    root = C.link(bpy.data.objects.new("Card", None))
    root.rotation_mode = "XYZ"
    bpy.ops.mesh.primitive_cube_add(size=1)
    c = bpy.context.object
    c.name = "CardBody"
    c.scale = (0.0076, 0.856, 0.54)
    c.location = (0, 0, 0.27)
    bv = c.modifiers.new("Bevel", "BEVEL")
    bv.width = 0.002
    bv.segments = 3
    c.parent = root
    m = C.principled("CardM", (0.03, 0.1, 0.3), rough=0.22, coat=0.7)
    C.add_noise_color(m, (0.02, 0.08, 0.28), (0.05, 0.18, 0.45), scale=2, bump=0.02, bump_scale=400)
    C.assign(c, m)
    bpy.ops.mesh.primitive_cube_add(size=1)
    ch = bpy.context.object
    ch.name = "Chip"
    ch.scale = (0.002, 0.11, 0.085)
    ch.location = (-0.004, -0.25, 0.32)
    bv = ch.modifiers.new("Bevel", "BEVEL")
    bv.width = 0.01
    bv.segments = 2
    ch.parent = root
    C.assign(ch, C.principled("Gold", (0.9, 0.7, 0.3), rough=0.25))
    ch.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 1.0
    return root


def shot16(a, b):
    st, tip = embedded([(a, 1.0), (b, 1.0)])
    st.pulse(a, CARD_HIT, period=11, amt=0.14)
    cd = card()
    # karta +X tomon sirpanadi, pastki qirrasi teri ustida, 30° egilgan (yuqorisi orqada)
    tilt = (0, math.radians(-32), 0)
    cd.rotation_euler = tilt
    for f, x in ((a, -0.42), (CARD_HIT, tip.x - 0.008), (b, 0.5)):
        cd.location = (x, 0, 0.0)
        cd.keyframe_insert("location", frame=f)
    for fc in cd.animation_data.action.fcurves if hasattr(cd.animation_data.action, "fcurves") else []:
        for k in fc.keyframe_points:
            k.interpolation = "LINEAR"
    _linear(cd)
    # nayza ilinib, karta bilan suriladi va uchib ketadi
    r = st.root
    r.location = tip
    r.keyframe_insert("location", frame=CARD_HIT)
    r.rotation_euler = (0, -0.25, 0)
    r.keyframe_insert("rotation_euler", frame=CARD_HIT)
    r.location = tip + Vector((0.05, 0.0, 0.012))
    r.keyframe_insert("location", frame=CARD_HIT + 5)
    r.rotation_euler = (0.3, -1.3, 0.2)
    r.keyframe_insert("rotation_euler", frame=CARD_HIT + 5)
    r.location = tip + Vector((0.3, 0.06, 0.2))
    r.keyframe_insert("location", frame=CARD_HIT + 14)
    r.rotation_euler = (2.0, -3.5, 1.0)
    r.keyframe_insert("rotation_euler", frame=CARD_HIT + 14)
    st.lift.location.z = 0
    st.lift.keyframe_insert("location", frame=CARD_HIT)
    st.lift.location.z = 0.022
    st.lift.keyframe_insert("location", frame=CARD_HIT + 4)
    c = focus_cam(24, 4.0, [(a, tip + Vector((0.32, -0.26, 0.11))), (CARD_HIT, tip + Vector((0.24, -0.2, 0.08))),
                            (b, tip + Vector((0.3, -0.3, 0.12)))],
                  [(a, tip + Vector((-0.06, 0, 0.03))), (CARD_HIT, tip + Vector((0, 0, 0.01))),
                   (b, tip + Vector((0.1, 0, 0.06)))], shake=0.008, seed=16)
    cam_kick(c, CARD_HIT + 1, 0.006)


def _linear(o):
    from mixchar import _fcurves
    for fc in _fcurves(o.animation_data.action):
        for k in fc.keyframe_points:
            k.interpolation = "LINEAR"


# =====================================================================  KESIM (cutaway)
CUT_TIP = Vector((0.05, -0.02, -0.78))     # ulkan nayza uchi


def cut_world(venom_keys=None, exposure=-0.3):
    """Teri kesimi: blok x[-1.4,1.4], y[0,1.2] (kesim yuzasi y=0, kameraga qaragan), z[0,-1.7]."""
    C.world_color((0.02, 0.025, 0.035), 1.0)
    layers = [("Epidermis", 0.0, -0.12, (0.86, 0.66, 0.55)), ("Dermis", -0.12, -0.9, (0.82, 0.45, 0.42)),
              ("Fat", -0.9, -1.7, (0.95, 0.8, 0.4))]
    vkey = None
    blocks = {}
    for name, z0, z1, col in layers:
        bpy.ops.mesh.primitive_cube_add(size=1)
        o = bpy.context.object
        o.name = name
        o.scale = (2.8, 1.2, z0 - z1)
        o.location = (0, 0.6, (z0 + z1) / 2)
        if name == "Epidermis":
            m = skin_mat("EpiTop", center=Vector((0, 0, 0)), scale=6.0, red_keys=[(1, 0.9)])
            sm = C.principled("EpiCut", col, rough=0.5, sss=0.3, sss_scale=0.02)
            C.add_noise_color(sm, col, (0.7, 0.48, 0.38), scale=40, bump=0.2)
            # yuqori yuza — teri, kesim yuzasi — qatlam
            o.data.materials.append(m)
            o.data.materials.append(sm)
            for p in o.data.polygons:
                p.material_index = 0 if p.normal.z > 0.5 else 1
        elif name == "Dermis":
            sm = dermis_mat(col, venom_keys)
            vkey = sm
            C.assign(o, sm)
        else:
            fm = C.principled("FatM", col, rough=0.35, sss=0.5, sss_radius=(1, 0.8, 0.3), sss_scale=0.05, coat=0.5)
            nt = fm.node_tree
            tc = nt.nodes.new("ShaderNodeTexCoord")
            vo = nt.nodes.new("ShaderNodeTexVoronoi")
            vo.feature = "DISTANCE_TO_EDGE"
            vo.inputs["Scale"].default_value = 9
            nt.links.new(tc.outputs["Object"], vo.inputs["Vector"])
            edge = math_node(nt, "LESS_THAN", vo.outputs["Distance"], 0.05)
            mx = nt.nodes.new("ShaderNodeMix")
            mx.data_type = "RGBA"
            nt.links.new(edge, mx.inputs["Factor"])
            mx.inputs["A"].default_value = (*col, 1)
            mx.inputs["B"].default_value = (0.85, 0.45, 0.35, 1)
            nt.links.new(mx.outputs["Result"], nt.nodes["Principled BSDF"].inputs["Base Color"])
            bp = nt.nodes.new("ShaderNodeBump")
            bp.inputs["Strength"].default_value = 0.6
            nt.links.new(math_node(nt, "MULTIPLY", vo.outputs["Distance"], -1.0), bp.inputs["Height"])
            nt.links.new(bp.outputs["Normal"], nt.nodes["Principled BSDF"].inputs["Normal"])
            C.assign(o, fm)
        blocks[name] = o
    # kesilgan qon tomiri (X bo'ylab, kesim yuzasida ariqcha)
    vz = -0.62
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.1, depth=3.2)
    cut = bpy.context.object
    cut.rotation_euler = (0, math.pi / 2, 0)
    cut.location = (0, 0.0, vz)
    bo = blocks["Dermis"].modifiers.new("Groove", "BOOLEAN")
    bo.object = cut
    bo.operation = "DIFFERENCE"
    bo.solver = "EXACT"
    cut.hide_render = True
    cut.hide_viewport = True
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.1, depth=2.8, end_fill_type="NOTHING")
    w = bpy.context.object
    w.name = "VesselWall"
    w.rotation_euler = (0, math.pi / 2, 0)
    w.location = (0, 0.0, vz)
    bm = bmesh.new()
    bm.from_mesh(w.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().y < -0.01], context="FACES")
    bm.to_mesh(w.data)
    bm.free()
    wm = C.principled("VesselIn", (0.45, 0.04, 0.04), rough=0.2, sss=0.4, sss_scale=0.02, coat=0.8)
    C.assign(w, wm)
    w.data.polygons.foreach_set("use_smooth", [True] * len(w.data.polygons))
    for p in w.data.polygons:
        p.flip() if False else None
    # qizil qon tanachalari ariqchada oqadi
    rbc_mat = C.principled("RBC", (0.6, 0.03, 0.03), rough=0.25, sss=0.5, sss_radius=(1, 0.2, 0.1), sss_scale=0.02, coat=0.5)
    rng = random.Random(3)
    for i in range(46):
        t = rbc_obj(0.04)
        t.name = f"RBC{i}"
        C.assign(t, rbc_mat)
        C.smooth(t)
        y = rng.uniform(0.005, 0.07)
        z = vz + rng.uniform(-0.06, 0.06)
        t.rotation_euler = (rng.uniform(0, 3), rng.uniform(0, 3), 0)
        x0 = rng.uniform(-2.2, 1.0)
        for f, x in ((1, x0), (800, x0 + 0.004 * 800)):
            t.location = (x, y, z)
            t.keyframe_insert("location", frame=f)
        _linear(t)
    # mayda kapillyarlar (kesim yuzasida qizil chiziqlar)
    cap = C.principled("Capillary", (0.55, 0.05, 0.05), rough=0.3, coat=0.5)
    for i in range(14):
        x = rng.uniform(-1.3, 1.3)
        z = rng.uniform(-0.2, -0.85)
        pts = [Vector((x + k * 0.12, -0.004, z + math.sin(k * 1.3 + i) * 0.04)) for k in range(5)]
        tube(f"Cap{i}", pts, 0.008, cap)
    # yorug'lik
    k = C.area_light("Key", (-1.2, -2.2, 1.4), (0, 0, 0), 2.0, 600, color=(1, 0.95, 0.9))
    C.look_at(k, (0, 0, -0.5))
    k.visible_camera = False
    r = C.area_light("Rim", (1.6, -0.6, 1.2), (0, 0, 0), 1.0, 250, color=(0.7, 0.85, 1.0))
    C.look_at(r, (0, 0, -0.3))
    r.visible_camera = False
    bpy.context.scene.view_settings.exposure = exposure
    return vkey


def dermis_mat(col, venom_keys):
    """Derma: kollagen tolalari + zahar dog'i (CUT_TIP atrofida 'Venom' radiusi bilan yashil-sariq porlash)."""
    m = C.principled("DermisM", col, rough=0.45, sss=0.4, sss_radius=(1, 0.4, 0.3), sss_scale=0.03, coat=0.3)
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1, 1, 5)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.inputs["Scale"].default_value = 6
    wv.inputs["Distortion"].default_value = 9
    wv.inputs["Detail"].default_value = 4
    nt.links.new(mp.outputs["Vector"], wv.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.6, 0.22, 0.22, 1)
    ramp.color_ramp.elements[1].color = (*col, 1)
    nt.links.new(wv.outputs["Fac"], ramp.inputs["Fac"])
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    d = nt.nodes.new("ShaderNodeVectorMath")
    d.operation = "DISTANCE"
    nt.links.new(geo.outputs["Position"], d.inputs[0])
    d.inputs[1].default_value = CUT_TIP
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 4
    nz.inputs["Detail"].default_value = 5
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    dd = math_node(nt, "ADD", d.outputs["Value"], math_node(nt, "MULTIPLY", nz.outputs["Fac"], 0.25))
    ven = mat_val(m, "Venom", 0.0)
    g = math_node(nt, "SUBTRACT", 1.0, math_node(nt, "DIVIDE", dd, math_node(nt, "ADD", ven.outputs[0], 0.001)))
    g = math_node(nt, "MAXIMUM", g, 0.0)
    g = math_node(nt, "POWER", g, 0.6)
    vcol = (0.7, 1.0, 0.15, 1)
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    nt.links.new(g, mx.inputs["Factor"])
    nt.links.new(ramp.outputs["Color"], mx.inputs["A"])
    mx.inputs["B"].default_value = vcol
    nt.links.new(mx.outputs["Result"], p.inputs["Base Color"])
    p.inputs["Emission Color"].default_value = vcol
    nt.links.new(math_node(nt, "MULTIPLY", g, 2.2), p.inputs["Emission Strength"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.4
    nt.links.new(wv.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], p.inputs["Normal"])
    if venom_keys:
        key_node(ven, venom_keys)
    return m


def giant_sting(pulse=None, flow_keys=None):
    """Kesim uchun ulkan nayza (uzunligi ~1.15), yarmi kesim yuzasidan chiqib turadi, + xaltacha tepada."""
    s = 34.0
    st = Sting("Giant", scale=s, torn=True)
    st.root.location = (CUT_TIP.x - 0.0, 0.0, CUT_TIP.z + 0.032 * s * 0.98)
    st.root.rotation_euler = (0, 0, 0)
    # nayza ichidagi zahar kanali — porlovchi oqim
    ch = venom_flow_mat(flow_keys)
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.012, depth=1.0)
    k = bpy.context.object
    k.name = "VenomChannel"
    k.location = (0, -0.03, -0.5)
    k.scale = (1, 1, 0.032 * s * 0.95)
    k.location = (0, -0.035, -0.032 * s * 0.47)
    k.parent = st.lift
    C.assign(k, ch)
    if pulse:
        st.pulse(*pulse)
    return st


def venom_flow_mat(flow_keys):
    m = bpy.data.materials.new("VenomFlow")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.7, 1.0, 0.15, 1)
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    ph = mat_val(m, "Phase", 0.0)
    u = math_node(nt, "ADD", math_node(nt, "MULTIPLY", sep.outputs["Z"], 3.0), ph.outputs[0])
    pulse = math_node(nt, "SINE", math_node(nt, "MULTIPLY", u, 2 * math.pi))
    pulse = math_node(nt, "MAXIMUM", pulse, 0.0)
    amt = mat_val(m, "Amt", 1.0)
    f = math_node(nt, "MULTIPLY", math_node(nt, "ADD", math_node(nt, "MULTIPLY", pulse, 0.8), 0.2), amt.outputs[0])
    nt.links.new(math_node(nt, "MULTIPLY", f, 12.0), em.inputs["Strength"])
    nt.links.new(math_node(nt, "MINIMUM", math_node(nt, "MULTIPLY", f, 3.0), 1.0), mix.inputs["Fac"])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    if flow_keys:
        key_node(ph, flow_keys)
        for fc in m.node_tree.animation_data.action.fcurves if hasattr(m.node_tree.animation_data.action, "fcurves") else []:
            pass
    return m


def venom_drops(n, a, b, spread, seed=1, burst=False):
    """Nayza uchidan chiqib, derma bo'ylab tarqaladigan porlovchi zahar tomchilari (kesim yuzasi oldida)."""
    rng = random.Random(seed)
    vm = venom_mat("VenomDrop", 8.0)
    for i in range(n):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=1)
        d = bpy.context.object
        d.name = f"Drop{i}"
        C.assign(d, vm)
        C.smooth(d)
        t0 = a + (rng.uniform(0, 6) if burst else rng.uniform(0, (b - a) * 0.7))
        dur = rng.uniform(10, 22) if burst else rng.uniform(25, 45)
        ang = rng.uniform(-math.pi, math.pi * 0.2)
        r = rng.uniform(0.3, 1.0) * spread
        p1 = CUT_TIP + Vector((math.cos(ang) * r, -0.02, math.sin(ang) * r * 0.6))
        r0 = rng.uniform(0.012, 0.025)
        d.scale = (0.0001,) * 3
        d.location = CUT_TIP + Vector((0, -0.02, 0))
        d.keyframe_insert("scale", frame=t0 - 1)
        d.keyframe_insert("location", frame=t0)
        d.scale = (r0,) * 3
        d.keyframe_insert("scale", frame=t0 + 3)
        d.location = p1
        d.keyframe_insert("location", frame=t0 + dur)
        d.scale = (r0 * 0.3,) * 3
        d.keyframe_insert("scale", frame=t0 + dur + 8)


def shot03(a, b):
    cut_world(venom_keys=[(a, 0.0)], exposure=-0.2)
    st = giant_sting(flow_keys=None)
    ch = bpy.data.objects["VenomChannel"]
    ch.hide_render = True
    # kamera nayza bo'ylab yuqoridan pastga slayd
    focus_cam(35, 5.6, [(a, Vector((0.55, -1.6, 0.35))), (b, Vector((0.35, -1.3, -0.55)))],
              [(a, Vector((0.05, 0, 0.1))), (b, Vector((0.05, 0, -0.55)))], shake=0.003, seed=3)


def shot04(a, b):
    cut_world(venom_keys=[(a, 0.0)], exposure=-0.2)
    st = giant_sting()
    bpy.data.objects["VenomChannel"].hide_render = True
    c = Vector((CUT_TIP.x, 0, CUT_TIP.z + 0.3))
    keys = []
    for f in range(a, b + 1, 6):
        t = (f - a) / (b - a)
        ang = math.radians(-45 + 40 * t)
        keys.append((f, c + Vector((0.85 * math.sin(ang), -0.85 * math.cos(ang), 0.1 - 0.12 * t))))
    focus_cam(60, 4.0, keys, [(a, c), (b, c + Vector((0, 0, -0.05)))], shake=0.003, seed=4)


def shot11(a, b):
    cut_world(venom_keys=[(a, 0.05), (b, 0.55)], exposure=-0.5)
    giant_sting(pulse=(a, b, 12, 0.18), flow_keys=[(a, 0.0), (b, (b - a) / 12.0)])
    venom_drops(30, a, b, 0.55, seed=11)
    focus_cam(30, 5.6, [(a, Vector((-0.3, -1.9, 0.75))), (b, Vector((-0.15, -1.75, -0.1)))],
              [(a, Vector((0.05, 0, 0.25))), (b, Vector((0.05, 0, -0.62)))], shake=0.004, seed=11)


def shot15(a, b):
    cut_world(venom_keys=[(a, 0.5), (a + 5, 0.6), (a + 14, 1.05), (b, 1.25)], exposure=-0.55)
    st = giant_sting(flow_keys=[(a, 0.0), (a + 14, 5.0), (b, 6.0)])
    sp = st.sac_piv
    for f, scl in ((a, (1.45, 0.35, 0.75)), (a + 3, (1.6, 0.2, 0.5)), (b, (1.6, 0.18, 0.45))):
        sp.scale = scl
        sp.keyframe_insert("scale", frame=f)
    # barmoq siqishi: yuqoridan ikki ulkan barmoq soyasi (kesimda), xaltacha yassilangan
    st.lift.location.z = 0
    st.lift.keyframe_insert("location", frame=a)
    st.lift.location.z = -0.08
    st.lift.keyframe_insert("location", frame=a + 4)
    venom_drops(60, a + 2, b, 1.1, seed=15, burst=True)
    c = focus_cam(30, 5.6, [(a, Vector((0.2, -2.6, 0.1))), (a + 10, Vector((0.1, -2.0, -0.25))),
                            (b, Vector((0.05, -1.9, -0.35)))],
                  [(a, Vector((0.05, 0, -0.35))), (b, Vector((0.05, 0, -0.55)))], shake=0.01, seed=15)
    cam_kick(c, a + 3, 0.05)


# =====================================================================  12-kadr: qon tomiri ichi
def shot12(a, b):
    C.world_color((0.05, 0.0, 0.0), 1.0)
    L = 12.0
    R = 0.32
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=R, depth=L, end_fill_type="NOTHING")
    w = bpy.context.object
    w.name = "Vessel"
    w.rotation_euler = (0, math.pi / 2, 0)
    w.location = (L / 2 - 2, 0, 0)
    sub = w.modifiers.new("Sub", "SUBSURF")
    sub.levels = sub.render_levels = 2
    C.smooth(w)
    wm = C.principled("VesselWallIn", (0.55, 0.08, 0.07), rough=0.3, sss=0.6, sss_radius=(1, 0.2, 0.1),
                      sss_scale=0.05, coat=0.9)
    C.add_noise_color(wm, (0.6, 0.1, 0.08), (0.35, 0.03, 0.03), scale=3, bump=0.4, bump_scale=12)
    C.assign(w, wm)
    rbc = C.principled("RBC", (0.62, 0.03, 0.03), rough=0.3, sss=0.6, sss_radius=(1, 0.2, 0.1), sss_scale=0.03, coat=0.6)
    rng = random.Random(12)
    for i in range(130):
        t = rbc_obj(0.075)
        t.name = f"RBC{i}"
        C.assign(t, rbc)
        C.smooth(t)
        rr = R * 0.85 * math.sqrt(rng.uniform(0.05, 1))
        an = rng.uniform(0, 2 * math.pi)
        y, z = rr * math.cos(an), rr * math.sin(an)
        x0 = rng.uniform(-2, 7)
        sp = rng.uniform(0.035, 0.05)
        t.rotation_euler = (rng.uniform(0, 3), rng.uniform(0, 3), 0)
        t.location = (x0, y, z)
        t.keyframe_insert("location", frame=a)
        t.keyframe_insert("rotation_euler", frame=a)
        t.location = (x0 + sp * (b - a), y, z)
        t.rotation_euler = (t.rotation_euler[0] + rng.uniform(-2, 2), t.rotation_euler[1] + rng.uniform(-2, 2), 0)
        t.keyframe_insert("location", frame=b)
        t.keyframe_insert("rotation_euler", frame=b)
        _linear(t)
    # zahar bulutlari: devordan kirib keladi va kengayadi (yarim shaffof emissiya)
    vm = bpy.data.materials.new("VenomCloud")
    vm.use_nodes = True
    nt = vm.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.7, 1.0, 0.15, 1)
    em.inputs["Strength"].default_value = 5
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.6
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(math_node(nt, "SUBTRACT", 1.0, lw.outputs["Facing"]), mix.inputs["Fac"])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    for i in range(14):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=1)
        d = bpy.context.object
        d.name = f"Cloud{i}"
        C.assign(d, vm)
        C.smooth(d)
        C.displace(d, "CLOUDS", size=0.4, strength=0.3, coords="LOCAL")
        x = 0.4 + i * 0.35 + rng.uniform(-0.1, 0.1)
        an = rng.uniform(0, 2 * math.pi)
        p0 = Vector((x, R * 0.95 * math.cos(an), R * 0.95 * math.sin(an)))
        p1 = Vector((x + 0.6, R * 0.3 * math.cos(an), R * 0.3 * math.sin(an)))
        t0 = a + i * 3
        d.scale = (0.001,) * 3
        d.location = p0
        d.keyframe_insert("scale", frame=t0)
        d.keyframe_insert("location", frame=t0)
        s = rng.uniform(0.08, 0.14)
        d.scale = (s, s, s)
        d.location = p1
        d.keyframe_insert("scale", frame=t0 + 30)
        d.keyframe_insert("location", frame=t0 + 30)
    for i in range(6):
        l = C.point_light(f"VL{i}", (i * 1.2 - 1, 0, 0.1), 3.0, color=(1, 0.5, 0.4), radius=0.1)
        l.visible_camera = False
    l = C.point_light("Head", (0, 0, 0), 2.0, color=(1, 0.8, 0.7), radius=0.05)
    l.visible_camera = False
    cl = l.constraints.new("COPY_LOCATION")
    focus_cam_v = C.camera(lens=24, fstop=2.8)
    focus_cam_v.data.clip_start = 0.01
    cl.target = focus_cam_v
    tgt = C.cam_path(focus_cam_v, [(a, Vector((-1.0, 0.05, -0.04))), (b, Vector((1.2, -0.03, 0.05)))],
                     [(a, Vector((1.0, 0.0, 0.0))), (b, Vector((3.4, 0.05, 0.0)))], handheld=0.01, seed=12)
    focus_cam_v.data.dof.focus_object = tgt
    focus_cam_v.data.dof.focus_distance = 1.5
    focus_cam_v.data.dof.focus_object = None
    focus_cam_v.data.dof.focus_distance = 1.2
    bpy.context.scene.view_settings.exposure = 0.3


# =====================================================================  2-kadr: BOG'dagi Megan
def grass_patch(center, sx, sy, n, seed=1, hmin=0.05, hmax=0.16):
    """Bitta mesh'dagi o't barglari (zarracha hair o'rniga: hair o't renderni qoraytirdi)."""
    rng = random.Random(seed)
    bm = bmesh.new()
    for i in range(n):
        x = center.x + rng.uniform(-sx / 2, sx / 2)
        y = center.y + rng.uniform(-sy / 2, sy / 2)
        L = rng.uniform(hmin, hmax)
        ang = rng.uniform(0, 2 * math.pi)
        lean = rng.uniform(0.1, 0.6)
        w0 = rng.uniform(0.003, 0.006)
        d = Vector((math.cos(ang), math.sin(ang), 0))
        side = Vector((-math.sin(ang), math.cos(ang), 0))
        vs = []
        for k in range(4):
            t = k / 3
            c = Vector((x, y, L * t)) + d * lean * L * t * t
            w = w0 * (1 - t) + 0.0003
            vs.append((bm.verts.new(c - side * w), bm.verts.new(c + side * w)))
        for k in range(3):
            bm.faces.new((vs[k][0], vs[k][1], vs[k + 1][1], vs[k + 1][0]))
    gm = C.principled("GrassBlade", (0.13, 0.3, 0.06), rough=0.5, sss=0.2, sss_radius=(0.4, 1, 0.3), sss_scale=0.02)
    C.add_noise_color(gm, (0.1, 0.26, 0.04), (0.32, 0.4, 0.1), scale=1.5, bump=0)
    o = obj_from_bm("Grass", bm, gm)
    C.smooth(o)
    return o


def garden_world():
    C.world_hdri(HDRI, 1.2, rot=0.6)
    bpy.ops.mesh.primitive_plane_add(size=1)
    g = bpy.context.object
    g.name = "Lawn"
    g.scale = (40, 40, 1)
    m = C.pbr_texture("Lawn", f"{A}/ph/aerial_grass_rock", scale=14)
    C.assign(g, m)
    grass_patch(Vector((0, 0.3, 0)), 4.5, 3.5, 9000, seed=1)
    # skameyka va o'simliklar
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=BK("e437c852_d.glb"))
    new = [o for o in bpy.data.objects if o not in before]
    top = [o for o in new if o.parent is None]
    bench = C.link(bpy.data.objects.new("BenchRoot", None))
    for o in top:
        o.parent = bench
    bench.location = (0.2, 1.6, 0)
    bench.rotation_euler = (0, 0, 0)
    for i, (x, y) in enumerate(((-1.4, 1.9), (1.6, 2.2), (-2.3, 3.5))):
        b = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=f"{A}/ph/potted_plant_01/potted_plant_01.gltf")
        for o in [o for o in bpy.data.objects if o not in b and o.parent is None]:
            o.location = (x, y, 0)
            o.scale = (1.6, 1.6, 1.6)
    # ko'p butalar fon uchun (yashil sferalar, xira DOF da ko'rinadi)
    bush = C.principled("Bush", (0.1, 0.25, 0.05), rough=0.7, sss=0.2, sss_scale=0.05)
    C.add_noise_color(bush, (0.08, 0.22, 0.04), (0.2, 0.35, 0.08), scale=8, bump=1.0, bump_scale=30)
    rng = random.Random(4)
    for i in range(14):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=1)
        o = bpy.context.object
        s = rng.uniform(0.6, 1.3)
        o.location = (rng.uniform(-6, 6), rng.uniform(4.5, 8), s * 0.6)
        o.scale = (s * 1.3, s, s)
        C.displace(o, "CLOUDS", size=0.35, strength=0.35)
        C.assign(o, bush)
    sun = bpy.data.lights.new("Sun", "SUN")
    sun.energy = 3.5
    sun.angle = math.radians(2)
    so = C.link(bpy.data.objects.new("Sun", sun))
    so.rotation_euler = (math.radians(45), math.radians(15), math.radians(-35))


def shot02(a, b):
    garden_world()
    root, arm, meshes = M.import_character(MX("char", "Megan.fbx"), "Megan")
    root.location = (0, 0.4, 0)
    root.rotation_euler = (0, 0, 0)          # -Y (kameraga) qaraydi
    anims = [("Breathing_Idle", a - 60, 1.0, 0, 6), ("Hit_Reaction_4", 46, 0.9, 3, 4), ("Look_Around_2", 62, 1.0, 6, 0)]
    for name, st_, sp, bi, bo in anims:
        act = M.load_action_path(MX("anim", name + ".fbx"))
        s = M.apply_action(arm, act, start=st_, speed=sp)
        s.use_auto_blend = False
        s.blend_in = bi
        s.blend_out = bo
        s.extrapolation = "HOLD_FORWARD"
        bpy.context.scene.render.fps = 24
    for m in meshes:
        if m.name.endswith("_Body"):
            pass
    sc = bpy.context.scene
    head = M.bone_head_world(arm, "mixamorig:Head", a + 30)
    c = C.camera(lens=16, fstop=2.8)
    tgt = C.cam_path(c, [(a, Vector((-1.2, -1.2, 0.25))), (b, Vector((-0.55, -1.0, 0.35)))],
                     [(a, Vector((0.0, 0.4, 1.05))), (b, Vector((0.0, 0.4, 1.2)))], handheld=0.008, seed=2)
    c.data.dof.focus_object = tgt
    cam_kick(c, 47, 0.02)


# =====================================================================  build
MACRO_EXPOSURE = {}


def build(shot):
    C.setup_render(576, 1024, samples=10)
    sc = bpy.context.scene
    sc.render.use_persistent_data = False
    sc.render.motion_blur_position = "START"
    a, b = SHOTS[shot]
    globals()[f"shot{shot:02d}"](a, b)
    sc.frame_start, sc.frame_end = a, b
    sc.render.fps = 24
    return sc
