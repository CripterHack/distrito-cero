"""Compare matched native portraits and compose two rows of unretouched crops."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

TONES = {'trigo': 'Trigo', 'ebano': 'Ébano', 'marfil': 'Marfil'}
LIGHT = {'day': 'Día', 'raking': 'Luz rasante'}


def font(size):
    try:
        return ImageFont.truetype('DejaVuSans.ttf', size)
    except OSError:
        return ImageFont.load_default(size=size)


def compare(old, new, output):
    output.mkdir(exist_ok=True, parents=True)
    poster = Image.new('RGB', (6 * 216 + 7 * 8, 695), '#f2f3ef')
    draw = ImageDraw.Draw(poster)
    title, label = font(26), font(16)
    draw.text((9, 6), 'Piel del jugador en la calle del Mercado', font=title, fill='#15221f')
    result = {'resolution': [852, 744], 'crop': [271, 221, 578, 601], 'frames': {}}
    for row, (light, light_name) in enumerate(LIGHT.items()):
        line = 45 + row * 323
        draw.text((9, line), light_name, font=label, fill='#344d40')
        line += 23
        for col, (tone, name) in enumerate(TONES.items()):
            key = light+'-'+tone
            images = [Image.open(folder/(key+'.png')).convert('RGB') for folder in (old,new)]
            if any(list(im.size) != result['resolution'] for im in images):
                raise ValueError('Capture resolution differs')
            a,b = map(np.asarray, images)
            # The face is the only change in this pair. Demand bit-identity for
            # the scene behind it in this static, offscreen sample.
            if not np.array_equal(a[10:90,:100], b[10:90,:100]):
                raise ValueError('Street background changed: '+key)
            metrics = {'pngSha256': [sha256((folder/(key+'.png')).read_bytes()).hexdigest() for folder in (old,new)]}
            for region, rect in {'mejilla':[317,405,357,447], 'menton':[388,540,455,563]}.items():
                x0,y0,x1,y1 = rect
                metrics[region] = {'rect': rect, 'lumaMediana': [round(float(np.median(i[y0:y1,x0:x1] @ [.2126,.7152,.0722])),2) for i in (a,b)]}
            result['frames'][key] = metrics
            for version, im in enumerate(images):
                x = 8 + (col*2+version)*224
                draw.text((x+1,line), name+' · '+('Antes','Después')[version], fill='#263830', font=label)
                poster.paste(im.crop(result['crop']).resize((216,267), Image.Resampling.LANCZOS), (x,line+23))
    for light in LIGHT:
        for index in (0,1):
            skin = [result['frames'][light+'-'+key]['mejilla']['lumaMediana'][index] for key in ('ebano','trigo','marfil')]
            if not skin[0]<skin[1]<skin[2]:
                raise ValueError('Authored order of skin tones changed')
    poster.save(output/'piel.webp', lossless=True, method=6)
    (output/'capturas.json').write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n')


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--antes', type=Path, required=True)
    p.add_argument('--despues', type=Path, required=True)
    p.add_argument('--salida', type=Path, required=True)
    args=p.parse_args()
    compare(args.antes,args.despues,args.salida)
