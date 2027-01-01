"""Rail switches in the game: a finished coaster, a generator and lamps on wires; the cart passes an On switch and later an Off switch.
python test/switch.py [coaster]   -> build/switch.jpg"""
import sys,json,math,time
sys.dont_write_bytecode=True
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'test'),str(R/'src')]
import lab as L,pieces as K,prefabs as F,coaster_kit as B,workshop as W,stand as T,numpy as np
from PIL import Image,ImageDraw
GEN,LAMP,CABLE=0x30386,0xd38d4,0x1d971
def run(x):
    key=(sys.argv[1:] or ['launch'])[0];s=W.Shop(x,'switch');s.boot();C=W.C;D=F.load()[key];up=300.;out=[]
    def snap(n):x.capture(path=str(s.root/(n+'.png')),timeoutMs=9000);out.append(n)
    s.call('hud.set',visible=False);low=s.mark();m=s.call('world.place',form=hex(s.base+B.SETS+list(F.B).index(key)))['formId'][2:];s.c(m+'.disable');s.move(m,[0,0,up],0);s.c(m+'.enable');s.c(f'{m}.cf "P1NRCPrefab.Build"');time.sleep(26)
    new=[q for q in s.ours(low,s.mark()) if q[1] in K.P];s.note('rails',len(new),'of',len(D['rails']));st=f"{next(q[0] for q in new if q[1]=='station'):08x}"
    def place(f,p,h=0):
        r=s.call('world.place',form=hex(f))['formId'][2:];s.c(r+'.disable');s.move(r,p,h);s.c(r+'.enable');return r
    plain=[i for i,(n,_) in enumerate(D['rails']) if 0<i and K.P[n][7] not in('station','boost')];a,b=plain[2],plain[len(plain)//2+2];hang={}
    for name,i in(('switch_on',a),('switch_off',b),('switch_blink',plain[len(plain)//4+1])):
        n,w=D['rails'][i];z,h=B.F.BASE if hasattr(B.F,'BASE') else B.BASE,45.*w[3];P=T.snaps(n);j=next(q for q in P if q[0]=='P-P1NRC-Wire' );p=np.array([w[0],w[1],up+w[2]+B.BASE])+T.turn(j[1],h);d=T.turn(j[2],h);yaw=(math.degrees(math.atan2(-d[0],-d[1])))%360
        r=place(s.base+T.form(name),p.tolist(),yaw);hang[name]=(r,p,d);s.note(name,'on',n,i,'at',[round(v) for v in p],r)
    def link(v):
        for _ in range(12):
            s.c(f'{v}.setlinkedref 161f4b 54ba6')
            if '161f4b' in s.c(f'{v}.getlinkedref 54ba6').lower():return
            s.wait(12)
        s.note('no link',v)
    for k in hang:s.c(f'{hang[k][0]}.cf "P1NRCSwitch.Rest"') if k!='switch_off' else 0
    e=hang['switch_on'];side=np.array([-e[2][1],e[2][0],0]);q=e[1]+e[2]*60+np.array([0,0,-330])
    def ground(p):s.move('player',(p[0],p[1],p[2]));s.wait(70);return s.pos('14')['position'][2]-C[2]
    spots=[e[1]+e[2]*(150+60*(k%2))+side*(k-2)*190 for k in range(5)];spots=[(v[0],v[1],ground(v)) for v in spots];g=e[1]+e[2]*60;gen=place(GEN,(g[0],g[1],ground(g)))
    lamps=[place(LAMP,v,math.degrees(math.atan2(-e[2][0],-e[2][1]))) for v in spots];s.wait(60);s.note('lamps',[[round(a) for a in v] for v in spots])
    for v in(gen,*lamps,*[h[0] for h in hang.values()]):link(v)
    wire=lambda a_,b_:s.note('wire',a_,b_,s.c(f'{a_}.cf "ObjectReference.AttachWire" {b_} {CABLE:x}')[-160:])
    wire(gen,e[0]);o=hang['switch_off'];wire(e[0],hang['switch_blink'][0]) if 0 else None
    for v in lamps:wire(e[0],v)
    s.wait(40)
    for v in(gen,e[0],*lamps):s.c(f'{v}.cf "ObjectReference.TransmitConnectedPower"')
    s.wait(60)
    def state(n):s.note(n,'open',[s.c(hang[k][0]+'.getopenstate').split('>>')[-1].strip() for k in hang],'powered',[s.c(v+'.ispowered').split('>>')[-1].strip() for v in(gen,e[0],*lamps)])
    eye=e[1]+e[2]*900+side*330+np.array([0,0,60]);look=lambda f=70:x.cam([C[i]+eye[i] for i in range(3)],[C[i]+(e[1]+e[2]*60+np.array([0,0,-130]))[i] for i in range(3)],f)
    near=lambda k:(lambda h:(x.cam([C[i]+(h[1]+h[2]*95+np.array([-h[2][1],h[2][0],0])*45+[0,0,20])[i] for i in range(3)],[C[i]+h[1][i] for i in range(3)],60),time.sleep(.6),snap('near '+k)))(hang[k])
    for k in hang:near(k)
    s.c('set gamehour to 20.3');s.wait(60)
    look();time.sleep(1);state('before');snap('before')
    s.c(f'{e[0]}.playgamebryoanimation x') if 0 else None
    s.c(f'{e[0]}.activate player');time.sleep(2);state('by hand on');snap('by hand on');s.c(f'{e[0]}.activate player');time.sleep(2);state('by hand off');snap('by hand off')
    s.call('camera.set',mode='first');s.move('player',[170.,256.,up+B.BASE-60+70],270);s.wait(40);s.c(f'{st}.activate player');time.sleep(1.);s.note('menu',s.menus());s.key('Enter',d=.3);time.sleep(4);look();t=time.time();k=0;was=None
    while time.time()-t<D['sec']+26:
        now=[s.c(hang[n][0]+'.getopenstate').split('>>')[-1].strip() for n in hang]
        if now!=was or k%6==0:snap('t%02d %s'%(time.time()-t,'' if now==was else 'change'));s.note('t %.1f'%(time.time()-t),now,s.c(lamps[0]+'.ispowered').split('>>')[-1].strip())
        was=now;k+=1;time.sleep(.25)
    state('after');im=Image.new('RGB',(1920,270*-(-len(out)//4)))
    for i,n in enumerate(out):q=Image.open(s.root/(n+'.png')).convert('RGB').resize((480,270));ImageDraw.Draw(q).text((8,8),n,fill=(255,0,0));im.paste(q,(i%4*480,i//4*270))
    im.save(R/'build/switch.jpg')
if __name__=='__main__':L.run(run,size=(1280,720))
