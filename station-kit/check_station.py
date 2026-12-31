"""Read the delivered files. Check rigid joins, Havok data and overhead clearance in GU."""
import sys
sys.dont_write_bytecode=True
from build_station import *
def load(k):return json.loads((D/(k+'.json')).read_text())
parts=load('parts');ext=load('station_ports');walk=load('walk')
assert ext==external()
assert set(parts)==set(walk)=={f.stem for f in (D/'out').glob('*.nif')}
hits={'station':np.array(boxes('station'))};ports=[];verified=set()
def vector(q):
    w,x,y,z=q
    assert abs(np.linalg.norm(q)-1)<1e-6
    return np.array([1-2*(y*y+z*z),2*(x*y+z*w),2*(x*z-y*w)])
def record(k,p):
    d=vector(p['wxyz']);assert np.allclose(d,p['direction'],atol=1e-6)
    assert p['parent']==node and p['name'][8:] in ('Deck','Leg','Stair','Pole','Step')
    ports.append((k,p['name'],np.array(p['pos']),d))
for k,rows in ext.items():
    for p in rows:record(k,p)
    if k=='station':continue
    pack=hk.Pack(nif.Nif(A.get(V.P+k+'.nif')).b[3])
    a,_,c=pack.vir[1]
    if pack.cn[c]=='hknpConvexPolytopeShape':
        v=np.frombuffer(pack.d,'<f4',32,a+80).reshape(-1,4)[:,:3]
        r=struct.unpack_from('<f',pack.d,a+20)[0]
        lo,hi=(v.min(0)-r)*havok.S,(v.max(0)+r)*havok.S
    else:
        off=next(i for i,_,j in pack.vir if pack.cn[j]=='hknpCompressedMeshShapeData')
        lo,hi=np.frombuffer(pack.d,'<f4',8,off+32).reshape(2,4)[:,:3]*havok.S
    assert abs(lo[2]-p['pos'][2])<2
    hits[k]=np.array([havok.hexa([*np.array([lo,hi]).T.flat])])
    print(k,'mesh, collision bottom',p['pos'][2],round(float(lo[2]),4))
def u(b,i):return struct.unpack_from('<I',b,i)[0]
for k,info in parts.items():
    n=nif.Nif((D/'out'/(k+'.nif')).read_bytes())
    root=n.b[0];assert n.types[0]=='NiNode' and u(root,4)==2 and u(root,12)==2
    kids=struct.unpack_from('<%dI'%u(root,80),root,84)
    assert n.types[2]=='BSConnectPoint::Parents' and n.str[u(n.b[2],0)]=='CPA'
    assert any(n.types[i]=='NiNode' and u(n.b[i],0)<len(n.str) and n.str[u(n.b[i],0)]==node for i in kids)
    rows=nif.points(n.b[2]);assert len(rows)==len(info['ports'])
    for row,p in zip(rows,info['ports']):
        assert row[:2]==(p['parent'],p['name']) and np.allclose(row[2:],[*p['wxyz'],*p['pos'],1],atol=1e-6,rtol=0)
        if row[1]!='P-WS-Origin':record(k,dict(p,wxyz=row[2:6],pos=row[6:9]))
    hits[k]=np.array(info['collision'])
    j=tri=0
    for i in kids:
        if n.types[i]=='NiNode' and u(n.b[i],0)==0xffffffff:
            assert u(n.b[i],68)==i+1 and n.types[i+1]=='bhkNPCollisionObject'
            assert u(n.b[i+1],0)==i and u(n.b[i+1],6)==i+2
            assert n.types[i+2]=='bhkPhysicsSystem' and n.b[i+2]==havok.system(donor,[hits[k][j]],CRC)
            j+=1
        if n.types[i]!='BSTriShape':continue
        m=K.unpack(n.b[i]);assert m['tri'].max()<len(m['vert'])
        tri+=len(m['tri']);sh=u(n.b[i],m['head']-8)
        assert n.types[sh]=='BSLightingShaderProperty' and n.types[u(n.b[sh],40)]=='BSShaderTextureSet'
        path=n.str[u(n.b[sh],4)].lower()
        assert path in materials and A.get(path)[:4]==b'BGSM'
        verified.add(path)
    assert j==len(hits[k]) and 0<tri==info['tri']<=6000
    print(k,tri,'triangles,',j,'convexes,',len(rows),'CPA entries')
def overlap(a,b):
    # AABB rejection is conservative, including sloping railings.
    candidates=np.argwhere((np.minimum(a.max(1)[:,None],b.max(1))-np.maximum(a.min(1)[:,None],b.min(1))>1e-5).all(2))
    def axes(h):
        edges=h[[1,3,2]]-h[0]
        return edges,np.cross(edges,np.roll(edges,1,axis=0))
    for i,j in candidates:
        x,y=a[i],b[j]
        ex,nx=axes(x);ey,ny=axes(y)
        directions=np.vstack([nx,ny,np.cross(ex[:,None],ey).reshape(-1,3)])
        directions=directions[np.linalg.norm(directions,axis=1)>1e-7]
        u=x@directions.T;v=y@directions.T
        if np.all(np.minimum(u.max(0),v.max(0))-np.maximum(u.min(0),v.min(0))>1e-6):
            return [(i,j)]
    return []
counts={};err=angle=0;tests=0
for i,(ka,kind,a,d) in enumerate(ports):
    for kb,label,b,e in ports[i:]:
        if label!=kind or ka in ext and kb in ext:continue
        # Both tower and ground expose a socket for the back of the landing.
        if kind=='P-P1NRC-Step' and d[1]*e[1]>0:
            bad=overlap(hits[ka],hits[kb]@np.diag([-1,-1,1])+a-[-b[0],-b[1],b[2]])
            print('non-design Step rotation',ka,kb,'overlap',bool(bad))
            continue
        if abs(d[2])+abs(e[2])>.5:
            if d[2]*e[2]>-.99:continue
            R=np.eye(3)
        else:
            co=round(-d@e);si=round(d[0]*e[1]-d[1]*e[0])
            R=np.array([[co,-si,0],[si,co,0],[0,0,1]])
        delta=a-R@b
        err=max(err,np.linalg.norm(R@b+delta-a));angle=max(angle,np.linalg.norm(d+R@e))
        h=hits[kb]@R.T+delta
        bad=overlap(hits[ka],h)
        assert not len(bad),(ka,kb,a,b,bad)
        counts[kind]=counts.get(kind,0)+1;tests+=len(h)*len(hits[ka])
assert err<=.01 and angle<1e-5
print('pairs',counts,'max GU error',err,'opposed vector residual',angle,'AABB comparisons',tests,'overlaps 0')
U,G,L,R='stairs_u','stairs_ground','stair_landing','deck_rail'
def point(k,kind,d):
    (v,)= [a for name,label,a,e in ports if name==k and label=='P-P1NRC-'+kind and np.allclose(e,d,atol=1e-6)]
    return v
back=[0,-1,0]
assert np.array_equal(point(U,'Deck',back),point(U,'Step',back))
assert np.array_equal(point(L,'Step',Y),[128,0,0])
assert np.array_equal(point(L,'Deck',back),[128,-128,0])
assert np.array_equal(point(R,'Deck',Y),[128,0,0])
assert [len(walk[k]) for k in (G,U,L,R)]==[1,3,1,0]
assert len(hits[L])==3 and counts['P-P1NRC-Step']==2
# In tower coordinates the collision planes are constant in X and affine in Y.
def line(v,y):
    return np.interp(y,[v[:,1].min(),v[:,1].max()],[v[v[:,1].argmin(),2],v[v[:,1].argmax(),2]])
def clearance(w,obstacles):
    x,y,z=w.min(0);X,Y,H=w.max(0)
    result=math.inf
    for h in obstacles:
        a,b,c=h.min(0);aa,bb,cc=h.max(0)
        if min(aa,X)<=max(a,x):continue
        ys=[max(y,b),min(Y,bb)]
        if ys[0]>=ys[1]:continue
        floor=line(w,ys)
        if max(line(h[[6,3]],ys)-floor)<.01:continue
        gap=min(line(h[[7,5]],ys)-floor)
        assert gap>=140,(w,h,gap)
        result=min(result,gap)
    return result
for k in (U,G,L,'platform_stairs','platform'):
    for w in np.array(walk[k]):
        x,y,z=w.min(0);X,y1,H=w.max(0)
        assert X-x>=112 and H-z<=128
        assert np.allclose(w[:,2],line(w,w[:,1]))
        assert any(np.allclose(line(h[[6,3]], [y,y1]),line(w,[y,y1])) and h[:,1].min()<=y and h[:,1].max()>=y1 and h[:,0].min()<=x and h[:,0].max()>=X for h in hits[k])
for floors in (1,2,5):
    pieces=[]
    def add(k,t):
        h=hits[k]+t
        for other,b in pieces:assert not overlap(h,b),(k,t,other)
        pieces.append((k,h))
        return np.array(walk[k])+t if walk[k] else []
    ground,=add(G,np.zeros(3))
    assert np.array_equal(ground[0],[8,-320,-110])
    # Stack Stair ports first, with no landings present.
    at=point(G,'Stair',Z);levels=[];towers=[]
    sockets=[point(G,'Step',back)]
    for i in range(floors):
        offset=at-point(U,'Stair',[0,0,-1])
        towers.append(add(U,offset))
        at=offset+point(U,'Stair',Z)
        sockets.append(offset+point(U,'Step',back))
        assert np.array_equal(at,sockets[-1]) and np.array_equal(at,[128,0,256*(i+1)])
        levels.append(int(at[2]))
    pads=[]
    for i,a in enumerate(sockets):
        t=a-point(L,'Step',Y)
        assert np.array_equal(t,[0,0,256*i])
        pads.append(add(L,t)[0])
        if 0<i<floors:add(R,t+point(L,'Deck',back)-point(R,'Deck',Y))
    # The ground guards close the right lane. All other turns use both lanes.
    pads[0][:,0]=np.minimum(pads[0][:,0],120)
    route=[ground,pads[0]]
    joins=[(ground,1,pads[0],0)]
    for i,(up,down,mid) in enumerate(towers):
        route.extend([up,mid,down,pads[i+1]])
        joins.extend([(pads[i],1,up,0),(up,1,mid,0),(mid,0,down,1),(down,0,pads[i+1],1)])
        for turn in (mid,pads[i+1]):
            assert np.ptp(turn[:,1])>=112 and np.ptp(turn[:,2])==0
    obstacles=np.vstack([h for _,h in pieces])
    head=min(clearance(w,obstacles) for w in route)
    widths=[];gaps=[];steps=[]
    for a,i,b,j in joins:
        y=[a[:,1].min(),a[:,1].max()][i]
        q=[b[:,1].min(),b[:,1].max()][j]
        x=max(a[:,0].min(),b[:,0].min());X=min(a[:,0].max(),b[:,0].max())
        widths.append(X-x);gaps.append(abs(y-q));steps.append(abs(line(a,y)-line(b,q)))
        assert X-x>=112 and abs(y-q)<=6 and steps[-1]==0
        # Also test the air over the seam itself.
        z=line(a,y)
        head=min(head,clearance(np.array([[x,y,z],[X,q,z]]),obstacles))
    print(floors,'floors Stair alone OK',levels,'joints',len(joins),'width',min(widths),'max gap',max(gaps),'max rise',max(steps),'headroom',head,'overlaps 0')
print('platform_stairs ramp headroom',clearance(np.array(walk['platform_stairs'][1]),hits['platform_stairs']))
assert np.allclose(np.array(walk['platform'])[0].min(0),[83,3,0])
assert np.allclose(np.array(walk['platform'])[0].max(0),[333,509,0])


from assembly import items
placed=[]
for name,at,angle in items:
    rot=np.linalg.matrix_power(np.array([[0,-1,0],[1,0,0],[0,0,1]]),angle)
    h=hits[PIPE[0] if name=='support' else name]@rot.T+at
    for other,b in placed:
        bad=overlap(h,b)
        assert not bad,(name,at,other,bad)
    placed.append((name,h))
print('assembly',len(placed),'parts, overlaps 0')
for k in ('platform','platform_stairs'):
    v=np.array(walk[k][0])
    assert (v.min(0)<=[130,256,0]).all() and (v.max(0)>=[130,256,0]).all()
for k in (G,U,'platform_stairs'):
    for f in np.array(walk[k]):
        assert np.ptp(f[:,2])/8<=16
for i,z in [(0,0),(1,256)]:
    a=np.array(walk[U][i]);b=np.array(walk['platform'][0])
    assert a[0,2]==z and a[0,1]+b[:,1].min()==6
    assert a[-1,2]==walk[U][2][0][2]
# Top pad to the outer edge of the platform in assembly coordinates.
pad=np.array(walk[L][0])@np.array([[0,-1,0],[1,0,0],[0,0,1]])+[464,384,768]
deck_face=np.array(walk['platform'][0])+[0,0,768]
assert pad[:,0].min()-deck_face[:,0].max()==6 and np.all(pad[:,2]==deck_face[0,2])
assert pad[:,1].min()>=deck_face[:,1].min() and pad[:,1].max()<=deck_face[:,1].max()
assert np.ptp(pad[:,1])>=112
print('deck joints 6 GU, drop point OK, max step 16 GU')
print('BGSM',len(verified),'NIF',len(parts),'PASS')
