"""The monorail for the game: rails, posts, station with panel, closed car.  python rides-kit/export_mono.py"""
import sys
sys.dont_write_bytecode=True
from nifkit import *
import mono as T,switches
from ship import Mesh
def made(fn,*a):M=Mesh();fn(M,*a);return M
def quat(deg):t=math.radians(deg)/2;return math.cos(t),0.,0.,math.sin(t)
def ends(m,kind):
    p,A=T.frame(kind,1);h=T.KINDS[kind][1];m.ports+=[('WorkshopConnectPoints','P-P1NRC-Mono',*quat(270),0,0,0,1.),('WorkshopConnectPoints','P-P1NRC-Mono',*quat(90-h),*p,1.)]
    if not T.KINDS[kind][2]:p,A=T.frame(kind,.5);m.ports.append(('WorkshopConnectPoints','P-P1NRC-MonoPost-Dif',*quat(math.degrees(math.atan2(A[1,1],A[0,1]))),p[0],p[1],p[2]-21,1.))
def track(m,kind):
    n,turn,rise=T.KINDS[kind];k=4 if turn or rise else 1
    for i in range(k):
        a,b=max(i/k,3/n),min((i+1)/k,1-3/n);(p,F),(q,G)=T.frame(kind,a),T.frame(kind,b)
        m.hit(np.array([(q if y else p)+(G if y else F)@np.array([x*60,0,11 if up else -19]) for x,y,up in((1,1,1),(1,0,1),(1,1,0),(-1,1,1),(1,0,0),(-1,1,0),(-1,0,1),(-1,0,0))]))
KINDS=[k for k in T.KINDS if k!='mono_station']
for kind in KINDS:
    m=Model(kind,'P1NRC_'+kind);m.dress('Rail',kind);track(m,kind);ends(m,kind);m.ports+=switches.rows(lambda u:T.frame(kind,u),0,switches.MONO);m.write()
for kind,H in T.POSTS.items():
    m=Model(kind,'P1NRC_'+kind);m.dress('Post',kind);m.hit(box(-19,19,-19,19,-H+4,-25));m.hit(box(-90,90,-11,11,-24,-3));m.port('MonoLeg-Dif',(0,0,-H),1);m.ports.append(('WorkshopConnectPoints','P-P1NRC-MonoPost',*quat(270),0,0,0,1.));m.write()
for kind,H in T.SHAFTS.items():
    m=Model(kind,'P1NRC_'+kind);m.dress('Post',kind);m.hit(box(-19,19,-19,19,-H+4,-4) if kind!='mono_foot' else box(-44,44,-44,44,-H,-4));m.port('MonoLeg',(0,0,0),-1)
    if kind!='mono_foot':m.port('MonoLeg-Dif',(0,0,-H),1)
    m.write()
m=Model('mono_station','P1NRC_mono_station');m.dress('Station','mono_station');m.shape('StationBulbs',lamp(made(T.station)),'ride_bulb');track(m,'mono_station');ends(m,'mono_station');F=T.FLOOR;x0,x1=80.,336.;top=F+196
m.hit(box(x0,x1,3,509,F-32,F))
for y in(66,446):
    for x in(x0+76,x1-14):m.hit(box(x-6,x+6,y-6,y+6,F+1,top-14))
m.hit(np.array(box(x0-8,x1+26,6,506,0,6))+np.array([[0,0,top+9-18*(p[0]>200)] for p in box(x0-8,x1+26,6,506,0,6)]));m.hit(box(x1-100,x1-54,280,412,F+2,F+27));m.hit(box(x1-61,x1-55,280,412,F+28,F+62));m.hit(box(x0+15,x0+49,234,278,F+1,F+64))
for y in(150,362):m.light((x0+110,y,top-60),kind=106)
s=math.sqrt(.5)          # the coaster's own steps, floors and legs fit this platform too
m.ports+=[('WorkshopConnectPoints','P-P1NRC-Deck',1.,0,0,0,336,256,F,1.),('WorkshopConnectPoints','P-P1NRC-Deck',s,0,0,s,208,512,F,1.),('WorkshopConnectPoints','P-P1NRC-Deck',s,0,0,-s,208,0,F,1.)]+[('WorkshopConnectPoints','P-P1NRC-Leg-Dif',*quat(90),x,y,F-34,1.) for x in(102,314) for y in(10,502)]+[(q['parent'],q['name'],*q['wxyz'],*q['pos'],1.) for q in Q.edges(80,336,0,512,F,'XyY')];m.write(kinds=[list(map(float,T.KINDS[k])) for k in T.KINDS])
m=Model('mono_car','P1NRC_mono_car');m.dress('Car','mono_car');m.shape('CarBulbs',lamp(made(T.car)),'ride_bulb');m.light((0,0,T.EAVE-40),kind=106)
for s in(-1,1):
    for j,x in enumerate((-25,25)):m.seat(('SeatF' if s<0 else 'SeatB')+str(j),(x,s*(T.HY-28),T.FLOOR+90),(0,-s,0),m.kids)
m.seat('Dog',(0,0,T.FLOOR+.5),(1,0,0),m.kids);m.write()
