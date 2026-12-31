"""Does the vertibird's own animation graph lean the seat while the carrier is moving?  python test/graph.py"""
import sys,time,math
sys.dont_write_bytecode=True
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'test'),str(R/'src')]
import lab as L,workshop as W
from PIL import Image,ImageDraw
def run(x):
    s=W.Shop(x,'graph');s.boot();C=W.C;s.call('hud.set',visible=False);s.call('camera.set',mode='first');s.c('tcl');out=[]
    def snap(n):x.capture(path=str(s.root/(n+'.png')),timeoutMs=9000);out.append(n)
    up=2600.;v=s.call('world.place',form=hex(s.base+0x8c1))['formId'][2:];s.move(v,[0,0,up]);s.move('player',[130,0,up-80]);s.wait(40);s.c(f'player.cf "Actor.SnapIntoInteraction" {v}');s.wait(70);s.note('sit',s.c('player.getsitting')[-5:])
    N='Pitch Speed SpeedSmoothed TurnDelta TurnDeltaSmoothed'.split();I='iState iFlyWhileRidden iCruiseState'.split()
    def read():return {n:s.c(f'{v}.getgraphvariablefloat {n}').split('>>')[-1].strip()[-8:] for n in N}|{n:s.c(f'{v}.getgraphvariableint {n}').split('>>')[-1].strip()[-4:] for n in I}
    t0=time.time();s.note(read())
    def go():t=time.time()-t0+4;s.c('%s.cf "ObjectReference.TranslateTo" %.1f %.1f %.1f 0.0 0.0 0.0 60.0 0.0'%(v,C[0],C[1]+60*t,C[2]+up))
    def hold(name,var,sec=2.6):
        t=time.time();k=0
        while time.time()-t<sec:
            go()
            for n,a in var.items():s.c(f'{v}.cf "ObjectReference.SetAnimationVariableFloat" "{n}" {a:.2f}')
            time.sleep(.2)
        s.note(name,read(),[round(math.degrees(b),1) for b in s.pos(v)['angle']]);snap(name)
    hold('plain',{});[hold(f'pitch {a}',dict(Pitch=a)) for a in(1.,-1.,30.,-30.,90.)]
    for e in('from_Hover_to_Cruise','FlightCruising'):s.note(e,s.c(f'{v}.sendanimevent {e}')[-60:]);s.c(f'{v}.cf "ObjectReference.PlayAnimation" "{e}"')
    hold('cruise',{});[hold(f'cruise pitch {a}',dict(Pitch=a)) for a in(1.,-1.,30.,-30.,90.)];[hold(f'turn {a}',dict(TurnDelta=a,TurnDeltaSmoothed=a,Pitch=0.)) for a in(1.,-1.,90.)];hold('fast',dict(Speed=900.,SpeedSmoothed=900.,Pitch=0.))
    im=Image.new('RGB',(1920,270*-(-len(out)//4)))
    for i,k in enumerate(out):b=Image.open(s.root/(k+'.png')).convert('RGB').resize((480,270));ImageDraw.Draw(b).text((8,8),k,fill=(255,0,0));im.paste(b,(i%4*480,i//4*270))
    im.save(R/'build/graph.jpg')
if __name__=='__main__':L.run(run,size=(1280,720))
