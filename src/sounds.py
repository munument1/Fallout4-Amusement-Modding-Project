"""Sounds of the rides.  Nearly everything is the game's own (Nuka-World's rides, the elevators, creaking metal), named here by number.  Three things
the game does not have are made here from nothing: the chain dog that clacks on the lift hill, the roar of wheels at speed, and a small waltz for the carousel."""
import math,struct,wave,zlib,numpy as np
from pathlib import Path
R=44100;OUT=Path(__file__).resolve().parents[1]/'build/sound'
N=0x01000000          # Nuka-World is the second master
GAME=dict(motor=0xeefc0,boost=N+0x56dbf,brake=N+0x510a8,power=N+0x3c107,creak=N+0x50350,creak_small=N+0x50351,creak_ride=N+0x5100a,ride_a=N+0x504fe,ride_low=N+0x52036,
 wheel_start=N+0x53d10,wheel=N+0x53d13,wheel_stop=N+0x53d14,rush=N+0x56df5,tram=N+0x3c108,arrive=N+0x511b0,door_open=N+0x510a8,door_close=N+0x510a7,panel=N+0x4d7fb)
OWN=dict(chain=(0xab0,'P1NRC_ChainLift',0x01052041,100),waltz=(0xab1,'P1NRC_Waltz',0x01056d3b,900),roar=(0xab2,'P1NRC_WheelRoar',0x0105164b,250),roll=(0xab3,'P1NRC_CartRoll',0x0105164b,0))          # our record, its name, the game's record it takes its range from, how much quieter in hundredths of a decibel
def loop(n):return np.zeros(int(n*R))
def put(a,at,s,g=1.):
    i=(int(at*R)+np.arange(len(s)))%len(a);np.add.at(a,i,s*g)          # what rings past the end comes back at the beginning, so that the loop has no seam
def low(a,f):q=np.fft.rfft(a);w=np.fft.rfftfreq(len(a),1/R);return np.fft.irfft(q/np.sqrt(1+(w/f)**4),len(a))
def high(a,f):return a-low(a,f)
def chain():
    """a steel dog dropping over the ratchet, 5.5 times a second, a little uneven, and the chain rattling under it"""
    r=np.random.default_rng(7);n=22;T=4.;a=loop(T);t=np.arange(int(.32*R))/R
    for i in range(n):
        at=(i+r.uniform(-.05,.05))*T/n;f=r.uniform(.97,1.03);s=sum(g*np.sin(2*math.pi*w*f*t+r.uniform(0,6))*np.exp(-t*d) for w,g,d in((212,.9,26),(433,.6,30),(871,.5,38),(1490,.42,52),(2330,.30,70),(3710,.2,95),(5230,.12,120)))
        s+=r.normal(0,1,len(t))*np.exp(-t*210)*.9;put(a,at,s,r.uniform(.75,1.));put(a,at+.045+r.uniform(-.006,.006),s,.28)          # the dog bounces once
        for _ in range(3):b=r.normal(0,1,int(.03*R))*np.exp(-np.arange(int(.03*R))/R*160);put(a,at+r.uniform(0,T/n),b,.10)
    hum=low(r.normal(0,1,len(a)),180);return a/abs(a).max()*.8+hum/abs(hum).max()*.12
def waltz():
    """sixteen bars in three-four time for a worn band organ: bass on one, chords on two and three"""
    beat=.36;bars=[('C',(76,79,84)),('C',(83,84,79)),('G',(77,81,83)),('G',(81,77,None)),('G',(74,77,83)),('G',(81,83,77)),('C',(79,76,None)),('C',(72,76,79)),
     ('C',(84,83,84)),('A',(88,85,81)),('d',(86,84,81)),('d',(77,81,None)),('G',(83,81,79)),('G',(77,74,71)),('C',(72,76,79)),('C',(84,None,None))]
    chord=dict(C=(48,(60,64,67)),G=(43,(59,62,65)),A=(45,(61,64,67)),d=(50,(62,65,69)));T=len(bars)*3*beat;a=loop(T);r=np.random.default_rng(3)
    def note(m,at,ln,g,parts,wob=5.2):
        t=np.arange(int((ln+.06)*R))/R;f=440*2**((m-69+r.uniform(-.09,.09))/12);ph=2*math.pi*f*t+.045*f/wob/6*np.sin(2*math.pi*wob*t+m);s=sum(h*np.sin(k*ph) for k,h in parts);e=np.minimum(1,t/.018)*np.clip((ln+.06-t)/.06,0,1);put(a,at,(s+r.normal(0,1,len(t))*.03)*e,g)
    pipe=((1,1.),(2,.45),(3,.22),(4,.12),(6,.05));flute=((1,1.),(3,.14));tuba=((1,1.),(2,.6),(3,.4),(4,.2))
    for b,(c,mel) in enumerate(bars):
        x=b*3*beat;bass,ch=chord[c];note(bass if b%2==0 or c!='C' else bass-5,x,beat*.85,.55,tuba)
        for k in(1,2):[note(m,x+k*beat,beat*.5,.17,flute) for m in ch]
        for k,m in enumerate(mel):
            if m is None:continue
            ln=1
            while k+ln<3 and mel[k+ln] is None:ln+=1
            note(m,x+k*beat+r.uniform(0,.012),beat*ln*.92,.42,pipe);note(m+12,x+k*beat,beat*ln*.8,.10,flute)
    a=high(low(a,4200),190);return a/abs(a).max()*.75
def roar():
    """steel wheels at speed: a deep rush with the hum of the tube rail in it, and a double knock at every rail joint"""
    r=np.random.default_rng(11);T=6.;n=int(T*R);w=np.fft.rfftfreq(n,1/R);q=np.fft.rfft(r.normal(0,1,n));s=lambda f,b:np.exp(-(np.log(np.maximum(w,1)/f)/b)**2)
    a=np.fft.irfft(q*(s(95,.6)+.42*s(240,.35)+.30*s(520,.22)+.16*s(1100,.5)+.05*s(2800,.5)),n);a/=a.std();t=np.arange(int(.16*R))/R;a*=1+.18*np.sin(2*math.pi*np.arange(n)/R*7/T*2)
    for i in range(18):
        for d,g in((0,1.),(.085,.7)):put(a,(i+r.uniform(-.03,.03))*T/18+d,(np.sin(2*math.pi*78*t)+.5*np.sin(2*math.pi*171*t))*np.exp(-t*34),g*2.6)
    return np.tanh(a/5.5)*.9
MADE=dict(chain=chain,waltz=waltz,roar=roar)
def write():
    OUT.mkdir(parents=True,exist_ok=True)
    for k,f in MADE.items():
        a=f()
        with wave.open(str(OUT/f'{k}_lp.wav'),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(R);w.writeframes((np.clip(a,-1,1)*32767).astype('<i2').tobytes())
    return sorted(OUT.glob('*.wav'))
def fields(esm,fid):
    """[(name, bytes)] of a sound record of the game"""
    b=esm;p=24+struct.unpack_from('<I',b,4)[0]
    while p<len(b):
        n,lab=struct.unpack_from('<I4s',b,p+4)
        if lab==b'SNDR':
            q=p+24
            while q<p+n:
                m,fl,f=struct.unpack_from('<III',b,q+4)
                if f==fid:
                    d=b[q+24:q+24+m];d=zlib.decompress(d[4:]) if fl&0x40000 else d;L=[];k=0
                    while k<len(d):s,w=struct.unpack_from('<4sH',d,k);L.append((s.decode(),d[k+6:k+6+w]));k+=6+w
                    return L
                q+=24+m
        p+=n
def records(rec,ME,data):
    esm=(data/'DLCNukaWorld.esm').read_bytes();out=[]
    for k,(i,name,like,down) in OWN.items():
        L=[];done=False
        for s,v in fields(esm,like):
            if s=='EDID':v=name.encode()+b'\0'
            if s=='BNAM':v=v[:4]+struct.pack('<H',down)
            if s=='ANAM' and k in MADE:
                if done:continue
                done=True;v=f'Data\\Sound\\FX\\P1NCoaster\\{k}_lp.wav'.encode()+b'\0'
            L.append((s,v))
        assert done or k not in MADE;out.append(rec('SNDR',ME+i,L))
    return out
def at(k,ME):return ME+OWN[k][0] if k in OWN else GAME[k]
if __name__=='__main__':print(write())
