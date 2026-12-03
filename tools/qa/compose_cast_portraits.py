"""Lay out the native-size PNGs produced by assemble_cast_studio.py --portraits."""

import argparse
from pathlib import Path

from PIL import Image, ImageDraw

from compose_player_comparison import INK, MUTED, PAPER, label, load


ACTORS = (('nomada', 'Nómada'), ('residente', 'Residente del Mercado'), ('aurora', 'Aurora'))


def sheet(rows, path, title='Retratos del Mercado'):
    margin, gap, header, row_header = 22, 8, 95, 38
    width, height = 500, 620
    output = Image.new('RGB', (2 * margin + 3 * width + 2 * gap,
                               header + (height + row_header) * len(rows) + margin), PAPER)
    draw = ImageDraw.Draw(output)
    label(draw, (margin, 10), title, 31, True, INK)
    for column, (_, actor) in enumerate(ACTORS):
        label(draw, (margin + column * (width + gap), 59), actor, 21, False, INK)
    for row, (version, directory) in enumerate(rows):
        top = header + row * (height + row_header)
        label(draw, (margin, top), version + ' · Blender', 17, False, MUTED)
        for column, (name, _) in enumerate(ACTORS):
            face = load(directory, name)
            if face.size != (width, height):
                raise ValueError(f'Unexpected portrait size for {name}: {face.size}')
            output.paste(face, (margin + column * (width + gap), top + row_header))
    output.save(path, lossless=True, method=6)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('current', type=Path)
    parser.add_argument('version')
    parser.add_argument('output', type=Path)
    parser.add_argument('--before', type=Path)
    parser.add_argument('--before-version')
    parser.add_argument('--crowns', action='store_true', help='Label the elevated three-quarter views from --crowns')
    args = parser.parse_args()
    if bool(args.before) != bool(args.before_version):
        parser.error('--before and --before-version are used together')
    args.output.mkdir(parents=True, exist_ok=True)
    current = (args.version, args.current)
    title = 'Cabello en tres cuartos' if args.crowns else 'Retratos del Mercado'
    stem = 'estudio-coronilla' if args.crowns else 'estudio-rostros'
    sheet([current], args.output / (stem + '.webp'), title)
    if args.before:
        comparison = 'estudio-coronilla-comparativa' if args.crowns else 'estudio-comparativa'
        sheet([(args.before_version, args.before), current], args.output / (comparison + '.webp'), title)
