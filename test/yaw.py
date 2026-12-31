"""Which way round does an actor carrier turn between two written headings?  python test/yaw.py"""
import sys,time,math
sys.dont_write_bytecode=True
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'test'),str(R/'src')]
import lab as L,workshop as W
def run(x):
    s=W.Shop(x,'yaw');s.boot();C=W.C;s.call('camera.set',mode='first')
    H=lambda w:round(math.degrees(s.pos(w)['angle'][2]),1)
    for a,m,m2,b in ((160,179.5,-179.5,-160),(-160,-179.5,179.5,160)):
        v=s.call('world.place',form=hex(s.base+0x8c1))['formId'][2:];s.c(v+'.cf "Actor.EnableAI" 0 0');s.move(v,[0,0,700],a);s.wait(20);s.c(f'player.cf "Actor.SnapIntoInteraction" {v}');s.wait(70);s.note('seated',s.c('player.getsitting')[-5:],H(v),H('14'))
        z=[]
        for k,(yy,ang) in enumerate(((200,m),(400,b))):
            if k:s.c(f'{v}.cf "ObjectReference.SetAngle" 0 0 {m2}')
            s.c(f'{v}.cf "ObjectReference.TranslateTo" {C[0]+yy} {C[1]} {C[2]+700} 0 0 {ang} 200 0')
            for _ in range(13):s.wait(5);z.append((H(v),H('14'),round(s.pos('14')['position'][0]-C[0])))
        s.note(a,'over the edge to',b,z,'sit',s.c('player.getsitting')[-5:]);s.c(v+'.cf "Actor.EnableAI" 1 0');s.c(v+'.activate player');s.wait(170);s.note('out',s.c('player.getsitting')[-5:]);s.c(v+'.disable')
if __name__=='__main__':L.run(run,size=(1280,720))
