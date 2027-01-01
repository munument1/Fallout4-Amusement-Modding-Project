"""Never switch collision off (tcl) here: it also stops every animated model.
One of our rides in the game: look at it, let it run, ride it, see it at night.
python test/ship.py <ship|drop|ferris|carousel|big> [out] [ride] [night]   -> build/<ride>_out.jpg, build/<ride>_ride.jpg"""
import sys,json,math,time,re
sys.dont_write_bytecode=True
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'test'),str(R/'src')]
import lab as L,coaster_kit as B,workshop as W,site_
from PIL import Image,ImageDraw
#          animation, middle of the ride, distance, where the player stands
RIDE=dict(ship=('ride_ship',560,2000,(20,420,60,180)),drop=('ride_drop_base',560,1900,(0,-420,60,0)),ferris=('ride_ferris',440,1500,(0,-480,60,0)),carousel=('ride_carousel',300,1900,(0,-760,60,0)),big=('ride_big_ferris',1700,5200,(-900,0,60,90)),wheel=('ride_coaster_wheel',1400,4300,(0,-640,60,0)),teacups=('ride_teacups',300,2400,(0,-1000,60,0)))
name=sys.argv[1];key,MID,DIST,STAND=RIDE[name];todo=sys.argv[2:] or ['out','night','ride'];SEC=json.loads((R/f'build/rides/{key}.json').read_text())['seconds'];N=4;secs=SEC[N] if isinstance(SEC,list) else SEC;GO=f'Go{N}' if isinstance(SEC,list) else 'Go'
def run(x):
    s=W.Shop(x,name);s.boot();C=W.C;out=[];K=list(B.RIDES)
    for t in site_.refs(2300):s.c(t+'.disable')
    def snap(n):x.capture(path=str(s.root/(n+'.png')),timeoutMs=9000);out.append(n)
    def put(k,z=0.):m=s.call('world.place',form=hex(s.base+B.RIDE+K.index(k)))['formId'][2:];s.c(m+'.disable');s.move(m,[0,0,z]);s.c(m+'.enable');return m
    s.call('hud.set',visible=False);m=put(key)
    if name=='drop':
        for i in range(1,N):put('ride_drop_mid',62+256.*i)
        put('ride_drop_top',62+256.*N)
    s.wait(90);s.move('player',[0,1100,160],180);s.wait(20);eye=lambda a,d,h,z=MID,f=40:x.cam([C[0]+d*math.cos(math.radians(a)),C[1]+d*math.sin(math.radians(a)),C[2]+h],[C[0],C[1],C[2]+z],f)
    if 'out' in todo:
        for n,a,d,h in(('front left',-120,DIST,MID+140),('side',-90,DIST*1.05,MID),('back right',60,DIST,MID+340),('near',-105,DIST*.36,190)):eye(a,d,h,MID if n!='near' else 180);snap(n)
        eye(-105,DIST*1.1,MID+80);s.note('go',s.c(m+f'.cf "ObjectReference.PlayGamebryoAnimation" "{GO}" 1 0'));t=time.time()
        while time.time()-t<secs+2:snap('out %05.1fs'%(time.time()-t));time.sleep(max(.05,secs/30))
    if 'night' in todo:
        s.c('set gamehour to 21.5');s.wait(150);eye(-120,DIST,MID+140);snap('night');eye(-105,DIST*.4,230,240);snap('night near');s.c('set gamehour to 12');s.wait(60)
    if 'ride' in todo:
        s.call('camera.set',mode='first');s.move('player',list(STAND[:3]),STAND[3]);s.wait(60);snap('before');s.c(f'{m}.activate player')
        if name=='wheel':time.sleep(1.5);s.note('menu',s.menus());s.call('hud.set',visible=True);snap('menu');s.call('hud.set',visible=False);[s.key(k,d=.4) for k in(['Down','Enter'] if 'roll' in todo else ['Enter'])]
        t=time.time()
        while time.time()-t<secs+5:snap('ride %05.1fs'%(time.time()-t));time.sleep(max(.05,secs/60))
        s.wait(60);snap('after');s.wait(10);a=s.pos('14')['position'];s.call('input.button',key='W',holdMs=600);s.wait(20);b=s.pos('14')['position'];s.note('walked',round(math.dist(a[:2],b[:2])))
    rd=[n for n in out if n[:4]=='ride' or n in('before','after')];ot=[n for n in out if n not in rd]
    for part,keep in(('out',ot),('ride',rd)):
        if not keep:continue
        fix=[n for n in keep if n[-1]!='s'];mv=[n for n in keep if n[-1]=='s'];k=max(1,-(-len(mv)//20));o=fix+mv[::k];im=Image.new('RGB',(1920,270*-(-len(o)//4)))
        for i,n in enumerate(o):b=Image.open(s.root/(n+'.png')).convert('RGB').resize((480,270));ImageDraw.Draw(b).text((8,8),n,fill=(255,0,0));im.paste(b,(i%4*480,i//4*270))
        im.save(R/f'build/{name}_{part}.jpg')
if __name__=='__main__':L.run(run,size=(1280,720))
