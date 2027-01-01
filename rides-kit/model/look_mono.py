"""blender -b -P look_mono.py -- <out>"""
import bpy,sys,os
sys.dont_write_bytecode=True;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from stage import *
import mono as T
from ship import Mesh
out=sys.argv[sys.argv.index('--')+1];bpy.ops.wm.read_factory_settings(use_empty=True);Z=512+30.
def made(fn,*a):M=Mesh();fn(M,*a);return M
p=np.zeros(3);A=np.eye(3);p[2]=Z;at=[]
for k in('mono_station','mono_straight','mono_right','mono_right','mono_straight','mono_left','mono_up','mono_straight'):
    place(k,None,tuple(p),-math.atan2(A[0,1],A[1,1]));at.append((k,p.copy(),A.copy()));q,B=T.frame(k,1);h=math.atan2(B[0,1],B[1,1]);p=p+A@q;c,s=math.cos(h),math.sin(h);A=A@np.array([[c,s,0],[-s,c,0],[0,0,1.]])
def car(i,u):
    k,p,A=at[i];q,B=T.frame(k,u);B=A@B;p=p+A@q;h=-math.atan2(B[0,1],B[1,1]);place('mono_car',None,tuple(p),h);lamps(made(T.car),None,tuple(p),h)
car(2,.5);lamps(made(T.station),None,(0,0,Z));ground(-30);man(170,330,Z+T.FLOOR)
for i,u in((0,.5),(1,.5),(2,.5),(3,.5),(4,.5),(5,.5)):k,p,A=at[i];q,B=T.frame(k,u);B=A@B;place('mono_post_512',None,tuple(p+A@q-(0,0,21)),-math.atan2(B[0,1],B[1,1]))
k,p,A=at[4];q,B=T.frame(k,.1);B=A@B;P=p+A@q;W=lambda x,y,z:tuple(P+B@np.array([x,y,z],float));place('mono_car',None,tuple(P),-math.atan2(B[0,1],B[1,1]))
shot(out+'_seat.png',W(-25,-(T.HY-28)+6,T.FLOOR+90),W(-20,200,T.FLOOR+70),80,(1280,720),samples=20);shot(out+'_look.png',W(-25,-(T.HY-28)+6,T.FLOOR+90),W(-200,0,T.FLOOR+70),80,(1280,720),samples=20)
k,p,A=at[2];q,B=T.frame(k,.5);B=A@B;P=p+A@q;shot(out+'_car.png',W(330,360,150),W(0,0,95),40,(1280,960),samples=24)
shot(out+'_q.png',(1500,2100,Z+700),(330,700,Z-60),50,(1536,1024),samples=20);shot(out+'_low.png',(-260,1420,Z-160),(90,900,Z+40),50,(1200,1024),samples=20)
