"""repack.py [data.json girl.json]: index.html = page.html, pick.html, pick.css and her.js, with the pictures and the engine.

Without arguments the pictures come from the index.html that is there, so a change of rules or looks needs no studio folder.
`--girl <studio folder>` bundles girl.ts with the studio's engine anew.
"""
import json, pathlib, re, shutil, subprocess, sys
H = pathlib.Path(__file__).parent; OUT = H.parent / 'index.html'
# the pictures become files in the browser's memory, and their long text is thrown away
DATA = """function unpack(o){for(const k in o){const v=o[k];if(v&&typeof v==='object')unpack(v);else if(typeof v==='string'&&v.startsWith('data:image')){const c=v.indexOf(','),q=atob(v.slice(c+1)),a=new Uint8Array(q.length);for(let i=0;i<a.length;i++)a[i]=q.charCodeAt(i);o[k]=URL.createObjectURL(new Blob([a],{type:v.slice(5,v.indexOf(';'))}))}}}const D=JSON.parse(document.getElementById('data').textContent);document.getElementById('data').remove();unpack(D)"""
a = sys.argv[1:]
if len(a) == 2 and a[0] != '--girl': data, engine = pathlib.Path(a[0]).read_text(), json.loads(pathlib.Path(a[1]).read_text())['js']
else:
    old = OUT.read_text(); data = re.search(r'<script id="data" type="application/json">(.*?)</script>', old, re.S)[1].replace('<\\/', '</')
    engine = re.search(r'<script>((?:"use strict";)?var GIRL=.*?)</script>', old, re.S)[1]
if a[:1] == ['--girl']:
    w = pathlib.Path(a[1]) / 'work/cops'; w.mkdir(parents=True, exist_ok=True); shutil.copy(H / 'girl.ts', w)
    engine = subprocess.run(['../../node_modules/.bin/esbuild', 'girl.ts', '--bundle', '--format=iife', '--global-name=GIRL', '--minify', '--target=es2020'], cwd=w, capture_output=True, text=True, check=True).stdout.strip()
page = (H / 'page.html').read_text()
for mark, text in {'/*PICKCSS*/': (H / 'pick.css').read_text().replace('/*SERIF*/', (H / 'serif.txt').read_text().strip()), '<!--PICK-->': (H / 'pick.html').read_text().strip(), '/*HER*/': (H / 'her.js').read_text().strip(),
                   '/*DATA*/': DATA, '<!--DATA-->': '<script id="data" type="application/json">' + data.replace('</', '<\\/') + '</script>', '/*GIRL*/': engine.replace('</script', '<\\/script')}.items():
    assert page.count(mark) == 1, mark
    page = page.replace(mark, text)
OUT.write_text(page); print('index.html', round(len(page) / 1e6, 2), 'MB')
