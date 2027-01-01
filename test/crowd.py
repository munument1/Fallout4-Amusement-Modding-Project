"""Settlers, a companion and the dog ride along.  Spawns six settlers and Piper near the ride, starts it with the player and once without.
python test/crowd.py <ship|carousel|drop> [watch] [ride]   -> build/crowd_<ride>_{watch,ride}.jpg"""
import sys
sys.argv=[sys.argv[0],*sys.argv[1:]]
exec(open(__file__.replace('crowd.py','ship.py'),encoding='utf8').read().split("def run(x):")[0].replace("name=sys.argv[1]","name=sys.argv[1]"))
NEAR=dict(carousel=200,teacups=150).get(name,MID)
todo=sys.argv[2:] or ['watch','ride']
def people(s,n=6,at=(0,-780,60)):
    """settlers of this workshop, one companion"""
    L=[]
    for i in range(n+1):
        r=s.call('world.place',form='00020593' if i<n else '0002f1e')['formId'][2:];s.move(r,[at[0]-560+190*i,at[1]-150*(i%2),at[2]],0);L.append(r);s.note('person',i,r,s.c(f'{r}.setlinkedref {s.shop} 54ba6') if i<n else s.c(r+'.setplayerteammate 1'))
    s.wait(120);return L
def run(x):
    s=W.Shop(x,'crowd-'+name);s.boot();C=W.C;out=[];K=list(B.RIDES)
    for t in site_.refs(2300):s.c(t+'.disable')
    s.shop=W.WS
    def snap(n):x.capture(path=str(s.root/(n+'.png')),timeoutMs=9000);out.append(n)
    m=s.call('world.place',form=hex(s.base+B.RIDE+K.index(key)))['formId'][2:];s.c(m+'.disable');s.move(m,[0,0,0]);s.c(m+'.enable');s.call('hud.set',visible=False)
    s.wait(60);L=people(s,at=(0,-1120,60) if name=='teacups' else (0,-780,60));s.move('player',list(STAND[:3]),STAND[3]);s.wait(60)
    eye=lambda a,d,h,z=MID,f=40:x.cam([C[0]+d*math.cos(math.radians(a)),C[1]+d*math.sin(math.radians(a)),C[2]+h],[C[0],C[1],C[2]+z],f)
    def go(b):s.note('board',b,s.c(m+f'.cf "P1NRCRide.Board" "{b}"'))
    def state(t):s.note(t,[(r,s.c(r+'.getsitting').split('>>')[-1].strip(),[round(v) for v in s.pos(r)['position']]) for r in L])
    state('before')
    if 'watch' in todo:
        go('false');t=time.time()
        while time.time()-t<secs+16:
            u=time.time()-t;eye(-20+u*.5,DIST*(.5 if int(u/4)%2 else .75),NEAR if int(u/4)%2 else MID+60,NEAR-40 if int(u/4)%2 else MID);snap('watch %05.1fs'%u);time.sleep(max(.05,secs/40))
            if 9<u<11 or 18<u<20:state('sitting')
        s.wait(120);state('after')
    if 'close' in todo:          # riders pass the camera; the second half at night
        SEAT=json.loads((R/f'build/rides/{key}.json').read_text());A,D_,H_,Z_,F_={'carousel':(-90,800,240,190,38),'ship':(-90,900,420,330,40),'drop':(-90,420,190,160,45),'wheel':(-90,900,330,240,45),'teacups':(-90,900,420,90,45)}[name]
        for dark in(0,1):
            if dark:s.c('set gamehour to 22');s.wait(240)
            go('false');t=time.time()
            while time.time()-t<min(secs,46):
                u=time.time()-t;eye(A,DIST*.8 if dark and int(u)%7==0 else D_,H_,Z_ if not(dark and int(u)%7==0) else MID+60,F_);snap(('close ' if not dark else 'close night ')+'%05.1fs'%u);time.sleep(.35)
            s.wait(200)
        s.c('set gamehour to 12')
    if 'ride' in todo:
        s.call('camera.set',mode='first');s.move('player',list(STAND[:3]),STAND[3]);s.wait(60);go('true');t=time.time()
        while time.time()-t<secs+16:snap('ride %05.1fs'%(time.time()-t));time.sleep(max(.05,secs/50))
        s.wait(60);snap('done');state('after ride')
    for part in('watch','close','ride'):
        keep=[n for n in out if n[:4]==part[:4]]
        if not keep:continue
        big=part=='close';k=max(1,-(-len(keep)//24));o=keep[::k];w,h,c=(960,540,2) if big else (480,270,4);im=Image.new('RGB',(1920,h*-(-len(o)//c)))
        for i,n in enumerate(o):b=Image.open(s.root/(n+'.png')).convert('RGB').resize((w,h));ImageDraw.Draw(b).text((8,8),n,fill=(255,0,0));im.paste(b,(i%c*w,i//c*h))
        im.save(R/f'build/crowd_{name}_{part}.jpg')
def _tail():
    f=Path.home()/'OneDrive/Documents/My Games/Fallout4';print(*[q[:140] for q in (f/'F4SE/P1NCoasterView.log').read_text('utf8','replace').splitlines() if 'outer' not in q][-24:],sep='\n');print(*[q[:260] for q in (f/'Logs/Script/Papyrus.0.log').read_text('utf8','replace').splitlines() if 'p1nrc' in q.lower()][:30],sep='\n')
if __name__=='__main__':L.run(run,size=(1280,720));_tail()
