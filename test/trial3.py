"""Which step of the test stops the animation?  Adds one step at a time and measures how much the picture changes."""
import sys,time
sys.dont_write_bytecode=True
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'test'),str(R/'src')]
import lab as L,coaster_kit as B,workshop as W,site_
import numpy as np
from PIL import Image
def run(x):
    s=W.Shop(x,'trial');s.boot();C=W.C;K=list(B.RIDES);n=[0]
    def place(cycle=False,move=False):
        m=s.call('world.place',form=hex(s.base+B.RIDE+K.index('ride_ship')))['formId'][2:];s.wait(60)
        if cycle:s.c(m+'.disable');s.wait(10)
        if move:s.move(m,[0,0,0])
        if cycle:s.c(m+'.enable')
        s.wait(90);return m
    def play(tag,m,go=1):
        x.cam([C[0]-300,C[1]-2000,C[2]+700],[C[0],C[1],C[2]+500],40)
        if go:s.c(f'{m}.cf "ObjectReference.PlayGamebryoAnimation" "Go" true 0.0')
        time.sleep(5);im=[]
        for _ in range(3):
            n[0]+=1;f=s.root/f'{n[0]:03}.png';x.capture(path=str(f),timeoutMs=9000);im.append(np.asarray(Image.open(f).convert('L').resize((320,180)),float)[60:]);time.sleep(.7)
        d=max((abs(im[0]-im[1])>40).sum(),(abs(im[1]-im[2])>40).sum());s.note(tag,'moves' if d>250 else 'STILL',int(d))
    s.move('player',[0,-400,60],0);s.wait(60)
    m=place();play('plain',m);s.c(m+'.disable')
    m=place(move=True);play('moved',m);s.c(m+'.disable')
    m=place(True,True);play('disabled, moved, enabled',m);s.c(m+'.disable')
    s.call('hud.set',visible=False);m=place();play('no hud',m);s.c(m+'.disable')
    s.c('tcl');m=place();play('tcl',m);s.move('player',[0,1100,160],180);s.wait(30);play('tcl, player at 1100',m);s.c(m+'.disable')
    for t in site_.refs(2300):s.c(t+'.disable')
    m=place();play('trees gone',m);s.c(m+'.disable')
    m=place(True,True);play('all together',m)
if __name__=='__main__':L.run(run,size=(1280,720))
