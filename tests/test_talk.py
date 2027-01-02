"""test_talk.py: a tap anywhere goes on in the talk; the last one opens the choice of who goes out; buttons and settings keep their own job."""
import pathlib
from playwright.sync_api import sync_playwright
bad=0
def ok(n,v):
    global bad; bad+=not v; print('OK  ' if v else 'FAIL',n)
with sync_playwright() as p:
    b=p.chromium.launch()
    for w,h in((390,700),(844,390)):
        q=b.new_context(viewport=dict(width=w,height=h),has_touch=True,is_mobile=True).new_page(); err=[]; q.on('pageerror',lambda e:err.append(str(e))); q.goto('file://'+str(pathlib.Path(__file__).parent.parent.joinpath('index.html').resolve())+'#film'); q.evaluate('ready'); q.tap('#begin'); n=q.evaluate('LINES.length'); L=lambda:q.inner_text('#line'); a=L()
        q.touchscreen.tap(w*.3,h*.2); c=L(); ok(f'{w}: tap on her: next line',c!=a); q.tap('#line'); d=L(); ok(f'{w}: tap on the window: next line',d not in(a,c))
        q.tap('#gear'); ok(f'{w}: settings open, talk stays',q.locator('#set').is_visible() and L()==d); q.touchscreen.tap(w*.5,3); ok(f'{w}: closing settings does not go on',L()==d and not q.locator('#set').is_visible())
        for _ in range(n-3): q.touchscreen.tap(w*.3,h*.2)
        ok(f'{w}: last line',q.evaluate('step1')==n-1 and not q.evaluate('live')); q.tap('[data-k="0"]'); ok(f'{w}: listen again',q.evaluate('step1')==1)
        for _ in range(n-1): q.touchscreen.tap(w*.3,h*.2)
        ok(f'{w}: tap on the last line opens the choice',q.evaluate('P.on&&!live') and q.locator('#sel').is_visible()); ok(f'{w}: no errors',not err)
    b.close()
print('failed',bad)
