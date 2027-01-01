"""High poly -> low poly: three sheets (boat, dragon, frame), each with colour, normal, shade and roughness baked for its own parts.
blender -b -P bake.py -- [size] [sheet ...]"""
import bpy,sys,os,math,time
sys.dont_write_bytecode=True
D=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,D)
import numpy as np
import clay as Q,head as H,ship as S,ship_frame as F,build_high as B
arg=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv and __name__=='__main__' else [];SIZE=int(arg[0]) if arg else 1024;WANT=arg[1:] or ['boat','dragon','frame']
#        picture, GU per repeat, turn of the grain, roughness, bump
SOFT=dict(d=14.,lo=.02,hi=.42)          # reach of the dirt in the hollows, and the shades between which it fades
KIND=dict(wood=('wood',150,0,.82,.9),woody=('wood',150,90,.82,.9),red=('red',190,0,.52,.5),cream=('cream',170,0,.55,.45),mustard=('cream',170,0,.55,.45),black=('rust',120,0,.74,.8),rust=('rust',120,0,.74,.8),carved=('carved',150,90,.66,.7),rubber=(None,(.055,.052,.05),0,.86,0),bulb=(None,(.80,.70,.48),0,.25,0),eye=(None,(.58,.46,.22),0,.35,0),mouth=('carved',110,0,.6,.5),woodcream=('cream',120,90,.62,.4),woodred=('carved',150,90,.62,.7),concrete=('concrete',300,0,.9,.8),concretes=('concrete',200,0,.9,.6),panel=('concrete',300,0,.9,.8),leather=('leather',95,0,.60,.6),rustred=('rust',120,0,.74,.8),cloth=('red',130,0,.93,.55),gold=(None,(.36,.235,.085),0,.44,0),gilded=('cream',120,0,.6,.45),horse=('cream',150,0,.55,.45),mane=('carved',110,0,.62,.6),woodturn=('wood',150,0,.82,.9))
def surface(n):
    """the picture projected from three sides, paint worn off along the edges, dirt in the hollows"""
    m=bpy.data.materials.get('hi_'+n)
    if m:return m
    pic,size,turn,rough,bump=KIND[n];m=bpy.data.materials.new('hi_'+n);m.use_nodes=True;t=m.node_tree;N=t.nodes;L=t.links;b=N['Principled BSDF'];b.inputs['Roughness'].default_value=rough
    co=N.new('ShaderNodeTexCoord')
    def image(f,scale,turn=0,off=0):
        p=N.new('ShaderNodeMapping');p.inputs['Scale'].default_value=(1/scale,)*3;p.inputs['Location'].default_value=(off,off*.7,off*.3)
        if turn:p.inputs['Rotation'].default_value=(math.pi/2 if n!='woody' else 0,math.pi/2 if n!='woody' else 0,math.pi/2 if n=='woody' else 0)
        L.new(co.outputs['Object'],p.inputs[0]);i=N.new('ShaderNodeTexImage');i.image=bpy.data.images.load(os.path.join(D,'tex',f+'.png'),check_existing=True);i.projection='BOX';i.projection_blend=.25;L.new(p.outputs[0],i.inputs[0]);return i
    if pic is None:base=N.new('ShaderNodeRGB');base.outputs[0].default_value=(*size,1);col=base.outputs[0]
    else:
        i=image(pic,size,turn);col=i.outputs[0];bw=N.new('ShaderNodeRGBToBW');L.new(col,bw.inputs[0]);u=N.new('ShaderNodeBump');u.inputs['Strength'].default_value=bump;u.inputs['Distance'].default_value=.9;L.new(bw.outputs[0],u.inputs['Height']);L.new(u.outputs[0],b.inputs['Normal'])
    def mix(a,c,f):
        x=N.new('ShaderNodeMix');x.data_type='RGBA';L.new(f,x.inputs[0]);L.new(a,x.inputs[6]);L.new(c,x.inputs[7]);return x.outputs[2]
    def ramp(v,a,z):
        x=N.new('ShaderNodeMapRange');x.inputs[1].default_value=a;x.inputs[2].default_value=z;L.new(v,x.inputs[0]);return x.outputs[0]
    def times(a,c):
        x=N.new('ShaderNodeMath');x.operation='MULTIPLY';L.new(a,x.inputs[0]);L.new(c,x.inputs[1]);return x.outputs[0]
    def half(v):
        x=N.new('ShaderNodeValue');x.outputs[0].default_value=v;return x.outputs[0]
    noise=N.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=.21;noise.inputs['Detail'].default_value=7;L.new(co.outputs['Object'],noise.inputs[0])
    if n in('gold','gilded','horse','red','cream','woodcream','woodred','carved','mouth','woody','wood'):
        under=image('rust' if n in('red','cream','gold') else 'wood',130,90 if n[:4]=='wood' or n=='carved' else 0,.37).outputs[0]
        bev=N.new('ShaderNodeBevel');bev.inputs['Radius'].default_value=1.6;bev.samples=6;geo=N.new('ShaderNodeNewGeometry');dot=N.new('ShaderNodeVectorMath');dot.operation='DOT_PRODUCT';L.new(bev.outputs[0],dot.inputs[0]);L.new(geo.outputs['Normal'],dot.inputs[1])
        edge=ramp(dot.outputs['Value'],*((.985,.86) if n not in('woodcream','gilded','horse') else (.93,.72)));wear=times(edge,ramp(noise.outputs[0],.40,.52));col=mix(col,under,wear)
        if n[:4]=='wood' and n not in('wood','woody'):col=mix(col,under,ramp(noise.outputs[0],.60,.625))
    if n in('gilded',):          # gilt on what stands proud of the board
        pt=N.new('ShaderNodeNewGeometry');gilt=N.new('ShaderNodeRGB');gilt.outputs[0].default_value=(.40,.26,.095,1);ps=N.new('ShaderNodeSeparateXYZ');L.new(co.outputs['Object'],ps.inputs[0]);col=mix(col,gilt.outputs[0],times(ramp(ps.outputs[1],126.2,128.4),ramp(noise.outputs[0],.66,.5)))
    if n=='leather':          # the hide in the picture is nearly black: lift it to a worn brown
        g=N.new('ShaderNodeGamma');g.inputs[1].default_value=.62;L.new(col,g.inputs[0]);col=g.outputs[0];wear=N.new('ShaderNodeRGB');wear.outputs[0].default_value=(.23,.13,.075,1);col=mix(col,wear.outputs[0],times(ramp(noise.outputs[0],.52,.66),half(.55)))
    if n=='panel':          # red and cream panels, peeling off the concrete; the top and the steps stay bare
        def rough_noise(scale,detail,off):
            q=N.new('ShaderNodeTexNoise');q.inputs['Scale'].default_value=scale;q.inputs['Detail'].default_value=detail;p=N.new('ShaderNodeMapping');p.inputs['Location'].default_value=(off,)*3;L.new(co.outputs['Object'],p.inputs[0]);L.new(p.outputs[0],q.inputs[0]);return q.outputs[0]
        x=N.new('ShaderNodeSeparateXYZ');L.new(co.outputs['Object'],x.inputs[0]);g=N.new('ShaderNodeNewGeometry');h=N.new('ShaderNodeSeparateXYZ');L.new(g.outputs['Normal'],h.inputs[0]);up=N.new('ShaderNodeMath');up.operation='ABSOLUTE';L.new(h.outputs[2],up.inputs[0])
        paint=mix(image('red',190).outputs[0],image('cream',170).outputs[0],ramp(rough_noise(.011,3,40),.50,.515));m1=ramp(rough_noise(.030,8,90),.405,.425);m2=times(ramp(up.outputs[0],.5,.3),ramp(x.outputs[1],-238.5,-236.5));m3=ramp(x.outputs[2],-6,16);col=mix(col,paint,times(times(m1,m2),m3))
    ao=N.new('ShaderNodeAmbientOcclusion');ao.samples=6;ao.inputs['Distance'].default_value=SOFT['d'];grime=N.new('ShaderNodeRGB');grime.outputs[0].default_value=(.075,.052,.036,1);col=mix(grime.outputs[0],col,ramp(ao.outputs['AO'],SOFT['lo'],SOFT['hi']))
    L.new(col,b.inputs['Base Color']);return m
def objects(name,M,keep):
    """a Blender object from the wanted sides of a Mesh"""
    idx=[i for i,k in enumerate(M.side) if k in keep and M.m[i]!='bulb'];used=sorted({j for i in idx for j in M.f[i]});at={j:k for k,j in enumerate(used)};me=bpy.data.meshes.new(name);me.from_pydata([M.v[j] for j in used],[],[[at[j] for j in M.f[i]] for i in idx]);o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o)
    k=sorted({M.m[i] for i in idx});[me.materials.append(surface(q)) for q in k];me.polygons.foreach_set('material_index',[k.index(M.m[i]) for i in idx]);me.polygons.foreach_set('use_smooth',[True]*len(idx));me.set_sharp_from_angle(angle=math.radians(38));a=me.attributes.new('side','INT','FACE');a.data.foreach_set('value',[M.side[i] for i in idx]);me.update();return o
def join(name,L):
    bpy.ops.object.select_all(action='DESELECT');[o.select_set(True) for o in L];bpy.context.view_layer.objects.active=L[0]
    if len(L)>1:bpy.ops.object.join()
    o=bpy.context.object;o.name=name;return o
def tag(o,side):
    a=o.data.attributes.get('side') or o.data.attributes.new('side','INT','FACE');a.data.foreach_set('value',[side]*len(o.data.polygons));return o
def plain(M,fn,hi):[g(M,hi) for g in fn];return M
def dragon(hi):
    T=S.dragon();v,f=H.head(2. if hi else 2.6).skin();v=np.array(v)
    if hi:
        o=Q.obj('hd',T(v),f,True,surface('woodred'));B.paint(o,v,f);[o.data.materials.__setitem__(i,surface(k)) for i,k in enumerate(('woodred','woodcream','rust','eye','mouth'))];L=[tag(o,1)]
    else:
        o=Q.obj('ld',T(v),f,True);bpy.context.view_layer.objects.active=o;o.select_set(True);import bmesh;b=bmesh.new();b.from_mesh(o.data);bmesh.ops.bisect_plane(b,geom=b.verts[:]+b.edges[:]+b.faces[:],plane_co=(0,0,0),plane_no=(0,1,0),clear_inner=True);b.to_mesh(o.data);b.free()
        m=o.modifiers.new('d','DECIMATE');m.ratio=6000/max(1,sum(len(p.vertices)-2 for p in o.data.polygons));bpy.ops.object.modifier_apply(modifier='d')
        for p in o.data.vertices:
            if abs(p.co.y)<.4:p.co.y=0
        o.data.shade_smooth();L=[tag(o,1)]
    n=0
    for a,b,r in H.teeth():
        if a[1]>0:q=Q.tooth('t%d'%n,T(a),T(b),r*S.HS,12 if hi else 5);q.data.materials.clear();q.data.materials.append(surface('woodcream'));L.append(tag(q,1));n+=1
    for p,d,u,l,w,k in H.leaves():
        if p[1]<-1:continue
        q=Q.leaf('l%d'%n,T(p),d,u,l*S.HS,w*S.HS,3.2*S.HS*1.2,*((10,6) if hi else (5,1)));q.data.materials.clear();q.data.materials.append(surface('woodred' if k=='red' else 'woodcream'));L.append(tag(q,1 if p[1]>1 else 0));n+=1
    return join('dragon_hi' if hi else 'dragon',L)
def make(sheet,hi):
    n=sheet+('_hi' if hi else '')
    if sheet=='dragon':return dragon(hi)
    if sheet[:4]=='drop':import drop;return join(n,drop.objects(sheet,hi))
    if sheet[:4]=='ferr':import ferris;return join(n,ferris.objects(sheet,hi))
    if sheet[:3]=='cw_':import coasterwheel;return join(n,coasterwheel.objects(sheet,hi))
    if sheet=='booth':import booth;return join(n,booth.objects(sheet,hi))
    if sheet[:4]=='mono':import mono;return join(n,mono.objects(sheet,hi))
    if sheet[:4]=='caro':import carousel;return join(n,carousel.objects(sheet,hi))
    return objects(n,(B.boat if sheet=='boat' else B.frame)(hi),(0,1,2))
def mend(path,kind):
    """where no ray met the high model the baker leaves pure black: fill it from the nearest good pixels"""
    im=bpy.data.images.load(path,check_existing=False);n=im.size[0];a=np.zeros(n*n*4,'f4');im.pixels.foreach_get(a);a=a.reshape(n,n,4);ok=a[...,:3].max(2)>(.004 if kind!='AO' else .02);c=a[...,:3]*ok[...,None];w=ok.astype('f4');L=[(c,w)]
    while L[-1][1].shape[0]>2:
        c,w=L[-1];m=c.shape[0]//2;L.append((c.reshape(m,2,m,2,3).sum((1,3)),w.reshape(m,2,m,2).sum((1,3))));q=np.maximum(L[-1][1],1e-6);L[-1]=(L[-1][0]/q[...,None]*(L[-1][1]>0)[...,None],(L[-1][1]>0).astype('f4'))
    f=L[-1][0]
    for c,w in L[-2::-1]:f=np.where((w>0)[...,None],c,f.repeat(2,0).repeat(2,1))
    if kind=='NORMAL':v=f*2-1;v/=np.maximum(np.linalg.norm(v,axis=2,keepdims=True),1e-6);f=v*.5+.5
    a[...,:3]=f;a[...,3]=1;im.pixels.foreach_set(a.ravel());im.filepath_raw=path;im.file_format='PNG';im.save();bpy.data.images.remove(im)
def bake(sheet):
    if sheet in('caro_horse','ferris_car','drop_car'):SOFT.update(d=6.,lo=-.45,hi=.35)          # parts that touch each other: no black rims
    t0=time.time();lo=make(sheet,False);hi=make(sheet,True);bpy.ops.object.select_all(action='DESELECT');lo.select_set(True);bpy.context.view_layer.objects.active=lo
    m=lo.modifiers.new('t','TRIANGULATE');m.keep_custom_normals=True;bpy.ops.object.modifier_apply(modifier='t')
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(62),island_margin=.0016,area_weight=.2,correct_aspect=True,scale_to_bounds=False)
    bpy.ops.uv.select_all(action='SELECT');bpy.ops.uv.average_islands_scale();bpy.ops.uv.pack_islands(rotate=True,margin=.0018);bpy.ops.object.mode_set(mode='OBJECT')
    m=bpy.data.materials.new('lo_'+sheet);m.use_nodes=True;lo.data.materials.clear();lo.data.materials.append(m);lo.data.polygons.foreach_set('material_index',[0]*len(lo.data.polygons));node=m.node_tree.nodes.new('ShaderNodeTexImage');m.node_tree.nodes.active=node
    C=bpy.context.scene;C.render.engine='CYCLES';C.cycles.device='CPU';C.render.bake.use_selected_to_active=True;C.render.bake.cage_extrusion=dict(dragon=3.,ferris_car=2.6,ferris_wheel=3.,ferris_frame=3.4,caro_horse=2.6,caro_top=3.,caro_base=3.4,drop_car=2.4,drop_tower=3.,drop_base=3.6).get(sheet,4.4);C.render.bake.max_ray_distance=10. if sheet!='dragon' else 8.;C.render.bake.margin=8
    hi.select_set(True);bpy.context.view_layer.objects.active=lo;print(sheet,'low',sum(len(p.vertices)-2 for p in lo.data.polygons),'high',sum(len(p.vertices)-2 for p in hi.data.polygons),flush=True)
    for kind,s,kw in(('NORMAL',4,dict(normal_space='TANGENT',normal_r='POS_X',normal_g='NEG_Y',normal_b='POS_Z')),('DIFFUSE',10,dict(pass_filter={'COLOR'})),('ROUGHNESS',1,{}),('AO',24,{})):
        im=bpy.data.images.new(sheet+kind,SIZE,SIZE,float_buffer=False,is_data=kind!='DIFFUSE');im.generated_color=(.5,.5,1,1) if kind=='NORMAL' else (.2,.17,.14,1);node.image=im;C.cycles.samples=s;C.cycles.use_denoising=False;bpy.ops.object.bake(type=kind,**kw);im.filepath_raw=os.path.join(D,'bake',sheet+'_'+kind.lower()+'.png');im.file_format='PNG';im.save();mend(im.filepath_raw,kind);print(sheet,kind,round(time.time()-t0),'s',flush=True)
    # corners for the game model
    me=lo.data;me.calc_loop_triangles();me.calc_tangents();n=len(me.loops);co=np.zeros(len(me.vertices)*3);me.vertices.foreach_get('co',co);vi=np.zeros(n,int);me.loops.foreach_get('vertex_index',vi);uv=np.zeros(n*2);me.uv_layers.active.data.foreach_get('uv',uv);no=np.zeros(n*3);me.loops.foreach_get('normal',no);ta=np.zeros(n*3);me.loops.foreach_get('tangent',ta);sg=np.zeros(n);me.loops.foreach_get('bitangent_sign',sg)
    tr=np.zeros(len(me.loop_triangles)*3,int);me.loop_triangles.foreach_get('loops',tr);pi=np.zeros(len(me.loop_triangles),int);me.loop_triangles.foreach_get('polygon_index',pi);sd=np.zeros(len(me.polygons),int);me.attributes['side'].data.foreach_get('value',sd)
    np.savez_compressed(os.path.join(D,'bake',sheet+'.npz'),pos=co.reshape(-1,3)[vi],uv=uv.reshape(-1,2),normal=no.reshape(-1,3),tangent=ta.reshape(-1,3),sign=sg,tri=tr.reshape(-1,3),side=sd[pi]);lo.hide_render=hi.hide_render=True
if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for k in WANT:bake(k)
