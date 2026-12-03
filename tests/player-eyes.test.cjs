'use strict';
const assert = require('node:assert/strict');
const { readFileSync } = require('node:fs');
const { runInNewContext } = require('node:vm');
const test = require('node:test');

const DC = { Renderer: class {}, SkinRig: { validate() {} } };
for (const file of ['hero-asset.js', 'realism-renderer.js']) {
  runInNewContext(readFileSync('src/' + file, 'utf8'), { DC, atob });
}
function points(name) {
  const part = DC.HeroAsset.parts.find(p => p.name === name);
  const decoded = DC.Realism.decode(part), result = [];
  for (let i = 0; i < decoded.length; i += 16) {
    result.push(Array.from(decoded.subarray(i, i + 6)));
  }
  return result;
}
const face = points('face'), eyes = points('eye'), iris = points('iris'), pupils = points('pupil');

// Frontmost skin in the socket, sampled from the actual head triangles in bind space.
function socketSamples(side) {
  const coords = new Map();
  for (let i = 0; i < face.length; i += 3) {
    const tri = face.slice(i, i + 3);
    const [[ax, ay, az], [bx, by, bz], [cx, cy, cz]] = tri;
    const det = (by-cy)*(ax-cx) + (cx-bx)*(ay-cy);
    if (Math.abs(det) < 1e-10) continue;
    const xs = tri.map(p => p[0]*side), ys = tri.map(p => p[1]);
    for (let ix = Math.max(19, Math.ceil(Math.min(...xs)*1000)); ix <= Math.min(49, Math.max(...xs)*1000); ix++) {
      for (let iy = Math.max(1660, Math.ceil(Math.min(...ys)*1000)); iy <= Math.min(1678, Math.max(...ys)*1000); iy++) {
        const x = side*ix/1000, y = iy/1000;
        const u = ((by-cy)*(x-cx)+(cx-bx)*(y-cy))/det;
        const v = ((cy-ay)*(x-cx)+(ax-cx)*(y-cy))/det;
        if (u < 0 || v < 0 || u+v > 1) continue;
        const key = ix+','+iy, z = u*az+v*bz+(1-u-v)*cz;
        coords.set(key, Math.max(coords.get(key) ?? -1, z));
      }
    }
  }
  const open = [...coords].filter(([,z]) => z < .086).map(([k]) => k.split(',').map(Number));
  assert.ok(open.length > 100 && open.length < 190, 'Missing anatomical eyelid aperture');
  return open;
}

function socketAperture(side) {
  const open = socketSamples(side);
  return [0,1].map((d) => open.reduce((sum,p) => sum+p[d],0)/open.length/1000);
}

test('both corneas centre the pupil on the measured eyelid aperture', () => {
  for (const side of [-1,1]) {
    const target = socketAperture(side), cornea = iris.filter(p => p[0]*side>0);
    const mid = [0,1].map(d => (Math.min(...cornea.map(p=>p[d]))+Math.max(...cornea.map(p=>p[d])))/2);
    const error = Math.hypot(Math.abs(mid[0])-target[0],mid[1]-target[1]);
    assert.ok(error < .0009, 'Pupil misses its anatomical aperture by '+(error*1000).toFixed(2)+' mm');
    const depth = region => Math.max(...region.map(p => p[2]));
    const sclera = eyes.filter(p => p[0]*side>0);
    const lens = pupils.filter(p => p[0]*side>0);
    const edge = cornea.filter(p => Math.hypot(p[0]-mid[0],p[1]-mid[1]) > .0050);
    const sagitta = depth(cornea)-depth(edge);
    assert.ok(sagitta > .0014 && sagitta < .0035, 'Cornea reads as a flat disc: '+sagitta);
    assert.ok(depth(lens) > depth(cornea) && depth(cornea) > depth(sclera), 'Ocular layers cross at the pole');
    assert.ok(edge.some(p => p[3]*side>.3) && edge.some(p => p[3]*side<-.3), 'Missing curvature across iris');
  }
});


test('reduced crowd levels keep the packed ocular bind positions', () => {
  for (const name of ['eye','iris','pupil']) {
    const part = DC.HeroAsset.parts.find(p => p.name === name);
    const original = Buffer.from(part.data,'base64'), crowd = DC.Realism.decode(part,false);
    for (let i=0;i<part.vertices;i++) {
      for (let axis=0;axis<3;axis++) {
        assert.equal(crowd[16*i+axis], Math.fround(original.readInt16LE(24*i+2*axis)/10000));
      }
    }
  }
});

// Check the curve used by the GPU against an independently projected head. The
// uppermost occupied grid point can sit up to 1 mm below the continuous rim.
test('upper-lid contact follows the skin opening from inner to outer canthus', () => {
  const shader = readFileSync('src/renderer.js', 'utf8');
  const body = shader.match(/float upperLidMargin\(float x\)\s*\{([^}]+)\}/);
  assert.ok(body, 'Lighting needs a socket-space upper-lid margin');
  const margin = Function('x', 'abs', body[1].replaceAll('float ', 'const '));
  for (const side of [-1, 1]) {
    const top = new Map();
    for (const [x, y] of socketSamples(side)) top.set(x, Math.max(top.get(x) || 0, y));
    for (const [x, y] of top) {
      const error = margin(side*x/1000, Math.abs) - y/1000;
      assert.ok(error > -.00030 && error < .00125, `Contact misses lid at ${side*x} mm by ${error*1000} mm`);
    }
  }
});

test('the peripheral limbus forms a narrow continuous border around the iris', () => {
  for (const side of [-1, 1]) {
    const radius = p => Math.hypot(p[0]-side*.03365, p[1]-1.66845);
    const rim = mesh => Math.max(...mesh.filter(p => p[0]*side>0).map(radius));
    const width = rim(pupils)-rim(iris);
    assert.ok(width > .00014 && width < .00038, `Opaque limbal ring is ${width*1000} mm wide`);
  }
});
