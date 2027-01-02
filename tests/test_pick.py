"""test_pick.py [width ...]: the choice of who goes out (finger, mouse, keys), and Chunhyang's pistol, reload, armour, sniping and results."""
import pathlib, sys
from playwright.sync_api import sync_playwright
bad=0; U='file://'+str(pathlib.Path(__file__).parent.parent.joinpath('index.html').resolve())+'#film'
def ok(n,v):
    global bad; bad+=not v; print('OK  ' if v else 'FAIL',n)
with sync_playwright() as p:
    b=p.chromium.launch()
    for w,h,touch in((390,844,1),(360,640,1),(844,390,1),(768,1024,1),(1280,720,0),(1920,1080,0)):
        if len(sys.argv)>1 and str(w) not in sys.argv: continue
        c=b.new_context(viewport=dict(width=w,height=h),has_touch=bool(touch),is_mobile=bool(touch)); q=c.new_page(); err=[]; q.on('pageerror',lambda e:err.append(str(e))); q.goto(U); E=q.evaluate; E('ready'); T=f'{w}x{h}: '
        run=lambda s:E(f'for(let i=0;i<{round(s*60)};i++)tick(1/60)'); hit=q.tap if touch else q.click
        hit('#begin'); hit('#chips [data-k=go]'); ok(T+'skipping the talk opens the choice, Hyangdan first',E('P.on&&P.to===0&&!live')); q.wait_for_function('HER.ready'); run(.5)
        boxes=[q.locator(k).bounding_box() for k in('#pt h2','#sel','#gear')]; inside=lambda a:a['x']>=0 and a['y']>=0 and a['x']+a['width']<=w+1 and a['y']+a['height']<=h+1
        over=lambda a,b:a['x']<b['x']+b['width'] and b['x']<a['x']+a['width'] and a['y']<b['y']+b['height'] and b['y']<a['y']+a['height']
        ok(T+'words and button on the screen, clear of the settings',all(map(inside,boxes)) and not over(boxes[0],boxes[2]) and not over(boxes[1],boxes[2]) and not over(boxes[0],boxes[1])); ok(T+'button big enough for a thumb',boxes[1]['height']>=34)
        wide=E('wide'); d=-1 if not wide else 1; X,Y=w/2,h*.45
        if touch:
            t=c.new_cdp_session(q); f=lambda k,x:t.send('Input.dispatchTouchEvent',{'type':k,'touchPoints':[] if k=='touchEnd' else [{'x':x,'y':Y}]})
            f('touchStart',X); [f('touchMove',X+d*w*.05*n) for n in range(1,6)]; mid=E('P.pos'); f('touchEnd',0)
        else: q.mouse.move(X,Y); q.mouse.down(); [q.mouse.move(X+d*25*n,Y) for n in range(1,7)]; mid=E('P.pos'); q.mouse.up()
        run(.7); ok(T+f'the cards follow the finger ({mid:.2f}) and glide to Chunhyang',.1<mid<1.3 and E('P.to===1&&P.pos>.97'))
        q.keyboard.press('ArrowLeft'); ok(T+'arrow key: back',E('P.to')==0); q.keyboard.press('ArrowRight'); run(.6); hit('#sel'); run(.6); ok(T+'she is asked about by name',q.inner_text('#pl .t')=='춘향이로 진행할까요?' and q.locator('#yes').is_visible() and inside(q.locator('#pl').bounding_box()))
        hit('#no'); run(.6); ok(T+'choose again: the cards are back',E('P.on&&!P.who&&P.z===0') and q.locator('#sel').is_visible()); hit('#sel'); run(.6); hit('#yes'); ok(T+'the game starts with her: 8 rounds',E("live&&ME.key==='c'&&MAG===8&&m.ammo===8&&!P.on") and not q.locator('#pick').is_visible()); ok(T+'she is named','춘향이' in q.inner_text('#f2')); run(1.3); ok(T+'then she takes cover',E("m.s")=='T0')
        still="foes.forEach(f=>f.e?.remove());foes=[];m.next=999;m.hp=m.guard=100;window.F=add('lost404',{x:.5,y:.3,tx:.5,ty:.3,turn:999,wait:999,hp:50,max:50});input.x=.5;input.y=.3;"
        E(still+'m.ammo=8;input.hold=true'); run(.9); a=E('[m.ammo,F.hp]'); n=8-a[0]; ok(T+f'slow and heavy: {n} rounds in 0.9 s, 5 each',n in(2,3) and a[1]==50-5*n)
        E('input.hold=false;F.hp=F.max=500'); run(.1); E('m.ammo=1;input.hold=true'); run(.8); ok(T+'empty: she changes the magazine',E('m.s')=='LOAD' and q.locator('#ld').is_visible()); E('input.hold=false'); run(.8); ok(T+'8 again',E('m.ammo')==8)
        ok(T+'her rounds go through a shield and closed armour',E("(()=>{const r=add('race',{hp:7});add('sib',{boss:r,slot:0,x:.5,y:.3,tx:0});strike(r,[9,9]);const b=add('legacy',{x:.5,y:.3,tx:.5,ty:.3,hp:30,open:false,cyc:0});strike(b,[9,9]);return r.hp+','+b.hp})()")=='4,27')
        E(still+"m.s='T0';m.t=0;m.sp=100;window.T0=m.time;input.hold=false;window.G=add('null',{x:.2,y:.3,tx:.2,ty:.3,wait:.5,tp:99,hp:9,max:9});input.skill=[.5,.3]"); run(.5); ok(T+'skill: through the scope',E("m.s==='SKILL'&&!!m.scope&&$('g').classList.contains('snipe')") and E('F.hp')>0); run(.8); ok(T+'the world is slow meanwhile',E('m.time-T0')<.6 and E('!G.aim||G.aim>.3')); run(.3); ok(T+'one shot, gone',E('F.dead')); run(.8); ok(T+'back in cover, display on again',E("m.s==='T0'&&!m.scope&&!$('g').classList.contains('snipe')"))
        E("foes.forEach(f=>f.e?.remove());foes=[];m.boss=add('legacy',{x:.5,y:.35,tx:.5,ty:.35,hp:24,max:24,open:false,cyc:0});m.sp=100;laser([.5,.35])"); ok(T+'skill against closed armour: refused, charge kept',E("m.sp===100&&!m.scope")); E("m.boss.open=true;m.boss.core=0;m.boss.hp=10;const c=corePos(m.boss);laser([c[0]/W,c[1]/H])"); run(1.5); ok(T+'against the weak point: the boss falls',E("m.s==='WIN'")); run(3.2)
        try: q.wait_for_function("hers?.now==='greet'",timeout=5000); won=True
        except Exception: won=False
        ok(T+'stage done: Chunhyang is there, one engine only',won and E('!girl.kind')); hit('#again'); ok(T+'next stage with her',E("run.stage===2&&ME.key==='c'&&m.ammo===8&&!hers.kind")); E("m.guard=0;m.hp=1;m.s='T0';land({dmg:9,X:9,Y:9})"); run(.5)
        try: q.wait_for_function("hers?.now==='fall'",timeout=5000); q.wait_for_timeout(2600); sat=E('.88<=hers.scene.move.time&&hers.scene.move.time<1.7')
        except Exception: sat=False
        run(1); ok(T+'game over: she sits on the floor',sat and q.locator('#over').is_visible()); hit('#home'); q.wait_for_function("girl.now==='idle'",timeout=5000); ok(T+'main screen: Hyangdan',E("!hers.kind")); hit('#begin'); hit('#chips [data-k=go]'); ok(T+'the last choice comes first',E('P.to')==1); ok(T+'no errors '+str(err)[:200],not err); c.close()
    q=b.new_page(viewport=dict(width=390,height=844)); err=[]; q.on('pageerror',lambda e:err.append(str(e))); q.route('**/chunhyang.js',lambda r:r.abort()); q.goto(U); E=q.evaluate; E('ready'); E('openPick()'); q.wait_for_function('HER.bad'); E('slide(1);for(let i=0;i<60;i++)tick(1/60)'); ok('without her file: says so, cannot be chosen',q.locator('#sel').is_disabled() and '불러올 수 없어' in q.inner_text('#pc .w')); E("slide(0);for(let i=0;i<60;i++)tick(1/60)"); q.click('#sel'); E('for(let i=0;i<60;i++)tick(1/60)'); q.click('#yes'); ok('Hyangdan still goes out',E("live&&ME.key==='h'&&m.ammo===24") and not err); b.close()
print('failed',bad)
