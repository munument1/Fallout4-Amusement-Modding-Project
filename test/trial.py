"""Which variant of an animated model moves?  COASTER_TRIAL='ride_t_quat ...' for the kit build too.  python test/trial.py  -> build/trial.jpg"""
import sys,os,time
sys.dont_write_bytecode=True
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'test'),str(R/'src')]
import lab as L,coaster_kit as B,workshop as W,site_
from PIL import Image,ImageDraw
CASES=[c.split(':') for c in sys.argv[1:]]          # model:animation
def run(x):
    s=W.Shop(x,'trial');s.boot();C=W.C;K=list(B.RIDES);o=[]
    for t in site_.refs(2300):s.c(t+'.disable')
    s.call('hud.set',visible=False);s.c('tcl');s.move('player',[0,1100,160],180)
    for k,g in CASES:
        m=s.call('world.place',form=hex(s.base+B.RIDE+K.index(k)))['formId'][2:];s.c(m+'.disable');s.move(m,[0,0,0]);s.c(m+'.enable');s.wait(120);d=4200 if 'wheel' in k else 2000;x.cam([C[0]-300,C[1]-d,C[2]+700],[C[0],C[1],C[2]+500],40)
        r=s.c(m+f'.cf "ObjectReference.PlayGamebryoAnimation" "{g}" 1 0');s.note(k,g,repr(r))
        for t in range(6):n=f'{k} {t}';x.capture(path=str(s.root/(n+'.png')),timeoutMs=9000);o.append(n);time.sleep(1.2)
        s.c(m+'.disable');s.wait(30)
    im=Image.new('RGB',(1920,180*len(CASES)))
    for i,n in enumerate(o):b=Image.open(s.root/(n+'.png')).convert('RGB').resize((320,180));ImageDraw.Draw(b).text((6,6),n,fill=(255,0,0));im.paste(b,(i%6*320,i//6*180))
    im.save(R/'build/trial.jpg')
if __name__=='__main__':L.run(run,size=(1280,720))
