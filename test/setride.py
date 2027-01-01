"""A finished coaster: lay it, ride it from the station menu, look about with the mouse.  python test/setride.py <key> [height above the marker]"""
import sys,json,math,time
sys.dont_write_bytecode=True
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'test'),str(R/'src')]
import lab as L,pieces as K,prefabs as F,coaster_kit as B,workshop as W,numpy as np
from PIL import Image,ImageDraw
def run(x):
    key=sys.argv[1];up=float(sys.argv[2]) if len(sys.argv)>2 else 300.;s=W.Shop(x,'set-'+key);s.boot();C=W.C;D=F.load()[key];out=[]
    s.call('hud.set',visible=False);low=s.mark();m=s.call('world.place',form=hex(s.base+B.SETS+list(F.B).index(key)))['formId'][2:];ang=float(sys.argv[3]) if len(sys.argv)>3 else 0.;s.c(m+'.disable');s.move(m,[0,0,up],ang);s.c(m+'.enable');s.wait(10)
    def snap(n):x.capture(path=str(s.root/(n+'.png')),timeoutMs=9000);out.append(n)
    rot=lambda v:[v[0]*math.cos(math.radians(ang))+v[1]*math.sin(math.radians(ang)),v[1]*math.cos(math.radians(ang))-v[0]*math.sin(math.radians(ang)),*v[2:]];P=np.array([rot(v[1][:3]) for v in D['rails']]);c=(P.min(0)+P.max(0))/2;r=max(np.ptp(P[:,0]),np.ptp(P[:,1]))
    view=lambda n,a,h:(x.cam([C[0]+c[0]+a[0]*r,C[1]+c[1]+a[1]*r,C[2]+up+c[2]+h*r],[C[0]+c[0],C[1]+c[1],C[2]+up+c[2]*.6],50),snap(n))
    view('model',(-.75,-.75),.5);t=time.time();s.c(f'{m}.cf "P1NRCPrefab.Build"');cart=None
    while time.time()-t<70 and not cart:
        time.sleep(.6);hi=s.mark()
        for i in range(hi,max(low,hi-26),-1):
            g=s.pos(i)
            if g and int(g['baseId'],16)-s.base==0x8c0:cart=f'{i:08x}'
        if not cart and time.time()-t>25:      # other new things may have taken the latest numbers: look through them all
            for i in range(low,hi+1):
                g=s.pos(i)
                if g and int(g['baseId'],16)-s.base==0x8c0:cart=f'{i:08x}'
    new=[q for q in s.ours(low,s.mark()) if q[1] in K.P];s.note('rails',len(new),'of',len(D['rails']),'cart',cart,'after %.0f s'%(time.time()-t));st=f"{next(q[0] for q in new if q[1]=='station'):08x}"
    view('built',(-.75,-.75),.5);view('side',(.95,-.3),.12)
    for n,e,q,fov in(('station side',(1150,700,520),(330,256,120),55),('stair tower',(900,-250,330),(480,256,100),50),('platform',(560,330,395),(150,300,240),75),('wheels',(-190,150,255),(0,256,262),45)):
        at=lambda v:(lambda w:[C[0]+w[0],C[1]+w[1],C[2]+up+w[2]])(rot([float(v[0]),float(v[1]),float(v[2])]));x.cam(at(e),at(q),fov);time.sleep(.5);snap(n)
    b4=Image.new('RGB',(1920,1080))
    for i,n in enumerate(out[-4:]):b4.paste(Image.open(s.root/(n+'.png')).convert('RGB').resize((960,540)),(i%2*960,i//2*540))
    b4.save(R/'build/setstation.jpg')
    L_=[(n,w) for n,w in D['rails'] if K.P[n][7]=='boost'][:4];o2=[]
    for i,(n,w) in enumerate(L_):          # every launch rail from the side and from where one arrives
        h=math.radians(w[3]*45);g=[w[0],w[1],up+w[2]+B.BASE];q,_=K.frame(n,.5);Q=[g[0]+q[0]*math.cos(h)+q[1]*math.sin(h),g[1]-q[0]*math.sin(h)+q[1]*math.cos(h),g[2]+q[2]];f_=[math.sin(h),math.cos(h)];r_=[math.cos(h),-math.sin(h)]
        for c_,e in(('side',[Q[0]-r_[0]*520-f_[0]*260,Q[1]-r_[1]*520-f_[1]*260,Q[2]+60]),('from behind',[g[0]-f_[0]*330+r_[0]*60,g[1]-f_[1]*330+r_[1]*60,g[2]+130])):
            x.cam([a_+b_ for a_,b_ in zip(C,rot(e))],[a_+b_ for a_,b_ in zip(C,rot(Q))],60);time.sleep(.5);snap(f'{n} {i} {c_}');o2.append(out[-1])
    if o2:
        b4=Image.new('RGB',(1920,540*-(-len(o2)//2)))
        for i,n in enumerate(o2):b4.paste(Image.open(s.root/(n+'.png')).convert('RGB').resize((960,540)),(i%2*960,i//2*540))
        b4.save(R/'build/setlaunch.jpg')
    if not cart:import re;v=s.c(f'{st}.sv');s.note('station says',re.findall(r'\b(?:closed|busy|count|legs|stall|riding|cart|total) = [^\n]*',v));return
    s.call('hud.set',visible=True);s.call('camera.set',mode='third');a=rot([170.,256.,up+B.BASE-60]);s.c('tcl');s.move('player',a,270+ang);s.wait(40);s.c(f'{st}.activate player');time.sleep(1.);s.note('menu',s.menus());s.key('Enter',d=.05);t0=time.perf_counter();rows=[];k=0;off=None;looked=0
    while time.perf_counter()-t0<D['sec']*1.35+14:
        q=x.pos('14');p=x.pos(cart);t=time.perf_counter()-t0;rows.append([t,*[u-v for u,v in zip(q['position'],C)],math.degrees(q['angle'][2]),*[u-v for u,v in zip(p['position'],C)],math.degrees(p['angle'][2]),*p['angle']]);sit=s.c('player.getsitting').split('>>')[-1].strip()[:1]
        if off is None and len(rows)>3 and math.dist(rows[-1][5:8],rows[-3][5:8])>12:off=t;s.note('off after %.1f s'%t);s.c('tcl')
        if off and k%14==0:n='r%03d %.0fs'%(k,t-off);snap(n)
        if off and looked==0 and t-off>D['sec']*.45:
            looked=1;snap('before look')
            try:
                for _ in range(8):s.call('input.mouse',dx=60,dy=0)
                s.wait(8);snap('mouse right')
                for _ in range(8):s.call('input.mouse',dx=-60,dy=0)
            except Exception as e:s.note('mouse',str(e)[:90])
        if off and looked<2 and t-off>8 and sit=='3' and math.dist(rows[-1][5:8],rows[0][5:8])<3:
            looked=2;s.note('arrived at %.1f s'%(t-off))
        if off and t-off>8 and sit!='3':s.note('out at %.1f s'%(t-off));break
        k+=1
    (s.root/'ride.json').write_text(json.dumps(rows),'utf8');g=[q for q in rows if off and q[0]>off+.3 and q[0]<rows[-1][0]-1.5]
    if g:
        d=[math.dist(q[1:4],q[5:8]) for q in g];w=[abs((q[4]-q[8]+180)%360-180) for q in g];v=[math.dist(a[5:8],b[5:8])/(b[0]-a[0])/70*3.6 for a,b in zip(g,g[5:])];s.note('player to cart: %.0f..%.0f, median %.1f'%(min(d),max(d),np.median(d)),'| heading apart median %.1f max %.1f'%(np.median(w),max(w)),'| top %.0f km/h (plan %.0f)'%(max(v),D['top']),'ride %.1f s (plan %.0f)'%(rows[-1][0]-off,D['sec']))
    j=[(round(b[0]-off,1),round(abs((b[8]-a[8]+180)%360-180)),round(abs((b[4]-a[4]+180)%360-180))) for a,b in zip(g,g[1:]) if max(abs((b[8]-a[8]+180)%360-180),abs((b[4]-a[4]+180)%360-180))>25];s.note('sudden turns',len(j),j[:12])
    for _ in range(30):
        if s.c('player.getsitting').split('>>')[-1].strip()[:1]=='0':break
        time.sleep(.4)
    time.sleep(2);snap('after');time.sleep(4);snap('after 4s');s.call('camera.set',mode='third');s.wait(30);snap('after third');s.call('camera.set',mode='first');s.wait(30);snap('after first');s.note('end',[round(a-b) for a,b in zip(s.pos('14')['position'],C)],s.c('player.getsitting')[-5:]);s.wait(60);a=s.pos('14')['position'];w=[]
    for k in 'WASD':s.call('input.button',key=k,holdMs=600);s.wait(15);b=s.pos('14')['position'];w.append((k,round(math.dist(a[:2],b[:2]))));a=b
    s.note('walked',w)
    im=Image.new('RGB',(1920,1350));o=out if len(out)<=20 else out[:3]+out[3:-1][::max(1,-(-len(out[3:-1])//16))][:16]+out[-1:]
    if 'mouse right' in out and 'mouse right' not in o:o[-3:-1]=['before look','mouse right']
    for i,n in enumerate(o[:20]):b=Image.open(s.root/(n+'.png')).convert('RGB').resize((480,270));ImageDraw.Draw(b).text((8,8),n,fill=(255,0,0));im.paste(b,(i%4*480,i//4*270))
    im.save(R/'build/setride.jpg');im.save(s.root/'sheet.jpg')
if __name__=='__main__':L.run(run,size=(1280,720))
