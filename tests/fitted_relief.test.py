"""Read player clothing from the production vertex arrays at the neutral bind pose."""
import base64
import json
import os
from pathlib import Path
import unittest

import numpy as np
from playwright.sync_api import sync_playwright
from character_benchmark import FIX
from qa_support import launch_options

ROOT = Path(__file__).resolve().parents[1]
# Keep the production inputs and instancing flags built by CastRenderer. Only
# the four instance constants and the presence of the cloth field vary.
READ = """([key, enabled]) => {
 const gl=DC_APP.renderer.gl, mesh=DC_APP.renderer.meshes[key];
 const begin=gl.beginTransformFeedback, end=gl.endTransformFeedback;
 let restore;
 gl.beginTransformFeedback=function(mode){
   const prior=gl.getParameter(gl.VERTEX_ARRAY_BINDING);
   gl.bindVertexArray(mesh.vao);
   const locations=enabled?[3,4,5,6]:[3,4,5,6,11];
   const active=locations.filter(i=>gl.getVertexAttrib(i,gl.VERTEX_ATTRIB_ARRAY_ENABLED));
   const constant=gl.getVertexAttrib(11,gl.CURRENT_VERTEX_ATTRIB);
   for(const i of active)gl.disableVertexAttribArray(i);
   if(!enabled)gl.vertexAttrib4f(11,0,0,0,0);
   restore=()=>{gl.vertexAttrib4fv(11,constant);for(const i of active)gl.enableVertexAttribArray(i);gl.bindVertexArray(prior);};
   return begin.call(gl,mode);
 };
 gl.endTransformFeedback=function(){
   try{return end.call(gl);}finally{restore();restore=null;}
 };
 try{return readProfilePart(key);}
 finally{if(restore)restore();gl.beginTransformFeedback=begin;gl.endTransformFeedback=end;}
}"""


class FittedRelief(unittest.TestCase):
    def test_artist_folds_survive_skinning_on_both_sides_with_stable_seams(self):
        html=Path(os.environ.get('DC_QA_HTML', ROOT/'index.html')).read_text()
        reports={}
        with sync_playwright() as pw, pw.chromium.launch(**launch_options()) as browser:
            page=browser.new_page(viewport={'width':320,'height':300})
            page.set_content(html.replace('<script>','<script>'+FIX,1),timeout=180000)
            page.wait_for_function('!!window.DC_APP',timeout=180000)
            look=page.evaluate("({...DC.Appearance.presets.find(p=>p.id==='aurora').look,build:0,neckThickness:0})")
            page.evaluate((ROOT/'tools/qa/player_profile_buffers.js').read_text(),
                          {'preset':'aurora','outfit':1,'appearance':look})
            for part in ('jacket','pants'):
                def positions(enabled):
                    raw=base64.b64decode(page.evaluate(READ,['hero_'+part,enabled]))
                    return np.frombuffer(raw,'<f4').reshape(-1,16)
                ref,sculpt=positions(False),positions(True)
                p=ref[:,:3]; x,y,z=p.T
                displacement=np.linalg.norm(p-sculpt[:,:3],axis=1)*1000
                delta=np.linalg.norm(ref[:,3:6]-sculpt[:,3:6],axis=1)
                self.assertTrue(np.isfinite(sculpt).all())
                np.testing.assert_array_equal(sculpt[:,6:],ref[:,6:])
                # Points on sewn corners (including UV splits) move together.
                _,first,inverse=np.unique(ref[:,:3],axis=0,return_index=True,return_inverse=True)
                np.testing.assert_array_equal(sculpt[:,:3],sculpt[first[inverse],:3])
                if part=='jacket':
                    bands={'shoulder':(1.29,1.425,.225),'elbow':(1.06,1.20,.215)}
                    anchor=(abs(x)<.13)|(y<.965)|(y>1.475)
                else:
                    bands={'knee':(.399,.560,.068)}
                    anchor=(y<.30)|(y>.68)
                self.assertEqual(float(displacement[anchor].max()),0,part)
                for name,(low,high,min_x) in bands.items():
                    for side in (-1,1):
                        group=(x*side>min_x)&(y>low)&(y<high)
                        reports[name+str(side)]=dict(p90Mm=float(np.percentile(displacement[group],90)),
                                                     p90NormalChange=float(np.percentile(delta[group],90)))
                        self.assertGreater(reports[name+str(side)]['p90Mm'],1.4,name+str(side))
                        self.assertGreater(reports[name+str(side)]['p90NormalChange'],.045,name+str(side))
                self.assertLess(displacement.max(),15,part)
                before=p.astype('f8').reshape(-1,3,3);after=sculpt[:,:3].astype('f8').reshape(-1,3,3)
                normals=lambda t:np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
                self.assertTrue(((normals(before)*normals(after)).sum(1)>=0).all(),part+' inverted triangles')
        print(json.dumps(reports,sort_keys=True))

if __name__=='__main__':
    unittest.main()
