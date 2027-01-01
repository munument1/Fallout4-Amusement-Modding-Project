"""The monorail after the user's photograph (ref/mono3*.png): a narrow tall tram of a car on two steel tubes, posts that open into four
arms, stations at any point of the line.  Runs along +y; z = 0 is the middle of the tubes, the floor of the car and of the platforms is at FLOOR."""
import math,numpy as np
from clay import unit
from ship import Mesh,sweep,ring,bar,pipe,turned,bolt,slab
GAUGE,TUBE=46.,11.;FLOOR=34.;BELT,EAVE=70.,180.;HX,HY,CX,CY=70.,126.,30.,28.          # half width, half length, how much the corners are cut off
L=256.;BENDR=320.;ARC=BENDR*math.pi/4          # a slow car: short pieces and tight bends (4.6 m)
KINDS=dict(mono_straight=(L,0,0),mono_half=(L/2,0,0),mono_right=(ARC,45,0),mono_left=(ARC,-45,0),mono_up=(L,0,64),mono_down=(L,0,-64),mono_station=(2*L,0,0),mono_long=(2*L,0,0))          # length, turn, rise
def frame(kind,u):
    n,turn,rise=KINDS[kind]
    if rise:z=rise*(3*u*u-2*u**3);q=math.atan(rise*6*u*(1-u)/n);f=np.array([0,math.cos(q),math.sin(q)]);x=np.array([1.,0,0]);return np.array([0,n*u,z]),np.column_stack([x,f,np.cross(x,f)])
    if not turn:return np.array([0,n*u,0.]),np.eye(3)
    t=math.radians(turn);R=n/abs(t);w=abs(t)*u;s=1 if t>0 else -1;y=s*w;return np.array([s*R*(1-math.cos(w)),R*math.sin(w),0.]),np.column_stack([[math.cos(y),-math.sin(y),0],[math.sin(y),math.cos(y),0],[0,0,1.]])
def rivets(M,p,q,gap,o,mat='rust',r=1.5):
    p,q=np.array(p,float),np.array(q,float);k=max(1,round(np.linalg.norm(q-p)/gap))
    for i in range(k):M.add(*turned([(r*1.15,-.4),(r*.3,r*.8)],p+(q-p)*(i+.5)/k,o,4),mat)
def rounded(u0,u1,v0,v1,r,n=2):
    """clockwise or not does not matter: Mesh.add turns closed pieces outward.  corner by corner"""
    C=[(u1-r,v1-r,0),(u0+r,v1-r,90),(u0+r,v0+r,180),(u1-r,v0+r,270)];return [[(a+r*math.cos(math.radians(d+90*i/n)),b+r*math.sin(math.radians(d+90*i/n))) for i in range(n+1)] for a,b,d in C]
def wall(M,a,b,z0,z1,mat,hole=None,t=4.,r=9.,frame_=True,rim=2.3):
    """an upright panel from a to b (outward is to the right of a -> b), with at most one window: (from, to, bottom, top) along the panel and in height"""
    a,b=np.array([*a,0.]),np.array([*b,0.]);W=np.linalg.norm(b-a);d=(b-a)/W;o=np.array([d[1],-d[0],0]);at=lambda u,v,k:a+d*u+o*k+np.array([0,0,v])
    box=[(W,z1),(0,z1),(0,z0),(W,z0)];v=[];f=[]
    if hole is None:
        for k in(0,-t):v+=[at(*q,k) for q in box]
        f=[(0,1,2,3),(7,6,5,4)]+[(i,4+i,4+(i+1)%4,(i+1)%4) for i in range(4)]
    else:
        C=rounded(*hole,r);m=len(C[0]);S=4+4*m
        for k in(0,-t):v+=[at(*q,k) for q in box]+[at(*q,k) for c in C for q in c]
        h=lambda i,j:4+(i%4)*m+j
        for i in range(4):
            for j in range(m-1):f.append((i,h(i,j),h(i,j+1)))
            f.append((i,h(i,m-1),h(i+1,0),(i+1)%4))
        f+=[tuple(S+q for q in p[::-1]) for p in f];f+=[(i,S+i,S+(i+1)%4,(i+1)%4) for i in range(4)];w=[4+j for j in range(4*m)];f+=[(w[(j+1)%len(w)],S+w[(j+1)%len(w)],S+w[j],w[j]) for j in range(len(w))]
    M.add(v,f,mat,False)
    if hole is not None and frame_:
        w,h=(t+(4.4 if rim>2 else 2.4))/2,rim;M.add(*sweep([at(*q,-t/2) for c in rounded(*hole,r) for q in c],[(-w,-h),(w,-h),(w,h),(-w,h)][::-1],up=o,closed=True),'cream')
def outline(k=0.):return [(HX+k,-HY+CY),(HX+k,HY-CY),(HX-CX+k*.4,HY+k),(-HX+CX-k*.4,HY+k),(-HX-k,HY-CY),(-HX-k,-HY+CY),(-HX+CX-k*.4,-HY-k),(HX-CX+k*.4,-HY-k)]
def loft(M,rows,mat):
    v=[(x*sx,y*sy,z) for sx,sy,k,z in rows for x,y in outline(k)];n=len(rows);f=[(i*8+j,i*8+(j+1)%8,(i+1)*8+(j+1)%8,(i+1)*8+j) for i in range(n-1) for j in range(8)]+[tuple(range(8))[::-1],tuple((n-1)*8+j for j in range(8))];M.add(v,f,mat)
BOGIE=54.          # near the middle, so that the clamps stay on the tubes in the tightest bend
def car(M,hi=True):
    P=outline();mid=lambda a,b,u:(a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u)
    for i in(1,2,3,5,6,7):
        a,b=np.array(P[i]),np.array(P[(i+1)%8]);w=np.linalg.norm(b-a);g=2.8;wall(M,a,b,FLOOR,BELT,'mustard');wall(M,a,b,BELT,EAVE,'cream',(g,w-g,BELT+4.5,EAVE-10),t=2.4,r=6,rim=1.)          # panes from the knees to the roof, with slim posts
    # closed doors on both sides: two leaves under a rail, between two windows
    a,b=np.array(P[0]),np.array(P[1]);W=b[1]-a[1];e=[0,W*.27,W*.5,W*.73,W]
    for h in(1,-1):
        T=lambda v:[(x*h,y*h,z) for x,y,z in v]
        class Side:          # the far side is the near one turned half round
            add=staticmethod(lambda v,f,mat,smooth=True:M.add(T(v),f,mat,smooth))
        for j,(s,t) in enumerate(zip(e,e[1:])):
            x=0 if j in(0,3) else -3.2;p,q=a+(x,s),a+(x,t);w=t-s;
            if x==0:wall(Side,p,q,FLOOR,BELT,'mustard');wall(Side,p,q,BELT,EAVE,'cream',(2.8,w-2.8,BELT+4.5,EAVE-10),t=2.4,r=6,rim=1.)
            else:wall(Side,p,q,FLOOR+2,EAVE-4,'mustard',(4.2,w-4.2,FLOOR+24,EAVE-13),t=2.4,r=6,rim=1.)          # door leaves of glass almost to the floor
            if x:
                g=t-3 if j==1 else s+3;Side.add(*sweep([(HX-2,a[1]+g,BELT-20),(HX+3,a[1]+g,BELT-18),(HX+3,a[1]+g,BELT+2),(HX-2,a[1]+g,BELT+4)],ring(1.2,6),up=(0,1,0)),'rust');Side.add(*slab(HX-3.8,HX-1.6,a[1]+s+5,a[1]+t-5,FLOOR+9,FLOOR+11.5,.5),'rust')
        Side.add(*slab(HX-1,HX+4,a[1]+W*.25,a[1]+W*.75,EAVE-9,EAVE-3.5,1),'rust');Side.add(*slab(HX-3,HX+7,a[1]+W*.27,a[1]+W*.73,FLOOR-2,FLOOR+1.6,.8),'rust')
    # belt, foot and corner strips with their rivets
    for z,h,k,m in((BELT,4.5,1.6,'rust'),(FLOOR+5,13,1.0,'rust'),(EAVE-3,5,1.6,'mustard')):
        for i in range(8):
            if i in(0,4) and z==FLOOR+5:seg=[(0,.26),(.74,1)]
            elif i in(0,4):seg=[(0,.265),(.735,1)] if z<EAVE-5 else [(0,1)]
            else:seg=[(0,1)]
            for s,t in seg:p,q=mid(P[i],P[(i+1)%8],s),mid(P[i],P[(i+1)%8],t);d=unit(np.array([*q,0.])-np.array([*p,0.]));o=np.array([d[1],-d[0],0]);M.add(*sweep([np.array([*p,z])+o*k*.3,np.array([*q,z])+o*k*.3],bar(h,k*2,.5),up=(0,0,1)),m);rivets(M,np.array([*p,z])+o*(k*1.3),np.array([*q,z])+o*(k*1.3),15,o)
    for i in range(8):
        p=P[i];o=unit([p[0]/HX,p[1]/HY*.8,0]);M.add(*sweep([(p[0]-o[0]*.6,p[1]-o[1]*.6,FLOOR),(p[0]-o[0]*.6,p[1]-o[1]*.6,EAVE)],bar(2.6,2.6,.8),up=o),'cream' if False else 'rust' if i%2==0 else 'cream')
    for i in(2,3,6,7,0,1,4,5):
        a_,b_=np.array(P[i]),np.array(P[(i+1)%8]);d=unit(np.array([*(b_-a_),0.]));o=np.array([d[1],-d[0],0])
        if i in(0,4):continue
        for q,s in((a_,1),(b_,-1)):c=np.array([*q,0.])+d*6*s+o*.2;rivets(M,c+(0,0,FLOOR+14),c+(0,0,BELT-4),11,o)
    # floor, ceiling, roof and the raised roof light
    loft(M,[(1,1,-3,FLOOR-7),(1,1,-1,FLOOR-5),(1,1,-1,FLOOR-1),(1,1,-3.9,FLOOR+.4)],'rust');loft(M,[(1,1,-3.9,EAVE-5),(1,1,-3.9,EAVE-2)],'cream')
    loft(M,[(1,1,1,EAVE-1),(1,1,5,EAVE),(1,1,5.6,EAVE+2.5),(1,1,4.6,EAVE+6),(1,1,1,EAVE+10.5),(1,1,-8,EAVE+14.5),(1,1,-22,EAVE+16.6)],'mustard')
    M.add(*slab(-40,40,-76,76,EAVE+14,EAVE+28,1.5),'mustard');M.add(*slab(-43.5,43.5,-79.5,79.5,EAVE+27,EAVE+31,1.4),'mustard')
    for s in(-1,1):
        for y in(-38,38):path=[(s*40.2,y+u,EAVE+21+v) for c in rounded(-31,31,-3.6,3.6,3.4,3) for u,v in c];M.add(*sweep(path,bar(1.8,1.8,.4),up=(1,0,0),closed=True),'rust');M.add(*slab(min(s*39,s*40.5),max(s*39,s*40.5),y-30,y+30,EAVE+18,EAVE+24,.3),'black')
        for x in(-19,19):path=[(x+u,s*76.2,EAVE+21+v) for c in rounded(-15,15,-3.6,3.6,3.4,3) for u,v in c];M.add(*sweep(path,bar(1.8,1.8,.4),up=(0,1,0),closed=True),'rust');M.add(*slab(x-14,x+14,min(s*75,s*76.5),max(s*75,s*76.5),EAVE+18,EAVE+24,.3),'black')
        # head lamps
        M.add(*turned([(13,-1),(13,2.5),(11.4,4),(10,4),(10,1)],(0,s*HY,FLOOR+18),(0,s,0),20),'rust');M.add(*turned([(9.8,1),(8.4,3.4),(5,5),(1.5,5.4)],(0,s*HY,FLOOR+18),(0,s,0),16),'bulb')
        for q in range(4):A=q*math.pi/2+math.pi/4;M.add(*bolt((12*math.cos(A),s*(HY+2.6),FLOOR+18+12*math.sin(A)),(0,s,0),1.1,1.4),'rust')
        # benches that face each other, with room for a dog between them; their backs stay below the end windows
        y=s*(HY-29)
        for x in(-25,25):
            M.add(*slab(x-24,x+24,y-17,y+17,FLOOR+22,FLOOR+30,3),'leather');b=np.array([x,y+s*16,FLOOR+31]);M.add(*sweep([b,b+(0,s*3,17)],[(q,w) for w,q in bar(46,7,3.)],up=(0,1,0)),'leather')
        M.add(*slab(-51,51,y-15,y+15,FLOOR+18,FLOOR+22,.8),'rust')
        for x in(-46,46):M.add(*sweep([(x,y-s*12,FLOOR),(x,y-s*12,FLOOR+19)],bar(4,4,.8),up=(0,1,0)),'rust')
        # a hand rail under the ceiling by the doors
        M.add(*sweep([(s*34,-27,EAVE-18),(s*34,27,EAVE-18)],ring(1.6,8),up=(0,0,1)),'gold')
        for y_ in(-24,24):M.add(*sweep([(s*34,y_,EAVE-18),(s*34,y_,EAVE-4)],ring(1.2,6),up=(0,1,0)),'gold')
        # running gear: frames and clamps round the tubes, open at the bottom where the ties pass
        for y_ in(-BOGIE,BOGIE):
            c=np.array([s*GAUGE,y_,0.]);arc=[c+np.array([18*math.cos(a),0,18*math.sin(a)]) for a in np.linspace(math.radians(-38),math.radians(218),9)];M.add(*sweep(arc,[(q,w) for w,q in bar(6.5,19,1.2)],up=(0,1,0)),'rust')
            M.add(*slab(s*GAUGE-9,s*GAUGE+9,y_-9,y_+9,17,FLOOR-7,1.4),'rust')
            for A in(-30,210):q=math.radians(A);n_=np.array([math.cos(q),0,math.sin(q)]);[M.add(*bolt(c+n_*18+np.array([0,g*9.5,0]),(0,g,0),2.4,2.6),'rust') for g in(-1,1)]
            M.add(*turned([(7,-7),(9.5,-6),(9.5,6),(7,7)],c+np.array([0,0,18.]),(1,0,0),14),'black')
    for y_ in(-BOGIE,BOGIE):M.add(*slab(-GAUGE-12,GAUGE+12,y_-7,y_+7,FLOOR-14,FLOOR-6,1),'rust')
    for x in(-24,24):M.add(*slab(x-5,x+5,-HY+16,HY-16,FLOOR-13,FLOOR-6,1),'rust')
    M.add(*turned([(8,0),(8,-2),(5,-4)],(0,0,EAVE-5),(0,0,1),12),'gold');M.add(*turned([(6.6,-3),(6.6,-6),(4,-9),(1,-10)],(0,0,EAVE-5),(0,0,1),12),'bulb')
def rail(M,kind,hi=True):
    n=KINDS[kind][0];flat=not KINDS[kind][1] and not KINDS[kind][2];k=1 if flat else 8;U=[i/k for i in range(k+1)];F=[frame(kind,u) for u in U]
    for s in(-1,1):
        P=[p+A@np.array([s*GAUGE,0,0]) for p,A in F]
        M.add(*sweep(P if k>1 else [P[0],(P[0]+P[1])/2,P[1]],ring(TUBE,14),up=(0,0,1)),'rust')
        for u in(0,1):          # welded flange at the joints
            p,A=frame(kind,abs(u-2/n));M.add(*turned([(TUBE+2.4,-2),(TUBE+2.4,2)],p+A@np.array([s*GAUGE,0,0]),A[:,1],14),'rust')
    for i in range(round(n/128)):
        p,A=frame(kind,(i+.5)/round(n/128));q=lambda x,y,z:p+A@np.array([x,y,z],float);M.add(*sweep([q(-GAUGE-4,0,-15),q(GAUGE+4,0,-15)],bar(11,13,1.2),up=A[:,2]),'cream')
        for s in(-1,1):M.add(*sweep([q(s*GAUGE,-9,-9.6),q(s*GAUGE,9,-9.6)],bar(5,18,1),up=A[:,2]),'rust');[M.add(*bolt(q(s*GAUGE+g*7,0,-8),A[:,2],1.7,2.6),'rust') for g in(-1,1)]
def post(M,H,hi=True):
    """hangs from the rail: the top of the cross beam is at z = 0; H down to the foot"""
    M.add(*slab(-96,96,-12,12,-24,0,1.6),'cream');M.add(*slab(-12,12,-96,96,-23,-1,1.6),'cream')
    for s in(-1,1):M.add(*slab(s*GAUGE-15,s*GAUGE+15,-13.5,13.5,-3,7,1.4),'rust');[M.add(*bolt((s*GAUGE+g*9,h*13.4,-9),(0,h,0),2.6,3),'rust') for g in(-1,1) for h in(-1,1)]
    M.add(*turned([(20,-H),(20,-112),(20,-110)],(0,0,0),(0,0,1),18),'cream');M.add(*turned([(17,-111),(17,-30),(21,-29),(21,-23)],(0,0,0),(0,0,1),18),'cream')
    M.add(*turned([(24,-116),(25,-115),(25,-109),(24,-108)],(0,0,0),(0,0,1),18),'rust')
    for i in range(8):a=i*math.tau/8;M.add(*bolt((22.6*math.cos(a),22.6*math.sin(a),-108.4),(0,0,1),1.8,2.4),'rust')
    for q in range(4):
        d=np.array([math.cos(q*math.pi/2),math.sin(q*math.pi/2),0]);A=np.linspace(0,math.pi/2,9);M.add(*sweep([d*(10+76*(1-math.cos(a)))+np.array([0,0,-110+88*math.sin(a)]) for a in A],ring(9.5,12),up=np.array([-d[1],d[0],0])),'cream')
    for h in np.arange(300,H-60,256):M.add(*turned([(22,-h-3),(23,-h-2),(23,-h+2),(22,-h+3)],(0,0,0),(0,0,1),18),'rust')
    flange(M,-H,1)
def flange(M,z,s):
    """the end of a shaft: a plate with bolts, s=1 with the shaft above it"""
    M.add(*turned([(20,z),(34,z),(34,z+s*4),(31,z+s*6),(20,z+s*6)],(0,0,0),(0,0,1),18),'rust')
    for i in range(6):a=i*math.tau/6+math.tau/12;M.add(*bolt((28*math.cos(a),28*math.sin(a),z+s*5),(0,0,s),2.6,4),'rust')
    for i in range(6):a=i*math.tau/6;d=np.array([math.cos(a),math.sin(a),0]);t=np.array([-d[1],d[0],0])*1.4;v=[p+q for q in(t,-t) for p in(d*19+(0,0,z+s*5),d*31+(0,0,z+s*5),d*19+(0,0,z+s*24))];M.add(v,[(0,1,2),(5,4,3),(0,3,4,1),(1,4,5,2),(2,5,3,0)],'rust',False)
def shaft(M,H,hi=True):
    """lengthens a post downwards; its top is at z = 0"""
    M.add(*turned([(20,-H),(20,0)],(0,0,0),(0,0,1),18),'cream');flange(M,0,-1);flange(M,-H,1)
    for h in np.arange(128,H-60,256):M.add(*turned([(20,-h-4),(22,-h-3),(23,-h-2),(23,-h+2),(22,-h+3),(20,-h+4)],(0,0,0),(0,0,1),18),'rust')
def foot(M,H,hi=True):M.add(*slab(-46,46,-46,46,-H,-8,3),'concrete');M.add(*slab(-37,37,-37,37,-9,0,2),'concrete')
def station(M,hi=True):
    """platform on the right of the rail, the same outline as the coaster's, so that its steps, towers and legs fit"""
    rail(M,'mono_station');x0,x1,y0,y1=80.,336.,0.,512.;F=FLOOR
    for i in range(4):          # concrete slabs with open joints, worn edges
        a=y0+i*128;M.add(*slab(x0+1,x1-1,a+.9,a+127.1,F-13,F,1.8),'concrete')
    for x in(x0+7,(x0+x1)/2,x1-7):M.add(*slab(x-5,x+5,y0+2,y1-2,F-26,F-13,1),'rust')
    for y in(y0+9,y0+171,y0+341,y1-9):M.add(*slab(x0+2,x1-2,y-5,y+5,F-34,F-26,1),'cream')
    M.add(*slab(x0-2,x0+7,y0+1,y1-1,F-9,F+.9,1),'gold')          # edge strip towards the car
    for y in(y0+171,y0+341):M.add(*sweep([(x0+4,y,F-30),(GAUGE+6,y,-16)],bar(8,10,1),up=(0,0,1)),'cream')
    # roof on four posts
    top=F+196
    for y in(y0+66,y1-66):
        for x in(x0+76,x1-14):M.add(*sweep([(x,y,F-2),(x,y,top-6)],bar(11,11,1.4),up=(1,0,0)),'cream');M.add(*slab(x-13,x+13,y-13,y+13,F-1,F+3,.8),'rust');[M.add(*bolt((x+a*9.5,y+b*9.5,F+3),(0,0,1),1.8,2.4),'rust') for a in(-1,1) for b in(-1,1)]
        M.add(*sweep([(x0+4,y,top),(x1+18,y,top-16)],bar(13,9,1),up=(0,0,1)),'cream')
        M.add(*sweep([(x0+76,y,top-52),(x0+34,y,top-9)],bar(6,6,.8),up=(0,1,0)),'cream')
    for x in np.linspace(x0+8,x1+12,5):z=top-16*(x-x0-4)/(x1+14-x0);M.add(*sweep([(x,y0+14,z+9),(x,y1-14,z+9)],bar(7,7,.8),up=(0,0,1)),'rust')
    n=46;Y=np.linspace(y0+6,y1-6,n+1);v=[];f=[]          # corrugated sheet
    for h in(0,-1.4):
        for x,z in((x0-8,top+15),(x1+26,top-3)):v+=[(x,y,z+h+(1.9 if j%2 else -1.9)) for j,y in enumerate(Y)]
    m=n+1;f+=[(j,j+1,m+j+1,m+j) for j in range(n)]+[(3*m+j,3*m+j+1,2*m+j+1,2*m+j) for j in range(n)]+[(2*m+j,2*m+j+1,j+1,j) for j in range(n)]+[(m+j,m+j+1,3*m+j+1,3*m+j) for j in range(n)]+[(0,m,3*m,2*m),(n,2*m+n,3*m+n,m+n)];M.add(v,f,'mustard',False)
    M.add(*slab(x0-12,x0-6,y0+4,y1-4,top+6,top+20,1.2),'rust')
    for y in(y0+150,y1-150):          # hanging lamps
        M.add(*sweep([(x0+110,y,top+4),(x0+110,y,top-26)],ring(1.6,8),up=(0,1,0)),'rust');M.add(*turned([(3,2),(5,0),(9,-4),(18,-10),(19,-12),(17,-11.6),(7,-5)],(x0+110,y,top-26),(0,0,1),18),'mustard');M.add(*turned([(3,-3),(5.4,-8),(5.6,-11),(3.6,-15),(1,-16)],(x0+110,y,top-26),(0,0,1),12),'bulb')
    # bench, clear of the side where the coaster's steps join; control panel by the edge
    for z,y in((F+24,0),):
        for i in range(4):M.add(*slab(x1-100+i*10,x1-91+i*10,280,412,F+24,F+27.4,.7),'wood')
        for i in range(3):M.add(*slab(x1-44-17,x1-44-13.6,280,412,F+34+i*10,F+42.6+i*10,.7),'wood')
        for y in(292,400):M.add(*sweep([(x1-44-52,y,F),(x1-44-52,y,F+24)],bar(5,4,.7),up=(0,1,0)),'rust');M.add(*sweep([(x1-44-14,y,F),(x1-44-12,y,F+64)],bar(5,4,.7),up=(0,1,0)),'rust');M.add(*sweep([(x1-44-55,y,F+22),(x1-44-12,y,F+22)],bar(4,4,.7),up=(0,1,0)),'rust')
    panel(M,(x0+30,256,F))
def panel(M,o,hi=True):
    """a pedestal with a sloping face turned away from the rail: two arrows, two lamps, a lever"""
    x,y,z=o;M.add(*slab(x-9,x+9,y-13,y+13,z,z+4,.8),'rust');M.add(*slab(x-6,x+6,y-9,y+9,z+3,z+46,1.4),'red')
    prof=[(-15,44),(17,44),(17,50),(-15,66)];v=[(x+a,y+s*21,z+h) for s in(-1,1) for a,h in prof];M.add(v,[(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,4+(i+1)%4,4+i) for i in range(4)],'red',False)
    t=unit([32,0,-16.]);n=unit([16,0,32.]);c=np.array([x+1,y,z+58.]);
    for s in(-1,1):
        q=c+np.array([0,s*11,0]);M.add(*turned([(6.2,-1),(6.2,1.2),(5,2)],q-t*3,n,14),'rust');M.add(*turned([(4.6,1),(4,3),(1.5,4)],q-t*3,n,12),'bulb' if s>0 else 'gold')
        a=np.array([q+t*7+np.array([0,s*7,0])+n*1.2,q+t*3.5+n*1.2,q+t*10.5+n*1.2]);w=n*1.4;M.add([*a,*(a+w)],[(0,2,1),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)],'cream',False)
    M.add(*turned([(3.4,-1),(3.4,2),(1.5,3),(1.5,13),(3,14),(3.6,17),(2,19.6)],c+n*.4,n+np.array([-.2,.35,0]),10),'rust')
    M.add(*slab(x-16.5,x+18.5,y-22.5,y+22.5,z+42,z+45,.7),'rust')
POSTS=dict(mono_post_256=256.,mono_post_512=512.,mono_post_1024=1024.)
SHAFTS=dict(mono_shaft_512=512.,mono_shaft_1024=1024.,mono_foot=40.)          # snap under any post, one under the other
SHEETS=['mono_car','mono_station','mono_long','mono_straight','mono_half','mono_right','mono_left','mono_up','mono_down',*POSTS,*SHAFTS]
def objects(sheet,hi=True):
    import bake as B
    M=Mesh();car(M) if sheet=='mono_car' else station(M) if sheet=='mono_station' else post(M,POSTS[sheet]) if sheet in POSTS else (foot if sheet=='mono_foot' else shaft)(M,SHAFTS[sheet]) if sheet in SHAFTS else rail(M,sheet);return [B.objects(sheet+'m',M,(0,))]
if __name__=='__main__':
    for k in SHEETS:
        M=Mesh();car(M) if k=='mono_car' else station(M) if k=='mono_station' else post(M,POSTS[k]) if k in POSTS else (foot if k=='mono_foot' else shaft)(M,SHAFTS[k]) if k in SHAFTS else rail(M,k);v=np.array(M.v);print(k,'triangles',sum(len(f)-2 for f in M.f),v.min(0).round().tolist(),v.max(0).round().tolist())
