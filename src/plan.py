"""One-button completion: from the open end of the player's track back to the station (or on to another one).
Every piece stands upright on headings that are multiples of 45 degrees from the station, so a route is
turns a - straight n1 - turns b - straight n2 - turns c, and n1, n2 follow from two linear equations. The height goes into the straights.
What the fixed lengths cannot reach (at most 32 along a straight, 16 up) is shared out over all added rails.
This is the reference for the game script: only +, -, *, / and one table of eight headings."""
import math
from pieces import P,L,end,frame
C8=[(math.sin(math.radians(45*i)),math.cos(math.radians(45*i))) for i in range(8)]          # heading i: (x, y) of forward
def turnlist(k):return ['right']*k if k>0 else ['left']*-k
def walk(names,at=(0.,0.,0.,0)):
    x,y,z,h=at;out=[]
    for n in names:
        out.append((n,(x,y,z,h)));e,t=end(n);s,c=C8[h%8];x+=e[0]*c+e[1]*s;y+=-e[0]*s+e[1]*c;z+=e[2];h=(h+round(t/45))%8
    return out,(x,y,z,h)
TURN={k:walk(turnlist(k))[1][:2] for k in range(-4,5)}
FLAT=[('straight',512.),('half',256.),('quarter',128.),('eighth',64.)]
def spot(v,h):s,c=C8[h%8];return v[0]*c+v[1]*s,-v[0]*s+v[1]*c
def climb(dz):
    """Pieces that change the height by about dz: (names, length on the ground, what is left over)."""
    out=[];up=dz>0;r=abs(dz);a=('liftstart','lift','liftend') if up else ('dropstart','drop','dropend');run=0.
    e1=abs(end(a[0])[0][2]);e2=abs(end(a[1])[0][2])
    if r>=2*e1-16:
        k=int((r-2*e1+16)//e2);out+=[a[0]]+[a[1]]*k+[a[2]];r-=2*e1+k*e2;run+=2*end(a[0])[0][1]+k*end(a[1])[0][1]
    for h in(128,64,32):
        while r>=h-16:out.append(('up' if up else 'down')+str(h));r-=h;run+=L
    return out,run,(r if up else -r)
def fill(n):
    out=[]
    for k,l in FLAT:
        while n>=l-(32 if l==64. else 0):out.append(k);n-=l
    return out,n
def dots(names,at,step=256.):
    out=[]
    for n,(x,y,z,h) in walk(names,at)[0]:
        m=max(1,round(P[n][2]/step))
        for i in range(m):p=frame(n,(i+.5)/m)[0];s,c=C8[h%8];out.append((x+p[0]*c+p[1]*s,y-p[0]*s+p[1]*c,z+p[2]))
    return out
def hits(new,old,side=150.,over=175.):
    near=lambda p,q:abs(p[0]-q[0])<side and abs(p[1]-q[1])<side and abs(p[2]-q[2])<over
    n=len(new);return any(near(p,q) for p in new[1:-1] for q in old) or any(near(new[i],new[j]) for i in range(n) for j in range(i+4,n))
def close(start,goal,old=(),pitch=0,tries=24,limit=60):
    """start, goal: (x,y,z,heading 0-7). pitch: +1 or -1 when the open end still climbs or drops. old: points of the track already there."""
    lead=['climbend'] if pitch>0 else [{-1:'dropend',-2:'diveend',-3:'overend'}[pitch]] if pitch<0 else [];_,e=walk(lead,start)
    dx,dy,dz=goal[0]-e[0],goal[1]-e[1],goal[2]-e[2];hill,need,rest=climb(dz) if abs(dz)>16 else ([],0.,dz);D=(goal[3]-e[3])%8;found=[]
    for a in range(-4,5):
        ha=e[3]+a;ta=spot(TURN[a],e[3])
        for b in range(-4,5):
            hb=ha+b;tb=spot(TURN[b],ha);c=(D-a-b)%8;c=c-8 if c>4 else c
            for c in ((c,-4) if c==4 else (c,)):
                tc=spot(TURN[c],hb);u=dx-ta[0]-tb[0]-tc[0];v=dy-ta[1]-tb[1]-tc[1];(s1,c1),(s2,c2)=C8[ha%8],C8[hb%8];det=s1*c2-s2*c1
                if abs(det)>.1:n1=(u*c2-v*s2)/det;n2=(s1*v-c1*u)/det
                else:
                    if abs(u*c1-v*s1)>40 or b not in(0,):continue
                    n1=u*s1+v*c1;n2=0.
                if n1<-32 or n2<-32 or max(n1,n2)<need-32:continue
                cost=n1+n2+L*(abs(a)+abs(b)+abs(c));found.append((cost,a,b,c,n1,n2,ha,hb))
    found.sort();tested=0
    for cost,a,b,c,n1,n2,ha,hb in found[:tries]:
        for first in ((True,False) if hill else (True,)):
            if hill and (n1 if first else n2)<need-32:continue
            tested+=1;m1=n1-(need if hill and first else 0);m2=n2-(need if hill and not first else 0);f1,_=fill(m1);f2,_=fill(m2)
            names=lead+turnlist(a)+(hill if hill and first else [])+f1+turnlist(b)+(hill if hill and not first else [])+f2+turnlist(c)
            if not names or len(names)>limit:continue
            d=dots(names,start)
            if hits(d,old):continue
            laid,q=walk(names,start);off=[g-w for g,w in zip(goal[:3],q[:3])];N=len(laid)
            if max(map(abs,off))>70:continue
            fitted=[(n,tuple(p[k]+off[k]*(i+.5)/N for k in range(3))+(p[3],)) for i,(n,p) in enumerate(laid)]
            return dict(rails=fitted,off=off,joint=math.dist(off,(0,0,0))/N,tested=tested,options=len(found),names=names)
    return dict(rails=None,options=len(found),tested=tested)
if __name__=='__main__':
    import random,time,statistics as st
    random.seed(7);ok=[];bad=0;jt=[];n=[];tm=[];te=[];skip=0
    fun=['straight','right','left','wideright','wideleft','half']
    while len(ok)+bad<300:
        names=['station'];z=0;up=0
        for _ in range(random.randint(5,16)):
            q=random.random()
            if q<.22:k=random.randint(0,3);names+=['liftstart']+['lift']*k+['liftend'];up+=k+1
            elif q<.42 and up:k=random.randint(0,up-1);names+=['dropstart']+['drop']*k+['dropend'];up-=k+1
            else:names.append(random.choice(fun))
        pitch=0
        if random.random()<.2 and up:names+=['dropstart'];pitch=-1
        laid,e=walk(names);old=dots(names,(0.,0.,0.,0))
        if e[2]<-1 or hits(old,[]):skip+=1;continue
        t=time.perf_counter();r=close(e,(0.,0.,0.,0),old[1:-1],pitch);tm.append(time.perf_counter()-t)
        if r['rails']:ok.append(r);jt.append(r['joint']);n.append(len(r['rails']));te.append(r['tested'])
        else:bad+=1
    print(f'closed {len(ok)} of {len(ok)+bad} (skipped {skip} that crossed themselves) | rails added median {st.median(n)} max {max(n)} | step at each joint median {st.median(jt):.1f} max {max(jt):.1f} GU | routes checked median {st.median(te)} max {max(te)} | {1000*st.median(tm):.0f} ms, slowest {1000*max(tm):.0f}')
