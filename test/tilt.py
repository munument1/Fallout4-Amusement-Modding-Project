"""In which state does the carrier's body lean while it moves?  python test/tilt.py [state ...]"""
import sys,time,math
sys.dont_write_bytecode=True
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'test'),str(R/'src')]
import lab as L,workshop as W
from PIL import Image,ImageDraw
STATES=dict(still=['"ObjectReference.SetMotionType" 4 true'],look=[],asleep=['"Actor.EnableAI" false false'],awake=[],numbers=['"Actor.EnableAI" 0 0'],restrained=['"Actor.SetRestrained" true'],unconscious=['"Actor.SetUnconscious" true'],kept=['"Actor.EnableAI" false false','"ObjectReference.SetMotionType" 4 true'])
def run(x):
    s=W.Shop(x,'tilt');s.boot();C=W.C;s.call('hud.set',visible=False);s.call('camera.set',mode='first');s.c('tcl');out=[]
    def snap(n):x.capture(path=str(s.root/(n+'.png')),timeoutMs=9000);out.append(n)
    for m,name in enumerate(sys.argv[1:] or STATES):
        up=2600.+m*10;ox=300*m;v=s.call('world.place',form=hex(s.base+0x8c1))['formId'][2:]
        for q in STATES[name]:s.c(f'{v}.cf {q}')
        s.move(v,[ox,0,up]);s.move('player',[ox+130,0,up-80]);s.wait(40);s.c(f'player.cf "Actor.SnapIntoInteraction" {v}');s.wait(70);s.note(name,'sit',s.c('player.getsitting')[-5:])
        t0=time.time();k=0
        while time.time()-t0<9:
            t=time.time()-t0;ahead=t+1.5;a=50*math.sin(ahead*.8);s.c('%s.cf "ObjectReference.TranslateTo" %.1f %.1f %.1f %.1f 0.0 0.0 60.0 0.0'%(v,C[0]+ox,C[1]+60*ahead,C[2]+up,a));time.sleep(.3)
            if k in((6,10,13,16,19) if name=='look' else (6,12,18)):
                q=s.pos(v);w=s.pos('14');s.note('   %.1f'%t,'carrier',[round(math.degrees(b),1) for b in q['angle']],[round(b-c) for b,c in zip(q['position'],C)],'player off',[round(b-c) for b,c in zip(w['position'],q['position'])]);snap(f'{name} {k} x{math.degrees(q["angle"][0]):.0f}')
            if name[:4]=='look':
                if k==8:s.c('player.setangle x 40')
                if k==9:q=s.pos('14');s.note('   after setangle',[round(math.degrees(b)) for b in q['angle']],'sit',s.c('player.getsitting')[-5:])
                if k==14:s.call('input.mouse',dx=0,dy=120)
            k+=1
        s.c(v+'.cf "Actor.EnableAI" true false');s.c(v+'.disable');s.wait(80)
    im=Image.new('RGB',(1920,270*max(1,-(-len(out)//4))))
    for i,k in enumerate(out):b=Image.open(s.root/(k+'.png')).convert('RGB').resize((480,270));ImageDraw.Draw(b).text((8,8),k,fill=(255,0,0));im.paste(b,(i%4*480,i//4*270))
    im.save(R/'build/tilt.jpg')
if __name__=='__main__':L.run(run,size=(1280,720))
