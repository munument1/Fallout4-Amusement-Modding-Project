"""Half the triangles of Buttercup for a ride that carries many of her.  blender -b -P toy_low.py -- [ratio]"""
import bpy,sys,os,numpy as np
sys.dont_write_bytecode=True
V=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','build','vanilla');ratio=float(sys.argv[-1]);bpy.ops.wm.read_factory_settings(use_empty=True)
z=np.load(os.path.join(V,'buttercup0.npz'));t=z['tri'];_,first,weld=np.unique(z['pos'].round(3),axis=0,return_index=True,return_inverse=True);weld=weld.ravel();f=weld[t];ok=(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2]);t,f=t[ok],f[ok]
def mesh(name,P,F,uv,N):
    e=bpy.data.meshes.new(name);e.from_pydata(P.tolist(),[],F.tolist());assert len(e.polygons)==len(F);u=e.uv_layers.new(name='UVMap');u.data.foreach_set('uv',uv.astype('f4').ravel());e.polygons.foreach_set('use_smooth',[True]*len(F));e.normals_split_custom_set(N.tolist());o=bpy.data.objects.new(name,e);bpy.context.collection.objects.link(o);return o
i=t.ravel();a=mesh('high',z['pos'][first],f,z['uv'][i],z['N'][i]);b=mesh('low',z['pos'][first],f,z['uv'][i],z['N'][i]);bpy.context.view_layer.objects.active=b
m=b.modifiers.new('d','DECIMATE');m.ratio=ratio;m.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier='d')
m=b.modifiers.new('n','DATA_TRANSFER');m.object=a;m.use_loop_data=True;m.data_types_loops={'CUSTOM_NORMAL'};m.loop_mapping='POLYINTERP_NEAREST';bpy.ops.object.modifier_apply(modifier='n')
e=b.data;e.calc_tangents(uvmap='UVMap');n=len(e.loops);g=lambda src,k,w:(lambda q:(src.foreach_get(k,q),q.reshape(-1,w))[1])(np.zeros(n*w,'f4'))
vi=np.zeros(n,int);e.loops.foreach_get('vertex_index',vi);P=np.array([v.co for v in e.vertices])[vi];uv=g(e.uv_layers[0].data,'uv',2);N=g(e.loops,'normal',3);T=g(e.loops,'tangent',3);s=g(e.loops,'bitangent_sign',1)
np.savez(os.path.join(V,'buttercup_low.npz'),pos=P,uv=uv,N=N,T=T,B=np.cross(N,T)*s);k=np.sum(np.cross(P[1::3]-P[::3],P[2::3]-P[::3])*N[::3],1);print('LOW',n//3,'of',len(t),'facing out',(k>0).mean().round(3))
