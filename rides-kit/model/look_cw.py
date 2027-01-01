"""blender -b -P look_cw.py -- <out> [seconds]"""
import bpy,sys,os
sys.dont_write_bytecode=True;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from stage import *
import coasterwheel as T
from ship import Mesh
q=sys.argv[sys.argv.index('--')+1:];out=q[0];at=float(q[1]) if len(q)>1 else 30.;bpy.ops.wm.read_factory_settings(use_empty=True)
def made(fn):M=Mesh();M.k=1;fn(M);return M
place('cw_frame');lamps(made(T.frame_lamps));t,a,cars=T.run();j=int(np.searchsorted(t,at));b=a[j];C=(0,0,T.AXLE);n=set(bpy.context.scene.objects);place('cw_wheel',None,C);lamps(made(T.wheel_lamps),None,C)
from mathutils import Matrix,Vector
M=Matrix.Translation(Vector(C))@Matrix.Rotation(b,4,'Y')@Matrix.Translation(-Vector(C))
for o in set(bpy.context.scene.objects)-n:o.matrix_world=M@o.matrix_world
go=lambda x,z:(x*math.cos(b)+z*math.sin(b),0,-x*math.sin(b)+z*math.cos(b)+T.AXLE)
def tilt(k,p,f):
    n=set(bpy.context.scene.objects);place(k,None,p);R=Matrix.Translation(Vector(p))@Matrix.Rotation(f,4,'Y')@Matrix.Translation(-Vector(p))
    for o in set(bpy.context.scene.objects)-n:o.matrix_world=R@o.matrix_world
for p in T.PIVOTS:tilt('cw_fixed',go(p[0],p[2]),0.)
for q,f in cars:tilt('cw_roll',go(*q[j]),float(f[j]))
ground(-20);man(-40,-560,0);man(300,-250,T.DECK)
shot(out+'_q.png',(-1900,-3600,420),(0,0,1290),42,(1200,1200),samples=16);shot(out+'_n.png',(300,-1500,1500),(560,0,1750),50,(1400,1000),samples=20);shot(out+'_low.png',(-520,-1050,190),(60,0,330),32,(1400,1000),samples=20)
