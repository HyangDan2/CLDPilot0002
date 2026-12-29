"""bots.py [portrait|wide] [json: mode, ease, boss]: simulated players of three levels play the real page's rules (no drawing). Survival time in seconds. A model of people, not people."""
import sys, pathlib
from playwright.sync_api import sync_playwright
w,h=(390,844) if (sys.argv+['portrait'])[1]=='portrait' else (1280,720)
JS='''(o)=>{quiet=true;const res=[];const gauss=()=>Math.sqrt(-2*Math.log(Math.random()+1e-9))*Math.cos(6.283*Math.random());
for(let n=0;n<o.n;n++){run={stage:1,time:0,kills:0};begin();let got=0,tgt=null,seen=0,ex=0,ey=0,hide=0;const why={};
 while(live&&run.stage<9){const dt=1/60,i=input;
  if(!tgt||tgt.dead||tgt.gone>.6||tgt.kind==='legacy'&&!tgt.open||m.boss?.open&&tgt!==m.boss||tgt.K.item&&tgt.age>6){tgt=null;let b=1e9;for(const f of foes){if(f.dead||f.gone>.4||f.x<.04||f.x>.96)continue;if(f.kind==='race'&&foes.some(g=>g.boss===f)||f.kind==='legacy'&&!f.open)continue;const p=f.kind==='legacy'?corePos(f):at(f);let d=Math.hypot(p[0]-i.x*W,p[1]-i.y*H)+(f.aim?-o.smart*150:0)+(f.kind==='loop'?120:0)-(f.kind==='legacy'?400:0)-(f.K.item?120+2*(100-m.hp):0);if(d<b){b=d;tgt=f}}seen=(mode==='click'?1.5:1)*o.react*(.7+.6*Math.random())}
  seen-=dt;ex+=(-ex*3)*dt+gauss()*o.shake*Math.sqrt(dt)*2.4;ey+=(-ey*3)*dt+gauss()*o.shake*Math.sqrt(dt)*2.4;
  const danger=shots.length+foes.filter(f=>f.aim&&f.aim<o.lead).length;
  if(danger>=o.fear&&m.guard>0)hide=.28;hide-=dt;
  i.hold=!!tgt&&hide<=0&&m.ammo>0;
  if(mode==='click'){if(tgt&&seen<0){const p=tgt.kind==='legacy'?corePos(tgt):at(tgt);i.x=(p[0]+ex*1.5)/W;i.y=(p[1]+ey*1.5)/H}else i.hold=false;if(tgt&&tgt.tp0!==tgt.tp&&tgt.kind==='null'&&tgt.tp>tgt.tp0)seen=o.react;if(tgt)tgt.tp0=tgt.tp}else if(tgt&&seen<0){const p=tgt.kind==='legacy'?corePos(tgt):at(tgt),tx=p[0]+ex,ty=p[1]+ey,dx=tx-i.x*W,dy=ty-i.y*H,d=Math.hypot(dx,dy),v=Math.min(d,o.speed*U*dt*Math.min(1,.25+d/(U*.25)));if(d>1){i.x+=dx/d*v/W;i.y+=dy/d*v/H}}
  if(m.sp>=100&&m.on&&(m.boss?m.on===m.boss&&m.boss.open:m.on.hp>3))i.skill=[i.x,i.y];const it=foes.find(f=>f.K.item);step(dt,i);if(it&&it.dead&&it.age<GIFT.life)got++;if(!live&&won){next();tgt=null}}
 res.push([run.time+m.time,run.stage,got,m.hp])}
 const N=res.length,pc=f=>(100*res.filter(f).length/N).toFixed(0).padStart(3)+'%',t=res.map(r=>r[0]).sort((a,b)=>a-b),q=p=>t[Math.floor(p*(N-1))].toFixed(0);return `${o.name}: reaches stage 2 ${pc(r=>r[1]>1)}, 3 ${pc(r=>r[1]>2)}, 4 ${pc(r=>r[1]>3)}, 5 ${pc(r=>r[1]>4)}, 6 ${pc(r=>r[1]>5)} | time ${q(.1)} / ${q(.5)} / ${q(.9)} s | items per stage ${(res.reduce((a,r)=>a+r[2],0)/res.reduce((a,r)=>a+r[1],0)).toFixed(1)}`}'''
import json; NEW=json.loads(sys.argv[2]) if len(sys.argv)>2 else None
L=[dict(name='beginner',react=.45,shake=34,speed=1.6,lead=.15,fear=2,smart=0),dict(name='average ',react=.28,shake=20,speed=2.6,lead=.3,fear=2,smart=1),dict(name='expert  ',react=.17,shake=10,speed=4,lead=.3,fear=2,smart=2)]
with sync_playwright() as p:
    b=p.chromium.launch(); q=b.new_page(viewport={'width':w,'height':h}); q.set_default_timeout(100000); q.goto('file://'+str(pathlib.Path(__file__).parent.parent.joinpath('index.html').resolve())+'#film'); q.wait_for_timeout(300)
    print(w,h); NEW and q.evaluate('v=>{EASE=v.ease||0;mode=v.mode||"drag";if(v.hard)HARD[mode][+wide]=v.hard;if(v.dmg)EASY[mode][+wide]=v.dmg;Object.assign(GIFT,v.gift||{})}',NEW); NEW and q.evaluate('v=>{Object.assign(BOSS,v)}',NEW.get('boss',{})); [print(q.evaluate(JS,dict(l,n=NEW.get('n',40) if NEW else 40))) for l in L if not NEW or l['name'].strip() in NEW.get('who',l['name'].strip())]; b.close()
