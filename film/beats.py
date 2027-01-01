"""Where the bars of a recording are.  The player breathes, so the beats are followed one by one rather than counted from a fixed tempo.
python film/beats.py <wav>   -> film/beats.json: seconds of every beat and which of four begins a bar"""
import sys,json,wave
import numpy as np
from pathlib import Path
def beats(path,bpm=154.2,tight=90.):
    g=wave.open(str(path));sr=g.getframerate();x=np.frombuffer(g.readframes(g.getnframes()),'<i2').reshape(-1,2).mean(1)/32768;H=512;n=(len(x)-2048)//H;w=np.hanning(2048)
    S=np.stack([np.log1p(50*np.abs(np.fft.rfft(x[i*H:i*H+2048]*w))) for i in range(n)]).astype('f');d=np.maximum(0,np.diff(S,axis=0));o=d.sum(1);o=np.maximum(0,o-np.convolve(o,np.ones(40)/40,'same'));o/=o.std();fr=sr/H;P=fr*60/bpm
    lag=np.arange(int(P*.6),int(P*1.6)+1);cost=-tight*np.log(lag/P)**2;C=o.copy();B=np.full(len(o),-1)
    for i in range(lag[-1],len(o)):
        v=C[i-lag]+cost;k=int(v.argmax());C[i]=o[i]+v[k];B[i]=i-lag[k]
    i=len(o)-int(P)+int(C[-int(P):].argmax());Q=[]
    while i>=0:Q.append(i);i=B[i]
    Q=np.array(Q[::-1]);t=(Q+1)/fr+1024/sr;low=d[:,:7].sum(1);at=lambda v:np.array([v[max(0,q-2):q+3].max() for q in Q]);l=at(low);h=at(d.sum(1));chord=np.array([np.abs(S[min(n-1,q+6):q+18,8:200].mean(0)-S[max(0,q-16):max(1,q-4),8:200].mean(0)).sum() for q in Q])
    return t,l,h,chord,len(x)/sr
if __name__=='__main__':
    t,l,h,c,sec=beats(sys.argv[1]);print(len(t),'beats','%.3f .. %.3f of %.1f s'%(t[0],t[-1],sec),'tempo',[round(60/v,1) for v in np.median(np.diff(t)[:len(t)//20*20-20].reshape(-1,20),1)])
    for m in(3,4):print(m,'to a bar: low',[round(float(l[k::m].mean()),1) for k in range(m)],'chord change',[round(float(c[k::m].mean()),1) for k in range(m)],'all',[round(float(h[k::m].mean())) for k in range(m)])
    k=int(np.argmax([c[k::4].mean()/c.mean()+l[k::4].mean()/l.mean() for k in range(4)]));(Path(__file__).parent/'beats.json').write_text(json.dumps(dict(seconds=round(sec,3),first=k,beats=[round(float(v),3) for v in t])));print('bars begin with beat',k)
