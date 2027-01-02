"""see_flow.py [pc] [c]: every screen of the game, phone and PC, with Hyangdan or Chunhyang. -> flow_phone.png, flow_pc.png"""
import pathlib, io, sys; who=int('c' in sys.argv)
from playwright.sync_api import sync_playwright
from PIL import Image
U='file://'+str(pathlib.Path(__file__).parent.parent.joinpath('index.html').resolve())+'#film'
def go(b,w,h,name,cols):
    q=b.new_page(viewport=dict(width=w,height=h)); err=[]; q.on('pageerror',lambda e:err.append(str(e))); q.on('console',lambda c:c.type in('error','warning') and err.append(c.text)); q.goto(U); q.evaluate('ready'); q.wait_for_timeout(500); E=q.evaluate; S=[]
    snap=lambda:S.append(Image.open(io.BytesIO(q.screenshot())).convert('RGB')); run=lambda s:E(f'for(let i=0;i<{round(s*60)};i++)tick(1/60)')
    snap(); q.click('#begin'); q.wait_for_timeout(1000); snap(); q.wait_for_timeout(2300); q.click('#line'); q.click('#line'); q.wait_for_timeout(200); snap(); [q.click('#line') for _ in range(3)]; snap(); q.click('#chips .main'); q.wait_for_function('HER.ready'); E(f'slide({who})'); run(.8); snap(); q.click('#sel'); run(.6); snap(); q.click('#yes'); run(1.5)
    E("m.time=59.9;m.next=99;input.x=.5;input.y=.3;input.hold=true"); run(1); snap(); E("m.ammo=MAG"); run(3); E("m.boss.cyc=5.9;m.sp=100;m.ammo=MAG;m.guard=100;m.hp=100"); run(.4); E("(()=>{const c=corePos(m.boss);input.x=c[0]/W;input.y=c[1]/H})()"); run(.5); snap(); E("input.skill=[input.x,input.y]"); run(.3); snap()
    E("m.hp=1;m.guard=0;m.s='T0';land({dmg:50,X:9,Y:9})"); run(.4); q.wait_for_timeout(1500); run(1); q.wait_for_timeout(300); snap()
    q.click('#again'); E("m.time=60;m.next=99"); run(3); E("m.boss.open=true;m.boss.core=0;m.boss.hp=1;input.hold=true;(()=>{const c=corePos(m.boss);input.x=c[0]/W;input.y=c[1]/H})()"); run(.6); E("m.s"); run(1); q.wait_for_timeout(900); run(1); snap(); q.click('#home'); q.wait_for_timeout(300)
    r=(len(S)+cols-1)//cols; o=Image.new('RGB',(cols*(w+8),r*(h+8))); [o.paste(i,(k%cols*(w+8),k//cols*(h+8))) for k,i in enumerate(S)]; o.save(name); print(name,'main again:',q.is_visible('#start'),'problems',err)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle']); go(b,390,844,'flow_phone.png',6) if 'pc' not in sys.argv else go(b,1280,720,'flow_pc.png',4); b.close()
