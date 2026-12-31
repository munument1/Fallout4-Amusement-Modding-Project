"""Puts baked sheets together for a picture: place(sheet, side or None, move) -> object."""
import bpy,sys,os,math
import numpy as np
from clay import *
D=os.path.dirname(os.path.abspath(__file__))
def img(n,data):i=bpy.data.images.load(os.path.join(D,'bake',n+'.png'),check_existing=True);i.colorspace_settings.name='Non-Color' if data else 'sRGB';return i
def material(k):
    a=bpy.data.materials.get('b_'+k)
    if a:return a
    a=bpy.data.materials.new('b_'+k);a.use_nodes=True;t=a.node_tree;b=t.nodes['Principled BSDF'];q={}
    for s in('diffuse','normal','roughness','ao'):q[s]=t.nodes.new('ShaderNodeTexImage');q[s].image=img(k+'_'+s,s!='diffuse')
    x=t.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=.85;t.links.new(q['diffuse'].outputs[0],x.inputs[6]);t.links.new(q['ao'].outputs[0],x.inputs[7]);t.links.new(x.outputs[2],b.inputs['Base Color']);t.links.new(q['roughness'].outputs[0],b.inputs['Roughness'])
    c=t.nodes.new('ShaderNodeSeparateColor');d=t.nodes.new('ShaderNodeCombineColor');v=t.nodes.new('ShaderNodeMath');v.operation='SUBTRACT';v.inputs[0].default_value=1;w=t.nodes.new('ShaderNodeNormalMap');t.links.new(q['normal'].outputs[0],c.inputs[0]);t.links.new(c.outputs[0],d.inputs[0]);t.links.new(c.outputs[1],v.inputs[1]);t.links.new(v.outputs[0],d.inputs[1]);t.links.new(c.outputs[2],d.inputs[2]);t.links.new(d.outputs[0],w.inputs['Color']);t.links.new(w.outputs[0],b.inputs['Normal']);
    return a
def place(k,side=None,move=(0,0,0),turn=0.):
    z=np.load(os.path.join(D,'bake',k+'.npz'));t=z['tri'] if side is None else z['tri'][np.isin(z['side'],side)];i=t.ravel();P,U,N=z['pos'][i],z['uv'][i],z['normal'][i];c,s=math.cos(turn),math.sin(turn);R=np.array([[c,s,0],[-s,c,0],[0,0,1.]]);P=P@R+move;N=N@R;n=len(t)
    m=bpy.data.meshes.new(k);m.from_pydata(P.tolist(),[],np.arange(len(P)).reshape(-1,3).tolist());u=m.uv_layers.new(name='UVMap');u.data.foreach_set('uv',U.ravel());m.polygons.foreach_set('use_smooth',[True]*n);m.normals_split_custom_set(N.tolist());o=bpy.data.objects.new(k,m);bpy.context.collection.objects.link(o);m.materials.append(material(k));print(k,side,'triangles',n);return o
def lamps(M,side=None,move=(0,0,0),turn=0.,glow=.5):
    i=[k for k,n in enumerate(M.m) if n=='bulb' and (side is None or M.side[k] in side)];c,s=math.cos(turn),math.sin(turn);v=np.array(M.v)@np.array([[c,s,0],[-s,c,0],[0,0,1.]])+move;o=obj('bulbs',v,[M.f[k] for k in i],True);a=bpy.data.materials.get('bulb') or bpy.data.materials.new('bulb');a.use_nodes=True;b=a.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.8,.68,.45,1);b.inputs['Emission Color'].default_value=(1,.7,.35,1);b.inputs['Emission Strength'].default_value=glow;o.data.materials.clear();o.data.materials.append(a);print('bulbs',sum(len(M.f[k])-2 for k in i));return o
def ground(z=0.):g=obj('ground',[(-6000,-6000,z),(6000,-6000,z),(6000,6000,z),(-6000,6000,z)],[(0,1,2,3)]);g.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.24,.17,.12,1)
def man(x,y,z):import ship;v,f=ship.turned([(max(r,2),h) for r,h in((0,0),(9,60),(11,95),(6,104),(8,118),(0,128))],(x,y,z),(0,0,1),16);o=obj('man',v,f,True);o.data.materials[0]=bpy.data.materials.new('m');return o
