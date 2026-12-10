"""Render the exported resident's blink with the established pigment and portrait cameras."""
import argparse
from pathlib import Path
import sys

import bpy

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools/qa'))
from assemble_cast_studio import add_portrait, import_actor
sys.path.insert(0, str(ROOT / 'qa/portable-resident-gaze-v02037'))
from estudio import render as render_pigment

POSES = ('abierto', 'medio', 'cerrado')
CONTROLS = ('abierto-negativo', 'abierto-positivo', 'cerrado-negativo', 'cerrado-positivo')


def portrait(source, output):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    rig = import_actor(source, 0, 'Residente del Mercado', 'Reposo', 6)
    scene.frame_set(6)
    name = add_portrait(scene, rig, 'Residente', .088)
    view = bpy.data.scenes[name]
    # Render the plate's native 500 x 275 portrait crop with a few rows of filter padding.
    view.render.use_border = True
    view.render.border_min_y = 1 - 410 / 620
    view.render.border_max_y = 1 - 125 / 620
    view.render.filepath = str(output)
    bpy.ops.render.render(write_still=True, scene=name)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('modelos', type=Path)
    parser.add_argument('v037', type=Path, help='Directorio con los GLB neutrales de v0.20.37')
    parser.add_argument('salida', type=Path)
    parser.add_argument('--camara', choices=('ambas', 'pigmento', 'retrato'), default='ambas')
    args = parser.parse_args(sys.argv[sys.argv.index('--') + 1:])
    args.salida.mkdir(parents=True, exist_ok=True)
    for lod in (0, 1):
        relative = Path(f'lod{lod}/residente-mercado-lod{lod}.glb')
        if args.camara in ('ambas', 'pigmento'):
            render_pigment((args.v037 / relative).resolve(), (args.salida / f'lod{lod}-v037.png').resolve())
            for pose in (*POSES, *CONTROLS):
                model = (args.modelos / pose / relative).resolve()
                render_pigment(model, (args.salida / f'lod{lod}-{pose}.png').resolve())
        if args.camara in ('ambas', 'retrato'):
            portrait((args.v037 / relative).resolve(), (args.salida / f'retrato-lod{lod}-v037.png').resolve())
            for pose in POSES:
                model = (args.modelos / pose / relative).resolve()
                portrait(model, (args.salida / f'retrato-lod{lod}-{pose}.png').resolve())
