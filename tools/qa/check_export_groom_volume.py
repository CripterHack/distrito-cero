"""Compare the exported undercut to its native WebGL VAO at minimum volume."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tests"))
from character_benchmark import FIX
from qa_support import launch_options


# The private exporter has already configured its program and bind-pose uniforms
# before feedback starts. Draw with the production VAO as the independent control.
CONTROL = """([key, mode, location=10]) => {
 const r=DC_APP.renderer, gl=r.gl, mesh=r.meshes[key];
 const begin=gl.beginTransformFeedback, end=gl.endTransformFeedback;
 let restore=null;
 gl.beginTransformFeedback=function(primitive){
  const previous=gl.getParameter(gl.VERTEX_ARRAY_BINDING);
  if(mode==='native'){
   gl.bindVertexArray(mesh.vao);
   if(!gl.getVertexAttrib(location,gl.VERTEX_ATTRIB_ARRAY_ENABLED)){
    gl.bindVertexArray(previous);throw Error('Missing shape attribute at '+location);
   }
   const enabled=[3,4,5,6].filter(loc=>gl.getVertexAttrib(loc,gl.VERTEX_ATTRIB_ARRAY_ENABLED));
   // Use exactly the same constant actor placement, scale and material as the export.
   for(const loc of enabled)gl.disableVertexAttribArray(loc);
   restore=()=>{for(const loc of enabled)gl.enableVertexAttribArray(loc);gl.bindVertexArray(previous);};
  }else{
   const wasEnabled=gl.getVertexAttrib(location,gl.VERTEX_ATTRIB_ARRAY_ENABLED);
   const constant=gl.getVertexAttrib(location,gl.CURRENT_VERTEX_ATTRIB);
   gl.disableVertexAttribArray(location);gl.vertexAttrib4f(location,0,0,0,0);
   restore=()=>{gl.vertexAttrib4fv(location,constant);if(wasEnabled)gl.enableVertexAttribArray(location);};
  }
  return begin.call(gl,primitive);
 };
 gl.endTransformFeedback=function(){
  try{return end.call(gl);}finally{restore();restore=null;}
 };
 try{return readProfilePart(key);}
 finally{if(restore)restore();gl.beginTransformFeedback=begin;gl.endTransformFeedback=end;}
}"""


def inspect(html):
    data = html.read_bytes()
    report = dict(htmlSha256=hashlib.sha256(data).hexdigest(), style=8, volume=-1, parts={})
    script = (ROOT / "tools/qa/player_profile_buffers.js").read_text()
    with sync_playwright() as pw, pw.chromium.launch(**launch_options()) as browser:
        page = browser.new_page(viewport={"width": 320, "height": 300})
        page.set_content(data.decode().replace("<script>", "<script>" + FIX, 1), timeout=240000)
        page.wait_for_function("!!window.DC_APP", timeout=240000)
        look = page.evaluate("({...DC.Appearance.presets.find(p=>p.id==='nomada').look,hairStyle:8,hairVolume:-1})")
        profile = page.evaluate(script, {"preset": "nomada", "outfit": 0, "appearance": look})
        groups = {p["name"]: p["key"] for p in profile["drawn"]}
        for name in ("root", "locks"):
            key = groups[name]
            actual = base64.b64decode(page.evaluate("key=>readProfilePart(key)", key))
            expected = base64.b64decode(page.evaluate(CONTROL, [key, "native"]))
            missing = base64.b64decode(page.evaluate(CONTROL, [key, "missing"]))
            if actual != expected:
                raise ValueError(name + " differs from the original WebGL vertex array")
            original = np.frombuffer(expected, "<f4").reshape(-1, 16)
            omitted = np.frombuffer(missing, "<f4").reshape(-1, 16)
            max_mm = np.linalg.norm(original[:, :3] - omitted[:, :3], axis=1).max() * 1000
            if not np.isfinite(max_mm) or max_mm <= 3:
                raise ValueError(name + " does not distinguish the missing-attribute control")
            report["parts"][name] = {
                "corners": len(original), "maximumErrorMm": 0,
                "missingAttributeDisplacementMm": round(float(max_mm), 4),
                "fittedSHA256": hashlib.sha256(expected).hexdigest(),
            }
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--html", type=Path, default=ROOT / "index.html")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    result = inspect(args.html)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result["parts"]))
