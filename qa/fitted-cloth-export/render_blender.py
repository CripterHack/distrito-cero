"""Blender background script. Arguments after -- are an input GLB and an output filename prefix."""
import sys
from pathlib import Path

import bpy
from mathutils import Vector


def aim(obj, point):
    obj.rotation_euler = (Vector(point) - obj.location).to_track_quat('-Z', 'Y').to_euler()


source, prefix = map(Path, sys.argv[sys.argv.index('--') + 1:])
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = 24
scene.cycles.use_denoising = False
scene.render.threads_mode = 'FIXED'
scene.render.threads = 2
scene.render.resolution_x = 450
scene.render.resolution_y = 520
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.world = bpy.data.worlds.new('Studio')
scene.world.use_nodes = True
background = scene.world.node_tree.nodes.get('Background')
background.inputs['Color'].default_value = (0.14, 0.17, 0.20, 1)
background.inputs['Strength'].default_value = 0.58
bpy.ops.import_scene.gltf(filepath=str(source.resolve()))
for obj in scene.objects:
    if obj.type == 'ARMATURE':
        obj.data.pose_position = 'REST'

for location, power, size in [
    ((-2, -3, 3), 270, 2.1), ((1.8, 1.8, 2.7), 200, 1.8), ((2, -1, 1.7), 90, 1.6)
]:
    bpy.ops.object.light_add(type='AREA', location=location)
    light = bpy.context.object
    light.data.energy = power
    light.data.shape = 'DISK'
    light.data.size = size
    aim(light, (0, 0, 1.05))

bpy.ops.object.camera_add()
camera = bpy.context.object
camera.data.type = 'ORTHO'
camera.data.ortho_scale = 1.21
scene.camera = camera
for view, location in [('front', (0.76, -3.3, 1.29)), ('back', (-0.56, 3.30, 1.23))]:
    camera.location = location
    aim(camera, (0, 0, 1.03))
    scene.render.filepath = str(prefix.resolve()) + '-' + view + '.png'
    bpy.ops.render.render(write_still=True)
