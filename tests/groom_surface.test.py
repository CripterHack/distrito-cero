"""Check the actual strand shader at portrait and street pixel footprints."""
import base64
from pathlib import Path
import unittest

import numpy as np
from playwright.sync_api import sync_playwright
from qa_support import launch_options


ROOT = Path(__file__).resolve().parents[1]
RENDER = """({material, size, offset, style, position}) => {
 const canvas = document.createElement('canvas');
 canvas.width = canvas.height = size;
 const gl = canvas.getContext('webgl2');
 const shader = (stage, source) => {
   const s = gl.createShader(stage); gl.shaderSource(s,source); gl.compileShader(s);
   if(!gl.getShaderParameter(s,gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(s));
   return s;
 };
 const p = gl.createProgram();
 gl.attachShader(p,shader(gl.VERTEX_SHADER, `#version 300 es
 out vec2 uv;void main(){uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
 gl_Position=vec4(uv*2.-1.,0.,1.);}`));
 gl.attachShader(p,shader(gl.FRAGMENT_SHADER,`#version 300 es
 precision highp float;in vec2 uv;out vec4 frag;uniform bool locks;uniform float shift,style;uniform vec3 bindPosition;
 ${window.productionGroom}
 void main(){
   vec2 chart=uv+vec2(shift,0.);
   vec2 pbr=groomPigment(locks,false,chart);
   frag=vec4(pbr.x*.5,pbr.y,groomCoverage(locks,chart,bindPosition,style),1.);
 }`));
 gl.linkProgram(p);
 if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(p));
 gl.useProgram(p);gl.uniform1i(gl.getUniformLocation(p,'locks'),material==='locks');
 gl.uniform1f(gl.getUniformLocation(p,'style'),style);
 gl.uniform3fv(gl.getUniformLocation(p,'bindPosition'),position);
 gl.uniform1f(gl.getUniformLocation(p,'shift'),offset);gl.disable(gl.DITHER);
 gl.drawArrays(gl.TRIANGLES,0,3);
 const rgba=new Uint8Array(size*size*4);gl.readPixels(0,0,size,size,gl.RGBA,gl.UNSIGNED_BYTE,rgba);
 if(gl.getError())throw Error('GL error');
 let raw='';for(let i=0;i<rgba.length;i+=8192)raw+=String.fromCharCode(...rgba.subarray(i,i+8192));
 gl.getExtension('WEBGL_lose_context').loseContext();return btoa(raw);
}"""


class GroomSurface(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        source = (ROOT / 'src/renderer.js').read_text()
        cls.shader = source.split('const GROOM_SURFACE=`', 1)[1].split('`;', 1)[0]
        cls.driver = sync_playwright().start()
        cls.browser = cls.driver.chromium.launch(**launch_options())
        cls.page = cls.browser.new_page()
        cls.page.evaluate('(shader) => {window.productionGroom=shader;}', cls.shader)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.driver.stop()

    def render(self, material, size=256, offset=0, style=0, position=(0.,1.72,.085)):
        raw = self.page.evaluate(RENDER, {'material':material, 'size':size, 'offset':offset, 'style':style, 'position':position})
        return np.frombuffer(base64.b64decode(raw), np.uint8).reshape((size,size,4))

    def test_dense_lock_body_splits_into_individual_tips(self):
        locks = self.render('locks')
        solid = locks[:,:,2] >= 128
        self.assertGreater(solid[65:145,74:182].mean(), .95)
        tips = solid[238,32:224]
        self.assertTrue(.12 < tips.mean() < .82, tips.mean())
        self.assertGreater(np.count_nonzero(tips[1:] != tips[:-1]), 8)
        self.assertGreater(np.ptp(locks[106,32:224,0]), 25)
        self.assertGreater(np.ptp(locks[106,32:224,1]), 12)
        self.assertLess(solid[-1,:].mean(), .3)

    def test_continuous_periodic_scalp_with_filtered_detail(self):
        root = self.render('root', 512)
        repeated = self.render('root', 512, offset=1)
        error = np.abs(root.astype(int)-repeated)
        self.assertLessEqual(error.max(),1)
        self.assertTrue(np.all(root[:475,:,2]>=128))
        self.assertTrue(.12 < (root[500,:,2]>=128).mean() < .9)
        coarse=self.render('root',32)
        self.assertLess(np.std(coarse[14,:,0]), np.std(root[224,:,0])*.55)

    def test_short_temples_expose_progressively_more_scalp_and_leave_the_forehead_intact(self):
        temple = (.095,1.69,-.001)
        front = self.render('root',512)
        side = self.render('root',512,position=temple)
        mask = side[:,:,2] >= 128
        bands = [mask[a:b].mean() for a,b in ((380,397),(428,446),(459,475),(486,498))]
        self.assertGreater(bands[0], .99)
        self.assertGreater(bands[1], bands[2]+.25)
        self.assertGreater(bands[2], bands[3]+.08)
        self.assertLess(bands[3], .20)
        self.assertTrue(np.array_equal(side[:378],front[:378]))
        self.assertTrue(np.array_equal(side,self.render('root',512,style=2,position=temple)))
        self.assertTrue(np.array_equal(front,self.render('root',512,style=1,position=temple)))


if __name__ == '__main__':
    unittest.main()
