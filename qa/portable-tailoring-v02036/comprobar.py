"""Compare the two exported profiles and the fitted clothes drawn by the native VAOs."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/'tools'), str(ROOT/'tools/qa'), str(ROOT/'tests')]
from character_benchmark import FIX
from qa_support import launch_options
from check_export_groom_volume import CONTROL
from export_player_profiles import fitted_chart, decode_bake
from skinned_glb import read_glb, rgb_image


def sha(value):
    return hashlib.sha256(value).hexdigest()


def payload(doc, binary, view):
    info = doc['bufferViews'][view]
    start = info.get('byteOffset', 0)
    return binary[start:start+info['byteLength']]


def accessor(doc, binary, ix):
    entry = doc['accessors'][ix]
    view = doc['bufferViews'][entry['bufferView']]
    width = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[entry['type']]
    dtype = np.dtype({5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}[entry['componentType']])
    return np.ndarray((entry['count'], width), dtype, binary,
                      offset=view.get('byteOffset', 0)+entry.get('byteOffset', 0),
                      strides=(view.get('byteStride', width*dtype.itemsize), dtype.itemsize))


def unpack(doc, binary, mesh):
    prim, = mesh['primitives']
    indices = accessor(doc,binary,prim['indices']).flatten()
    streams = {name: accessor(doc,binary,index)[indices] for name,index in prim['attributes'].items()}
    return streams


def rig_digest(doc, binary):
    h = hashlib.sha256()
    for k in ('skins','animations'):
        h.update(json.dumps(doc[k], sort_keys=True).encode())
    h.update(json.dumps(doc['nodes'][1:50], sort_keys=True).encode())
    for skin in doc['skins']:
        h.update(accessor(doc,binary,skin['inverseBindMatrices']).tobytes())
    for action in doc['animations']:
        for sample in action['samplers']:
            for k in ('input','output'):
                h.update(accessor(doc,binary,sample[k]).tobytes())
    return h.hexdigest()


def compare(before, after):
    old, ob = read_glb(before)
    doc, binary = read_glb(after)
    assert doc['extras']['appearance'] == old['extras']['appearance']
    assert rig_digest(doc,binary) == rig_digest(old,ob)
    assert len(doc['skins'][0]['joints']) == 49 and len(doc['animations']) == 11
    assert [m['name'] for m in old['meshes']] == [m['name'] for m in doc['meshes']]
    assert old['materials'] == doc['materials']
    outfit = doc['extras']['appearance']['outfit']
    parts, stable = {}, []
    for previous,current in zip(old['meshes'],doc['meshes']):
        name = current['name']
        a,b = unpack(old,ob,previous), unpack(doc,binary,current)
        assert set(a) == set(b)
        if outfit == 0 or name not in ('jacket','pants'):
            assert all(np.array_equal(a[k],b[k]) for k in a), name
            stable.append(name)
            continue
        for attr in ('TEXCOORD_0','JOINTS_0','WEIGHTS_0'):
            assert np.array_equal(a[attr],b[attr]), (name,attr)
        p,n = b['POSITION'],b['NORMAL']
        def face_areas(positions):
            faces=positions.reshape(-1,3,3).astype('f8')
            return np.cross(faces[:,1]-faces[:,0],faces[:,2]-faces[:,0])
        old_areas=face_areas(a['POSITION'])
        new_areas=face_areas(p)
        old_nonzero=np.linalg.norm(old_areas,axis=1)>0
        new_nonzero=np.linalg.norm(new_areas,axis=1)>0
        # The source contains collapsed triangles. glTF preserves their joint
        # weights because two bind-pose corners can separate in an animation.
        np.testing.assert_array_equal(old_nonzero,new_nonzero,err_msg=name+' inherited degenerate faces')
        inverted_or_flat=np.sum(old_areas[old_nonzero]*new_areas[old_nonzero],axis=1)<=0
        assert not inverted_or_flat.any(), name
        distance = 1000*np.linalg.norm(p-a['POSITION'], axis=1)
        angle = np.rad2deg(np.arccos(np.clip(np.sum(n*a['NORMAL'],axis=1),-1,1)))
        regions = {'shoulder':(a['POSITION'][:,1]>1.23) & (abs(a['POSITION'][:,0])>.13),
                   'elbow':(a['POSITION'][:,1]>.96) & (a['POSITION'][:,1]<1.23) & (abs(a['POSITION'][:,0])>.19)
                  } if name=='jacket' else {'knee':(a['POSITION'][:,1]>.34)&(a['POSITION'][:,1]<.61)}
        parts[name]=dict(corners=len(p),triangles=len(new_areas),alreadyCollapsed=int((~old_nonzero).sum()),newlyInvertedOrCollapsed=int(inverted_or_flat.sum()),movedOver1mm=int((distance>1.).sum()),maxMm=round(float(distance.max()),4),
                         normalTurnedOver5Degrees=int((angle>5).sum()),
                         zones={label:dict(corners=int(zone.sum()),movedOver1mm=int((distance[zone]>1.).sum()),
                                            maxMm=round(float(distance[zone].max()),4)) for label,zone in regions.items()})
        assert all(v['movedOver1mm']>0 for v in parts[name]['zones'].values()), parts[name]
    maps={}
    for old_image,image in zip(old['images'],doc['images'],strict=True):
        assert image['name'] == old_image['name']
        a=payload(old,ob,old_image['bufferView'])
        b=payload(doc,binary,image['bufferView'])
        if a==b:
            continue
        name=image['name']
        assert outfit==1 and name.split(' · ')[0] in ('jacket','pants'), name
        ap,bp=rgb_image(a),rgb_image(b)
        diff=np.max(np.abs(ap.astype('i2')-bp),axis=2)
        maps[name]=dict(size=[bp.shape[1],bp.shape[0]],changedTexels=int((diff>0).sum()),
                        changedOver2Levels=int((diff>2).sum()))
    return dict(glbSha256=sha(after.read_bytes()), htmlSha256=doc['extras']['htmlSha256'],rigSha256=rig_digest(doc,binary),
                identicalParts=stable, updatedParts=parts,changedMaps=maps)


def native(html, glb_path):
    doc,binary=read_glb(glb_path)
    source=html.read_bytes()
    assert sha(source)==doc['extras']['htmlSha256']
    report={}
    script=(ROOT/'tools/qa/player_profile_buffers.js').read_text()
    with sync_playwright() as pw,pw.chromium.launch(**launch_options()) as browser:
        def configure(appearance=None):
            page=browser.new_page(viewport={'width':384,'height':384})
            page.set_content(source.decode().replace('<script>','<script>'+FIX,1),timeout=240000)
            page.wait_for_function('!!window.DC_APP',timeout=240000)
            profile=page.evaluate(script,dict(preset='aurora',outfit=1,appearance=appearance))
            return page,profile
        def set_chart(page,part):
            raw=base64.b64decode(page.evaluate('n=>DC.HeroAsset.parts.find(p=>p.name===n).data',part['name']))
            page.evaluate('args=>setFittedChart(...args)',[part['key'],fitted_chart(part,raw)])
        native_bake=(Path(__file__).parent/'comparar_mapas.js').read_text()
        page,result=configure()
        assert result['look']==doc['extras']['appearance']
        original={}
        for part in result['drawn']:
            if part['material'] not in (31,32):
                continue
            name=part['name']
            mesh=next(m for m in doc['meshes'] if m['name']==name)
            actual=unpack(doc,binary,mesh)
            set_chart(page,part)
            # Bind regular streams before the native-VAO and omitted-stream controls.
            page.evaluate('k=>{readProfilePart(k);return true}',part['key'])
            expected=base64.b64decode(page.evaluate(CONTROL,[part['key'],'native',11]))
            omitted=base64.b64decode(page.evaluate(CONTROL,[part['key'],'missing',11]))
            native=np.frombuffer(expected,'<f4').reshape(-1,16)
            no_relief=np.frombuffer(omitted,'<f4').reshape(-1,16)
            mm=1000*np.linalg.norm(native[:,:3]-no_relief[:,:3],axis=1)
            np.testing.assert_array_equal(actual['POSITION'],native[:,:3],err_msg=name+' position')
            np.testing.assert_array_equal(actual['NORMAL'],native[:,3:6],err_msg=name+' normal')
            assert np.count_nonzero(mm>1)>0, name
            report[name]=dict(corners=len(native), maximumNativeErrorMm=0, normalsEqual=True,
                              noAttributeMaxErrorMm=round(float(mm.max()),4), noAttributeOver1mm=int((mm>1).sum()))
            m=doc['materials'][mesh['primitives'][0]['material']]
            pbr=m['pbrMetallicRoughness']
            def texture(info):
                image=doc['images'][doc['textures'][info['index']]['source']]
                return rgb_image(payload(doc,binary,image['bufferView']))
            color=decode_bake(page.evaluate(native_bake,[part['key'],False]))
            normal=decode_bake(page.evaluate(native_bake,[part['key'],True]))
            np.testing.assert_array_equal(texture(pbr['baseColorTexture']),color[:,:,:3])
            np.testing.assert_array_equal(texture(pbr['metallicRoughnessTexture'])[:,:,1],color[:,:,3])
            np.testing.assert_array_equal(texture(m['normalTexture']),normal[:,:,:3])
            original[name]=color[:,:,:3]
            report[name]['matchesNativeChart']=['baseColor','roughness','tangentNormal']
        page.close()
        report['independentDyes']={}
        for slot in ('coat','pants'):
            look={**result['look'],slot:0}
            page,variant=configure(look)
            dye={}
            for part in variant['drawn']:
                if part['material'] not in (31,32):
                    continue
                set_chart(page,part)
                page.evaluate('k=>{readProfilePart(k);return true}',part['key'])
                encoded=page.evaluate(native_bake,[part['key'],False])
                new=decode_bake(encoded)[:,:,:3]
                count=int(np.any(new!=original[part['name']],axis=2).sum())
                changed='jacket' if slot=='coat' else 'pants'
                assert (count>0)==(part['name']==changed),(slot,part['name'],count)
                dye[part['name']]=count
            report['independentDyes'][slot]=dict(original=result['look'][slot],replacement=0,changedTexels=dye)
            page.close()
    return report


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before',type=Path)
    parser.add_argument('after',type=Path)
    parser.add_argument('html',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    report={name:compare(args.before/(name+'.glb'),args.after/(name+'.glb'))
            for name in ('nomada-urbano','aurora-entallado')}
    report['nativeArrays']=native(args.html,args.after/'aurora-entallado.glb')
    args.output.write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
    print(json.dumps(report,indent=2,ensure_ascii=False))
