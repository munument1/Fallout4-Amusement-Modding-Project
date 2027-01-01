"""The monorail in the great cave of Vault 88: the scrap is cleared away, an atrium of the workshop's own vault pieces stands around a ring line with two stations.
VAULT_LOOK=1 python film/scenes.py vault   -> build/vault_hall.jpg only;  bash film/scenes.sh rec vault   -> the shots"""
import time,math,json,os
from pathlib import Path
R=Path(__file__).resolve().parents[1]
RING=['mono_long','mono_station','mono_long','mono_long','mono_right','mono_right','mono_up','mono_straight','mono_straight','mono_down','mono_right','mono_right','mono_long','mono_long','mono_station','mono_long','mono_right','mono_right','mono_up','mono_straight','mono_straight','mono_down','mono_right','mono_right']
Z=44.;NX,NY=12,16
PRE=dict(walls=0x1a67,doors=0x1a66,windows=0x1a65,corin=0x1a69)
def add(S,g):globals().update({k:v for k,v in g.items() if k not in('R','add') and k[:2]!='__'});S['vault']=vault
def enter(s):
    W.C[:]=[-1000.,8950.,0.];s.c('tgm');s.c('coc DLC06VaultWorkshop');time.sleep(3);s.call('wait.state',state='ingame',timeoutMs=110000);s.wait(94);s.c('kah')
    for c in('set timescale to 0','tdetect','player.additem 1eed7 1','player.equipitem 1eed7 1'):s.c(c)
    s.base=int(s.call('world.find',spec=L.MOD+'.esp|0x800')['formId'],16)-0x800;s.d=int(s.call('world.find',spec='DLCworkshop03.esm|0xf31')['formId'],16)>>24;s.move('player',(0,-300,80));s.wait(60);s.c('kah');s.call('hud.set',visible=False)
    for f,_,_ in json.loads((R/'film/vault_clear.json').read_text()):s.c(f'{s.d:02x}{f:06x}.disable')
def build(s):
    v=lambda k,p,h=0.:place(s,(s.d<<24)|k,p,h);t0=time.time();X=lambda i:-128.*(NX-1)+256*i;Y=lambda j:-128.*(NY-1)+256*j
    for i in range(1,NX-1):
        for j in range(1,NY-1):v(0x3729,[X(i),Y(j),Z])
    kind=lambda k:PRE[('windows','doors','windows','walls')[k%4]]
    def wall(k,p,h):v(kind(k),p,h);v(0x3749,[p[0],p[1],p[2]+256],h)
    for i in range(1,NX-1):wall(i,[X(i),Y(NY-1),Z],0);wall(i+1,[X(i),Y(0),Z],180)
    for j in range(1,NY-1):wall(j,[X(0),Y(j),Z],270);wall(j+1,[X(NX-1),Y(j),Z],90)
    for p,h in(((0,NY-1),0),((NX-1,NY-1),90),((NX-1,0),180),((0,0),270)):v(PRE['corin'],[X(p[0]),Y(p[1]),Z],h)
    # light: two rows of broad lamps under the roof, lit lamps on the floor
    for x in(-900,0,900):
        for y in(-1400,0,1400):place(s,0xb3dc0,[x,y,1000])
    for j in range(2,NY-2,3):
        for x in(-1180,1180):place(s,0x1a6e1a,[x,Y(j)+128,Z])
    for i in(3,5,6,8):
        for y in(-1560,1560):place(s,0x1a6e1a,[X(i),y,Z])
    for j in range(1,NY-1,2):
        for x,h in((X(0),270),(X(NX-1),90)):place(s,0x1a6e13,[x,Y(j)+100,Z+256])
    # the line
    N=list(B.MONOS);KIND=json.loads((R/'build/rides/mono_station.json').read_text())['kinds'];p,h=[-832.,-1024.,Z+216],0.;st=[]
    for k in RING:
        n,b,r=KIND[N.index(k)];x,y=0.,n
        if b:q=math.radians(abs(b));w=n/q;x=w*(1-math.cos(q))*(1 if b>0 else -1);y=w*math.sin(q)
        t=W.right(h)([x,y,0]);e=[p[0]+t[0],p[1]+t[1],p[2]+r];m=place(s,s.base+B.MONO+N.index(k),p,h);u=[(a+c)/2 for a,c in zip(p,e)]
        if k=='mono_station':st.append((m,p,h))
        if k in('mono_station','mono_straight','mono_long'):place(s,s.base+B.MONO+N.index('mono_post_512'),[u[0],u[1],u[2]-21],h)
        p,h=e,(h+b)%360
    print('ring closes',[round(c) for c in p],h,flush=True)
    import stand as T
    for m,p,h in st:q=spot((m,p,h),336,256,40-256);place(s,s.base+T.form('stairs_u'),q,(h+90)%360)
    # the middle: reactor, trees, benches, tables, plants
    v(0x15e9,[0,620,Z])
    for x,y,h in((-190,-900,0),(190,-900,0),(-190,-1200,180),(190,-1200,180)):v(0x4984,[x,y,Z],h)
    for x,y in((0,-1050),):v(0x49de,[x,y,Z])
    for k,(x,y) in enumerate(((-380,-1050),(380,-1050),(-420,1180),(420,1180),(-150,1180),(150,1180),(-1180,-1560),(1180,-1560),(-1180,1560),(1180,1560),(-400,300),(400,300))):place(s,(0x4cd6c,0x4cd70,0x4cd6b,0x4cd6f)[k%4],[x,y,Z])
    for x,y,h in((0,-250,20),(0,40,200)):v(0x4985,[x,y,Z],h)
    v(0x534a,[0,-1540,Z],180)
    print('built in %.0f s'%(time.time()-t0),flush=True);return st
def dwellers(s):
    import random;r=random.Random(4);L_=[]
    for x,y,z in((-60,-760,0),(120,-740,0),(-330,-1180,0),(330,-1000,0),(-250,250,0),(260,1000,0),(-1400,-200,256),(-1400,500,256),(1400,300,256),(1400,-700,256),(-300,1780,256),(500,1780,256),(90,-420,0),(-700,1250,0),(1000,900,0)):
        n=s.call('world.place',form='00020593')['formId'][2:];s.move(n,[x,y,z+Z+12],r.randrange(360));s.c(f'{n}.additem {s.d:02x}005266 1');s.c(f'{n}.equipitem {s.d:02x}005266 1');L_.append(n)
    return L_
def vault(s):
    enter(s);st=build(s);at=lambda i,x,y,z:spot(st[i],x,y,z);dwellers(s);friends=[]
    s.move('player',at(0,230,200,60),st[0][2]-60);s.wait(60)
    for i,f in enumerate([0x2f1e,0x79249,0x1d15c]):r=s.call('world.place',form=hex(f))['formId'][2:];s.move(r,at(0,200+40*(i%2),60+90*i,60),st[0][2]);s.c(r+'.setplayerteammate 1');friends.append(r)
    s.wait(200)
    if os.environ.get('VAULT_LOOK'):
        from PIL import Image,ImageDraw;V=dict(corner=([-1200,-1600,820],[300,500,150]),other=([1200,1600,820],[-300,-500,150]),floor=([0,-1500,160],[0,500,200]),balcony=([-1400,1500,430],[300,-600,150]),station=([-250,250,420],[-800,-300,300]),stairs=([-200,-800,200],[-600,-250,230]),middle=([-700,-200,500],[300,300,100]),reactor=([500,-50,330],[0,620,150]),top=([0,-60,1250],[0,0,0]),eye=(None,None));s.c(st[0][0]+'.activate player');time.sleep(24);o=Image.new('RGB',(1920,360*4))
        for i,(n,(a,b)) in enumerate(V.items()):
            if a:s.x.cam(abs_(a),abs_(b),30)
            else:s.call('camera.set',mode='first');s.wait(30)
            f=s.root/(n+'.png');s.x.capture(path=str(f),timeoutMs=9000);b_=Image.open(f).convert('RGB').resize((640,360));ImageDraw.Draw(b_).text((8,8),n,fill=(255,0,0));o.paste(b_,(i%3*640,i//3*360))
        o.save(R/'build/vault_hall.jpg');return
    def car():
        for i in range(s.mark()+6,s.mark()-700,-1):
            q=s.pos(i)
            if q and int(q['baseId'],16)-s.base==B.MONOCAR:return f'{i:08x}'
    sits=lambda:s.c('player.getsitting').split('>>')[-1].strip().startswith('3')
    def until(f,most):
        t=time.time()
        while not f() and time.time()-t<most:time.sleep(.1)
        return f()
    c=Clock(s);s.c(st[0][0]+'.activate player')
    stretch(s,c,'vault-hall',2.,11.,lambda t:(lambda a:cam(s,[1180*math.cos(a),1480*math.sin(a),800-12*t],[0,60,120]))(math.radians(-128+2.6*t)),.1);c.speed(1.)
    stretch(s,c,'vault-call',20.5,28.5,lambda t:cam(s,[-250+6*(t-10),330-8*(t-10),430],[-800,-260,300]),.1);c.speed(1.)
    assert until(car,10);k=car();s.call('camera.set',mode='first');s.move('player',at(0,230,200,60),st[0][2]-60);s.wait(40);s.c('fov 85 85');s.wait(150)
    def go(i):
        s.c(st[i][0]+'.cf "P1NRCMono.Travel" 14 false false');ok=until(sits,40);home=s.pos(k)['position'];until(lambda:math.dist(s.pos(k)['position'],home)>25,30);print('ride',i,ok,flush=True);return Clock(s)
    c=go(0);stretch(s,c,'vault-in',.3,22.6,None,.1,k,stop=None);c.speed(1.);print('riders',[s.c(r+'.getsitting').split('>>')[-1].strip() for r in friends],flush=True)
    until(lambda:not sits(),60);print('arrived',[round(v) for v in s.pos('14')['position']],'%.1f'%c.t(),flush=True);time.sleep(7)
    eye=[None]
    def along(t):
        p=s.pos(k)['position'];q=[p[i]-C[i] for i in range(3)];w=[q[0]*.30,q[1]*.62-120,q[2]+230];eye[0]=w if eye[0] is None else [a+(b-a)*.25 for a,b in zip(eye[0],w)];cam(s,eye[0],[q[0],q[1],q[2]+80])
    def low(t):q=s.pos(k)['position'];cam(s,[40,-700,Z+125],[(q[0]-C[0])*.55,-1344,q[2]+10])
    def balcony(t):q=s.pos(k)['position'];cam(s,[-1420,-1180+14*t,Z+256+125],[q[i]-C[i]+(0,0,70)[i] for i in range(3)])
    c=go(1);s.call('hud.set',visible=False);x=lambda:s.pos(k)['position']
    stretch(s,c,'vault-low',3.4,9.6,low,.1,k);c.speed(1.);stretch(s,c,'vault-balcony',12.,20.,balcony,.1,k);c.speed(1.);until(lambda:not sits(),40);time.sleep(7)
    c=go(0);s.call('hud.set',visible=False);stretch(s,c,'vault-along',1.5,12.5,along,.1,k);c.speed(1.);until(lambda:not sits(),40)
