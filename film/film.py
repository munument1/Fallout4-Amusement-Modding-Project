"""Films the coasters with the game window hidden: the game runs in slow motion, every rendered picture is saved with its time, and the pictures are
laid out again at real speed.  python film/film.py connect | sets <key> ... | ride <key> | chase <key>      -> build/film/<cut>/*.png + times.json"""
import sys,time,math,json,shutil
sys.dont_write_bytecode=True
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'test'),str(R/'src')]
import lab as L,workshop as W,coaster_kit as B,prefabs as F,pieces as K,plan as N,numpy as np
OUT=R/'build'/__import__('os').environ.get('COASTER_OUT','film');UP=dict(S=300.,M=300.,L=300.)
class Reel:
    """Pictures of one cut with the moment (in game seconds) each was taken."""
    def __init__(r,x,name,slow=1.):
        r.x=x;r.d=OUT/name;shutil.rmtree(r.d,ignore_errors=True);r.d.mkdir(parents=True);r.slow=slow;r.t=[];r.t0=time.perf_counter()
    def snap(r,at=None):
        n=len(r.t);r.x.capture(path=str(r.d/f'{n:05d}.png'),timeoutMs=9000);r.t.append((time.perf_counter()-r.t0)*r.slow if at is None else at)
    def done(r,**k):(r.d/'times.json').write_text(json.dumps(dict(t=r.t,**k)),'utf8');print(r.d.name,len(r.t),'pictures','%.1f s'%(r.t[-1]-r.t[0]),flush=True)
def clear(s):s.open();s.c('scrapall');time.sleep(6);s.shut();s.wait(60)
def find(s,low,want):
    for i in range(s.mark()+6,low-60,-1):
        g=s.pos(i)
        if g and int(g['baseId'],16)-s.base==want:return f'{i:08x}'
def lay(s,key,up=None):
    """Put a finished coaster down as the workshop would and wait for its cart."""
    up=UP[F.B[key][3]] if up is None else up;low=s.mark();m=s.call('world.place',form=hex(s.base+B.SETS+list(F.B).index(key)))['formId'][2:]
    s.c(m+'.disable');s.move(m,[0,0,up]);s.c(m+'.enable');s.wait(10);s.c(f'{m}.cf "P1NRCPrefab.Build"');t=time.time();cart=None
    while time.time()-t<160 and not cart:time.sleep(2.5);cart=find(s,low,0x8c0)
    assert cart,key;s.wait(60);return low,up,cart,find(s,low,B.PIECE['station'])
def bounds(key,up):
    P=np.array([v[1][:3] for v in F.load()[key]['rails']]);lo,hi=P.min(0),P.max(0);c=(lo+hi)/2;return [W.C[0]+c[0],W.C[1]+c[1],W.C[2]+up+c[2]*.8],max(np.ptp(P[:,0]),np.ptp(P[:,1]),2.2*np.ptp(P[:,2]))
def sets(s,keys):
    clear(s);s.call('hud.set',visible=False)
    for key in keys:
        low,up,cart,st=lay(s,key);c,r=bounds(key,up);r=Reel(s.x,'set-'+key);rad=bounds(key,up)[1];sec=4.6;n=round(sec*30)
        for i in range(-3,n):
            u=max(i,0)/n;a=math.radians(-125+34*u);d=rad*(.98-.10*u);s.x.cam([c[0]+d*math.cos(a),c[1]+d*math.sin(a),c[2]+rad*(.42-.06*u)],c,20 if i==-3 else 0)
            if i>=0:r.snap(i/30)
        r.done(key=key)
        for i in range(low,s.mark()+1):
            if s.pos(i):s.c(f'{i:x}.disable');s.c(f'{i:x}.markfordelete')
def ride(s,key,chase=False,since=0.,until=999.):
    clear(s);s.call('hud.set',visible=False);low,up,cart,st=lay(s,key);s.c('tcl');s.move('player',[170.,256.,up+B.BASE-60],270);s.wait(40)
    s.c(f'{st}.cf "P1NRCStation.BoardBy" 14');s.c('fov 85 85');s.key('Enter',d=.1);t=time.time()
    while not s.c('player.getsitting').split('>>')[-1].strip().startswith('3') and time.time()-t<9:time.sleep(.05)
    home=s.pos(cart)['position'];sec=F.load()[key]['sec'];track=[];look=None;chase and s.x.cam([home[0]+500,home[1]-500,home[2]+230],home,0)
    if since:time.sleep(since)
    slow=.1;s.c(f'sgtm {slow}');r=Reel(s.x,('chase-' if chase else 'ride-')+key,slow)
    while r.t==[] or r.t[-1]<min(until-since,sec*1.9+8):
        if chase:
            p=s.pos(cart)['position'];look=p if look is None else [a+(b-a)*.35 for a,b in zip(look,p)];h=math.radians(35+20*math.sin((r.t or [0])[-1]/6));s.x.cam([look[0]+760*math.cos(h),look[1]-760*math.sin(h),look[2]+230],look,0)
        r.snap()
        if len(r.t)%8==0:
            q=s.pos(cart);track.append((r.t[-1],q['position']))
            if r.t[-1]+since>sec*.7 and math.dist(q['position'],home)<4:break
    s.c('sgtm 1');r.done(key=key,track=track)
def connect(s):
    names='station straight liftstart lift liftend right right dropstart drop dropend left'.split();up=300.;clear(s);laid,end=N.walk(names);low=s.mark()
    rest=N.close(end,(0.,0.,0.,0),N.dots(names,(0.,0.,0.,0))[1:-1]);ids=[s.put(n,[px,py,pz+up],45*h) for n,(px,py,pz,h) in laid];s.wait(90);s.c('tcl')
    n,(px,py,pz,h)=laid[-1];m=K.frame(n,.5)[0];q=W.right(45.*h)(m);c=[px+q[0],py+q[1],pz+up+q[2]];a=math.radians(45.*h+90)
    s.call('camera.set',mode='first');s.call('hud.set',visible=True);s.move('player',[c[0]+170*math.sin(a),c[1]+170*math.cos(a),c[2]-70],(45.*h-90)%360);s.c('player.setangle x %.1f'%math.degrees(math.atan2(50.,170.)));s.wait(70)
    s.c('sgtm .15');r=Reel(s.x,'connect-prompt',.15)
    while r.t==[] or r.t[-1]<3.4:r.snap()
    s.call('input.button',key='E',holdMs=70)
    while r.t[-1]<5.:r.snap()
    s.c('sgtm 1');r.done();s.call('hud.set',visible=False);P=np.array([v[1][:3] for v in laid+rest['rails']]);lo,hi=P.min(0),P.max(0);o=[W.C[0]+(lo[0]+hi[0])/2,W.C[1]+(lo[1]+hi[1])/2,W.C[2]+up+120];d=1.02*max(hi[0]-lo[0],hi[1]-lo[1])
    o=[o[0]-.10*d,o[1]-.13*d,o[2]-60];s.x.cam([o[0]-.44*d,o[1]-.56*d,o[2]+.34*d],o,0);r=Reel(s.x,'connect-build');cart=None
    while (r.t==[] or r.t[-1]<45) and not(cart and r.t[-1]>cart+3):
        r.snap()
        if len(r.t)%12==0 and not cart and r.t[-1]>7 and find(s,s.top-40,0x8c0):cart=r.t[-1]
    r.done(cart=cart)
def tall():
    """A station on legs, 7.3 m up, with its stair tower: (piece, place, heading), in building order."""
    q=[('station',(0,0,512),0)]+[('platform_post_512',(x,y,486),0) for x in(102,314) for y in(10,502)]+[('stairs_ground',(464,384,0),270)]
    for z in(0,256):q.append(('stairs_u',(464,384,z),270))
    return q+[('stair_landing',(464,384,512),270),('straight',(0,512,512),0),('straight',(0,-512,512),0)]+[('post1',(0,y,483),0) for y in(-256,768)]
def high(s):
    import stand as T
    clear(s);s.call('hud.set',visible=False);up=20.;low=s.mark();ids=[]
    for k,(a,b,c),h in tall():r=s.call('world.place',form=hex(s.base+T.form(k)))['formId'][2:];s.c(r+'.disable');s.move(r,[a,b,c+up],h);ids.append(r)
    c=[W.C[0]+250,W.C[1]+260,W.C[2]+up+330];n=round(8.5*30);r=Reel(s.x,'high-station');shown=0
    for i in range(-3,n):
        u=max(i,0)/n;a=math.radians(38+42*u);s.x.cam([c[0]+1500*math.cos(a),c[1]+1500*math.sin(a),c[2]+260-60*u],c,20 if i==-3 else 0)
        while shown<len(ids) and i>=8+13*shown:s.c(ids[shown]+'.enable');shown+=1;s.wait(3)
        if i>=0:r.snap(i/30)
    r.done()
def run(x):
    s=W.Shop(x,'film');s.boot();k,*a=sys.argv[1:]
    dict(high=lambda:high(s),connect=lambda:connect(s),sets=lambda:sets(s,a),ride=lambda:ride(s,a[0]),chase=lambda:ride(s,a[0],True,float(a[1]),float(a[2])))[k]()
if __name__=='__main__':L.run(run,size=(1920,1080))
