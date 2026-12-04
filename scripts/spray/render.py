"""Amber glass nasal-spray bottle with a Cellexa label, rendered in Blender (pip bpy).
usage: python3 render.py label.png out.png [samples] [width]"""
import sys, math
import bpy, bmesh
from mathutils import Vector

label_path, out_path = sys.argv[1], sys.argv[2]
samples = int(sys.argv[3]) if len(sys.argv) > 3 else 64
res = int(sys.argv[4]) if len(sys.argv) > 4 else 900

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene


def lathe(name, profile, segs=128, ribs=0, rib_depth=0.0):
    """Spin a (r, z) profile around Z. ribs>0 adds vertical ribs on every ring."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    rings = []
    for r, z in profile:
        ring = []
        for i in range(segs):
            a = 2 * math.pi * i / segs
            rr = r
            if ribs and r > 0:
                rr = r - rib_depth * (0.5 + 0.5 * math.cos(a * ribs))
            ring.append(bm.verts.new((rr * math.cos(a), rr * math.sin(a), z)))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for i in range(segs):
            j = (i + 1) % segs
            bm.faces.new((a[i], a[j], b[j], b[i]))
    for ring, flip in ((rings[0], True), (rings[-1], False)):
        if ring[0].co.xy.length > 1e-6:
            f = bm.faces.new(ring[::-1] if flip else ring)
    bm.normal_update()
    bm.to_mesh(me)
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    sc.collection.objects.link(ob)
    return ob


def arc(r0, z0, r1, z1, n=10, bulge=1.0):
    """Quarter-ish curve from (r0,z0) to (r1,z1), bowing outward."""
    pts = []
    for k in range(1, n + 1):
        t = k / n
        a = t * math.pi / 2
        pts.append((r1 + (r0 - r1) * math.cos(a) ** bulge, z0 + (z1 - z0) * math.sin(a)))
    return pts


# ---------- materials ----------
def mat_glass():
    m = bpy.data.materials.new("amber")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.85, 0.32, 0.06, 1)
    b.inputs["Transmission Weight"].default_value = 1.0
    b.inputs["Roughness"].default_value = 0.04
    b.inputs["IOR"].default_value = 1.5
    vol = nt.nodes.new("ShaderNodeVolumeAbsorption")
    vol.inputs["Color"].default_value = (0.75, 0.25, 0.04, 1)
    vol.inputs["Density"].default_value = 0.35
    nt.links.new(vol.outputs[0], nt.nodes["Material Output"].inputs["Volume"])
    return m


def mat_plastic(col=(0.93, 0.93, 0.92, 1), rough=0.32):
    m = bpy.data.materials.new("plastic")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = col
    b.inputs["Roughness"].default_value = rough
    b.inputs["Subsurface Weight"].default_value = 0.08
    b.inputs["Subsurface Radius"].default_value = (0.3, 0.3, 0.3)
    return m


def mat_label(path):
    m = bpy.data.materials.new("label")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(path)
    tex.interpolation = "Cubic"
    nt.links.new(tex.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.42
    b.inputs["Coat Weight"].default_value = 0.15
    return m


# ---------- bottle ----------
R, BODY = 1.1, 4.2
outer = [(0.0, 0.0), (0.95, 0.0)] + arc(0.95, 0.0, R, 0.15, 6)[0:0]
outer = [(0.0, 0.0), (0.96, 0.0), (1.05, 0.03), (1.09, 0.09), (R, 0.18), (R, BODY)]
# shoulder: from body to neck
for k in range(1, 13):
    t = k / 12
    a = t * math.pi / 2
    outer.append((0.56 + (R - 0.56) * math.cos(a), BODY + 0.62 * math.sin(a)))
outer += [(0.56, 5.15), (0.64, 5.18), (0.64, 5.3)]
glass = lathe("glass", outer, segs=160)
sol = glass.modifiers.new("solid", "SOLIDIFY")
sol.thickness = 0.09
sol.offset = -1
glass.data.materials.append(mat_glass())

# label: open cylinder segment, 270 degrees, UV wrapped, centred towards -Y (camera)
LZ0, LZ1, LR, SPAN = 1.18, 3.47, R + 0.012, 0.75
me = bpy.data.meshes.new("label")
bm = bmesh.new()
uv = bm.loops.layers.uv.new()
n = 200
cols = []
for i in range(n + 1):
    u = i / n
    a = -math.pi / 2 - SPAN * math.pi + u * 2 * math.pi * SPAN  # centre at -90deg (-Y)
    cols.append((u, bm.verts.new((LR * math.cos(a), LR * math.sin(a), LZ0)), bm.verts.new((LR * math.cos(a), LR * math.sin(a), LZ1))))
for (u0, a0, b0), (u1, a1, b1) in zip(cols, cols[1:]):
    f = bm.faces.new((a0, a1, b1, b0))
    for loop, (uu, vv) in zip(f.loops, ((u0, 0), (u1, 0), (u1, 1), (u0, 1))):
        loop[uv].uv = (uu, vv)
bm.normal_update()
bm.to_mesh(me)
for p in me.polygons:
    p.use_smooth = True
lab = bpy.data.objects.new("label", me)
sc.collection.objects.link(lab)
lab.data.materials.append(mat_label(label_path))
# make sure normals face outward
bpy.context.view_layer.objects.active = lab
lab.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.object.mode_set(mode="OBJECT")

white = mat_plastic()
# ribbed screw collar
collar = lathe("collar", [(0.0, 5.02), (0.70, 5.02), (0.76, 5.06), (0.76, 5.86), (0.72, 5.92), (0.0, 5.92)], segs=240, ribs=60, rib_depth=0.025)
collar.data.materials.append(white)
# finger flange
flange = lathe("flange", [(0.0, 5.92), (0.86, 5.92), (0.93, 5.96), (0.93, 6.04), (0.86, 6.08), (0.0, 6.08)], segs=160)
flange.data.materials.append(white)
# actuator / nozzle, tapering to a rounded tip
noz = [(0.0, 6.08), (0.42, 6.08), (0.42, 6.35), (0.36, 6.45)]
for k in range(1, 9):
    t = k / 8
    noz.append((0.36 - 0.12 * t, 6.45 + 1.05 * t))
for k in range(1, 7):
    a = k / 6 * math.pi / 2
    noz.append((0.24 * math.cos(a), 7.5 + 0.12 * math.sin(a)))
nozzle = lathe("nozzle", noz, segs=160)
nozzle.data.materials.append(white)

# group, tilt
root = bpy.data.objects.new("root", None)
sc.collection.objects.link(root)
for ob in (glass, lab, collar, flange, nozzle):
    ob.parent = root
root.rotation_euler = (math.radians(4), math.radians(-12), math.radians(0))
root.location = (0, 0, -3.8)

# ---------- camera & light ----------
cam_d = bpy.data.cameras.new("cam")
cam_d.lens = 150
cam = bpy.data.objects.new("cam", cam_d)
sc.collection.objects.link(cam)
cam.location = (0, -44, 1.2)
cam.rotation_euler = (math.radians(90 - 1.6), 0, 0)
sc.camera = cam


def area(name, loc, size, energy, col=(1, 1, 1)):
    d = bpy.data.lights.new(name, "AREA")
    d.size = size
    d.energy = energy
    d.color = col
    o = bpy.data.objects.new(name, d)
    sc.collection.objects.link(o)
    o.location = loc
    direction = Vector((0, 0, 0)) - Vector(loc)
    o.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


area("key", (-9, -10, 6), 8, 2600)
area("fill", (10, -8, 2), 10, 1200, (0.95, 0.97, 1.0))
area("rim", (4, 9, 5), 6, 1800)
area("top", (0, -2, 12), 6, 700)
world = bpy.data.worlds.new("w")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.82, 0.85, 0.9, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.55
sc.world = world

sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = samples
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 12
sc.cycles.transmission_bounces = 12
sc.render.film_transparent = True
sc.cycles.film_transparent_glass = False
sc.render.resolution_x = res
sc.render.resolution_y = int(res * 1.25)
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGBA"
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Medium High Contrast"
sc.render.filepath = out_path
bpy.ops.render.render(write_still=True)
