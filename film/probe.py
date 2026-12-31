"""Before filming: how fast can hidden pictures be saved, can the trees be cleared, how does a rider look from outside?  python film/probe.py"""
import sys,time,math
sys.dont_write_bytecode=True
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'test'),str(R/'src')]
import lab as L,workshop as W,coaster_kit as B,prefabs as F
def run(x):
    s=W.Shop(x,'filmprobe');s.boot();C=W.C
    snap=lambda n:x.capture(path=str(s.root/(n+'.png')),timeoutMs=9000);view=lambda n:(x.cam([C[0]-3500,C[1]-3500,C[2]+2600],[C[0]+500,C[1]+300,C[2]+100],60),snap(n))
    s.open();s.note('scrapall',s.c('scrapall')[-200:]);time.sleep(6);s.shut();s.wait(60);s.call('hud.set',visible=False);view('after scrapall')
    t=time.time();[snap('speed') for _ in range(40)];s.note('hidden pictures a second %.1f'%(40/(time.time()-t)))
    t=time.time();[(x.cam([C[0]-3500+i,C[1]-3500,C[2]+2600],[C[0],C[1],C[2]],0),snap('speed')) for i in range(40)];s.note('with a moving camera %.1f'%(40/(time.time()-t)))
    low=s.mark();m=s.call('world.place',form=hex(s.base+B.SETS))['formId'][2:];s.c(m+'.disable');s.move(m,[0,0,300]);s.c(m+'.enable');s.wait(10);s.c(f'{m}.cf "P1NRCPrefab.Build"');cart=st=None;t=time.time()
    while time.time()-t<70 and not cart:
        time.sleep(1)
        for i in range(low,s.mark()+1):
            g=s.pos(i);b=g and int(g['baseId'],16)-s.base
            if b==0x8c0:cart=f'{i:08x}'
            if b==B.PIECE['station']:st=f'{i:08x}'
    s.note('cart',cart,st);s.c('tcl');s.move('player',[170,256,300],270);s.wait(40);s.c(st+'.activate player');time.sleep(1);s.key('Enter',d=.1);time.sleep(5);s.c('sgtm 0.15')
    for i in range(24):
        p=x.pos(cart)['position'];x.cam([p[0]+420,p[1]-420,p[2]+160],[p[0],p[1],p[2]+50],0);snap('ride%02d'%i)
    s.c('sgtm 1')
if __name__=='__main__':L.run(run,size=(1920,1080))
