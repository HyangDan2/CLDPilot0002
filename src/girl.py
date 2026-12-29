"""girl.py: girl.json = the engine as one script, and the idle, greeting and fall files as data addresses."""
import json, base64, io, pathlib, subprocess
from PIL import Image
R=pathlib.Path('../../assets/characters/hyangdani'); F={}
for m,j in(('idle','manifest.json'),('greet','motion.json'),('fall','motion.json')):
    for p in [R/m/j]+([R/m/'motion.json'] if m=='idle' and (R/m/'motion.json').exists() else [])+sorted((R/m/'images').glob('*.png')):
        if p.name=='reference.png': continue
        if p.suffix=='.json': u='data:application/json;base64,'+base64.b64encode(p.read_bytes()).decode()
        else: b=io.BytesIO(); Image.open(p).convert('RGBA').save(b,'WEBP',quality=90,method=4,exact=True); u='data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()
        F[str(p.relative_to(R))]=u
js=subprocess.run(['../../node_modules/.bin/esbuild','girl.ts','--bundle','--format=iife','--global-name=GIRL','--minify','--target=es2020'],capture_output=True,text=True,check=True).stdout
json.dump(dict(js=js,files=F),open('girl.json','w')); print('engine %d KB, %d files %.1f MB'%(len(js)//1024,len(F),sum(map(len,F.values()))/1e6))
