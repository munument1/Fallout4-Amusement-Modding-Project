"""Blender helpers: meshes, carved leaves, teeth, and grey clay pictures."""
import bpy,math,numpy as np
from mathutils import Vector
def unit(v):v=np.array(v,float);return v/max(np.linalg.norm(v),1e-9)
def clay():
    m=bpy.data.materials.get('clay') or bpy.data.materials.new('clay');m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.36,.35,.34,1);b.inputs['Roughness'].default_value=.62;return m
def obj(name,v,f,smooth=False,mat=None):
    m=bpy.data.meshes.new(name);m.from_pydata([tuple(map(float,p)) for p in v],[],f);m.update();o=bpy.data.objects.new(name,m);bpy.context.collection.objects.link(o)
    if smooth:m.shade_smooth()
    m.materials.append(mat or clay())
    return o
def tooth(name,a,b,r,n=12):
    a,b=np.array(a,float),np.array(b,float);t=unit(b-a);u=unit(np.cross(t,[0,1,0]));w=np.cross(t,u);v=[];f=[]
    for i,(s,k) in enumerate(((0,1),(.35,.86),(.7,.5),(.93,.18))):
        c=a+(b-a)*s+u*2.2*math.sin(s*math.pi)*r/6;v+=[c+(u*math.cos(q)+w*math.sin(q))*r*k for q in np.arange(n)*math.tau/n]
    for i in range(3):f+=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for j in range(n)]
    v.append(b);f+=[(3*n+j,3*n+(j+1)%n,len(v)-1) for j in range(n)];q=np.array(v)-np.mean(v,axis=0);vol=sum(float(np.dot(q[g[0]],np.cross(q[g[i]],q[g[i+1]]))) for g in f for i in range(1,len(g)-1));return obj(name,v,f if vol>=0 else [g[::-1] for g in f],True)
def leaf(name,p,along,out,L,W,thick=3.2,nu=10,nv=6):
    """A pointed oval with a raised rib, cupped, with a real edge."""
    t=unit(along);o=unit(np.array(out)-t*np.dot(out,t));s=np.cross(t,o);v=[];f=[];p=np.array(p,float)
    for layer in(1,0):
        for i in range(nu+1):
            a=i/nu;w=W/2*math.sin(math.pi*min(1.,.16+.84*a**1.35))**.60 if a<1 else 0;lift=.07*L*a*a
            for j in range(-nv,nv+1):
                b=j/nv;h=(thick*(1-.55*abs(b)**2)+1.7*math.exp(-(b*7)**2)*(1-a*.6))*(1-.35*a) if layer else -.4
                v.append(p+t*L*a+s*w*b+o*(lift+h-1.3*W*.08*b*b))
    m=2*nv+1;k=(nu+1)*m
    for i in range(nu):
        for j in range(m-1):
            q=(i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j);f+=[q[::-1],tuple(k+x for x in q)]
        for j in(0,m-1):
            q=(i*m+j,(i+1)*m+j,k+(i+1)*m+j,k+i*m+j);f.append(q if j else q[::-1])
    f+=[(j,j+1,k+j+1,k+j) for j in range(m-1)];b=[tuple(c) for c in v];q=np.array(b)-np.mean(b,axis=0);vol=sum(float(np.dot(q[g[0]],np.cross(q[g[i]],q[g[i+1]]))) for g in f for i in(1,2));return obj(name,v,f if vol>=0 else [g[::-1] for g in f],True)
def shot(path,eye,to,width,size,ortho=False,samples=24,light=True):
    S=bpy.context.scene
    for o in [o for o in S.objects if o.name.startswith('_')]:bpy.data.objects.remove(o)
    c=bpy.data.cameras.new('_cam');o=bpy.data.objects.new('_cam',c);S.collection.objects.link(o);o.location=eye;o.rotation_euler=(Vector(to)-Vector(eye)).to_track_quat('-Z','Y').to_euler();c.clip_end=20000
    if ortho:c.type='ORTHO';c.ortho_scale=width*(max(size)/size[0] if size[1]>size[0] else 1)
    else:c.lens_unit='FOV';c.angle=math.radians(width)
    d=Vector(to)-Vector(eye);side=d.cross(Vector((0,0,1))).normalized()
    for n,v,e in(('_key',-d.normalized()*.6-side*.8+Vector((0,0,1.0)),3.2),('_rim',d.normalized()*.5+side*.9+Vector((0,0,.5)),1.3)):
        l=bpy.data.lights.new(n,'SUN');l.energy=e*.62;l.angle=.15;q=bpy.data.objects.new(n,l);S.collection.objects.link(q);q.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler()
    S.camera=o;S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=samples;S.cycles.use_denoising=True;S.render.resolution_x,S.render.resolution_y=size;S.view_settings.view_transform='Standard'
    if not S.world:S.world=bpy.data.worlds.new('w')
    S.world.use_nodes=True;S.world.node_tree.nodes['Background'].inputs[0].default_value=(.55,.57,.6,1);S.world.node_tree.nodes['Background'].inputs[1].default_value=.35
    S.render.filepath=path;bpy.ops.render.render(write_still=True)
