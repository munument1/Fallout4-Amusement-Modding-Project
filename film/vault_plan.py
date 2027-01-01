"""Lays a monorail through the caves of Vault 88 with the real pieces.  python film/vault_plan.py [picture]  -> film/vault_line.json
Needs build/vault_map.npz (vault_map.py) and build/vault_free3.npz (CAR=3,1,6 vault_reach.py)."""
import numpy as np,heapq,json,math,os,sys,time
from pathlib import Path
R=Path(__file__).resolve().parents[1]
# name: length over ground, turn, rise
KIT={'mono_long':(512,0,0),'mono_straight':(256,0,0),'mono_half':(128,0,0),'mono_right':(251.327,45,0),'mono_left':(251.327,-45,0),'mono_up':(256,0,64),'mono_down':(256,0,-64)}
# where the tour goes, in order: point, how near counts as there, heading wanted or None
WAY=[((-950,10200,276),350,None),((-2050,8300,276),300,180),((-1640,5600,276),200,180),((-2400,5230,276),150,270),((-3700,5230,20),100,270),((-6200,4950,-492),230,180),((-7050,3980,-684),230,None),((-9000,2500,-820),350,None),((-8350,2000,-876),300,90),((-7240,1300,-1004),150,180),((-6400,160,-760),300,None),((-5800,-2500,-700),300,None),((-5200,-4700,-400),350,None),((-2700,-5000,-350),300,None),((-300,-4300,-236),200,90),((300,-3600,-236),350,None),((-1700,-2700,-236),300,None),((-1900,-300,-236),250,None),((-800,950,-236),250,None),((350,1500,-236),300,0),((300,3600,-100),250,None),((0,6300,276),200,0),((0,8300,276),350,0)]
TUBE=[((-3900,5130,0),(-2100,5320,340)),((-2110,5130,200),(-1560,5560,340)),((-4700,5120,-240),(-3600,5320,230)),((-7300,470,-1010),(-7180,1900,-930)),((-7560,1600,-1010),(-7180,2100,-930))]     # where the cave gives way to a tunnel of vault pieces
START=((-950,7600,276),0)
def run(p,h,k,n=None):
    """-> points along a piece, its end and heading"""
    L,b,r=KIT[k];q=math.radians(h);n=n or max(2,round(L/64));o=[]
    for i in range(1,n+1):
        t=i/n
        if b:a=math.radians(abs(b))*t;w=L/math.radians(abs(b));x=w*(1-math.cos(a))*(1 if b>0 else -1);y=w*math.sin(a)
        else:x,y=0.,L*t
        o.append((p[0]+x*math.cos(q)+y*math.sin(q),p[1]-x*math.sin(q)+y*math.cos(q),p[2]+r*t))
    return o,o[-1],(h+b)%360
def main():
    t0=time.time();d=np.load(R/'build/vault_free3.npz');F=d['free'];lo=d['lo'];ix=lambda p:tuple(int(v) for v in (np.array(p)-lo)//32)
    for a,b in TUBE:i,j=ix(a),ix(b);F[i[0]:j[0]+1,i[1]:j[1]+1,i[2]:j[2]+1]=True
    roomy=F.copy()
    for ax in(0,1):
        for s in(-3,3):roomy&=np.roll(F,s,ax)
    cost=np.where(roomy,1.,np.where(F,2.2,np.inf)).astype('f4')
    n=[q//4*4 for q in F.shape];C=np.where(F,cost,np.inf)[:n[0],:n[1],:n[2]].reshape(n[0]//4,4,n[1]//4,4,n[2]//4,4).min((1,3,5))
    M=[(a,b,e,(a*a+b*b+6*e*e)**.5) for a in(-1,0,1) for b in(-1,0,1) for e in(-1,0,1) if (a,b,e)!=(0,0,0)]
    def field(goal):
        g=tuple((np.array(ix(goal))//4));i=np.argwhere(np.isfinite(C));g=tuple(i[((i-np.array(g))**2).sum(1).argmin()]);D={g:0.};h=[(0.,g)]
        while h:
            k,u=heapq.heappop(h)
            if k>D[u]:continue
            for a,b,e,w in M:
                v=(u[0]+a,u[1]+b,u[2]+e)
                if not(0<=v[0]<C.shape[0] and 0<=v[1]<C.shape[1] and 0<=v[2]<C.shape[2]):continue
                c=k+w*128*C[v]
                if c<D.get(v,1e9) and c<14000:D[v]=c;heapq.heappush(h,(c,v))
        return D
    fields={};t1=time.time()
    def clear(o,L,s,back,own,done):
        """a new piece must pass well beside, or well above, every earlier stretch of the line"""
        new=o[1::2] or o;gone=0.
        while s is not None:
            if gone>650:
                for q in own[s]:
                    for n in new:
                        if abs(q[0]-n[0])<185 and abs(q[1]-n[1])<185 and abs(q[2]-n[2])<262 and math.hypot(q[0]-n[0],q[1]-n[1])<185:return False
            gone+=KIT[s[2]][0] if s[2] else 0;s=back[s]
        for far,q in done:
            if gone+far>650:
                for n in new:
                    if abs(q[0]-n[0])<185 and abs(q[1]-n[1])<185 and abs(q[2]-n[2])<262 and math.hypot(q[0]-n[0],q[1]-n[1])<185:return False
        return True
    def search(p,h,w,done):          # the estimate counts that 64 of height take 256 of track
        """the ways from here to waypoint w, the best end first and then others that differ from it"""
        goal,near,want=WAY[w]
        if w not in fields:fields[w]=field(goal)
        D=fields[w];H=lambda q:max(D.get(tuple(np.array(ix(q))//4),1e9),4*max(0,abs(q[2]-goal[2])-near*.5)+.35*math.dist(q[:2],goal[:2]));s=(tuple(p),h,'');best=set();Q=[(H(p),0.,0,s,None)];c=0;back={};own={(tuple(p),h,''):[]};ends=[];tries=0
        while Q and tries<14000 and len(ends)<6:
            f,g,_,s,par=heapq.heappop(Q);key=(round(s[0][0]/48),round(s[0][1]/48),round(s[0][2]/32),s[1],s[2] in('mono_up','mono_down') and s[2])
            if key in best:continue
            best.add(key);back[s]=par;tries+=1
            if math.dist(s[0],goal)<near and (want is None or s[1]==want and abs(s[0][2]-goal[2])<40):
                if all(h2!=s[1] or abs(e[2]-s[0][2])>100 or math.dist(e,s[0])>240 for e,h2 in ends):
                    ends.append((s[0],s[1]));L=[];u=s
                    while back[u] is not None:L.append(u);u=back[u]
                    yield L[::-1],s[0],s[1]
                continue
            if os.environ.get('TELL') and tries%2000==0:print('     ',tries,[round(v) for v in min(back,key=lambda q:H(q[0]))[0]],'lowest',[round(v) for v in min(back,key=lambda q:q[0][2])[0]],len(Q),flush=True)
            for k in KIT:
                if {k,s[2]}=={'mono_up','mono_down'} or ('left' in k and 'right' in s[2]) or ('right' in k and 'left' in s[2]):continue
                o,e,h2=run(s[0],s[1],k);w_=0
                for q in o:
                    i=ix(q);v=cost[i] if all(0<=i[a]<F.shape[a] for a in range(3)) else np.inf;w_+=v
                    if not np.isfinite(v):break
                if not np.isfinite(w_):continue
                L=math.hypot(*KIT[k][::2]);g2=g+L*w_/len(o)+(90 if KIT[k][1] else 0)+(40 if KIT[k][2] else 0)+(25 if k!='mono_long' else 0);hh=H(e)
                if hh<1e8 and (e,h2,k) not in back and clear(o,L,s,back,own,done):own[(e,h2,k)]=o[1::2];c+=1;heapq.heappush(Q,(g2+1.15*hh,g2,c,(e,h2,k),s))
    far=[-1,None]
    def go(p,h,w,done=()):
        if w==min(len(WAY),int(os.environ.get('UNTIL','99'))):return []
        if w>far[0]:far[:]=[w,(p,h)];print('%5.0f s'%(time.time()-t1),'heading for',WAY[w][0],'from',[round(v) for v in p],h,flush=True)
        for L,e,h2 in search(p,h,w,done):
            if time.time()-t1>float(__import__('os').environ.get('MOST','70')):return None
            new=[];past=0.;a,b=p,h
            for e_,h_,k in L:
                o,a,b=run(a,b,k);new+=[[0.,q] for q in o[1::2]];ln=KIT[k][0]
                for i in range(len(new)-len(o[1::2])):new[i][0]+=ln
                past+=ln
            r=go(e,h2,w+1,[(d+past,q) for d,q in done]+[tuple(n) for n in new])
            if r is not None:return L+r
        return None
    first=int(__import__('os').environ.get('FROM','0'));p,h=START
    if first:p,h=json.loads(__import__('os').environ['AT'])          # try the rest of the route from one place
    way=go(tuple(p),h,first)
    if way is None:raise SystemExit('no way past %s from %s'%(WAY[far[0]][0],far[1]))
    line=[];pts=[tuple(p)]
    for e,h2,k in way:o,_,_=run(p,h,k);line.append(dict(piece=k,at=[round(v,3) for v in p],heading=h));pts+=o;p,h=e,h2
    K=sum(KIT[q['piece']][0] for q in line);print('%.0f s'%(time.time()-t0),len(line),'pieces',round(K),'units');(R/'build/vault_line.json').write_text(json.dumps(dict(line=line,end=[list(p),h])))
    np.save(R/'build/vault_line_pts.npy',np.array(pts))
if __name__=='__main__':main()
