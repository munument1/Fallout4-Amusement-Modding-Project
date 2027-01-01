"""Large parts for the game: repeating materials instead of one picture stretched over everything.  Every piece gets its picture along its own
grain, and the shade in the corners goes into the vertex colours.
blender -b -P skin.py -- <sheet>[:hi] ...   -> bake/<sheet>_skin.npz"""
import bpy,sys,os,math,time
sys.dont_write_bytecode=True;D=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[D,os.path.dirname(D)]
import numpy as np
import bake as B
SPAN=dict(wood=300.,woodred=300.,woodcream=300.,red=300.,cream=300.,mustard=300.,black=240.,rust=240.,cloth=340.,gold=240.,concrete=400.,leather=200.)
#   kind in the model -> repeating material
TILE=dict(wood='wood',woody='wood',woodturn='wood',carved='woodred',rustred='rust',concretes='concrete',rubber='rust',black='black')
BOAT=dict(red='woodred',cream='woodcream')          # the hull is painted planking, not sheet metal
GRAIN={'wood','woodred','woodcream','leather'}
unit=lambda v:v/max(np.linalg.norm(v),1e-9)
def pieces(n,faces):
    p=np.arange(n)
    def root(i):
        while p[i]!=i:p[i]=p[p[i]];i=p[i]
        return i
    for q in faces:
        a=root(q[0])
        for k in q[1:]:p[root(k)]=a
    return np.array([root(q[0]) for q in faces])
def skin(sheet,hi):
    t0=time.time();o=B.make(sheet,hi);bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;m=o.modifiers.new('t','TRIANGULATE');m.keep_custom_normals=True;bpy.ops.object.modifier_apply(modifier='t');me=o.data
    n=len(me.vertices);co=np.zeros(n*3);me.vertices.foreach_get('co',co);co=co.reshape(-1,3);T=np.zeros(len(me.polygons)*3,int);me.loops.foreach_get('vertex_index',T);T=T.reshape(-1,3);mi=np.zeros(len(T),int);me.polygons.foreach_get('material_index',mi);side=np.zeros(len(T),int);me.attributes['side'].data.foreach_get('value',side)
    kind=[k.name[3:].split('.')[0] for k in me.materials];kind=[(BOAT if sheet=='boat' else TILE).get(k,TILE.get(k,k)) for k in kind];N=np.zeros(len(T)*9);me.corner_normals.foreach_get('vector',N);N=N.reshape(-1,3,3);X=co[T];F=np.cross(X[:,1]-X[:,0],X[:,2]-X[:,0]);A=np.linalg.norm(F,axis=1);F=F/np.maximum(A,1e-9)[:,None]
    if 'panel' in kind:          # painted sides, bare top
        w=mi==kind.index('panel');kind+=['red','concrete'];mi[w]=np.where(abs(F[w,2])>.5,len(kind)-1,len(kind)-2)
    _,comp=np.unique(pieces(n,T.tolist()),return_inverse=True);uv=np.zeros((len(T),3,2));Tn=np.zeros((len(T),3,3));Bn=Tn.copy();order=np.argsort(comp,kind='stable');cut=np.flatnonzero(np.diff(comp[order]))+1;rng=np.random.default_rng(11)
    for g in [h for q in np.split(order,cut) for h in [q[mi[q]==j] for j in np.unique(mi[q])]]:
        k=kind[np.bincount(mi[g]).argmax()];q=X[g].reshape(-1,3);c=(q.min(0)+q.max(0))/2;w=np.linalg.eigh(np.cov((q-q.mean(0)).T)+np.eye(3)*1e-6)[1][:,::-1].T;ext=[np.ptp(q@a) for a in w]
        if ext[0]>2.2*ext[1] or (k in GRAIN and ext[0]>1.25*ext[1]):a=w[0]
        else:a=np.array([1.,0,0]) if np.ptp(q[:,0])>=np.ptp(q[:,1]) else np.array([0,1.,0])
        big=[(A[g]*(abs(F[g]@v)>.96)).sum() for v in F[g[np.argsort(-A[g])[:6]]]];b=F[g[np.argsort(-A[g])[:6]]][int(np.argmax(big))];b=b-a*(a@b);b=unit(b) if np.linalg.norm(b)>.2 else unit(np.cross(a,[.0,.1,1.]) if abs(a[2])<.9 else np.array([1.,0,0]));e=np.cross(a,b);ax=[a,b,e]
        if k not in GRAIN and abs(a[2])>.7:ax=[b,e,a]          # paint and rust run down, so the picture stays upright
        ax=np.array(ax);dom=abs(F[g]@ax.T).argmax(1);off=rng.uniform(0,1,2)
        for d in range(3):
            s=g[dom==d]
            if not len(s):continue
            r,z=[i for i in range(3) if i!=d]
            if abs(ax[r][2])>.7 and k not in GRAIN:r,z=z,r
            u,v=ax[r],ax[z];v=v if v[2]>-.1 else -v;P=X[s]-c;uv[s]=np.stack([P@u,-(P@v)],2)/SPAN.get(k,300.)+off+d*.37
            nn=N[s];t=u-nn*(nn@u)[...,None];t/=np.maximum(np.linalg.norm(t,axis=2),1e-6)[...,None];y=-v-nn*(nn@-v)[...,None];y/=np.maximum(np.linalg.norm(y,axis=2),1e-6)[...,None];Tn[s]=t;Bn[s]=y
    for a in list(me.color_attributes):me.color_attributes.remove(a)
    ca=me.color_attributes.new('shade','BYTE_COLOR','CORNER');me.color_attributes.active_color=ca;C=bpy.context.scene;C.render.engine='CYCLES';C.cycles.device='CPU';C.cycles.samples=48;C.render.bake.use_selected_to_active=False;C.render.bake.target='VERTEX_COLORS';w=C.world or bpy.data.worlds.new('w');C.world=w;w.light_settings.distance=90.;bpy.ops.object.bake(type='AO')
    col=np.zeros(len(T)*12,'f4');ca.data.foreach_get('color',col);col=col.reshape(-1,3,4)[...,0]
    np.savez_compressed(os.path.join(D,'bake',sheet+'_skin.npz'),pos=X,uv=uv,normal=N,tangent=Tn,bitangent=Bn,side=side,kind=np.array(kind)[mi],shade=col);o.hide_render=True;print(sheet,'triangles',len(T),'pieces',len(np.unique(comp)),sorted(set(kind)),'shade',col.mean().round(2),round(time.time()-t0),'s',flush=True)
if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for k in sys.argv[sys.argv.index('--')+1:]:skin(k.split(':')[0],k.endswith(':hi'))
