"""test_voice.py: her voice: right line at the right place, one at a time, stops when skipped, setting, sound switch, softer music, and a missing file harms nothing."""
import pathlib,threading,functools,http.server
from playwright.sync_api import sync_playwright
bad=0; page=pathlib.Path(__file__).parent.parent.joinpath('index.html').resolve()
def ok(n,v):
    global bad; bad+=not v; print('OK  ' if v else 'FAIL',n)
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(page.parent))); threading.Thread(target=srv.serve_forever,daemon=True).start(); U=f'http://127.0.0.1:{srv.server_port}/{page.name}#film'
with sync_playwright() as p:
    b=p.chromium.launch()
    for touch in(True,False):
        c=b.new_context(viewport=dict(width=390,height=700) if touch else dict(width=1280,height=720),has_touch=touch,is_mobile=touch); q=c.new_page(); err=[]; q.on('pageerror',lambda e:err.append(str(e))); E=q.evaluate; hit=q.tap if touch else q.click; L='t' if touch else 'c'; now=lambda:E('vs&&vs.k')
        q.goto(U); E('ready'); q.wait_for_function('!!vb'); ok('loaded before the first tap',E('!ac&&Object.values(VOICE).every(([a,l])=>a+l+.12<(vb.F.length-1)*vb.n/vb.sr)'))
        hit('#begin'); ok('greets',now()=='t0'); q.wait_for_function('vs&&vs.s.buffer',timeout=3000); ok('and is heard',True); q.wait_for_function('Math.abs(mg?.gain.value-.108)<.01',timeout=4000); ok('music softer while she speaks',True); got=[]
        for _ in range(5): hit('#line'); got.append(now())
        ok(f'every line, {"touch" if touch else "PC"} wording {got}',got==['t1',L+'2',L+'3','t4','t5']); q.wait_for_function('!vs',timeout=5000); q.wait_for_function('Math.abs(mg.gain.value-.24)<.012',timeout=4000); ok('music comes back',True)
        hit('#chips .main'); tk=lambda n:E(f'for(let i=0;i<{n};i++)tick(1/60)'); tk(30); hit('#sel'); tk(60); hit('#yes'); ok('the game starts without talk',now() is None); E("say('자기야, 게이지가 아직이야!')"); ok('in the game: gauge line',now()=='wait'); E('window.o=vs'); E("say('자기야, 게이지가 아직이야!')"); ok('the same line does not start again',E('vs===o')); E("say('자기야, 약점이 열렸어!')"); ok('new line replaces it',now()=='open')
        hit('#gear'); ok('settings: silent',now() is None); E("(v=>{const e=$('von');e.value=v;e.dispatchEvent(new Event('input'))})(voice?0:100)"); hit('#done'); E("say('자기야, 약점이 열렸어!')"); ok('voice off: silent, effects stay',now() is None and E("!mute&&localStorage.hd2copsVoice==='0'")); hit('#gear'); E("(v=>{const e=$('von');e.value=v;e.dispatchEvent(new Event('input'))})(voice?0:100)"); hit('#done'); E("say('자기야, 약점이 열렸어!')"); ok('voice on again',now()=='open'); hit('#snd'); ok('sound off: silent',now() is None); hit('#snd')
        E('m.time=20;finish(false)'); ok('lost before the boss',now()=='lose'); E('live=true;m.boss={};finish(false)'); ok('lost to the boss',now()=='near'); E('live=true;finish(true)'); ok('won',now()=='win'); E('home()'); ok('main page: silent',now() is None); ok(f'no errors {err}',not err); c.close()
    q=b.new_page(); err=[]; q.on('pageerror',lambda e:err.append(str(e))); q.route('**/voice.mp3',lambda r:r.abort()); q.goto(U); q.evaluate('ready'); q.click('#begin'); q.click('#line'); q.wait_for_timeout(200); ok('voice missing: the game goes on',not err and q.evaluate('!vs')); b.close()
print('failed',bad)
