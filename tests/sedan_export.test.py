"""Verify the portable play-ready sedan and its native wheel parts."""
import json
from pathlib import Path
import struct
import unittest

ROOT = Path(__file__).resolve().parents[1]


def unpack(name):
    raw = (ROOT/'assets'/name).read_bytes()
    if struct.unpack_from('<4sII',raw)!=(b'glTF',2,len(raw)):
        raise ValueError('Invalid GLB header')
    size,kind=struct.unpack_from('<I4s',raw,12)
    if kind!=b'JSON' or struct.unpack_from('<I4s',raw,20+size)!=(len(raw)-28-size,b'BIN\0'):
        raise ValueError('Invalid GLB container')
    return json.loads(raw[20:20+size]),raw[28+size:]


def native_vertices(doc, binary, node):
    primitive=doc['meshes'][node['mesh']]['primitives'][0]
    accessor=doc['accessors'][primitive['attributes']['POSITION']]
    view=doc['bufferViews'][accessor['bufferView']]
    if view['byteStride']!=32 or view['byteLength']!=accessor['count']*32:
        raise ValueError('Invalid native vertex stream')
    return binary[view['byteOffset']:view['byteOffset']+view['byteLength']]


class SedanExport(unittest.TestCase):
    def test_full_car_and_four_articulated_wheel_sets(self):
        car,data=unpack('dc-native-sedan.glb')
        wheel,reference=unpack('dc-sedan-wheel.glb')
        wheel_meshes={n['name']:native_vertices(wheel,reference,n) for n in wheel['nodes'] if 'mesh' in n}
        nodes=car['nodes']
        ids={n['name']:i for i,n in enumerate(nodes)}
        parts=[n for n in nodes if 'mesh' in n]
        self.assertEqual(len(parts),66)
        self.assertEqual(sum(len(native_vertices(car,data,n))//96 for n in parts),18418)
        self.assertTrue({'asset_BODY_shell','asset_GLASS_rear','asset_GLASS_windshield','steeringRing'}<=ids.keys())
        for corner,x,z in [('FrontLeft',-.92,1.36),('FrontRight',.92,1.36),
                           ('RearLeft',-.92,-1.39),('RearRight',.92,-1.39)]:
            steer,roll=ids['Steering_'+corner],ids['Rolling_'+corner]
            self.assertEqual(nodes[steer]['translation'],[x,.365,z])
            self.assertIn(roll,nodes[steer]['children'])
            for key,vertices in wheel_meshes.items():
                mesh_id=ids[corner+'_'+key]
                self.assertIn(mesh_id,nodes[steer if key=='wheelCaliper' else roll]['children'])
                buffer=native_vertices(car,data,nodes[mesh_id])
                self.assertEqual(len(buffer),len(vertices))
                # Node and Chromium agree on positions/UVs. Normal accumulation
                # at a symmetric spoke seam differs by 8.43e-17 between V8 builds.
                if buffer!=vertices:
                    for a,b in zip(struct.iter_unpack('<8f',buffer),struct.iter_unpack('<8f',vertices),strict=True):
                        self.assertEqual(a[:3]+a[6:],b[:3]+b[6:])
                        self.assertLessEqual(max(abs(x-y) for x,y in zip(a[3:6],b[3:6])),2.22e-16)

    def test_sedan_carries_the_runtime_optics_and_window_surrounds(self):
        car,blob=unpack('dc-native-sedan.glb')
        parts={p['name']:p for p in car['nodes'] if 'mesh' in p}
        self.assertNotIn('smoke',parts)
        for name in ('sedanFrame','sedanSeals','sedanMask','sedanTrim',
                     'sedanProjector','sedanRunning','sedanTail','sedanStop','sedanReverse'):
            self.assertIn(name,parts)
            self.assertGreater(len(native_vertices(car,blob,parts[name])),0)
            primitive=car['meshes'][parts[name]['mesh']]['primitives'][0]
            material=car['materials'][primitive['material']]
            self.assertEqual('emissiveFactor' in material,name in ('sedanProjector','sedanRunning','sedanTail'))

    def test_distant_sedan_exposes_the_same_four_steering_pivots(self):
        near,_=unpack('dc-native-sedan.glb')
        far,blob=unpack('dc-native-sedan-far.glb')
        near_by_name={n['name']:n for n in near['nodes']}
        far_ids={n['name']:i for i,n in enumerate(far['nodes'])}
        for corner in ('FrontLeft','FrontRight','RearLeft','RearRight'):
            steer='Steering_'+corner
            upright=far['nodes'][far_ids[steer]]
            self.assertEqual(upright['translation'],near_by_name[steer]['translation'])
            axle=far_ids['Rolling_'+corner]
            self.assertIn(axle,upright['children'])
            parts=[far['nodes'][i] for i in far['nodes'][axle]['children']]
            self.assertEqual([n['name'] for n in parts],[corner+'_'+k for k in ('tire','rim','hub')])
            self.assertEqual(parts[0]['scale'],[.27,.73,.73])
            self.assertEqual(sum(len(native_vertices(far,blob,n))//96 for n in parts),216)


if __name__=='__main__':
    unittest.main()
