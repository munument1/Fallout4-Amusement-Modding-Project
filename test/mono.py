"""The monorail in the game: a line with three stations, a passing car, calling a car, riding to the next station and to the end, walking away.
python test/mono.py   -> build/mono_*.jpg"""
import sys,json,math,time
sys.dont_write_bytecode=True
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'test'),str(R/'src')]
import lab as L,coaster_kit as B,workshop as W,site_
from PIL import Image,ImageDraw
KIND=json.loads((R/'build/rides/mono_station.json').read_text())['kinds'];NAMES=list(B.MONOS)
LINE=['mono_station','mono_straight','mono_up','mono_long','mono_right','mono_right','mono_straight','mono_station','mono_half','mono_left','mono_straight','mono_right','mono_down','mono_long','mono_station']
def step(p,h,k):
    n,b,r=KIND[NAMES.index(k)];s,c=math.sin(math.radians(h)),math.cos(math.radians(h));x,y=0.,n
    if b:q=math.radians(abs(b));w=n/q;x=w*(1-math.cos(q))*(1 if b>0 else -1);y=w*math.sin(q)
    return [p[0]+x*c+y*s,p[1]-x*s+y*c,p[2]+r],h+b
def run(x):
    s=W.Shop(x,'mono');s.boot();C=W.C;out=[]
    for t in site_.refs(6000):s.c(t+'.disable')
    def snap(n):x.capture(path=str(s.root/(n+'.png')),timeoutMs=9000);out.append(n)
    def put(k,p,h=0):m=s.call('world.place',form=hex(s.base+B.MONO+NAMES.index(k)))['formId'][2:];s.c(m+'.disable');s.move(m,p,h);s.c(m+'.enable');return m
    p,h=[-900.,-900.,560.],0.;st=[];plan=[]
    for k in LINE:
        q,g=step(p,h,k);m=put(k,p,h);plan.append((k,p,h));u=[(a+b)/2 for a,b in zip(p,q)]
        if k=='mono_station':st.append((m,p,h))
        if k in('mono_station','mono_straight','mono_long') and k!='mono_half':put('mono_post_512',[u[0],u[1],u[2]-21],h);put('mono_shaft_512',[u[0],u[1],u[2]-21-512],h)
        p,h=q,g
    s.note('end',p,h);s.call('hud.set',visible=False)
    def at(i,x_,y_,z_):m,p,h=st[i];a=math.radians(h);return [p[0]+x_*math.cos(a)+y_*math.sin(a),p[1]-x_*math.sin(a)+y_*math.cos(a),p[2]+z_]
    def go(i):s.move('player',at(i,230,200,50),st[i][2]-60)
    def look(a,b,f=40):x.cam([C[i]+a[i] for i in range(3)],[C[i]+b[i] for i in range(3)],f)
    def cars():
        r=[q for q in s.ours(s.top,s.mark())] if 0 else None;return r
    m=st[0][0];state=lambda q:s.c(q+'.getpos z').split('>>')[-1].strip()
    go(0);s.wait(120);xs=[q[1][0] for q in plan];ys=[q[1][1] for q in plan];mid=[(min(xs)+max(xs))/2,(min(ys)+max(ys))/2,500];look([mid[0]-2600,mid[1]-1500,2300],mid);snap('line');look(at(0,900,900,380),at(0,60,250,60));snap('station')
    s.call('camera.set',mode='first');go(0);s.wait(60);snap('panel');me=s.pos('14')['position'];s.note('player stands',me)
    # call
    s.note('call',s.c(m+'.activate player'));look(at(0,420,-300,190),at(0,0,700,90));t=time.time()
    while time.time()-t<30:snap('call %04.1fs'%(time.time()-t));time.sleep(.9)
    look(at(0,-420,20,150),at(0,0,256,100));s.wait(10);snap('car side');look(at(0,-150,650,190),at(0,0,256,110));snap('car front');s.call('camera.set',mode='first');s.wait(20);snap('waiting car')
    # ride to the next station, then to the end from there and back
    def ride(i,name,keys,secs):
        s.call('hud.set',visible=True);s.c(st[i][0]+'.activate player');t=time.time()
        while 'MessageBoxMenu' not in str(s.menus()) and time.time()-t<15:time.sleep(.2)
        s.note(name,'menu after %.1f s'%(time.time()-t),'menus',s.menus());snap(name+' menu')
        for k in keys[:-1]:s.key(k,d=.5)
        snap(name+' chosen');s.key(keys[-1],d=.5)
        s.call('hud.set',visible=False);t=time.time()
        while time.time()-t<secs:snap(name+' %04.1fs'%(time.time()-t));time.sleep(1.2)
        s.note(name,'player',[round(v) for v in s.pos('14')['position']],'stations',[[round(C[j]+q) for j,q in enumerate(at(n,170,256,40))] for n in range(3)],'sitting',s.c('player.getsitting').split('>>')[-1])
    ride(0,'next',['Enter'],36);ride(1,'end',['Down','Down','Down','Enter'],42)
    # walk away: the car goes; and wait for a car that passes
    s.call('camera.set',mode='first');go(0);s.wait(200);snap('back at first')
    s.note('left alone, car',s.c(st[2][0]+'.cf "ObjectReference.IsDisabled"'))
    for n in range(3):s.c(st[n][0]+'.cf "ObjectReference.StartTimer" 1.0 1')
    look([mid[0]-1500,mid[1]-1500,1500],mid);t=time.time()
    while time.time()-t<30:snap('pass %04.1fs'%(time.time()-t));time.sleep(1.4)
    for part in('line','call','next','end','pass'):
        keep=[n for n in out if n.startswith(part)] if part!='line' else ['line','car side','car front','waiting car','next chosen','end chosen','back at first'];k=max(1,-(-len(keep)//20));o=keep[::k];im=Image.new('RGB',(1920,270*-(-len(o)//4)))
        for i,n in enumerate(o):b=Image.open(s.root/(n+'.png')).convert('RGB').resize((480,270));ImageDraw.Draw(b).text((8,8),n,fill=(255,0,0));im.paste(b,(i%4*480,i//4*270))
        im.save(R/f'build/mono_{part}.jpg')
if __name__=='__main__':L.run(run,size=(1280,720));exec('def _tail'+Path(__file__).with_name('crowd.py').read_text('utf8').split('def _tail')[1].split('if __name__')[0]);_tail()
