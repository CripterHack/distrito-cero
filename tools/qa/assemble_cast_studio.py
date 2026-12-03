"""Open two exported player profiles and the near resident together in metric Blender space."""
import argparse
import math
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


def add_portrait(scene, rig_name, label, eye_height, crown=False):
    """Link the original actor into a metric headshot with the same camera and lights for all three."""
    rig = bpy.data.objects[rig_name]
    root = rig
    while root.parent:
        root = root.parent
    portrait = bpy.data.scenes.new(('Coronilla · ' if crown else 'Retrato · ') + label)
    portrait.unit_settings.system = 'METRIC'
    for obj in (root, *root.children_recursive):
        portrait.collection.objects.link(obj)
    portrait.frame_set(scene.frame_current)
    # The two rigs put the head bone's origin at different heights below the eyes.
    # Register the eye line in the baseline idle pose and keep this framing for later versions.
    centre = rig.matrix_world @ rig.pose.bones['head'].head + Vector((0, -.070, eye_height - .019))
    camera = bpy.data.objects.new('85 mm · ' + label, bpy.data.cameras.new(label))
    portrait.collection.objects.link(camera)
    target = centre
    if crown:
        # A little behind the frontal hairline, above the eyes. Keep registration independent of the hairstyle.
        target = centre + Vector((0, .048, .075))
        camera.location = target + Vector((.36, -.56, .46))
    else:
        camera.location = target + Vector((.045, -1.05, .025))
    camera.data.lens = 85
    camera.data.sensor_fit = 'VERTICAL'
    camera.data.sensor_height = 32
    aim(camera, target)
    portrait.camera = camera
    if crown:
        # One turn in five seconds. The first frame is the registered still.
        pivot = bpy.data.objects.new('Órbita · ' + label, None)
        portrait.collection.objects.link(pivot)
        pivot.location = target
        camera.parent = pivot
        camera.location -= target
        first = scene.frame_current
        period = 5 * portrait.render.fps
        pivot.keyframe_insert('rotation_euler', index=2, frame=first)
        pivot.rotation_euler.z = math.tau
        pivot.keyframe_insert('rotation_euler', index=2, frame=first + period)
        for key in pivot.animation_data.action.fcurves[0].keyframe_points:
            key.interpolation = 'LINEAR'
        portrait.frame_start, portrait.frame_end = first, first + period - 1
        portrait.frame_set(first)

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
    parser.add_argument('--crowns', type=Path, help='Create three elevated three-quarter hair views and render their PNGs to a new directory')
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    blend = args.blend.resolve()
    destinations = [p.resolve() for p in (blend, args.render, args.portraits, args.crowns) if p]
    if any(p.exists() for p in destinations) or len(set(destinations)) != len(destinations):
        raise FileExistsError("Use a new studio output")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = 'METRIC'
    rigs = [
        import_actor(args.nomada.resolve(), -.84, 'Nómada · Urbano', 'Idle procedural', 11),
        import_actor(args.residente.resolve(), 0, 'Residente del Mercado', 'Reposo', 6),
        import_actor(args.aurora.resolve(), .84, 'Aurora · Entallado', 'Idle procedural', 11),
    ]
    # Frame 6 is the existing face benchmark. The orbit opens on the first playable frame.
    scene.frame_set(1 if args.crowns else 6)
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
    captures = []
    for directory, crown in ((args.portraits, False), (args.crowns, True)):
        if not directory:
            continue
        directory.mkdir(parents=True)
        for name, label, filename, eye_height in zip(rigs, ('Nómada', 'Residente', 'Aurora'),
                                                      ('nomada', 'residente', 'aurora'), (.039, .088, .039)):
            view = add_portrait(scene, name, label, eye_height, crown)
            captures.append((view, directory / (filename + '.png')))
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
    for view, output in captures:
        bpy.data.scenes[view].render.filepath = str(output.resolve())
        bpy.ops.render.render(write_still=True, scene=view)


if __name__ == '__main__':
    main()
