"""test_reload.py: she reloads by herself after a short pause in cover; shooting cancels it, unless the magazine is empty. Also saves pictures of the gauge."""
import pathlib
from PIL import Image
from playwright.sync_api import sync_playwright
bad=0; o=[]
def ok(n,v):
    global bad; bad+=not v; print('OK  ' if v else 'FAIL',n)
with sync_playwright() as p:
    b=p.chromium.launch()
    for w,h in((390,700),(1280,720)):
        q=b.new_page(viewport=dict(width=w,height=h)); err=[]; q.on('pageerror',lambda e:err.append(str(e))); q.goto('file://'+str(pathlib.Path(__file__).parent.parent.joinpath('index.html').resolve())+'#film'); q.evaluate('ready'); E=q.evaluate; run=lambda s:E(f'for(let i=0;i<{round(s*60)};i++)tick(1/60)')
        E("start();m.next=999;foes=[];add('lost404',{x:.5,y:.3,tx:.5,ty:.3,turn:999,wait:999,hp:500,max:500});input.x=.5;input.y=.3"); run(1); ok(f'{w}: full: no reload',E("m.s==='T0'"))
        E('m.ammo=9'); E('input.hold=true'); run(.3); ok('shooting',E("m.s==='T2'||m.s==='T2R'")); E('input.hold=false'); a=E('m.ammo'); n=E("(()=>{let n=0;while(m.s!=='LOAD'&&n<120){tick(1/60);n++}return n/60})()"); ok(f'reload starts at once after letting go ({n:.2f} s)',n<=.35); run(.2); ok('gauge shown, says it can be cancelled',q.locator('#ld').is_visible() and '취소' in q.inner_text('#ld')); q.wait_for_timeout(350); q.screenshot(path='/tmp/_l.png'); o.append(Image.open('/tmp/_l.png').convert('RGB'))
        E('input.hold=true'); run(.1); ok('shooting cancels: old rounds kept',E("m.s!=='LOAD'") and E('m.ammo')<=a); run(.2); ok('and she shoots at once',E('m.ammo')<a and not q.locator('#ld').is_visible()); E('input.hold=false'); n=E("(()=>{let n=0;while(m.ammo<24&&n<240){tick(1/60);n++}return n/60})()"); ok(f'full again soon after letting go ({n:.2f} s)',n<=1); run(.2); ok('left alone: full',E("m.ammo===24&&m.s==='T0'"))
        E('m.ammo=1;input.hold=true'); run(.7); ok('empty: reload starts',E("m.s==='LOAD'&&m.ammo===0")); ok('gauge says so',q.inner_text('#ld').strip()=='탄창 교체 중'); q.screenshot(path='/tmp/_l.png'); o.append(Image.open('/tmp/_l.png').convert('RGB')); E('input.hold=false'); run(.05); E('input.hold=true'); run(.1); ok('empty: shooting does not cancel',E("m.s==='LOAD'")); run(1.5); ok('still held: goes on shooting when full',E("m.ammo>10&&(m.s==='T2'||m.s==='T2R')"))
        E('input.hold=false'); run(3); E('m.ammo=9;input.x=.9;input.y=.6;input.hold=true'); run(.45); ok('held beside a defect: still aims',E("m.s==='T2'")); run(.45); ok('then reloads by herself, still held',E("m.s==='LOAD'")); E('input.x=.5;input.y=.3'); run(.35); ok('crosshair on a defect: cancelled, she shoots',E("m.ammo<9&&m.s!=='LOAD'")); a=E('m.ammo'); E('input.x=.9;input.y=.6'); run(3); ok('off it again: full, aims on, no second reload',E("m.ammo===24&&m.s==='T2'")); E('input.x=.5;input.y=.3')
        E('input.hold=false'); run(3); E('m.ammo=9;input.load=true'); run(.3); E('m.sp=100;input.skill=[.5,.3]'); run(.1); ok('laser during a reload: fires',E("m.s==='SKILL'")); ok('no errors',not err)
    b.close()
s=Image.new('RGB',(1600,1100)); s.paste(o[0],(0,0)); s.paste(o[1],(400,0)); s.paste(o[2].resize((800,450)),(800,0)); s.paste(o[3].resize((800,450)),(800,460)); s.crop((0,0,1600,910)).save('/tmp/s_load.png'); print('failed',bad)
