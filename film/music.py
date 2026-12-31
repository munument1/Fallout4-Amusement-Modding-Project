"""Fairground music, made from nothing but arithmetic (no recordings): a steam-organ waltz with bass drum, tuba and bells.
python film/music.py <seconds> <out.wav>   The same length always gives the same tune."""
import sys,wave,numpy as np
R=48000;T=float(sys.argv[1]);BPM=168.;B=60/BPM;N=int(R*(T+4));rng=np.random.default_rng(11);S=np.zeros((2,N));hz=lambda m:440*2**((m-69)/12)
def band(y,lo,hi):
    n=len(y);f=np.fft.rfftfreq(n,1/R);return np.fft.irfft(np.fft.rfft(y)/np.sqrt(1+(lo/np.maximum(f,1e-3))**4)/np.sqrt(1+(f/hi)**4),n)
def add(y,at,pan=0.):
    i=int(at*R);y=y[:max(0,N-i)];S[0,i:i+len(y)]+=y*np.cos((pan+1)*np.pi/4);S[1,i:i+len(y)]+=y*np.sin((pan+1)*np.pi/4)
def pipe(m,d,v,vib=6.):
    """Organ pipe: a near-pure tone with a breath of air at the start and a slow shiver."""
    n=int(R*(d+.09));t=np.arange(n)/R;e=np.clip(t/.018,0,1)*np.clip((d+.09-t)/.09,0,1);ph=2*np.pi*hz(m)*t+.05*np.sin(2*np.pi*vib*t)*np.clip(t*4,0,1)
    y=np.sin(ph)+.34*np.sin(2*ph+.3)+.20*np.sin(3*ph)+.07*np.sin(4*ph)+.05*np.sin(5*ph);return v*e*(y+rng.normal(0,.10,n)*np.exp(-t*28))
def tuba(m,d,v):
    n=int(R*(d+.06));t=np.arange(n)/R;e=np.clip(t/.02,0,1)*np.clip((d+.06-t)/.06,0,1)*np.exp(-t*1.6);return v*e*sum(np.sin(2*np.pi*k*hz(m)*t)/k**1.25 for k in range(1,8))
def bell(m,v):n=int(R*1.5);t=np.arange(n)/R;return v*sum(a*np.sin(2*np.pi*hz(m)*q*t)*np.exp(-t*g) for q,a,g in((1,1,3.2),(2.76,.45,6),(5.4,.2,11)))
def drum(v):n=int(R*.4);t=np.arange(n)/R;return v*np.sin(2*np.pi*(58*t+1.1*(1-np.exp(-t/.03))))*np.exp(-t*11)
def tick(v):n=int(R*.10);return v*band(rng.normal(0,1,n),4200,12000)*np.exp(-np.arange(n)/R*55)
# sixteen bars, twice: C  C  G7 G7 | G7 G7 C  C | C  C7 F  F | Dm C  G7 C        then the trio in F
CH=dict(C=(36,(60,64,67)),G=(43,(59,62,65)),c=(36,(60,64,70)),F=(41,(60,65,69)),D=(38,(62,65,69)),f=(41,(57,60,65)),g=(43,(58,62,65)),k=(36,(58,64,67)))
A='CCGGGGCCCcFFDCGC';Z='ffkkkkffffggkkff'
MA=[[(0,79,1),(1,76,1),(2,79,1)],[(0,84,2),(2,83,.5),(2.5,81,.5)],[(0,79,1),(1,77,1),(2,74,1)],[(0,71,2.7)],[(0,77,1),(1,74,1),(2,77,1)],[(0,83,2),(2,81,.5),(2.5,79,.5)],[(0,77,.5),(.5,79,.5),(1,77,.5),(1.5,76,.5),(2,74,1)],[(0,72,2.7)],
    [(0,79,1),(1,76,1),(2,79,1)],[(0,82,2),(2,84,1)],[(0,81,1),(1,77,1),(2,81,1)],[(0,84,2.7)],[(0,86,1),(1,81,1),(2,77,1)],[(0,79,1),(1,76,1),(2,72,1)],[(0,74,.5),(.5,76,.5),(1,77,.5),(1.5,79,.5),(2,71,1)],[(0,72,2.5)]]
MZ=[[(0,77,2.8)],[(0,81,1.8),(2,77,1)],[(0,76,2.8)],[(0,79,1.8),(2,76,1)],[(0,74,1),(1,76,1),(2,77,1)],[(0,79,1.8),(2,82,1)],[(0,81,2.8)],[(0,77,1),(1,79,1),(2,81,1)],[(0,84,2.8)],[(0,81,1.8),(2,77,1)],[(0,82,2.8)],[(0,86,1.8),(2,82,1)],[(0,79,1),(1,81,1),(2,82,1)],[(0,84,1),(1,82,1),(2,76,1)],[(0,77,2.8)],[(0,77,1)]]
bars=int((T-1.6)/(3*B))
for b in range(bars):
    t=b*3*B;sec=(b//16)%3;i=b%16;c,m=(Z,MZ) if sec==2 else(A,MA);last=b==bars-1
    if last:
        for k in(36,48):add(tuba(k,1.1,.16),t)
        for k in(60,64,67,72,76,84):add(pipe(k,1.5,.055),t,(k-72)/30)
        add(drum(.5),t);add(bell(96,.10),t);break
    r,h=CH[c[i]];add(tuba(r+(0 if i%2==0 else 7)-(12 if r+(0 if i%2==0 else 7)>47 else 0),B*.8,.21),t,-.1);add(drum(.42),t)
    for k in(1,2):
        for n in h:add(pipe(n,B*.32,.050),t+k*B,-.35)
        add(tick(.12),t+k*B,.3)
    if b<2:continue
    for q,n,d in m[i]:
        add(pipe(n,d*B*.90,.115),t+q*B,.12);add(pipe(n-(12 if sec!=1 else -12),d*B*.90,.045),t+q*B,.4)
        if sec==1 or sec==2 and q==0:add(bell(n+12,.05),t+q*B,.55)
n=int(R*1.1);ir=rng.normal(0,1,(2,n))*np.exp(-np.arange(n)/R*5.5);ir/=np.sqrt((ir**2).sum(1))[:,None];Q=1<<int(np.ceil(np.log2(N+n)))
S=np.stack([y+.16*np.fft.irfft(np.fft.rfft(y,Q)*np.fft.rfft(band(h,300,5000),Q),Q)[:N] for y,h in zip(S,ir)])[:,:int(R*T)]
t=np.arange(S.shape[1])/R;S*=np.clip((T-t)/1.2,0,1);S=np.tanh(S/np.abs(S).max()*1.25)*.78
with wave.open(sys.argv[2],'wb') as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(R);w.writeframes((S.T*32767).astype('<i2').tobytes())
print('music %.1f s, %d bars, peak %.2f, level %.1f dBFS'%(T,bars,np.abs(S).max(),20*np.log10(np.sqrt((S**2).mean()))))
