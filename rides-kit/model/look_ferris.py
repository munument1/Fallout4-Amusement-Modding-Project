"""blender -b -P look_ferris.py -- <out>"""
import bpy,sys,os
sys.dont_write_bytecode=True;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from stage import *
import ferris as T
from ship import Mesh
out=sys.argv[sys.argv.index('--')+1];bpy.ops.wm.read_factory_settings(use_empty=True)
def made(fn,*a):M=Mesh();fn(M,False,*a);return M
place('ferris_frame');lamps(made(T.frame));place('ferris_wheel',None,(0,0,T.AXLE));lamps(made(T.wheel),None,(0,0,T.AXLE))
for p in T.PIVOTS:place('ferris_car',None,(p[0],p[1],p[2]+T.AXLE))
ground();man(150,-420,0)
shot(out+'_q.png',(-700,-1750,330),(20,0,400),40,(1536,1024),samples=22);shot(out+'_side.png',(0,-4000,430),(0,0,430),1000,(1536,1024),True,20);shot(out+'_car.png',(-260,-430,250),(0,0,165),40,(1200,1000),samples=28);shot(out+'_hub.png',(330,-520,T.AXLE-60),(0,0,T.AXLE-20),40,(1200,1000),samples=24)
