"""Nine finished coasters, three per settlement size, each after a real ride.  python src/prefabs.py  draws them all and writes prefabs.json
A layout is a hand-written opening with the ride's own feature, a varied middle, and the way home from plan.py.
Many are tried; one is kept only if it closes, crosses itself nowhere, stays in its box and above the station, and never runs out of speed."""
import sys,math,json,random,time
from pathlib import Path
import numpy as np
import plan as N
from pieces import P,L,frame,end
HERE=Path(__file__).resolve().parent
lift=lambda k:['liftstart']+['lift']*k+['liftend']
down=lambda k:['dropstart']+['drop']*k+['dropend']
up=lambda k:['climbstart']+['climb']*k+['climbend']
dive=lambda k:['divestart']+['dive']*k+['diveend']
R=lambda n:['right']*n;G=lambda n:['left']*n
def side(r,n):return R(n) if r else G(n)
def wizard(r):    # family coaster: one modest hill, then helixes in both directions
    a=r.random()<.5;return ['station']+r.choice([[],['half'],['straight']])+side(a,r.choice([2,4]))+lift(r.choice([1,2]))+side(a,r.choice([2,3,4]))+down(0)+side(a if r.random()<.6 else not a,r.choice([2,3,4,5]))+r.choice([[],['down64'],['down128']])
def eight(r):     # side-friction figure eight: slow, two full bends the opposite way, small dips
    dip=lambda:r.choice([['down64'],['down128'],['down32'],['straight']]);a=r.random()<.5
    return ['station']+side(a,2)+lift(r.choice([1,2]))+side(a,r.choice([2,3,4]))+dip()+dip()+side(not a,r.choice([5,6]))+dip()+dip()+r.choice([[],dip()])
def switchback(r):  # gravity railway: long parallel waves
    a=r.random()<.5;out=['station']+lift(0)+r.choice([[],['half'],['straight']])+side(a,4);z=262
    for _ in range(r.choice([4,5,6])):
        k=r.choice(['down128','down64','up64','up32','down32']);d=int(k.strip('downup'))*(1 if k[0]=='u' else -1)
        if 0<=z+d<=270:out.append(k);z+=d
    return out
def mouse(r):     # wild mouse: hairpins at the top, stepping down a little at each, then the drops
    a=r.random()<.5;out=['station']+side(a,2)+lift(3)+['down32']+side(a if r.random()<.5 else not a,2);b=r.random()<.5
    for _ in range(r.choice([2,3])):out+=r.choice([['down64'],['down32'],['down64','down32']])+side(b,4);b=not b
    return out+down(0)+side(b,r.choice([2,4]))+down(r.choice([0,1]))
def rabbit(r):    # double dip after the lift
    a=r.random()<.5;return ['station']+side(a,r.choice([2,4]))+lift(4)+side(a,r.choice([2,4]))+down(0)+down(1)+side(a if r.random()<.5 else not a,4)+up(0)+down(0)+side(a if r.random()<.5 else not a,r.choice([2,4]))+r.choice([[],up(0)+down(0)])
def wolves(r):    # single-rail racer: steep first drop, quick changes of direction close to the ground
    a=r.random()<.5;out=['station']+side(a,r.choice([2,4]))+lift(5)+side(a,r.choice([2,4]))+dive(0)
    for _ in range(r.choice([2,3])):b=r.random()<.5;out+=r.choice([side(b,2)+side(not b,2),side(b,3)+side(not b,1),['up128']+side(b,2)+['down128'],side(b,4),side(b,1)+side(not b,1)])
    return out
def dragon(r):    # dive coaster: tall lift, turn, a full stop at the edge, straight down, a loop; second hill and second vertical drop
    a=r.random()<.5;return ['station']+side(a,2)+lift(7)+side(a,r.choice([2,4]))+['hold','launchdive','dive','diveend']+['loop']+up(4)+side(a if r.random()<.5 else not a,r.choice([2,4]))+['half']+dive(0)+side(r.random()<.5,r.choice([4,5,6,7]))+r.choice([[],up(0)+down(0)])
def launch(r):    # launched coaster: no lift, three motors in a row, a tall hill, straight down, a loop, a second launch
    a=r.random()<.5;return ['station','boost','boost']+r.choice([[],['boost']])+up(4)+[r.choice(['up32','up64'])]+side(a,r.choice([2,4]))+dive(0)+['loop']+r.choice([[],['half']])+side(r.random()<.5,4)+['boost']+up(r.choice([0,1]))+down(r.choice([0,1]))+side(r.random()<.5,r.choice([2,4,5]))+r.choice([[],up(0)+down(0)])
def cyclone(r):   # compact twister: rows of hills joined by half turns
    a=r.random()<.5;t=lambda:r.choice([3,4,4,5]);out=['station']+side(a,r.choice([2,4]))+lift(5)+side(a,4)+down(4)+up(2);b=a
    for k,m in ((2,1),(1,0),(0,0)):b=not b;out+=side(b,t())+down(k)+up(m)
    return out+side(r.random()<.5,t())+r.choice([[],['straight']])
def pretzel(r):   # out and back: big drop, hills, a crossing turnaround, smaller hills home
    a=r.random()<.5;h=r.choice([3,4]);return ['station']+lift(h)+down(h-1)+r.choice([[],up(0)+down(0)])+side(a,r.choice([5,6]))+r.choice([[],up(0)])+side(not a,r.choice([1,2]))+r.choice([[],['straight']])+up(0)+down(0)+r.choice([[],up(0)+down(0)])
# key: title, ko, real ride, settlement size, box (long side, short side), builder
B=dict(
 wizard=('Little Wizard','꼬마 마법사','Wizard Race, Gyeongju World','S',(4300,3000),wizard),
 eight=('Figure Eight 1902','8자 열차 1902','Leap-the-Dips, Lakemont Park','S',(4600,3400),eight),
 switchback=('Switchback 1884','스위치백 1884','Switchback Railway, Coney Island','S',(4600,2200),switchback),
 mouse=('Mad Molerat','미친 두더지쥐','Wild Mouse family coasters','M',(6600,5600),mouse),
 rabbit=('Double Dip','더블 딥','Jack Rabbit, Kennywood','M',(6600,5200),rabbit),
 wolves=('Twin Wolves','쌍둥이 늑대','Sköll & Hati, Gyeongju World','M',(7000,5600),wolves),
 dragon=('Frost Dragon','서리 드래곤','Draken, Gyeongju World','L',(10500,7000),dragon),
 cyclone=('Commonwealth Twister','커먼웰스 트위스터','Cyclone, Coney Island','L',(8500,6500),cyclone),
 pretzel=('Long Haul','롱 홀','Magnum XL-200, Cedar Point','L',(8600,5500),pretzel),
 launch=('Radstorm Launch','방사능 폭풍 발사','Storm Runner, Hersheypark','L',(10500,7000),launch))
WAY=dict(lift=1,brake=2,station=3,hold=4,boost=5)
PACE=1.3          # everything runs this much faster than its height allows: true speeds look slow on rails of three quarters size
def drive(names):
    """The station script's speed rule: top speed, lowest speed off the lift, seconds, legs."""
    v=180.;z=0.;top=0;low=1e9;sec=0;legs=0
    for i,n in enumerate(names+['station']):
        ln,a=P[n][2],end(n)[0][2];m=1 if (abs(a)<1 and not P[n][3] and n not in('station','loop') and P[n][7]!='boost') else max(1,round(ln/171)) if (P[n][3] or P[n][4]!=P[n][5] or P[n][6] or n=='loop') else max(1,round(ln/256));w=WAY.get(P[n][7],0);old=0
        for j in range(1,m+1):
            if i==0 and j==1:continue
            if i==len(names) and j>1:break
            h=frame(n,j/m)[0][2];d=ln/m;e=v*v-2*(686.7*(h-old)+8.2*d+.000022*v*v*d);old=h
            if w==1:e=max(e,90000.)
            elif w==2:e=max(e-680*d,67600.)
            elif w==5:e=max(e,min(e+2200*d,2250000.))
            elif w==4:e=max(e-1100*d,14400.);sec+=3*(j==m);legs+=j==m
            elif w==3:e=90000. if i==0 else 32400.
            if w not in(3,4) and e<(14000 if i and names[i-1]=='hold' else 22500):return None
            u=math.sqrt(e);sec+=d/((u+v)/2);v=u;top=max(top,u);legs+=1
            if w==0:low=min(low,u)
    return dict(top=top/70*3.6*PACE,low=low/70*3.6*PACE,sec=sec/PACE,legs=legs)
def brakes(names,k):
    out=list(names);i=len(out)-1
    while i>0 and k:
        if out[i]=='straight':out[i]='brake';k-=1
        i-=1
    return out,k
def tryone(key,r):
    _,_,_,size,box,make=B[key];names=make(r)
    if key!='launch':names[1:1]=['launchhalf' if size=='S' else 'boost']      # every coaster is thrown out of its station
    laid,e=N.walk(names)
    if min(q[1][2] for q in laid)<-1 or e[2]<-1 or len(names)>85:return None
    old=N.dots(names,(0.,0.,0.,0));p=np.array(old);s=sorted(np.ptp(p[:,:2],axis=0))
    if s[1]>box[0] or s[0]>box[1] or N.hits(old,[]):return None
    c=N.close(e,(0.,0.,0.,0),old[1:-1],0,10,45)
    if not c['rails']:return None
    tail,left=brakes(c['names'],2)
    if left>1:return None
    every=names+tail;q=np.array(old+N.dots(tail,e));s=sorted(np.ptp(q[:,:2],axis=0))
    if s[1]>box[0] or s[0]>box[1] or q[:,2].min()<-20 or len(every)>118:return None
    if np.hypot(q[:,0],q[:,1]).max()>7200:return None      # rails further off are not loaded, and the station cannot find them
    if ((q[:,0]>265)&(q[:,0]<730)&(q[:,1]>50)&(q[:,1]<460)&(q[:,2]<430)).any():return None      # the stair tower and room for people on it
    d=drive(every)
    if not d or d['legs']>250:return None
    rails=laid+[(t,w) for t,(_,w) in zip(tail,c['rails'])];turns=sum(1 for t in names if P[t][3])
    d.update(names=every,rails=rails,box=[float(v) for v in s],high=float(q[:,2].max()),length=sum(P[t][2] for t in every),added=len(tail),joint=c['joint'],score=turns+.9*d['sec']-1.2*len(tail)-(s[0]*s[1])/8e6);return d
def search(key,limit):
    r=random.Random(key);t=time.time();best=None;n=k=0
    while time.time()-t<limit:
        n+=1;d=tryone(key,r)
        if d:
            k+=1
            if not best or d['score']>best['score']:best=d
    return key,best,n,k
# posts under the track: the game's own three coaster supports, hanging from the rail into the ground
POST=[398.,1042.,2370.]
def posts(rails,ground=-240.):
    pts=[];spots=[]
    for i,(n,(x,y,z,h)) in enumerate(rails):
        a=h*45. if h<8 else h;s,c=math.sin(math.radians(a)),math.cos(math.radians(a))
        for u in np.linspace(0,1,max(2,round(P[n][2]/90)+1)):
            p,F=frame(n,u);pts.append((x+p[0]*c+p[1]*s,y-p[0]*s+p[1]*c,z+p[2],i));
            if .2<u<.8:spots.append((*pts[-1],F[2,2]))
    pts=np.array(pts);out=[];gone=-1e9;run=0;last=None
    for x,y,z,i,tilt in spots:
        here=np.array([x,y,z])
        if last is not None:run+=np.linalg.norm(here-last)
        last=here
        if run-gone<620 or z-ground<90 or tilt<.55 or (40<x<380 and -40<y<552) or (300<x<700 and 90<y<420):continue      # the platform and its stair tower stand there
        low=pts[(np.hypot(pts[:,0]-x,pts[:,1]-y)<125)&(pts[:,2]<z-120)]
        if len(low):continue
        need=z-ground+120;k=next((j for j,v in enumerate(POST) if v>=need),2);out.append((k,float(x),float(y),float(z)));gone=run
    return out
def load():return json.loads((HERE/'prefabs.json').read_text('utf8'))
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    keys=sys.argv[1:] or list(B);old=load() if (HERE/'prefabs.json').exists() else {}
    with ProcessPoolExecutor(4) as x:got=list(x.map(search,keys,[20]*len(keys)))
    for k,d,n,m in got:
        if not d:print(k,'nothing in',n);continue
        d['posts']=posts(d['rails']);old[k]=d;print(f"{k:11} {B[k][3]} tried {n} good {m} | {len(d['names'])} rails (home {d['added']}) {d['length']/70:.0f} m | box {d['box'][1]:.0f} x {d['box'][0]:.0f} high {d['high']:.0f} | top {d['top']:.0f} low {d['low']:.0f} km/h {d['sec']:.0f} s legs {d['legs']} posts {len(d['posts'])}")
    (HERE/'prefabs.json').write_text(json.dumps({k:old[k] for k in B if k in old}),'utf8')
    from PIL import Image,ImageDraw
    im=Image.new('RGB',(1500,1200),'white');dr=ImageDraw.Draw(im)
    for n,k in enumerate([k for k in B if k in old]):
        d=old[k];p=np.array(N.dots(d['names'],(0.,0.,0.,0),100));lo,hi=p.min(0),p.max(0);sc=min(440/(hi[0]-lo[0]),330/(hi[1]-lo[1]));at=lambda x,y:(n%3*500+30+(x-lo[0])*sc,n//3*400+365-(y-lo[1])*sc)
        for a,b in zip(p,p[1:]):v=(a[2]-lo[2])/max(1,hi[2]-lo[2]);dr.line([at(*a[:2]),at(*b[:2])],fill=(int(255*v),60,int(255*(1-v))),width=5)
        dr.line([at(0,0),at(0,512)],fill='black',width=9);dr.text((n%3*500+10,n//3*400+6),f"{k}  {d['box'][1]:.0f}x{d['box'][0]:.0f} high {d['high']:.0f}",fill='black')
        for v in d['posts']:x,y=at(v[1],v[2]);dr.ellipse([x-3,y-3,x+3,y+3],outline='black')
    im.save(HERE.parent/'build/prefabs.png')
