"""
COASTLINE — Character Generator v2
Blender 4.x | Run from the Scripting workspace.

This version replaces the obvious sphere-and-capsule mannequin look with:
- custom lofted body and limb meshes
- a shaped anime-inspired head and layered hair silhouette
- fitted, modest clothing with a tailored hem and pleats
- smooth shading, bevels and subdivision where appropriate
- a clean GLB export for the Three.js game

Important: a script cannot guarantee an exact likeness from a reference photo.
Use this as a more detailed base, then sculpt/adjust facial landmarks and hair
against the reference image in Blender.
"""

import bpy, math, os
from mathutils import Vector

# ---------------- USER SETTINGS ----------------
EXPORT_FILE = "coastline_girl_v2.glb"
HEIGHT = 2.85
FRONT_Y = -1.0
SEGMENTS = 48
ADD_PREVIEW_CAMERA = True

# Palette: edit these to match the reference outfit more closely.
COLORS = {
    "skin": (0.78, 0.55, 0.45, 1),
    "hair": (0.012, 0.010, 0.018, 1),
    "hair_glint": (0.045, 0.032, 0.055, 1),
    "top": (0.35, 0.13, 0.52, 1),
    "skirt": (0.10, 0.15, 0.29, 1),
    "trim": (0.78, 0.66, 0.88, 1),
    "shoe": (0.055, 0.045, 0.075, 1),
    "eye": (0.11, 0.045, 0.025, 1),
    "white": (1.0, 0.94, 0.86, 1),
}

# ---------------- RESET ----------------
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)

def mat(name, rgba, rough=0.55, metallic=0.0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = rgba
    m.use_nodes = True
    bs = m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = rgba
    bs.inputs["Roughness"].default_value = rough
    bs.inputs["Metallic"].default_value = metallic
    return m

M = {k: mat(k.title(), v, 0.32 if k in ("hair","eye") else 0.58)
     for k, v in COLORS.items()}

def mesh_obj(name, verts, faces, material, smooth=True):
    me = bpy.data.meshes.new(name + "_Mesh")
    me.from_pydata(verts, [], faces)
    me.materials.append(material)
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    if smooth:
        for p in me.polygons: p.use_smooth = True
    return ob

def uv(name, loc, scale, material, rot=None, sub=2):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=24, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = scale
    if rot: o.rotation_euler = rot
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(material)
    for p in o.data.polygons: p.use_smooth = True
    if sub:
        mod=o.modifiers.new("Silhouette smoothing","SUBSURF")
        mod.levels=sub
        mod.render_levels=sub
    return o

def loft(name, rings, material, n=SEGMENTS, sub=1):
    """
    rings: [(z, center_x, center_y, radius_x, radius_y), ...]
    Produces a connected, smoothly interpolated elliptical surface.
    """
    verts=[]; faces=[]
    for z,cx,cy,rx,ry in rings:
        for j in range(n):
            a=2*math.pi*j/n
            verts.append((cx+rx*math.cos(a), cy+ry*math.sin(a), z))
    for i in range(len(rings)-1):
        for j in range(n):
            a=i*n+j; b=i*n+(j+1)%n
            faces.append((a,b,b+n,a+n))
    faces.append(tuple(range(n-1,-1,-1)))
    base=(len(rings)-1)*n
    faces.append(tuple(base+j for j in range(n)))
    ob=mesh_obj(name,verts,faces,material)
    if sub:
        s=ob.modifiers.new("Smooth silhouette","SUBSURF")
        s.levels=sub; s.render_levels=sub
    return ob

def tapered_limb(name, start, end, r_start, r_end, material, depth=1.0, n=24):
    a=Vector(start); b=Vector(end); axis=(b-a).normalized()
    helper=Vector((0,1,0))
    if abs(axis.dot(helper))>0.92: helper=Vector((1,0,0))
    u=axis.cross(helper).normalized()
    v=axis.cross(u).normalized()
    verts=[]; faces=[]
    for t,r in ((0,r_start),(0.12,r_start*0.98),(0.88,r_end*1.05),(1,r_end)):
        c=a.lerp(b,t)
        for j in range(n):
            ang=2*math.pi*j/n
            p=c + u*(math.cos(ang)*r) + v*(math.sin(ang)*r*depth)
            verts.append(tuple(p))
    for i in range(3):
        for j in range(n):
            q=i*n+j; q2=i*n+(j+1)%n
            faces.append((q,q2,q2+n,q+n))
    faces.append(tuple(range(n-1,-1,-1)))
    faces.append(tuple(3*n+j for j in range(n)))
    ob=mesh_obj(name,verts,faces,material)
    s=ob.modifiers.new("Limb smoothing","SUBSURF")
    s.levels=2; s.render_levels=2
    return ob

def tube_curve(name, points, radius, material, resolution=12):
    c=bpy.data.curves.new(name,"CURVE")
    c.dimensions="3D"; c.resolution_u=24
    c.bevel_depth=radius; c.bevel_resolution=5
    s=c.splines.new("BEZIER")
    s.bezier_points.add(len(points)-1)
    for bp,co in zip(s.bezier_points,points):
        bp.co=co; bp.handle_left_type="AUTO"; bp.handle_right_type="AUTO"
    ob=bpy.data.objects.new(name,c)
    bpy.context.collection.objects.link(ob)
    ob.data.materials.append(material)
    return ob

# ---------------- BODY CORE ----------------
# A continuous torso/pelvis silhouette, front faces toward -Y.
loft("Body_Core",[
    (0.92,0,0,0.205,0.135),
    (1.02,0,0,0.275,0.165),
    (1.16,0,0,0.255,0.150),
    (1.31,0,0,0.215,0.125),
    (1.48,0,0,0.285,0.155),
    (1.64,0,0,0.315,0.165),
    (1.76,0,0,0.245,0.135),
    (1.86,0,0,0.105,0.095),
],M["skin"],sub=2)

# Neck and custom softly shaped head
loft("Neck",[
    (1.78,0,0,0.095,0.085),(1.91,0,0,0.095,0.085),
    (2.00,0,0,0.11,0.10)
],M["skin"],sub=2)
# head oval with tapered jaw rings
loft("Head",[
    (1.98,0,-0.012,0.075,0.085),
    (2.03,0,-0.012,0.145,0.135),
    (2.12,0,-0.005,0.195,0.165),
    (2.25,0,0.005,0.215,0.175),
    (2.38,0,0.018,0.195,0.16),
    (2.46,0,0.025,0.12,0.11),
    (2.49,0,0.025,0.025,0.025),
],M["skin"],sub=2)

# Ears
for side in (-1,1):
    uv("Ear", (side*0.205,-0.005,2.22),(0.045,0.045,0.075),M["skin"],sub=1)

# Arms with taper and rounded joints
for side in (-1,1):
    shoulder=(side*0.285,0,1.70)
    elbow=(side*0.385,-0.015,1.39)
    wrist=(side*0.405,-0.035,1.12)
    tapered_limb("Upper_Arm",shoulder,elbow,0.092,0.071,M["skin"],0.88)
    uv("Elbow",elbow,(0.073,0.072,0.073),M["skin"],sub=1)
    tapered_limb("Forearm",elbow,wrist,0.071,0.052,M["skin"],0.9)
    uv("Hand",(side*0.41,-0.045,1.045),(0.061,0.040,0.085),M["skin"],sub=1)
    # subtle fingers, grouped close to avoid a blocky mitten
    for f in range(4):
        x=side*(0.385+f*0.016)
        tapered_limb("Finger",(x,-0.065,1.03),(x+side*0.004,-0.067,0.985),
                     0.012,0.009,M["skin"],0.85,n=12)

# Legs
for side in (-1,1):
    hip=(side*0.145,0,0.98)
    knee=(side*0.155,-0.005,0.54)
    ankle=(side*0.16,0,0.13)
    tapered_limb("Thigh",hip,knee,0.125,0.088,M["skin"],0.92)
    uv("Knee",knee,(0.09,0.09,0.095),M["skin"],sub=1)
    tapered_limb("Calf",knee,ankle,0.083,0.052,M["skin"],0.9)
    uv("Shoe",(side*0.16,-0.075,0.075),(0.095,0.17,0.065),M["shoe"],sub=1)

# ---------------- OUTFIT ----------------
# Tailored top sits over torso; modest neckline and short sleeves.
loft("Tailored_Top",[
    (1.28,0,-0.004,0.22,0.133),
    (1.39,0,-0.004,0.245,0.145),
    (1.52,0,-0.004,0.292,0.158),
    (1.66,0,-0.004,0.31,0.164),
    (1.76,0,-0.004,0.235,0.13),
],M["top"],sub=2)
# sleeves
for side in (-1,1):
    uv("Sleeve",(side*0.30,-0.002,1.67),(0.12,0.145,0.105),M["top"],rot=(0,side*0.18,0),sub=1)
# skirt as a flared ring mesh
loft("Flared_Skirt",[
    (0.91,0,0,0.355,0.255),
    (1.00,0,0,0.315,0.225),
    (1.12,0,0,0.255,0.18),
    (1.20,0,0,0.245,0.17),
],M["skirt"],sub=2)
# hem piping and pleat lines
for i in range(16):
    ang=2*math.pi*i/16
    p1=(0.258*math.cos(ang),0.184*math.sin(ang),1.12)
    p2=(0.35*math.cos(ang),0.252*math.sin(ang),0.925)
    tube_curve("Skirt_Pleat",[p1,p2],0.006,M["trim"])
tube_curve("Skirt_Hem",[
    (0.355*math.cos(2*math.pi*i/48),0.255*math.sin(2*math.pi*i/48),0.92)
    for i in range(48)
],0.008,M["trim"])

# ---------------- FACE DETAILS ----------------
# Eyes placed on front plane. Small, balanced stylized features.
for side in (-1,1):
    x=side*0.083
    uv("Eye_White",(x,-0.158,2.235),(0.050,0.020,0.066),M["white"],sub=1)
    uv("Iris",(x,-0.177,2.232),(0.029,0.012,0.046),M["eye"],sub=1)
    uv("Pupil",(x,-0.187,2.232),(0.014,0.008,0.030),M["hair"],sub=1)
    uv("Eye_Glint",(x-0.009,-0.195,2.251),(0.007,0.004,0.010),M["white"],sub=0)
    tube_curve("Upper_Lash",[(x-0.050,-0.168,2.245),(x,-0.181,2.29),(x+0.048,-0.168,2.245)],0.008,M["hair"])
    tube_curve("Brow",[(x-0.045,-0.151,2.315),(x,-0.165,2.326),(x+0.045,-0.151,2.315)],0.008,M["hair"])
uv("Nose",(0,-0.173,2.16),(0.014,0.018,0.023),M["skin"],sub=1)
tube_curve("Mouth",[(-0.025,-0.164,2.095),(0,-0.178,2.09),(0.025,-0.164,2.095)],0.005,M["eye"])

# ---------------- HAIR SILHOUETTE ----------------
# Skull cap, rear volume, face-framing locks and long tied ponytail.
uv("Hair_Cap",(0,0.025,2.405),(0.222,0.19,0.145),M["hair"],sub=2)
uv("Hair_Back",(0,0.105,2.245),(0.225,0.105,0.275),M["hair"],sub=2)
# Layered bangs, swept toward the forehead
tube_curve("Bang_Left",[(-0.18,-0.105,2.47),(-0.13,-0.171,2.38),(-0.075,-0.176,2.27)],0.044,M["hair"])
tube_curve("Bang_Center",[(-0.07,-0.14,2.49),(-0.015,-0.185,2.405),(0.015,-0.18,2.30)],0.047,M["hair"])
tube_curve("Bang_Right",[(0.12,-0.12,2.47),(0.16,-0.17,2.37),(0.105,-0.176,2.25)],0.042,M["hair"])
# Side locks
for side in (-1,1):
    tube_curve("Face_Lock",[(side*0.19,-0.065,2.40),(side*0.205,-0.12,2.25),(side*0.18,-0.095,2.04)],0.035,M["hair"])
# Ponytail tie and multiple tapered flowing strands
uv("Ponytail_Tie",(0.02,0.19,2.32),(0.065,0.055,0.06),M["trim"],sub=1)
tube_curve("Ponytail_Core",[(0.02,0.18,2.32),(0.06,0.31,2.15),(0.12,0.35,1.94),(0.19,0.30,1.75)],0.075,M["hair"])
tube_curve("Ponytail_Lock_A",[(0.015,0.20,2.31),(0.025,0.36,2.13),(0.075,0.40,1.96),(0.13,0.34,1.78)],0.032,M["hair_glint"])
tube_curve("Ponytail_Lock_B",[(0.04,0.21,2.31),(0.11,0.34,2.12),(0.18,0.36,1.94),(0.23,0.28,1.78)],0.028,M["hair"])
tube_curve("Ponytail_Lock_C",[(0.00,0.20,2.30),(-0.045,0.34,2.12),(-0.02,0.39,1.96),(0.04,0.32,1.80)],0.026,M["hair"])

# A small collar and front seam details
tube_curve("Collar",[
    (0.11*math.cos(2*math.pi*i/32),-0.13+0.015*math.sin(2*math.pi*i/32),1.755)
    for i in range(32)
],0.009,M["trim"])
tube_curve("Top_Seam",[(-0.19,-0.145,1.49),(0,-0.164,1.47),(0.19,-0.145,1.49)],0.006,M["trim"])

# ---------------- ORGANIZE ----------------
character=bpy.data.collections.new("COASTLINE_CHARACTER")
bpy.context.scene.collection.children.link(character)
for ob in list(bpy.context.scene.objects):
    if ob.type in {"MESH","CURVE"}:
        for col in list(ob.users_collection): col.objects.unlink(ob)
        character.objects.link(ob)

# Preview camera and lighting (not included in game export)
if ADD_PREVIEW_CAMERA:
    bpy.ops.object.camera_add(location=(3.8,-7.5,2.45))
    cam=bpy.context.object
    cam.name="Preview_Camera"
    target=Vector((0,0,1.35))
    cam.rotation_euler=(target-cam.location).to_track_quat("-Z","Y").to_euler()
    cam.data.lens=55
    bpy.context.scene.camera=cam
    bpy.ops.object.light_add(type="AREA",location=( -3,-4,5))
    key=bpy.context.object; key.name="Preview_Key"; key.data.energy=450; key.data.shape="DISK"; key.data.size=4
    key.rotation_euler=(Vector((0,0,1.4))-key.location).to_track_quat("-Z","Y").to_euler()
    bpy.ops.object.light_add(type="AREA",location=(3,2,3.5))
    fill=bpy.context.object; fill.name="Preview_Fill"; fill.data.energy=250; fill.data.size=3
    fill.rotation_euler=(Vector((0,0,1.4))-fill.location).to_track_quat("-Z","Y").to_euler()

# Select only the character for export.
bpy.ops.object.select_all(action="DESELECT")
for ob in character.objects:
    ob.select_set(True)
bpy.context.view_layer.objects.active=next(iter(character.objects))

# Export GLB beside the saved .blend file.
out_dir=bpy.path.abspath("//")
if not out_dir or out_dir=="//":
    out_dir=os.path.expanduser("~/Desktop")
out_path=os.path.join(out_dir,EXPORT_FILE)
bpy.ops.export_scene.gltf(
    filepath=out_path,
    export_format="GLB",
    use_selection=True,
    export_yup=True,
    export_apply=False,
    export_animations=False
)
print("COASTLINE v2 exported:",out_path)
