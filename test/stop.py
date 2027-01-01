"""The time settings in the game: the number is typed with the keys, the cart halts at stop boxes and on the holding brake for that long,
and the timed switch goes off by itself.   python test/stop.py [coaster] [rail numbers]   -> build/stop.jpg, build/stop.json"""
import sys,json,math,time
sys.dont_write_bytecode=True
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'test'),str(R/'src')]
import lab as L,pieces as K,prefabs as F,coaster_kit as B,workshop as W,stand as T,numpy as np
from PIL import Image,ImageDraw
def run(x):
    key=(sys.argv[1:] or ['dragon'])[0];s=W.Shop(x,'stop');s.boot();C=W.C;D=F.load()[key];up=120.;out=[]
    def snap(n):x.capture(path=str(s.root/(n+'.png')),timeoutMs=9000);out.append(n)
    s.c('kah');s.call('hud.set',visible=True);low=s.mark();m=s.call('world.place',form=hex(s.base+B.SETS+list(F.B).index(key)))['formId'][2:];s.c(m+'.disable');s.move(m,[0,0,up],0);s.c(m+'.enable');s.c(f'{m}.cf "P1NRCPrefab.Build"');time.sleep(26)
    new=[q for q in s.ours(low,s.mark()) if q[1] in K.P];s.note('rails',len(new),'of',len(D['rails']));st=f"{next(q[0] for q in new if q[1]=='station'):08x}"
    def place(f,p,h=0):r=s.call('world.place',form=hex(f))['formId'][2:];s.c(r+'.disable');s.move(r,p,h);s.c(r+'.enable');return r
    names=[n for n,_ in D['rails']];s.note(list(enumerate(names)))
    pick=[int(v) for v in sys.argv[2:]] or ([names.index('loop')] if 'loop' in names else [])+[next(i for i in range(len(names)-3,0,-1) if K.P[names[i]][7] not in('station','boost','hold','brake'))];hang=[]
    def box(name,i):
        n,w=D['rails'][i];h=45.*w[3];j=[q for q in T.snaps(n) if q[0]=='P-P1NRC-Wire'][-1];p=np.array([w[0],w[1],up+w[2]+B.BASE])+T.turn(j[1],h);d=T.turn(j[2],h)
        r=place(s.base+T.form(name),p.tolist(),math.degrees(math.atan2(-d[0],-d[1]))%360);s.note(name,'on',n,i,r,[round(float(v)) for v in p]);return r,p
    stops=[box('rail_stop',i) for i in pick];blink=box('switch_blink',next(i for i in range(3,len(names)) if i not in pick and K.P[names[i]][7] not in('station','boost')))
    hold=[f'{q[0]:08x}' for q in new if q[1]=='hold'];s.wait(60)
    secs=lambda r:[l.strip() for l in s.c(r+'.sv').splitlines() if 'econds' in l or 'typed' in l.lower()][:3]
    def type_(r,digits):
        s.c(r+'.activate player');time.sleep(1.2);a=s.menus();snap('ask '+r);s.key('Enter',d=.15);time.sleep(1.2)
        for q in digits:s.key(q,d=.1);time.sleep(.45)
        snap('typed '+r);s.key('Enter',d=.1);time.sleep(1.);s.note('asked',r,'MessageBoxMenu' in str(a),secs(r),s.menus())
    s.call('camera.set',mode='first');s.move('player',[170.,256.,up+B.BASE+10],270);s.wait(60)
    t=time.time();s.c(stops[0][0]+'.cf "P1NRCStop.Tell"');time.sleep(.5);flag=lambda:[l.strip() for l in s.c(st+'.sv').splitlines() if l.strip().startswith(('busy','legs =','haltCount','stall','top'))]
    while time.time()-t<90 and 'busy = True' in flag():time.sleep(.2)
    s.note('worked out in %.1f s'%(time.time()-t),flag());snap('told')
    for (r,_),q in zip(stops,('12','5')):type_(r,q)
    for r in hold:type_(r,'8')
    type_(blink[0],'6')
    # the switch by hand: last button; how long is it on
    s.c(blink[0]+'.activate player');time.sleep(1.)
    for _ in range(4):s.key('Down',d=.1);time.sleep(.25)
    state=lambda:s.c(blink[0]+'.getopenstate').split('>>')[-1].strip()[:1];s.key('Enter',d=.1);t=time.time();L_=[]
    while time.time()-t<9:L_.append((round(time.time()-t,1),state()));time.sleep(.2)
    on=[a for a,b in L_ if b in'34'];s.note('switch on from',on[:1],'to',on[-1:])
    s.c(f'{st}.cf "P1NRCStation.BoardBy" 14');t=time.time();P=[];cart=None;low2=s.mark()
    cart=next(f'{i:08x}' for i in range(low2+6,low-60,-1) for q in [s.pos(i)] if q and int(q['baseId'],16)-s.base==B.CART);s.note('cart',cart);was=None;shot=0
    while time.time()-t<40 and not s.c('player.getsitting').split('>>')[-1].strip().startswith('3'):time.sleep(.1)
    s.note('seated after %.1f s'%(time.time()-t),flag());t=time.time()
    while time.time()-t<D['sec']+60:
        p=np.array(s.pos(cart)['position']);now=time.time()-t;P.append([now,*p.tolist()])
        if len(P)>12 and now>shot and np.linalg.norm(p-np.array(P[-9][1:]))<3 and now>6:snap('halt %.0f'%now);shot=now+4;s.note('cart at %.0f'%now,[l.strip() for l in s.c(cart+'.sv').splitlines() if l.strip().lower().startswith(('now','rest','stopped','legs =','timerbase'))])
        if len(P)>60 and now>25 and s.c('player.getsitting').split('>>')[-1].strip().startswith('0'):break
        time.sleep(.06)
    P=np.array(P);v=np.linalg.norm(np.diff(P[:,1:],axis=0),axis=1)/np.diff(P[:,0]);H=[];a=None
    for i,q in enumerate(v):
        if q<12 and a is None:a=i
        if q>=12 and a is not None:
            if P[i,0]-P[a,0]>.8:H.append((round(P[a,0],1),round(P[i,0]-P[a,0],1),[round(float(c-d)) for c,d in zip(P[a,1:],C)]))
            a=None
    s.note('ride %.1f s'%P[-1,0],'halts (at, seconds, where)',H,'top',round(float(np.percentile(v,99))));json.dump(dict(path=P.tolist(),halts=H),open(R/'build/stop.json','w'))
    im=Image.new('RGB',(1920,270*-(-len(out)//4)))
    for i,n in enumerate(out):q=Image.open(s.root/(n+'.png')).convert('RGB').resize((480,270));ImageDraw.Draw(q).text((8,8),n,fill=(255,0,0));im.paste(q,(i%4*480,i//4*270))
    im.save(R/'build/stop.jpg')
if __name__=='__main__':L.run(run,size=(1280,720))
