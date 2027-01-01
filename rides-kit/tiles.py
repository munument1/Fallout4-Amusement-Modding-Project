"""Repeating materials for the large parts of the rides, made from the GPT pictures in model/tex: 2048 pixels over SPAN game units.
Every tile mixes two shifted copies of its picture along soft patches, so that the repeat does not show.  python rides-kit/tiles.py [preview]"""
import sys,math
sys.dont_write_bytecode=True
from pathlib import Path
import numpy as np
from PIL import Image,ImageFilter
D=Path(__file__).resolve().parent;N=2048
SPAN=dict(wood=300.,woodred=300.,woodcream=300.,red=300.,cream=300.,mustard=300.,vault=300.,black=240.,rust=240.,cloth=340.,gold=240.,concrete=400.,leather=200.,canvas=340.)
ROUGH=dict(wood=.85,woodred=.68,woodcream=.66,red=.56,cream=.58,mustard=.54,vault=.50,black=.85,rust=.78,cloth=.95,gold=.40,concrete=.92,leather=.55,canvas=.95)
def field(seed,size,sharp=2.,n=N):
    """smooth noise that repeats; size: width of its patches in pixels; 0..1"""
    r=np.random.default_rng(seed);f=np.fft.rfft2(r.standard_normal((n,n)));y=np.fft.fftfreq(n)[:,None]*n;x=np.fft.rfftfreq(n)[None]*n;k=np.hypot(x,y);c=n/size;v=np.fft.irfft2(f/(1+(k/c)**sharp)*(k>0),(n,n));o=np.argsort(np.argsort(v.ravel()[::61]));return np.clip((v-v.mean())/(v.std()*5)+.5,0,1)
def step(v,a,b):t=np.clip((v-a)/(b-a),0,1);return (t*t*(3-2*t))[...,None]
def seamless(p,e=110):
    """hide the seam: near the border the picture gives way to a copy shifted by half"""
    a=np.asarray(p,float);n=a.shape[0];h=np.roll(a,(n//2,n//2),(0,1));d=np.minimum(np.arange(n),np.arange(n)[::-1]);w=np.clip(d/e,0,1);w=np.minimum(w[:,None],w[None])+.18*(field(5,60,2.,n)-.5)*(np.minimum(d[:,None],d[None])<e);w=np.clip(w*1.5-.25,0,1)[...,None];return a*w+h*(1-w)
def pic(k,seed=1,flip=True):
    q=seamless(Image.open(D/f'model/tex/{k}.png').convert('RGB'));a=np.tile(q,(2,2,1));b=np.tile(q[:,::-1] if flip else q,(2,2,1));b=np.roll(b,(337,611),(0,1));w=step(field(seed,420),.47,.53);return a*w+b*(1-w)
def spots(seed,size,share):
    """crooked patches that cover the given share, gathered in a few places -> (patch, its stained surroundings)"""
    v=field(seed,size,2.1)-.5+1.1*(field(seed+50,560,2.6)-.5);t=np.quantile(v[::7,::7],1-share);return step(v,t,t+.018),step(v,t-.09,t+.01)
def lum(c):return c@np.array([.3,.59,.11])
def grade(c,mean,gain=1.):
    """keep the detail, move the average colour"""
    m=c.mean((0,1));return np.clip((c-m)*gain+np.array(mean,float),0,255)
def painted(base,colour,seed,left):
    """paint on old boards: the grain shows through, and it has flaked off in long patches"""
    g=lum(base)/lum(base).mean();s=np.repeat(np.repeat(field(seed,150,2.2)[:, ::4],1,0),1,1);f=field(seed+1,46,1.7);long_=np.fft.irfft2(np.fft.rfft2(f)/(1+(np.abs(np.fft.rfftfreq(N)*N)[None]/14.)**2),(N,N));long_=(long_-long_.mean())/long_.std()
    w=.62*long_+.6*(field(seed+2,330)-.5)*5+.25*(g-1)*4;t=np.quantile(w,left);m=step(w,t-.03,t+.05);c=np.array(colour,float)*(.80+.20*g[...,None])*(.93+.14*field(seed+3,260)[...,None]);edge=np.clip(1-abs(w-t)/.10,0,1)[...,None];return (base*(1-m)+c*m)*(1-.30*edge*(1-m)),g+.22*m[...,0]
def make(k):
    if k in('woodred','woodcream'):return painted(pic('wood',3)*[.88,.90,.95],(122,50,45) if k=='woodred' else (188,170,136),21 if k=='woodred' else 41,.26 if k=='woodred' else .22)
    if k=='wood':c=pic('wood',3)*.94;return c,lum(c)/lum(c).mean()
    if k=='gold':r=pic('rust',9);g=lum(r)/lum(r).mean();b=np.array([124,94,52])*(.72+.28*g[...,None]);m,h=spots(12,120,.07);return b*(1-.35*h)*(1-m)+r*[.62,.62,.62]*m,g
    if k in('cloth','canvas'):w=np.arange(N);weave=1+.045*np.sin(w*math.tau*512/N)[None]*np.ones((N,1))+.045*np.sin(w*math.tau*512/N)[:,None];c=np.array([118,46,42] if k=='cloth' else [186,166,130])*(.88+.24*field(14,420)[...,None])*weave[...,None];d=pic('leather',15);d=lum(d)/lum(d).mean();c=c*(.86+.14*d[...,None]);m,h=spots(17,150,.05);return (c*(1-.18*h)*(1-.55*m)+np.array([138,104,84] if k=='cloth' else [112,92,66])*weave[...,None]*m*.55),weave+.2*d
    if k=='leather':c=np.clip(255*(pic('leather',6)/255)**.72,0,255);return c,lum(c)/lum(c).mean()
    if k=='red':a=pic('red',8);r=pic('rust',9);m=step(field(31,95,1.9),.66,.69);c=a*(1-m)+r*m;return c,lum(a)/lum(a).mean()*.6-.35*m[...,0]+.4
    if k=='cream':a=pic('cream',10,False);r=pic('rust',9);m,h=spots(33,110,.05);c=grade(a,(182,163,128))*(1-np.array([.10,.20,.34])*h)*(1-m)+r*m;return c*(.92+.16*field(34,600)[...,None]),1-.5*m[...,0]+.25*lum(a)/255
    if k=='mustard':a=pic('cream',21,False);r=pic('rust',9);m,h=spots(41,140,.13);c=grade(a,(184,132,44),.8);c=c*(1-np.array([.14,.26,.30])*h)*(1-m)+r*m;return c*(.90+.20*field(44,600)[...,None]),1-.55*m[...,0]+.25*lum(a)/255
    if k=='vault':a=pic('cream',27,False);r=pic('rust',9);m,h=spots(63,120,.03);c=grade(a,(38,72,116),.55);c=c*(1-np.array([.05,.14,.24])*h)*(1-m)+r*m;return c*(.92+.16*field(64,600)[...,None]),1-.5*m[...,0]+.25*lum(a)/255          # Vault-Tec blue: kept better than the park's own paint
    if k=='black':c=pic('rust',9)*.20;return c,lum(c)/lum(c).mean()*.6
    if k=='rust':c=pic('rust',9)*.92;return c,lum(c)/lum(c).mean()*.7
    c=pic(k,4);return c,lum(c)/lum(c).mean()
def maps(k):
    c,h=make(k);h=h-h.mean();x=(np.roll(h,-1,1)-np.roll(h,1,1));y=(np.roll(h,-1,0)-np.roll(h,1,0));s=dict(wood=2.6,woodred=2.6,woodcream=2.4,rust=2.4,red=2.0,concrete=2.6,leather=1.6,cloth=1.2).get(k,1.8);n=np.dstack([-x*s,-y*s,np.ones_like(x)]);n/=np.linalg.norm(n,axis=2)[...,None]
    g=np.clip((1-ROUGH[k])*1.25+.10*np.clip(h,-1,1),.02,1);sp=np.clip((.14+.5*(1-ROUGH[k]))*(1+.7*np.clip(h,-1,1)),0,1);im=lambda a:Image.fromarray(np.uint8(np.clip(a,0,255)));return im(c),im(n*127.5+127.5),im(np.dstack([sp*255,g*255,0*g]))
if __name__=='__main__':
    if 'preview' in sys.argv:
        o=Image.new('RGB',(2400,800))
        for i,k in enumerate(SPAN):o.paste(maps(k)[0].resize((400,400),3),(i%6*400,i//6*400))
        o.save(sys.argv[-1])
    else:
        import export as E
        w=E.OUT/'png';w.mkdir(parents=True,exist_ok=True);(E.OUT/'Textures'/E.NAME).mkdir(parents=True,exist_ok=True)
        only=[k for k in SPAN if k in sys.argv[1:]] or SPAN
        for k in only:
            for c,m in zip('dns',maps(k)):m.save(w/f'tile_{k}_{c}.png')
            E.bgsm('tile_'+k)
        E.dds();print('tiles',len(SPAN))
