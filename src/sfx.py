"""make.py: every sound effect of HD2Cops, built from layers: a hard transient, a body, a low thump, and the room of the bar.
Tonal parts use F#, A#, C#, E, the notes of the background music. Writes sfx/<name>.wav, ../sfx.mp3 (one file, all sounds) and sfx/map.json."""
import numpy as np, scipy.signal as S, json, lameenc, os
from scipy.io import wavfile
r=44100; g=np.random.default_rng(7); os.chdir(os.path.dirname(os.path.abspath(__file__)))
t=lambda d:np.arange(int(d*r))/r
note=lambda n:440*2**((n-69)/12)  # midi
Fs,As,Cs,E_,Fs5,As5,Cs6=[note(n) for n in(66,70,73,76,78,82,85)]
def env(d,a=.001,k=6,hold=0): x=t(d); return np.minimum(1,x/max(a,1e-5))*np.exp(-k*np.maximum(0,x-hold)/d)
def sweep(f0,f1,d,c=6,shape='sin',fm=0,ratio=2.01):
    x=t(d); f=f1+(f0-f1)*np.exp(-c*x/d); p=2*np.pi*np.cumsum(f)/r; p=p+fm*np.exp(-5*x/d)*np.sin(ratio*p); return dict(sin=np.sin,saw=lambda q:S.sawtooth(q)*.6,tri=lambda q:S.sawtooth(q,.5))[shape](p)
def noise(d,lo,hi,lo1=None,hi1=None):
    n=g.standard_normal(int(d*r)); lo1=lo1 or lo; hi1=hi1 or hi; f,_,Z=S.stft(n,r,nperseg=512,noverlap=384); k=np.linspace(0,1,Z.shape[1])[None]; L=lo*(lo1/lo)**k; H=hi*(hi1/hi)**k; f=f[:,None]+1
    Z*=1/(1+(L/f)**4)/(1+(f/H)**4); y=S.istft(Z,r,nperseg=512,noverlap=384)[1][:len(n)]; y=np.pad(y,(0,len(n)-len(y))); return y/(abs(y).max()+1e-9)
def metal(d,base,ks=(1,1.47,2.09,2.56,3.39,4.08,5.43,6.8),k=9,b=1.0):
    x=t(d); y=sum(np.sin(2*np.pi*base*q*(1+.004*g.uniform(-1,1))*x+g.uniform(0,6))*np.exp(-x*k*(1+.45*i)/d)/(1+i*.45)**b for i,q in enumerate(ks)); y[:44]*=np.linspace(0,1,44); return y/abs(y).max()
def mix(d,*L):
    o=np.zeros(int(d*r))
    for a,y,v in L: i=int(a*r); n=min(len(y),len(o)-i); o[i:i+n]+=y[:n]*v
    return o
sat=lambda y,k=1.5:np.tanh(y*k)/np.tanh(k)
def room(y,wet=.18,d=.7,dark=5200,w=.5):
    n=int(d*r); x=t(d); out=[]; pre=int(.008*r)
    for ch in(0,1):
        h=g.standard_normal(n)*np.exp(-6.2*x/d); h=S.sosfilt(S.butter(2,[180,dark],'band',fs=r,output='sos'),h)
        for q in(.011,.017,.023,.031,.043): h[int((q+ch*.0017)*r)]+=6*g.uniform(.4,1)*(-1)**int(q*1000)
        h/=np.sqrt((h**2).sum()); s=S.fftconvolve(y,h); s=np.pad(s,(pre,0)); z=np.zeros(len(s)); z[:len(y)]=y; out.append(z+wet*s)
    return np.stack(out,1)
def click(f=3000,d=.02): return noise(d,f*.5,min(f*2.4,19000))*env(d,.0003,8)
X={}
# rifle: crack, energy body, chest thump, short metal bolt. Four takes, so that a burst does not sound like a machine
for i in range(4):
    p=1+[0,.035,-.03,.015][i]; X[f'shot{i}']=room(sat(mix(.34,(0,noise(.012,2500,17000)*env(.012,.0002,5),.9),(0,noise(.16,500*p,9000,220,1400)*env(.16,.0005,7),.62),(0,sweep(1900*p,210*p,.13,9,'saw',1.4)*env(.13,.0005,6),.42),(0,sweep(210*p,52,.17,7)*env(.17,.001,5),.95),(.045,metal(.06,2300*p,k=8),.10),(.0,sweep(5200*p,900,.05,6)*env(.05,.0005,5),.16)),2.1),.20,.55,4600)
# bullet lands in a glitch: a wet digital tick
for i in range(3):
    p=[1,1.12,.92][i]; X[f'hit{i}']=room(sat(mix(.13,(0,click(4200*p),.6),(0,sweep(1500*p,420*p,.07,5,'tri',2.2,1.41)*env(.07,.0005,6),.6),(0,noise(.05,900,5000,400,1500)*env(.05,.0005,6),.35)),1.6),.10,.3)
X['block']=room(sat(mix(.3,(0,click(5200),.5),(0,metal(.28,860,k=9),.55),(0,sweep(300,170,.06)*env(.06),.4)),1.4),.16,.5)
X['clang']=room(sat(mix(.62,(0,click(3600),.8),(0,metal(.6,392,(1,1.51,1.98,2.74,3.76,4.62,5.9),k=6.5,b=.7),.62),(0,sweep(170,75,.13)*env(.13),.7)),1.5),.22,.8)
# a defect bursts: thump, glass shards, a falling digital smear and two sparkles in the key of the music
sh=mix(.7,*[(g.uniform(.0,.30)**1.3,metal(g.uniform(.08,.22),g.uniform(2200,6200),k=8),g.uniform(.08,.26)) for _ in range(16)])
X['kill']=room(sat(mix(.8,(0,noise(.02,1500,15000)*env(.02,.0003,5),.8),(0,sweep(190,40,.28,6)*env(.28,.001,4.5),1),(0,noise(.38,300,8000,120,700)*env(.38,.001,6),.6),(.01,sweep(1700,160,.25,5,'saw',3,1.5)*env(.25,.001,5),.32),(.03,sh,.75),(.05,np.sin(2*np.pi*Cs6*t(.4))*env(.4,.002,6),.13),(.11,np.sin(2*np.pi*2*Fs5*t(.4))*env(.4,.002,6),.11)),1.7),.26,.9,7000)
X['boom']=room(sat(mix(1.9,(0,noise(.03,900,14000)*env(.03,.0003,4),.9),(0,sweep(130,27,1.2,6)*env(1.2,.002,4),1.2),(0,noise(1.5,60,7000,40,260)*env(1.5,.002,5),.95),(.09,noise(.9,80,4000,50,300)*env(.9,.002,5),.6),(.10,mix(1.5,*[(g.uniform(0,1.0),metal(g.uniform(.12,.4),g.uniform(300,2600),k=7),g.uniform(.05,.2)) for _ in range(22)]),.7)),2.2),.34,1.8,4200)
# cloth and air when she stands up or drops behind the table
X['rise']=room(mix(.24,(0,noise(.22,350,3800,900,8500)*np.sin(np.pi*t(.22)/.22)**1.6,.55),(.13,click(2400),.18)),.10,.35)
X['hide']=room(mix(.28,(0,noise(.2,900,8000,250,2400)*np.sin(np.pi*t(.2)/.2)**1.4,.5),(.14,sweep(130,62,.12)*env(.12,.003,5),.55),(.14,noise(.07,200,1600)*env(.07,.001,6),.25)),.12,.4)
# magazine: release catch, slide out - a gate opens - magazine goes home, bolt snaps, the rifle hums awake
X['out']=room(sat(mix(.3,(0,click(3300,.012),.9),(0,metal(.09,1450,k=9),.45),(.022,noise(.14,1200,7500,700,3600)*np.sin(np.pi*t(.14)/.14),.30),(.125,click(2100,.02),.75),(.125,metal(.12,780,k=9),.45),(.125,sweep(220,110,.05)*env(.05),.35)),1.6),.14,.45)
X['gate']=room(mix(.75,(0,sum(np.sin(2*np.pi*f*t(.7)*(1+.0015*q))*env(.7,.10,4.5) for f,q in((Fs,0),(Cs,1),(Fs5,-1),(As5,1))),.13),(0,noise(.5,1800,6000,4000,14000)*env(.5,.14,5),.10)),.40,1.2,8000)
X['in']=room(sat(mix(.62,(0,noise(.04,900,6000)*env(.04,.004,4),.3),(.03,click(2500,.018),1),(.03,metal(.15,620,k=8),.6),(.03,sweep(240,70,.12,6)*env(.12,.0005,5),1),(.15,click(4200,.012),.75),(.15,metal(.10,1700,k=8),.45),(.19,click(3000,.014),.9),(.19,metal(.12,1050,k=8),.5),(.21,(np.sin(2*np.pi*Fs*t(.38))+.6*np.sin(2*np.pi*Cs*t(.38)))*env(.38,.05,4),.14)),1.6),.16,.5)
X['dry']=room(mix(.1,(0,click(2600,.012),.6),(.0,metal(.06,1900,k=9),.3)),.08,.25)
# warnings from the glitches
X['aim']=room(mix(.24,*[(a,sweep(f*1.02,f,.075,4,'tri',1.6,1.5)*env(.075,.003,4),.5) for a,f in((0,E_*2),(.095,E_*2*2**(1/12)))]),.16,.5)
X['foe']=room(sat(mix(.42,(0,sweep(1500,130,.32,5,'saw',4,.51)*env(.32,.002,4),.5),(0,noise(.3,500,5000,200,900)*env(.3,.003,5),.4),(0,sweep(160,60,.14)*env(.14),.5)),1.8),.2,.6)
X['guard']=room(sat(mix(.32,(0,click(1800,.02),.7),(0,noise(.16,150,2600,90,600)*env(.16,.0005,6),.8),(0,sweep(170,58,.18,7)*env(.18,.0008,5),1),(.015,mix(.25,*[(g.uniform(0,.14),click(g.uniform(1500,4500),.012),g.uniform(.1,.3)) for _ in range(9)]),.6)),1.8),.18,.6)
X['hurt']=room(sat(mix(.5,(0,noise(.05,200,3500)*env(.05,.0005,5),.7),(0,sweep(150,38,.34,6)*env(.34,.001,4.5),1.2),(.02,sweep(900,240,.25,4,'saw',3,.99)*env(.25,.004,5),.18)),1.9),.16,.5,2600)
X['crash']=room(sat(mix(2.0,(0,noise(.04,600,13000)*env(.04,.0004,4),1),(0,sweep(120,30,.8,6)*env(.8,.001,4.5),1.2),(0,noise(1.1,90,6000,60,500)*env(1.1,.002,6),.9),(.03,mix(1.8,*[(1.5*g.uniform(0,1)**1.8,(metal(g.uniform(.05,.18),g.uniform(260,900),(1,1.7,2.4,3.3),k=9) if g.uniform()<.6 else metal(g.uniform(.1,.3),g.uniform(2500,6000),k=8)),g.uniform(.08,.36)) for _ in range(38)]),.8)),2),.3,1.4)
# laser: charge, release, long bright beam with a sub drop
c=.15; X['laser']=room(sat(mix(1.35,(0,sweep(260,2300,c,-3,'saw',1.2)*np.linspace(0,1,int(c*r))**2,.35),(0,noise(c,2000,9000,5000,16000)*np.linspace(0,1,int(c*r))**2,.3),(c,noise(.03,1200,16000)*env(.03,.0003,4),1),(c,sweep(170,32,.7,5)*env(.7,.001,3.6),1.15),(c,sum(sweep(f*3,f,.75,7,'saw',.8)*env(.75,.001,4) for f in(Fs,Fs*1.006,Cs*.997,Fs/2)),.26),(c,noise(.65,900,13000,300,2600)*env(.65,.001,4.5),.42)),2),.34,1.5,8000)
bell=lambda f,d=.9,k=6:(np.sin(2*np.pi*f*t(d)+1.4*np.exp(-9*t(d))*np.sin(2*np.pi*f*3.01*t(d)))+.25*np.sin(2*np.pi*f*2*t(d)))*env(d,.002,k)
X['ready']=room(mix(1.0,(0,bell(Fs5),.3),(.07,bell(Cs6),.3),(.14,bell(2*Fs5),.26),(0,noise(.3,3000,9000,7000,17000)*env(.3,.08,5),.08)),.36,1.3,9000)
X['weak']=room(mix(.9,(0,bell(As5,.7),.34),(.09,bell(2*Fs5,.8),.34),(0,noise(.2,1500,8000)*env(.2,.02,5),.1)),.32,1.1,9000)
X['shut']=room(sat(mix(.5,(0,click(1700,.02),.8),(0,metal(.4,210,k=8),.6),(0,sweep(140,48,.2)*env(.2),1),(.05,click(2600,.015),.4)),1.6),.2,.7)
w=lambda f,d:(np.sign(np.sin(2*np.pi*f*t(d)))*.25+np.sin(2*np.pi*f*t(d))+.6*np.sin(2*np.pi*f*1.5*t(d)))*np.minimum(1,np.minimum(t(d)/.02,(d-t(d))/.06))
X['warn']=room(sat(mix(1.7,*[(a,w(f,.3),.32) for a,f in((0,Fs/2),(.42,note(55)),(.84,Fs/2),(1.26,note(55)))],(0,sweep(70,38,1.2,3)*env(1.2,.01,3),.7)),1.5),.3,1.2,4000)
X['over']=room(mix(2.0,*[(i*.23,bell(f,1.2,5),.3) for i,f in enumerate((Cs,As,Fs,note(61)))],(0,sweep(90,42,1.4,3)*env(1.4,.02,3),.5)),.42,1.8,5000)
X['ok']=room(mix(1.6,*[(i*.085,bell(f,1.1,5.5),.27) for i,f in enumerate((Fs,As,Cs,Fs5,As5))]),.38,1.5,9000)
X['talk']=room(mix(.35,(0,bell(Cs,.3,7),.22),(.045,bell(Fs5,.3,7),.18)),.2,.6,9000)
# recovery: a glint when it appears, a warm rising chord when it is taken
X['gift']=room(mix(.8,(0,bell(2*Fs5,.5,8),.22),(.06,bell(2*Cs6,.6,8),.2),(0,noise(.4,4000,12000,8000,17000)*env(.4,.05,6),.05)),.36,1.1,10000)
X['heal']=room(mix(1.3,*[(i*.055,bell(f,.9,5),.26) for i,f in enumerate((Fs,As,Cs,Fs5,Cs6))],(0,noise(.45,1500,6000,4000,14000)*np.sin(np.pi*t(.45)/.45)**2,.10)),.36,1.2,9000)
# loudness: each sound gets its place next to a shot (rms of the loudest 50 ms)
LV=dict(gift=-22,heal=-17,shot=-17,hit=-23,block=-21,clang=-19,kill=-15,boom=-11.5,rise=-28,hide=-26,out=-20,gate=-26,dry=-24,aim=-22,foe=-20,guard=-17,hurt=-13.5,crash=-12.5,laser=-11.5,ready=-20,weak=-19,shut=-18,warn=-17,over=-18,ok=-19,talk=-28); LV['in']=-17
Y=[]; M={}; at=.05
for n,y in X.items():
    d=S.sosfilt(S.butter(2,30,'high',fs=r,output='sos'),y,axis=0); q=int(.05*r); p=np.convolve((d**2).mean(1),np.ones(q)/q,'valid').max(); d*=10**(LV[n.rstrip('0123456789')]/20)/np.sqrt(p); pk=abs(d).max(); d=np.where(abs(d)>.7,np.sign(d)*(.7+.28*np.tanh((abs(d)-.7)/.28)),d)
    e=np.nonzero(abs(d).max(1)>.0015)[0][-1]+1; d=d[:e]; f=min(1200,len(d)//4); d[-f:]*=np.linspace(1,0,f)[:,None]; wavfile.write(n+'.wav',r,(d*32767).astype('int16')); M[n]=[round(at,4),round(len(d)/r,4)]; Y+=[d,np.zeros((int(.06*r),2))]; at+=len(d)/r+int(.06*r)/r; print(f'{n:6s} {len(d)/r:.2f} s peak {pk:.2f}',end=' | ')
y=np.concatenate([np.zeros((int(.05*r),2))]+Y); e=lameenc.Encoder(); e.set_bit_rate(160); e.set_in_sample_rate(r); e.set_channels(2); e.set_quality(2); b=e.encode((y*32767).astype('<i2').tobytes())+e.flush(); open('../sfx.mp3','wb').write(b); json.dump(M,open('map.json','w')); print('\ntotal',round(len(y)/r,1),'s',round(len(b)/1e6,2),'MB')
