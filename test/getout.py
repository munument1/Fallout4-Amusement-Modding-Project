"""How does the player leave the carrier?  python test/getout.py"""
import sys,time,math
sys.dont_write_bytecode=True
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'test'),str(R/'src')]
import lab as L,workshop as W
def run(x):
    s=W.Shop(x,'getout');s.boot();C=W.C;s.call('camera.set',mode='first');ways={'console activate':['{v}.activate player'],'script activate, default false':['{v}.cf "ObjectReference.Activate" 14 0'],'script activate, default true':['{v}.cf "ObjectReference.Activate" 14 1'],'after a move':['{v}.cf "ObjectReference.TranslateTo" %f %f %f 0 0 40 200 0'%(C[0]+300,C[1]+300,C[2]+500),'WAIT','{v}.cf "ObjectReference.StopTranslation"','{v}.cf "ObjectReference.Activate" 14 0'],'after a move, console':['{v}.cf "ObjectReference.TranslateTo" %f %f %f 0 0 40 200 0'%(C[0]+500,C[1]+300,C[2]+500),'WAIT','{v}.cf "ObjectReference.StopTranslation"','{v}.activate player']}
    for n,(k,cs) in enumerate(ways.items()):
        v=s.call('world.place',form=hex(s.base+0x8c1))['formId'][2:];s.c(v+'.cf "Actor.EnableAI" 0 0');s.move(v,[250*n-700,0,500]);s.wait(8);s.c(f'player.cf "Actor.SnapIntoInteraction" {v}');s.wait(60);a=s.c('player.getsitting')[-4:]
        for c in cs:
            if c=='WAIT':s.wait(90)
            else:s.note('   ',c[:60].format(v=v),'->',str(s.c(c.format(v=v)))[-80:]);s.wait(5)
        got=[]
        for _ in range(4):s.wait(30);got.append(s.c('player.getsitting').split('>>')[-1].strip()[:1])
        p=s.pos('14')['position'];s.call('input.button',key='W',holdMs=700);s.wait(20);q=s.pos('14')['position'];s.note(k,'| seated',a,'| after',got,'| at',[round(b-c) for b,c in zip(p,C)],'| walked %.0f'%math.dist(p[:2],q[:2]),s.menus());s.c(v+'.disable')
if __name__=='__main__':L.run(run,size=(1280,720))
