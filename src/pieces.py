"""The buildable coaster pieces: Nuka-World rail bent to settlement size. Every piece stands upright and leaves its origin along +Y,
so a placed piece only ever has a heading; slopes are part of the model (climb start, climb, climb end)."""
import math,struct,numpy as np
SCALE=.75;L=512.;SLOPE=30.;R45=L/math.radians(45);RISE=L/math.radians(SLOPE)
LR,LS,LD=400.,224.,512.                                          # loop: radius, how far it steps to the right, how far on it comes out
LOOP=sum(math.dist(*[(LS*(3*u*u-2*u**3),LR*math.sin(2*math.pi*u)+LD*u,-LR*math.cos(2*math.pi*u)) for u in(i/400,(i+1)/400)]) for i in range(400))
# name: (title, ko, length, turn (+ right), pitch at the start, pitch at the end, lean in the middle, kind)
P=dict(
 straight=('Straight','직선',L,0,0,0,0,'rail'),half=('Short Straight','짧은 직선',L/2,0,0,0,0,'rail'),
 right=('Right Turn','오른쪽 곡선',L,45,0,0,22,'rail'),left=('Left Turn','왼쪽 곡선',L,-45,0,0,22,'rail'),
 wideright=('Wide Right Turn','넓은 오른쪽 곡선',2*L,45,0,0,16,'rail'),wideleft=('Wide Left Turn','넓은 왼쪽 곡선',2*L,-45,0,0,16,'rail'),
 climbstart=('Climb Start','오르막 시작',L,0,0,SLOPE,0,'rail'),climb=('Climb','오르막',L,0,SLOPE,SLOPE,0,'rail'),climbend=('Climb End','오르막 끝',L,0,SLOPE,0,0,'rail'),
 dropstart=('Drop Start','내리막 시작',L,0,0,-SLOPE,0,'rail'),drop=('Drop','내리막',L,0,-SLOPE,-SLOPE,0,'rail'),dropend=('Drop End','내리막 끝',L,0,-SLOPE,0,0,'rail'),
 liftstart=('Chain Lift Start','체인 리프트 시작',L,0,0,SLOPE,0,'lift'),lift=('Chain Lift','체인 리프트',L,0,SLOPE,SLOPE,0,'lift'),liftend=('Chain Lift End','체인 리프트 끝',L,0,SLOPE,0,0,'lift'),
 divestart=('Vertical Drop Start','수직 낙하 시작',2*L,0,0,-90.,0,'rail'),dive=('Vertical Drop','수직 낙하',L,0,-90.,-90.,0,'rail'),diveend=('Vertical Drop End','수직 낙하 끝',2*L,0,-90.,0,0,'rail'),
 overstart=('Overhang Drop Start','100도 낙하 시작',2*L,0,0,-100.,0,'rail'),overend=('Overhang Drop End','100도 낙하 끝',2*L,0,-100.,0,0,'rail'),
 hold=('Holding Brake','정지 레일',L,0,0,0,0,'hold'),loop=('Loop','수직 루프',LOOP,0,0,0,0,'loop'),
 **{('up' if h>0 else 'down')+str(abs(h)):(f'Gentle {"Rise" if h>0 else "Dip"} {abs(h)}',f'완만한 {"오름" if h>0 else "내림"} {abs(h)}',L,0,0,0,h,'ease') for h in(32,64,128,-32,-64,-128)},
 quarter=('Track Spacer 128','맞춤 직선 128',L/4,0,0,0,0,'rail'),eighth=('Track Spacer 64','맞춤 직선 64',L/8,0,0,0,0,'rail'),
 brake=('Brakes','브레이크',L,0,0,0,0,'brake'),station=('Station','정거장',L,0,0,0,0,'station'),
 boost=('Launch Rail','발사 레일',L,0,0,0,0,'boost'),
 launchhalf=('Short Launch Rail','짧은 발사 레일',L/2,0,0,0,0,'boost'),launchup=('Launch Climb','오르막 발사 레일',L,0,SLOPE,SLOPE,0,'boost'),launchdown=('Launch Drop','내리막 발사 레일',L,0,-SLOPE,-SLOPE,0,'boost'),
 launchdive=('Vertical Launch Drop Start','수직 급강하 발사 시작',2*L,0,0,-90.,0,'boost'),launchover=('Overhang Launch Drop Start','100도 급강하 발사 시작',2*L,0,0,-100.,0,'boost'),launchfall=('Vertical Launch','수직 발사 레일',L,0,-90.,-90.,0,'boost'))          # new pieces go to the end: their place is their number in the plugin
def frame(name,u):
    """Centre line at the fraction u: position and the columns right, forward, up (with the lean)."""
    _,_,n,turn,a,b,lean,kind=P[name]
    if kind=='ease':                                               # flat to flat with a height change; `lean` holds the height
        z=lean*(3*u*u-2*u**3);q=math.atan(lean*6*u*(1-u)/n);f=np.array([0,math.cos(q),math.sin(q)]);x=np.array([1.,0,0]);return np.array([0,n*u,z]),np.column_stack([x,f,np.cross(x,f)])
    if kind=='loop':
        w=2*math.pi*u;p=np.array([LS*(3*u*u-2*u**3),LR*math.sin(w)+LD*u,LR*(1-math.cos(w))]);f=np.array([LS*6*u*(1-u),2*math.pi*LR*math.cos(w)+LD,2*math.pi*LR*math.sin(w)]);f/=np.linalg.norm(f)
        side=np.array([1.,0,0]);side=side-f*f[0];side/=np.linalg.norm(side);return p,np.column_stack([side,f,np.cross(side,f)])
    t=math.radians(turn);a,b=map(math.radians,(a,b))
    if turn:                                                       # flat bend
        R=n/abs(t);w=abs(t)*u;s=1 if t>0 else -1;p=np.array([s*R*(1-math.cos(w)),R*math.sin(w),0]);yaw=s*w;pitch=0
    elif a!=b:                                                     # vertical bend: pitch goes evenly from a to b
        k=(b-a)/n;q=a+(b-a)*u;p=np.array([0,(math.sin(q)-math.sin(a))/k,(math.cos(a)-math.cos(q))/k]);yaw=0;pitch=q
    else:p=np.array([0,math.cos(a),math.sin(a)])*n*u;yaw=0;pitch=a
    f=np.array([math.sin(yaw)*math.cos(pitch),math.cos(yaw)*math.cos(pitch),math.sin(pitch)]);r=np.array([math.cos(yaw),-math.sin(yaw),0]);up=np.cross(r,f)
    e=math.radians(lean)*math.sin(math.pi*u)**2*(1 if turn>0 else -1)
    return p,np.column_stack([r*math.cos(e)-up*math.sin(e),f,up*math.cos(e)+r*math.sin(e)])
def end(name):return frame(name,1.)[0],P[name][3]                  # where the next piece goes: offset and added heading
# ---- vertices of the game's rail ----
def unpack(b):
    q=8+4*struct.unpack_from('<I',b,4)[0]+8;tr=np.frombuffer(b,'<f4',13,q).astype(float);q+=52+4;sphere=q;q+=16+12
    desc,tri,vert,size=struct.unpack_from('<QIHI',b,q);q+=18;st=(desc&15)*4
    return dict(node=sphere-56,sphere=sphere,head=q-18,desc=desc,vert=np.frombuffer(b,np.uint8,st*vert,q).reshape(vert,st).copy(),tri=np.frombuffer(b,'<u2',tri*3,q+st*vert).reshape(tri,3),tail=b[q+size:],tr=tr,st=st,b=b)
def bend(b,name,ties,u0=0.,u1=1.):
    """`ties`: keep every sleeper at its own spacing (half the source per 512); otherwise squeeze the tube rings together for a rounder bend."""
    m=unpack(b);v=m['vert'];full=m['desc']>>54&1;nb=16 if full else 8;fl='<f4' if full else '<f2'
    assert np.allclose(m['tr'],[0,0,0,1,0,0,0,1,0,0,0,1,1],atol=1e-4),m['tr']
    pos=np.frombuffer(v[:,:nb].tobytes(),fl).reshape(len(v),4).astype(float);src=1029.;n=P[name][2]*(u1-u0);keep=m['tri']
    if ties:
        cut=n+3 if n<src else src+1;x=-pos[:,0];copies=[0.] if n<=src else None;keep=keep[(x[keep]<=cut).all(1)]
        squeeze=1.
    else:squeeze=n/src
    used,inv=np.unique(keep,return_inverse=True);v=v[used];pos=pos[used];tri=inv.reshape(-1,3).astype('<u2')
    s=np.clip(-pos[:,0]*squeeze,0,n);fr=[frame(name,u0+(u1-u0)*x/n) for x in s];C=np.array([f[0] for f in fr]);F=np.array([f[1] for f in fr])
    # source axes: front -X, so right is +Y ... (x,y,z) -> right=y, forward=-x, up=z
    new=C+np.einsum('nij,nj->ni',F,np.column_stack([pos[:,1]*SCALE,np.zeros(len(pos)),pos[:,2]*SCALE]))
    turn=lambda a:np.einsum('nij,nj->ni',F,np.column_stack([a[:,1],-a[:,0],a[:,2]]))
    o=m['desc'];off=lambda k:(o>>k&15)*4;un=lambda a:a.astype(float)/127.5-1;pk=lambda a:np.clip(np.rint((a+1)*127.5),0,255).astype(np.uint8)
    qn,qt=off(16),off(20);N=turn(un(v[:,qn:qn+3]));T=turn(un(v[:,qt:qt+3]));B=turn(np.column_stack([pos[:,3],un(v[:,qn+3]),un(v[:,qt+3])]))
    v[:,qn:qn+3]=pk(N);v[:,qt:qt+3]=pk(T);v[:,qn+3]=pk(B[:,1]);v[:,qt+3]=pk(B[:,2]);v[:,:nb]=np.frombuffer(np.column_stack([new,B[:,0]]).astype(fl).tobytes(),np.uint8).reshape(len(v),nb)
    c=(new.min(0)+new.max(0))/2;rad=np.linalg.norm(new-c,axis=1).max();b=m['b'];size=v.size+tri.size*2
    return b[:m['sphere']]+struct.pack('<4f',*c,rad)+b[m['sphere']+16:m['head']]+struct.pack('<QIHI',m['desc'],len(tri),len(v),size)+v.tobytes()+tri.tobytes()+m['tail'],new,len(tri)
