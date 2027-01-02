"""serif.py <NanumMyeongjo.ttc or Bold ttf>: serif.txt = the letters of the choice screen in Nanum Myeongjo Bold (SIL Open Font License). Needs fonttools and brotli."""
import base64, io, pathlib, re, sys
from fontTools import subset
from fontTools.ttLib import TTCollection, TTFont
H = pathlib.Path(__file__).parent; text = ''.join(re.findall(r'[가-힣]', (H / 'pick.html').read_text() + (H / 'her.js').read_text())) + '향단이춘향이 0123456789,.?!·'
fonts = TTCollection(sys.argv[1]).fonts if sys.argv[1].endswith('.ttc') else [TTFont(sys.argv[1])]
font = next(f for f in fonts if 'Bold' in str(f['name'].getDebugName(4)) and 'Extra' not in str(f['name'].getDebugName(4))); print(font['name'].getDebugName(4), '|', font['name'].getDebugName(13))
o = subset.Options(); o.flavor = 'woff2'; o.hinting = False; o.layout_features = []; s = subset.Subsetter(o); s.populate(text=text); s.subset(font)
b = io.BytesIO(); font.flavor = 'woff2'; font.save(b); (H / 'serif.txt').write_text('data:font/woff2;base64,' + base64.b64encode(b.getvalue()).decode()); print(len(set(text)), 'letters,', len(b.getvalue()) // 1024, 'KB')
