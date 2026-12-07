"""
COASTLINE — Blender character generator
Blender 4.x. Run from Blender's Scripting workspace.
Creates a stylized, smooth, game-ready starting character and exports:
  character/coastline_girl.glb

This is a clean editable base, not a photogrammetric/exact likeness.
For a closer likeness, refine the generated mesh in Sculpt Mode using the
approved reference image, then re-export the GLB.
"""

import bpy
import math
import os
from mathutils import Vector

# ---------- SETTINGS ----------
EXPORT_GLB = True
OUTPUT_NAME = "coastline_girl.glb"
BODY_SCALE = 1.0
SKIN = (0.78, 0.52, 0.40, 1)
HAIR = (0.018, 0.014, 0.025, 1)
HAIR_HIGHLIGHT = (0.055, 0.040, 0.060, 1)
TOP = (0.34, 0.12, 0.52, 1)
SKIRT = (0.12, 0.18, 0.34, 1)
SHOES = (0.08, 0.07, 0.10, 1)
EYE = (0.08, 0.035, 0.025, 1)

# ---------- SCENE ----------
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
for datablocks in (bpy.data.materials,):
    pass

def material(name, color, roughness=0.62, metallic=0.0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = color
    m.use_nodes = True
    bs = m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = color
    bs.inputs["Roughness"].default_value = roughness
    bs.inputs["Metallic"].default_value = metallic
    return m

mat_skin = material("Skin • warm natural", SKIN)
mat_hair = material("Hair • deep black", HAIR, 0.34)
mat_hi = material("Hair • subtle sheen", HAIR_HIGHLIGHT, 0.32)
mat_top = material("Top • violet", TOP)
mat_skirt = material("Skirt • navy", SKIRT)
mat_shoes = material("Shoes", SHOES)
mat_eye = material("Eyes", EYE, 0.28)
mat_white = material("Eye highlights", (1, 0.92, 0.82, 1), 0.2)

def smooth(obj, mat):
    if mat:
        obj.data.materials.append(mat)
    if obj.type == "MESH":
        for p in obj.data.polygons:
            p.use_smooth = True
    return obj

def uv(name, loc, scale, mat, seg=32, rings=20):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return smooth(o, mat)

def capsule(name, a, b, radius, mat, depth_scale=1.0):
    a, b = Vector(a), Vector(b)
    d = b - a
    mid = (a + b) / 2
    o = uv(name, mid, (radius, radius * depth_scale, d.length / 2 + radius * 0.45), mat)
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
    return o

def curve_tube(name, points, bevel, mat, cyclic=False):
    c = bpy.data.curves.new(name, "CURVE")
    c.dimensions = "3D"
    c.resolution_u = 16
    c.bevel_depth = bevel
    c.bevel_resolution = 4
    s = c.splines.new("BEZIER")
    s.bezier_points.add(len(points)-1)
    for bp, co in zip(s.bezier_points, points):
        bp.co = co
        bp.handle_left_type = "AUTO"
        bp.handle_right_type = "AUTO"
    s.use_cyclic_u = cyclic
    o = bpy.data.objects.new(name, c)
    bpy.context.collection.objects.link(o)
    o.data.materials.append(mat)
    return o

# ---------- BODY: neutral, natural proportions ----------
# Character faces -Y; front of face is toward -Y.
uv("Pelvis", (0, 0, 1.02), (0.27, 0.17, 0.23), mat_skin)
uv("Torso", (0, 0, 1.43), (0.30, 0.18, 0.42), mat_skin)
uv("Neck", (0, 0, 1.83), (0.105, 0.105, 0.17), mat_skin)
uv("Head", (0, -0.005, 2.13), (0.235, 0.205, 0.30), mat_skin, 48, 32)
uv("Jaw", (0, -0.018, 1.99), (0.18, 0.17, 0.16), mat_skin)

# ears
for side in (-1, 1):
    uv("Ear", (side*0.232, -0.005, 2.13), (0.052, 0.055, 0.085), mat_skin)

# arms
for side in (-1, 1):
    shoulder = (side*0.29, 0, 1.70)
    elbow = (side*0.39, -0.005, 1.39)
    wrist = (side*0.42, -0.025, 1.12)
    capsule("Upper arm", shoulder, elbow, 0.085, mat_skin)
    uv("Elbow", elbow, (0.075, 0.075, 0.075), mat_skin)
    capsule("Forearm", elbow, wrist, 0.064, mat_skin)
    uv("Hand", (side*0.425, -0.03, 1.045), (0.065, 0.045, 0.09), mat_skin)

# legs and shoes
for side in (-1, 1):
    hip = (side*0.145, 0, 0.91)
    knee = (side*0.155, -0.005, 0.53)
    ankle = (side*0.16, 0, 0.14)
    capsule("Thigh", hip, knee, 0.125, mat_skin, 0.92)
    uv("Knee", knee, (0.105, 0.105, 0.105), mat_skin)
    capsule("Lower leg", knee, ankle, 0.078, mat_skin, 0.92)
    uv("Shoe", (side*0.16, -0.075, 0.075), (0.105, 0.19, 0.075), mat_shoes)

# ---------- CLOTHING: modest fitted top + pleated skirt ----------
uv("Violet top", (0, -0.012, 1.48), (0.307, 0.185, 0.265), mat_top)
uv("Skirt waist", (0, 0, 1.12), (0.285, 0.19, 0.12), mat_skirt)
# skirt as a tapered solid cylinder with softened edges
bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=0.36, radius2=0.245, depth=0.36, location=(0, 0, 0.91))
sk = bpy.context.object
sk.name = "Pleated skirt"
sk.data.materials.append(mat_skirt)
bev = sk.modifiers.new("Soft skirt edges", "BEVEL")
bev.width = 0.035
bev.segments = 3
sk.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")
for i in range(12):
    ang = 2*math.pi*i/12
    x1, y1 = 0.255*math.sin(ang), 0.195*math.cos(ang)
    x2, y2 = 0.35*math.sin(ang), 0.29*math.cos(ang)
    curve_tube("Skirt pleat", [(x1,y1,1.07),(x2,y2,0.76)], 0.008, mat_hi)

# ---------- FACE ----------
# Eyes on front-facing plane
for side in (-1, 1):
    x = side*0.092
    uv("Eye white", (x, -0.190, 2.17), (0.055, 0.025, 0.078), mat_white)
    uv("Iris", (x, -0.213, 2.165), (0.032, 0.014, 0.050), mat_eye)
    uv("Pupil", (x, -0.225, 2.165), (0.016, 0.008, 0.031), mat_hair)
    uv("Eye sparkle", (x-0.009, -0.234, 2.187), (0.008, 0.005, 0.012), mat_white)
    curve_tube("Eyebrow", [(x-0.052,-0.194,2.265),(x,-0.205,2.28),(x+0.05,-0.194,2.265)], 0.009, mat_hair)
uv("Nose", (0, -0.211, 2.105), (0.018, 0.022, 0.028), mat_skin)
curve_tube("Mouth", [(-0.028,-0.204,2.045),(0,-0.218,2.038),(0.028,-0.204,2.045)], 0.006, mat_eye)

# ---------- HAIR: cap, fringe, long ponytail ----------
uv("Hair cap", (0, 0.018, 2.285), (0.25, 0.22, 0.19), mat_hair, 48, 28)
# back hair mass
uv("Back hair", (0, 0.115, 2.10), (0.245, 0.12, 0.32), mat_hair, 40, 28)
# fringe locks framing forehead
for side in (-1, 1):
    curve_tube("Fringe lock", [(side*0.19,-0.12,2.34),(side*0.12,-0.205,2.27),(side*0.09,-0.207,2.13)], 0.045, mat_hair)
curve_tube("Center fringe", [(-0.055,-0.19,2.36),(0.0,-0.222,2.29),(0.018,-0.215,2.20)], 0.045, mat_hair)
# tied ponytail flowing behind shoulder
uv("Ponytail tie", (0, 0.19, 2.20), (0.07, 0.07, 0.07), mat_hi)
curve_tube("Ponytail main", [(0,0.19,2.20),(0.04,0.32,2.02),(0.12,0.37,1.80),(0.18,0.32,1.62)], 0.085, mat_hair)
curve_tube("Ponytail strand", [(0.02,0.22,2.18),(0.09,0.36,2.00),(0.18,0.39,1.82),(0.22,0.31,1.66)], 0.035, mat_hi)

# ---------- LIGHTING / CAMERA FOR PREVIEW ----------
world = bpy.context.scene.world
if world:
    world.color = (0.12, 0.12, 0.12)

# Put origin at floor and select all character objects
bpy.ops.object.select_all(action="DESELECT")
for obj in bpy.context.scene.objects:
    if obj.type in {"MESH", "CURVE"}:
        obj.select_set(True)
bpy.context.view_layer.objects.active = bpy.context.selected_objects[0] if bpy.context.selected_objects else None

# Export all character geometry as a single GLB scene.
if EXPORT_GLB:
    out_dir = bpy.path.abspath("//")
    out_path = os.path.join(out_dir, OUTPUT_NAME)
    bpy.ops.export_scene.gltf(
        filepath=out_path,
        export_format="GLB",
        use_selection=True,
        export_apply=True,
        export_yup=True
    )
    print("COASTLINE character exported:", out_path)
