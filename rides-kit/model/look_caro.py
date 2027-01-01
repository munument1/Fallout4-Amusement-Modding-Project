"""blender -b -P look_caro.py -- <out>"""
import bpy,sys,os
sys.dont_write_bytecode=True;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from stage import *
import carousel as T
from ship import Mesh
out=sys.argv[sys.argv.index('--')+1];bpy.ops.wm.read_factory_settings(use_empty=True)
def made(fn,*a):M=Mesh();fn(M,False,*a);return M
place('caro_base');lamps(made(T.base));place('caro_top');lamps(made(T.canopy))
for n,(r,a,g) in enumerate(T.PLACES):
    q=math.radians(a);p=(r*math.cos(q),r*math.sin(q));up=14*math.sin(g*math.pi/2+.6);toy((p[0]+T.PIERCE*T.TOY*math.sin(q),p[1]-T.PIERCE*T.TOY*math.cos(q),T.DECK+T.LIFT+up*.75),q+math.pi/2,T.TOY,n);place('caro_horse',[6],(p[0]-150*math.cos(q+math.pi/2),p[1]-150*math.sin(q+math.pi/2),T.DECK+T.BACK),q+math.pi/2)
R=(T.RIM+4)*math.cos(math.pi/T.N)
for i in range(T.N):
    q=(i+1)*math.tau/T.N-math.pi/2;place('caro_horse',[5],(math.cos(q)*(R-120),math.sin(q)*(R-120),T.EAVE),q-math.pi/2)
ground();man(-250,-560,0)
shot(out+'_q.png',(-560,-1500,330),(0,0,230),40,(1536,1024),samples=22);shot(out+'_side.png',(0,-4000,260),(0,0,260),1050,(1536,900),True,20);shot(out+'_horse.png',(60,-760,190),(-60,-330,120),42,(1200,1000),samples=28);shot(out+'_in.png',(-300,-250,170),(200,60,150),70,(1200,1000),samples=28)
