"""see_reload.py: slide down to reload at three finger speeds, then back up. Prints how far the DRAWN crosshair strays from its place, and its biggest step between two frames."""
import pathlib
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch()
    for ms in(120,220,350,480,600):
        q=b.new_context(viewport=dict(width=390,height=700),has_touch=True,is_mobile=True).new_page(); q.goto('file://'+str(pathlib.Path(__file__).parent.parent.joinpath('index.html').resolve())); q.evaluate('ready'); q.wait_for_timeout(300)
        q.evaluate("start();m.next=999;foes.length=0;add('lost404',{x:.5,y:.3,tx:.5,ty:.3,turn:999,wait:999,hp:500,max:500});input.x=.5;input.y=.3;m.ammo=9"); q.wait_for_timeout(200)
        r=q.evaluate("""async ms=>{const g=$('g'),ev=(t,y,x=200)=>g.dispatchEvent(new PointerEvent(t,{pointerId:7,pointerType:'touch',clientX:x,clientY:y,bubbles:true,cancelable:true})),f=()=>new Promise(requestAnimationFrame),log=[];
          const rec=()=>log.push([m.s,+(input.x*W).toFixed(1),+(input.y*H).toFixed(1)]);ev('pointerdown',420);for(let i=0;i<20;i++){await f();rec()}
          let t=performance.now();for(;;){const k=Math.min(1,(performance.now()-t)/ms);ev('pointermove',420+200*(1-(1-k)**2),200+10*k);await f();rec();if(k>=1)break}
          for(let i=0;i<20;i++){await f();rec()}t=performance.now();for(;;){const k=Math.min(1,(performance.now()-t)/300);ev('pointermove',620-200*k,210-10*k);await f();rec();if(k>=1)break}
          for(let i=0;i<110;i++){await f();rec()}ev('pointerup',420);return log}""",ms)
        y0=r[5][2]; print(f'slide {ms} ms: strays {max(abs(a[2]-y0) for a in r):.0f} px, biggest step {max(abs(a[2]-c[2]) for a,c in zip(r,r[1:])):.0f} px, ends {r[-1][2]-y0:+.0f} px, reload {any(a[0]=="LOAD" for a in r)}'); q.context.close()
    # aiming down without a reload: slow, and a quick short pull. The crosshair must arrive where the finger went
    for px,ms in((200,900),(60,120),(120,500)):
        q=b.new_context(viewport=dict(width=390,height=700),has_touch=True,is_mobile=True).new_page(); q.goto('file://'+str(pathlib.Path(__file__).parent.parent.joinpath('index.html').resolve())); q.evaluate('ready'); q.wait_for_timeout(300); q.evaluate("start();m.next=999;foes.length=0;input.x=.5;input.y=.3;m.ammo=9"); q.wait_for_timeout(700)
        r=q.evaluate("""async([px,ms])=>{const g=$('g'),ev=(t,y)=>g.dispatchEvent(new PointerEvent(t,{pointerId:7,pointerType:'touch',clientX:200,clientY:y,bubbles:true,cancelable:true})),f=()=>new Promise(requestAnimationFrame);ev('pointerdown',300);for(let i=0;i<20;i++)await f();const y0=input.y*H,t=performance.now();let lag=0,end=0,st='',fr=0,pt=t;for(;;){fr=Math.max(fr,performance.now()-pt);pt=performance.now();const e=performance.now()-t,k=Math.min(1,e/ms);if(e<ms+400)ev('pointermove',300+px*k);await f();const miss=y0+px*k*GAIN-input.y*H;lag=Math.max(lag,miss);if(m.s==='LOAD')st='RELOAD';if(!end&&k>=1&&Math.abs(miss)<2)end=e-ms;if(e>ms+450)break}return[lag,end,st,fr]}""",[px,ms]); print(f'aim down {px} px in {ms} ms: behind by {r[0]:.0f} px at most, arrived {r[1]:.0f} ms after the finger {r[2]}, longest frame {r[3]:.0f} ms'); q.context.close()
    b.close()
