"""Compare the two reopened Blender studios at the same scale and in the same pose."""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('before',type=Path)
    ap.add_argument('after',type=Path)
    ap.add_argument('output',type=Path)
    args=ap.parse_args()
    assert (args.before/'camaras.json').read_bytes()==(args.after/'camaras.json').read_bytes()
    canvas=Image.new('RGB',(1036,1034),'#edece7')
    draw=ImageDraw.Draw(canvas)
    family='/usr/share/fonts/truetype/dejavu/DejaVuSans'
    title=ImageFont.truetype(family+'-Bold.ttf',27)
    caption=ImageFont.truetype(family+'.ttf',18)
    draw.text((12,8),'Aurora · Vestuario entallado',font=title,fill='#172125')
    draw.text((12,44),'Modelos GLB importados en Blender · misma pose y luz',font=caption,fill='#3d494e')
    panels=[]
    measurements={}
    for row,(name,spanish) in enumerate([('manga','Hombro y codo'),('rodilla','Rodilla')]):
        images=[]
        for col,(directory,ver) in enumerate(((args.before,'v0.20.35'),(args.after,'v0.20.36'))):
            with Image.open(directory/(name+'.png')) as f:
                img=f.convert('RGB')
            assert img.size==(500,440)
            x,y=12+512*col,100+477*row
            draw.text((x,y-25),spanish+' · '+ver,font=caption,fill='#182428')
            canvas.paste(img,(x,y))
            panels.append((img,(x,y)))
            images.append(np.array(img,dtype=np.int16))
        delta=np.max(abs(images[0]-images[1]),axis=2)
        bg=delta[:35,:60]
        measurements[name]=dict(width=500,height=440,changedPixels=int((delta>0).sum()),
                overEightLevels=int((delta>8).sum()),topLeftControlPixels=int(bg.size),
                topLeftChanged=int((bg>0).sum()))
    canvas.save(args.output,lossless=True)
    with Image.open(args.output) as f:
        for expected,(x,y) in panels:
            assert f.crop((x,y,x+500,y+440)).convert('RGB').tobytes()==expected.tobytes()
    print(json.dumps(measurements,indent=2))


if __name__=='__main__':
    main()
