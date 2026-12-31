import bpy,math,json
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parent
data=json.loads((D/'scene.json').read_text())
out=D/'preview';out.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.engine='CYCLES';s.cycles.samples=3;s.cycles.use_denoising=True
s.render.threads_mode='FIXED';s.render.threads=4
s.world=bpy.data.worlds.new('Day');s.world.use_nodes=True
s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.36,.43,.52,1)
s.render.film_transparent=False
s.view_settings.view_transform='AgX'
mats=[]
for name,col in zip(['oxide','steel','oak'],[(.58,.136,.042),(.062,.085,.096),(.49,.30,.15)]):
    mat=bpy.data.materials.new(name);mat.use_nodes=True
    sh=mat.node_tree.nodes.get('Principled BSDF')
    sh.inputs['Base Color'].default_value=(*col,1)
    sh.inputs['Roughness'].default_value=.72
    sh.inputs['Metallic'].default_value=.25 if name!='oak' else 0
    mats.append(mat)
sun=bpy.data.lights.new('Key','SUN');sun.energy=3;sun.angle=.15
o=bpy.data.objects.new('Key',sun);s.collection.objects.link(o);o.rotation_euler=(.52,-.54,-.28)
cam=bpy.data.cameras.new('Camera');cam.type='ORTHO'
s.camera=bpy.data.objects.new('Camera',cam);s.collection.objects.link(s.camera)
def render(name,items,eye=(1,-1.45,1)):
    obs=[];pts=[]
    for k,loc,rot in items:
        for v,f,m in data[k]:
            mesh=bpy.data.meshes.new(k);mesh.from_pydata(v,[],f);mesh.materials.append(mats[int(m[-1])])
            obj=bpy.data.objects.new(k,mesh);s.collection.objects.link(obj)
            obj.location=loc;obj.rotation_euler.z=rot*math.pi/2;obs.append(obj)
    bpy.context.view_layer.update()
    q=Vector(eye).to_track_quat('Z','Y')
    for obj in obs:pts.extend(q.inverted()@(obj.matrix_world@v.co) for v in obj.data.vertices)
    bounds=[(min(a),max(a)) for a in zip(*pts)]
    center=Vector([(a+b)/2 for a,b in bounds]);center.z+=3000
    s.camera.location=q@center;s.camera.rotation_euler=q.to_euler();cam.clip_end=8000
    cam.ortho_scale=max(b-a for a,b in bounds[:2])*1.12
    s.render.resolution_x=s.render.resolution_y=1280 if name.startswith('assembly') else 720
    s.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True)
    for obj in obs:bpy.data.objects.remove(obj,do_unlink=True)
import sys
sys.path.insert(0,str(D))
from assembly import items
render('assembly',items,(1.25,-1,.77))
render('assembly_entry',items,(-.82,1.45,.88))
if '--revision' in sys.argv:
    render('stairs_ground',[('stairs_ground',(0,0,0),0)],(.75,-1.5,1.08))
for k in ([] if '--assembly-only' in sys.argv else data):
    if k not in ('station','support'):render(k,[(k,(0,0,0),0)],(.75,-1.5,1.08) if 'post' not in k else (1,-1,.45))

