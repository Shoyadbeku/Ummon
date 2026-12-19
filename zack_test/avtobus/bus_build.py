# Protsedural shahar avtobusi (12 m, oq + moviy chiziq): Neoplan (BlenderKit a30c8001) yaqin plan uchun yaramadi —
# old oyna shaffof emas, "baked" teksturalar shovqinli, ichi bo'sh. Bu avtobusda shisha derazalar, salon (o'rindiqlar,
# tutqichlar, shift chiroqlari), haydovchi kabinasi (o'rindiq, rul, panel), eshiklar, ko'zgular bor.
# Koordinatalar (avtobus mahalliy): old +Y, haydovchi chapda (x<0), eshiklar o'ngda (x>0), g'ildirak pastida z=0.
import bpy, math
from mathutils import Vector
R = math.radians
L, W, H = 12.0, 2.55, 3.12
Z0 = 0.34                                  # kuzov pasti
AX_F, AX_R = 3.55, -2.45                   # o'qlar
DRIVER_SEAT_HIPS = Vector((-0.72, 4.98, 1.12))
DRIVER_HANDS = DRIVER_SEAT_HIPS + Vector((0.03, 0.27, 0.36))
DOOR_F = (4.45, 5.65)                      # old eshik (y oralig'i)
DOOR_M = (-0.75, 0.55)                     # o'rta eshik

def _mat(name, col, rough=0.5, metal=0.0, emit=0.0, alpha=1.0, coat=0.0, spec=0.5, emit_col=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal; b.inputs["Alpha"].default_value = alpha
    b.inputs["Coat Weight"].default_value = coat; b.inputs["Specular IOR Level"].default_value = spec
    if emit:
        b.inputs["Emission Color"].default_value = (*(emit_col or col), 1); b.inputs["Emission Strength"].default_value = emit
    return m

def _box(name, size, loc, m, parent, rot=(0, 0, 0), bevel=0.0, seg=3):
    bpy.ops.mesh.primitive_cube_add(location=(0, 0, 0)); o = bpy.context.object
    o.name = name; o.scale = [s / 2 for s in size]; bpy.ops.object.transform_apply(scale=True)
    o.location = loc; o.rotation_euler = [R(a) for a in rot]
    if m: o.data.materials.append(m)
    if bevel:
        bv = o.modifiers.new("bv", "BEVEL"); bv.width = bevel; bv.segments = seg; bv.limit_method = "ANGLE"
        for p in o.data.polygons: p.use_smooth = True
        o.modifiers.new("wn", "WEIGHTED_NORMAL")
    o.parent = parent
    return o

def _cyl(name, r, depth, loc, m, parent, rot=(0, 0, 0), verts=32):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=(0, 0, 0))
    o = bpy.context.object; o.name = name
    if m: o.data.materials.append(m)
    o.location = loc; o.rotation_euler = [R(a) for a in rot]
    for p in o.data.polygons: p.use_smooth = True
    ed = o.modifiers.new("es", "EDGE_SPLIT"); ed.split_angle = R(40)
    o.parent = parent
    return o

def build_bus(name="BUS", body_col=(0.86, 0.87, 0.87), accent=(0.0, 0.32, 0.5), route="42", seat_z=0.95):
    sc = bpy.context.scene
    root = bpy.data.objects.new(name, None); sc.collection.objects.link(root)
    paint = _mat("bus_paint", body_col, 0.28, coat=0.6)
    acc = _mat("bus_accent", accent, 0.3, coat=0.5)
    black = _mat("bus_black", (0.02, 0.02, 0.022), 0.45)
    rubber = _mat("bus_rubber", (0.015, 0.015, 0.015), 0.85)
    chrome = _mat("bus_rim", (0.75, 0.75, 0.76), 0.25, metal=1.0)
    glass = _mat("bus_glass", (0.015, 0.02, 0.025), 0.02, alpha=0.3, spec=0.6)
    glass_door = _mat("bus_glass_door", (0.02, 0.025, 0.03), 0.02, alpha=0.3, spec=1.0)
    floor_m = _mat("bus_floor", (0.12, 0.12, 0.13), 0.8)
    seat_m = _mat("bus_seat", (0.04, 0.12, 0.32), 0.85)
    pole_m = _mat("bus_pole", (0.95, 0.7, 0.05), 0.3, coat=0.5)
    wall_in = _mat("bus_inner", (0.7, 0.72, 0.74), 0.6)
    ceil_l = _mat("bus_ceil_light", (1.0, 0.97, 0.9), emit=4.0)
    head_m = _mat("bus_headlight", (1.0, 0.98, 0.95), 0.05, emit=6.0)
    tail_m = _mat("bus_tail", (1.0, 0.03, 0.02), 0.2, emit=3.0)
    sign_m = _mat("bus_sign", (1.0, 0.45, 0.02), 0.3, emit=5.0)
    ind_m = _mat("bus_indicator", (1.0, 0.5, 0.05), 0.2, emit=1.5)
    mir_m = _mat("bus_mirror", (0.95, 0.95, 0.95), 0.01, metal=1.0)
    dash_m = _mat("bus_dash", (0.04, 0.04, 0.045), 0.6)

    # --- kuzov: bevel + ichi bo'sh + derazalar/eshiklar/g'ildirak o'yiqlari (boolean) ---
    body = _box("bus_body", (W, L, H - Z0), (0, 0, Z0 + (H - Z0) / 2), paint, root, bevel=0.13, seg=4)
    cutters = []
    def cutter(size, loc, rot=(0, 0, 0), cylr=None):
        if cylr:
            c = _cyl("cut", cylr, size, loc, None, root, rot=rot, verts=48)
        else:
            c = _box("cut", size, loc, None, root, rot=rot)
        c.hide_render = True; c.hide_viewport = True; c.display_type = "BOUNDS"
        md = body.modifiers.new("b", "BOOLEAN"); md.object = c; md.operation = "DIFFERENCE"; md.solver = "EXACT"
        cutters.append(c); return c
    cutter((W - 0.1, L - 0.1, H - Z0 - 0.1), (0, 0, Z0 + (H - Z0) / 2))                      # ichi bo'sh
    cutter((W + 0.4, 10.3, 1.42), (0, -0.55, 2.06))                                          # yon derazalar
    cutter((2.3, 0.6, 1.95), (0, L / 2, 1.92))                                               # old oyna
    cutter((1.9, 0.6, 0.9), (0, -L / 2, 2.25))                                               # orqa oyna
    for y0, y1 in (DOOR_F, DOOR_M):
        cutter((0.6, y1 - y0, 2.4), (W / 2, (y0 + y1) / 2, Z0 + 1.2 + 0.08))               # eshiklar
    for ay in (AX_F, AX_R):
        cutter(W + 0.6, (0, ay, 0.5), rot=(0, 90, 0), cylr=0.6)                              # g'ildirak o'yiqlari
    # bevel boolean'dan keyin qolmasin: modifikatorlar tartibi (bevel -> boolean)
    wn = body.modifiers.get("wn")
    if wn: body.modifiers.remove(wn); body.modifiers.new("wn", "WEIGHTED_NORMAL")

    # --- oynalar ---
    for sx in (-1, 1):
        _box("bus_sideglass", (0.02, 10.3, 1.42), (sx * (W / 2 - 0.05), -0.55, 2.06), glass, root)
        for k in range(9):                                                                   # ustunchalar
            y = -5.65 + k * (10.3 / 8)
            if sx > 0 and any(a - 0.1 < y < b + 0.1 for a, b in (DOOR_F, DOOR_M)): continue
            _box("bus_pillar", (0.05, 0.09, 1.42), (sx * (W / 2 - 0.02), y, 2.06), black, root)
        _box("bus_win_top", (0.04, 10.3, 0.07), (sx * (W / 2 - 0.02), -0.55, 2.78), black, root)
        _box("bus_win_bot", (0.04, 10.3, 0.07), (sx * (W / 2 - 0.02), -0.55, 1.34), black, root)
        _box("bus_stripe", (0.012, L - 0.7, 0.16), (sx * (W / 2 + 0.003), -0.2, 1.08), acc, root)
        _box("bus_skirt", (0.012, L - 0.5, 0.2), (sx * (W / 2 + 0.003), 0.0, Z0 + 0.12), black, root)
        _box("bus_ind", (0.02, 0.18, 0.05), (sx * (W / 2 + 0.006), 4.7, 0.75), ind_m, root)
    _box("bus_windshield", (2.3, 0.02, 1.95), (0, L / 2 - 0.06, 1.92), glass, root)
    _box("bus_rearglass", (1.9, 0.02, 0.9), (0, -L / 2 + 0.05, 2.25), glass, root)
    # eshiklar (shisha tabaqalar + rama)
    for y0, y1 in (DOOR_F, DOOR_M):
        yc, dw = (y0 + y1) / 2, (y1 - y0)
        for s in (-1, 1):
            _box("bus_doorglass", (0.02, dw / 2 - 0.08, 2.2), (W / 2 - 0.04, yc + s * dw / 4, Z0 + 1.25), glass_door, root)
            _box("bus_doorframe", (0.04, 0.05, 2.3), (W / 2 - 0.02, yc + s * (dw / 2 - 0.03), Z0 + 1.25), black, root)
        _box("bus_doormid", (0.04, 0.06, 2.3), (W / 2 - 0.02, yc, Z0 + 1.25), black, root)
        _box("bus_doortop", (0.04, dw, 0.07), (W / 2 - 0.02, yc, Z0 + 2.38), black, root)
    # --- old / orqa detallari ---
    _box("bus_bumper", (W - 0.05, 0.22, 0.38), (0, L / 2 - 0.02, 0.55), black, root, bevel=0.05)
    _box("bus_grille", (1.4, 0.05, 0.22), (0, L / 2 + 0.005, 0.86), black, root)
    for sx in (-1, 1):
        _box("bus_head", (0.42, 0.06, 0.14), (sx * 0.88, L / 2 + 0.01, 0.92), head_m, root, bevel=0.03)
        _box("bus_drl", (0.5, 0.04, 0.025), (sx * 0.88, L / 2 + 0.02, 1.02), head_m, root)
        _box("bus_tail", (0.12, 0.05, 0.75), (sx * 1.08, -L / 2 - 0.01, 1.15), tail_m, root)
    _box("bus_sign_bg", (1.7, 0.04, 0.3), (0, L / 2 - 0.1, 2.72), black, root)
    bpy.ops.object.text_add(location=(0, 0, 0)); t = bpy.context.object; t.name = "bus_route"
    t.data.body = route; t.data.align_x = "CENTER"; t.data.align_y = "CENTER"; t.data.size = 0.22; t.data.extrude = 0.005
    t.data.materials.append(sign_m); t.parent = root
    t.location = (0.55, L / 2 - 0.075, 2.72); t.rotation_euler = (R(90), 0, R(180))
    _box("bus_sign_bar", (0.9, 0.01, 0.08), (-0.2, L / 2 - 0.075, 2.72), sign_m, root)
    _box("bus_rear_bumper", (W - 0.05, 0.2, 0.35), (0, -L / 2 + 0.02, 0.55), black, root, bevel=0.05)
    _box("bus_ac", (1.6, 3.2, 0.24), (0, 0.6, H + 0.11), paint, root, bevel=0.08)
    _box("bus_ac2", (1.2, 1.6, 0.16), (0, -3.5, H + 0.07), paint, root, bevel=0.05)
    # --- g'ildiraklar ---
    WHEELS = []
    for ay in (AX_F, AX_R):
        for sx in (-1, 1):
            tire = _cyl("bus_tire", 0.5, 0.3, (sx * (W / 2 - 0.2), ay, 0.5), rubber, root, rot=(0, 90, 0), verts=48)
            bv = tire.modifiers.new("bv", "BEVEL"); bv.width = 0.06; bv.segments = 4; bv.limit_method = "ANGLE"
            rim = _cyl("bus_rimc", 0.3, 0.02, (sx * (W / 2 - 0.04), ay, 0.5), chrome, root, rot=(0, 90, 0), verts=40)
            hub = _cyl("bus_hub", 0.09, 0.04, (sx * (W / 2 - 0.025), ay, 0.5), black, root, rot=(0, 90, 0), verts=24)
            WHEELS += [tire, rim, hub]
    # --- salon ---
    _box("bus_floor", (W - 0.12, L - 0.3, 0.06), (0, 0, 0.45), floor_m, root)
    _box("bus_ceiling", (W - 0.12, L - 0.3, 0.04), (0, 0, H - 0.08), wall_in, root)
    _box("bus_wall_low_l", (0.03, L - 0.3, 0.85), (-(W / 2 - 0.07), 0, 0.9), wall_in, root)
    for y0, y1 in ((-L / 2 + 0.15, DOOR_M[0] - 0.05), (DOOR_M[1] + 0.05, DOOR_F[0] - 0.05)):
        _box("bus_wall_low_r", (0.03, y1 - y0, 0.85), ((W / 2 - 0.07), (y0 + y1) / 2, 0.9), wall_in, root)
    for k in range(2):
        _box("bus_ceil_light", (0.12, 9.5, 0.02), ((-0.5 + k * 1.0), -0.5, H - 0.11), ceil_l, root)
    y = -5.2
    while y < 3.6:
        for sx in (-1, 1):
            if sx > 0 and DOOR_M[0] - 0.6 < y < DOOR_M[1] + 0.3: continue
            _box("bus_seat", (0.9, 0.45, 0.12), (sx * 0.72, y, seat_z), seat_m, root, bevel=0.04)
            _box("bus_seatback", (0.9, 0.1, 0.6), (sx * 0.72, y - 0.24, seat_z + 0.33), seat_m, root, rot=(-10, 0, 0), bevel=0.04)
        y += 0.85
    for yp in (-4.2, -2.0, 0.2, 2.4):
        for sx in (-1, 1):
            _cyl("bus_pole", 0.02, H - 0.5, (sx * 0.26, yp, (H + 0.45) / 2), pole_m, root, verts=12)
    _cyl("bus_rail_l", 0.018, L - 1.5, (-0.3, -0.3, H - 0.35), pole_m, root, rot=(90, 0, 0), verts=12)
    _cyl("bus_rail_r", 0.018, L - 1.5, (0.3, -0.3, H - 0.35), pole_m, root, rot=(90, 0, 0), verts=12)
    # --- haydovchi kabinasi ---
    d = DRIVER_SEAT_HIPS
    _box("bus_dpod", (0.8, 0.9, 0.42), (d.x, d.y - 0.05, 0.69), dash_m, root)
    _box("bus_dseat", (0.5, 0.5, 0.12), (d.x, d.y - 0.02, d.z - 0.13), dash_m, root, bevel=0.04)
    _box("bus_dback", (0.5, 0.1, 0.75), (d.x, d.y - 0.32, d.z + 0.25), dash_m, root, rot=(-12, 0, 0), bevel=0.04)
    _box("bus_dash", (2.3, 0.55, 0.32), (0, L / 2 - 0.45, 1.0), dash_m, root, bevel=0.03)
    hw = DRIVER_HANDS + Vector((0, 0.05, -0.02))
    bpy.ops.mesh.primitive_torus_add(major_radius=0.22, minor_radius=0.022, major_segments=48, minor_segments=12, location=(0, 0, 0))
    sw = bpy.context.object; sw.name = "bus_wheel"; sw.data.materials.append(dash_m); sw.parent = root
    sw.location = hw; sw.rotation_euler = (R(35), 0, 0)                 # 35° gorizontaldan, yuqorisi haydovchiga
    for p in sw.data.polygons: p.use_smooth = True
    n = Vector((0, -math.sin(R(35)), math.cos(R(35))))
    _cyl("bus_column", 0.035, 0.55, hw - n * 0.28, dash_m, root, rot=(35, 0, 0), verts=12)
    return root, WHEELS
