"""Second film: coasters, rail switches and all the other rides.  The game runs hidden; while a wanted stretch is on, it runs slowly and every picture is saved.
python film/scenes.py <scene> [...]          pictures  -> build/film/<cut>/*.png + times.json
COASTER_SOUND=0.08 python film/scenes.py ... the same scene at full speed, its sound cut to the same stretches -> build/film/<cut>/sound.wav"""
import sys,os,time,math,json,shutil,wave,struct,datetime
sys.dont_write_bytecode=True
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'film'),str(R/'test'),str(R/'src')]
import numpy as np
import film as M
L,W,B,F,K=M.L,M.W,M.B,M.F,M.K;OUT=M.OUT;C=W.C;SOUND=bool(os.environ.get('COASTER_SOUND')) and not os.environ.get('COASTER_REC')
class Clock:
    """time as the game sees it"""
    def __init__(c,s):c.s=s;c.rate=1.;c.t0=time.perf_counter();c.base=0.;c.epoch=time.time()
    def t(c):return c.base+(time.perf_counter()-c.t0)*c.rate
    def speed(c,v):
        if SOUND:v=1.
        if v!=c.rate:c.base=c.t();c.t0=time.perf_counter();c.rate=v;c.s.c(f'sgtm {v}')
PARTS=[]
# ---- recording the game's window instead of saving single pictures (COASTER_REC=1): the window lies beyond the edge of the desktop and never gets the focus
REC=bool(os.environ.get('COASTER_REC'));FF=os.environ.get('FFMPEG') or str(R/'build/film-out/ffmpeg.exe');HWND=[];JOBS=[]
def window():
    if HWND:return HWND[0]
    import ctypes as X,ctypes.wintypes as Y,psutil
    u=X.windll.user32;pid=[p.pid for p in psutil.process_iter(['name']) if (p.info['name'] or '').lower()=='fallout4.exe'];assert len(pid)==1;F_=[]
    def each(h,_):
        q=Y.DWORD();u.GetWindowThreadProcessId(h,X.byref(q));r=Y.RECT();u.GetClientRect(h,X.byref(r))
        if q.value==pid[0] and r.right>=1200:F_.append((h,r.right,r.bottom))
        return True
    u.EnumWindows(X.WINFUNCTYPE(X.c_bool,Y.HWND,Y.LPARAM)(each),0);print('window',F_,flush=True);h=F_[0][0]
    u.SetWindowPos.argtypes=[Y.HWND,Y.HWND,X.c_int,X.c_int,X.c_int,X.c_int,Y.UINT];left=u.GetSystemMetrics(76)+u.GetSystemMetrics(78)
    r=Y.RECT();u.GetWindowRect(h,X.byref(r));w=r.right-r.left+1920-F_[0][1];k=r.bottom-r.top+1080-F_[0][2]
    u.SetWindowPos(h,1,left+40,0,w,k,0x0010|0x0040|0x0400);time.sleep(1.);u.GetClientRect(h,X.byref(r));print('client',r.right,r.bottom,flush=True);HWND.append(h);return h
def record(s,clock,cut,a,b,cam,slow,track,stop):
    import subprocess,re
    h=window();d=OUT/cut;shutil.rmtree(d,ignore_errors=True);d.mkdir(parents=True);v=d/'take.mkv';rate=slow if cam else 1.
    while clock.t()<a-2.2*clock.rate:time.sleep(.01)
    p=subprocess.Popen([FF,'-hide_banner','-y','-f','lavfi','-i',f'gfxcapture=hwnd={h}:capture_cursor=0:max_framerate=60,hwdownload,format=bgra','-c:v','libx264','-preset','ultrafast','-crf','14','-threads','4','-vf','crop=trunc(iw/2)*2:trunc(ih/2)*2','-pix_fmt','yuv420p',str(v)],stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=open(d/'take.log','w'))
    if cam:cam(a)
    while clock.t()<a:time.sleep(.004)
    clock.speed(rate);w0=time.time();a=clock.t();pos=[];n=0;last=a
    while clock.t()<b:
        last=clock.t();n+=1
        if cam:cam(last)
        else:time.sleep(.03)
        if track:pos.append((last,s.pos(track)['position']))
        if stop and stop(last):break
    w1=time.time();clock.speed(1.);time.sleep(.3);w2=time.time();p.communicate(b'q',timeout=30)
    JOBS.append((cut,d,v,rate,a,pos,n,w0,w1,w2))
    if rate==1.:PARTS.append((cut,w0,w1))
def develop(cut,d,v,rate,a,pos,n,w0,w1,w2):
    import subprocess,re;many=2 if 'switch' in cut else 1      # shown at half speed
    L_=subprocess.run([FF,'-hide_banner','-i',str(v)],capture_output=True,text=True).stderr;q=re.search(r'Duration: (\d+):(\d+):([\d.]+)',L_);assert q,(d/'take.log').read_text()[-800:];off=w0-(w2-(int(q[1])*3600+int(q[2])*60+float(q[3])))
    subprocess.run([FF,'-v','error','-y','-ss',f'{max(0,off):.3f}','-t',f'{w1-w0:.3f}','-i',str(v),'-vf',f'fps={30*many*rate:g},scale=1920:1080','-start_number','0','-compression_level','1',str(d/'%05d.png')],check=True);m=len(list(d.glob('*.png')))
    (d/'times.json').write_text(json.dumps(dict(t=[a+k/30/many for k in range(m)],track=pos or None)),'utf8');v.unlink()
    print(cut,m,'pictures','%.1f s'%(m/30/many),'camera %.0f a second'%(n/(w1-w0)),'lead %.2f'%off,flush=True)
def stretch(s,clock,cut,a,b,cam,slow=.12,track=None,start=None,stop=None):
    """from a to b (seconds on the clock): cam(t) sets the camera, None leaves the player's own eyes"""
    if start:start()
    if REC:return record(s,clock,cut,a,b,cam,.4,track,stop)
    while clock.t()<a-.25:time.sleep(.01)
    d=OUT/cut
    if not SOUND:shutil.rmtree(d,ignore_errors=True);d.mkdir(parents=True)
    if cam:cam(a)
    clock.speed(slow);t=[];pos=[]
    while clock.t()<a:time.sleep(.005)
    wall=time.time()
    while clock.t()<b:
        now=clock.t()
        if cam:cam(now)
        if SOUND:time.sleep(.03)
        else:s.x.capture(path=str(d/f'{len(t):05d}.png'),timeoutMs=9000)
        t.append(now)
        if track and len(t)%(1 if SOUND else 6)==0:pos.append((now,s.pos(track)['position']))
        if stop and stop(now):break
    if SOUND:PARTS.append((cut,wall,time.time()))
    else:(d/'times.json').write_text(json.dumps(dict(t=t,track=pos or None)),'utf8')
    print(cut,len(t),'pictures','%.1f s'%(t[-1]-t[0]),flush=True)
def sounds():
    """cut what the recorder heard into the stretches"""
    f=R/'build/listen/last.wav';day=time.strftime('%Y-%m-%d ');t0=datetime.datetime.strptime(day+(R/'build/listen/last.txt').read_text().split()[1],'%Y-%m-%d %H:%M:%S.%f').timestamp();raw=f.read_bytes();q=raw.find(b'data')+8;a=np.frombuffer(raw[q:q+(len(raw)-q)//8*8],'<f4').reshape(-1,2)
    for cut,b,e in PARTS:
        p=a[max(0,int((b-t0)*48000)):int((e-t0)*48000)];v=np.abs(p).max() if len(p) else 0;print('sound',cut,'%.1f s'%(len(p)/48000),'loudest %.4f'%v)
        if (OUT/cut).is_dir():
            with wave.open(str(OUT/cut/'sound.wav'),'wb') as g:g.setnchannels(2);g.setsampwidth(2);g.setframerate(48000);g.writeframes((np.clip(p/max(v,1e-6)*.9,-1,1)*32767).astype('<i2').tobytes())
def abs_(p):return [C[i]+float(p[i]) for i in range(3)]
def cam(s,e,q):s.x.cam(abs_(e),abs_(q),0)
def base(s):
    s.call('hud.set',visible=False);s.c('kah');import site_
    for t in site_.refs(6000):s.c(t+'.disable')
def place(s,f,p,h=0,wait=0):r=s.call('world.place',form=hex(f))['formId'][2:];s.c(r+'.disable');s.move(r,p,h);s.c(r+'.enable');return r
def dlc(s,k):return int(s.call('world.find',spec=f'DLCworkshop02.esm|{k:#x}')['formId'],16)
# ---- a raised station: legs, stair tower at its open side, the game's own scaffolding at its end; then up the stairs with our own eyes
def high(s):
    import stand as T
    base(s);up=24.;q=[('station',(0,0,512),0)]+[('platform_post_512',(x,y,486),0) for x in(102,314) for y in(10,502)]+[('stairs_ground',(336,256,0),90),('stairs_u',(336,256,0),90),('stairs_u',(336,256,256),90)]
    q+=[(0x8ec,(208,640,514),0),(0x8e3,(208,640,258),0),(0x8e3,(208,640,2),0),(0x8df,(464,640,258),180),(0x8ec,(720,640,258),0),(0x8e3,(720,640,2),0),(0x8df,(976,640,2),180)]
    q+=[('straight',(0,512,512),0),('straight',(0,-512,512),0),('post1',(0,-256,483),0),('post1',(0,768,483),0)];ids=[]
    for k,(a,b,c),h in q:r=s.call('world.place',form=hex(dlc(s,k) if isinstance(k,int) else s.base+T.form(k)))['formId'][2:];s.c(r+'.disable');s.move(r,[a,b,c+up],h);ids.append(r)
    m=[380,330,up+300];clock=Clock(s);shown=[0];n=len(ids);SEC=11.
    def view(t):
        u=min(1,t/SEC);a=math.radians(-62+76*u);s.x.cam(abs_([m[0]+1750*math.cos(a),m[1]+1750*math.sin(a),m[2]+420-90*u]),abs_(m),0)
        while shown[0]<n and t>=.5+.46*shown[0]:s.c(ids[shown[0]]+'.enable');shown[0]+=1
    stretch(s,clock,'high-build',.3,SEC,view)
    clock.speed(1.);s.wait(30);w=climb(up);T0=clock.t()+1.;LEN=len(w)-1
    view=[]
    for i in range(LEN+1):          # look where the way leads, only a little up or down with the steps
        d=w[min(LEN,i+9)]-w[max(0,i-1)];d=d if i<LEN-12 else np.array([-1.,.55,-.1])*100;h=np.hypot(d[0],d[1]);view.append([d[0]/h,d[1]/h,np.clip(d[2]/h,-.5,.5)*.5-.12])
    view=np.array(view)
    for _ in range(26):view[1:-1]=(view[:-2]+view[1:-1]*2+view[2:])/4
    def walk(t):
        u=min(1,max(0,(t-T0)/8.));u=u*LEN;i=min(int(u),LEN-1);f=u-i;p=w[i]*(1-f)+w[i+1]*f;v=view[i]*(1-f)+view[i+1]*f;s.x.cam(abs_(p),abs_(p+v*200),0)
    stretch(s,clock,'high-walk',T0,T0+8.4,walk)
def climb(up):
    """eye positions up the last flight and onto the platform, evenly spaced and smoothed"""
    sys.path[:0]=[str(R/'station-kit')];import build_station as Q
    p=next(Q.reframe(Q.corners(v)) for v in Q.everything() if v.name=='stairs_u');f=lambda q:np.array([336+q[1],256-q[0],q[2]+256+up+112.])
    w=[f(q) for q in WALK]+[np.array([200.,256.,512+up+115.]),np.array([170.,300.,512+up+115.])];d=np.r_[0,np.cumsum([np.linalg.norm(b-a) for a,b in zip(w,w[1:])])];u=np.linspace(0,d[-1],70);w=np.stack([np.interp(u,d,[q[i] for q in w]) for i in range(3)],1)
    for _ in range(3):w[1:-1]=(w[:-2]+w[1:-1]*2+w[2:])/4
    return w
WALK=[(-64,6,0),(-64,194,128),(-64,252,128),(64,252,128),(64,194,128),(64,3,256)]
# ---- the coaster's cart from beside it, and from its seat
def coaster(s,key,kind,cuts):
    base(s);low,up,cart,st=M.lay(s,key);s.c('tcl');s.move('player',[170.,256.,up+B.BASE-60],270);s.wait(40);s.call('camera.set',mode='first');s.c(f'{st}.cf "P1NRCStation.BoardBy" 14');s.c('fov 85 85');home=s.pos(cart)['position'];s.key('Enter',d=.1);t=time.time()
    while time.time()-t<12 and math.dist(s.pos(cart)['position'],home)<6:time.sleep(.03)
    clock=Clock(s);s.c('tcl');look=[None]
    def beside(now):
        p=s.pos(cart)['position'];look[0]=p if look[0] is None else [a+(b-a)*.35 for a,b in zip(look[0],p)];q=look[0];h=math.radians(35+20*math.sin(now/6));s.x.cam([q[0]+760*math.cos(h),q[1]-760*math.sin(h),q[2]+230],q,0)
    for i,(a,b) in enumerate(cuts):
        look[0]=None;stretch(s,clock,f'{kind}-{key}'+(f'-{i}' if i else ''),a,b,beside if kind=='chase' else None,.1,cart);clock.speed(1.)
SCENES={}
def run(x):
    s=W.Shop(x,'film');k=sys.argv[1];k=='vault' or s.boot();SCENES[k](s)
SCENES['high']=high
SCENES['connect']=lambda s:M.connect(s)
SCENES['sets']=lambda s:M.sets(s,sys.argv[2:] or list(F.B))
for _k,_v in dict(dragon=[(1.,99.)],launch=[(.0,99.)]).items():
    for _q in('chase','ride'):SCENES[f'{_q}-{_k}']=lambda s,k=_k,q=_q:coaster(s,k,q,[(a,min(b,F.load()[k]['sec']+1.5)) for a,b in CUT.get((q,k),[(.2,99.)])])
CUT={('chase','launch'):[(.2,15.4)],('ride','launch'):[(.2,15.4)]}      # no longer than the film needs
import rides_film;rides_film.add(SCENES,globals())
import board_film;board_film.add(SCENES,globals())
import vault_film;vault_film.spot=rides_film.spot;vault_film.add(SCENES,globals())
if __name__=='__main__':
    L.run(run,size=(1920,1080))
    for q in JOBS:develop(*q)      # pictures from the recordings, once the game no longer needs the processor
    if PARTS:sounds()      # the recording is complete only once the game has ended
