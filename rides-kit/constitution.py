"""The swinging ship: the hull of the game's USS Constitution, made small and narrow, without deck, guns, engines and all masts but one.
That mast reaches up to the axle and carries the ship.  Planks behind the gun ports and the hole in the stern close the hull; benches stand inside.
Read from the player's archives while building; nothing of it goes into the repository."""
import sys,math
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;sys.path[:0]=[str(D.parent/'src')]
import export as E,neon as NE,vanilla as V,coaster_kit as B,ship as SH
from ba2 import BA2
from drop import bulb
K,AX=SH.K,SH.AXLE*SH.K;FLOOR=SH.FLOOR
SCALE=np.array([.236,.352,.285]);MID=np.array([440.,0,-163.]);KEEL=86.;BEND=40.          # size; middle and lowest point of the original; where the keel hangs; how far the ends rise
M_='Materials\\Architecture\\USSConstitution\\ConstitutionBoards';BARE,BLACK,RED,WHITE=(M_+k+'01.BGSM' for k in('','Black','Red','White'));CLOTH='Materials\\Architecture\\USSConstitution\\ConstitutionCloth.BGSM'
ROWS=(-314,-236,-158,-80,80,158,236,314)
WELL=366.          # the open part reaches this far fore and aft
unit=lambda q:q/np.maximum(np.linalg.norm(q,axis=-1,keepdims=True),1e-9)
def rise(x):return BEND*(np.asarray(x)/520.)**2
def small(g):
    P=(g[0]-MID)*SCALE+(0,0,KEEL);P=P+np.c_[0*P[:,0],0*P[:,0],rise(P[:,0])];n=unit(g[2]/SCALE);T=unit(g[3]*SCALE);T=unit(T-n*(T*n).sum(1)[:,None]);B_=np.cross(n,T);B_*=np.sign((B_*(g[4]*SCALE)).sum(1))[:,None];return (P,g[1],n,T,B_,*g[5:])
def parts(P):
    """which loose piece each corner belongs to"""
    _,w=np.unique(P.round(1),axis=0,return_inverse=True);w=w.ravel();p=np.arange(w.max()+1)
    def f(a):
        while p[a]!=a:p[a]=p[p[a]];a=p[a]
        return a
    for a,b,c in w.reshape(-1,3):x=f(a);p[f(b)]=x;p[f(c)]=x
    return np.array([f(a) for a in w])
def take(g,keep):
    """only the triangles for which keep(corners, size of their loose piece, its lowest and highest corner) holds"""
    r=parts(g[0]);_,j=np.unique(r,return_inverse=True);lo=np.full((j.max()+1,3),1e9);hi=-lo;np.minimum.at(lo,j,g[0]);np.maximum.at(hi,j,g[0]);T=g[0].reshape(-1,3,3);w=keep(T,(hi-lo)[j[::3]],lo[j[::3]],hi[j[::3]]);return tuple(a[np.repeat(w,3)] for a in g)
def hull():
    """-> [(name, geometry, material)] of the game's own ship, already small"""
    V.Q.A=BA2(str(B.V.DATA/'Fallout4 - Meshes.ba2'));L=V.read('constitution01');out=[]
    def keep(T,size,lo,hi):
        ok=(T[:,:,2].max(1)<620)&(T[:,:,0].min(1)>-1500)&(T[:,:,0].max(1)<2760)&(size.max(1)>70)&(abs(T[:,:,1]).max(1)<470)
        n=unit(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]));m=T.mean(1);deck=(abs(n[:,2])>.9)&(m[:,2]>300)&(m[:,2]<520)&(abs(T[:,:,1]).min(1)<300)
        inner=(abs(hi[:,1]+lo[:,1])<700)&(np.maximum(abs(hi[:,1]),abs(lo[:,1]))<250)&(lo[:,2]>380)&(hi[:,0]<2350)          # hatches, wheel, bitts and stumps on the deck
        return ok&~deck&~inner
    for i,(name,mat) in {0:('Bare',BARE),1:('White',WHITE),2:('Red',RED),6:('Black',BLACK),9:('Torn',None),10:('Rail',None),11:('Patch',None)}.items():
        g=take(L[i][3],keep)
        if len(g[0]):out.append((name,small(g),mat or L[i][1],L[i][2]))
    c=L[5][3];c=take(c,lambda T,s,lo,hi:(s[:,1]>300)&(lo[:,0]>0)&(hi[:,0]<1100));r=parts(c[0]);k=max(np.unique(r),key=lambda q:np.ptp(c[0][r==q][:,1]));sail=tuple(a[r==k] for a in c);return out,sail,L[5]
def profile(G):
    """half the width of the hull over length and height, looked at from both sides; gaps are bridged along the ship"""
    P=np.concatenate([g[0] for n,g,_,_ in G if n in('Black','Red','White','Patch','Torn')]).reshape(-1,3,3);e,f=P[:,1]-P[:,0],P[:,2]-P[:,0];X=np.linspace(-470,470,51);Z=np.linspace(0,1,15);W=np.full((51,15),np.nan);H=np.zeros((51,15))
    for i,x in enumerate(X):
        near=(P[:,:,0].min(1)<=x)&(P[:,:,0].max(1)>=x);t=P[near];top=t[...,2].max() if near.any() else 300
        for j,s in enumerate(Z):
            z=KEEL+8+rise(x)+s*(190-8);H[i,j]=z;got=[]
            for side in(1,-1):
                d=np.array([0,-side,0.]);o=np.array([x+.13,side*400,z+.17]);a,b=e[near],f[near];h=np.cross(d,b);q=(a*h).sum(1);ok=abs(q)>1e-6;w=np.where(ok,1/np.where(ok,q,1),0);v=o-t[:,0];u=(v*h).sum(1)*w;c=np.cross(v,a);r=(c@d)*w;k=(b*c).sum(1)*w;ok&=(u>=-1e-4)&(r>=-1e-4)&(u+r<=1.0001)&(k>0);got+=[400-k[ok].min()] if ok.any() else []
            got=[q for q in got if 2<q<165];W[i,j]=max(got) if got else np.nan
    reach=np.zeros((15,2),int)          # the first and last place along the ship that has a hull, for each height
    for j in range(15):
        k=~np.isnan(W[:,j]);c=W[:,j].copy();reach[j]=(np.flatnonzero(k)[[0,-1]] if k.any() else reach[j-1])
        if k.sum()>4:
            c=np.interp(X,X[k],c[k]);c=np.array([np.median(c[max(0,q-4):q+5]) if 5<q<45 else c[q] for q in range(51)]);W[:,j]=c          # ports and torn places do not count
    for i in range(51):
        k=~np.isnan(W[i]);W[i]=np.interp(Z,Z[k],W[i][k]) if k.any() else 3.
    return X,Z,np.maximum(W,2.),H,reach
DOOR=(-46.,46.)          # the way in from the landing, in both sides of the hull, down to the floor
def doorway(g):
    """cuts the way in: the triangles are split along its edges, what lies inside goes"""
    w=sum(q.shape[1] for q in g);a=np.concatenate(g,1).reshape(-1,3,w);near=(a[:,:,0].min(1)<DOOR[1])&(a[:,:,0].max(1)>DOOR[0])&(a[:,:,2].max(1)>FLOOR-1);out=[a[~near]];new=[]
    def split(q,i,at,s):
        """-> the part with s*(q[i]-at)>0, the rest"""
        A=[];B_=[];n=len(q)
        for k in range(n):
            p,r=q[k],q[(k+1)%n];u,v=s*(p[i]-at),s*(r[i]-at);(A if u>=0 else B_).append(p)
            if (u>=0)!=(v>=0):m=p+(r-p)*(u/(u-v));A.append(m);B_.append(m)
        return A,B_
    for t in a[near]:
        q=list(t)
        for i,at,s in((0,DOOR[0],-1),(0,DOOR[1],1),(2,FLOOR-1,-1)):
            if len(q)<3:break
            off,q=split(q,i,at,s);new+=[(off[0],off[k],off[k+1]) for k in range(1,len(off)-1)]
    a=np.concatenate(out+([np.array(new)] if new else [])).reshape(-1,w);k=np.cumsum([0]+[q.shape[1] for q in g]);r=[a[:,i:j] for i,j in zip(k,k[1:])];return tuple(unit(q) if i in(2,3,4) else q for i,q in enumerate(r))
def lining(X,Z,W,H,reach):
    """planks inside the hull, seen from within and through the ports"""
    P=[];U=[];N=[];T=[]
    def quad(a,b,c,d,ua,ub,uc,ud):
        for q,w in(((a,b,c),(ua,ub,uc)),((a,c,d),(ua,uc,ud))):
            q=np.array(q);n=np.cross(q[1]-q[0],q[2]-q[0])
            if np.linalg.norm(n)<1e-6:continue
            n=unit(n)
            for o,s in(((0,1,2),1),((0,2,1),-1)):P.extend(q[list(o)]);U.extend([w[i] for i in o]);N.extend([n*s]*3);t=np.array([0,0,-1.]);T.extend([unit(t-n*(n@t))]*3)
    for s in(1,-1):
        p=lambda i,j:np.array([X[i],s*max(W[i,j]-4.,1.),H[i,j]]);u=lambda i,j:(-H[i,j]/150.,X[i]/150.)          # the grain runs along the ship
        for j in range(14):
            for i in range(max(reach[j:j+2,0])+1,min(reach[j:j+2,1])-1):quad(p(i,j),p(i+1,j),p(i+1,j+1),p(i,j+1),u(i,j),u(i+1,j),u(i+1,j+1),u(i,j+1))
    for e in(0,1):          # the ends are closed
        for j in range(14):
            i=max(reach[j:j+2,0])+1 if e==0 else min(reach[j:j+2,1])-1
            a=[np.array([X[i],s*max(W[i,k]-4.,1.),H[i,k]]) for s,k in((1,j),(-1,j),(-1,j+1),(1,j+1))];quad(*a,*[(-q[2]/150.,q[1]/150.) for q in a])
    P,U,N,T=map(lambda q:np.array(q,float),(P,U,N,T));return P,U,N,T,np.cross(N,T)
ALPHA={};LAMPS=[]
def build():
    G,sail,cloth=hull();prof=X,Z,W,H,_r=profile(G)
    G=[q for q in G if q[0]!='Patch']          # the shiny sheets over the torn places go: the planks behind them close the holes
    w_=lambda x,z:float(np.interp((z-KEEL-8-rise(x))/182.,Z,[np.interp(x,X,W[:,j]) for j in range(15)]))-5
    M=SH.Mesh();SH.wide=w_;SH.sheer=lambda x:(292+rise(x*K))/K;SH.benches(M,False,ROWS);R=SH.Mesh();add=R.add
    # decks fore and aft of the open part, and a board along its edge
    for s in(-1,1):
        for x in np.arange(WELL,445,13.):
            z=266+float(rise(x+6));w=w_(x+12,z-4)+1
            if w>6:add(*SH.slab(*sorted((s*(x+.3),s*(x+12.7))),-w,w,z-4,z,.6),'woody')
        e=WELL;z=266+float(rise(e));w=w_(s*e,z-8);add(*SH.slab(*sorted((s*(e-4),s*(e+1))),-w,w,FLOOR,z+3,.8),'red')
    # the mast: from the floor through a collar on the axle
    add(*SH.turned([(21,-4),(21,5),(16,8),(15.5,40),(14.5,(AX-FLOOR)*.5),(13,AX-FLOOR-30)],(0,0,FLOOR),(0,0,1),14),'woodmast')
    for h in(60,150,260,390,520):add(*SH.turned([(15.6-h*.003,-4),(17-h*.003,-3),(17-h*.003,3),(15.6-h*.003,4)],(0,0,FLOOR+h),(0,0,1),14),'rust')
    add(*SH.turned([(30,-30),(39,-26),(39,26),(30,30)],(0,0,AX),(0,1,0),18),'rust');add(*SH.slab(-19,19,-19,19,AX-72,AX-22,3.),'rust')
    for s in(-1,1):add(*SH.turned([(33,0),(33,4),(20,7)],(0,s*30,AX),(0,s,0),14),'red')
    # shrouds: four ropes to each quarter with rungs between them, down to irons on the rail
    for sx in(-1,1):
        for sy in(-1,1):
            f=[np.array([sx*x,sy*(w_(sx*x,285)+4),290+float(rise(x))]) for x in(150,190,230,270)];t=np.array([sx*14.,sy*16.,AX-50])
            for p in f:add(*SH.pipe([p,t],2.5,5),'black');add(*SH.slab(p[0]-4,p[0]+4,p[1]-3,p[1]+3,p[2]-26,p[2]+4,.8),'rust')
            for h in np.arange(.06,.74,.055):add(*SH.pipe([f[0]+(t-f[0])*h,f[-1]+(t-f[-1])*h],1.1,4),'black')
    add(*SH.pipe([(0,-118,AX-236),(0,118,AX-236)],7.,8),'woodmast');bulbs=SH.Mesh()
    for x in np.arange(-390,391,60.):
        for s in(-1,1):
            if DOOR[0]-22<x<DOOR[1]+22:continue
            z=296+float(rise(x));bulb(bulbs,np.array([x,s*(w_(x,z-12)+6),z]),np.array([0,0,1.]),False)
    for s in(-1,1):          # posts, sill and a step at the way in
        y=w_(0,FLOOR+20)+2;Y=w_(0,285)+5
        for x in DOOR:add(*SH.sweep([np.array([x,s*y,FLOOR-10]),np.array([x,s*Y,300.])],SH.bar(7,13,1.),up=(1,0,0)),'red')
        add(*SH.slab(DOOR[0]-4,DOOR[1]+4,*sorted((s*(w_(0,FLOOR-4)-6),s*(y+7))),FLOOR-7,FLOOR+.6,1.),'rust')
    ALPHA.update({f'Hull{n}':a for n,_,_,a in G},Sail=cloth[2]);out=[(f'Hull{n}',doorway(g),m) for n,g,m,_ in G];out.append(('HullLining',doorway(lining(*prof)),BARE))
    c=sail;q=c[0];lo,hi=q.min(0),q.max(0);k=np.array([.30,216/(hi[1]-lo[1]),.30]);p=(q-(lo+hi)/2)*k+(-14,0,AX-252);n=unit(c[2]/k);T=unit(c[3]*k);out.append(('Sail',(p,c[1],n,T,np.cross(n,T)*np.sign((np.cross(n,T)*c[4]).sum(1))[:,None],*c[5:]),CLOTH))
    for N in(M,R):
        for m,mat,size in(('woody',BARE,150.),('woodmast',BARE,150.),('red',RED,150.),('rust','tile_rust',240.),('black','tile_black',240.)):
            f=[N.f[i] for i,x in enumerate(N.m) if x==m]
            if not f:continue
            g=E.soup(N.v,f,size)
            if m=='woody':          # on standing boards the grain lies down
                w=abs(g[2][:,0])>.6;w=np.repeat(w.reshape(-1,3).mean(1)>.5,3);u=g[1].copy();u[w]=u[w][:,::-1];a,b=g[3].copy(),g[4].copy();a[w],b[w]=g[4][w],g[3][w];g=(g[0],u,g[2],a,b)
            out.append((('Bench_' if N is M else 'Rig_')+m,g,mat))
    tubes=SH.Mesh()
    for s in(-1,1):          # neon along the rail, broken at the way in
        for a,b,c in((-400,-215,'red'),(-205,DOOR[0]-12,'gold'),(DOOR[1]+12,205,'blue'),(215,400,'pink')):NE.tube(tubes,[(x,s*(w_(x,250+float(rise(x)))+15),250+float(rise(x))) for x in np.linspace(a,b,12)],c,2.8,up=(0,0,1))
    m=[x for x in bulbs.m]
    LAMPS[:]=[bulbs,tubes]
    for t,mat in(('rust','tile_rust'),):
        f=[bulbs.f[i] for i,x in enumerate(m) if x==t]
        if f:out.append(('Lamp_'+t,E.soup(bulbs.v,f,64.),mat))
    print({n:len(g[0])//3 for n,g,_ in out},'triangles',sum(len(g[0]) for _,g,_ in out)//3);return out
if __name__=='__main__':
    O=build();np.savez_compressed(D.parent/'build/constitution.npz',**{f'{i}|{n}|{m}':np.concatenate([g[0],g[1],g[2]],1) for i,(n,g,m) in enumerate(O)});P=np.concatenate([g[0] for _,g,_ in O]);print(P.min(0).round(),P.max(0).round())
