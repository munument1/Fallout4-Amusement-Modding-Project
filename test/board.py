"""Boarding with the real E key: the ticket machine of every ride, the cart of a coaster, the panel and the car of the monorail.
Also that the rest of a ride does not answer.   python test/board.py [rides] [coaster] [mono]  -> build/board.jpg"""
import sys,json,math,time
sys.dont_write_bytecode=True
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'test'),str(R/'src')]
import lab as L,prefabs as F,coaster_kit as B,workshop as W,site_
from PIL import Image,ImageDraw
def run(x):
    todo=sys.argv[1:] or ['rides','coaster','mono'];s=W.Shop(x,'board');s.boot();C=W.C;out=[];bad=[]
    for t in site_.refs(2300):s.c(t+'.disable')
    def snap(n):x.capture(path=str(s.root/(n.replace(' ','_')+'.png')),timeoutMs=9000);out.append(n)
    def put(f,p,h=0):m=s.call('world.place',form=hex(s.base+f))['formId'][2:];s.c(m+'.disable');s.move(m,p,h);s.c(m+'.enable');return m
    def test(n,ok):s.note('OK ' if ok else 'BAD',n);ok or bad.append(n)
    menu=lambda:'MessageBoxMenu' in str(s.menus());sit=lambda:s.c('player.getsitting').split('>>')[-1].strip()[:1]
    def stand(p,h,z=6,x_=0):s.move('player',[p[0],p[1],p[2]+z],h);s.wait(40);s.c(f'player.setangle x {x_}');s.wait(15)
    def go(m,base,x_,y_,a):          # a place seen from a ride that stands at base, looking along the turned booth
        return [base[0]+x_,base[1]+y_,base[2]]
    parts=[];s.call('hud.set',visible=True);s.call('camera.set',mode='first')
    if 'rides' in todo:
        for key in [k for k in sys.argv if k[:5]=='ride_'] or ('ride_ship','ride_carousel','ride_ferris','ride_drop_base','ride_coaster_wheel','ride_big_ferris'):
            p=json.loads((R/f'build/rides/{key}.json').read_text());bx,by,a=p.get('booth',B.BIGBOOTH);m=put(B.RIDE+list(B.RIDES).index(key),[0,0,0])
            if key=='ride_drop_base':
                for i in range(1,3):parts.append(put(B.RIDE+list(B.RIDES).index('ride_drop_mid'),[0,0,62+256.*i]))
                parts.append(put(B.RIDE+list(B.RIDES).index('ride_drop_top'),[0,0,62+256.*3]))
            s.wait(150);h=math.radians(a);d=110.;q=[bx-d*math.sin(h),by-d*math.cos(h),0.];stand(q,a%360);snap(key+' machine')
            s.key('E',d=.1);time.sleep(1.3);test(key+': the machine asks',menu());snap(key+' menu')
            if menu():
                s.key('Enter',d=.15);t=time.time()
                while time.time()-t<25 and 'played = True' not in s.c(m+'.sv'):time.sleep(.2)
                test(key+': it runs','played = True' in s.c(m+'.sv'));time.sleep(3);snap(key+' ride');s.c(m+'.cf "P1NRCRide.CancelRide"');time.sleep(2)
            lo=p['lo'];stand([0,lo[1]-90 if key!='ride_big_ferris' else -900,0],0 if key!='ride_big_ferris' else 0);snap(key+' elsewhere');s.key('E',d=.1);time.sleep(1.);test(key+': the rest is silent',not menu())
            if menu():s.key('Escape',d=.1);time.sleep(.5)
            s.c(m+'.cf "P1NRCRide.Unhang"');s.c(m+'.disable');[s.c(q+'.disable') for q in parts];parts.clear();s.wait(40)
    if 'coaster' in todo:
        low=s.mark();m=put(B.SETS+list(F.B).index('wizard'),[0,0,120.]);s.c(f'{m}.cf "P1NRCPrefab.Build"');time.sleep(22);new=s.ours(low,s.mark());st=f"{next(q[0] for q in new if q[1]=='station'):08x}";s.wait(60)
        stand([170.,256.,120+B.BASE],270,x_=32);snap('cart');s.key('E',d=.1);t=time.time()
        while time.time()-t<15 and sit()!='3':time.sleep(.1)
        test('coaster: the cart takes the player',sit()=='3');time.sleep(4);snap('cart ride');t=time.time()
        while time.time()-t<90 and sit()!='0':time.sleep(.3)
        time.sleep(3);snap('cart after');test('coaster: back on the platform',sit()=='0');s.key('E',d=.1);time.sleep(1.5);snap('cart or station again');s.note('after',s.menus(),sit())
        stand([170.,60.,120+B.BASE],180,x_=50);s.key('E',d=.1);time.sleep(1.);snap('station');s.note('station menu',s.menus());menu() and s.key('Escape',d=.1);time.sleep(1)
    if 'mono' in todo:
        sys.path.insert(0,str(R/'film'));import film,rides_film as RF,types;g=dict(W=W,B=B,C=C,json=json,place=lambda s_,f,p,h=0.:put(f-s.base,p,h))
        RF.__dict__.update(g);st=RF.line(s);at=lambda x_,y,z:RF.spot(st[0],x_,y,z);s.wait(120);h=st[0][2]
        stand(at(225,256,50),h-90,0,28);snap('panel');s.key('E',d=.1);time.sleep(2);snap('called');t=time.time()
        while time.time()-t<60 and not any('CarState = 3' in l for l in s.c(st[0][0]+'.sv').splitlines()):time.sleep(.5)
        s.note('car after %.0f s'%(time.time()-t));time.sleep(2);stand(at(225,175,50),h-90,0,12);snap('car');s.key('E',d=.1);time.sleep(1.5);snap('car menu');test('mono: the car asks where to',menu());s.key('Enter',d=.15);t=time.time()
        while time.time()-t<25 and sit()!='3':time.sleep(.2)
        test('mono: the car takes the player',sit()=='3');time.sleep(5);snap('car ride')
    s.note('FAILED' if bad else 'ALL OK',bad);im=Image.new('RGB',(1920,270*-(-len(out)//4)))
    for i,n in enumerate(out):q=Image.open(s.root/(n.replace(' ','_')+'.png')).convert('RGB').resize((480,270));ImageDraw.Draw(q).text((8,8),n,fill=(255,0,0));im.paste(q,(i%4*480,i//4*270))
    im.save(R/'build/board.jpg')
if __name__=='__main__':L.run(run,size=(1280,720))
