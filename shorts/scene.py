"""Build a toon-ish 3D museum hall in Blender, place the 2D characters as camera-facing
cards, and render every frame of every shot (Cycles, CPU).

Run:  python3 scene.py                 # all frames
      python3 scene.py --preview       # one still per shot, small, for checking
      python3 scene.py --shots 3,4     # only some shots
"""
import argparse, json, math, os, sys
import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(HERE, "build")
CH = os.path.join(HERE, "assets", "chars")
FPS = 24
TAIL = 0.9                      # seconds held after the last line

ap = argparse.ArgumentParser()
ap.add_argument("--preview", action="store_true")
ap.add_argument("--shots", default="")
ap.add_argument("--res", type=int, default=720)
ap.add_argument("--samples", type=int, default=24)
ap.add_argument("--nofreestyle", action="store_true")
args = ap.parse_args()

# ------------------------------------------------------------------ helpers
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
scene = bpy.context.scene
col_env = bpy.data.collections.new("env"); scene.collection.children.link(col_env)
col_chr = bpy.data.collections.new("chars"); scene.collection.children.link(col_chr)


def link(o, col=None):
    for c in o.users_collection:
        c.objects.unlink(o)
    (col or col_env).objects.link(o)
    return o


def mat(name, color, rough=0.6, metal=0.0, emit=None, strength=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    if emit:
        p.inputs["Emission Color"].default_value = (*emit, 1)
        p.inputs["Emission Strength"].default_value = strength
    return m


def box(name, loc, size, m, col=None):
    bpy.ops.mesh.primitive_cube_add(location=loc)
    o = bpy.context.object; o.name = name
    o.scale = (size[0] / 2, size[1] / 2, size[2] / 2)
    o.data.materials.append(m)
    return link(o, col)


def cyl(name, loc, r, h, m, verts=32, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name
    o.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    return link(o)


def look(cam, target):
    d = Vector(target) - cam.location
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return [x + (y - x) * t for x, y in zip(a, b)]


# ------------------------------------------------------------------ materials
M = {
    "wall": mat("wall", (0.32, 0.075, 0.085), 0.9),
    "wains": mat("wains", (0.16, 0.08, 0.045), 0.6),
    "trim": mat("trim", (0.85, 0.66, 0.30), 0.35, 0.8),
    "white": mat("white", (0.86, 0.84, 0.80), 0.55),
    "ceiling": mat("ceiling", (0.80, 0.78, 0.74), 0.9),
    "gold": mat("gold", (0.95, 0.70, 0.28), 0.25, 1.0),
    "rope": mat("rope", (0.55, 0.04, 0.05), 0.8),
    "bench": mat("bench", (0.20, 0.11, 0.06), 0.5),
    "laser": mat("laser", (1, 0.05, 0.05), 0.5, emit=(1, 0.04, 0.03), strength=14),
    "window": mat("window", (0.7, 0.85, 1.0), 0.3, emit=(0.75, 0.88, 1.0), strength=2.5),
}

floor_m = bpy.data.materials.new("floor"); floor_m.use_nodes = True
nt = floor_m.node_tree; p = nt.nodes["Principled BSDF"]
chk = nt.nodes.new("ShaderNodeTexChecker"); chk.inputs["Scale"].default_value = 14
chk.inputs["Color1"].default_value = (0.72, 0.68, 0.6, 1)
chk.inputs["Color2"].default_value = (0.34, 0.32, 0.31, 1)
nt.links.new(chk.outputs["Color"], p.inputs["Base Color"])
p.inputs["Roughness"].default_value = 0.3

glass_m = bpy.data.materials.new("glass"); glass_m.use_nodes = True
nt = glass_m.node_tree; nt.nodes.clear()
o_ = nt.nodes.new("ShaderNodeOutputMaterial"); mx = nt.nodes.new("ShaderNodeMixShader")
tr = nt.nodes.new("ShaderNodeBsdfTransparent"); gl = nt.nodes.new("ShaderNodeBsdfGlossy")
gl.inputs["Roughness"].default_value = 0.03; mx.inputs["Fac"].default_value = 0.12
tr.inputs["Color"].default_value = (0.92, 0.97, 1, 1)
nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(gl.outputs[0], mx.inputs[2])
nt.links.new(mx.outputs[0], o_.inputs["Surface"])

dia_m = mat("diamond", (0.3, 0.7, 1.0), 0.05, emit=(0.25, 0.65, 1.0), strength=1.2)


def painting_mat(i):
    m = bpy.data.materials.new(f"paint{i}"); m.use_nodes = True
    nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    tex = nt.nodes.new("ShaderNodeTexWave" if i % 2 else "ShaderNodeTexNoise")
    if i % 2:
        tex.inputs["Scale"].default_value = 2 + i
        tex.inputs["Distortion"].default_value = 6
    else:
        tex.inputs["Scale"].default_value = 3 + i
        tex.inputs["Detail"].default_value = 3
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    pal = [[(0.9, 0.6, 0.2), (0.1, 0.25, 0.5), (0.95, 0.9, 0.7)],
           [(0.15, 0.4, 0.25), (0.9, 0.8, 0.5), (0.5, 0.15, 0.1)],
           [(0.2, 0.3, 0.6), (0.95, 0.75, 0.6), (0.1, 0.1, 0.15)],
           [(0.8, 0.3, 0.3), (0.95, 0.9, 0.6), (0.2, 0.5, 0.6)]][i % 4]
    ramp.color_ramp.elements[0].color = (*pal[0], 1)
    ramp.color_ramp.elements[1].color = (*pal[1], 1)
    e = ramp.color_ramp.elements.new(0.5); e.color = (*pal[2], 1)
    ramp.color_ramp.interpolation = "CONSTANT"
    nt.links.new(tex.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.8
    return m


# ------------------------------------------------------------------ the hall
X, Y0, Y1, HZ = 7.0, -10.0, 15.0, 7.0
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, (Y0 + Y1) / 2, 0))
fl = bpy.context.object; fl.scale = (2 * X, Y1 - Y0, 1); fl.data.materials.append(floor_m); link(fl)
for sx in (-1, 1):
    box(f"wall{sx}", (sx * X, (Y0 + Y1) / 2, HZ / 2), (0.3, Y1 - Y0, HZ), M["wall"])
    box(f"wains{sx}", (sx * (X - 0.17), (Y0 + Y1) / 2, 0.6), (0.06, Y1 - Y0, 1.2), M["wains"])
    box(f"rail{sx}", (sx * (X - 0.2), (Y0 + Y1) / 2, 1.22), (0.1, Y1 - Y0, 0.08), M["trim"])
    box(f"cornice{sx}", (sx * (X - 0.25), (Y0 + Y1) / 2, HZ - 0.2), (0.35, Y1 - Y0, 0.4), M["white"])
box("back", (0, Y1, HZ / 2), (2 * X, 0.3, HZ), M["wall"])
box("backwains", (0, Y1 - 0.17, 0.6), (2 * X, 0.06, 1.2), M["wains"])
box("front", (0, Y0, HZ / 2), (2 * X, 0.3, HZ), M["wall"])
# ceiling with a skylight opening x[-3,3] y[-2,10]
box("ceilL", (-5, 2.5, HZ), (4, Y1 - Y0, 0.3), M["ceiling"])
box("ceilR", (5, 2.5, HZ), (4, Y1 - Y0, 0.3), M["ceiling"])
box("ceilF", (0, -6, HZ), (6, 8, 0.3), M["ceiling"])
box("ceilB", (0, 12.5, HZ), (6, 5, 0.3), M["ceiling"])
for i, y in enumerate(range(-1, 11, 2)):
    box(f"beam{i}", (0, y, HZ), (6, 0.18, 0.3), M["white"])
box("beamC", (0, 4, HZ), (0.18, 12, 0.3), M["white"])
# doorway at the back-left (dark opening) for the guard
box("door", (-4, Y1 - 0.16, 1.4), (1.8, 0.05, 2.8), mat("doordark", (0.02, 0.02, 0.025), 1.0))
box("doorframe", (-4, Y1 - 0.14, 2.9), (2.1, 0.08, 0.2), M["trim"])
# columns
for sx in (-1, 1):
    for i, y in enumerate((-6, -1, 4, 9)):
        cx = sx * 5.3
        cyl(f"col{sx}{i}", (cx, y, HZ / 2), 0.32, HZ, M["white"])
        box(f"colb{sx}{i}", (cx, y, 0.15), (0.9, 0.9, 0.3), M["white"])
        box(f"colc{sx}{i}", (cx, y, HZ - 0.55), (0.9, 0.9, 0.25), M["white"])
# paintings on side walls + back wall
k = 0
for sx in (-1, 1):
    for y in (-3.5, 1.5, 6.5, 11.5):
        w, h = (2.0, 1.5) if k % 2 else (1.4, 1.9)
        box(f"frame{k}", (sx * (X - 0.2), y, 3.3), (0.1, w + 0.25, h + 0.25), M["gold"])
        box(f"canvas{k}", (sx * (X - 0.26), y, 3.3), (0.02, w, h), painting_mat(k))
        k += 1
box("frameBig", (2.2, Y1 - 0.2, 3.4), (3.2, 0.1, 2.4), M["gold"])
box("canvasBig", (2.2, Y1 - 0.26, 3.4), (2.9, 0.02, 2.1), painting_mat(9))
# benches
for i, (x, y) in enumerate(((-3.6, -2.5), (3.6, -2.5), (3.6, 9.5))):
    box(f"bench{i}", (x, y, 0.45), (0.7, 2.2, 0.12), M["bench"])
    for dy in (-0.9, 0.9):
        box(f"bleg{i}{dy}", (x, y + dy, 0.2), (0.6, 0.1, 0.4), M["bench"])

# pedestal, case, diamond
P = Vector((0, 4, 0))
cyl("ped", (P.x, P.y, 0.6), 0.45, 1.2, M["white"])
cyl("pedtop", (P.x, P.y, 1.23), 0.55, 0.06, M["gold"])
cyl("pedbase", (P.x, P.y, 0.05), 0.6, 0.1, M["gold"])
case = box("case", (P.x, P.y, 1.62), (0.7, 0.7, 0.72), glass_m)
box("caselid", (P.x, P.y, 1.99), (0.74, 0.74, 0.04), M["gold"])


def make_diamond(name, r, loc):
    import bmesh
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    n = 10
    gir = [bm.verts.new((r * math.cos(a), r * math.sin(a), 0)) for a in [i * 2 * math.pi / n for i in range(n)]]
    tab = [bm.verts.new((0.6 * r * math.cos(a), 0.6 * r * math.sin(a), 0.32 * r)) for a in [(i + .5) * 2 * math.pi / n for i in range(n)]]
    cul = bm.verts.new((0, 0, -0.95 * r))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((gir[i], gir[j], tab[i]))
        bm.faces.new((tab[i], gir[j], tab[j]))
        bm.faces.new((gir[j], gir[i], cul))
    bm.faces.new(tab)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); o.location = loc
    me.materials.append(dia_m)
    col_env.objects.link(o)
    return o


diamond = make_diamond("diamond", 0.16, (P.x, P.y, 1.5))
dlight = bpy.data.lights.new("dlight", "POINT"); dlight.energy = 25; dlight.color = (0.5, 0.8, 1)
dl = bpy.data.objects.new("dlight", dlight); dl.location = (P.x, P.y, 1.75); col_env.objects.link(dl)

# stanchions + ropes
posts = [(P.x + dx, P.y + dy) for dx, dy in ((-1.3, -1.3), (1.3, -1.3), (1.3, 1.3), (-1.3, 1.3))]
for i, (x, y) in enumerate(posts):
    cyl(f"post{i}", (x, y, 0.5), 0.04, 1.0, M["gold"], 16)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.07, location=(x, y, 1.02)); link(bpy.context.object).data.materials.append(M["gold"])
    cyl(f"postb{i}", (x, y, 0.02), 0.16, 0.04, M["gold"], 24)
for i in range(4):
    a, b = Vector((*posts[i], 0.95)), Vector((*posts[(i + 1) % 4], 0.95))
    if i == 0:
        continue                           # front side open (the thief's way in)
    cu = bpy.data.curves.new(f"rope{i}", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.03
    sp = cu.splines.new("BEZIER"); sp.bezier_points.add(2)
    for j, pt in enumerate((a, (a + b) / 2 + Vector((0, 0, -0.3)), b)):
        bp = sp.bezier_points[j]; bp.co = pt; bp.handle_left_type = bp.handle_right_type = "AUTO"
    ro = bpy.data.objects.new(f"rope{i}", cu); ro.data.materials.append(M["rope"]); col_env.objects.link(ro)

# lasers (night only)
lasers = []
for i, (z, y, ang) in enumerate(((0.35, 1.6, 0.2), (0.75, 2.2, -0.25), (1.15, 1.9, 0.1), (0.55, 2.8, -0.1), (0.95, 3.0, 0.3))):
    o = cyl(f"laser{i}", (P.x, y, z), 0.01, 6.5, M["laser"], 8, rot=(0, math.pi / 2, ang))
    o.visible_shadow = False
    lasers.append(o)

# ------------------------------------------------------------------ lights + world
sun_d = bpy.data.lights.new("sun", "SUN"); sun_d.angle = math.radians(1.0)
sun = bpy.data.objects.new("sun", sun_d); scene.collection.objects.link(sun)
fill_d = bpy.data.lights.new("fill", "AREA"); fill_d.size = 10; fill_d.shape = "RECTANGLE"; fill_d.size_y = 20
fill = bpy.data.objects.new("fill", fill_d); fill.location = (0, 2.5, HZ - 0.3); scene.collection.objects.link(fill)
door_d = bpy.data.lights.new("doorlamp", "SPOT"); door_d.spot_size = math.radians(70); door_d.color = (1, 0.8, 0.5)
door_l = bpy.data.objects.new("doorlamp", door_d); door_l.location = (-4, 12.4, 3.4); door_l.rotation_euler = (math.radians(20), 0, 0)
scene.collection.objects.link(door_l)
sconces = []
for i, (x, y) in enumerate(((-6.5, -1), (6.5, -1), (-6.5, 9), (6.5, 9), (-6.5, 4), (6.5, 4))):
    d = bpy.data.lights.new(f"sconce{i}", "POINT"); d.color = (1, 0.75, 0.45); d.shadow_soft_size = 0.3
    o = bpy.data.objects.new(f"sconce{i}", d); o.location = (x, y, 4.8); scene.collection.objects.link(o)
    sconces.append(d)
world = scene.world or bpy.data.worlds.new("w"); scene.world = world; world.use_nodes = True
bg = world.node_tree.nodes["Background"]


def set_day(day):
    if day:
        sun.rotation_euler = (math.radians(38), math.radians(-22), math.radians(25))
        sun_d.energy = 3.2; sun_d.color = (1, 0.93, 0.8)
        fill_d.energy = 220; fill_d.color = (0.85, 0.9, 1)
        bg.inputs["Color"].default_value = (0.55, 0.72, 1, 1); bg.inputs["Strength"].default_value = 0.6
        for d in sconces: d.energy = 60
        dlight.energy = 15; door_d.energy = 0
    else:
        sun.rotation_euler = (math.radians(30), math.radians(18), math.radians(-30))
        sun_d.energy = 1.6; sun_d.color = (0.45, 0.6, 1.0)
        fill_d.energy = 60; fill_d.color = (0.3, 0.4, 0.9)
        bg.inputs["Color"].default_value = (0.02, 0.035, 0.1, 1); bg.inputs["Strength"].default_value = 1.0
        for d in sconces: d.energy = 25
        dlight.energy = 40; door_d.energy = 250
    for o in lasers:
        o.hide_render = day


# ------------------------------------------------------------------ characters as cards
meta = json.load(open(os.path.join(CH, "meta.json")))
IMG = {k: bpy.data.images.load(os.path.join(CH, k + ".png")) for k in meta}
HEIGHT = {"guard": 2.05, "thief": 2.0, "director": 1.85}


class Card:
    def __init__(self, who, first):
        w, h = meta[first]["w"], meta[first]["h"]
        H = HEIGHT[who]; W = H * w / h
        me = bpy.data.meshes.new(who)
        me.from_pydata([(-W / 2, 0, 0), (W / 2, 0, 0), (W / 2, 0, H), (-W / 2, 0, H)], [], [(0, 1, 2, 3)])
        uv = me.uv_layers.new(); [setattr(uv.data[i], "uv", c) for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]
        self.o = bpy.data.objects.new(who, me); col_chr.objects.link(self.o)
        m = bpy.data.materials.new(who + "_m"); m.use_nodes = True; m.blend_method = "BLEND"
        nt = m.node_tree; nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial"); mix = nt.nodes.new("ShaderNodeMixShader")
        tr = nt.nodes.new("ShaderNodeBsdfTransparent"); em = nt.nodes.new("ShaderNodeEmission")
        self.tex = nt.nodes.new("ShaderNodeTexImage"); self.tex.image = IMG[first]; self.tex.interpolation = "Cubic"
        self.tint = nt.nodes.new("ShaderNodeMix"); self.tint.data_type = "RGBA"; self.tint.blend_type = "MULTIPLY"
        self.tint.inputs[0].default_value = 1.0
        nt.links.new(self.tex.outputs["Color"], self.tint.inputs[6])
        nt.links.new(self.tint.outputs[2], em.inputs["Color"])
        nt.links.new(self.tex.outputs["Alpha"], mix.inputs["Fac"])
        nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs["Surface"])
        me.materials.append(m)
        c = self.o.constraints.new("LOCKED_TRACK"); c.target = cam
        c.track_axis = "TRACK_NEGATIVE_Y"; c.lock_axis = "LOCK_Z"
        self.hide()

    def show(self, img, loc, night=False, bob=0.0):
        self.o.hide_render = False
        self.tex.image = IMG[img]
        self.o.location = loc
        s = 1 + 0.012 * math.sin(bob)              # idle "breathing"
        self.o.scale = (1 / math.sqrt(s), 1 / math.sqrt(s), s)
        self.tint.inputs[7].default_value = (0.62, 0.68, 0.92, 1) if night else (1, 1, 1, 1)

    def hide(self):
        self.o.hide_render = True


cam_d = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cam_d); scene.collection.objects.link(cam)
scene.camera = cam; cam_d.sensor_width = 36
cards = {w: Card(w, f) for w, f in (("guard", "guard_neutral"), ("thief", "thief_sneaky"), ("director", "director_worried"))}

# ------------------------------------------------------------------ shots
T = json.load(open(os.path.join(B, "timings.json")))
starts = [l["start"] for l in T["lines"]]
ends = starts[1:] + [T["total"] + TAIL]
GUARD_POS, DOOR_POS = (-1.7, 2.3, 0), (-4.0, 13.2, 0)


def shot_guard_intro(t, f):
    blink = 0.42 < t < 0.47
    cards["guard"].show("guard_neutral_blink" if blink else "guard_neutral", GUARD_POS, bob=f * .2)
    cam.location = lerp((-1.0, -1.0, 1.5), (-1.35, 0.4, 1.5), ease(t)); look(cam, (-1.7, 2.3, 1.3)); cam_d.lens = 30
    return True


def shot_diamond_orbit(t, f):
    cards["guard"].show("guard_neutral", GUARD_POS, bob=f * .2)
    a = math.radians(-125 + 70 * ease(t)); r = 2.0 - 0.4 * ease(t)
    cam.location = (P.x + r * math.cos(a), P.y + r * math.sin(a), 2.0); look(cam, (P.x, P.y, 1.55)); cam_d.lens = 35
    return True


def shot_director(t, f):
    pos = (1.5, 1.7, 0)
    cards["director"].show("director_worried", pos, bob=f * .5)
    sh = 0.012 * math.sin(f * 2.3)                               # nervous shake
    cam.location = lerp((0.9, -0.9, 0.45), (1.05, -0.1, 0.55), ease(t)); cam.location.x += sh
    look(cam, (1.5 + sh, 1.7, 1.45)); cam_d.lens = 26
    return True


def shot_thief_lasers(t, f):
    pos = lerp((4.2, -0.3, 0), (1.0, 2.4, 0), ease(t * 1.05))
    img = "thief_sneaky" if t < 0.55 else "thief_scheming"
    cards["thief"].show(img, pos, night=True, bob=f * .4)
    cam.location = lerp((4.0, -2.2, 6.3), (3.2, -0.7, 5.9), ease(t)); look(cam, lerp((2.6, 1.0, 0.4), (0.6, 2.8, 0.6), ease(t)))
    cam_d.lens = 28
    return False


def shot_thief_grab(t, f):
    diamond.hide_render = True
    cards["thief"].show("thief_grin_diamond", (0.45, 3.0, 0), night=True, bob=f * .4)
    z = ease(min(1, t * 6))                                      # snap zoom in the first part
    cam.location = lerp((0.2, 0.3, 1.65), (0.35, 1.2, 1.72), ease(t)); look(cam, (0.45, 3.0, 1.55))
    cam_d.lens = 26 + 16 * z
    return False


def shot_guard_night(t, f):
    diamond.hide_render = True
    cards["guard"].show("guard_suspicious", DOOR_POS, night=True, bob=f * .2)
    cam.location = lerp((-1.0, 6.4, 1.6), (-2.2, 8.4, 1.6), ease(t)); look(cam, (-3.6, 13.2, 1.5)); cam_d.lens = 30
    return False


def shot_guard_reveal(t, f):
    diamond.hide_render = True
    cards["guard"].show("guard_wink_diamond", DOOR_POS, night=True, bob=f * .2)
    cam.location = lerp((-3.3, 9.6, 1.7), (-3.75, 10.8, 1.72), ease(t)); look(cam, (-4.0, 13.2, 1.62))
    snap = ease((t - 0.82) / 0.1)
    cam_d.lens = 38 + 22 * snap
    return False


SHOTS = [globals()["shot_" + l["shot"]] for l in T["lines"]]

# ------------------------------------------------------------------ render setup
r = scene.render
r.engine = "CYCLES"; scene.cycles.device = "CPU"
scene.cycles.samples = args.samples; scene.cycles.use_denoising = True
scene.cycles.max_bounces = 4; scene.cycles.diffuse_bounces = 2; scene.cycles.glossy_bounces = 2
scene.cycles.transparent_max_bounces = 8; scene.cycles.caustics_reflective = scene.cycles.caustics_refractive = False
scene.cycles.blur_glossy = 1.0
r.resolution_x = args.res * 9 // 16 * 16 // 16; r.resolution_y = args.res * 16 // 9
r.resolution_x, r.resolution_y = (args.res, args.res * 16 // 9)
r.use_persistent_data = True
r.film_transparent = False
scene.view_settings.view_transform = "AgX"; scene.view_settings.look = "AgX - Medium High Contrast"
if not args.nofreestyle:                     # thin dark outlines on the environment only
    r.use_freestyle = True; r.line_thickness_mode = "ABSOLUTE"; r.line_thickness = 1.1 * args.res / 720
    vl = scene.view_layers[0]; vl.use_freestyle = True
    ls = vl.freestyle_settings.linesets[0]
    ls.select_by_collection = True; ls.collection = col_chr; ls.collection_negation = "EXCLUSIVE"
    ls.select_crease = True; ls.select_border = False
    ls.linestyle.color = (0.08, 0.05, 0.05); ls.linestyle.alpha = 0.6

os.makedirs(os.path.join(B, "frames"), exist_ok=True)
only = {int(s) for s in args.shots.split(",") if s}
fidx = 0
plan = []
for i, fn in enumerate(SHOTS):
    n = round((ends[i] - starts[i]) * FPS)
    plan.append((i, fn, fidx, n)); fidx += n
json.dump({"frames": fidx, "fps": FPS}, open(os.path.join(B, "frames.json"), "w"))

for i, fn, f0, n in plan:
    if only and i not in only:
        continue
    frames = [n // 2] if args.preview else range(n)
    for f in frames:
        for c in cards.values():
            c.hide()
        diamond.hide_render = False
        t = f / max(1, n - 1)
        set_day(fn(t, f0 + f))
        out = os.path.join(B, "preview" if args.preview else "frames", f"{(i if args.preview else f0 + f):04d}.png")
        if args.preview:
            os.makedirs(os.path.dirname(out), exist_ok=True)
        if not args.preview and os.path.exists(out):
            continue                                     # resume support
        r.filepath = out
        bpy.ops.render.render(write_still=True)
        print(f"shot {i} frame {f0 + f} -> {out}", flush=True)
