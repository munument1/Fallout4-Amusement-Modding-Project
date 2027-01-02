"""Does the view reach the seat however the player stands at the ticket machine?  In first person, in third person, with a weapon drawn and in
power armour; and without the plugin the player must be told and free to walk.
python test/standing.py [plugin|none]  -> build/standing_<mode>.jpg   (COASTER_VIEW=1 puts the plugin in; COASTER_OLD=1 rides the packed 1.1.0)"""
import sys,math,time
sys.dont_write_bytecode=True
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'test'),str(R/'src')]
import lab as L,workshop as W,coaster_kit as B,site_
from PIL import Image,ImageDraw
mode=(sys.argv[1:] or ['plugin'])[0];LOG=Path.home()/'OneDrive/Documents/My Games/Fallout4/F4SE/P1NCoasterView.log'
def run(x):
    s=W.Shop(x,'standing');s.boot();out=[];bad=[]
    for t in site_.refs(2300):s.c(t+'.disable')
    def snap(n):p=s.root/f'{len(out)}.png';x.capture(path=str(p),timeoutMs=9000);out.append((n,p))
    def test(n,ok):s.note('OK ' if ok else 'BAD',n);ok or bad.append(n)
    log=lambda:LOG.read_text('utf8','replace') if LOG.exists() else ''
    m=s.call('world.place',form=hex(s.base+B.RIDE+list(B.RIDES).index('ride_carousel')))['formId'][2:];s.wait(90)
    for how in(['first','third','weapon'] if mode!='none' else ['first','third']):
        s.call('camera.set',mode='first');s.call('hud.set',visible=True);s.move('player',[0,-760,60],0);s.wait(50)
        if how=='third':s.key('V',d=.1);time.sleep(1.5)
        if how=='weapon':s.c('player.additem 4822 1');s.c('player.equipitem 4822');time.sleep(1);s.key('R',d=.1);time.sleep(1.5)
        snap(how+' before');n=len(log());s.c(f'{m}.cf "P1NRCRide.Board" "true"');time.sleep(2.2);snap(how+' 2 s');time.sleep(7);snap(how+' 9 s')
        a=s.pos('14')['position'];s.call('input.button',key='S',holdMs=700);time.sleep(1.2);b=s.pos('14')['position'];walked=math.dist(a[:2],b[:2]);snap(how+' 11 s')
        new=log()[n:];s.note(how,'walked %.0f'%walked,new[-500:])
        if mode=='none':test(how+': free to walk while it runs',walked>40)
        else:test(how+': view in the seat','view in the seat' in new and walked<5)
        s.c(f'{m}.cf "P1NRCRide.CancelRide"');time.sleep(9);a=s.pos('14')['position'];s.call('input.button',key='S',holdMs=700);time.sleep(1.2);b=s.pos('14')['position'];test(how+': walks afterwards',math.dist(a[:2],b[:2])>40);snap(how+' after')
    im=Image.new('RGB',(1920,270*-(-len(out)//4)))
    for i,(n,p) in enumerate(out):q=Image.open(p).convert('RGB').resize((480,270));ImageDraw.Draw(q).text((8,8),n,fill=(255,0,0));im.paste(q,(i%4*480,i//4*270))
    im.save(R/f'build/standing_{mode}.jpg');s.note('FAILED' if bad else 'ALL OK',bad)
if __name__=='__main__':L.run(run,size=(1280,720))
