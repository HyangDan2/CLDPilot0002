"""loop.py: cut the seamless loop out of the song. music/src.wav -> music/bgm.mp3 + music/seam.wav (8 s across the seam, to listen to)."""
import numpy as np, scipy.signal as S, lameenc, warnings, json
from scipy.io import wavfile
warnings.filterwarnings('ignore'); r,x=wavfile.read('music/pcm.wav'); x=x.astype(float)/32768; m=x.mean(1); beat=60/95
def onset(a,h=64):
    f,t,Z=S.stft(a,r,nperseg=1024,noverlap=1024-h); return np.maximum(0,np.diff(np.log1p(200*abs(Z)),axis=1)).sum(0),r/h
o,fr=onset(m); o=o-S.medfilt(o,601); o=np.maximum(o,0)
# beat phase, then exact loop length from the onsets on both sides
T=np.arange(len(o))/fr; ph=(np.angle((o*np.exp(-2j*np.pi*T/beat)).sum())/(-2*np.pi)*beat)%beat; print('beat phase',round(ph,3))
L0=48*4*beat; best=[]
for s in np.arange(ph,36,beat):
    w=int(4*beat*fr); i=int(s*fr)-w//2; a=o[i:i+w] if i>0 else None
    if a is None or s+L0+2>len(m)/r-3: continue
    c=[(np.corrcoef(a,o[i+int(L0*fr)+d:i+int(L0*fr)+d+w])[0,1],d) for d in range(-90,91)]; v,d=max(c)
    A,B=[np.abs(S.stft(m[int((q-2*beat)*r):int((q+2*beat)*r)],r,nperseg=4096)[2]) for q in(s,s+L0)]; k=np.sum(np.sqrt(A*B))/np.sqrt(A.sum()*B.sum()); best.append((v+k,s,v,k,d/fr))
best.sort(reverse=True)
for b in best[:6]: print('start %.3f beat %.0f  onsets %.3f  spectrum %.3f  shift %+.4f s'%(b[1],(b[1]-ph)/beat,b[2],b[3],b[4]))
_,s,_,_,d=best[0]; a=int((s-.02)*r); n=int(round((L0+d)*r)); f=int(.03*r); w=np.sin(np.linspace(0,np.pi/2,f))[:,None]
y=x[a:a+n].copy(); y[:f]=y[:f]*w+x[a+n:a+n+f]*w[::-1]  # the end runs into the start
p=r//2; z=np.concatenate([y[-p:],y,y[:p]]); z*=.89/abs(z).max(); print('loop',a/r,'+',n/r,'s')
e=lameenc.Encoder(); e.set_bit_rate(160); e.set_in_sample_rate(r); e.set_channels(2); e.set_quality(2); b=e.encode((z*32767).astype('<i2').tobytes())+e.flush(); open('music/bgm.mp3','wb').write(b); print('mp3 MB',len(b)/1e6)
q=np.concatenate([y[-4*r:],y[:4*r]]); wavfile.write('music/seam.wav',r,(q*.89*32767).astype('int16'))
def step(a,i): g=1024; F=lambda b:np.log1p(200*abs(np.fft.rfft(b*np.hanning(g)))); return abs(F(a[i:i+g])-F(a[i-g:i])).mean()
u=q.mean(1); v=[step(u,i) for i in range(2048,len(u)-2048,256)]; print('change at the seam %.2f, typical %.2f, 99%% %.2f'%(max(step(u,4*r+k) for k in range(-512,1537,256)),np.median(v),np.percentile(v,99)),' sample jump',round(float(abs(u[4*r]-u[4*r-1])),4),'typical max',round(float(abs(np.diff(u)).max()),4))
json.dump(dict(start=.5,len=n/r),open('music/loop.json','w'))
