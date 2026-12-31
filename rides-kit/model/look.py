"""The low poly with its baked sheets, from the angles of the drawing.  blender -b -P look.py -- <out>"""
import bpy,sys,os
sys.dont_write_bytecode=True
D=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,D);import numpy as np
from clay import *
import clay,ship as S,ship_frame as F
out=sys.argv[sys.argv.index('--')+1];bpy.ops.wm.read_factory_settings(use_empty=True);total=0
def img(n,data):i=bpy.data.images.load(os.path.join(D,'bake',n+'.png'));i.colorspace_settings.name='Non-Color' if data else 'sRGB';return i
for k in('boat','dragon','frame'):
    z=np.load(os.path.join(D,'bake',k+'.npz'));P=z['pos'][z['tri'].ravel()];U=z['uv'][z['tri'].ravel()];N=z['normal'][z['tri'].ravel()];C=np.repeat(z['side'],3);A=[(P,U,N)]
    for pick,m in(((C==1)|(C==2),(1,-1,1)),(C==2,(-1,1,1)),(C==2,(-1,-1,1))):
        w=-1 if np.prod(m)<0 else 1;A.append(tuple((q[pick]*(m if q.shape[1]==3 else 1)).reshape(-1,3,q.shape[1])[:,::w].reshape(-1,q.shape[1]) for q in(P,U,N)))
    P,U,N=(np.concatenate([q[i] for q in A]) for i in range(3))
    n=len(P)//3;total+=n;print(k,'triangles',n);m=bpy.data.meshes.new(k);m.from_pydata(P.tolist(),[],np.arange(len(P)).reshape(-1,3).tolist());u=m.uv_layers.new(name='UVMap');u.data.foreach_set('uv',U.ravel());m.polygons.foreach_set('use_smooth',[True]*n);m.normals_split_custom_set(N.tolist());o=bpy.data.objects.new(k,m);bpy.context.collection.objects.link(o)
    a=bpy.data.materials.new(k);a.use_nodes=True;t=a.node_tree;b=t.nodes['Principled BSDF'];q={}
    for s in('diffuse','normal','roughness','ao'):q[s]=t.nodes.new('ShaderNodeTexImage');q[s].image=img(k+'_'+s,s!='diffuse')
    x=t.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=.85;t.links.new(q['diffuse'].outputs[0],x.inputs[6]);t.links.new(q['ao'].outputs[0],x.inputs[7]);t.links.new(x.outputs[2],b.inputs['Base Color']);t.links.new(q['roughness'].outputs[0],b.inputs['Roughness'])
    c=t.nodes.new('ShaderNodeSeparateColor');d=t.nodes.new('ShaderNodeCombineColor');v=t.nodes.new('ShaderNodeMath');v.operation='SUBTRACT';v.inputs[0].default_value=1;w=t.nodes.new('ShaderNodeNormalMap');t.links.new(q['normal'].outputs[0],c.inputs[0]);t.links.new(c.outputs[0],d.inputs[0]);t.links.new(c.outputs[1],v.inputs[1]);t.links.new(v.outputs[0],d.inputs[1]);t.links.new(c.outputs[2],d.inputs[2]);t.links.new(d.outputs[0],w.inputs['Color']);t.links.new(w.outputs[0],b.inputs['Normal']);m.materials.append(a)
import build_high as H;B=H.boat(False);G=H.frame(False)
for M in(B,G):
    i=[k for k,n in enumerate(M.m) if n=='bulb'];o=obj('bulbs',M.v,[M.f[k] for k in i],True);a=bpy.data.materials.get('bulb') or bpy.data.materials.new('bulb');a.use_nodes=True;b=a.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.8,.68,.45,1);b.inputs['Emission Color'].default_value=(1,.7,.35,1);b.inputs['Emission Strength'].default_value=.5;o.data.materials.clear();o.data.materials.append(a);total+=len(i)*2
v,f=F.concrete(8.).skin();c=obj('concrete',v*S.K,f,True);import bake;c.data.materials.clear();c.data.materials.append(bake.surface('concrete'));print('all',total)
g=obj('ground',[(-3000,-3000,0),(3000,-3000,0),(3000,3000,0),(-3000,3000,0)],[(0,1,2,3)]);g.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.24,.17,.12,1)
shot(out+'_q.png',(-1500,-1995,630),(-15,0,495),42,(1536,1024),samples=24);shot(out+'_side.png',(0,-4500,525),(0,0,525),1860,(1536,1024),True,20);shot(out+'_land.png',(1140,1725,780),(0,0,450),44,(1536,1024),samples=20);man=[(0,0),(9,60),(11,95),(6,104),(8,118),(0,128)];v,f=__import__('ship').turned([(max(r,2),h) for r,h in man],(520,420,54),(0,0,1),16);o=obj('man',v,f,True);o.data.materials[0]=bpy.data.materials.new('m')
shot(out+'_seats.png',(520,560,640),(60,0,250),46,(1536,1024),samples=20);shot(out+'_head.png',(-840,-2250,705),(-382,0,518),495,(1000,1100),True,24)
