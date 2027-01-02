"""chunhyang.py <studio folder>: chunhyang.js = Chunhyang's poses in layers, and her idle and fall for the result screens.

The page loads it after the first screen, so that the game starts as fast as before. The pistol is never one picture with a hand:
body, slide and magazine stay layers of their own, and only the three cuts of standing up are flattened.
"""
import base64, io, json, pathlib, sys
from multiprocessing import Pool
from PIL import Image
STUDIO = pathlib.Path(sys.argv[1]); R = STUDIO / 'assets/characters/chunhyang'; HERE = pathlib.Path(__file__).parent.parent
SCALE = .7          # the other poses of the game have about this size too; what is small on the screen stays sharp enough
KEEP = ('pistol', 'gun', 'slide', 'mag', 'iris', 'lids', 'earring', 'ear')      # small things keep their full size
SKIP = ('counter', 'contact')


def uri(image, quality=86):
    b = io.BytesIO(); image.save(b, 'WEBP', quality=quality, method=6, exact=False)
    return 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()


def smaller(image, k):
    if k == 1: return image
    return image.convert('RGBa').resize((max(1, round(image.width * k)), max(1, round(image.height * k))), Image.LANCZOS).convert('RGBA')


def pose(job):
    name, action, lower = job
    folder = R / action; layers = []
    for l in sorted(json.loads((folder / 'manifest.json').read_text())['layers'], key=lambda l: l['z']):
        short = l['name'].split('_', 2 if action.startswith(('cops-left', 'cops-right')) else 1)[-1] if l['name'] != 'shadow' else 'shadow'
        if short in SKIP or short == 'shadow' and not lower: continue
        k = .35 if short == 'shadow' else 1 if any(n in short for n in KEEP) else SCALE
        get = lambda src: uri(smaller(Image.open(folder / src).convert('RGBA'), k))
        up = l.get('parent'); up = up and up.split('_', 2 if action.startswith(('cops-left', 'cops-right')) else 1)[-1]
        layers.append({'n': short, 'up': up, 'p': l['pivot'], 'box': l['rect'], 'src': get(l['src']),
                       **({'lids': {s: get(p) for s, p in l['states'].items()}} if 'states' in l else {})})
    return name, layers


def cut(n):
    folder = R / 'cops-rise'; im = Image.new('RGBA', (1664, 2496))
    for l in sorted(json.loads((folder / 'manifest.json').read_text())['layers'], key=lambda l: l['z']):
        if l['name'].startswith(f'rise_{n}_') and not l['name'].endswith(('_shadow', '_contact')): im.alpha_composite(Image.open(folder / l['src']).convert('RGBA'), tuple(l['rect'][:2]))
    b = im.getchannel('A').point(lambda v: 255 * (v > 3)).getbbox()
    return f'r{n - 1}', [{'n': 'all', 'up': None, 'p': [832, 1248], 'box': [b[0], b[1], b[2] - b[0], b[3] - b[1]], 'src': uri(smaller(im.crop(b), SCALE))}]


def file(p):
    if p.suffix == '.json': return str(p.relative_to(R)), 'data:application/json;base64,' + base64.b64encode(p.read_bytes()).decode()
    return str(p.relative_to(R)), uri(Image.open(p).convert('RGBA'), 88)


if __name__ == '__main__':
    jobs = [('cover', 'cops-cover', True), ('load', 'cops-reload', True), ('0', 'cops-fire', False), *((f'{s}{a}', f'cops-{n}{a}', False) for n, s in (('left', '-'), ('right', '')) for a in (20, 40))]
    used = [p for m in ('idle', 'fall') for p in [R / m / j for j in ('manifest.json', 'motion.json') if (R / m / j).exists()] + sorted((R / m / 'images').glob('*')) if p.stem != 'reference']
    with Pool(8) as pool:
        poses = pool.map_async(pose, jobs, 1); cuts = pool.map_async(cut, (1, 2, 3)); files = pool.map_async(file, used)
        poses, files = dict(poses.get() + cuts.get()), dict(files.get())
    tracks = {a: {k.split('_', 1)[1] if not k.startswith('rig') else k: v for k, v in json.loads((R / f'cops-{a}' / 'motion.json').read_text())['tracks'].items()} for a in ('cover', 'reload')}
    out = 'window.CHUNHYANG=' + json.dumps({'poses': poses, 'tracks': tracks, 'girl': files}, separators=(',', ':')) + ';'
    (HERE / 'chunhyang.js').write_text(out)
    size = lambda o: round(len(json.dumps(o)) / 1e6, 2)
    print('chunhyang.js', round(len(out) / 1e6, 2), 'MB:', {k: size(v) for k, v in poses.items()}, 'results', size(files))
