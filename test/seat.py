"""How does the seated player's view follow the angles of a movement?  One still cart, one angle at a time.  python test/seat.py"""
import sys,time,math
sys.dont_write_bytecode=True
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'test'),str(R/'src')]
import lab as L,workshop as W
from PIL import Image,ImageDraw
def run(x):
    s=W.Shop(x,'seat');s.boot();C=W.C;up=500.;s.call('hud.set',visible=False);out=[]
    for i,k in enumerate(('straight','right')):s.put(k,[0,-512+512*i,up],0)
    def new(n):r=s.call('world.place',form=hex(s.base+n))['formId'][2:];s.c(r+'.disable');s.move(r,[0,0,up]);s.c(r+'.enable');return r
    cart=new(0x8c0);seat=s.call('world.place',form='0x149e92')['formId'][2:];s.c(seat+'.disable');s.move(seat,[0,0,up]);s.c(seat+'.enable');s.wait(30)
    def shot(n):x.capture(path=str(s.root/(n+'.png')),timeoutMs=9000);out.append(n)
    x.cam([C[0],C[1]-20,C[2]+up+90],[C[0],C[1]+300,C[2]+up+90],40);shot('free camera north')
    s.call('camera.set',mode='first');s.move('player',[60,-60,up+40]);s.wait(20);s.note(s.c(f'player.cf "Actor.SnapIntoInteraction" {seat}'));s.wait(150);s.note('sit',s.c('player.getsitting'),s.pos('14')['position'],s.pos('14')['angle']);shot('seated')
    for n,cmd in {'turn 45':'"ObjectReference.SetAngle" 0 0 45','turn 90':'"ObjectReference.SetAngle" 0 0 90','console z 180':None,'pitch -30':'"ObjectReference.SetAngle" -30 0 90'}.items():
        s.c('player.'+('setangle z 180' if cmd is None else 'cf '+cmd));s.wait(45);shot(n);s.note(n,[round(math.degrees(v),1) for v in s.pos('14')['angle']],s.c('player.getsitting'))
    # turn while a movement is under way, as on the track
    for w in ('player',cart):s.c(f'{w}.cf "ObjectReference.TranslateTo" {C[0]} {C[1]+400} {C[2]+up} 0 0 0 80 0')
    for a in range(180,360,15):s.c(f'player.cf "ObjectReference.SetAngle" 0 0 {a}');s.wait(12)
    shot('turned while moving');s.note([round(math.degrees(v),1) for v in s.pos('14')['angle']],[round(a-b) for a,b in zip(s.pos('14')['position'],C)],s.c('player.getsitting'))
    x.cam([C[0]-260,C[1]+120,C[2]+up+110],[C[0],C[1],C[2]+up+35],40);shot('from the side');x.cam([C[0],C[1]+330,C[2]+up+120],[C[0],C[1],C[2]+up+40],40);shot('from the front')
    im=Image.new('RGB',(1920,1080))
    for i,n in enumerate(out):a=Image.open(s.root/(n+'.png')).convert('RGB').resize((480,270));ImageDraw.Draw(a).text((8,8),n,fill=(255,0,0));im.paste(a,(i%4*480,i//4*270))
    im.save(s.root/'sheet.jpg')
if __name__=='__main__':L.run(run,size=(1280,720))
