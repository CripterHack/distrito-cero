"""Compare the resident's registered street portraits and inner-eye highlights at camera resolution."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from compose_cast_lighting import luma
from compose_player_comparison import BOLD, SANS

# Fixed source pixels in the registered 852 × 744 face and optical cameras.
EYE, CHEEK = (322,348,402,392), (318,403,356,440)
BRIDGE = (440,452,497,493)
OPTICAL_CROP = (151,337,701,537)


def crop(a, box):
    x0,y0,x1,y1=box
    return a[y0:y1,x0:x1]


def compare(before,after,out):
    out.mkdir(parents=True,exist_ok=True)
    sources = [json.loads((d/'captura.json').read_text()) for d in (before,after)]
    result={'htmlSha256':[s['htmlSha256'] for s in sources],'eyeBox':EYE,'cheekBox':CHEEK,'bridgeBox':BRIDGE,'views':{}}
    board=Image.new('RGB',(1144,286),'#18252c');ink=ImageDraw.Draw(board)
    title=ImageFont.truetype(BOLD,24);small=ImageFont.truetype(SANS,16)
    ink.text((14,7),'Residente del Mercado · Párpados y puente nasal',fill='#fff5e9',font=title)
    for mode in ('day','raking','night','detalle'):
        name=mode+'-residente';samples=[]
        ref=sources[0]['frames'][name]
        for i,(source,d) in enumerate(zip(sources,(before,after))):
            rec=source['frames'][name]
            for field in ('shot','light','actors'):
                if field in ref and rec.get(field)!=ref[field]: raise ValueError(name+' changed '+field)
            file=d/(name+'.png');data=file.read_bytes();digest=hashlib.sha256(data).hexdigest()
            if digest!=rec['sha256']: raise ValueError('Unexpected image '+str(file))
            im=Image.open(file).convert('RGB')
            if im.size!=(852,744):raise ValueError('Unexpected native viewport')
            a=np.array(im,dtype=np.uint8)
            if mode=='detalle':
                region=crop(a,BRIDGE).astype(float)
                yp=region @ np.array([.2126,.7152,.0722]);blue_red=region[:,:,2]/np.maximum(region[:,:,0],1)
                samples.append({'sha256':digest,'brightLowChromaPixels':int(np.sum((yp>=110)&(blue_red>.76))),
                                'meanLuma8':round(float(yp.mean()),3)})
                x=14+i*566
                ink.text((x,42),source['version'],fill='#dcccb6',font=small)
                board.paste(im.crop(OPTICAL_CROP),(x,69))
            else:
                eye=float(luma(crop(a,EYE)).mean());cheek=float(luma(crop(a,CHEEK)).mean())
                samples.append({'sha256':digest,'eye':round(eye,6),'cheek':round(cheek,6),'ratio':round(eye/cheek,6)})
        if mode=='detalle':
            if samples[1]['brightLowChromaPixels']>=.15*samples[0]['brightLowChromaPixels']:
                raise ValueError('The concentrated pale reflection remains')
        elif samples[1]['ratio']<=1.5*samples[0]['ratio']:
            raise ValueError('The socket did not recover in '+mode)
        result['views'][name]={'shot':ref['shot'],'samples':samples}
    board.save(out/'orbitas.webp',lossless=True,method=6)
    (out/'mediciones.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--before',type=Path,required=True)
    p.add_argument('--after',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    compare(a.before,a.after,a.out)
