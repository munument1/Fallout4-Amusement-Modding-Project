"""Which way makes a companion sit down on our unseen chair, and Dogmeat sit?  python test/seats.py"""
import sys,time
sys.dont_write_bytecode=True
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'film'),str(R/'test'),str(R/'src')]
import lab as L,workshop as W,scenes as S
from PIL import Image
C=W.C;val=lambda t:t.split('>>')[-1].strip()
def run(x):
    s=W.Shop(x,'seats');s.boot();S.base(s);s.move('player',(0,-300,60),0);s.wait(60);pics=[]
    def look(n,p,d=260):
        s.x.cam([C[0]+p[0]+d*.8,C[1]+p[1]-d,C[2]+p[2]+90],[C[0]+p[0],C[1]+p[1],C[2]+p[2]+10],20);f=s.root/(n+'.png');x.capture(path=str(f),timeoutMs=9000);pics.append(f)
    def new(f,p):r=s.call('world.place',form=hex(f))['formId'][2:];s.move(r,p,0);s.c(r+'.setplayerteammate 1');s.wait(60);return r
    G=lambda f:s.c(f)
    import stand as T
    for i in range(6):r=s.call('world.place',form=hex(s.base+T.form('platform')))['formId'][2:];s.move(r,(-900+400*i,-900,120),0)
    s.wait(90);WHO=dict(piper=0x2f1e,cait=0x79249,maccready=0x2740e,deacon=0x45ac9,nick=0x2f24,preston=0x19fd9)
    def bones(r):return s.c(r+'.getsitting').split('>>')[-1].strip()+' anim '+val(s.c(r+'.getanimaction'))
    for k,(name,f) in enumerate(WHO.items()):
        p=(-900+400*(k%6)+130,-900+130,122);r=new(f,p);c=s.call('world.place',form=hex(0x32575))['formId'][2:];s.move(c,p,180);s.wait(20)
        s.c(r+'.cf "Actor.SetRestrained" true');s.c(f'{r}.cf "Actor.SnapIntoInteraction" {c}');o=[]
        for t in range(5):time.sleep(1);o.append(val(s.c(r+'.getsitting')))
        q=[a-b for a,b in zip(s.pos(r)['position'],C)];look(name+' at once',q,170);print(name,o,flush=True)
        for way,cmds in (('snap again',[f'{r}.cf "Actor.SnapIntoInteraction" {c}']),('free, wait, snap',[f'{r}.cf "Actor.SetRestrained" false','W','%s.cf "Actor.SetRestrained" true'%r,'W',f'{r}.cf "Actor.SnapIntoInteraction" {c}'])):
            if name not in('piper','maccready'):break
            for q_ in cmds:s.wait(90) if q_=='W' else s.c(q_)
            time.sleep(4);q=[a-b for a,b in zip(s.pos(r)['position'],C)];look(name+' '+way,q,170);print('  ',way,val(s.c(r+'.getsitting')),flush=True)
    n=len(pics);im=Image.new('RGB',(1920,270*-(-n//4)))
    for i,f in enumerate(pics):im.paste(Image.open(f).convert('RGB').resize((480,270)),(i%4*480,i//4*270))
    im.save('build/seats.jpg')
if __name__=='__main__':L.run(run,size=(1280,720))
