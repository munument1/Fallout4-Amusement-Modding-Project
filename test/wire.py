"""Finds out how a test can lay a wire without the workshop's hands: generator, our switch, lamp."""
import sys,time
sys.dont_write_bytecode=True
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'test'),str(R/'src')]
import lab as L,coaster_kit as B,workshop as W,stand as T
def run(x):
    s=W.Shop(x,'wire');s.boot();C=W.C
    def place(f,p,h=0):r=s.call('world.place',form=hex(f))['formId'][2:];s.c(r+'.disable');s.move(r,p,h);s.c(r+'.enable');return r
    P=lambda v:s.c(v+'.ispowered').split('>>')[-1].strip()
    def go(tag,lamp,how):
        g=place(0x30386,(-150,300,60));w=place(s.base+T.form('switch_on'),(0,300,140));l=place(lamp,(150,300,60));s.wait(60);o=[]
        for r in(g,w):s.c(f'{r}.cf "ObjectReference.SetLinkedRef" 161f4b 54ba6')
        o.append(how(l));s.wait(20);o.append(s.c(f'{l}.getlinkedref 54ba6')[-60:])
        for a,b in((g,w),(w,l)):s.c(f'{a}.cf "ObjectReference.AttachWire" {b} 1d971')
        s.wait(60);p=[P(r) for r in(g,w,l)];x.capture(path=str(s.root/(tag+' on.png')),timeoutMs=9000)
        s.c(f'{w}.cf "P1NRCSwitch.Set" 0');s.wait(80);x.capture(path=str(s.root/(tag+' off.png')),timeoutMs=9000);s.note(tag,o,'on',p,'off',[P(r) for r in(g,w,l)])
        for r in(g,w,l):s.c(r+'.disable');s.c(r+'.markfordelete')
        s.wait(20)
    s.move('player',(0,-60,60));s.call('camera.set',mode='first')
    A=lambda f:lambda l:s.c(f.format(l=l))[-150:]
    go('console',0xd38d4,A('{l}.setlinkedref 161f4b 54ba6'))
    go('box',0x1f59ac,A('{l}.cf "ObjectReference.SetLinkedRef" 161f4b 54ba6'))
    go('bulb',0x560e1,A('{l}.cf "ObjectReference.SetLinkedRef" 161f4b 54ba6'))
    go('strobe',0x22d9d8,A('{l}.cf "ObjectReference.SetLinkedRef" 161f4b 54ba6'))
if __name__=='__main__':L.run(run,size=(1280,720))
