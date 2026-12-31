"""Reads the carrier's own angles during a ride and tries what makes the view lean.  python test/lean.py <key>"""
import sys,time,math,re
sys.dont_write_bytecode=True
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'test'),str(R/'src')]
import lab as L,workshop as W,coaster_kit as B,prefabs as F
from PIL import Image,ImageDraw
def run(x):
    key=sys.argv[1];s=W.Shop(x,'lean-'+key);s.boot();up=300.;s.call('hud.set',visible=True);low=s.mark();m=s.call('world.place',form=hex(s.base+B.SETS+list(F.B).index(key)))['formId'][2:];s.c(m+'.disable');s.move(m,[0,0,up]);s.c(m+'.enable');s.c(f'{m}.cf "P1NRCPrefab.Build"')
    def find(base):
        for i in range(s.mark(),low-1,-1):
            g=s.pos(i)
            if g and int(g['baseId'],16)-s.base==base:return f'{i:08x}'
    t=time.time();cart=None
    while time.time()-t<80 and not cart:time.sleep(2);cart=find(0x8c0)
    st=find(B.PIECE['station']);s.c('tcl');s.move('player',[170.,256.,up+B.BASE-60],270);s.wait(40);s.c(f'{st}.activate player');time.sleep(1.);s.key('Enter',d=.05);out=[];car=None;t=time.time()
    while time.time()-t<20 and not car:car=find(0x8c1)
    s.note('cart',cart,'carrier',car);t=time.time();n=0
    while time.time()-t<16:
        q,p,c=s.pos(car),s.pos('14'),s.pos(cart)
        if not q:break
        f=lambda v:[round(math.degrees(b)) for b in v['angle']];s.note('%.1f'%(time.time()-t),'carrier',f(q),'cart',f(c),'player',f(p),[round(a-b) for a,b in zip(p['position'],q['position'])])
        if n%3==0 and len(out)<16:k=f'{n:03d} {f(q)[0]}';x.capture(path=str(s.root/(k+'.png')),timeoutMs=9000);out.append(k)
        n+=1;time.sleep(.25)
    im=Image.new('RGB',(1920,1080))
    for i,k in enumerate(out):b=Image.open(s.root/(k+'.png')).convert('RGB').resize((480,270));ImageDraw.Draw(b).text((8,8),k,fill=(255,0,0));im.paste(b,(i%4*480,i//4*270))
    im.save(R/'build/lean.jpg')
if __name__=='__main__':L.run(run,size=(1280,720))
