"""The scenes of the second film that are not coasters: the rides with their passengers, the monorail, the rail switches."""
import time,math,json,re,numpy as np
from pathlib import Path
R=Path(__file__).resolve().parents[1]
PEOPLE=[0x2f1e,0x79249,0x2740e]      # Piper, Cait, MacCready
KEEP=__import__('os').environ.get('COASTER_KEEP','ship-out-0 ship-out-1 mono-call mono-in').split()      # shots that are good already
COATS=__import__('os').environ.get('COASTER_COATS','').split()      # armour ids for the settlers, to see long clothes on the rides
EXTRA=[int(v,16) for v in __import__('os').environ.get('COASTER_EXTRA','').split()]
def add(S,g):
    globals().update({k:v for k,v in g.items() if k not in('R','add') and k[:2]!='__'})
    for k,f in dict(ship=ship,carousel=carousel,teacups=teacups,ferris=ferris,drop=drop,big=big,wheel=wheel,mono=mono,switch=switch).items():
        S[k]=f
        if k in('ship','carousel','teacups','drop','big','wheel'):S[k+'-in']=lambda s,f=f:f(s,True)
def ride(s,key,z=0.):base(s);return place(s,s.base+B.RIDE+list(B.RIDES).index(key),[0,0,z])
def people(s,n,at,friends=0):
    L=[]
    for i in range(n+friends):
        r=s.call('world.place',form='00020593' if i<n else hex(PEOPLE[i-n]))['formId'][2:];s.move(r,[at[0]-560+150*i,at[1]-150*(i%2),at[2]],0);L.append(r);s.c(f'{r}.setlinkedref {W.WS} 54ba6' if i<n else r+'.setplayerteammate 1')
        if i<n and COATS:c=COATS[i%len(COATS)];s.c(f'{r}.additem {c} 1');s.c(f'{r}.equipitem {c} 1')
    s.wait(150);return L
def go(s,m,player,stand=None):
    """board, and a clock that starts with the ride's own movement"""
    if player:s.call('camera.set',mode='first');s.move('player',stand[:3],stand[3]);s.wait(60);s.c('fov 85 85')
    s.c(m+f'.cf "P1NRCRide.Board" "{"true" if player else "false"}"');t=time.time()
    while time.time()-t<40 and 'played = True' not in s.c(m+'.sv'):time.sleep(.05)
    assert time.time()-t<40,'does not start';return Clock(s)
def orbit(s,a0,rate,d,h,z,at=(0,0)):return lambda t:(lambda a:cam(s,[at[0]+d*math.cos(a),at[1]+d*math.sin(a),h],[at[0],at[1],z]))(math.radians(a0+rate*t))
def rest(s,clock,secs):
    clock.speed(1.)
    while clock.t()<secs:time.sleep(.2)
def shots(s,m,name,key,stand,inside,outer,inner,crowd=7,at=(0,-780,60),night=None):
    L=people(s,crowd,at,1);s.move('player',stand[:3],stand[3]);s.wait(40)
    if night:s.c(f'set gamehour to {night}');s.wait(240)
    c=go(s,m,inside,stand)
    for i,(a,b,view) in enumerate(inner if inside else outer):
        if f'{name}-{"in" if inside else "out"}-{i}' in KEEP:rest(s,c,b);continue
        stretch(s,c,f'{name}-{"in" if inside else "out"}'+(f'-{i}' if i else ''),a,b,view,.1);c.speed(1.)
def ship(s,inside=False):
    m=ride(s,'ride_ship');shots(s,m,'ship','ride_ship',(20,420,60,180),inside,[(2.5,7.3,orbit(s,-72,1.2,900,300,300)),(12.,16.8,orbit(s,-122,1.5,1950,620,560)),(24.,30.2,orbit(s,-128,1.5,2700,900,800))],[(9.,13.8,None),(25.,32.2,None)],night=19.3 if not inside else 18.2)
def carousel(s,inside=False):
    m=ride(s,'ride_carousel');shots(s,m,'carousel','ride_carousel',(0,-760,60,0),inside,[(10.,14.8,orbit(s,-80,-.6,1500,330,270)),(18.,22.8,orbit(s,-90,.4,800,240,190)),(30.,34.8,orbit(s,-150,1.6,1650,420,260))],[(14.,21.6,None)],night=19.2 if not inside else 17.6)
def teacups(s,inside=False):
    m=ride(s,'ride_teacups');shots(s,m,'teacups','ride_teacups',(0,-1000,60,0),inside,[(12.,14.8,orbit(s,-75,-.6,2000,560,230)),(20.,24.8,orbit(s,-82,.4,1150,420,90)),(34.,36.8,orbit(s,-125,1.,2100,760,200))],[(16.,23.6,None)],crowd=9,at=(0,-1120,60),night=19.2 if not inside else 17.6)
def ferris(s,inside=False):
    m=ride(s,'ride_ferris');shots(s,m,'ferris','ride_ferris',(0,-480,60,0),False,[(8.,9.8,orbit(s,-70,1,1500,420,440)),(14.,15.8,orbit(s,-112,1,1100,300,420))],[],crowd=5,night=19.2)
def tower(s):
    m=ride(s,'ride_drop_base');k=list(B.RIDES)
    for i in range(1,4):place(s,s.base+B.RIDE+k.index('ride_drop_mid'),[0,0,62+256.*i])
    place(s,s.base+B.RIDE+k.index('ride_drop_top'),[0,0,62+256.*4]);s.wait(60);return m
def drop(s,inside=False):
    m=tower(s);shots(s,m,'drop','ride_drop_base',(0,-420,60,0),inside,[(3.,7.8,orbit(s,-95,2,640,190,240)),(21.,33.,orbit(s,-112,1.2,1900,420,700))],[(19.,32.,None)],crowd=5,night=19.2 if not inside else None)
def big(s,inside=False):
    m=ride(s,'ride_big_ferris');shots(s,m,'big','ride_big_ferris',(-900,0,60,90),inside,[(8.,14.2,orbit(s,-125,1.1,5000,900,1650))],[(9.,19.,None)],crowd=0,night=19.2 if not inside else None)
def wheel(s,inside=False):
    m=ride(s,'ride_coaster_wheel')
    if not inside:return shots(s,m,'wheel','ride_coaster_wheel',(0,-640,60,0),False,[(20.,27.6,orbit(s,-115,1.1,4000,900,1350))],[],crowd=5,night=19.3)
    people(s,4,(0,-780,60),1);s.call('camera.set',mode='first');s.move('player',(0,-640,60),0);s.wait(60);s.c('fov 85 85');s.c('set gamehour to 19');s.wait(200);s.c(m+'.cf "P1NRCRide.BoardBy" 14');time.sleep(1.5);s.key('Down',d=.4);s.key('Enter',d=.1);t=time.time()
    while time.time()-t<40 and 'played = True' not in s.c(m+'.sv'):time.sleep(.05)
    c=Clock(s);stretch(s,c,'wheel-in',22.,31.,None,.1)
# ---- the monorail
LINE=['mono_station','mono_straight','mono_up','mono_long','mono_right','mono_right','mono_straight','mono_station','mono_half','mono_left','mono_straight','mono_right','mono_down','mono_long','mono_station']
def line(s):
    N=list(B.MONOS);KIND=json.loads((R/'build/rides/mono_station.json').read_text())['kinds']
    def step(p,h,k):
        n,b,r=KIND[N.index(k)];x,y=0.,n
        if b:q=math.radians(abs(b));w=n/q;x=w*(1-math.cos(q))*(1 if b>0 else -1);y=w*math.sin(q)
        t=W.right(h)([x,y,0]);return [p[0]+t[0],p[1]+t[1],p[2]+r],h+b
    p,h=[-900.,-900.,560.],0.;st=[];put=lambda k,p,h:place(s,s.base+B.MONO+N.index(k),p,h)
    for k in LINE:
        q,z=step(p,h,k);m=put(k,p,h);u=[(a+b)/2 for a,b in zip(p,q)]
        if k=='mono_station':st.append((m,p,h))
        if k in('mono_station','mono_straight','mono_long'):put('mono_post_512',[u[0],u[1],u[2]-21],h);put('mono_shaft_512',[u[0],u[1],u[2]-533],h)
        p,h=q,z
    return st
def mono(s):
    base(s);st=line(s);at=lambda i,x,y,z:spot(st[i],x,y,z)
    s.move('player',at(0,230,200,50),st[0][2]-60);s.wait(150);friends=[]
    for i,f in enumerate([*PEOPLE,0x1d15c]):
        r=s.call('world.place',form=hex(f))['formId'][2:];s.move(r,at(0,200+40*(i%2),60+90*i,50),st[0][2]);s.c(r+'.setplayerteammate 1');friends.append(r)
    for i,f in enumerate(EXTRA):           # more companions than seats, and settlers who must stay where they are
        r=s.call('world.place',form=hex(f))['formId'][2:];s.move(r,at(0,150,-60-70*i,50),st[0][2]);s.c(r+'.setplayerteammate 1' if f!=0x20593 else f'{r}.setlinkedref {W.WS} 54ba6');friends.append(r)
    s.wait(100);m=st[0][0];c=Clock(s);s.c(m+'.activate player')
    if 'mono-call' in KEEP:rest(s,c,26.)
    else:stretch(s,c,'mono-call',14.,26.,lambda t:cam(s,at(0,560,-420,230),at(0,20,330,110)),.12)
    rest(s,c,c.t()+4)
    if EXTRA or 'mono-in' in KEEP:car=[i for i in range(s.mark()+6,s.mark()-900,-1) for q in [s.pos(i)] if q and int(q['baseId'],16)-s.base==B.MONOCAR][0]
    s.call('camera.set',mode='first');s.move('player',at(0,230,200,50),st[0][2]-60);s.wait(40);s.c('fov 85 85');t=time.time();quiet='mono-in' in KEEP and not EXTRA          # without the menu: its paused picture would flicker in the recording
    if quiet:s.wait(200);s.c(m+'.cf "P1NRCMono.Travel" 14 false false')
    else:s.call('hud.set',visible=True)
    while not quiet and 'MessageBoxMenu' not in str(s.menus()) and time.time()-t<60:s.c(m+'.cf "P1NRCMono.BoardBy" 14');time.sleep(4)
    time.sleep(.6)
    if not quiet and not SOUND:(OUT/'mono-menu').mkdir(parents=True,exist_ok=True);s.x.capture(path=str(OUT/'mono-menu/00000.png'),timeoutMs=9000)
    if not quiet:s.key('Enter',d=.2)
    s.call('hud.set',visible=False);t=time.time()
    while not s.c('player.getsitting').split('>>')[-1].strip().startswith('3') and time.time()-t<40:time.sleep(.05)
    c=Clock(s)
    if EXTRA:
        for k,(u,v,w) in enumerate([(-330,-60,210),(330,60,210),(-60,330,240),(-330,-60,210),(330,60,210),(0,-330,240)]):
            time.sleep(.5 if k else 4);c.speed(.05);q=s.pos(f'{car:08x}');p=q['position'];t=W.right(math.degrees(q['angle'][2]))([u,v,w]);s.x.cam([a+b for a,b in zip(p,t)],[p[0],p[1],p[2]+75],0);s.x.capture(path=str(R/f'build/side{k}.png'),timeoutMs=9000);c.speed(1.)
        print('riders',[(r,s.c(r+'.getsitting').split('>>')[-1].strip()) for r in friends],flush=True);time.sleep(25);print('after',[(r,s.c(r+'.getsitting').split('>>')[-1].strip(),s.c(r+'.getrestrained').strip()[-30:],[round(a-b) for a,b in zip(s.pos(r)['position'],C)]) for r in friends],flush=True);return
    if 'mono-in' in KEEP:          # this ride from outside
        f=f'{car:08x}';home=s.pos(f)['position'];t=time.time()
        def along(t):p=s.pos(f)['position'];s.x.cam([p[0]-900,p[1]-520,p[2]+330],[p[0],p[1],p[2]+90],0)
        while time.time()-t<30 and math.dist(s.pos(f)['position'],home)<60:time.sleep(.03)
        c=Clock(s);return stretch(s,c,'mono-out',.1,11.,along,.1,f)
    else:stretch(s,c,'mono-in',3.,12.8,None,.1)
    print('riders',[(r,s.c(r+'.getsitting').split('>>')[-1].strip()) for r in friends],flush=True)
    c.speed(1.);t=time.time()
    while s.c('player.getsitting').split('>>')[-1].strip().startswith('3') and time.time()-t<50:time.sleep(.3)
    # the rest of the line seen from outside, the car carrying us on to the last station
    low=s.mark();car=None
    for i in range(low,low-900,-1):
        q=s.pos(i)
        if q and int(q['baseId'],16)-s.base==B.MONOCAR:car=f'{i:08x}';break
    print('car',car,flush=True)
    time.sleep(6);t=time.time()
    while 'MessageBoxMenu' not in str(s.menus()) and time.time()-t<40:s.c(st[1][0]+'.cf "P1NRCMono.BoardBy" 14');time.sleep(4)
    time.sleep(.5);print('menu at the middle station',s.menus(),flush=True);s.key('Enter',d=.2);t=time.time()
    while not s.c('player.getsitting').split('>>')[-1].strip().startswith('3') and time.time()-t<15:time.sleep(.05)
    def beside(t):
        p=s.pos(car or '14')['position'];s.x.cam([p[0]-900,p[1]-520,p[2]+330],[p[0],p[1],p[2]+90],0)
    home=s.pos(car)['position'];t=time.time()
    while time.time()-t<40 and math.dist(s.pos(car)['position'],home)<380:time.sleep(.05)
    c=Clock(s);stretch(s,c,'mono-out',.1,12.2,beside,.1,car)
def spot(q,x,y,z):m,p,h=q;t=W.right(h)([x,y,z]);return [a+b for a,b in zip(p,t)]
# ---- the rail switches: lamps between a yellow and a red box, in the evening
def switch(s):
    import stand as T
    base(s);key='eight';low,up,cart,st=M.lay(s,key,120.);D=F.load()[key];hang={};shop='161f4b'
    def box(name,i,far):
        n,w=D['rails'][i];h=45.*w[3];J=[q for q in T.snaps(n) if q[0]=='P-P1NRC-Wire'];o=np.array([w[0],w[1],up+w[2]+B.BASE]);c=[(o+T.turn(q[1],h),T.turn(q[2],h)) for q in J];p,d=min((v for v in c),key=lambda v:v[0][1]+(0 if not far else 0));r=place(s,s.base+T.form(name),p.tolist(),math.degrees(math.atan2(-d[0],-d[1]))%360)
        for _ in range(10):
            s.c(f'{r}.setlinkedref {shop} 54ba6')
            if shop in s.c(f'{r}.getlinkedref 54ba6').lower():break
            s.wait(10)
        hang[name]=(r,p,d);print(name,n,[round(v) for v in p],[round(float(v),1) for v in d],flush=True)
    box('switch_on',30,0);box('switch_off',34,0);s.c(hang['switch_on'][0]+'.cf "P1NRCSwitch.Rest"');a,b=hang['switch_on'][1],hang['switch_off'][1]
    def ground(x,y,z):s.move('player',(x,y,z));s.wait(80);return s.pos('14')['position'][2]-C[2]
    lamps=[]          # a string of lamps under the track between the two boxes, at the same joints the boxes hang from
    for i in(31,32,33):
        n,w=D['rails'][i];h=45.*w[3];o=np.array([w[0],w[1],up+w[2]+B.BASE]);J=[o+T.turn(q[1],h) for q in T.snaps(n) if q[0]=='P-P1NRC-Wire'];J=sorted({tuple(np.round(p/24)) for p in J})
        for p in(J[0],J[-1])[:1+(len(J)>1 and math.dist(J[0],J[-1])>8)]:
            p=np.array(p)*24.;lamps.append((place(s,0x22d2d5 if len(lamps)%2 else 0x22d2d1,p.tolist(),0.),p.tolist()))
    g=[a[0]-190,a[1]-120];gen=place(s,0x30386,(g[0],g[1],ground(g[0],g[1],a[2]-120)));s.wait(60)
    for v in(gen,*[q[0] for q in lamps]):
        for _ in range(10):
            s.c(f'{v}.setlinkedref {shop} 54ba6')
            if shop in s.c(f'{v}.getlinkedref 54ba6').lower():break
            s.wait(10)
    chain=[gen,hang['switch_on'][0],*[q[0] for q in lamps]]
    for p,q in [(gen,chain[1])]+[(chain[1],q[0]) for q in lamps]:s.c(f'{p}.cf "ObjectReference.AttachWire" {q} 1d971');s.wait(6)
    power=lambda:[s.c(v+'.ispowered').split('>>')[-1].strip() for v in chain];print('lamps',lamps,'off',power(),flush=True);s.c(hang['switch_on'][0]+'.activate player');s.wait(60);print('on',power(),flush=True);s.c(hang['switch_on'][0]+'.activate player');s.wait(30)
    s.c('set gamehour to 20.6');s.wait(200);mid=(a+b)/2;views=dict(wide=lambda t:cam(s,[mid[0]-100+60*t,mid[1]-1150,mid[2]-40],[mid[0]-40+30*t,mid[1],mid[2]-10]),on=lambda t:cam(s,[a[0]+120,a[1]-150,a[2]+45],[a[0]-10,a[1]+20,a[2]+22]),off=lambda t:cam(s,[b[0]-120,b[1]-150,b[2]+45],[b[0]+10,b[1]+20,b[2]+22]))
    where=lambda:[p-q for p,q in zip(s.pos(cart)['position'],C)]
    for name,first,last in(('wide',a[0]-900,b[0]+700),('on',a[0]-800,a[0]+800),('off',b[0]-700,b[0]+800)):
        s.call('camera.set',mode='first');s.move('player',[170.,256.,up+B.BASE+10],270);s.wait(60);s.c(f'{st}.cf "P1NRCStation.BoardBy" 14');t=time.time();time.sleep(D['sec']*.45)
        while time.time()-t<80:
            p=where()
            if p[0]>first-150 and p[1]<-500 and p[2]<up+B.BASE+260:break
            time.sleep(.05)
        views[name](0);c=Clock(s);stretch(s,c,'switch-'+name,0.,14.,views[name],.12,stop=lambda t:t>1 and where()[0]>last and power()[1:]!=None);print(name,'power',power(),flush=True);c.speed(1.)
        while time.time()-t<100 and not s.c('player.getsitting').split('>>')[-1].strip().startswith('0'):time.sleep(.3)
        s.wait(120)
        if name!='wide' or power()[2]=='1.00':s.c(hang['switch_on'][0]+'.cf "P1NRCSwitch.Set" 0');s.wait(30)
        if name=='on':s.c(hang['switch_on'][0]+'.cf "P1NRCSwitch.Set" 1');s.wait(30)
