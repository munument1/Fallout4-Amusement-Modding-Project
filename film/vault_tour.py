"""The tour line through all of Vault 88: stations, posts, and the vault halls the train drives through.
python film/vault_tour.py [map]   -> build/vault_tour.json (what to place), a check of the train against all of it, build/vault_tour.jpg
Needs build/vault_line.json (vault_plan.py), build/vault_near.npz (vault_near.py) and build/vault_parts.pkl (the vault pieces' points)."""
import sys,json,math,pickle,numpy as np
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'film')];import vault_near as N,vault_plan as P,vault_map as M
LIFT=-8.                                   # the low corridor needs the rail a little lower than the planner's grid puts it
LOW,MID,TOP=dict(wall=0x372d,win=0x3730,door=0x3726,corner=0x3720),dict(wall=0x372e,win=0x3731,door=0x3727,corner=0x3721),dict(wall=0x372f,win=0x3732,door=0x3728,corner=0x3722)
FLOOR,ROOF,DECK,RAILING=0x3729,0x371a,0x372a,0x3749;WALL=dict(tall=0x1a68);HOLE=255.      # the rail runs this far above the floor: the car fills the gap one wall piece leaves on the upper floor
# name, place on the line to look for, cells along, cells across (odd: the car goes through the middle one)
HALLS=json.loads((R/'film/vault_halls.json').read_text('utf8'))['halls']
FRONT=json.loads((R/'film/vault_halls.json').read_text('utf8'))['front']
LIFTED={0x36c2:790.}
OFF=[0x1a7f,0x1a7c,0x36f9,0x52c6,0x375f,0xfbb,0x4032,0x1c8c,0x5002,0x5000,0x5001,0x5011,0x52bd,0x52be,0x5539]      # flat dirt, a ledge and odd pieces that stand in the way
def stretch(L,near):
    """the piece a long level run starts with, by a point close to its beginning"""
    flat=('mono_long','mono_straight','mono_half','mono_station');S=[i for i in range(len(L)) if L[i]['piece'] in flat and (i==0 or L[i-1]['piece'] not in flat)];i=min(S,key=lambda i:math.dist(L[i]['at'],near));assert math.dist(L[i]['at'],near)<420,(near,L[i]['at']);return i
def at(p,h,x,y,z=0.):q=math.radians(h);return [p[0]+x*math.cos(q)+y*math.sin(q),p[1]-x*math.sin(q)+y*math.cos(q),p[2]+z]
def design():
    d=json.loads((R/'build/vault_line.json').read_text());L=d['line'];out=[]
    k=max(i for i in range(len(L)) if L[i]['piece']=='mono_long');tail=L[k+1:]
    if tail and all(q['piece'] in('mono_straight','mono_half') for q in tail):          # the platform goes to the very end
        p=L[k]['at'];h=L[k]['heading'];y=0.
        for q in tail+[L[k]]:q['at']=at(p,h,0,y);y+=P.KIT[q['piece']][0]
        L[k:]=tail+[L[k]];(R/'build/vault_line.json').write_text(json.dumps(d))
    for q in L:q['at'][2]+=LIFT
    put=lambda src,k,p,h:out.append(dict(src=src,id=k,at=[round(v,2) for v in p],heading=round(h%360,2)))
    assert L[0]['piece']==L[-1]['piece']=='mono_long';L[0]['piece']=L[-1]['piece']='mono_station'
    for q in L:put('kit',q['piece'],q['at'],q['heading'])
    halls=[]
    for r in HALLS:
        """a closed vault building; the train comes in through a hole in the wall and leaves through another.
        floors: 3, or 2 under a low cave roof (then the middle is open above).  dive: from this cell on the middle has no floor and the far end stays open, for the rail to sink away."""
        i=stretch(L,r['near']);a,b,w=r['from'],r['to'],r['across'];p,h=L[i]['at'],L[i]['heading'];e=w//2;f=-HOLE;tall=r.get('floors',3);dive=r.get('dive',99)
        for n in range(a,b):
            y=256*n+128;end=-1 if n==a else 1 if n==b-1 and dive==99 else 0
            for c in range(-e,e+1):
                side=-1 if c==-e else 1 if c==e else 0;x=256*c
                if end and side:k='corner';t={(1,-1):0,(1,1):90,(-1,1):180,(-1,-1):270}[end,side]
                elif end:k=('wall','win')[abs(c)%2];t=0 if end>0 else 180
                elif side:k=('win','wall','door','win')[(n-a+(side>0))%4];t=90*side
                else:k=None
                mid=c==0
                if k is None:
                    if n-a<dive:put('dlc',FLOOR,at(p,h,x,y,f),h)
                    if tall==3:put('dlc',ROOF,at(p,h,x,y,f+744),h)
                    continue
                put('dlc',LOW[k if k!='win' else 'wall'],at(p,h,x,y,f),h+t)
                if tall==3 and not mid:put('dlc',MID[k if k!='door' else 'win'],at(p,h,x,y,f+256),h+t)
                if not(tall==2 and mid):put('dlc',TOP[k if k!='door' else 'win'],at(p,h,x,y,f+256*(tall-1)),h+t)
                if w>3 and side and not end:put('dlc',DECK,at(p,h,x,y,f+256),h+t);put('dlc',RAILING,at(p,h,x,y,f+256),h+t)
        for n in range(a,b,2):out.append(dict(src='base',id=0xb3dc0,at=[round(v,2) for v in at(p,h,0,256*n+256,f+(620 if tall==3 else 470))],heading=0.,radius=1000.))      # broad lamps under the roof
        halls.append((r['name'],p,h,256*a,256*b,128*w,f))
    for (x,y),h,a,b in FRONT:
        for c in range(a,b+1):
            for r in range(2):
                q=at((x,y,26.),h,256*c,0.,512*r)
                if r==0 and any(abs(N.local(np.array([q]),(*p,hh,0.,0))[0][0])<w+100 and a_-200<N.local(np.array([q]),(*p,hh,0.,0))[0][1]<b_+200 for _,p,hh,a_,b_,w,_ in halls):continue      # the mouth stays open
                put('dlc',WALL['tall'],q,h)
    return L,out,halls
def posts(L,out,Q):
    """a post about every 512 units, as long as the cave needs there"""
    o=np.argsort(Q[:,0]);X=Q[o,0];run=1e9;n=0
    for q in L:
        LEN=P.KIT.get(q['piece'],(512,))[0];run+=LEN
        if run<500:continue
        p=q['at'];a,b=np.searchsorted(X,[p[0]-60,p[0]+60]);s=Q[o[a:b]];z=s[(abs(s[:,1]-p[1])<60)&(s[:,2]<p[2]-30),2];drop=p[2]-(z.max() if len(z) else p[2]-400)
        if drop<50:continue
        k=next((k for k in(256,512,1024) if k>=drop+10),1024);out.append(dict(src='kit',id=f'mono_post_{k}',at=[p[0],p[1],p[2]-21],heading=q['heading']%360));run=0;n+=1
    return n
def scrap(f,halls):
    """loose things of the cave (old trains, machines, rubble: what a builder scraps first) on the line, in a hall or right beside them"""
    off=set()
    for fid,code,m,lo,hi in json.loads((R/'build/vault_used.json').read_text()):
        if code not in(2,3):continue
        lo,hi=np.array(lo,float),np.array(hi,float);d=np.maximum(np.maximum(lo-f[:,:3],f[:,:3]-hi),0)
        if ((np.hypot(d[:,0],d[:,1])<190)&(lo[2]<f[:,2]+260)&(hi[2]>f[:,2]-60)).any():off.add(fid&0xffffff);continue
        for _,p,h,a,b,w,fl in halls:
            c=np.array([[x,y,0] for x in(lo[0],(lo[0]+hi[0])/2,hi[0]) for y in(lo[1],(lo[1]+hi[1])/2,hi[1])]);g=N.local(c,(*p,h,0.,0))
            if g[:,0].min()<w+60 and g[:,0].max()>-w-60 and g[:,1].min()<b+60 and g[:,1].max()>a-60 and hi[2]>p[2]+fl-20 and lo[2]<p[2]+fl+760:off.add(fid&0xffffff);break
    return sorted(off)
def lamps(out,f,halls):
    """a light over the line about every 15 m where no hall lights it"""
    run=0.
    for a,b in zip(f,f[1:]):
        run+=math.dist(a[:3],b[:3]);g=[N.local(a[None,:3],(*p,h,0.,0))[0] for _,p,h,*_ in halls]
        if any(abs(q[0])<w and x0-200<q[1]<x1+200 for q,(_,_,_,x0,x1,w,_) in zip(g,halls)) or run<1050:continue
        out.append(dict(src='base',id=0xb3dc0,at=[round(v,2) for v in at(a[:3],a[3],150.,0.,250.)],heading=0.,radius=1200.));run=0.
def solid(out):
    C=pickle.load(open(R/'build/vault_parts.pkl','rb'));P_,I,nm=[],[],[]
    for o in out:
        if o['src']!='dlc':continue
        q=C['%x'%o['id']][:,:3];a=math.radians(o['heading']);x=q[:,0]*math.cos(a)+q[:,1]*math.sin(a);y=-q[:,0]*math.sin(a)+q[:,1]*math.cos(a);P_.append(np.c_[x,y,q[:,2]]+o['at']);I.append(np.full(len(q),len(nm)));nm.append('%x at %s'%(o['id'],[round(v) for v in o['at']]))
    return np.concatenate(P_),np.concatenate(I),nm
def main():
    L,out,halls=design();d=np.load(R/'build/vault_near.npz');Q,I,nm=d['Q'],d['I'],list(d['N']);gone=[i for i,n in enumerate(nm) if int(n.split()[0],16) in OFF];k=~np.isin(I,gone);Q,I=Q[k],I[k]
    for f,z in LIFTED.items():
        for i,n in enumerate(nm):
            if int(n.split()[0],16)==f:Q[I==i,2]+=z
    f=N.frames();f[:,2]+=LIFT;n=posts(L,out,Q);lamps(out,f,halls);junk=scrap(f,halls);print(len(junk),'loose things cleared away');(R/'build/vault_tour.json').write_text(json.dumps(dict(place=out,halls=halls,lift={'%x'%k:v for k,v in LIFTED.items()},off=junk+OFF+json.loads((R/'film/vault_hide.json').read_text()))));S=solid(out)
    print(len(out),'things to place,',n,'posts,',len(halls),'halls,',round(sum(P.KIT[q['piece']][0] for q in json.loads((R/'build/vault_line.json').read_text())['line'])/70),'m of line')
    for w in(0.,10.):
        for t,(q,i,m) in(('cave',(Q,I,nm)),('vault',S)):
            h=N.touch(f[::2],q,i,m,w);print(f'car + {w:.0f}: {t}',len(h));[print('   ',k,v) for k,v in sorted(h.items(),key=lambda a:a[1][1])[:12]]
    o=np.argsort(Q[:,0]);X=Q[o,0]
    for name,p,h,a,b,w,fl in halls:          # rock that stands inside a hall
        c=at(p,h,0,(a+b)/2);r=math.hypot((b-a)/2,w)+10;i,j=np.searchsorted(X,[c[0]-r,c[0]+r]);q=Q[o[i:j]];u=I[o[i:j]];g=N.local(q,(*p,h,0.,0));g_=(abs(g[:,0])<w-20)&(g[:,1]>a)&(g[:,1]<b)&(g[:,2]>fl+12)&(g[:,2]<fl+700);e={}
        for m in np.unique(u[g_]):e[nm[m]]=int((g_&(u==m)).sum())
        print(f'{name:13}',(b-a)//256,'x',w//128,'rock inside:',dict(sorted(e.items(),key=lambda a:-a[1])[:5]))
    return L,out,halls,Q,I,nm,f
def chart(L,halls):
    """the route from above, and its height along the way"""
    from PIL import Image,ImageDraw,ImageFont
    q=np.load(R/'build/vault_free3.npz');air=q['air'];lo=q['lo'];a=air.any(2);top=np.where(a,air.shape[2]-np.argmax(air[:,:,::-1],2),0);F=lambda n,b='malgunbd.ttf':ImageFont.truetype('C:/Windows/Fonts/'+b,n)
    x0,y0,x1,y1=-11200,-6400,2600,12000;W,H=1500,2000;k=H/(y1-y0);to=lambda x,y:((x-x0)*k+40,(y1-y)*k+150)
    im=Image.new('RGB',(W+720,H+230),(24,28,36));i0=int((x0-lo[0])/32),int((y0-lo[1])/32);i1=int((x1-lo[0])/32),int((y1-lo[1])/32);b=a[max(i0[0],0):i1[0],max(i0[1],0):i1[1]];m=Image.fromarray((b.T[::-1]*255).astype('u1')).resize((int(b.shape[0]*32*k),int(b.shape[1]*32*k)),Image.BILINEAR);im.paste(Image.new('RGB',m.size,(66,72,84)),tuple(int(v) for v in to(x0,y1)),m);d=ImageDraw.Draw(im)
    for n,(name,p,h,a_,b_,w,_) in enumerate(halls):d.polygon([to(*at(p,h,x,y)[:2]) for x,y in((-w,a_),(w,a_),(w,b_),(-w,b_))],fill=(40,92,130),outline=(120,200,245))
    f=N.frames(64);f[:,2]+=LIFT;z=f[:,2];c=lambda v:tuple(int(u+(w-u)*t) for t in[(v-z.min())/(np.ptp(z))] for u,w in zip((255,92,70),(255,226,90)));g=[to(*r[:2]) for r in f]
    for i in range(len(g)-1):d.line([g[i],g[i+1]],fill=c(z[i]),width=9)
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(f[:,:3],axis=0),axis=1))]/70
    for t in range(40,int(s[-1]),60):
        i=int(np.searchsorted(s,t));h=math.radians(f[i,3]);u=(math.sin(h),-math.cos(h));p=g[i];d.polygon([(p[0]+u[0]*15,p[1]+u[1]*15),(p[0]-u[0]*9-u[1]*11,p[1]-u[1]*9+u[0]*11),(p[0]-u[0]*9+u[1]*11,p[1]-u[1]*9-u[0]*11)],fill=(255,255,255))
    KO={r['name']:r['ko'] for r in HALLS}
    order=sorted(halls,key=lambda q:np.argmin(((f[:,:2]-np.array(at(q[1],q[2],0,(q[3]+q[4])/2)[:2]))**2).sum(1)));X=W+40
    for n,q in enumerate(order):p=to(*at(q[1],q[2],0,(q[3]+q[4])/2)[:2]);d.ellipse([p[0]-21,p[1]-21,p[0]+21,p[1]+21],fill=(240,246,250));d.text(p,str(n+1),font=F(28),fill=(20,50,80),anchor='mm')
    for t,i,dx in(('출발역',0,-230),('도착역',-1,760)):p=to(*at(L[i]['at'],L[i]['heading'],0,dx)[:2]);d.rounded_rectangle([p[0]-62,p[1]-22,p[0]+62,p[1]+22],10,fill=(190,40,34));d.text((p[0],p[1]),t,font=F(28),fill='white',anchor='mm')
    d.text((40,40),'볼트 88 모노레일 일주 노선',font=F(60),fill='white');d.text((X,170),'노선',font=F(40),fill='white');y=235
    for t in(f'길이 {s[-1]:.0f}m',f'높낮이 {np.ptp(z)/70:.0f}m',f'선로 부품 {len(L)}개',f'관통하는 볼트 구조물 {len(halls)}곳'):d.text((X,y),t,font=F(30,'malgun.ttf'),fill=(215,222,230));y+=46
    y+=30;d.text((X,y),'지나가는 순서',font=F(40),fill='white');y+=65
    for n,q in enumerate(order):d.text((X,y),f'{n+1}. {KO[q[0]]} ({(q[4]-q[3])/70:.0f}m)',font=F(30,'malgun.ttf'),fill=(160,214,245));y+=46
    y+=40;d.text((X,y),'높이 변화',font=F(40),fill='white');y+=70;w_,h_=640,360;pts=[(X+t/s[-1]*w_,y+h_-(v-z.min())/np.ptp(z)*h_) for t,v in zip(s,z)]
    for i in range(len(pts)-1):d.line([pts[i],pts[i+1]],fill=c(z[i]),width=6)
    d.line([(X,y+h_+14),(X+w_,y+h_+14)],fill=(130,138,150),width=2)
    for t in range(0,int(s[-1]),200):d.text((X+t/s[-1]*w_,y+h_+22),f'{t}m',font=F(24,'malgun.ttf'),fill=(190,198,208))
    y+=h_+90;d.text((X,y),'밝은 회색: 객차가 다닐 수 있는 동굴\n파란 칸: 새로 놓을 볼트 건물\n흰 화살표: 진행 방향',font=F(28,'malgun.ttf'),fill=(190,198,208),spacing=14);im.save(R/'build/vault_tour.jpg',quality=92)
if __name__=='__main__':
    a=main()
    if 'map' in sys.argv:chart(a[0],a[2])
