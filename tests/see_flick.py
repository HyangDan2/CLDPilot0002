"""see_flick.py: a flick up on a defect at different finger speeds, in both control modes. Prints when the laser goes out."""
import pathlib
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); q=b.new_context(viewport=dict(width=390,height=844),has_touch=True,is_mobile=True).new_page(); q.goto('file://'+str(pathlib.Path(__file__).parent.parent.joinpath('index.html').resolve())+'#film'); q.evaluate('ready'); t=q.context.new_cdp_session(q)
    s=lambda k,x=0,y=0:t.send('Input.dispatchTouchEvent',{'type':k,'touchPoints':[] if k=='touchEnd' else [{'x':x,'y':y}]})
    for mode in('tap','drag'):
        for gap in(8,25,35,45,60,90):
            q.evaluate(f"mode='{mode}';start();m.next=99;foes.length=0;add('null',{{x:.5,y:.3,tx:.5,ty:.3,turn:99,wait:99,hp:500,max:500}});m.sp=100;input.x=.5;input.y=.3")
            s('touchStart',195,253); q.evaluate("window.t0=performance.now();for(let i=0;i<18;i++)tick(1/60)")
            for k in range(1,7): q.wait_for_timeout(gap); s('touchMove',195,253-k*32)
            n=q.evaluate('Math.round(performance.now()-window.t0)'); r=q.evaluate("(()=>{for(let i=0;i<3;i++)tick(1/60);return m.s==='SKILL'})()"); s('touchEnd'); q.evaluate('for(let i=0;i<40;i++)tick(1/60)'); print(mode,'6 moves in',n,'ms: laser',r)
    b.close()
