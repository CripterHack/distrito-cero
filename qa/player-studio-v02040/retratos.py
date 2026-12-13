"""Render both exported players with the same camera and clay pass as the Mercado resident."""
import argparse
from hashlib import sha256
from math import radians
from pathlib import Path
import sys

import bpy
from mathutils import Matrix, Vector
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools/qa'))
from assemble_cast_studio import add_portrait, aim, import_actor


def portrait(model, label, dest, player=True):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    idle, clips, height = ('Idle procedural', 11, .039) if player else ('Reposo', 6, .088)
    rig_name = import_actor(model, 0, label, idle, clips)
    scene.frame_set(1)
    actor = bpy.data.objects['face' if player else model.stem]
    assert actor.data.has_custom_normals
    # Check the original split normals and positions after import in Blender's Z-up space.
    mesh = actor.data
    view = bpy.data.scenes[add_portrait(scene, rig_name, label, height)]
    camera = view.camera
    assert camera.data.lens == 85 and view.cycles.samples == 48
    assert view.frame_current == 1 and view.cycles.seed == 0
    centre = camera.location - Vector((.045, -1.05, .025))
    np.savez(dest.with_suffix('.npz'),
             blender=bpy.app.version_string, glb=sha256(model.read_bytes()).hexdigest(),
             positions=[mesh.vertices[loop.vertex_index].co[:] for loop in mesh.loops],
             normals=[corner.vector[:] for corner in mesh.corner_normals],
             target=centre, pose=[bone.matrix[:] for bone in bpy.data.objects[rig_name].pose.bones])

    clay = bpy.data.materials.new('Arcilla')
    clay.use_nodes = True
    tree = clay.node_tree
    diffuse = tree.nodes.new('ShaderNodeBsdfDiffuse')
    diffuse.inputs['Color'].default_value = (.4, .4, .4, 1)
    tree.links.new(diffuse.outputs[0], tree.nodes['Material Output'].inputs['Surface'])
    for angle, name in ((0, 'frente'), (45, 'oblicua')):
        if angle:
            camera.location = centre + Matrix.Rotation(radians(angle), 3, 'Z') @ (camera.location - centre)
            aim(camera, centre)
        for material, kind in ((None, 'color'), (clay, 'arcilla')):
            view.view_layers[0].material_override = material
            view.render.filepath = str(dest.with_name(f'{dest.name}-{name}-{kind}.png'))
            bpy.ops.render.render(write_still=True, scene=view.name)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('perfiles', type=Path)
    parser.add_argument('salida', type=Path)
    parser.add_argument('--residente', type=Path, help='Render the reference once with the original players')
    args = parser.parse_args(sys.argv[sys.argv.index('--') + 1:])
    out = args.salida.resolve()
    out.mkdir(parents=True)
    for name, label in (('nomada-urbano', 'Nómada'), ('aurora-entallado', 'Aurora')):
        portrait(args.perfiles.resolve() / f'{name}.glb', label, out / name)
    if args.residente:
        portrait(args.residente.resolve(), 'Residente', out / 'residente', player=False)
