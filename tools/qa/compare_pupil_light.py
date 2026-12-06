"""Compare two registered Mercado ocular captures and assemble the native color plate."""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from check_pupil_light import LIGHTS, PROFILES, verify


def font(size, bold=False):
    return ImageFont.truetype('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf', size)


def compare(before, after, output):
    baseline, candidate = [json.loads((p/'mediciones.json').read_text()) for p in (before, after)]
    verify(baseline, True)
    verify(candidate, False)
    for key in ('camara', 'poses', 'perfiles', 'luz'):
        if baseline[key] != candidate[key]:
            raise ValueError('Capture condition changed: ' + key)
    # For each projected eye, derive the same tight crop from the baseline material pass.
    mask = np.asarray(Image.open(before/'id-ebano-gris-sol-frente.png').convert('RGB')).max(axis=2) > 160
    cols = np.flatnonzero(mask.any(axis=0))
    gap = int(np.argmax(np.diff(cols)))
    eye = cols[:gap+1]
    rows, _ = np.where(mask[:, eye])
    pad = 12
    box = [int(eye.min()-pad), int(rows.min()-pad), int(eye.max()+pad+1), int(rows.max()+pad+1)]
    width, height = ((box[2]-box[0])*2, (box[3]-box[1])*2)
    margin, top, gap_x, label = 20, 92, 12, 27
    plate = Image.new('RGB', (margin*2+width*4+gap_x*3, top+3*(height+label+12)+margin), '#172022')
    draw = ImageDraw.Draw(plate)
    draw.text((margin, 10), 'Pupila y borde del iris', font=font(25, True), fill='#ffffff')
    for col, title in enumerate(('Sol · v0.20.33', 'Sol · pupila revisada', 'Noche · v0.20.33', 'Noche · pupila revisada')):
        draw.text((margin+(width+gap_x)*col, 56), title, font=font(16), fill='#c4d0ce')
    names = ('Ébano · iris gris', 'Trigo · iris café', 'Marfil · iris verde')
    for i, (profile, name) in enumerate(zip(PROFILES, names)):
        y = top+(height+label+12)*i
        draw.text((margin, y), name, font=font(16, True), fill='#ffffff')
        for col, (folder, light) in enumerate(((before,'sol'),(after,'sol'),(before,'noche'),(after,'noche'))):
            with Image.open(folder/f'{profile}-{light}-frente.png') as im:
                crop = im.crop(box).resize((width,height), Image.Resampling.LANCZOS)
                plate.paste(crop, (margin+(width+gap_x)*col, y+label))
    # Changes must reach the final native RGB and stay within the projected eyes.
    around_eyes = np.asarray(Image.fromarray(mask).convert('L').filter(ImageFilter.MaxFilter(5))) > 0
    differences = {}
    for profile in PROFILES:
        for light in LIGHTS:
            key = f'{profile}-{light}-frente'
            rgb = [np.asarray(Image.open(path/(key+'.png')).convert('RGB')).astype('int16')
                   for path in (before, after)]
            changed = np.abs(rgb[0]-rgb[1]).max(axis=2) > 4
            outside = int((changed & ~around_eyes).sum())
            differences[key] = {'masDe4Niveles': int(changed.sum()), 'fueraDeLosOjos': outside}
            if changed.sum() < 15 or outside:
                raise ValueError(f'Unexpected RGB footprint in {key}: {differences[key]}')
    output.mkdir(parents=True, exist_ok=True)
    plate.save(output/'pupilas.webp', lossless=True, method=6)
    report = {'antes': baseline, 'despues': candidate, 'recorteNativo': box, 'diferenciasRGB': differences}
    (output/'mediciones.json').write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('before','after','output'):
        parser.add_argument('--'+name, type=Path, required=True)
    args = parser.parse_args()
    compare(args.before, args.after, args.output)
