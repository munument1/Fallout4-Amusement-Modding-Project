"""blender -b -P look_drop.py -- <out>"""
import bpy,sys,os
sys.dont_write_bytecode=True;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from stage import *
import drop as T
from ship import Mesh
out=sys.argv[sys.argv.index('--')+1];bpy.ops.wm.read_factory_settings(use_empty=True);n=4;D0=T.DECK
def made(fn,*a):M=Mesh();fn(M,False,*a);return M
place('drop_base');lamps(made(T.base))
for i in range(n):place('drop_tower',[5],(0,0,D0+256*i));lamps(made(T.section,0.),None,(0,0,D0+256*i))
place('drop_tower',[6],(0,0,D0+256*n-T.LIFT));lamps(made(T.top),None,(0,0,D0+256*n));h=D0;place('drop_car',[7],(0,0,h));place('drop_car',[0],(0,0,h));lamps(made(T.carrier),None,(0,0,h));ground();man(150,-300,0)
shot(out+'_q.png',(-1250,-1650,640),(0,0,560),44,(1024,1536),samples=20);shot(out+'_side.png',(-4500,0,620),(0,0,620),980,(1024,1536),True,20);shot(out+'_seat.png',(-230,-560,250),(0,-90,140),40,(1200,1000),samples=24);shot(out+'_top.png',(-420,-560,D0+256*n+260),(0,0,D0+256*n+30),32,(1200,1000),samples=24)
