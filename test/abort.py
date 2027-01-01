"""Rides that are broken off: a rail moved, the cart stopped, a save loaded in the middle.  The player must always end up on his feet and free.
python test/abort.py coaster | ship | mono"""
import sys,time,math,re
sys.dont_write_bytecode=True
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'film'),str(R/'test'),str(R/'src')]
import lab as L,workshop as W,film as M,scenes as S,rides_film as F
B=M.B;C=W.C
val=lambda t:t.split('>>')[-1].strip()
def run(x):
    what=sys.argv[1];s=W.Shop(x,'abort-'+what);s.boot();S.base(s);sit=lambda:val(s.c('player.getsitting'))
    def until(f,sec):
        t=time.time()
        while time.time()-t<sec:
            try:
                if f():return time.time()-t
            except RuntimeError as e:print('   the game is busy',round(time.time()-t),str(e)[-60:],flush=True)
            time.sleep(.25)
        return None
    def state(m,names):
        if not m:return 'no reference'
        v=s.c(m+'.sv');return re.findall(r'\b((?:%s) = [^\n]*)'%'|'.join(names),v)
    def free(tag,m,names):
        t=until(lambda:sit()=='0.00' or sit()=='0',95);time.sleep(4);p=[round(a-b) for a,b in zip(s.pos('14')['position'],C)];s.key('W',d=.6);time.sleep(.5);q=[round(a-b) for a,b in zip(s.pos('14')['position'],C)]
        print(tag,'| on his feet after',t and round(t,1),'| at',p,'walks',round(math.dist(p,q)),'|',state(m,names),flush=True)
    def reload(tag):
        s.c('save p1nlab');time.sleep(6);print(tag,'saved, sitting',sit(),flush=True);s.c('load p1nlab');time.sleep(3);x.capture(path=str(R/'build/load.png'),timeoutMs=9000);s.key('Enter',d=1.5);print('loading',until(lambda:'LoadingMenu' in str(s.menus()),20),s.menus(),flush=True);t=until(lambda:'LoadingMenu' not in str(s.menus()) and 'HUDMenu' in str(s.menus()),90);print(tag,'loaded',t and round(t+4),flush=True);time.sleep(3)
    if what=='coaster':
        low,up,cart,st=M.lay(s,'eight');names=['closed','busy','riding','boarding','leaving','hold','carrier']
        def start():
            s.call('camera.set',mode='first');s.move('player',[170.,256.,up+B.BASE+10],270);s.wait(60);s.c(f'{st}.activate player');time.sleep(1.2);s.key('Enter',d=.3);print('seated',until(lambda:sit()[:1]=='3',12),flush=True);time.sleep(7)
        def again():
            s.c(f'{st}.cf "P1NRCStation.Connect" {st}');print('connected again',until(lambda:'closed = True' in str(state(st,['closed'])),60),flush=True);time.sleep(2)
        start();free('ride to the end',st,names)
        start();reload('coaster');free('save loaded',st,names)
        start();c=M.find(s,low-1,0x8c0);s.c(f'{c}.cf "ObjectReference.StopTranslation"');free('cart stopped',st,names)
        start();r=next(f'{i:08x}' for i,k,*_ in s.ours(low,s.mark()) if k=='right' or k=='left');s.c(f'{r}.cf "P1NRCRail.Changed"');free('rail moved',st,names)
        again();start();free('ride after reconnecting',st,names)
    if what=='ship':
        m=F.ride(s,'ride_ship');P=F.people(s,5,(0,-780,60),1);names=['interrupted','sleeping','runID','hold','guests','carrier']
        runs=[0]
        def start(player):
            s.call('camera.set',mode='first');s.move('player',(20,420,60),180);s.wait(60);s.c(m+f'.cf "P1NRCRide.Board" "{"true" if player else "false"}"');old=runs[0];print('moves',until(lambda:'Sleeping = True' in s.c(m+'.sv'),50),flush=True);time.sleep(5)
        def folk():return [(val(s.c(r+'.getrestrained')),val(s.c(r+'.getsitting'))) for r in P]
        start(False);print('riders',folk(),flush=True);s.c(m+'.cf "P1NRCRide.CancelRide"');time.sleep(12);print('ride moved while watching',folk(),state(m,names),flush=True)
        start(True);reload('ship');free('save loaded',m,names);print(folk(),flush=True)
        start(True);free('to the end' ,m,names) if False else (s.c(m+'.cf "P1NRCRide.CancelRide"'),free('ride moved',m,names));print(folk(),flush=True)
if __name__=='__main__':L.run(run,size=(1280,720))
