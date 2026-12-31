"""How far does the cart lean away from the true pose halfway through each leg, when the engine blends the three angles one by one?"""
import sys,math
sys.path.insert(0,'src')
import numpy as np,pieces as K
def mat(x,y,z):
    x,y,z=map(math.radians,(x,y,z));cx,sx,cy,sy,cz,sz=math.cos(x),math.sin(x),math.cos(y),math.sin(y),math.cos(z),math.sin(z)
    X=np.array([[1,0,0],[0,cx,sx],[0,-sx,cx]]);Y=np.array([[cy,0,-sy],[0,1,0],[sy,0,cy]]);Z=np.array([[cz,sz,0],[-sz,cz,0],[0,0,1]]);return X,Y,Z
def orders():
    import itertools
    return {''.join('XYZ'[i] for i in p):p for p in itertools.permutations(range(3))}
def ang(M):return [math.degrees(math.atan2(M[1,2],M[2,2])),math.degrees(-math.asin(max(-1,min(1,M[0,2])))),math.degrees(math.atan2(M[0,1],M[0,0]))]
def full(a,p):m=mat(*a);return m[p[0]]@m[p[1]]@m[p[2]]
rng=np.random.default_rng(1)
good=[n for n,p in orders().items() if all(np.allclose(ang(full(a,p)),a) for a in rng.uniform(-80,80,(20,3)))];print('order',good);p=orders()[good[0]]
near=lambda a,o:a-360*round((a-o)/360)
def run(name,h,rule):
    c,s=math.cos(math.radians(h)),math.sin(math.radians(h));H=np.array([[c,s,0],[-s,c,0],[0,0,1.]]);n=max(1,round(K.P[name][2]/171));old=None;w=0
    for i in range(n+1):
        a=ang(H@K.frame(name,i/n)[1])
        if old:
            q=[near(u,v) for u,v in zip(a,old)]
            if rule and abs(q[0]-old[0])>90 and abs(q[2]-old[2])>90:
                sg=1 if (q[1]+old[1])>0 else -1;want=(q[0]-old[0])*sg*rule;
                if want*(q[2]-old[2])<0:q[2]+=360 if want>0 else -360
            for t in(.25,.5,.75):
                T=H@K.frame(name,(i-1+t)/n)[1];m=full([u+(v-u)*t for u,v in zip(old,q)],p);w=max(w,math.degrees(math.acos(max(-1,min(1,(np.trace(T.T@m)-1)/2)))))
            a=q
        old=a
    return w
for rule in(0,1,-1):print('rule',rule,{n:[round(run(n,h+d,rule)) for h in range(0,360,45) for d in(0,3)] for n in('right','divestart','diveend','overstart','overend','loop')})
