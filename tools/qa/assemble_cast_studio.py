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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('nomada', type=Path)
    parser.add_argument('residente', type=Path)
    parser.add_argument('aurora', type=Path)
    parser.add_argument('blend', type=Path)
    parser.add_argument('--render', type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    blend = args.blend.resolve()
    if blend.exists() or (args.render and args.render.exists()):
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


if __name__ == '__main__':
    main()
