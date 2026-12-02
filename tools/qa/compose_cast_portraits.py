"""Lay out the native-size PNGs produced by assemble_cast_studio.py --portraits."""

import argparse
from pathlib import Path

from PIL import Image, ImageDraw

from compose_player_comparison import INK, MUTED, PAPER, label, load


ACTORS = (('nomada', 'Nómada'), ('residente', 'Residente del Mercado'), ('aurora', 'Aurora'))


def sheet(rows, path):
    margin, gap, header, row_header = 22, 8, 95, 38
    width, height = 500, 620
    output = Image.new('RGB', (2 * margin + 3 * width + 2 * gap,
                               header + (height + row_header) * len(rows) + margin), PAPER)
    draw = ImageDraw.Draw(output)
    label(draw, (margin, 10), 'Retratos del Mercado', 31, True, INK)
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
    args = parser.parse_args()
    if bool(args.before) != bool(args.before_version):
        parser.error('--before and --before-version are used together')
    args.output.mkdir(parents=True, exist_ok=True)
    current = (args.version, args.current)
    sheet([current], args.output / 'estudio-rostros.webp')
    if args.before:
        sheet([(args.before_version, args.before), current], args.output / 'estudio-comparativa.webp')
