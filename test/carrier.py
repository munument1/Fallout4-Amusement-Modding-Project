"""Which carriers can the player be seated in, and how soon after placing them?  python test/carrier.py"""
import sys,time,math
sys.dont_write_bytecode=True
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'test'),str(R/'src')]
import lab as L,workshop as W
def run(x):
    s=W.Shop(x,'carrier');s.boot();C=W.C;up=900.;s.call('camera.set',mode='first');s.c('tcl')
    for n,(who,wait) in enumerate({'ours, waited':(hex(s.base+0x8c1),40),'game, at once':('0x109488',0),'ours, at once':(hex(s.base+0x8c1),0),'game, waited':('0x109488',40)}.values()):
        name=['ours waited','game at once','ours at once','game waited'][n];v=s.call('world.place',form=who)['formId'][2:];s.c(v+'.cf "Actor.EnableAI" 0 0');s.move(v,[600*n,0,up]);s.move('player',[600*n+130,0,up+20]);wait and s.wait(wait)
        a=s.c(v+'.cf "ObjectReference.Is3DLoaded"');s.c(f'player.cf "Actor.SnapIntoInteraction" {v}');got=[]
        for _ in range(5):s.wait(15);got.append(s.c('player.getsitting').split('>>')[-1].strip()[:1])
        q=s.pos('14');s.note(name,v,'3D',a,'sit',got,[round(b-c) for b,c in zip(q['position'],s.pos(v)['position'])]);x.capture(path=str(s.root/(name+'.png')),timeoutMs=9000)
        s.c(v+'.disable');s.wait(40);s.note('left',s.c('player.getsitting')[-5:])
if __name__=='__main__':L.run(run,size=(1280,720))
