"""Follows whole coasters the way the station script does (same rules for the three angles) and measures how far the cart's pose strays from the rail,
at the ends of the legs and halfway, for every direction a coaster can be put down.  python test/pose_check.py [step]"""
import sys,math
sys.path.insert(0,'src')
import numpy as np,pieces as K,prefabs as F,plan as N
def full(a):
    x,y,z=map(math.radians,a);cx,sx,cy,sy,cz,sz=math.cos(x),math.sin(x),math.cos(y),math.sin(y),math.cos(z),math.sin(z)
    return np.array([[1,0,0],[0,cx,sx],[0,-sx,cx]])@np.array([[cy,0,-sy],[0,1,0],[sy,0,cy]])@np.array([[cz,sz,0],[-sz,cz,0],[0,0,1]])
at=lambda y,x:math.degrees(math.atan2(y,x)) if x or y else 0.
near=lambda a,o:a-360*round((a-o)/360)
turn=lambda a:near(a,0)
def nxt(a,o):
    a=near(a,turn(o));return 179.5 if 179.5<a<180.5 else -179.5 if -180.5<a<-179.5 else a
gap=lambda A,B:math.degrees(math.acos(max(-1,min(1,(np.trace(A.T@B)-1)/2))))
def follow(rails,turned,fix=True):
    ox=oy=0.;oz=None;old=None;ends=mids=0;where=None
    for n,(px,py,pz,h) in rails:
        h=h+turned;c,s=math.cos(math.radians(h)),math.sin(math.radians(h));H=np.array([[c,s,0],[-s,c,0],[0,0,1.]]);m=max(1,round(K.P[n][2]/171))
        for i in range(1,m+1):
            M=np.round(H@np.round(K.frame(n,i/m)[1],5),6);ux=max(-1,min(1,M[0,2]))
            if oz is None:oz=nxt(h,0)
            ox=turn(ox);oz=turn(oz);a=[nxt(at(M[1,2],M[2,2]),ox),near(-math.degrees(math.asin(ux)),oy),nxt(at(M[0,1],M[0,0]),oz)]
            if fix and abs(ux)>.9995:
                a[0]=ox;a[2]=nxt(ox-at(M[1,0],M[1,1]),oz) if ux<0 else nxt(at(-M[1,0],M[1,1])-ox,oz)
            elif abs(a[0]-ox)>90:
                plus=(a[0]>ox)==(a[1]+oy>0)
                if plus and a[2]<oz-90:a[2]+=360
                elif not plus and a[2]>oz+90:a[2]-=360
            e=gap(full(a),M);ends=max(ends,e)
            if old is not None:
                for t in(.25,.5,.75):
                    b=[u+(v-u)*t for u,v in zip((ox,oy,oz),a)];f=K.frame(n,(i-1+t)/m)[1];w=gap(full(b),H@f)
                    if w>mids:mids=w;where=(n,i,round(h)%360)
            ox,oy,oz=a;old=M
    return ends,mids,where
if __name__=='__main__':
    step=int(sys.argv[1]) if len(sys.argv)>1 else 15
    for k,d in F.load().items():
        q=[(follow([(n,v) for n,v in [(n,(*v[:3],45*v[3])) for n,v in d['rails']]],a),a) for a in range(0,360,step)]
        print('%-11s'%k,'at the joints %.1f'%max(v[0][0] for v in q),'| between them %.1f'%max(v[0][1] for v in q),max(q,key=lambda v:v[0][1])[0][2])
    over=N.walk('station liftstart lift lift liftend hold overstart overend straight loop straight divestart dive diveend straight'.split())[0]
    for fix in(False,True):
        q=[follow([(n,(p[0],p[1],p[2],45*p[3])) for n,p in over],a,fix) for a in [*range(0,360,5),87,93,267,273,89,91]];print('steep pieces','new rule' if fix else 'old rule','joints %.1f between %.1f'%(max(v[0] for v in q),max(v[1] for v in q)),max(q,key=lambda v:v[1])[2])
