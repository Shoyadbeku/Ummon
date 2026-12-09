"""Rentgen bo'yin: shaffof ko'k Megan + ichki a'zolar (Neck fazosida: X chap, Y tepa, Z old).
Probe (Breathing_Idle): bo'yin yuzasi markazi z ≈ 0.03, radiusi ≈ 0.05; Head boshlanishi Neck y ≈ 0.085."""
import math
import os
import sys

import bpy
from mathutils import Vector

import common as C

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "burish"))
import parts as P  # noqa: E402

BONE_AT = Vector((0.0, 0.05, 0.022))       # qiltanoq (Neck fazosi) — qizilo'ngachning yuqori qismi


def organ_mat(name, col, emit=0.6, alpha=0.75, ecol=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    p = N["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*col, 1)
    p.inputs["Roughness"].default_value = 0.35
    p.inputs["Coat Weight"].default_value = 0.6
    p.inputs["Emission Color"].default_value = (*(ecol or col), 1)
    p.inputs["Emission Strength"].default_value = emit
    tr = N.new("ShaderNodeBsdfTransparent")
    mx = N.new("ShaderNodeMixShader")
    mx.inputs[0].default_value = alpha
    out = N["Material Output"]
    L.new(tr.outputs[0], mx.inputs[1])
    L.new(p.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], out.inputs[0])
    return m


def xray_megan(meshes):
    """Megan materiallarini rentgenga almashtiradi (kiprik va soch yashiriladi)."""
    xm = P.xray_material("xray_body", col=(0.35, 0.75, 1.0), strength=1.1, base=0.01)
    for o in meshes:
        if "Eyelash" in o.name or "Hair" in o.name:
            o.hide_render = True
            continue
        for s in o.material_slots:
            s.material = xm
    # og'iz ichidagi tishlar/til ham ko'rinadi (kitchen.open_mouth yasaydi) — yarim shaffof qilamiz
    for nm in ("MouthIn",):
        if nm in bpy.data.objects:
            bpy.data.objects[nm].hide_render = True


def organs(arm):
    import kitchen as K
    neck = K.head_anchor(arm, "NeckAnchor", "mixamorig:Neck")
    eso_m = organ_mat("XEso", (0.95, 0.45, 0.45), emit=0.9, alpha=0.5)
    tr_m = organ_mat("XTrachea", (0.75, 0.85, 1.0), emit=0.6, alpha=0.55)
    vb_m = organ_mat("XBone", (0.95, 0.95, 0.92), emit=0.8, alpha=0.85)
    eso = P.tube("XEsophagus", [(0, -0.16, 0.016), (0, -0.05, 0.017), (0, 0.03, 0.02), (0, 0.08, 0.026),
                                (0, 0.11, 0.036), (0, 0.128, 0.06)], 0.0085, eso_m, parent=neck)
    tra = P.tube("XTrachea", [(0, -0.16, 0.046), (0, -0.04, 0.047), (0, 0.04, 0.05), (0, 0.062, 0.052)], 0.0075, tr_m, parent=neck)
    # gırtlak (larinks)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=24, ring_count=12)
    lx = bpy.context.object
    lx.name = "XLarynx"
    lx.parent = neck
    lx.location = (0, 0.072, 0.056)
    lx.scale = (0.016, 0.017, 0.013)
    C.assign(lx, tr_m)
    C.smooth(lx)
    # traxeya halqalari
    for i in range(8):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.0082, minor_radius=0.0013, major_segments=24, minor_segments=6)
        r = bpy.context.object
        r.parent = neck
        r.location = (0, -0.1 + i * 0.017, 0.047 + i * 0.0005)
        r.rotation_euler = (math.radians(90), 0, 0)
        C.assign(r, tr_m)
    # bo'yin umurtqalari
    for i in range(9):
        y = -0.11 + i * 0.025
        bpy.ops.mesh.primitive_cube_add(size=1)
        v = bpy.context.object
        v.name = f"XVert{i}"
        v.parent = neck
        v.location = (0, y, -0.006)
        v.scale = (0.03, 0.017, 0.026)
        b = v.modifiers.new("Bev", "BEVEL")
        b.width = 0.004
        b.segments = 3
        C.assign(v, vb_m)
        bpy.ops.mesh.primitive_cube_add(size=1)
        s = bpy.context.object
        s.parent = neck
        s.location = (0, y - 0.004, -0.03)
        s.scale = (0.008, 0.009, 0.024)
        s.rotation_euler = (math.radians(-20), 0, 0)
        C.assign(s, vb_m)
    # qiltanoq: qizil-to'q sariq yonadi
    bm_ = organ_mat("XFishBone", (1.0, 0.25, 0.05), emit=4.0, alpha=1.0, ecol=(1.0, 0.18, 0.04))
    bpy.ops.mesh.primitive_cylinder_add(radius=0.0016, depth=0.034, vertices=10)
    fb = bpy.context.object
    fb.name = "XFishBone"
    fb.parent = neck
    fb.location = BONE_AT
    fb.rotation_euler = (math.radians(45), 0, math.radians(25))
    C.assign(fb, bm_)
    # yallig'lanish nuri (shar, emissiya + shaffof)
    glow = organ_mat("XInflame", (1.0, 0.1, 0.05), emit=3.0, alpha=0.35, ecol=(1.0, 0.08, 0.03))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=32, ring_count=16)
    g = bpy.context.object
    g.name = "XInflame"
    g.parent = neck
    g.location = BONE_AT
    C.assign(g, glow)
    C.smooth(g)
    return neck, fb, g, bm_


def pulse_emit(mat, keys):
    """keys: [(kadr, kuch)] — Principled emissiya kuchi."""
    p = mat.node_tree.nodes["Principled BSDF"]
    for f, v in keys:
        p.inputs["Emission Strength"].default_value = v
        p.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)


def xray_world():
    C.world_color((0.004, 0.012, 0.03), 1.0)
