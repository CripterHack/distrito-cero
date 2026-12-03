"""Compare registered portraits and verify the scalp occlusion at the three saved hair volumes."""
import argparse
import json
from hashlib import sha256
from pathlib import Path

from PIL import Image, ImageDraw

from capture_groom_volume import marked
from compose_player_comparison import INK, MUTED, PAPER, label


LEVELS=(('minimo','Mínimo'),('medio','Medio'),('maximo','Máximo'))


def compare(old, intermediate, current, out):
    out.mkdir(parents=True,exist_ok=True)
    sections=[(old,'v0.20.34'),(intermediate,'v0.20.35 · antes del ajuste'),(current,'v0.20.35 · entrega')]
    docs=[json.loads((folder/'mediciones.json').read_bytes()) for folder,_ in sections]
    reference=docs[0]['frames']['minimo']
    report={}
    for (folder,name),doc in zip(sections,docs,strict=True):
        for key,frame in doc['frames'].items():
            if any(reference[k]!=frame[k] for k in ('camera','time','player')):
                raise ValueError('Camera, clock or player changed in '+key)
            measured=(folder/(key+'.png')).read_bytes()
            if sha256(measured).hexdigest()!=frame['pngSha256']:
                raise ValueError('Image no longer matches the frame '+key)
        scalp={}
        for stem,_ in LEVELS:
            landmark=marked((folder/(stem+'-sin-pelo-id.png')).read_bytes())
            visible=marked((folder/(stem+'-id.png')).read_bytes())
            if (visible & ~landmark).any():
                raise ValueError('A marked skin pixel appeared outside the no-hair control')
            scalp[stem]={'píxeles de piel visibles':int(visible.sum()),'píxeles de piel al ocultar el peinado':int(landmark.sum())}
        report[name]={'htmlSha256':doc['htmlSha256'],'parche':scalp,'huellas PNG':{key:f['pngSha256'] for key,f in doc['frames'].items()}}
    counts=[row['parche']['minimo']['píxeles de piel visibles'] for row in report.values()]
    if min(counts[:2])<100 or counts[2]:
        raise ValueError('Expected exposed baseline skin and full coverage at minimum volume: '+str(counts))
    if any(row['parche'][level]['píxeles de piel visibles'] for row in report.values() for level in ('medio','maximo')):
        raise ValueError('Hair must cover the upper side of the scalp at medium and maximum volume')
    crop=(202,238,621,548)
    margin,gap,top,row_text=20,11,92,32
    w,h=crop[2]-crop[0],crop[3]-crop[1]
    sheet=Image.new('RGB',(margin*2+3*w+2*gap,top+3*(h+row_text)+margin),PAPER)
    draw=ImageDraw.Draw(sheet)
    label(draw,(margin,7),'Volumen en el lado rapado',30,True,INK)
    for i,(_,name) in enumerate(LEVELS):
        label(draw,(margin+i*(w+gap),56),name,21,True,INK)
    for j,(folder,name) in enumerate(sections):
        y=top+j*(h+row_text)
        label(draw,(margin,y),name,16,False,MUTED)
        for i,(key,_) in enumerate(LEVELS):
            with Image.open(folder/(key+'.png')) as im:
                sheet.paste(im.convert('RGB').crop(crop),(margin+i*(w+gap),y+row_text))
    sheet.save(out/'volumen.webp',lossless=True,method=6)
    export={'tomas':report,'cámara':reference['camera'],'reloj':reference['time'],'recorte de imagen':crop,
            'aspecto':{k:v for k,v in reference['look'].items() if k!='hairVolume'},
            'volúmenes':[-1,0,1],'color marcador':'R y B > 170, G < 45'}
    (out/'mediciones.json').write_text(json.dumps(export,indent=2,ensure_ascii=False)+'\n')
    print(counts)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('old','intermediate','current','out'):
        p.add_argument('--'+name,required=True,type=Path)
    a=p.parse_args()
    compare(a.old,a.intermediate,a.current,a.out)
