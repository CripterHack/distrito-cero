"""Import each neutral street GLB, record Blender's normals and render two registered portraits."""
import argparse
from hashlib import sha256
from pathlib import Path
import sys

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools/qa'))
from assemble_cast_studio import add_portrait, import_actor


def portrait(source, output):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    rig = import_actor(source, 0, 'Residente del Mercado', 'Reposo', 6)
    scene.frame_set(6)
    actor = bpy.data.objects[source.stem]
    mesh = actor.data
    evaluated = actor.evaluated_get(bpy.context.evaluated_depsgraph_get())
    assert mesh.has_custom_normals and evaluated.data.has_custom_normals
    # Blender stores imported split normals on face corners, in Z-up object space.
    np.savez(output.with_suffix('.npz'), glb=sha256(source.read_bytes()).hexdigest(),
             blender=bpy.app.version_string,
             positions=[mesh.vertices[loop.vertex_index].co[:] for loop in mesh.loops],
             normals=[corner.vector[:] for corner in mesh.corner_normals])

    name = add_portrait(scene, rig, 'Residente', .088)
    view = bpy.data.scenes[name]
    # Preserve the five pixels of filter padding from the v0.20.38 reference.
    view.render.use_border = True
    view.render.border_min_y = 1 - 410 / 620
    view.render.border_max_y = 1 - 125 / 620
    view.render.filepath = str(output.with_suffix('.png'))
    bpy.ops.render.render(write_still=True, scene=name)

    # Second pass isolates the surface from the UVs, pigment and normal map.
    clay = bpy.data.materials.new('Arcilla')
    clay.use_nodes = True
    nodes = clay.node_tree.nodes
    shader = nodes.new('ShaderNodeBsdfDiffuse')
    shader.inputs['Color'].default_value = (.4, .4, .4, 1)
    clay.node_tree.links.new(shader.outputs[0], nodes['Material Output'].inputs['Surface'])
    view.view_layers[0].material_override = clay
    view.render.film_transparent = True
    view.render.image_settings.color_mode = 'RGBA'
    view.render.filepath = str(output.with_name(output.name + '-arcilla.png'))
    bpy.ops.render.render(write_still=True, scene=name)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('modelos', type=Path)
    parser.add_argument('salida', type=Path)
    parser.add_argument('--solo-cercana', action='store_true')
    args = parser.parse_args(sys.argv[sys.argv.index('--') + 1:])
    args.salida.mkdir(parents=True, exist_ok=True)
    levels = ('lod0',) if args.solo_cercana else ('lod0', 'lod1')
    for lod in levels:
        portrait((args.modelos / lod / f'residente-mercado-{lod}.glb').resolve(),
                 (args.salida / lod).resolve())
