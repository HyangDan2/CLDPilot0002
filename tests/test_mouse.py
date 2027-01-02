"""test_mouse.py: PC. A click fires only when it is on a defect; holding goes on; keys reload and fire the laser."""
import pathlib
from playwright.sync_api import sync_playwright
bad=0
def ok(n,v):
    global bad; bad+=not v; print('OK  ' if v else 'FAIL',n)
with sync_playwright() as p:
    b=p.chromium.launch(); q=b.new_page(viewport=dict(width=1440,height=810)); err=[]; q.on('pageerror',lambda e:err.append(str(e))); q.goto('file://'+str(pathlib.Path(__file__).parent.parent.joinpath('index.html').resolve())+'#film'); q.evaluate('ready'); E=q.evaluate; run=lambda s:E(f'for(let i=0;i<{round(s*60)};i++)tick(1/60)')
    q.click('#begin'); seen=''
    for _ in range(5): q.click('#line'); seen+=q.inner_text('#line')
    ok('the talk explains click, reload and E','클릭하면' in seen and '알아서 채울게' in seen and 'E 키' in seen); q.click('#line'); q.click('#sel'); E('for(let i=0;i<60;i++)tick(1/60)'); q.click('#yes'); E('for(let i=0;i<70;i++)tick(1/60)'); ok('started, click control',E("live&&mode==='click'"))
    still="foes.forEach(f=>f.e?.remove());foes=[];m.next=999;add('lost404',{x:.5,y:.3,tx:.5,ty:.3,turn:999,wait:999,hp:500,max:500})"; E(still); X,Y=720,243
    q.mouse.click(200,200); run(.5); ok('click beside a defect: nothing, she stays in cover',E("m.ammo===24&&m.s==='T0'")); q.mouse.move(200,200); q.mouse.down(); run(.5); ok('holding beside a defect: nothing',E("m.ammo===24&&m.s==='T0'")); q.mouse.up()
    q.mouse.click(X,Y); run(.35); ok('click on a defect: one shot',E('m.ammo===23&&foes[0].hp===499')); run(1.3); ok('then back in cover, full',E("m.s==='T0'&&m.ammo===24"))
    q.mouse.click(X,Y); E('foes[0].x=foes[0].tx=.3'); run(.35); ok('a clicked defect that moves on is still hit',E('m.ammo===23&&foes[0].hp===498')); run(1.3); E(still)
    q.mouse.move(X,Y); q.mouse.down(); run(.6); a=E('m.ammo'); ok('holding on a defect: keeps firing',a<21); q.mouse.move(200,200); run(.1); a=E('m.ammo'); run(.4); ok('moved off: stops',E('m.ammo')==a); q.mouse.up(); run(1.5); E('m.ammo=9;m.s="T0";m.t=0')
    q.keyboard.press('r'); run(.1); ok('R: magazine change',E("m.s==='LOAD'")); run(1.3); ok('full',E('m.ammo===24'))
    q.mouse.move(X,Y); q.keyboard.press('e'); run(.1); ok('E, gauge not full: no laser',E("m.s==='T0'")); E('m.sp=100'); q.keyboard.press('e'); run(.1); ok('E, gauge full: laser',E("m.s==='SKILL'&&m.sp===0")); run(1.2)
    E(still); E('m.sp=100'); q.mouse.move(X,Y); q.mouse.down(); run(.3); q.mouse.up(); q.click('#sk'); run(.1); ok('laser button: goes to the defect aimed at last',E("m.s==='SKILL'")); ok('no errors',not err); b.close()
print('failed',bad)
