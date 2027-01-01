"""The low poly with its baked sheets, from the angles of the drawing.  blender -b -P look.py -- <out>"""
import bpy,sys,os
sys.dont_write_bytecode=True
D=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,D);import numpy as np
from clay import *
import clay,ship as S,ship_frame as F
out=sys.argv[sys.argv.index('--')+1];bpy.ops.wm.read_factory_settings(use_empty=True);total=0
import stage
for k in('boat','dragon','frame'):
    if k=='dragon':
        for side,m in((None,(1,1,1)),((1,2),(1,-1,1)),((2,),(-1,1,1)),((2,),(-1,-1,1))):stage.half(k,side,m)
    else:stage.place(k)
import build_high as H;B=H.boat(False);G=H.frame(False)
for M in(B,G):
    i=[k for k,n in enumerate(M.m) if n=='bulb'];o=obj('bulbs',M.v,[M.f[k] for k in i],True);a=bpy.data.materials.get('bulb') or bpy.data.materials.new('bulb');a.use_nodes=True;b=a.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.8,.68,.45,1);b.inputs['Emission Color'].default_value=(1,.7,.35,1);b.inputs['Emission Strength'].default_value=.5;o.data.materials.clear();o.data.materials.append(a);total+=len(i)*2
W=S.Mesh();W.k=S.K;F.base(W);c=obj('concrete',np.array(W.v),W.f);import bake;c.data.materials.clear();c.data.materials.append(bake.surface('concrete'));print('all',total)
g=obj('ground',[(-3000,-3000,0),(3000,-3000,0),(3000,3000,0),(-3000,3000,0)],[(0,1,2,3)]);g.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.24,.17,.12,1)
shot(out+'_q.png',(-1500,-1995,630),(-15,0,495),42,(1536,1024),samples=24);shot(out+'_side.png',(0,-4500,525),(0,0,525),1860,(1536,1024),True,20);shot(out+'_land.png',(1140,1725,780),(0,0,450),44,(1536,1024),samples=20);man=[(0,0),(9,60),(11,95),(6,104),(8,118),(0,128)];v,f=__import__('ship').turned([(max(r,2),h) for r,h in man],(520,420,54),(0,0,1),16);o=obj('man',v,f,True);o.data.materials[0]=bpy.data.materials.new('m')
shot(out+'_seats.png',(520,560,640),(60,0,250),46,(1536,1024),samples=20);shot(out+'_head.png',(-840,-2250,705),(-382,0,518),495,(1000,1100),True,24)
