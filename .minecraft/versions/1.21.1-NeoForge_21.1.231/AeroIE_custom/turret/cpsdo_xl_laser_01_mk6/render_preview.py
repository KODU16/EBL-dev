import bpy
import os
from mathutils import Vector, Matrix

BASE = os.path.dirname(os.path.abspath(__file__))
FILES = ("base.obj", "turret.obj", "gun.obj")
FIREPOINTS = ((0.0, 2.095927, 4.621565),
              (-1.629942, 2.095927, 4.621565),
              (1.629942, 2.095927, 4.621565))

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
objs = []
for name in FILES:
    bpy.ops.wm.obj_import(filepath=os.path.join(BASE, name))
    objs += [o for o in bpy.context.selected_objects if o.type == 'MESH']

mn = Vector((1e9, 1e9, 1e9))
mx = Vector((-1e9, -1e9, -1e9))
for o in objs:
    for corner in o.bound_box:
        w = o.matrix_world @ Vector(corner)
        mn = Vector((min(mn[i], w[i]) for i in range(3)))
        mx = Vector((max(mx[i], w[i]) for i in range(3)))
center = (mn + mx) / 2
size = max(mx - mn)


def to_blender(p):
    return Vector((p[0], -p[2], p[1]))


for i, fp in enumerate(FIREPOINTS, 1):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.09, location=to_blender(fp))
    marker = bpy.context.active_object
    marker.name = f"firepoint{i}"
    marker.color = (1.0, 0.32, 0.0, 1.0)
    objs.append(marker)

scene.render.engine = 'BLENDER_WORKBENCH'
shading = scene.display.shading
shading.light = 'STUDIO'
shading.color_type = 'TEXTURE'
shading.show_shadows = True
shading.show_cavity = True
shading.cavity_type = 'BOTH'
shading.show_object_outline = True
shading.background_type = 'VIEWPORT'
shading.background_color = (0.95, 0.96, 0.98)
scene.display.render_aa = '8'
scene.view_settings.view_transform = 'Standard'
scene.render.resolution_x = 1400
scene.render.resolution_y = 1000
scene.render.resolution_percentage = 100

for o in objs:
    if o.type == 'MESH':
        o.color = (0.72, 0.74, 0.78, 1.0)


def render_view(name, direction, up=(0, 0, 1), color_type='TEXTURE', framed=None):
    shading.color_type = color_type
    cam_data = bpy.data.cameras.new(name)
    cam_data.type = 'ORTHO'
    cam_data.ortho_scale = (framed or size) * 1.22
    cam = bpy.data.objects.new(name, cam_data)
    scene.collection.objects.link(cam)
    d = Vector(direction).normalized()
    cam.location = center + d * (size * 4)
    forward = -d
    right = forward.cross(Vector(up))
    right.normalize()
    up2 = right.cross(forward)
    cam.matrix_world = Matrix.Translation(cam.location) @ Matrix(
        (right, up2, -forward)).transposed().to_4x4()
    scene.camera = cam
    scene.render.filepath = os.path.join(BASE, name + '.png')
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam, do_unlink=True)
    print('rendered', name)


render_view('preview_iso', (1.0, -1.15, 0.8))
render_view('preview_front', (0.0, -1.0, 0.04))
render_view('preview_side', (1.0, 0.0, 0.03))
render_view('preview_firepoints', (1.0, -1.15, 0.8), color_type='OBJECT')
