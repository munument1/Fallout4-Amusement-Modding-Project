"""Not seated: does the player keep moving with the cart while a stream of SetAngle calls turns the view?  python test/turnview.py"""
import sys,time,math
sys.dont_write_bytecode=True
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'test'),str(R/'src')]
import lab as L,workshop as W
from PIL import Image,ImageDraw
def run(x):
    s=W.Shop(x,'turnview');s.boot();C=W.C;up=700.;out=[];s.call('hud.set',visible=False)
    for i in range(6):s.put('straight',[0,-512+512*i,up],0)
    r=s.call('world.place',form=hex(s.base+0x8c0))['formId'][2:];s.c(r+'.disable');s.move(r,[0,0,up]);s.c(r+'.enable')
    s.call('camera.set',mode='first');s.c('cgf "Game.SetInChargen" true true false');s.c('disableplayercontrols');s.move('player',[0,0,up-20]);s.wait(3)
    go=lambda w,y,c,v:s.c(f'{w}.cf "ObjectReference.TranslateTo" {C[0]} {C[1]+y} {C[2]+up-(30 if w=="player" else 0)} 0 0 {c} {v} 0')
    def shot(n):x.capture(path=str(s.root/(n+'.png')),timeoutMs=9000);out.append(n)
    for w in('player',r):go(w,1,0,2)
    s.wait(20)
    # one straight run of the cart, turning all the way round; the view should follow and the player should stay with the cart
    for w in('player',r):go(w,2000,350,400)
    t=time.perf_counter();rows=[];calls=0;marks=[1.,2.,3.,4.]
    while time.perf_counter()-t<5.2:
        now=time.perf_counter()-t;a=min(now*72,350);s.c(f'player.cf "ObjectReference.SetAngle" {10*math.sin(now)} 0 {a}');calls+=1
        if calls%6==0:q=s.pos('14');p=s.pos(r);rows.append((now,a,math.degrees(q['angle'][2]),[round(u-v) for u,v in zip(q['position'],C)],[round(u-v) for u,v in zip(p['position'],C)]))
        if marks and now>marks[0]:shot('%.0f s, turned %.0f'%(marks.pop(0),a))
    s.note('SetAngle calls',calls)
    for q in rows[::max(1,len(rows)//14)]:s.note('%.2f want %.0f have %.0f'%q[:3],'player',q[3],'cart',q[4])
    s.wait(30);s.note('alive',s.pos('14')['position'],s.c('player.getsitting'));shot('end')
    im=Image.new('RGB',(1920,810))
    for i,n in enumerate(out):a=Image.open(s.root/(n+'.png')).convert('RGB').resize((640,360));ImageDraw.Draw(a).text((8,8),n,fill=(255,0,0));im.paste(a,(i%3*640,i//3*400))
    im.save(R/'build/turnview.jpg')
if __name__=='__main__':L.run(run,size=(1280,720))
