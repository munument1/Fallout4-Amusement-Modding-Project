import bpy,sys,os,math,time,json
sys.dont_write_bytecode=True
D=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,D)
import numpy as np
from clay import *
import clay,head as H,ship as S,ship_frame as F
TINT=dict(wood=(.30,.25,.21),red=(.36,.20,.17),cream=(.50,.46,.38),rust=(.27,.20,.16),woody=(.30,.25,.21),carved=(.42,.33,.25),bulb=(.9,.82,.6),concrete=(.42,.41,.39),leather=(.25,.18,.13),rubber=(.10,.10,.10),eye=(.62,.55,.38),mouth=(.17,.07,.06))
GREY='grey' in sys.argv
def mat(n):
    m=bpy.data.materials.get(n) or bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];c=TINT[n];g=sum(c)/3*.5+.17;b.inputs['Base Color'].default_value=(g,g,g,1) if GREY else (*c,1);b.inputs['Roughness'].default_value=.66;return m
def put(name,M):
    m=bpy.data.meshes.new(name);m.from_pydata(M.v,[],M.f);k=sorted(set(M.m));[m.materials.append(mat(q)) for q in k];m.polygons.foreach_set('material_index',[k.index(q) for q in M.m]);m.polygons.foreach_set('use_smooth',M.s);m.update();o=bpy.data.objects.new(name,m);bpy.context.collection.objects.link(o)
    m.set_sharp_from_angle(angle=math.radians(38));return o
def paint(o,v,f):
    """red base, cream relief, dark horns and mouth, as in the drawing: decided by which stroke a face belongs to"""
    c=v[np.array([q[0] for q in f])]*.5+v[np.array([q[2] for q in f])]*.5;d=np.full(len(c),1e9);k=np.zeros(len(c),int);names=['red','cream','rust','eye','mouth']
    for key,q in H.STROKES:
        q=S.smooth(q,4);a,b=q[:-1],q[1:]
        near=np.full(len(c),1e9)
        lo,hi=(q[:,:3]-q[:,3:]).min(0)-6,(q[:,:3]+q[:,3:]).max(0)+6;w=((c*(1,1,1)>=lo)&(c<=hi)).all(1)|((c*(1,-1,1)>=lo)&(c*(1,-1,1)<=hi)).all(1)
        if not w.any():continue
        p=c[w].copy();p[:,1]=np.abs(p[:,1]);m=np.full(len(p),1e9)
        for i in range(len(a)):
            e=b[i,:3]-a[i,:3];t=np.clip((p-a[i,:3])@e/max(e@e,1e-6),0,1);m=np.minimum(m,np.linalg.norm(p-a[i,:3]-t[:,None]*e,axis=1)-(a[i,3]+(b[i,3]-a[i,3])*t))
        near[w]=m;better=(near<1.1)&(near<d);d[better]=near[better];k[better]=names.index(key)
    [o.data.materials.append(mat(n)) for n in names[1:]];o.data.materials[0]=mat('red');o.data.polygons.foreach_set('material_index',k.tolist());o.data.update()
def boat(hi):
    B=S.Mesh();B.k=S.K;[g(B,hi) for g in(S.hull,S.post,S.shields,S.arms)];B.k=1.;S.benches(B,hi);return B
def frame(hi):
    G=S.Mesh();G.k=S.K;F.frame(G,hi);F.wheel(G,hi);G.k=1.;F.landing(G,hi);return G
def build(hi=True,step=2.0):
    B=boat(hi);T=S.dragon();o=[put('boat',B)]
    v,f=H.head(step).skin();d=obj('dragon',T(v),f,True,mat('carved'));o.append(d);paint(d,np.array(v),f)
    for i,(a,b,r) in enumerate(H.teeth()):o.append(tooth('tooth%d'%i,T(a),T(b),r*S.HS,12 if hi else 6));o[-1].data.materials.clear();o[-1].data.materials.append(mat('cream'))
    for i,(p,d,u,l,w,k) in enumerate(H.leaves()):o.append(leaf('leaf%d'%i,T(p),d,u,l*S.HS,w*S.HS,3.2*S.HS*1.2));o[-1].data.materials.clear();o[-1].data.materials.append(mat('red' if k=='red' else 'cream'))
    G=frame(hi);o.append(put('frame',G));v,f=F.concrete(5. if hi else 8.).skin();o.append(obj('concrete',v*S.K,f,True,mat('concrete')));return o
if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True);out=sys.argv[sys.argv.index('--')+1];o=build();print('faces',{q.name:len(q.data.polygons) for q in o if len(q.data.polygons)>2000})
    ground=obj('ground',[(-3000,-3000,0),(3000,-3000,0),(3000,3000,0),(-3000,3000,0)],[(0,1,2,3)])
    shot(out+'_q.png',(-1000,-1330,420),(-10,0,330),42,(1536,1024),samples=20);shot(out+'_side.png',(0,-3000,350),(0,0,350),1240,(1536,1024),True,20);shot(out+'_front.png',(-3000,0,350),(0,0,350),1240,(1536,1024),True,20);shot(out+'_land.png',(760,1150,520),(0,0,300),44,(1536,1024),samples=20)
    shot(out+'_head.png',(-560,-1500,470),(-255,0,345),330,(1000,1100),True,24)
    if 'save' in sys.argv:bpy.ops.wm.save_as_mainfile(filepath=os.path.join(D,'ship_high.blend'))
