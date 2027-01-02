// ---- Chunhyang: her poses are layers from the character studio (chunhyang.js), joined at their pivots and painted on the same canvas
const HER={job:null,ready:false,bad:false,poses:{},tracks:{},girl:null};
function fetchHer(){
  return HER.job||=new Promise((ok,no)=>{const s=document.createElement('script');s.src='chunhyang.js';s.onload=ok;s.onerror=()=>no(new Error('chunhyang.js'));document.head.append(s)}).then(()=>{
    const d=window.CHUNHYANG;delete window.CHUNHYANG;unpack(d);const img=u=>{const i=new Image;i.src=u;return i};
    for(const k in d.poses){const by={};HER.poses[k]=d.poses[k].map(l=>by[l.n]={...l,im:img(l.src)});for(const l of HER.poses[k]){l.up=by[l.up];if(l.lids)for(const s in l.lids)l.lids[s]=img(l.lids[s])}}
    HER.tracks=d.tracks;HER.girl=d.girl;return Promise.all([...HER.poses.cover,...HER.poses.r0,...HER.poses.r1,...HER.poses.r2,...HER.poses[0]].map(l=>l.im.decode().catch(()=>{})))}).then(()=>{HER.ready=true;HER.bad=false;return true})
    .catch(e=>{HER.job=null;HER.bad=true;console.warn('Chunhyang off',String(e));return false});
}
const mul=(m,n)=>[m[0]*n[0]+m[2]*n[1],m[1]*n[0]+m[3]*n[1],m[0]*n[2]+m[2]*n[3],m[1]*n[2]+m[3]*n[3],m[0]*n[4]+m[2]*n[5]+m[4],m[1]*n[4]+m[3]*n[5]+m[5]];
// where a layer is: its own turn about its pivot, then that of its parents
function joint(l,M){const v=M[l.n],[a,b]=l.p;let m=[1,0,0,1,0,0];if(v){const r=(v.rotate||0)/57.2958,s=v.scale??1,c=Math.cos(r)*s,d=Math.sin(r)*s;m=[c,d,-d,c,a+(v.x||0)-c*a+d*b,b+(v.y||0)-d*a-c*b]}return l.up?mul(joint(l.up,M),m):m}
function figure(x,name,M={},lid='open',only){
  for(const l of HER.poses[name]||[]){if(only&&!only.includes(l.n)||M[l.n]?.opacity===0)continue;const im=l.lids?l.lids[lid]||l.im:l.im;if(!im.naturalWidth)continue;const m=M[l.n]?.bend||joint(l,M);x.save();x.transform(...m);x.drawImage(im,...l.box);x.restore()}}
const sampled=(q,t)=>{let a=q[0];for(const b of q){if(b[0]>t){if(typeof a[1]==='string'||b[2]==='step'||t<=a[0])return a[1];const u=(t-a[0])/(b[0]-a[0]);return mix(a[1],b[1],b[2]==='linear'?u:sm(u))}a=b}return a[1]};
function played(name,t){const M={},T=HER.tracks[name];for(const k in T){const[n,p]=k.split('.');(M[n]||={})[p]=sampled(T[k],t)}return M}
// in cover she blinks and looks to both sides; the magazine is changed with the eyes, the shoulders and the hips
const resting=t=>{const M=played('cover',t%8);return[M,{half:'half',closed:'closed'}[M.rig?.eyes]||'open']};
function loading(t){const M=played('reload',Math.min(t,LOAD)),F=2400,D=F-1859,a=M.torso?.x||0,b=M.torso?.y||0;M.lower={bend:[1,0,-a/D,1-b/D,a*F/D,b*F/D]};return M}
// a shot goes through the hand at once, through the hips a little later and into the knees
const KICK={hand:u=>u<0?0:Math.min(1,u/.025)*Math.exp(-Math.max(0,u-.035)/.07),hips:u=>u<0?0:Math.sin(Math.min(1,u/.06)*Math.PI/2)*Math.exp(-Math.max(0,u-.06)/.11)*Math.cos(Math.max(0,u-.06)*6.283/.36),knees:u=>u<0?0:Math.sin(cl((u-.015)/.07)*Math.PI/2)*Math.exp(-Math.max(0,u-.085)/.09)};
function shooting(on){
  const c=m.scope,u=c?c.t-SNIPE.bang:m.shots?m.age:9,big=c?2:1,j=calm?.3:1,k=KICK.hand(u)*big*j,h=KICK.hips(u)*big*j,n=KICK.knees(u)*big*j,M={},[lx,rx]=HER.poses[on].filter(l=>l.n.startsWith('leg')).map(l=>l.p[1]),z=+on,side=Math.sign(z)||0,back=side?-15*side:-15,sink=side?9:10,top=1235;
  M.skirt={x:back*h,y:sink*n};M.leg_left={rotate:back*.95*h/(lx-top)*57.3,scale:1-sink*n/(lx-top)};M.leg_right={rotate:back*h/(rx-top)*57.3,scale:1-sink*n/(rx-top)};
  if(!side){const t=cl(m.gun/13,-1.3,1.3);M.skirt.rotate=.35*t+.45*h;M.torso={rotate:1.3*t-.5*k-.55*h,y:3*k};M.head={rotate:3.2*t-1.3*k};M.ear={rotate:-3*t+5*k};M.arm_right={rotate:10*t-2.2*k};M.arm_upper={rotate:5*t-k};M.pistol={y:-10*k,rotate:3*t-3.2*k}}
  else{const l=m.lean;M.skirt.rotate=.45*h*side;M.torso={rotate:.35*l-(.45*k+.55*h)*side,y:3*k};M.head={rotate:.9*l-1.1*k*side};M.arms={rotate:.9*l-1.8*k*side};M.pistol={rotate:1.5*l-3.4*k*side,x:-8*k*side,y:1.5*k};M.earring={rotate:-1.2*l+5*k*side}}
  return M}
const MUZ={0:[1118,325],20:[1283,278],40:[1538,326],'-20':[381,278],'-40':[126,326]};
const muzzle=(on,M)=>{const a=joint(HER.poses[on].find(l=>l.n==='pistol'),M),[x,y]=MUZ[on];return[a[0]*x+a[2]*y+a[4],a[1]*x+a[3]*y+a[5]]};
function herself(x,on){if(on==='cover'){const[M,l]=resting(m.clock);figure(x,on,M,m.s==='DEAD'?'closed':l)}else if(on==='load')figure(x,on,loading(m.t));else figure(x,on,HER.now=/^r/.test(on)?{}:shooting(on))}
// ---- her skill: the world slows down, the scope closes in on one defect, one shot
const SNIPE={zoom:.32,bang:1.4,back:1.9,end:2.2,slow:.1};
function snipe(dt,i){const y=m.ray,c=m.scope;if(!y.f.dead)y.p=y.f.kind==='legacy'?corePos(y.f):at(y.f);c.p=y.p;
  if(m.t>=SNIPE.bang&&!y.hit){y.hit=true;play('snipe');buzz([70,30,90]);burst(y.p[0],y.p[1],34,'#ffe9b0',300);if(!y.f.dead){m.hits++;if(y.f.kind==='legacy'&&(y.f.hp-=BOSS.beam)>0)y.f.hit=1;else fell(y.f)}}
  if(m.s==='SKILL'&&m.t>=SNIPE.end){m.s=i.hold?'T2':'T1R';m.t=0}}
const opened=c=>c?sm(c.t/SNIPE.zoom)*(1-sm((c.t-SNIPE.back)/(SNIPE.end-SNIPE.back))):0;
function scope(c,u){
  const R0=wide?H*.41:Math.min(W*.436,H*.3),X=W/2,Y=wide?H*.5:H*.45,t=c.t,b=t-SNIPE.bang,k=(b<0?0:Math.exp(-b/.12)),j=calm?0:(1-sm(t/1.2))*u,[px,py]=c.p,z=1+2.3*u+.35*sm((t-.3)/1)*u,
    cx=mix(px,X,u)+7*j*Math.sin(t*5),cy=mix(py,Y,u)+5*j*Math.cos(t*4.1)+14*k,R=R0*(1+1.2*(1-u));
  fc.save();fc.fillStyle=`rgba(7,4,14,${.93*u})`;fc.beginPath();fc.rect(0,0,W,H);fc.arc(X,Y,R,0,6.2832,true);fc.fill();
  fc.beginPath();fc.arc(X,Y,R,0,6.2832);fc.clip();fc.globalAlpha=Math.min(1,u*3);fc.translate(cx,cy);fc.scale(z,z);fc.translate(-px,-py);
  {const s=Math.max(W*1.04/2240,H*1.04/1260),w=2240*s,h=1260*s,g=bgz();for(const i of $('bg').querySelectorAll('img')){if(!i.naturalWidth)continue;const far=i.className==='far',l=far?0:parseFloat(i.style.left)/100,o=far?0:parseFloat(i.style.top)/100,q=far?1:parseFloat(i.style.width)/100;fc.drawImage(i,(l-.5)*w*g+W/2,(o-.3)*h*g+.3*h,q*w*g,far?h*g:q*w*g*i.naturalHeight/i.naturalWidth)}}
  const body=(im,x,y,w,h,r=0,a=1)=>{if(!im?.naturalWidth)return;fc.save();fc.globalAlpha*=a;fc.translate(x,y);if(r)fc.rotate(r/57.3);fc.drawImage(im,-w/2,-h/2,w,h);fc.restore()};
  for(const o of foes){if(o.dead||!o.e)continue;const p=at(o),r=rad(o),a=D.foe[o.K.art||o.kind],al=1-(o.gone||0);if(o.K.item){body(o.e.querySelector('img'),p[0],p[1],r*1.32,r*1.32,0,al);continue}if(!a)continue;const n=2.3/Math.max(a.w,a.h)*r,w=a.w*n,h=a.h*n;body(o.pic||o.e.querySelector('img'),p[0],p[1],w,h,o.kind==='legacy'?2*Math.sin(o.age*.9):o.kind==='loop'?o.age*260%360:Math.sin(o.age*2+o.ph)*5,al);
    if(o.cores&&o.open){const q=a.open[o.core];body(o.cores[o.core],p[0]+(q.x-.5)*w,p[1]+(q.y-.5)*h,q.w*w,q.w*w)}}
  if(m.wreck?.e){const a=D.foe.legacy,n=2.3/Math.max(a.w,a.h)*m.wreck.r;body(c.f.down,m.wreck.x,m.wreck.y,a.w*n,a.h*n)}
  for(const p of pops)if(p.t>=0&&!p.k){const q=p.t/.42;ink('boom',p.x,p.y,p.r*(1.9+2*Math.sqrt(q)),1.15*(1-q*q),p.a)}
  for(const q of bits){fc.fillStyle=q.c;fc.globalAlpha=1-q.t/q.d;fc.fillRect(q.x,q.y,q.s/2,q.s/2)}
  fc.restore();fc.save();
  {const g=fc.createRadialGradient(X,Y,R*.72,X,Y,R);g.addColorStop(0,'#07040e00');g.addColorStop(1,`rgba(7,4,14,${.7*u})`);fc.fillStyle=g;fc.beginPath();fc.arc(X,Y,R,0,6.2832);fc.fill();fc.globalAlpha=u;
    fc.strokeStyle='#e2bf7c';fc.lineWidth=3;fc.beginPath();fc.arc(X,Y,R,0,6.2832);fc.stroke();fc.strokeStyle='#e2bf7c66';fc.lineWidth=1;fc.beginPath();fc.arc(X,Y,R-7,0,6.2832);fc.stroke();
    const o=Y-15*k;fc.strokeStyle='#f6e3b8a0';fc.lineWidth=1.2;fc.beginPath();for(const[a,d]of[[1,0],[-1,0],[0,1],[0,-1]]){fc.moveTo(X+a*17,o+d*17);fc.lineTo(X+a*(R-10),o+d*(R-10));for(let n=1;n<5;n++){const e=17+(R-27)*n/5;fc.moveTo(X+a*e-d*4,o+d*e-a*4);fc.lineTo(X+a*e+d*4,o+d*e+a*4)}}fc.stroke();
    fc.fillStyle='#ff4f86';fc.beginPath();fc.arc(X,o,2.2,0,6.2832);fc.fill();if(b<0){fc.strokeStyle='#ff4f86';fc.lineWidth=2;fc.beginPath();fc.arc(X,o,17+R*.44*(1-sm((t-.3)/(SNIPE.bang-.35))),0,6.2832);fc.stroke()}
    if(b>=0&&b<.09){fc.globalAlpha=(calm?.3:.8)*(1-b/.09)*u;fc.fillStyle='#fff4de';fc.beginPath();fc.arc(X,Y,R,0,6.2832);fc.fill()}}
  fc.restore()}
// ---- who goes out today: two cards to slide, then she stands up towards the shooting pose
const CARD={h:{gem:'#8f78ff',w:'소총 · 24발',d:'빠르게 연사하는 소총 · 스킬 레이저',s:[5,1,1],c:[.54,-92,-103],gy:.828},c:{gem:'#d8284a',w:'권총 · 8발',d:'장갑을 뚫는 권총 · 스킬 스나이핑',s:[2,5,4],c:[.56,-76,-148],gy:.954}},KEYS=['h','c'],ACT=['cover','r0','r1','r2','0'];
const P={on:false,pos:0,to:0,t:0,who:null,z:0,since:0,drag:null,ui:''};
const pips=s=>['연사','위력','장갑'].map((l,i)=>`<span class="st"><span>${l}</span><span role="img" aria-label="${s[i]}/5">${[1,2,3,4,5].map(n=>`<i class="${n<=s[i]?'o':''}"></i>`).join('')}</span></span>`).join('');
for(const k of KEYS){const w=CARD[k],o='M1 544V135A134 134 0 0 1 269 135V544z',q='M8 537V135A127 127 0 0 1 262 135V537z';
  $('pb').insertAdjacentHTML('beforeend',`<div class="fr" id="b${k}"><svg width="270" height="545" fill="none"><path d="${o}" fill="url(#pk${k})"/><g stroke="url(#pkg)" opacity=".4">${[...Array(9)].map((_,i)=>{const a=(i-4)*.33-Math.PI/2;return`<path d="M${135+46*Math.cos(a)} ${135+46*Math.sin(a)}L${135+119*Math.cos(a)} ${135+119*Math.sin(a)}"/>`}).join('')}<path d="M89 135a46 46 0 0 1 92 0"/></g><path d="${o}" stroke="url(#pkg)" stroke-width="3"/><path d="${q}" stroke="url(#pkg)"/></svg></div>`);
  $('pf').insertAdjacentHTML('afterbegin',`<div class="fr" id="p${k}"><svg width="270" height="545" fill="none"><path d="M8 416H262V537H8z" fill="#150b24" fill-opacity=".94"/><path d="M1 415.500H119M151 415.500H269M8 421.500H114M156 421.500H262" stroke="url(#pkg)"/><path d="M1 414V544H269V414" stroke="url(#pkg)" stroke-width="3"/><path d="M8 421V537H262V421" stroke="url(#pkg)"/><path d="M135 401l15 15-15 15-15-15z" fill="#150b24" stroke="url(#pkg)" stroke-width="1.500"/><path d="M135 407l9 9-9 9-9-9z" fill="${w.gem}"/><path d="M135 407l9 9h-18z" fill="#fff" opacity=".35"/></svg><div class="np"><div class="n au se">${WHO[k].name}</div><div class="w"></div>${pips(w.s)}</div></div>`)}
const usable=k=>k==='h'||HER.ready,middle=()=>KEYS[Math.round(P.to)];
function choose(k){ME=WHO[usable(k)?k:'h'];MAG=ME.mag;GAP=ME.gap;SNAP=ME.snap;try{localStorage.hd2copsWho=ME.key}catch{}}
function openPick(){wake();hush();live=false;leave();reset();fetchHer();let k=0;try{k=Math.max(0,KEYS.indexOf(localStorage.hd2copsWho))}catch{}Object.assign(P,{on:true,pos:k,to:k,t:0,who:null,z:0,since:0,drag:null,ui:''});$('start').hidden=$('over').hidden=$('talk').hidden=true;$('pick').hidden=false;$('g').classList.add('pick');fitPick();play('rise');$('sel').focus({preventScroll:true})}
function closePick(){P.on=false;$('pick').hidden=true;$('g').classList.remove('pick');for(const k of KEYS)$('k'+k).width=$('k'+k).height=1}
function fitPick(){if(!P.on)return;for(const k of KEYS){$('k'+k).width=W*CD;$('k'+k).height=H*CD}$('pick').classList.toggle('wide',wide);
  const u=wide?H*.92/560:Math.min(W/390,H/844),put=(e,x,y,s)=>{e=$(e);e.style.transform=`translate(${x}px,${y}px) scale(${s}) translate(-50%,-50%)`};P.u=u;P.x=W/2-195*u;P.y=wide?H/2-462*u:(H-844*u)/2;
  for(const e of['pb','pf'])$(e).style.transform=`translate(${P.x}px,${P.y}px) scale(${u})`;
  if(wide){const c=W/2-280*u,s=Math.min(1.7,c*.9/224,H/330);put('pt',c/2+4,H*.44,s);put('ps',W-c/2-4,H*.5,s);put('pl',Math.max(W*.24,180*Math.min(1.35,H/330)),H*.5,Math.min(1.35,H/330))}else{put('pt',W/2,P.y+96*u,u);put('ps',W/2,P.y+776*u,u);put('pl',W/2,P.y+345*u,u)}}
const view1=k=>{const w=WHO[k],s=zoom*w.z1;return[s,W/2-w.x1[0]*s,H*(wide?.49:.68)-w.y1*s]};
function pick(k){if(!usable(k)){play('dry');return}if(P.who)return;P.who=k;P.since=0;play('ready');buzz(12)}
function slide(n){if(P.who)return;n=cl(n,0,1);if(n!==P.to)play('talk');P.to=n}
function goOut(){if(!P.who||P.z<.9)return;choose(P.who);closePick();start();m.s='T2';m.t=0;m.cam=1;m.intro=.5;$('f2').textContent=ME.name+' 출동!'}
function pickTick(dt){P.t+=dt;if(!P.drag)P.pos+=(P.to-P.pos)*(1-Math.exp(-dt*(calm?60:11)));P.since+=dt;P.z=P.who&&!P.off?Math.min(1,P.z+dt/.45):Math.max(0,P.z-dt/.36);if(P.off&&!P.z){P.off=false;P.who=null}m.cam=sm(P.z)}
function pickDraw(){
  const z=sm(P.z),A=(1-sm(z*2.2))*sm(P.t/.3),T=m.clock,u=P.u;$('pick').style.setProperty('--a',A);
  for(const k of KEYS){const i=KEYS.indexOf(k),d=i-P.pos,n=Math.min(1,Math.abs(d)),sc=1-(wide?.08:.14)*n,off=(wide?i-.5:d)*272,w=CARD[k],gone=P.who===k,c=$('k'+k),x=c.getContext('2d');
    for(const e of[$('b'+k),$('p'+k)]){e.style.opacity=A;e.style.transform=`translateX(${off}px) scale(${sc*(1+.05*z)})`;e.style.filter=`brightness(${1-.5*n})`;e.style.zIndex=n<.5?1:0}
    x.setTransform(1,0,0,1,0,0);x.clearRect(0,0,c.width,c.height);const al=gone?1:(1-sm(z*1.6))*sm(P.t/.3);c.style.opacity=al;c.style.filter=gone?'':`brightness(${1-.5*n})`;c.style.zIndex=n<.5?1:0;if(al<.01||!usable(k))continue;
    const s0=w.c[0]/2*sc*u,x0=P.x+u*(195+(w.c[1]/2-195)*sc+off),y0=P.y+u*(606+(w.c[2]/2-606)*sc),[s1,vx,vy]=view1(k),gx=W/2,gy=H*w.gy,e=1.218,q=gone?z:0,s=mix(s0,s1*e,q),X=mix(x0,gx+(vx-gx)*e,q),Y=mix(y0,gy+(vy-gy)*e,q),a=ACT[q<.12?0:q<.36?1:q<.64?2:q<.9?3:4],b=1+(a==='cover'?.004:.002)*Math.sin((T+i)*1.96),F=a==='cover'?2420:2450;
    x.setTransform(CD*s,0,0,CD*s*b,CD*X,CD*(Y+F*s*(1-b)));if(k==='h')paint(x,el[a],!!el[a].im);else if(a==='cover'){const[M,l]=resting(T);figure(x,a,M,l)}else figure(x,a,a==='0'?{}:undefined)}
  const on=P.who&&P.z>=.9&&!P.off,k=P.who||middle(),key=[k,on,usable(middle()),HER.bad,Math.round(P.to)].join();$('pl').style.opacity=P.off?0:sm((P.z-.88)/.12);if(key===P.ui)return;P.ui=key;
  $('pl').classList.toggle('see',!!on);$('pt').inert=$('ps').inert=$('pf').inert=!!P.who;$('pn').textContent=WHO[k].name;$('pd').textContent=CARD[k].d;$('pgem').setAttribute('fill',CARD[k].gem);
  for(const q of KEYS)$('p'+q).querySelector('.w').textContent=usable(q)?CARD[q].w:HER.bad?'지금은 불러올 수 없어':'불러오는 중…';{const q=middle();$('pi').innerHTML=`<div class="n au se">${WHO[q].name}</div><div class="w">${usable(q)?CARD[q].w:HER.bad?'지금은 불러올 수 없어':'불러오는 중…'}</div>${pips(CARD[q].s)}`;$('sel').disabled=!usable(q)}
  [0,1].forEach(i=>$('n'+i).setAttribute('fill',i===Math.round(P.to)?'url(#pkg)':'#150b24'));$('al').style.visibility=P.to?'visible':'hidden';$('ar').style.visibility=P.to?'hidden':'visible';if(on)$('yes').focus({preventScroll:true})}
{const e=$('pick');e.onpointerdown=v=>{wake();if(P.who||P.drag||v.target.closest('button'))return;P.drag={id:v.pointerId,x:v.clientX,p:P.pos,n:0};try{e.setPointerCapture(v.pointerId)}catch{}};
  e.onpointermove=v=>{const d=P.drag;if(!d||d.id!==v.pointerId)return;const x=v.clientX-d.x;d.n=Math.max(d.n,Math.abs(x));if(d.n<8)return;let p=d.p-x/(272*P.u)*(wide?-1:1);P.pos=p<0?p*.25:p>1?1+(p-1)*.25:p;d.v=x};
  e.onpointerup=e.onpointercancel=v=>{const d=P.drag;if(!d||d.id!==v.pointerId)return;P.drag=null;if(v.type==='pointercancel')return;if(d.n>=8){slide(Math.abs(d.v)>34*P.u?d.p+(wide?1:-1)*Math.sign(d.v):Math.round(d.p));return}
    const x=(v.clientX-W/2)/P.u,y=(v.clientY-P.y)/P.u;if(y<190||y>735)return;if(wide){if(Math.abs(x)<275){const n=x<0?0:1;n===P.to?pick(KEYS[n]):slide(n)}}else if(Math.abs(x)<135)pick(middle());else slide(P.to+Math.sign(x))}}
$('sel').onclick=()=>pick(middle());$('al').onclick=()=>slide(0);$('ar').onclick=()=>slide(1);$('no').onclick=()=>{if(P.who&&P.z>=.9){P.off=true;play('hide')}};$('yes').onclick=goOut;
addEventListener('keydown',e=>{if(!P.on||paused)return;if(e.key==='ArrowLeft')slide(0);else if(e.key==='ArrowRight')slide(1);else if(e.key==='Escape'&&P.who)$('no').click();else return;e.preventDefault()});
