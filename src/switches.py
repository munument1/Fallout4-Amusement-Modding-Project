"""Power switches that hang on a rail: the game's own switch box with our bracket, our joint for the rail and the joints of the game's conduits."""
import struct,math,numpy as np
KIND=dict(switch_on=('Rail Switch: On','레일 스위치: 켜기',0,6),switch_off=('Rail Switch: Off','레일 스위치: 끄기',1,4),switch_blink=('Rail Switch: Timed','레일 스위치: 시간제',2,7),rail_stop=('Photo Camera Stop','레일 정지 카메라',3,7))      # name, Korean name, what it does, colour of its plate
RAIL,MONO=(17.,-46.),(59.,-34.)      # where it hangs: beside and below the middle of a coaster rail, of a monorail track
def rows(frame,length,at,places=(.25,.75)):
    """the joints under a rail, on both sides, clear of the middle where the support hangs"""
    out=[]
    for u in places:
        p,A=frame(u)
        for s in(-1,1):
            q=p+A@np.array([s*at[0],0,at[1]]);d=A@np.array([s,0,0.]);a=math.atan2(d[1],d[0])/2;out.append(('WorkshopConnectPoints','P-P1NRC-Wire',math.cos(a),0.,0.,math.sin(a),*q,1.))
    return out
def model(k,Q,nif,raw):
    S=struct.pack;n=nif.Nif(raw);p=Q.Part(k);c=KIND[k][3]
    p.box(-15.5,15.5,.2,2.4,-21,21,c);p.box(-3.5,3.5,2.4,15,9,15);p.box(-9,9,12,16,4,20)
    root=n.b[0];e=struct.unpack_from('<I',root,4)[0];q=8+4*e+64;w=struct.unpack_from('<I',root,q)[0];kids=list(struct.unpack_from(f'<{w}i',root,q+4));verts=[]
    def add(t,b):n.types.append(t);n.b.append(b);return len(n.b)-1
    def string(s):n.str.append(s);return len(n.str)-1
    kids.append(add('NiNode',S('<iIiI',string('WorkshopConnectPoints'),0,-1,0xe)+S('<3f9ffiI',0,0,0,1,0,0,0,1,0,0,0,1,1.,-1,0)))
    tri=Q.shapes(p,nif.Nif(Q.base),add,n.b.__setitem__,string,kids,verts);n.b[0]=root[:q]+S(f'<I{len(kids)}i',len(kids),*kids)
    h=math.sqrt(.5);J=[('','P-WS-Snap',1.,0,0,0,0,-2.93,35.39,1.),('','P-WS-Autoplace',1.,0,0,0,0,0,0,1.),('WorkshopConnectPoints','P-P1NRC-Wire',h,0,0,h,0,0,0,1.),('WorkshopConnectPoints','P-Conduit01',h,0,0,-h,16,-7,-10,1.),('WorkshopConnectPoints','P-Conduit01',h,0,0,h,-16,-7,-10,1.)]
    i=n.types.index('BSConnectPoint::Parents');n.b[i]=n.b[i][:4]+S('<I',len(J))+b''.join(b''.join(S('<I',len(x))+x.encode() for x in r[:2])+S('<8f',*r[2:]) for r in J)
    n.str=[('materials\\P1NCoaster\\'+k+'.bgsm') if 'powerswitchbox01.bgsm' in q.lower() else q for q in n.str]      # its paint: rides-kit/switchskin.py
    v=np.concatenate(verts);return n.write(),np.minimum(v.min(0),[-12,-15,-18]),np.maximum(v.max(0),[11,0,40])
