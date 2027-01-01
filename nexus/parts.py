"""Pictures of the parts on a clear ground:  blender -b -t 3 -P nexus/parts.py -- [name ...]"""
import bpy,sys,os,math,json,glob
import numpy as np
sys.path.insert(0,'rides-kit/model');from clay import *
G='build/guide';mats=json.load(open(G+'/mats.json'));A=sys.argv[sys.argv.index('--')+1:];VIEW={'ride_drop_mid':(-.6,-1,.25)}
def material(k):
    m=bpy.data.materials.get(k)
    if m:return m
    m=bpy.data.materials.new(k);m.use_nodes=True;n=m.node_tree;b=n.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=.7;t=mats.get(k.replace('+','\\'));f=f"{G}/tx/{(t or '').replace(chr(92),'+')}.png"
    if t and os.path.exists(f):
        i=n.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(os.path.abspath(f));n.links.new(i.outputs[0],b.inputs['Base Color'])
        if any(w in k for w in('alpha','cloth','rope','net')):n.links.new(i.outputs[1],b.inputs['Alpha'])
        if 'neon' in k or 'bulb' in k:n.links.new(i.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=1.
    else:b.inputs['Base Color'].default_value=(.3,.27,.24,1)
    return m
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.render.film_transparent=True;S.render.image_settings.color_mode='RGBA'
for f in sorted(glob.glob(G+'/npz/*.npz')):
    name=os.path.basename(f)[:-4]
    if A and name not in A or not A and os.path.exists(f'{G}/png/{name}.png'):continue
    for o in list(bpy.data.objects):bpy.data.objects.remove(o)
    z=np.load(f);lo=np.full(3,1e9);hi=-lo
    for k in z.files:
        a=z[k].reshape(-1,5)
        if name.startswith('ride_'):a[:,2]=np.maximum(a[:,2],-14)
        P=a[:,:3];lo,hi=np.minimum(lo,P.min(0)),np.maximum(hi,P.max(0));me=bpy.data.meshes.new(k);me.from_pydata(P.tolist(),[],[(i,i+1,i+2) for i in range(0,len(P),3)]);u=me.uv_layers.new();uv=a[:,3:].copy();uv[:,1]=1-uv[:,1];u.data.foreach_set('uv',uv.ravel());o=bpy.data.objects.new(k,me);bpy.context.collection.objects.link(o);me.materials.append(material(k.split('|')[1]))
    if not len(z.files):continue
    c=(lo+hi)/2;d=np.array(VIEW.get(name,(.8,-1,.55)),float);d/=np.linalg.norm(d);side=np.cross(-d,(0,0,1));side/=np.linalg.norm(side);top=np.cross(side,-d)
    P=np.concatenate([np.array([v.co[:] for v in o.data.vertices]) for o in bpy.data.objects if o.type=='MESH']);x=(P-c)@side;y=(P-c)@top;w,h=np.ptp(x),np.ptp(y);c=c+side*(x.max()+x.min())/2+top*(y.max()+y.min())/2;W=max(w,h*4/3)*1.06
    S.view_settings.exposure=.75;shot(os.path.abspath(f'{G}/png/{name}.png'),tuple(c+d*(np.linalg.norm(hi-lo)*.8+200)),tuple(c),W,(640,480),True,20)
