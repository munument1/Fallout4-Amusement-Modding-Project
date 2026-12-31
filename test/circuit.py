"""The station at work: an unfinished track is laid by the console, the station's one button finishes it, then the player rides.
python test/circuit.py <course> [ride|look]   courses are in COURSES.  High above the ground, so nothing stands in the way."""
import sys,json,math,time
sys.dont_write_bytecode=True
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'test'),str(R/'src')]
import lab as L,pieces as K,plan as N,workshop as W,numpy as np
COURSES=dict(small='station straight liftstart lift liftend right right dropstart drop dropend left'.split(),
             flat='station straight right right straight'.split())
UP=900.
def run(x):
    name=sys.argv[1];mode=sys.argv[2] if len(sys.argv)>2 else 'ride';s=W.Shop(x,'circuit-'+name);s.boot();names=COURSES[name];laid,end=N.walk(names);ids=[]
    s.call('hud.set',visible=True)
    for n,(px,py,pz,h) in laid:ids.append(s.put(n,[px,py,pz+UP],45*h))
    st=ids[0];s.note('laid',len(ids),'open end',[round(v) for v in end]);s.wait(60);low=s.mark()
    snap=lambda n:x.capture(path=str(s.root/(n+'.png')),timeoutMs=9000)
    def face(k,p,side=170.,turn=0.):
        """Stand beside the middle of a rail, as a player would, and look at it."""
        m=K.frame(k,.5)[0];q=W.right(p[3])(m);c=[p[i]+q[i] for i in range(3)];a=math.radians(p[3]+90.);o=[c[0]+side*math.sin(a),c[1]+side*math.cos(a),c[2]-70.]
        s.move('player',o,(p[3]-90.)%360);s.c('player.setangle x %.1f'%math.degrees(math.atan2(50.,side)));s.wait(45)
    s.call('camera.set',mode='first');s.c('tcl');n,(px,py,pz,h)=laid[-1];spot=(px,py,pz+UP,45.*h);face(n,spot);snap('1 prompt')
    t=time.time();s.key('E',d=.7);snap('2 working');seen=0;first=0;cart=None
    while time.time()-t<90 and not cart:
        time.sleep(.4);hi=s.mark();new=[q for q in s.ours(low,hi) if q[0]>low]
        if new and not first:first=time.time()-t
        if new:
            for i in range(hi,max(q[0] for q in new)-60,-1):
                g=s.pos(i)
                if g and int(g['baseId'],16)-s.base==0x8c0:cart=f'{i:08x}';s.note('cart',cart,[round(a-b) for a,b in zip(g['position'],W.C)]);break
    s.note('first rail after %.1f s, cart after %.1f s'%(first,time.time()-t));snap('3 connected');time.sleep(1.5);face(n,spot);snap('4 no prompt')
    s.note('rails added',len(new));want=N.close(end,(0.,0.,0.,0),N.dots(names,(0.,0.,0.,0))[1:-1]);s.note('the reference plan adds',len(want['rails']))
    s.log.append(new);all_=[(n,(px,py,pz,h*45.)) for n,(px,py,pz,h) in laid]+[(k,(p[0],p[1],p[2]-UP,a)) for _,k,p,a in sorted(new,key=lambda q:q[0])]
    # is it closed?  follow the joints with plain geometry
    def ends(k,p):e,h=K.end(k);q=W.right(p[3])(e);return [p[0]+q[0],p[1]+q[1],p[2]+q[2]]
    left=list(range(1,len(all_)));at=0;worst=0;steps=1
    while True:
        e=ends(*all_[at]);d=sorted((math.dist(e,all_[i][1][:3]),i) for i in left+[0]);worst=max(worst,d[0][0])
        if d[0][0]>20:s.note('OPEN after',steps,'gap',round(d[0][0]));break
        at=d[0][1]
        if at==0:s.note('CLOSED with',steps,'rails, largest joint gap %.1f'%worst,'left over',len(left));break
        left.remove(at);steps+=1
    P=np.array([p[:3] for _,p in all_]);c=P.mean(0);r=max(np.ptp(P[:,0]),np.ptp(P[:,1]),1500)
    view=lambda n,a,h:(x.cam([W.C[0]+c[0]+a[0]*r,W.C[1]+c[1]+a[1]*r,W.C[2]+UP+c[2]+h*r],[W.C[0]+c[0],W.C[1]+c[1],W.C[2]+UP+c[2]],40),snap(n))
    s.call('hud.set',visible=False);view('above',(-.5,-.8),1.1);view('side',(.9,-.6),.35)
    if mode!='ride':return
    s.call('camera.set',mode='first');s.call('hud.set',visible=True);face('station',(0.,0.,UP,0.));snap('5 station');s.key('E',d=1.);s.note('station menu',s.menus());snap('6 menu');t0=time.perf_counter();s.key('Enter',d=.1);rows=[];shots=[];k=0;moved=None
    if not cart:return
    while time.perf_counter()-t0<100:
        q=x.pos('14');t=time.perf_counter()-t0;p=[a-b for a,b in zip(q['position'],W.C)]
        d=float(s.c(f'player.getdistance {cart}').split('>>')[-1]) if cart else -1.
        rows.append([t,*p,d]);v=0
        if len(rows)>3:v=math.dist(rows[-1][1:4],rows[-4][1:4])/(rows[-1][0]-rows[-4][0])
        if moved is None and v>100 and s.c('player.getsitting').split('>>')[-1].strip().startswith('3'):moved=t;s.note('off at %.1f s'%t)
        if moved and k%16==0:shots.append((t,f'ride-{k:04d}'));snap(shots[-1][1])
        k+=1
        if moved and t-moved>8 and s.c('player.getsitting').split('>>')[-1].strip()[:1]!='3':s.note('stood up at %.1f s'%t);break
    (s.root/'ride.json').write_text(json.dumps(dict(rows=rows,shots=shots,rails=all_)),'utf8');m=[q for q in rows if moved and q[0]>moved+1]
    if m:
        g=[q[4] for q in m];v=[math.dist(a[1:4],b[1:4])/(b[0]-a[0]) for a,b in zip(m,m[6:]) if b[0]>a[0]];s.note('ride %.1f s'%(m[-1][0]-moved),'cart distance median %.1f p95 %.1f max %.1f'%(np.median(g),np.percentile(g,95),max(g)),'top %.0f km/h'%(np.percentile(v,98)/70*3.6),'home gap',round(math.dist(m[-1][1:4],[0,0,UP])))
if __name__=='__main__':L.run(run,size=(1280,720))
