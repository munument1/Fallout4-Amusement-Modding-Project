"""A fast fairground remix, made from nothing but numbers: a steam organ plays Offenbach's Galop (1858) and Daisy Bell (Harry Dacre, 1892), both long out of copyright,
over a breakbeat with a rolling bass.  172 beats a minute.  python film/music.py <seconds> <out.wav> [plan.json]
plan: [[second, "part"], ...]; parts: intro build drop organ daisy night rise end.  Every change falls on a bar."""
import sys,json,wave,numpy as np
SR=48000;BPM=172.;B=60/BPM;BAR=4*B;rng=np.random.default_rng(7)
N={n:i for i,n in enumerate('C C# D D# E F F# G G# A A# B'.split())}
hz=lambda m:440*2**((m-69)/12)
def note(s):return N[s[:-1]]+12*(int(s[-1])+1)
# in eighths: (length, note)
GALOP=[(4,'C5'),(1,'D5'),(1,'F5'),(1,'E5'),(1,'D5'),(2,'G5'),(2,'G5'),(1,'G5'),(1,'A5'),(1,'E5'),(1,'F5'),(2,'D5'),(2,'D5'),(1,'D5'),(1,'F5'),(1,'E5'),(1,'D5'),(1,'C5'),(1,'C6'),(1,'B5'),(1,'A5'),(1,'G5'),(1,'F5'),(1,'E5'),(1,'D5'),
 (4,'C5'),(1,'D5'),(1,'F5'),(1,'E5'),(1,'D5'),(2,'G5'),(2,'G5'),(1,'G5'),(1,'A5'),(1,'E5'),(1,'F5'),(2,'D5'),(2,'D5'),(1,'D5'),(1,'F5'),(1,'E5'),(1,'D5'),(2,'C5'),(2,'G5'),(2,'D5'),(2,'E5')]
GCH=[c for c in 'C C G7 C C C G7 G7'.split() for _ in(0,1)];GCH[7]=GCH[14]='G7';GCH[14]='C'        # a chord each half bar
# in quarters of the waltz, laid over the fast beat as triplets of a half bar
DAISY=[(int(q[0]),q[1:]) for q in '3G5 3E5 3C5 3G4 1A4 1B4 1C5 2A4 1C5 6G4 3D5 3G5 3E5 3C5 1A4 1B4 1C5 2D5 1E5 5D5 1E5 1F5 1E5 1D5 2G5 1E5 1D5 4C5 1D5 2E5 1C5 2A4 1C5 1A4 4G4 1G4 2C5 1E5 2D5 1G4 2C5 1E5 1D5 1E5 1F5 1G5 1E5 1C5 2D5 1G4 6C5'.split()]
DCH='C C C C F F C C G7 G7 C C G7 G7 G7 G7 G7 C C C C F C C C G7 C G7 C G7 C C'.split()        # a chord each bar of the waltz
CH=dict(C=(0,4,7),F=(5,9,12),G7=(7,11,14,17),Am=(9,12,16))
class Track:
    def __init__(s,n):s.a=np.zeros((n,2))
    def add(s,t,x,g=1.,pan=0.):
        i=int(t*SR)
        if i<0 or i>=len(s.a):return
        x=x[:len(s.a)-i];L,R=np.cos((pan+1)*np.pi/4),np.sin((pan+1)*np.pi/4);s.a[i:i+len(x)]+=(x[:,None]*[L,R] if x.ndim==1 else x)*g*1.2
env=lambda n,a,r:np.minimum(1,np.minimum(np.arange(n)/max(1,a*SR),(n-np.arange(n))/max(1,r*SR)))
def filt(x,lo=None,hi=None,o=2):
    X=np.fft.rfft(x,axis=0);f=np.fft.rfftfreq(len(x),1/SR);g=np.ones_like(f)
    if hi:g/=np.sqrt(1+(f/hi)**(2*o))
    if lo:g*=(f/lo)**o/np.sqrt(1+(f/lo)**(2*o))
    return np.fft.irfft(X*(g[:,None] if x.ndim>1 else g),len(x),axis=0)
def organ(m,d,bright=1.):
    """a steam organ pipe: breath at the front, a slow shake, few odd overtones"""
    n=int((d+.05)*SR);t=np.arange(n)/SR;f=hz(m);v=1+.0045*np.sin(2*np.pi*6.4*t+rng.uniform(0,6))*np.clip(t/.12,0,1);p=2*np.pi*np.cumsum(f*v)/SR
    x=np.sin(p)+.42*bright*np.sin(2*p+.3)+.26*bright*np.sin(3*p)+.13*bright*np.sin(5*p)+.3*np.sin(p*1.004)+.05*bright*np.sin(8*p)
    c=filt(rng.normal(0,1,n),f*1.5,f*5)*np.exp(-t/.018)*.9;return (x*.4+c*.16)*env(n,.006,.05)
def bell(m,d=1.2):
    n=int(d*SR);t=np.arange(n)/SR;f=hz(m);return sum(a*np.sin(2*np.pi*f*r*t)*np.exp(-t/q) for r,a,q in((1,.6,.5),(2.76,.28,.22),(5.4,.16,.1),(2,.2,.3)))*env(n,.001,.05)
def saws(ms,d,cut):
    n=int(d*SR);t=np.arange(n)/SR;o=np.zeros((n,2))
    for m in ms:
        for k in range(5):
            f=hz(m)*(1+(k-2)*.0045);o[:,k%2]+=(((t*f+rng.random())%1)*2-1)*.2
    return filt(o,140,cut)*env(n,.004,.03)[:,None]
def bass(m,d,wob):
    n=int(d*SR);t=np.arange(n)/SR;f=hz(m);p=t*f;x=((p%1)*2-1)*.5+(((p*1.007)%1)*2-1)*.5;lowp=filt(x,None,220);mid=filt(x,200,1500,1);w=.5+.5*np.sin(2*np.pi*wob*t-1.4) if wob else np.exp(-t/.12);return np.tanh((lowp*1.1+mid*w*1.1+np.sin(2*np.pi*f*t)*.8)*1.5)*.6*env(n,.004,.02)
def kick():
    t=np.arange(int(.26*SR))/SR;return np.tanh(np.sin(2*np.pi*(48*t+26*(1-np.exp(-t/.022))/1.*.12*8))*np.exp(-t/.1)*1.9)+filt(rng.normal(0,1,len(t)),2500,9000)*np.exp(-t/.003)*.25
def snare():
    t=np.arange(int(.22*SR))/SR;return np.tanh((np.sin(2*np.pi*(196*t+6*(1-np.exp(-t/.02))))*np.exp(-t/.06)*.8+filt(rng.normal(0,1,len(t)),1400,11000,1)*np.exp(-t/.07)*.95)*1.4)*.8
def hat(d):t=np.arange(int(d*3*SR))/SR;return filt(rng.normal(0,1,len(t)),7500,None)*np.exp(-t/d)*.45
def clap():t=np.arange(int(.2*SR))/SR;return filt(rng.normal(0,1,len(t)),900,6000)*(np.exp(-t/.05)+sum(np.exp(-np.abs(t-q)/.003) for q in(.0,.011,.022)))*.45
def crash():t=np.arange(int(1.9*SR))/SR;return filt(rng.normal(0,1,len(t)),4200,None)*np.exp(-t/.55)*.5
def riser(d):
    n=int(d*SR);t=np.arange(n)/SR;u=t/d;x=filt(rng.normal(0,1,n),900,7000)*u**2*.5;f=220*2**(u*2.6);return x+np.sin(2*np.pi*np.cumsum(f)/SR)*u**2*.16*(1+np.sign(np.sin(2*np.pi*np.cumsum(4+18*u**2)/SR)))*.5
def boom():t=np.arange(int(1.6*SR))/SR;return np.tanh(np.sin(2*np.pi*(34*t+30*(1-np.exp(-t/.09))*.1*3))*np.exp(-t/.5)*2)*.8
K,S,H,O,CL,CR=kick(),snare(),hat(.022),hat(.09),clap(),crash()
def drums(T,t,bar,full,fill):
    """an amen-like break in sixteenths"""
    s=B/4;k=[0,2.*1,10] if bar%2==0 else [0,2,10,11.];sn=[4,7,9,12,15] if bar%4!=3 else [4,7,9,12,14];g=[1,.28,.3,1,.34]
    for q in k:T['kick'].add(t+q*s,K,.95);HITS.append(t+q*s)
    for q,v in zip(sn,g):T['drum'].add(t+q*s,S,.75*v,.05)
    for q in range(16):T['drum'].add(t+q*s+(.012 if q%2 else 0),O if q%8==6 and full else H,(.5 if q%2==0 else .3)*(1 if full else .7),.3 if q%4<2 else -.3)
    if full and bar%2:T['drum'].add(t+12*s,CL,.5)
    if fill:
        for q in range(8,16):T['drum'].add(t+q*s,S,.2+.07*(q-8),(-1)**q*.4)
        for q in(14.5,15.5):T['drum'].add(t+q*s,S,.6)
def tune(T,name,t0,line,unit,bars,voice,g,up=0,swing=0.,cut=None,echo=0.):
    t=0.;end=bars*BAR-1e-6;i=0
    while t<end:
        d,n=line[i%len(line)];d*=unit
        if n:
            m=note(n)+up
            for v,dt in((g,0.),(g*echo,B*.75)):
                if v:
                    if voice=='organ':T[name].add(t0+t+dt,organ(m,min(d*.88,1.4)),v,-.12);T[name].add(t0+t+dt,organ(m+12,min(d*.8,1.),.6),v*.42,.3)
                    else:T[name].add(t0+t+dt,bell(m+12),v,.15 if dt else -.1)
        t+=d;i+=1
HITS=[]
def make(sec,plan):
    n=int((sec+3)*SR);T={k:Track(n) for k in('kick','drum','bass','pad','organ','bell','fx')};bars=int(np.ceil((sec+1)/BAR));marks=sorted((max(0,round(t/BAR)),p) for t,p in plan);part=[None]*bars
    for i,(b,p) in enumerate(marks):
        for k in range(b,min(bars,marks[i+1][0] if i+1<len(marks) else bars)):part[k]=(p,k-b,(marks[i+1][0] if i+1<len(marks) else bars)-b)
    for b in range(bars):
        p,i,L=part[b];t=b*BAR;last=i==L-1;two=[DCH[i%32]]*2 if p=='night' else [DCH[(2*i+q)%32] for q in(0,1)] if p=='daisy' else [GCH[(2*i+q)%16] for q in(0,1)];c=CH[two[0]];r=36+c[0]%12;c2=CH[two[1]];r2=36+c2[0]%12
        if i==0:
            if p in('drop','organ','end'):T['fx'].add(t,CR,.6);T['fx'].add(t,boom(),.7)
            if p=='intro':tune(T,'organ',t,GALOP,B/2,L,'organ',.34,echo=.35)
            if p=='drop':tune(T,'organ',t,GALOP,B/2,L,'organ',.46,echo=.18)
            if p=='organ':tune(T,'organ',t,GALOP,B/2,L,'organ',.42,echo=.3)
            if p=='daisy':tune(T,'organ',t,DAISY,BAR/6,L,'organ',.36,echo=.3);tune(T,'bell',t,DAISY,BAR/6,L,'bell',.2)
            if p=='night':tune(T,'bell',t,DAISY,BAR/3,L,'bell',.42,echo=.45)
            if p=='build':tune(T,'bell',t,GALOP,B/2,L,'bell',.24,echo=.4)
            if p=='rise':tune(T,'organ',t,GALOP[1:5],B/4,L,'organ',.26,echo=.2)
        if p in('drop','organ','daisy','end'):
            drums(T,t,i,p!='daisy',last or i%8==7)
            for q,o,d in((0,0,1.5),(1.5,0,.5),(2,12,.5),(2.5,0,.75),(3.25,7 if i%2 else 12,.75)):T['bass'].add(t+q*B,bass((r if q<2 else r2)+o-(12 if (r if q<2 else r2)+o>47 else 0),d*B*.95,{0:0,1:172/60*2,2:0,3:172/60*3}[i%4]),.5)
            for q in((.5,1.5,2.5,3.5) if p!='daisy' else (1,2,3)):T['pad'].add(t+q*B,saws([60+v for v in (c if q<2 else c2)],B*.3,4200 if p!='daisy' else 2400),.34)
        elif p in('intro','build','rise'):
            for q in range(4):T['kick'].add(t+q*B,K,.7 if p!='intro' else .45);HITS.append(t+q*B)
            for q in range(8 if p!='intro' else 0):T['drum'].add(t+q*B/2,H if q%2==0 else O,.4)
            T['pad'].add(t,saws([48+v for v in c],BAR*.98,500+1900*(i+1)/L),.3)
            if p!='intro':T['bass'].add(t,bass(r,BAR*.9,172/60*(1 if i<L/2 else 2)),.32)
            if p in('build','rise') and last:
                for q in range(16):T['drum'].add(t+q*B/4,S,.12+.035*q)
        elif p=='night':
            T['pad'].add(t,saws([48+v for v in c],BAR*1.02,1000),.26);T['bass'].add(t,bass(r,BAR*.95,0),.25)
            for q in(0,2.5):T['kick'].add(t+q*B,K,.6);HITS.append(t+q*B)
            T['drum'].add(t+2*B,CL,.45)
            for q in range(8):T['drum'].add(t+q*B/2,H,.28)
        if last and b+1<bars and part[b+1][0] in('drop','organ','end'):
            z=min(2,L);T['fx'].add(t+BAR-z*BAR,riser(z*BAR),.55)
    t=np.arange(n)/SR;duck=np.ones(n);k=int(.17*SR);dip=1-.62*np.exp(-np.arange(k)/SR/.06)
    for h in HITS:i=int(h*SR);duck[i:i+k]=np.minimum(duck[i:i+k],dip[:max(0,min(k,n-i))])
    def room(x,d,g):
        m=int(d*SR);w=rng.normal(0,1,(m,2))*np.exp(-np.arange(m)/SR/(d/5))[:,None];w=filt(w,250,6500);q=n+m;y=np.fft.irfft(np.fft.rfft(x,q,axis=0)*np.fft.rfft(w,q,axis=0),q,axis=0)[:n];return x+y*g/np.sqrt((w**2).sum()/2)
    a={k:v.a for k,v in T.items()};mix=a['kick']*.95+room(a['drum'],.5,.12)+a['bass']*duck[:,None]*.95+room(a['pad'],1.2,.2)*duck[:,None]*.8+room(a['organ'],1.3,.26)*(.35+.65*duck[:,None])*1.05+room(a['bell'],1.8,.4)*1.1+room(a['fx'],1.5,.2)
    mix=filt(mix,28,None);m=int(sec*SR);mix=mix[:m];mix/=np.percentile(np.abs(mix),99.7);mix=np.tanh(mix*.95)*.92;f=int(1.6*SR);mix[-f:]*=np.linspace(1,0,f)[:,None]**1.4;return mix
if __name__=='__main__':
    sec=float(sys.argv[1]);plan=json.load(open(sys.argv[3])) if len(sys.argv)>3 else [[0,'intro'],[8*BAR/2,'build'],[8*BAR,'drop'],[24*BAR,'daisy'],[36*BAR,'night'],[44*BAR,'rise'],[48*BAR,'organ']]
    x=make(sec,plan)
    with wave.open(sys.argv[2],'wb') as g:g.setnchannels(2);g.setsampwidth(2);g.setframerate(SR);g.writeframes((x*32767).astype('<i2').tobytes())
    print('music %.1f s, rms %.3f'%(sec,np.sqrt((x**2).mean())))
