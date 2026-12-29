"""make.py: all of Hyangdan's lines (gemini/lines/*.wav) at one loudness -> ../voice.mp3 and voice.json {line: [start, length]}"""
import numpy as np, wave, json, lameenc
K=['t0','t1','t2','t3','t4','t5','c2','c3','win','near','lose','wait','aim','armor','open']; Y=[]; M={}; at=0
for k in K:
    w=wave.open(f'gemini/lines/{k}.wav'); r=w.getframerate(); x=np.frombuffer(w.readframes(w.getnframes()),'<i2')/32768; q=r//20
    x=x*10**(-13/20)/np.sqrt(np.percentile(np.convolve(x**2,np.ones(q)/q,'valid'),95)); x=np.where(abs(x)>.6,np.sign(x)*(.6+.35*np.tanh((abs(x)-.6)/.35)),x)
    g=np.zeros(int(.2*r)); M[k]=[round(at+.2,3),round(len(x)/r,3)]; Y+=[g,x,g]; at+=(len(x)+2*len(g))/r
y=np.concatenate(Y); e=lameenc.Encoder(); e.set_bit_rate(64); e.set_in_sample_rate(r); e.set_channels(1); e.set_quality(2); b=e.encode((y*32767).astype('<i2').tobytes())+e.flush(); open('../voice.mp3','wb').write(b); json.dump(M,open('voice.json','w')); print(round(at,1),'s',round(len(b)/1e6,2),'MB peak',round(abs(y).max(),2))
