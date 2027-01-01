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
TILES=os.path.join(D,'..','..','build','rides','png')
def tile(k):
    a=bpy.data.materials.get('t_'+k)
    if a:return a
    a=bpy.data.materials.new('t_'+k);a.use_nodes=True;t=a.node_tree;b=t.nodes['Principled BSDF'];q={}
    for s in'dns':
        q[s]=t.nodes.new('ShaderNodeTexImage');i=bpy.data.images.load(os.path.abspath(os.path.join(TILES,f'tile_{k}_{s}.png')),check_existing=True);i.colorspace_settings.name='sRGB' if s=='d' else 'Non-Color';q[s].image=i
    c=t.nodes.new('ShaderNodeVertexColor');c.layer_name='shade';x=t.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1;t.links.new(q['d'].outputs[0],x.inputs[6]);t.links.new(c.outputs[0],x.inputs[7]);t.links.new(x.outputs[2],b.inputs['Base Color'])
    e=t.nodes.new('ShaderNodeSeparateColor');t.links.new(q['s'].outputs[0],e.inputs[0]);v=t.nodes.new('ShaderNodeMath');v.operation='SUBTRACT';v.inputs[0].default_value=1;t.links.new(e.outputs[1],v.inputs[1]);t.links.new(v.outputs[0],b.inputs['Roughness'])
    f=t.nodes.new('ShaderNodeSeparateColor');g=t.nodes.new('ShaderNodeCombineColor');h=t.nodes.new('ShaderNodeMath');h.operation='SUBTRACT';h.inputs[0].default_value=1;w=t.nodes.new('ShaderNodeNormalMap');t.links.new(q['n'].outputs[0],f.inputs[0]);t.links.new(f.outputs[0],g.inputs[0]);t.links.new(f.outputs[1],h.inputs[1]);t.links.new(h.outputs[0],g.inputs[1]);t.links.new(f.outputs[2],g.inputs[2]);t.links.new(g.outputs[0],w.inputs['Color']);t.links.new(w.outputs[0],b.inputs['Normal'])
    return a
def dressed(k,side,move,turn):
    z=np.load(os.path.join(D,'bake',k+'_skin.npz'));c,s=math.cos(turn),math.sin(turn);R=np.array([[c,s,0],[-s,c,0],[0,0,1.]]);halves=[((1,1,1),None),((1,-1,1),(1,2)),((-1,1,1),(2,)),((-1,-1,1),(2,))]
    for m in sorted(set(z['kind'])):
        for h,on in halves:
            w=z['kind']==m
            if side is not None:w=w&np.isin(z['side'],side)
            if on:w=w&np.isin(z['side'],on)
            if not w.any():continue
            f=-1 if np.prod(h)<0 else 1;P=(z['pos'][w]*h)[:,::f].reshape(-1,3)@R+move;N=(z['normal'][w]*h)[:,::f].reshape(-1,3)@R;U=z['uv'][w][:,::f].reshape(-1,2)*[1,-1];C=z['shade'][w][:,::f].reshape(-1);n=len(P)//3
            o=bpy.data.meshes.new(k);o.from_pydata(P.tolist(),[],np.arange(len(P)).reshape(-1,3).tolist());u=o.uv_layers.new(name='UVMap');u.data.foreach_set('uv',U.ravel());o.polygons.foreach_set('use_smooth',[True]*n);o.normals_split_custom_set(N.tolist());a=o.color_attributes.new('shade','FLOAT_COLOR','CORNER');v=np.clip(.42+.72*C**.7,0,1);a.data.foreach_set('color',np.c_[v,v,v,v*0+1].ravel());q=bpy.data.objects.new(k,o);bpy.context.collection.objects.link(q);o.materials.append(tile(m))
def place(k,side=None,move=(0,0,0),turn=0.):
    if os.path.exists(os.path.join(D,'bake',k+'_skin.npz')):return dressed(k,side,np.array(move,float),turn)
    z=np.load(os.path.join(D,'bake',k+'.npz'));t=z['tri'] if side is None else z['tri'][np.isin(z['side'],side)];i=t.ravel();P,U,N=z['pos'][i],z['uv'][i],z['normal'][i];c,s=math.cos(turn),math.sin(turn);R=np.array([[c,s,0],[-s,c,0],[0,0,1.]]);P=P@R+move;N=N@R;n=len(t)
    m=bpy.data.meshes.new(k);m.from_pydata(P.tolist(),[],np.arange(len(P)).reshape(-1,3).tolist());u=m.uv_layers.new(name='UVMap');u.data.foreach_set('uv',U.ravel());m.polygons.foreach_set('use_smooth',[True]*n);m.normals_split_custom_set(N.tolist());o=bpy.data.objects.new(k,m);bpy.context.collection.objects.link(o);m.materials.append(material(k));print(k,side,'triangles',n);return o
def half(k,side,m):
    """a baked sheet, or its mirror image"""
    z=np.load(os.path.join(D,'bake',k+'.npz'));t=z['tri'] if side is None else z['tri'][np.isin(z['side'],side)]
    if not len(t):return
    w=-1 if np.prod(m)<0 else 1;i=t[:,::w].ravel();n=len(t);e=bpy.data.meshes.new(k);e.from_pydata((z['pos'][i]*m).tolist(),[],np.arange(n*3).reshape(-1,3).tolist());u=e.uv_layers.new(name='UVMap');u.data.foreach_set('uv',z['uv'][i].ravel());e.polygons.foreach_set('use_smooth',[True]*n);e.normals_split_custom_set((z['normal'][i]*m).tolist());o=bpy.data.objects.new(k,e);bpy.context.collection.objects.link(o);e.materials.append(material(k))
def toy(move=(0,0,0),turn=0.,scale=1.,style=0):
    """Giddyup Buttercup from build/vanilla (see buttercup.py)"""
    V=os.path.join(D,'..','..','build','vanilla');c,q=math.cos(turn),math.sin(turn);R=np.array([[c,q,0],[-q,c,0],[0,0,1.]])
    a=bpy.data.materials.get('toy')
    if not a:
        a=bpy.data.materials.new('toy');a.use_nodes=True;t=a.node_tree;i=t.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(os.path.join(V,'buttercup_d.png'));b=t.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=.55;t.links.new(i.outputs[0],b.inputs['Base Color'])
    for k in(f'pose{style}','buttercup1'):
        z=np.load(os.path.join(V,k+'.npz'));i=z['tri'].ravel();n=len(z['tri']);e=bpy.data.meshes.new('toy');e.from_pydata((z['pos'][i]*scale@R+move).tolist(),[],np.arange(n*3).reshape(-1,3).tolist());u=e.uv_layers.new(name='UVMap');w=z['uv'][i].astype('f4').copy();w[:,1]=1-w[:,1];u.data.foreach_set('uv',w.ravel());e.polygons.foreach_set('use_smooth',[True]*n);e.normals_split_custom_set((z['N'][i]@R).tolist());o=bpy.data.objects.new('toy',e);bpy.context.collection.objects.link(o);e.materials.append(a)
def lamps(M,side=None,move=(0,0,0),turn=0.,glow=.5):
    i=[k for k,n in enumerate(M.m) if n=='bulb' and (side is None or M.side[k] in side)];c,s=math.cos(turn),math.sin(turn);v=np.array(M.v)@np.array([[c,s,0],[-s,c,0],[0,0,1.]])+move;o=obj('bulbs',v,[M.f[k] for k in i],True);a=bpy.data.materials.get('bulb') or bpy.data.materials.new('bulb');a.use_nodes=True;b=a.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.8,.68,.45,1);b.inputs['Emission Color'].default_value=(1,.7,.35,1);b.inputs['Emission Strength'].default_value=glow;o.data.materials.clear();o.data.materials.append(a);print('bulbs',sum(len(M.f[k])-2 for k in i));return o
def ground(z=0.):g=obj('ground',[(-6000,-6000,z),(6000,-6000,z),(6000,6000,z),(-6000,6000,z)],[(0,1,2,3)]);g.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.24,.17,.12,1)
def man(x,y,z):import ship;v,f=ship.turned([(max(r,2),h) for r,h in((0,0),(9,60),(11,95),(6,104),(8,118),(0,128))],(x,y,z),(0,0,1),16);o=obj('man',v,f,True);o.data.materials[0]=bpy.data.materials.new('m');return o
