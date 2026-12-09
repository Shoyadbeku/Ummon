"""Oshxona sahnasi: BlenderKit oshxona + muzlatkich, Poly Haven rekvizitlari, Megan, piyoz va pichoq.

Koordinatalar: oshxona orqa devori +Y da, old tomoni -Y (y≈-0.34), stol usti z≈0.935.
Kesish taxtasi markazi BOARD, Megan unga qarab (+Y) turadi.
"""
import math
import os

import bpy
from mathutils import Matrix, Vector

import common as C
import mixchar as M

PH = lambda *p: os.path.join(C.ASSETS, "ph", *p)
MX = lambda *p: os.path.join(C.ASSETS, "mixamo", *p)
BK = lambda *p: os.path.join(C.ASSETS, "bk", *p)

TOP = 0.935                      # stol usti balandligi
BOARD = Vector((0.42, -0.12, TOP))
ONION = BOARD + Vector((0.0, -0.01, 0.037))   # piyoz tagi (taxta ustida)
FRIDGE = Vector((2.25, -0.05, 0.0))


def import_gltf(path, loc=(0, 0, 0), rot_z=0.0, scale=1.0, name=None):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    root = C.link(bpy.data.objects.new(name or (os.path.basename(path) + "_root"), None))
    for o in new:
        if o.parent is None:
            o.parent = root
    root.location = loc
    root.rotation_euler[2] = rot_z
    root.scale = (scale,) * 3
    return root, new


# ------------------------------------------------------------------ xona
def build_room(fridge_door=True):
    C.world_hdri(PH("hdri", "kloofendal_48d_partly_cloudy_puresky.hdr"), strength=0.6, rot=2.0)
    import_gltf(BK("984fd8f8_d.glb"), name="Kitchen")

    bpy.ops.mesh.primitive_plane_add(size=14, location=(0, -2, 0))
    floor = bpy.context.object
    floor.name = "Floor"
    C.assign(floor, C.pbr_texture("WoodFloor", PH("tex", "wood_floor"), scale=4.0, rough_mult=0.8))

    tiles = C.pbr_texture("Tiles", PH("tex", "long_white_tiles"), scale=3.0)
    plaster = C.principled("Plaster", (0.78, 0.74, 0.68), rough=0.85)
    C.add_noise_color(plaster, (0.8, 0.76, 0.7), (0.72, 0.68, 0.62), scale=3, bump=0.05)

    def wall(name, loc, rot, sx, sy, mat):
        bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
        w = bpy.context.object
        w.name = name
        w.scale = (sx, sy, 1)
        C.assign(w, mat)
        return w
    # orqa devor (oshxona orqasida), o'ng devor, chap devor derazali, old devor, ship
    wall("WallBack", (0, 0.31, 1.6), (math.pi / 2, 0, 0), 8, 3.2, tiles)
    wall("WallRight", (3.2, -2, 1.6), (math.pi / 2, 0, math.pi / 2), 5, 3.2, plaster)
    wall("WallFront", (0, -4.4, 1.6), (math.pi / 2, 0, 0), 8, 3.2, plaster)
    # chap devor: deraza o'rni (y -2.6..-1.0, z 0.9..2.3) ochiq
    for nm, loc, sc in [("WL1", (-2.6, -0.8, 1.6), (2.2, 3.2)), ("WL2", (-2.6, -3.5, 1.6), (1.8, 3.2)),
                        ("WL3", (-2.6, -1.8, 0.45), (1.6, 0.9)), ("WL4", (-2.6, -1.8, 2.75), (1.6, 0.9))]:
        wall(nm, loc, (math.pi / 2, 0, math.pi / 2), *sc, plaster)
    wall("Ceiling", (0, -2, 3.2), (0, 0, 0), 8, 5, C.principled("Ceil", (0.9, 0.88, 0.85), 0.9))

    # rekvizitlar
    import_gltf(PH("models", "wooden_bowl_01", "wooden_bowl_01.gltf"), loc=(-0.25, 0.0, TOP))
    import_gltf(PH("models", "vintage_electric_kettle", "vintage_electric_kettle.gltf"),
                loc=(-0.85, 0.05, TOP), rot_z=0.5)
    import_gltf(PH("models", "potted_plant_01", "potted_plant_01.gltf"), loc=(-2.1, -0.9, 0), scale=1.4)
    import_gltf(PH("models", "wooden_cutting_board", "wooden_cutting_board.gltf"),
                loc=BOARD - Vector((0, 0, 0.0)), rot_z=0.0)
    # piyozlar idishda
    for i, (dx, dy, rz) in enumerate([(-0.04, 0.02, 0.3), (0.05, -0.03, 1.4), (0.0, 0.06, 2.2)]):
        import_gltf(PH("models", "yellow_onion", "yellow_onion.gltf"),
                    loc=(-0.25 + dx, 0.0 + dy, TOP + 0.02 + 0.01 * i), rot_z=rz, name=f"BowlOnion{i}")

    # yorug'lik: derazadan iliq kunduzgi yorug'lik + quyosh, shipdan yumshoq, orqadan rim
    wl = C.area_light("Window", (-2.55, -1.8, 1.6), (0, math.radians(-90), 0), 1.6, 900,
                      color=(1.0, 0.95, 0.88), size_y=1.4)
    wl.visible_camera = False     # orqa tomoni kamerada qora ko'rinadi
    sun = bpy.data.lights.new("Sun", "SUN")
    sun.energy = 3.0
    sun.angle = math.radians(3)
    sun.color = (1.0, 0.9, 0.75)
    so = C.link(bpy.data.objects.new("Sun", sun))
    so.rotation_euler = (math.radians(60), 0, math.radians(-70))
    C.area_light("Ceil", (0.3, -1.2, 3.1), (0, 0, 0), 2.5, 350, color=(1.0, 0.94, 0.86))
    C.area_light("UnderCab", (-0.5, 0.0, 1.45), (0, 0, 0), 2.6, 60, color=(1.0, 0.85, 0.65), size_y=0.15)
    for o in bpy.data.objects:
        if o.type == "LIGHT":
            o.visible_camera = False
    if fridge_door is not None:
        add_fridge()
    return floor


# ------------------------------------------------------------------ muzlatkich
def add_fridge():
    """Modern refrigerator (1d8e72d5): yagona mesh -> o'ng eshikni vertexlar bo'yicha ajratamiz."""
    root, new = import_gltf(BK("1d8e72d5_d.glb"), loc=FRIDGE, rot_z=0.0, name="Fridge")
    for o in new:
        if o.name.startswith(("logo", "cord", "plug", "controls")):
            bpy.data.objects.remove(o, do_unlink=True)
    body = next(o for o in bpy.data.objects if o.name == "Modern refrigerator")
    # O'ng eshik: old yuza (y < -0.43) va x > -0.035 (eshiklar orasidagi tirqish)
    me = body.data
    import bmesh
    bpy.context.view_layer.objects.active = body
    for o in bpy.context.selected_objects:
        o.select_set(False)
    body.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="DESELECT")
    bpy.ops.object.mode_set(mode="OBJECT")
    for p in me.polygons:
        c = p.center
        p.select = c.y < -0.425 and c.x > -0.03
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.separate(type="SELECTED")
    bpy.ops.object.mode_set(mode="OBJECT")
    door = next(o for o in bpy.context.selected_objects if o != body)
    door.name = "FridgeDoor"
    # Eshik o'qi: o'ng chekka (x=0.49, y=-0.47) atrofida aylanadi
    hinge = C.link(bpy.data.objects.new("FridgeHinge", None))
    hinge.parent = body.parent
    hinge.location = (0.485, -0.45, 0)
    mw = door.matrix_world.copy()
    door.parent = hinge
    door.matrix_world = mw
    # ichki qism: oq plastik quti, shisha javonlar, sovuq chiroq
    inner = C.principled("FridgeIn", (0.92, 0.94, 0.96), rough=0.35)
    glass = C.principled("ShelfGlass", (0.85, 0.95, 1.0), rough=0.05, transmission=1.0, ior=1.45)
    bpy.ops.mesh.primitive_cube_add(size=1)
    box = bpy.context.object
    box.name = "FridgeInside"
    box.parent = body.parent
    box.location = (0.24, -0.02, 0.92)
    box.scale = (0.46, 0.8, 1.5)
    box.modifiers.new("Solid", "SOLIDIFY").thickness = 0.02
    C.assign(box, inner)
    # oldingi yuzani olib tashlash (eshik tomoni ochiq)
    bm = bmesh.new()
    bm.from_mesh(box.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.y < -0.9], context="FACES")
    bm.to_mesh(box.data)
    bm.free()
    for z in (0.55, 0.95, 1.3):
        bpy.ops.mesh.primitive_cube_add(size=1)
        s = bpy.context.object
        s.name = f"Shelf{z}"
        s.parent = body.parent
        s.location = (0.24, -0.04, z)
        s.scale = (0.44, 0.74, 0.008)
        C.assign(s, glass)
    # javonlardagi mahsulotlar: olma, limon, kivi, sut shishasi, idishlar
    items = [("food_apple_01", (0.1, 0.05, 0.555), 1.0), ("food_apple_01", (0.17, 0.12, 0.555), 1.0),
             ("lemon", (0.38, 0.1, 0.555), 1.0)]
    for nm, p, s in items:
        r, _ = import_gltf(PH("models", nm, nm + ".gltf"), scale=s)
        r.parent = body.parent
        r.location = p
    milk = C.principled("Milk", (0.95, 0.95, 0.93), rough=0.3, sss=0.3, sss_radius=(1, 1, 1), sss_scale=0.01)
    jar = C.principled("Jam", (0.5, 0.04, 0.06), rough=0.1, transmission=0.6)
    lid = C.principled("Lid", (0.8, 0.1, 0.1), rough=0.3)
    for p, r, h, mat in [((0.08, 0.22, 0.955), 0.035, 0.24, milk), ((0.4, 0.2, 0.955), 0.04, 0.09, jar),
                         ((0.36, 0.22, 0.555), 0.03, 0.2, milk)]:
        bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, vertices=32)
        c = bpy.context.object
        c.parent = body.parent
        c.location = (p[0], p[1], p[2] + h / 2)
        C.assign(c, mat)
        C.smooth(c)
        bpy.ops.mesh.primitive_cylinder_add(radius=r * 0.75, depth=0.02, vertices=32)
        l = bpy.context.object
        l.parent = body.parent
        l.location = (p[0], p[1], p[2] + h + 0.01)
        C.assign(l, lid)
    lamp = C.point_light("FridgeLamp", (0, 0, 0), 25, color=(0.85, 0.93, 1.0), radius=0.05)
    lamp.parent = body.parent
    lamp.location = (0.24, 0.25, 1.42)
    return body, door, hinge


def open_fridge(hinge, keys):
    """keys: [(kadr, burchak_gradus)] — eshik tashqariga (soat yo'nalishi bo'yicha) ochiladi."""
    for f, a in keys:
        hinge.rotation_euler[2] = -math.radians(a)
        hinge.keyframe_insert("rotation_euler", index=2, frame=f)


# ------------------------------------------------------------------ Megan
def add_megan(anims, loc, rot_z):
    root, arm, meshes = M.import_character(MX("char", "Megan.fbx"), "Megan")
    root.location = loc
    root.rotation_euler[2] = rot_z
    cache = {}
    for name, start, speed, extrap, bin_, bout in anims:
        if name not in cache:
            cache[name] = M.load_action_path(MX("anim", name + ".fbx"))
        s = M.apply_action(arm, cache[name], start=start, speed=speed)
        s.use_auto_blend = False
        s.extrapolation = extrap
        s.blend_in = bin_
        s.blend_out = bout
    return root, arm, meshes


def hand_ik(arm, side, target, pole, influence_keys=None, rot=True):
    """Qo'lni IK bilan nishon (Empty) ga yo'naltiradi. side: "Right"/"Left".
    pole — tirsak yo'nalishi uchun nuqta (dunyo koordinatasi)."""
    pb = arm.pose.bones[f"mixamorig:{side}ForeArm"]
    po = C.link(bpy.data.objects.new(f"{side}Pole", None))
    po.location = pole
    c = pb.constraints.new("IK")
    c.target = target
    c.pole_target = po
    c.pole_angle = math.radians(-90 if side == "Right" else -90)
    c.chain_count = 2
    c.use_tail = True
    if influence_keys:
        for f, v in influence_keys:
            c.influence = v
            c.keyframe_insert("influence", frame=f)
    if not rot:
        return c
    # kaft nishon yo'nalishiga
    hb = arm.pose.bones[f"mixamorig:{side}Hand"]
    cr = hb.constraints.new("COPY_ROTATION")
    cr.target = target
    cr.mix_mode = "REPLACE"
    if influence_keys:
        for f, v in influence_keys:
            cr.influence = v
            cr.keyframe_insert("influence", frame=f)
    return c


def chop_target(name, base, start, end, period=8, lift=0.07, rot=(0, 0, 0)):
    """Pichoq ushlagan qo'l nishoni: base ustida yuqori-past (kesish ritmi), biroz oldinga siljib boradi."""
    t = C.link(bpy.data.objects.new(name, None))
    t.rotation_euler = rot
    f = start
    k = 0
    while f <= end:
        p = Vector(base) + Vector((0, -0.004 * k, 0))
        for df, dz in ((0, lift), (period * 0.55, 0.0), (period * 0.7, 0.004), (period, lift)):
            t.location = p + Vector((0, 0, dz))
            t.keyframe_insert("location", frame=f + df)
        f += period
        k += 1
    return t


# ------------------------------------------------------------------ piyoz va pichoq
def onion_flesh_mat(cold=0.0):
    """Kesim yuzasi: konsentrik qatlamlar (RINGS), nam, yarim shaffof (SSS)."""
    m = C.principled("OnionFlesh", (0.95, 0.93, 0.8), rough=0.18, sss=0.35,
                     sss_radius=(1.0, 0.95, 0.6), sss_scale=0.004, coat=0.6)
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.wave_type = "RINGS"
    wv.rings_direction = "SPHERICAL"
    wv.inputs["Scale"].default_value = 55.0
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Location"].default_value = (0, 0, -0.03)   # qatlamlar markazi piyoz tagiga yaqin
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    wv.inputs["Distortion"].default_value = 1.2
    wv.inputs["Detail"].default_value = 2.0
    nt.links.new(mp.outputs["Vector"], wv.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    e = ramp.color_ramp.elements
    e[0].position, e[1].position = 0.0, 0.25
    e[0].color = (0.75, 0.72, 0.45, 1)
    e[1].color = (0.97, 0.95, 0.85, 1)
    if cold:
        e[1].color = (0.9, 0.95, 1.0, 1)
    nt.links.new(wv.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], p.inputs["Base Color"])
    b = nt.nodes.new("ShaderNodeBump")
    b.inputs["Strength"].default_value = 0.25
    nt.links.new(wv.outputs["Fac"], b.inputs["Height"])
    nt.links.new(b.outputs["Normal"], p.inputs["Normal"])
    return m


def cut_onion(name, loc, rot_z=0.0, gap=0.0, frost=0.0):
    """Poly Haven piyozini o'rtadan ikkiga bo'lamiz (Boolean), kesim yuzasiga qatlamli material.
    Ikki yarmi X bo'ylab gap/2 ga uzoqlashadi. Qaytaradi: (yarim_a, yarim_b, ildiz)"""
    holder = C.link(bpy.data.objects.new(name, None))
    holder.location = loc
    holder.rotation_euler[2] = rot_z
    flesh = onion_flesh_mat(cold=frost)
    halves = []
    for side in (-1, 1):
        root, new = import_gltf(PH("models", "yellow_onion", "yellow_onion.gltf"), name=f"{name}_{side}")
        ob = next(o for o in new if o.type == "MESH")
        ob.data = ob.data.copy()
        bpy.ops.mesh.primitive_cube_add(size=0.3)
        cutter = bpy.context.object
        cutter.location = (side * -0.15, 0, 0.045)
        C.assign(cutter, flesh)
        cutter.hide_render = True
        cutter.hide_viewport = True
        mod = ob.modifiers.new("Cut", "BOOLEAN")
        mod.operation = "DIFFERENCE"
        mod.object = cutter
        mod.solver = "EXACT"
        mod.material_mode = "TRANSFER"
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.modifier_apply(modifier="Cut")
        bpy.data.objects.remove(cutter, do_unlink=True)
        root.parent = holder
        root["side"] = side
        root.location = (0, 0, 0)
        halves.append(root)
        if frost:
            for s in ob.material_slots:
                if s.material and s.material.name.startswith("yellow_onion"):
                    _frostify(s.material, frost)
    for h in halves:
        split(h, None, gap)
    return halves[0], halves[1], holder


def split(half, frame, gap=0.01, dur=5):
    """Yarim piyozni yotqizish: kesim yuzasi yuqoriga qaraydi. frame=None -> darhol."""
    side = half["side"]
    end = (0, side * math.radians(90), 0), (side * gap / 2, 0, 0.041)
    if frame is None:
        half.rotation_euler, half.location = end
        return
    half.rotation_euler, half.location = (0, 0, 0), (0, 0, 0)
    half.keyframe_insert("rotation_euler", frame=frame)
    half.keyframe_insert("location", frame=frame)
    half.rotation_euler, half.location = end
    half.keyframe_insert("rotation_euler", frame=frame + dur)
    half.keyframe_insert("location", frame=frame + dur)


def _frostify(mat, amt):
    p = mat.node_tree.nodes.get("Principled BSDF")
    if p:
        p.inputs["Coat Weight"].default_value = 0.6 * amt
        p.inputs["Coat Tint"].default_value = (0.85, 0.93, 1.0, 1)


def whole_onion(name, loc, rot_z=0.0):
    root, _ = import_gltf(PH("models", "yellow_onion", "yellow_onion.gltf"), loc=loc, rot_z=rot_z, name=name)
    return root


def chef_knife(name="Knife"):
    """Oshpaz pichog'i: tig' (po'lat) + qora tutqich. Uchi -X, tutqich +X, tig' qirrasi pastda (z=0)."""
    import bmesh
    me = bpy.data.meshes.new(name + "Blade")
    bm = bmesh.new()
    L, H, T = 0.2, 0.045, 0.0022
    prof = []
    for i in range(21):
        t = i / 20
        x = -L * t
        top = H * (1 - t ** 3) * 0.95 + 0.002
        bot = 0.012 * (t ** 2.2) * 1.4
        prof.append((x, bot, top))
    vs = []
    for x, b, t in prof:
        row = [bm.verts.new((x, -T * 0.05, b)), bm.verts.new((x, -T / 2, t)),
               bm.verts.new((x, T / 2, t)), bm.verts.new((x, T * 0.05, b))]
        vs.append(row)
    for a, b in zip(vs, vs[1:]):
        for k in range(4):
            bm.faces.new((a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]))
    bm.faces.new(vs[0][::-1])
    bm.to_mesh(me)
    bm.free()
    blade = C.link(bpy.data.objects.new(name, me))
    steel = C.principled("Steel", (0.85, 0.86, 0.88), rough=0.12)
    steel.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 1.0
    C.add_noise_color(steel, (0.8, 0.81, 0.83), (0.9, 0.9, 0.92), scale=40, bump=0.02)
    C.assign(blade, steel)
    C.smooth(blade)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.012, depth=0.12, vertices=24)
    h = bpy.context.object
    h.name = name + "Handle"
    h.rotation_euler = (0, math.radians(90), 0)
    h.location = (0.065, 0, 0.028)
    h.scale = (1.15, 0.75, 1)
    C.assign(h, C.principled("HandleMat", (0.02, 0.02, 0.022), rough=0.35))
    C.smooth(h)
    h.parent = blade
    return blade
