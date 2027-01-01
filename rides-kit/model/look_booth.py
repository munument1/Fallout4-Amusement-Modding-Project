"""blender -b -P look_booth.py -- <out>"""
import bpy,sys,os
sys.dont_write_bytecode=True;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from stage import *
import booth as T,mono
from ship import Mesh
out=sys.argv[sys.argv.index('--')+1];bpy.ops.wm.read_factory_settings(use_empty=True)
def made(fn,*a):M=Mesh();fn(M,*a);return M
place('booth',None)
for nm,(x0,x1,z0,z1,y) in(('sign_tickets',T.SIGN),('ticket_machine',T.FRONT)):
    me=bpy.data.meshes.new(nm);me.from_pydata([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],[],[(0,1,2,3)]);me.uv_layers.new();[setattr(me.uv_layers[0].data[i],'uv',c) for i,c in enumerate(((0,0),(1,0),(1,1),(0,1)))];o=bpy.data.objects.new(nm,me);bpy.context.scene.collection.objects.link(o)
    mt=bpy.data.materials.new(nm);mt.use_nodes=True;t=mt.node_tree.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../ref',nm+'.png'));b=mt.node_tree.nodes['Principled BSDF'];mt.node_tree.links.new(t.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.7;me.materials.append(mt)
lamps(made(T.booth),None,(0,0,0));ground(-10);man(95,-20,0)
shot(out+'_a.png',(-190,-330,150),(20,0,78),42,(1100,1000),samples=26);shot(out+'_b.png',(240,260,170),(10,0,78),42,(1100,1000),samples=20)
