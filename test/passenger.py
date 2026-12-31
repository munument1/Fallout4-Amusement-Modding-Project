"""The game's own passenger seat: does a vertibird moved by TranslateTo carry the player and turn the view?  python test/passenger.py [actor id]"""
import sys,time,math
sys.dont_write_bytecode=True
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'test'),str(R/'src')]
import lab as L,workshop as W
from PIL import Image,ImageDraw
def run(x):
    who=sys.argv[1] if len(sys.argv)>1 else '0x109488';s=W.Shop(x,'passenger');s.boot();C=W.C;up=1100.;out=[];s.call('hud.set',visible=False)
    v=s.call('world.place',form=who)['formId'][2:];s.wait(20);s.c(v+'.cf "Actor.EnableAI" 0 0');s.move(v,[0,0,up]);s.wait(30);s.call('camera.set',mode='first');s.move('player',[120,0,up-60]);s.wait(3)
    def look(n):
        x.capture(path=str(s.root/(n+'.png')),timeoutMs=9000);out.append(n);q=s.pos('14');p=s.pos(v);s.note(n,'player',[round(a-b) for a,b in zip(q['position'],C)],[round(math.degrees(a),1) for a in q['angle']],'carrier',[round(a-b) for a,b in zip(p['position'],C)],[round(math.degrees(a),1) for a in p['angle']],s.c('player.getsitting')[-6:])
    s.note(s.c(f'player.cf "Actor.SnapIntoInteraction" {v}'));s.wait(90);look('in')
    go=lambda y,a,b,c,sp:s.c(f'{v}.cf "ObjectReference.TranslateTo" {C[0]} {C[1]+y} {C[2]+up} {a} {b} {c} {sp} 0')
    for n,q in (('yaw 90',(300,0,0,90,300)),('yaw 180',(600,0,0,180,300)),('pitch -30',(800,-30,0,180,300)),('roll 25',(1000,0,25,180,300))):go(*q);s.wait(60);time.sleep(.8);look(n)
    p=s.pos(v)['position'];x.cam([p[0]-900,p[1]-700,p[2]+400],p,40);look('outside')
    im=Image.new('RGB',(1920,720))
    for i,n in enumerate(out):a=Image.open(s.root/(n+'.png')).convert('RGB').resize((640,360));ImageDraw.Draw(a).text((8,8),n,fill=(255,0,0));im.paste(a,(i%3*640,i//3*360))
    im.save(R/'build/passenger.jpg')
if __name__=='__main__':L.run(run,size=(1280,720))
