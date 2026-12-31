"""Other ways to make the view lean on the move.  python test/tricks.py [way ...]"""
import sys,time,math
sys.dont_write_bytecode=True
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'test'),str(R/'src')]
import lab as L,workshop as W
from PIL import Image,ImageDraw
WAYS='attached chair nocollide'.split()
def run(x):
    s=W.Shop(x,'tricks');s.boot();C=W.C;s.call('hud.set',visible=False);s.call('camera.set',mode='first');s.c('tcl');out=[];deg=lambda q:[round(math.degrees(b)) for b in q['angle']]
    def snap(n):x.capture(path=str(s.root/(n+'.png')),timeoutMs=9000);out.append(n)
    place=lambda b:s.call('world.place',form=b)['formId'][2:]
    for m,name in enumerate(sys.argv[1:] or WAYS):
        ox=500*m;up=2600.+10*m;cart=place(hex(s.base+0x8c0));s.move(cart,[ox,0,up]);s.wait(20);move=cart
        if name=='chair':v=place('0x149e92')
        else:v=place(hex(s.base+0x8c1))
        s.move(v,[ox,0,up+(20 if name=='chair' else 90)]);s.move('player',[ox+130,0,up]);s.wait(40);s.c(f'player.cf "Actor.SnapIntoInteraction" {v}');s.wait(80);s.note('==',name,'sit',s.c('player.getsitting')[-5:])
        if name in('attached','chair'):s.note(s.c(f'{v}.cf "ObjectReference.AttachTo" {cart}')[-90:])
        if name=='nocollide':s.note(s.c(f'{v}.tcl')[-60:]);move=v
        t0=time.time();k=0
        while time.time()-t0<9:
            t=time.time()-t0;ahead=t+1.5;a,r=50*math.sin(ahead*.8),30*math.sin(ahead*.5);z=up+(90 if move==v else 0)
            s.c('%s.cf "ObjectReference.TranslateTo" %.1f %.1f %.1f %.1f %.1f 0.0 60.0 0.0'%(move,C[0]+ox,C[1]+60*ahead,C[2]+z,a,0. if move==v else r));time.sleep(.3)
            if k%4==3:
                q,w,c=s.pos(v),s.pos('14'),s.pos(cart);s.note('   %.1f'%t,'seat',deg(q),[round(b-c_) for b,c_ in zip(q['position'],C)],'cart',deg(c),[round(b-c_) for b,c_ in zip(c['position'],C)],'player',[round(b-c_) for b,c_ in zip(w['position'],C)]);snap(f'{name} {k} x{deg(s.pos(move))[0]}')
            k+=1
        s.c(v+'.cf "Actor.EnableAI" true false');s.c(v+'.disable');s.c(cart+'.disable');s.wait(90)
    im=Image.new('RGB',(1920,270*max(1,-(-len(out)//4))))
    for i,k in enumerate(out):b=Image.open(s.root/(k+'.png')).convert('RGB').resize((480,270));ImageDraw.Draw(b).text((8,8),k,fill=(255,0,0));im.paste(b,(i%4*480,i//4*270))
    im.save(R/'build/tricks.jpg')
if __name__=='__main__':L.run(run,size=(1280,720))
