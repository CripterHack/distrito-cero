"""Import each street GLB in Blender, register the eyes in bind pose, render pigment without lighting."""
import argparse
from pathlib import Path
import sys

import bpy
from mathutils import Vector


def render(source, output):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(source))
    scene = bpy.context.scene
    rig, = [obj for obj in scene.objects if obj.type == 'ARMATURE']
    assert len(rig.data.bones) == 49 and len(rig.animation_data.nla_tracks) == 6
    rig.data.pose_position = 'REST'
    for mat in bpy.data.materials:
        if not mat.use_nodes:
            continue
        tree = mat.node_tree
        pbr = next(node for node in tree.nodes if node.type == 'BSDF_PRINCIPLED')
        color = pbr.inputs['Base Color'].links[0].from_socket
        shader = tree.nodes.new('ShaderNodeEmission')
        tree.links.new(color, shader.inputs['Color'])
        surface = next(n for n in tree.nodes if n.type == 'OUTPUT_MATERIAL')
        tree.links.new(shader.outputs[0], surface.inputs['Surface'])
    target = Vector((0, 0, 1.716))
    bpy.ops.object.camera_add(location=target + Vector((0, -1.2, 0)))
    cam = bpy.context.object
    cam.rotation_euler = (target - cam.location).to_track_quat('-Z', 'Y').to_euler()
    cam.data.type, cam.data.ortho_scale = 'ORTHO', .135
    scene.camera = cam
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 4
    scene.cycles.use_denoising = False
    scene.render.resolution_x, scene.render.resolution_y = 540, 160
    scene.render.resolution_percentage = 100
    scene.view_settings.view_transform = 'Standard'
    scene.render.filepath = str(output)
    bpy.ops.render.render(write_still=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('models', type=Path, help='Directory containing negativo, neutro and positivo exports')
    parser.add_argument('v036', type=Path, help='Neutral street GLBs exported with v0.20.36')
    parser.add_argument('output', type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index('--') + 1:])
    args.output.mkdir(parents=True, exist_ok=False)
    for lod in (0, 1):
        relative = Path(f'lod{lod}/residente-mercado-lod{lod}.glb')
        render((args.v036 / relative).resolve(), (args.output / f'lod{lod}-v036.png').resolve())
        for pose in ('negativo', 'neutro', 'positivo'):
            source = args.models / pose / relative
            render(source.resolve(), (args.output / f'lod{lod}-{pose}.png').resolve())
