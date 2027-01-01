"""The mine cart as a choice: a small ready-made coaster is ridden with the rocket, the cart is changed in the station's menu, ridden again and changed back.
Then the monorail in its Vault-Tec paint: a station, a called car, from outside and from the seat.
python test/newcart.py [cart] [mono]  -> build/newcart.jpg, build/newmono.jpg"""
import sys,math,time
sys.dont_write_bytecode=True
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'test'),str(R/'film'),str(R/'src')]
import lab as L,workshop as W,film as M,prefabs as F,coaster_kit as B
from PIL import Image,ImageDraw
todo=sys.argv[1:] or ['cart','mono'];KEY=next(iter(F.B))
def run(x):
    s=W.Shop(x,'newcart');s.boot();C=W.C;bad=[];out=[]
    def test(n,ok):s.note('OK ' if ok else 'BAD',n);ok or bad.append(n)
    def snap(n):p=s.root/f'{len(out)}.png';x.capture(path=str(p),timeoutMs=9000);out.append((n,p))
    def sheet(f):
        im=Image.new('RGB',(1920,360*-(-len(out)//3)))
        for i,(n,p) in enumerate(out):q=Image.open(p).convert('RGB').resize((640,360));ImageDraw.Draw(q).text((8,8),n,fill=(255,0,0));im.paste(q,(i%3*640,i//3*360))
        im.save(R/f'build/{f}.jpg');out.clear()
    sit=lambda:s.c('player.getsitting').split('>>')[-1].strip()[:1];KIND={B.CART:'rocket',B.MINE:'mine'};M.clear(s);s.call('hud.set',visible=False)
    if 'cart' in todo:
        up=M.UP[F.B[KEY][3]];low=s.mark();D=F.load()[KEY];m=s.call('world.place',form=hex(s.base+B.SETS+list(F.B).index(KEY)))['formId'][2:]
        def carts():return [(f'{i:08x}',KIND[int(g['baseId'],16)-s.base]) for i in range(low,s.mark()+6) for g in [s.pos(i)] if g and int(g['baseId'],16)-s.base in KIND and ' 0' in s.c(f'{i:x}.getdisabled').replace('0.00',' 0')]
        s.c(m+'.disable');s.move(m,[0,0,up]);s.c(m+'.enable');s.wait(10);s.c(f'{m}.cf "P1NRCPrefab.Build"');t=time.time()
        while time.time()-t<100 and not carts():time.sleep(2)
        s.wait(60);test(f'{KEY}: starts with the rocket',[k for _,k in carts()]==['rocket']);st=M.find(s,low,B.PIECE['station'])
        def ride(n):
            c=carts()[0][0];h=s.pos(c)['position'];x.cam([h[0]-240,h[1]+150,h[2]+110],[h[0],h[1],h[2]+45],55);s.wait(15);snap(n+' at rest');out[-1][1].exists() and n=='mine' and ((R/'build/film11/mine-cart').mkdir(parents=True,exist_ok=True),(R/'build/film11/mine-cart/00000.png').write_bytes(out[-1][1].read_bytes()));s.call('camera.set',mode='first');s.move('player',[170.,256.,up+B.BASE+10],270);s.wait(40);s.c(f'{st}.cf "P1NRCStation.BoardBy" 14');t=time.time()
            while time.time()-t<15 and sit()!='3':time.sleep(.05)
            test(f'{n}: the player sits',sit()=='3');snap(n+' seated');t=time.time();far=0;k=0;gap=[]
            while time.time()-t<D['sec']*1.35+14:
                p,q=s.pos(c)['position'],s.pos('14')['position'];far=max(far,math.dist(p,h));gap.append(math.dist(p,q));k+=1
                if k%25==0:snap('%s %.0f s'%(n,time.time()-t))
                if far>500 and sit()!='3':break
                time.sleep(.05)
            s.note(n,'%.0f s (plan %.0f)'%(time.time()-t,D['sec']),'farthest %.0f'%far,'player to cart at most %.0f'%max(gap[:-8] or gap));time.sleep(3);test(f'{n}: whole round and out again',far>800 and sit()=='0' and math.dist(s.pos(c)['position'],h)<40)
        def change(to):
            s.call('camera.set',mode='first');s.wait(50);s.c(f'{st}.activate player');time.sleep(1.3);s.call('hud.set',visible=True);snap('menu');test('the station asks','MessageBoxMenu' in str(s.menus()))
            for _ in range(2):s.key('Down',d=.08);time.sleep(.25)
            snap('third line');s.key('Enter',d=.1);s.call('hud.set',visible=False);t=time.time()
            while time.time()-t<40 and [k for _,k in carts()]!=[to]:time.sleep(1)
            s.note('carts now',carts());test(f'the {to} stands there',[k for _,k in carts()]==[to]);time.sleep(3)
        ride('rocket');change('mine');ride('mine');change('rocket');sheet('newcart')
    if 'mono' in todo:
        M.clear(s);N=list(B.MONOS)
        def put(k,p,h=0):m=s.call('world.place',form=hex(s.base+B.MONO+N.index(k)))['formId'][2:];s.c(m+'.disable');s.move(m,p,h);s.c(m+'.enable');return m
        a=put('mono_station',[0.,0.,300.]);[put('mono_long',[0.,512.+512*i,300.]) for i in range(3)];put('mono_station',[0.,2048.,300.]);s.move('player',[230.,200.,350.],-60);s.wait(90)
        look=lambda p,q,f=45:x.cam([C[i]+p[i] for i in range(3)],[C[i]+q[i] for i in range(3)],f)
        look((900,-700,760),(0,256,380));snap('station');s.call('camera.set',mode='first');s.wait(20);s.c(a+'.activate player');t=time.time()
        while time.time()-t<22:time.sleep(1)
        for n,p,q in(('car side',(-520,60,480),(0,256,400)),('car front',(-260,900,520),(0,256,400)),('car near',(330,-60,470),(0,256,400))):look(p,q);s.wait(10);snap(n)
        # ride to the other station; the view key goes to the front window and back
        s.call('camera.set',mode='first');s.move('player',[230.,200.,350.],-60);s.wait(60);s.c(a+'.cf "P1NRCMono.Travel" 14 false false');t=time.time()
        while time.time()-t<30 and sit()!='3':time.sleep(.1)
        test('monorail: the player sits',sit()=='3');time.sleep(5);s.call('hud.set',visible=True);snap('seat, with the message');s.call('hud.set',visible=False)
        for n in('front','seat again','front again'):s.key('V',d=.1);time.sleep(.6);snap('view key: '+n)
        t=time.time()
        while time.time()-t<60 and sit()!='0':time.sleep(.5)
        test('monorail: out again',sit()=='0');time.sleep(1);snap('after the ride');s.key('V',d=.1);time.sleep(1);snap('view key on foot');s.key('V',d=.1);time.sleep(.5)
        s.c('set gamehour to 21.5');s.wait(150);look((900,-700,760),(0,256,380));snap('night');s.c('set gamehour to 12');sheet('newmono')
    s.note('FAILED' if bad else 'ALL OK',bad)
if __name__=='__main__':L.run(run,size=(1920,1080))
