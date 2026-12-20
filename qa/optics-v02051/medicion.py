"""Contrastar las posturas a partir de los datos enviados a WebGL."""
from copy import deepcopy
import json
from math import exp, isclose
from pathlib import Path
import subprocess

import numpy as np
from PIL import Image

from movimiento import ROOT, TICKS, base, cases
import galeria as previous
from galeria import reference

HERE = Path(__file__).resolve().parent
VERSIONS = ('0.20.50', '0.20.51')
GESTURES = ('bajar', 'subir')


def check(frame, case):
    assert frame['case'] == case
    tick = case['sample']['tick']
    decay = exp(-.1*tick)
    assert isclose(frame['aim'], 1-decay if case['sample']['up'] else decay, abs_tol=1e-10)
    assert isclose(frame['time'], case['time'] + tick/60, abs_tol=1e-10)
    rendered = deepcopy(case)
    rendered['sample']['aim'] = frame['aim']
    rig = reference.verify(dict(frame, case=rendered), rendered)
    axes = np.asarray(frame['prop']['axes'])
    np.testing.assert_allclose(axes @ axes.T, np.eye(3), atol=1e-9)
    for palm in frame['equipment']['palms'].values():
        point = frame['prop']['origin'] + np.asarray(palm['local']) @ axes
        np.testing.assert_allclose(point, [palm[k] for k in 'xyz'], rtol=0, atol=1e-8)
    return rig


def step(before, after, bind, side):
    def at(rig, key, p=None):
        return (np.r_[p or bind[key+side], 1.] @ rig[key+side])[:3]

    def direction(rig):
        v = at(rig, 'hand', [(-1 if side == 'L' else 1)*.2637, .827, .006]) - at(rig, 'hand')
        return v/np.linalg.norm(v)

    def angle(cosine):
        return round(float(np.degrees(np.arccos(np.clip(cosine, -1, 1)))), 3)

    def distance(key):
        return round(float(np.linalg.norm(at(before, key)-at(after, key))*1000), 3)

    a, b = [rig['hand'+side][:3, :3] for rig in (before, after)]
    return dict(handStepDeg=angle(direction(before) @ direction(after)),
                handRotationDeg=angle((np.trace(a.T @ b)-1)/2),
                elbowStepMm=distance('forearm'), wristStepMm=distance('hand'))


def compare(old, folders):
    prior = json.loads((ROOT/'qa/optics-v02050/mediciones.json').read_bytes())
    expected = dict(cases(prior['profiles']))
    files = [p/'capturas.json' for p in folders]
    reports = [json.loads(p.read_bytes()) for p in files]
    before, after = reports
    assert tuple(r['version'] for r in reports) == VERSIONS
    assert before['html'] == prior['htmlSha256'][VERSIONS[0]] == reference.digest(old/'index.html')
    assert after['html'] == reference.digest(ROOT/'index.html')
    assert before['env'] == after['env'] and before['env']['quality'] == 'high'
    assert before['env']['version'].startswith('WebGL 2.0')
    assert tuple(before['env']['drawingBuffer']) == base.tomas.SIZE
    assert len(expected) == 4+2*len(TICKS) and all(r['frames'].keys() == expected.keys() for r in reports)

    def run(script):
        return [json.loads(subprocess.check_output(['node', script, f.resolve()], cwd=checkout))
                for f, checkout in zip(files, (old, ROOT))]

    contact = run(ROOT/'qa/optics-v02050/contacto.cjs')
    optics = run(HERE/'oculares.cjs')
    stats = dict(environment=before['env'], seed=base.tomas.MATRIX['seed'],
                 htmlSha256={r['version']: r['html'] for r in reports},
                 profiles=prior['profiles'], pigmentSha256=prior['pigmentSha256'],
                 controlBox=reference.CONTROL, ocularCentresMm=[o['centresMm'] for o in optics], frames={})
    photos, poses = {}, {}
    for key, case in expected.items():
        a, b = frames = [r['frames'][key] for r in reports]
        poses[key] = rigs = [check(f, case) for f in frames]
        if key.startswith('bajar') and case['sample']['tick'] <= 9:
            origin = prior['frames']['paso'+str(case['sample']['tick'])]
            assert a['palette'] == origin['paletteSha256'][1] and a['time'] == origin['time']
        assert a['pigment'] == b['pigment'] == prior['pigmentSha256']
        for field in ('time', 'aim', 'camera', 'skin', 'rootY', 'appearance', 'parts', 'rig'):
            assert a[field] == b[field], (key, field)
        changed = [name for name in rigs[0] if not np.array_equal(rigs[0][name], rigs[1][name])]
        assert not set(changed).intersection(['pelvis', 'thighL', 'shinL', 'footL',
                                              'thighR', 'shinR', 'footR']), (key, changed)
        for side in 'LR':
            for sample in contact:
                hand = sample[key][side]
                assert hand['inside'] == hand['axial'] == hand['maxOverhangMm'] == 0, (key, side, hand)
                assert set(hand['tipMm']) == set(previous.DIGITS)
                assert all(0 <= gap < 2 for gap in hand['tipMm'].values()), (key, side, hand)
        bind = dict(a['rig'])
        bends = {side: [reference.angle(rig, bind, side) for rig in rigs] for side in 'LR'}
        errors = {side: [reference.contact_error(f, rig, side) for f, rig in zip(frames, rigs)] for side in 'LR'}
        photos[key] = pair = []
        for folder, frame in zip(folders, frames):
            path = folder/(key+'.png')
            assert reference.digest(path) == frame['png']
            with Image.open(path) as image:
                assert image.size == base.tomas.SIZE
                pair.append(image.convert('RGB'))
        delta = np.abs(np.asarray(pair[1], dtype='i2')-np.asarray(pair[0], dtype='i2')).max(axis=2)
        x, y, r, bottom = reference.CONTROL
        assert not delta[y:bottom, x:r].any(), key
        sample = case['sample']
        stats['frames'][key] = row = dict(camera=a['camera'], rootY=a['rootY'], time=a['time'],
            selected=a['equipment']['selected'], phase=a['equipment']['phase'],
            aimWeight=a['aim'], tick=sample['tick'], pitch=sample['pitch'], crouch=sample['actor']['crouch'],
            paletteSha256=[f['palette'] for f in frames], pngSha256=[f['png'] for f in frames],
            changedBones=changed, bendDegrees=bends, palmErrorMm=errors,
            contact=[report[key] for report in contact], controlMaxRgb=int(delta[y:bottom, x:r].max()),
            pixelsOver8=int(np.count_nonzero(delta > 8)))
        if row['aimWeight'] == 1:
            row['ocular'] = {s: [o['frames'][key][s] for o in optics] for s in 'LR'}
            for side in 'LR':
                prior_eye, eye = row['ocular'][side]
                assert prior_eye['radialMm'] > 25 and eye['radialMm'] < 5, (key, side, row['ocular'])
                assert 10 < eye['depthMm'] < 60, (key, side, eye)
    samples = stats['frames']
    for name in ('nomada', 'aurora'):
        assert samples[name+'_perfil']['paletteSha256'] == samples[name+'_alto']['paletteSha256']
    assert samples['bajar0']['paletteSha256'] == samples['nomada_alto']['paletteSha256']
    for gesture in GESTURES:
        seq = [stats['frames'][gesture+str(t)] for t in TICKS]
        assert all(row['camera'] == seq[0]['camera'] for row in seq)
        for i in range(2):
            assert len({row['paletteSha256'][i] for row in seq}) == len(seq)
        for prev, tick in zip(TICKS, TICKS[1:]):
            old_pose, new_pose = [poses[gesture+str(t)] for t in (prev, tick)]
            row = stats['frames'][gesture+str(tick)]
            row['fromPrevious'] = {s: [step(a, b, bind, s) for a, b in zip(old_pose, new_pose)] for s in 'LR'}
            row['elapsedTicks'] = tick - prev
            if tick-prev == 1:
                for side in 'LR':
                    change = row['fromPrevious'][side][1]
                    assert max(change['handStepDeg'], change['handRotationDeg']) < 10, (gesture, tick, side, change)
                    assert change['elbowStepMm'] < 45, (gesture, tick, side, change)
    for side in 'LR':
        assert samples['bajar1']['fromPrevious'][side][0]['handStepDeg'] > 15
    return stats, photos
