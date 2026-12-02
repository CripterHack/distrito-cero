"""Open two exported player profiles and the near resident together in metric Blender space."""
import argparse
import sys
from pathlib import Path

import bpy
from mathutils import Vector


def aim(obj, point):
    obj.rotation_euler = (Vector(point) - obj.location).to_track_quat('-Z', 'Y').to_euler()


def import_actor(path, x, label, idle, expected_actions):
    previous = set(bpy.context.scene.objects)
    bpy.ops.import_scene.gltf(filepath=str(path))
    objects = set(bpy.context.scene.objects) - previous
    rig, = [o for o in objects if o.type == 'ARMATURE']
    tracks = list(rig.animation_data.nla_tracks)
    assert len(rig.data.bones) == 49 and len(tracks) == expected_actions, label
    # Blender appends .001 to duplicate datablock names. Track names belong to each armature.
    poses = {track.name: track.strips[0].action for track in tracks}
    for track in tracks:
        track.mute = True
    rig.animation_data.action = poses[idle]
    anchor = bpy.data.objects.new(label, None)
    bpy.context.collection.objects.link(anchor)
    for obj in objects:
        if obj.parent is None:
            obj.parent = anchor
    anchor.location.x = x
    return rig.name


def add_portrait(scene, rig_name, label, eye_height):
    """Link the original actor into a metric headshot with the same camera and lights for all three."""
    rig = bpy.data.objects[rig_name]
    root = rig
    while root.parent:
        root = root.parent
    portrait = bpy.data.scenes.new('Retrato · ' + label)
    portrait.unit_settings.system = 'METRIC'
    for obj in (root, *root.children_recursive):
        portrait.collection.objects.link(obj)
    portrait.frame_set(scene.frame_current)
    # The two rigs put the head bone's origin at different heights below the eyes.
    # Register the eye line in the baseline idle pose and keep this framing for later versions.
    centre = rig.matrix_world @ rig.pose.bones['head'].head + Vector((0, -.070, eye_height - .019))
    camera = bpy.data.objects.new('85 mm · ' + label, bpy.data.cameras.new(label))
    portrait.collection.objects.link(camera)
    camera.location = centre + Vector((.045, -1.05, .025))
    camera.data.lens = 85
    camera.data.sensor_fit = 'VERTICAL'
    camera.data.sensor_height = 32
    aim(camera, centre)
    portrait.camera = camera

    portrait.world = bpy.data.worlds.new('Gris neutro · ' + label)
    portrait.world.use_nodes = True
    ambient = portrait.world.node_tree.nodes.get('Background')
    ambient.inputs['Color'].default_value = (.36, .36, .36, 1)
    ambient.inputs['Strength'].default_value = .22
    for name, offset, watts, width in (
        ('Ventana', (-.85, -1.05, .65), 40, .80),
        ('Rebote', (.96, -.8, .12), 12, .96),
        ('Recorte', (.60, .59, .68), 19, .62),
    ):
        light = bpy.data.lights.new(name, 'AREA')
        light.energy, light.shape, light.size = watts, 'DISK', width
        lamp = bpy.data.objects.new(name + ' · ' + label, light)
        portrait.collection.objects.link(lamp)
        lamp.location = centre + Vector(offset)
        aim(lamp, centre)
    portrait.render.engine = 'CYCLES'
    portrait.cycles.device = 'CPU'
    portrait.cycles.samples = 48
    portrait.cycles.use_denoising = False
    portrait.render.resolution_x, portrait.render.resolution_y = 500, 620
    portrait.render.resolution_percentage = 100
    portrait.render.image_settings.file_format = 'PNG'
    return portrait.name


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('nomada', type=Path)
    parser.add_argument('residente', type=Path)
    parser.add_argument('aurora', type=Path)
    parser.add_argument('blend', type=Path)
    parser.add_argument('--render', type=Path)
    parser.add_argument('--portraits', type=Path, help='Create three editable portrait scenes and render their PNGs to a new directory')
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    blend = args.blend.resolve()
    if blend.exists() or (args.render and args.render.exists()) or (args.portraits and args.portraits.exists()):
        raise FileExistsError("Use a new studio output")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = 'METRIC'
    rigs = [
        import_actor(args.nomada.resolve(), -.84, 'Nómada · Urbano', 'Idle procedural', 11),
        import_actor(args.residente.resolve(), 0, 'Residente del Mercado', 'Reposo', 6),
        import_actor(args.aurora.resolve(), .84, 'Aurora · Entallado', 'Idle procedural', 11),
    ]
    scene.frame_set(6)
    bpy.ops.mesh.primitive_plane_add(size=100)
    floor = bpy.context.object
    floor.name = 'Suelo'
    floor_material = bpy.data.materials.new('Gris cálido')
    floor_material.diffuse_color = (.14,.13,.12,1)
    floor.data.materials.append(floor_material)
    scene.world = bpy.data.worlds.new('Luz ambiente')
    scene.world.use_nodes = True
    world = scene.world.node_tree.nodes.get('Background')
    world.inputs['Color'].default_value = (.62,.68,.77,1)
    world.inputs['Strength'].default_value = .32
    for name, pos, color, power, size in [
        ('Principal',(-2.5,-4,4), (1,.87,.76), 370, 3.1),
        ('Relleno',(2.9,-2.8,2.3), (.70,.82,1), 180, 3.6),
        ('Contraluz',(.3,2.4,3.5), (1,.95,.89), 350, 2.8),
    ]:
        bpy.ops.object.light_add(type='AREA', location=pos)
        lamp = bpy.context.object
        lamp.name = name
        lamp.data.energy, lamp.data.color, lamp.data.shape, lamp.data.size = power, color, 'DISK', size
        aim(lamp,(0,0,1.1))
    bpy.ops.object.camera_add(location=(0,-6.3,1.51))
    camera = bpy.context.object
    camera.data.type, camera.data.ortho_scale = 'ORTHO',3.22
    aim(camera,(0,0,.95))
    scene.camera = camera
    scene.render.engine = 'CYCLES'
    scene.cycles.device, scene.cycles.samples, scene.cycles.use_denoising = 'CPU', 24, False
    scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = 1152,760,100
    scene.render.image_settings.file_format = 'PNG'
    portraits = []
    if args.portraits:
        for name, label, eye_height in zip(rigs, ('Nómada', 'Residente', 'Aurora'), (.039, .088, .039)):
            portraits.append(add_portrait(scene, name, label, eye_height))
    for area in bpy.context.screen.areas:
        if area.type == 'VIEW_3D':
            area.spaces.active.region_3d.view_perspective = 'CAMERA'
    bpy.ops.file.pack_all()
    blend.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(blend),compress=True)
    bpy.ops.wm.open_mainfile(filepath=str(blend))
    for name in rigs:
        assert len(bpy.data.objects[name].data.bones) == 49
    for img in bpy.data.images:
        if img.type == 'IMAGE' and img.source == 'FILE':
            assert img.packed_file, img.name
    if args.render:
        bpy.context.scene.render.filepath = str(args.render.resolve())
        bpy.ops.render.render(write_still=True)
    if args.portraits:
        args.portraits.mkdir(parents=True)
        for name, filename in zip(portraits, ('nomada', 'residente', 'aurora')):
            portrait = bpy.data.scenes[name]
            portrait.render.filepath = str((args.portraits / (filename + '.png')).resolve())
            bpy.ops.render.render(write_still=True, scene=name)


if __name__ == '__main__':
    main()
