"""Builds game.html (one file) from play.html's pictures plus the defects, the counter with its floor and the broken counter. Run play_parts.py and play.py first."""
import json, re, os, io, base64, sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as nd
s=open('play.html').read(); D=json.loads(re.search(r'const D=(\{.*?\})</script>',s,re.S).group(1))
def uri(i,q=86): b=io.BytesIO(); i.save(b,'WEBP',quality=q,method=4); return 'data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()
get=lambda u:Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).convert('RGBA')
def ground(i,feet=None):      # contact shadow under every knee and shoe that touches the floor
    a=np.asarray(i)[...,3]>128; H=a.shape[0]; b=np.where(a.any(0),H-1-a[::-1].argmax(0),0); low=b>b.max()-105; q,n=nd.label(low); m=Image.new('L',i.size,0); d=ImageDraw.Draw(m)
    for k in range(1,n+1):
        x=np.where(q==k)[0]
        if len(x)<12: continue
        y=int(np.percentile(b[x],80)); d.ellipse((x[0]-26,y-13,x[-1]+26,y+19),fill=200); d.ellipse((x[0]-4,y-6,x[-1]+4,y+9),fill=255)
    o=Image.new('RGBA',i.size,(8,3,16,0)); o.putalpha(m.filter(ImageFilter.GaussianBlur(9)).point(lambda v:int(v*.85))); o.alpha_composite(i); return o
for n in('cover','r0','r1','r2'): D['img'][n]=uri(ground(get(D['img'][n])))
D['p'].update(json.load(open('load_parts.json')))
D['p']['l0']=uri(ground(get(D['p']['l0'])))
rgba0=lambda a,al:Image.fromarray(np.dstack([a,al*255]).clip(0,255).astype('uint8')); EYES=(745,860,1310,1130)
def key(p,size):
    a=np.asarray(Image.open(p).convert('RGB').resize(size,3)).astype(float); m=np.maximum(a[...,0],a[...,2]); al=np.clip((95-(a[...,1]-m))/70,0,1); a[...,1]=np.minimum(a[...,1],m+3); return a,al
for n in('down','up'):   # reload: only the eyes come from the new heads, the hair stays
    f='../../sources/hyangdani/gemini-cops/load/load_head_'+n+'.png'
    if not os.path.exists(f): continue
    c=np.asarray(Image.open(f).convert('RGB').resize((1800,1800),3)).astype(float); m=np.zeros((1800,1800)); m[EYES[1]:EYES[3],EYES[0]:EYES[2]]=1; m=nd.gaussian_filter(m,16)
    o=Image.new('RGBA',(1662,2496)); h=rgba0(c,m).resize((600,600),1); o.paste(h,(540,970)); D['p']['eyes_'+n]=uri(o.resize((1110,1665),3),90)
B='../../sources/bar/gemini-bar/'
a,al=key(B+'cops_front.png',(2240,1260)); t=int(np.argmax((al>.5).mean(1)>.9))+2
def unmark(a):                # the panels repeat every 0.2853 of the width: cover the watermark with its neighbour
    P=round(.2853*2240); x0,x1,y0,y1=1960,2160,980,1180; m=np.zeros(a.shape[:2]); m[y0:y1,x0:x1]=1; m=nd.gaussian_filter(m,10)[...,None]; return a*(1-m)+np.roll(a,P,1)*m
rgba=lambda a,al:Image.fromarray(np.dstack([a,al*255]).clip(0,255).astype('uint8'))
a=unmark(a); D['p']['front']=uri(Image.fromarray(a[t:].clip(0,255).astype('uint8')),84); D['frontR']=(1260-t)/2240
up=60; strip=a[1200:1258]; n=460; src=a[1258-up:1258]   # the marble goes on below the picture: mirrored, stretched towards the viewer, darker
z=(np.arange(n)/n)**.85*2.6*57; tri=np.abs((z+57)%114-57); lo=np.floor(57-tri).astype(int).clip(0,57); hi=(lo+1).clip(0,57); w=(57-tri-lo)[:,None,None]; ext=(strip[lo]*(1-w)+strip[hi]*w)*np.interp(np.arange(n),[0,130,n],[1,1.75,.75])[:,None,None]
D['p']['floor']=uri(Image.fromarray(np.concatenate([src,ext]).clip(0,255).astype('uint8')),80); D['floorTop']=(1258-up-t)/2240
if os.path.exists(B+'cops_front_cracked.png'):   # only the damage, in three steps; the counter itself stays the first picture
    f=lambda n:np.asarray(Image.open(B+n).convert('RGB').resize((2240,1260),3)).astype(float); c=f('cops_front_cracked.png'); dif=nd.gaussian_filter(np.abs(c-f('cops_front.png')).max(2),2); hard=dif>15; hard[:t+3]=0; hard[1170:]=0; hard[960:,1950:]=0
    q,z=nd.label(nd.binary_dilation(hard,iterations=9)); sz=nd.sum(hard,q,range(1,z+1)); L=[k for k in range(1,z+1) if sz[k-1]>120]; L.sort(key=lambda k:nd.center_of_mass(q==k)[1] if 0 else np.where((q==k).any(0))[0].mean()); step=np.zeros(z+1,int)
    for n,k in enumerate(L): step[k]=1+(n*2)%3
    D['p']['crack']=[]
    for s in(1,2,3):
        m=nd.gaussian_filter(nd.binary_dilation((step[q]==s)&hard,iterations=5).astype(float),2.5); m[:t]=0; D['p']['crack'].append(uri(rgba(c,m).crop((0,t,2240,1260)),82))
    print('damage pieces',len(L))
if os.path.exists(B+'cops_front_broken.png'):
    b,bl=key(B+'cops_front_broken.png',(2240,1260)); bl[1210:1258]*=np.linspace(1,0,48)[:,None]; bl[1258:]=0; D['p']['broken']=uri(rgba(unmark(b),bl).crop((0,t-120,2240,1260)),84); D['brokenTop']=120/2240
G='../../sources/defects/gemini-defects/'; D['foe']={}
for n in('null','loop','leak','lost404','race'):
    if not os.path.exists(G+n+'.png'): continue
    a,al=key(G+n+'.png',(900,900)); q,c=nd.label(al>.5); sz=nd.sum(al>.5,q,range(1,c+1)); keep=np.isin(q,1+np.where(sz>250)[0]); al*=nd.binary_dilation(keep,iterations=3); al[800:,800:]*=(q[800:,800:]==1+np.argmax(sz)); y,x=np.where(al>.3)
    c=rgba(a,al).crop((x.min(),y.min(),x.max()+1,y.max()+1)); c.thumbnail((400,400),3); o=Image.new('RGBA',(c.width+36,c.height+36)); o.paste(c,(18,18)); h=o.getchannel('A')
    def halo(rgb,r,g): w=Image.new('RGBA',o.size,rgb+(0,)); w.putalpha(h.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(r)).point(lambda v:min(255,int(v*g)))); return w
    q0=halo((255,60,125),9,1.0); q0.alpha_composite(halo((255,150,190),1.6,1.0)); q0.alpha_composite(o); c=q0  # a pink rim, or the dark bodies sink into the night sky
    D['foe'][n]=dict(src=uri(c),w=c.width,h=c.height)
# the boss: bigger, its parts kept whole, only the watermark in the lower right corner goes
if os.path.exists(G+'legacy_armor.png'):
    a,al=key(G+'legacy_armor.png',(1536,1536)); q,c=nd.label(al>.5); sz=nd.sum(al>.5,q,range(1,c+1)); big=q==1+np.argmax(sz); al[1390:,1390:]=0; al*=nd.binary_dilation(big,iterations=45); y,x=np.where(big)
    c=rgba(a,al).crop((x.min(),y.min(),x.max()+1,y.max()+1)); print('boss box',x.min()/1536,y.min()/1536,x.max()/1536,y.max()/1536); c.thumbnail((900,900),3); o=Image.new('RGBA',(c.width+36,c.height+36)); o.paste(c,(18,18)); h=o.getchannel('A')
    q0=halo((255,60,125),12,.9); q0.alpha_composite(halo((255,150,190),2,1.0)); q0.alpha_composite(o); D['foe']['legacy']=dict(src=uri(q0,88),w=q0.width,h=q0.height)
    if os.path.exists(G+'legacy_open.png'):   # same picture with the four hatches open: only the round holes are taken from it
        b,_=key(G+'legacy_open.png',(1536,1536)); R=78; Y,X=np.mgrid[-R:R,-R:R]; m=np.clip((R-3-np.hypot(X,Y))/5,0,1); K=c.width/(x.max()+1-x.min()); L=[]
        for u,v in((966,740),(1316,850),(622,850),(966,1108)):   # the order of CORES
            u,v=round(u*1536/1932),round(v*1536/1932); i=rgba(b[v-R:v+R,u-R:u+R],m); L.append(dict(src=uri(i,90),x=((u-x.min())*K+18)/q0.width,y=((v-y.min())*K+18)/q0.height,w=2*R*K/q0.width))
        D['foe']['legacy']['open']=L
    if os.path.exists(G+'legacy_down.png'):   # beaten: the same frame, the whole picture changes
        b,bl=key(G+'legacy_down.png',(1536,1536)); bl[1390:,1390:]=0; b=rgba(b,bl).crop((x.min(),y.min(),x.max()+1,y.max()+1)).resize(c.size,3); o=Image.new('RGBA',q0.size); o.paste(b,(18,18)); D['foe']['legacy']['down']=uri(o,88)

# light effects: black turns into transparency
if os.path.exists(G+'fx_sheet.png'):
    a=np.asarray(Image.open(G+'fx_sheet.png').convert('RGB').resize((1600,1600),3)).astype(float); a=(a-7).clip(0,255)*255/248; D['fx']={}
    for n,(x0,y0,x1,y1,w) in dict(beam=(80,250,720,560,512),hit=(890,90,1510,710,300),boom=(80,880,720,1520,420),bolt=(940,940,1460,1460,220)).items():
        c=a[y0:y1,x0:x1]; m=c.max(2); q=Image.fromarray(np.dstack([c*255/np.maximum(m,1)[...,None],m]).clip(0,255).astype('uint8'))
        e=np.minimum.reduce([np.arange(q.width)[None].repeat(q.height,0),np.arange(q.width)[None,::-1].repeat(q.height,0),np.arange(q.height)[:,None].repeat(q.width,1),np.arange(q.height)[::-1,None].repeat(q.width,1)]); q.putalpha(Image.fromarray((np.asarray(q)[...,3]*np.clip(e/24,0,1)).astype('uint8')))   # no hard cell border
        q=q.resize((w,round(w*q.height/q.width)),3); D['fx'][n]=uri(q,88)
# HUD icons, cut one by one
if os.path.exists(G+'ui_sheet.png'):
    a,al=key(G+'ui_sheet.png',(1536,1536)); D['ui']={}; names='shield heart clock bug laser mag sound set aim'.split()
    for k,n in enumerate(names):
        x0,y0=k%3*512,k//3*512; c,l=a[y0:y0+512,x0:x0+512],al[y0:y0+512,x0:x0+512].copy()
        if k==8: l[440:,440:]=0
        q,z=nd.label(l>.4); sz=nd.sum(l>.4,q,range(1,z+1)); l*=nd.binary_dilation(np.isin(q,1+np.where(sz>60)[0]),iterations=3); y,x=np.where(l>.4); cx,cy,h=(x.min()+x.max())/2,(y.min()+y.max())/2,max(np.ptp(x),np.ptp(y))/2+5; i=rgba(c,l).crop((round(cx-h),round(cy-h),round(cx+h),round(cy+h))).resize((144,144) if n=='aim' else (96,96),3); D['ui'][n]=uri(i,92)
        if n=='aim': t=np.asarray(i).astype(float); u=t[...,:3].max(2,keepdims=True); D['ui']['aimOn']=uri(Image.fromarray(np.dstack([u*[1.05,.36,.56],t[...,3]]).clip(0,255).astype('uint8')),92)
    print('icons',list(D['ui']))
# front shooting cut in layers. The rifle is its own whole picture; hands and body are cut from the key picture
import gun_split as GS
k0=D['img']['0']; pic0=get(k0); A0=np.asarray(pic0).astype(float); al0=A0[...,3]/255; M=lambda p:np.asarray(GS.mask(p,pic0.size)).astype(float)/255; allm=M(GS.ALL)
lay=lambda m:rgba(A0[...,:3],al0*m)
import ref_parts as RP
AF='../../sources/hyangdani/gemini-cops/aim_front/aim_front_'; f=pic0.width/1664
def whole(part,box):                      # a whole received part, placed where the key picture has it
    b=RP.BOXES[box]; k,dx,dy=np.load(f'ask/fit_aim_front_{part}.npy'); a,al=GS.keyed(f'{AF}{part}.png'); q,n=nd.label(al>.5); z=nd.sum(al>.5,q,range(1,n+1)); al=al*nd.binary_dilation(q==1+np.argmax(z),iterations=3)
    ix=nd.distance_transform_edt(~nd.binary_erosion(al>.97,iterations=2),return_indices=True)[1]; edge=(al>0)&~nd.binary_erosion(al>.97,iterations=2); a=np.where(edge[...,None],a[ix[0],ix[1]],a)   # no green in the rim
    w=(b[2]-b[0])*k/a.shape[1]; pm=np.dstack([a*al[...,None],al*255]).clip(0,255); S=1/(w*f); T=(S,0,-(b[0]+dx)*f*S,0,S,-(b[1]+dy)*f*S); r=max(0,S/2-.5)*.8
    ch=[Image.fromarray(nd.gaussian_filter(pm[...,c],r).astype('float32')) for c in range(4)]
    v=np.dstack([np.asarray(c.transform(pic0.size,Image.AFFINE,T,Image.BICUBIC)) for c in ch]); a4=v[...,3:]/255; return rgba((v[...,:3]/np.maximum(a4,1e-3)).clip(0,255),a4[...,0].clip(0,1))
allm=allm*(1-M(GS.HAND)); hm=M(GS.HEAD)*(1-allm)
G0=dict(arm=whole('arm_left','arm_l'),rifle=GS.fit(AF+'rifle.png',pic0.size),palm=lay(M(GS.PALM)),head=whole('head','head'),body=lay((1-allm)*(1-hm)))
t=np.asarray(G0['arm']).astype(float); G0['arm']=rgba(t[...,:3],t[...,3]/255*M(GS.ARM_L))
D['gun']={n:uri(i) for n,i in G0.items()}; D['img']['0']=D['gun']['body']; print('front cut:',list(G0))
GG=json.load(open('girl.json')); D['girl']=GG['files']   # run girl.py after a change of the engine or its motions
R='../../assets/background/bar/images/'; D['room']=dict(bg=uri(Image.open(R+'background.png').convert('RGB')),table=uri(Image.open(R+'table.png').convert('RGBA'),90))
# phones: every character picture and overlay keeps only its drawn part; the page puts it back in place
def crop(u,room=0):
    i=get(u); b=i.getchannel('A').point(lambda v:255*(v>3)).getbbox() or (0,0,8,8); b=(max(0,b[0]-2),max(0,b[1]-2),min(i.width,b[2]+2),min(i.height,b[3]+2)); return dict(src=uri(i.crop(b),88),x=b[0]/i.width,y=b[1]/i.height,w=(b[2]-b[0])/i.width,h=(b[3]-b[1])/i.height)
for d,ks in((D['img'],list(D['img'])),(D['gun'],[k for k in D['gun'] if isinstance(D['gun'][k],str)]),(D['p'],[k for k in D['p'] if isinstance(D['p'][k],str) and (k[0]=='l' or k[:4]=='eyes')])):
    for k in ks: d[k]=crop(d[k])
D['p']['crack']=[crop(u) for u in D['p'].get('crack',[])]
# the pictures become files in the browser's memory, and their long text is thrown away
DATA="""const D=JSON.parse(document.getElementById('data').textContent);document.getElementById('data').remove();(function f(o){for(const k in o){const v=o[k];if(v&&typeof v==='object')f(v);else if(typeof v==='string'&&v.startsWith('data:image')){const c=v.indexOf(','),q=atob(v.slice(c+1)),a=new Uint8Array(q.length);for(let i=0;i<a.length;i++)a[i]=q.charCodeAt(i);o[k]=URL.createObjectURL(new Blob([a],{type:v.slice(5,v.indexOf(';'))}))}}})(D)"""
o=open('game_page.html').read().replace('/*DATA*/',DATA).replace('<!--DATA-->','<script id="data" type="application/json">'+json.dumps(D).replace('</','<\\/')+'</script>').replace('/*GIRL*/',GG['js'].replace('</script','<\\/script')); open('game.html','w').write(o); print('game.html',round(len(o)/1e6,2),'MB, defects drawn:',list(D['foe']),'broken counter:','broken' in D['p'])
