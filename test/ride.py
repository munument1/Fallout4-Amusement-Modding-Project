"""Ride trials in the isolated lab. Every number is sampled from the running game.
probe : does the rider follow at all, on a short straight move
full  : whole course for the methods named on the command line
split : seat and player on the course separately, to find what freezes the game
view  : window hidden, harness shots; is each body drawn where the game says it is
combo : drawn car and rider moved separately, then stand up
film  : records a visible window; the desktop mouse gets in, so prefer view"""
import lab as L
import sys,json,math,time,datetime
from pathlib import Path
R=L.ROOT;C=[75008.,-62848.,966.];WS='161f4b'
SEAT,SETTLER,XM=0x149e92,0x20593,0x3b
sub=lambda a,b:[x-y for x,y in zip(a,b)]
class Trial:
    def __init__(s,x,name):
        s.x=x;s.call=x.call;s.c=x.c;s.wait=x.wait
        s.root=R/'qa'/(datetime.datetime.now().strftime('%m%d-%H%M%S')+'-'+name);s.root.mkdir(parents=True)
        s.log=dict(package=(L.LAB/'build.sha256').read_text(),test=name,events=[],runs={})
    def note(s,*a):
        print(*a,flush=True);s.log['events'].append([str(i) for i in a]);s.save()
    def save(s):(s.root/'trace.json').write_text(json.dumps(s.log,indent=0),'utf8')
    def get(s,who):
        v=s.call('world.get',ref='0x'+who);v=v.get('ref',v);return v['position'],v['angle']
    def stat(s,cmd):return s.c(cmd).split('>>')[-1].strip()[:60]
    def move(s,who,p,ang=(0,0,0)):
        for a,v in zip('xyz',ang):s.c(f'{who}.setangle {a} {v}')
        for a,v in zip('xyz',p):s.c(f'{who}.setpos {a} {v}')
    def spawn(s,form,p,actor=False,ang=(0,0,0)):
        r=s.call('world.place',form=hex(form))['formId'][2:]
        if not actor:s.c(r+'.disable')
        s.move(r,p,ang)
        if not actor:s.c(r+'.enable')
        s.wait(15);return r
    def boot(s):
        assert L.ours() and s.call('harness.status')['state']=='mainmenu'
        s.c('coc SpectacleIslandExt10');time.sleep(3)
        s.call('wait.state',state='ingame',timeoutMs=82000);s.wait(94)
        for c in ('tgm','set timescale to 0','set gamehour to 12','fw 2b52a','tdetect'):s.c(c)
        s.base=int(s.call('world.find',spec=L.MOD+'.esp|0x800')['formId'],16)
        s.move('player',[C[0],C[1]-150,C[2]+60]);s.wait(90);s.c('kah');s.c('player.stopcombat')
        t=time.perf_counter();s.call('wait.frames',n=60);s.fps=60/(time.perf_counter()-t)
        t=time.perf_counter();[s.get('14') for _ in range(20)];s.note('fps',round(s.fps,1),'sample ms',round((time.perf_counter()-t)*50,1))
    def sit(s,seat):
        s.note('snap',s.c(f'player.cf "Actor.SnapIntoInteraction" {seat}'));s.wait(100)
        for _ in range(8):
            if s.stat('player.getsitting').startswith('3'):break
            s.wait(45)
        st=s.stat('player.getsitting');s.note('sitting',st,'offset',[round(v,1) for v in sub(s.get('14')[0],s.get(seat)[0])]);return st
    def up(s,p=None):
        s.c('player.playidle idlestop');s.c('player.moveto player');s.move('player',p or [C[0],C[1]-150,C[2]+60]);s.wait(90)
        s.note('up',s.stat('player.getsitting'))
    def sample(s,name,car,seconds,each=None):
        rows=[];t0=time.perf_counter()
        while (t:=time.perf_counter()-t0)<seconds:
            if each:each(t)
            a=s.get(car);ta=time.perf_counter()-t0;b=s.get('14');tb=time.perf_counter()-t0
            rows.append([ta,*a[0],*a[1],tb,*b[0],*b[1]])
            if tb-t>2.5:s.note(name,'STOPPED: one sample took',round(tb-t,1),'s');break
        s.log['runs'][name]=rows;s.save()
        car0,car1=rows[0][1:4],rows[-1][1:4];p0,p1=rows[0][8:11],rows[-1][8:11]
        s.note(name,'samples',len(rows),'car moved',[round(v) for v in sub(car1,car0)],'rider moved',[round(v) for v in sub(p1,p0)])
def frames(prefix,car,pts,rider=None,lift=0):
    """One console batch file per 1/60 s: car (and rider) are set in the same frame."""
    for i,(p,a) in enumerate(pts):
        out=[]
        for who,dz in [(car,0)]+([(rider,lift)] if rider else []):
            out+=[f'{who}.setpos {k} {v:.3f}' for k,v in zip('xyz',(p[0],p[1],p[2]+dz))]
            if who!='player':out+=[f'{who}.setangle {k} {v:.3f}' for k,v in zip('xyz',a)]
        (L.GAME/f'{prefix}{i:04d}.txt').write_text('\n'.join(out)+'\n','ascii')
    last=[-1]
    def each(s):
        def go(t):
            i=min(len(pts)-1,int(t*60))
            if i!=last[0]:s.c(f'bat {prefix}{i:04d}');last[0]=i
        return go
    return each
def probe(x):
    s=Trial(x,'probe');s.boot()
    top=[C[0],C[1],C[2]+320];end=[top[0],top[1]+900,top[2]]
    go=lambda who:s.c(f'{who}.cf "ObjectReference.SplineTranslateTo" {end[0]} {end[1]} {end[2]} 0 0 0 900 300 0')
    seat=s.spawn(SEAT,top);s.wait(30)
    # 1. scripted translation of the seat
    s.sit(seat);s.note('call',go(seat));s.sample('seat-spline',seat,3.6);s.note('after',s.stat('player.getsitting'))
    s.up()
    # 2. the same seat, one position per frame
    s.move(seat,top);s.c(seat+'.disable');s.c(seat+'.enable');s.wait(30);s.sit(seat)
    pts=[([top[0],top[1]+300*i/60,top[2]],(0,0,0)) for i in range(181)]
    s.sample('seat-frame',seat,3.4,frames('cs',seat,pts)(s));s.note('after',s.stat('player.getsitting'));s.up()
    # 3. SetVehicle on an actor carrier
    a=s.spawn(SETTLER,top,True);s.c(a+'.setrestrained 1');s.c(a+'.cf "Actor.EnableAI" 0');s.move('player',[top[0],top[1]-60,top[2]]);
    s.note('vehicle',s.c(f'player.cf "Actor.SetVehicle" {a}'));s.wait(20);s.move(a,top);go(a)
    s.sample('vehicle-spline',a,3.6);s.note('clear',s.c('player.cf "Actor.SetVehicle" none'));s.up()
    # 4. the player reference itself, next to a separately moving seat
    s.move(seat,top);s.c(seat+'.disable');s.c(seat+'.enable');s.move('player',top);s.wait(3)
    go(seat);go('player');s.sample('player-spline',seat,3.6);s.c('player.cf "ObjectReference.StopTranslation"');s.up()
    # 5. player and seat set together every frame
    s.sample('player-frame',seat,3.4,frames('cp',seat,pts,'player',10)(s));s.up()
    s.note('done',x.call('harness.status')['state'])
def full(x):
    """Whole course. rider(player|ghost|sitting|vehicle) - drive(complete|almost).
    player: standing, moved beside the seat. sitting: seated and moved together with the seat."""
    s=Trial(x,'full');s.log['base']={};s.boot()
    data=json.loads((R/'build/course.json').read_text('utf8'));o=data['origin'];T=data['rows'][-1][0]
    start=[a+b for a,b in zip(o,data['rows'][0][2:5])]
    driver=s.spawn(s.base,[C[0]-300,C[1],C[2]+40])
    for m in sys.argv[2:]:
        rider,drive,*opt=m.split('-');seat=s.spawn(SEAT,start);s.wait(45);car=seat;second='14'
        if rider=='sitting':
            if not s.sit(seat).startswith('3'):s.note(m,'SKIPPED not seated');s.c(seat+'.disable');continue
        elif rider=='vehicle':                 # AI stays on this time
            car=s.spawn(SETTLER,start,True);s.c(car+'.setrestrained 1');second=seat
            s.move('player',start);s.c(f'player.cf "Actor.SetVehicle" {car}')
        else:
            s.move('player',start)
            if rider=='ghost':s.note('tcl',s.c('tcl'))      # player collision off, to test the overlap idea
        s.call('camera.set',mode='first')
        s.log['base'][m]=[0,0,0]               # every rider starts on the seat origin
        s.c(f'{driver}.cf "P1NCoasterTrial.Begin" {car} {second} {int(drive=="almost")} {dict(speed=1,angle=2).get(opt[0] if opt else "",0)}')
        s.sample(m,car,T+(1.5 if drive=='almost' else 5),look(s) if 'look' in opt else None)
        s.note(m,'sitting',s.stat('player.getsitting'));s.c(f'{driver}.cf "P1NCoasterTrial.Cease"');s.wait(10)
        if rider=='vehicle':s.c(car+'.disable')
        if rider=='ghost':s.note('tcl',s.c('tcl'))
        d=[b[0]-a[0] for a,b in zip(s.log['runs'][m],s.log['runs'][m][1:])];s.note(m,'longest sample gap ms',round(max(d)*1000))
        s.c(seat+'.disable');s.wait(5);s.up()
    s.note('done',x.call('harness.status')['state'])
def split(x):
    """Which reference makes chained moves hitch? Watches the time of every call and stops at the first long one."""
    s=Trial(x,'split');s.boot()
    data=json.loads((R/'build/course.json').read_text('utf8'));o=data['origin'];start=[a+b for a,b in zip(o,data['rows'][0][2:5])]
    driver=s.spawn(s.base,[C[0]-300,C[1],C[2]+40]);dummy=s.spawn(XM,[C[0]-300,C[1],C[2]+40])
    for name in sys.argv[2:]:
        who,style=name.split('-')
        if who=='seat':car=s.spawn(SEAT,start);s.wait(45)
        else:car='14';s.move('player',start)
        s.c(f'{driver}.cf "P1NCoasterTrial.Begin" {car} {dummy} {int(style=="almost")} 0')
        rows=[];t0=last=time.perf_counter()
        while last-t0<13:
            p,_=s.get(car);now=time.perf_counter();rows.append([round(now-t0,3),round(now-last,3),*[round(a-b,1) for a,b in zip(p,o)]]);slow=now-last;last=now
            if slow>2.5:break
        s.log['runs'][name]=rows;d=sorted(r[1] for r in rows)
        s.note(name,'samples',len(rows),'end',rows[-1],'median ms',round(d[len(d)//2]*1000),'over 200ms',[(r[0],r[1],r[3]) for r in rows if r[1]>.2][:12])
        s.c(f'{driver}.cf "P1NCoasterTrial.Cease"');s.wait(5)
        if who=='seat':s.c(car+'.disable')
        else:s.move('player',[C[0],C[1]-150,C[2]+60]);s.wait(60)
    s.note('done',x.call('harness.status')['state'])
def look(s):
    """Move the mouse during the ride: right for a second, then left."""
    done=[]
    def go(t):
        k=int(t*4)
        if 8<=k<24 and k not in done:s.call('input.mouse',dx=60 if k<16 else -60,dy=0);done.append(k)
    return go
FF=str(Path.home()/'Documents/Codex/2026-12-23/new-chat/work/deps/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v9.0.2.exe')
def film(x):
    """Record the lab window from outside. Names: view(first|out)-turn(none|speed|angle)."""
    import subprocess,importlib.util,psutil
    spec=importlib.util.spec_from_file_location('winshot',R.parent/'old-west/test/winshot.py');W=importlib.util.module_from_spec(spec);spec.loader.exec_module(W)
    s=Trial(x,'film');s.boot();data=json.loads((R/'build/course.json').read_text('utf8'));o=data['origin'];T=data['rows'][-1][0];start=[a+b for a,b in zip(o,data['rows'][0][2:5])]
    s.call('hud.set',visible=False);s.call('window.set',visible=True);s.wait(30)
    pid=[p.pid for p in psutil.process_iter(['name']) if p.info['name']=='Fallout4.exe'];assert len(pid)==1 and L.ours();h=W.window(pid[0]);assert h
    driver=s.spawn(s.base,[C[0]-300,C[1],C[2]+40])
    for m in sys.argv[2:]:
        view,turn=m.split('-');seat=s.spawn(SEAT,start);s.wait(45);assert s.sit(seat).startswith('3')
        if view=='out':x.cam([o[0]+900,o[1]+1500,o[2]+520],[o[0]+150,o[1]+2300,o[2]+120],wait=30)
        else:s.call('camera.set',mode='first');s.wait(30)
        out=s.root/(m+'.mp4')
        p=subprocess.Popen([FF,'-y','-v','error','-f','lavfi','-i',f'gfxcapture=hwnd={h}:capture_cursor=0:max_framerate=60,hwdownload,format=bgra','-t',str(T+3),'-c:v','libx264','-preset','ultrafast','-crf','16','-pix_fmt','yuv420p',str(out)],stderr=subprocess.PIPE)
        time.sleep(1.2);s.c(f'{driver}.cf "P1NCoasterTrial.Begin" {seat} 14 1 {dict(none=0,speed=1,angle=2)[turn]}')
        err=p.communicate(timeout=60)[1].decode('utf8','replace')[-300:];s.note(m,'video',out.stat().st_size if out.exists() else 0,err)
        s.note('sitting',s.stat('player.getsitting'));s.c(f'{driver}.cf "P1NCoasterTrial.Cease"');s.call('camera.set',mode='first');s.c(seat+'.disable');s.wait(5);s.up()
    s.call('window.set',visible=False);s.note('done',x.call('harness.status')['state'])
BODIES=dict(seat=SEAT,carriage=0x1ed7aa,mini=0x188d20,lifeboat=0x72353,platform=0x130a3d)
DLC=dict(cart=0x383fc,rocket=0x383ff,mine=0x28849)      # DLCNukaWorld.esm: DLC04_RC_Cart01, Cart02, MineCartCar01
def view(x):
    """Window stays hidden; the harness saves rendered frames. Is each body drawn where the game says it is?
    Names: seat|carriage|mini (from outside), eyes (seated, first person), still (seated, close from outside)."""
    s=Trial(x,'view');s.boot();data=json.loads((R/'build/course.json').read_text('utf8'));o=data['origin'];T=data['rows'][-1][0];start=[a+b for a,b in zip(o,data['rows'][0][2:5])]
    s.call('hud.set',visible=False)
    driver=s.spawn(s.base,[C[0]-300,C[1],C[2]+40]);dummy=s.spawn(XM,[C[0]-300,C[1],C[2]+40])
    def snap(n):
        r=x.capture(path=str(s.root/(n+'.png')),timeoutMs=6000);assert r['saved'],r
    for m in sys.argv[2:]:
        rider=m in('eyes','still','look');form=int(s.call('world.find',spec=f'DLCNukaWorld.esm|{DLC[m]:#x}')['formId'],16) if m in DLC else BODIES.get(m,SEAT);car=s.spawn(form,start);s.wait(45)
        if rider:assert s.sit(car).startswith('3')
        eye=[o[0]+1700,o[1]+1300,o[2]+420]
        if m=='still':
            x.cam([start[0]+260,start[1]+160,start[2]+110],[start[0],start[1],start[2]+50],wait=40);snap('still-before')
            s.call('camera.set',mode='third');s.wait(40);snap('still-third');s.call('camera.set',mode='first');s.wait(20)
        else:
            if rider:s.call('camera.set',mode='first');s.wait(30)
            else:x.cam(eye,[o[0],o[1]+1300,o[2]+300],wait=40)
            s.c(f'{driver}.cf "P1NCoasterTrial.Begin" {car} {"14" if rider else dummy} 1 0');rows=[];t0=time.perf_counter();n=0
            turn=look(s) if m=='look' else None
            while time.perf_counter()-t0<T+1:
                if turn:turn(time.perf_counter()-t0)
                a=s.get(car);ta=time.perf_counter()-t0;p=s.get('14');name=f'{m}-{n:03d}';snap(name);b=s.get(car);tb=time.perf_counter()-t0
                rows.append(dict(shot=name,t=[ta,tb],before=a,after=b,rider=p,camera=s.call('camera.get') if m=='eyes' else None));n+=1
            s.log['runs'][m]=dict(eye=eye,look=[o[0],o[1]+1300,o[2]+300],rows=rows);s.note(m,'shots',n)
            s.c(f'{driver}.cf "P1NCoasterTrial.Cease"')
        s.call('camera.set',mode='first');s.c(car+'.disable');s.wait(10)
        if rider:s.wait(120)
    s.note('done',x.call('harness.status')['state'])
def combo(x):
    """Drawn car and rider are moved separately; the furniture stays at the station. Then look around and stand up."""
    s=Trial(x,'combo');s.boot();data=json.loads((R/'build/course.json').read_text('utf8'));o=data['origin'];T=data['rows'][-1][0];start=[a+b for a,b in zip(o,data['rows'][0][2:5])]
    s.call('hud.set',visible=False);driver=s.spawn(s.base,[C[0]-300,C[1],C[2]+40]);seat=s.spawn(SEAT,start);s.wait(45);assert s.sit(seat).startswith('3')
    car=s.spawn(BODIES['lifeboat'],[start[0],start[1],start[2]-40]);s.call('camera.set',mode='first');s.wait(30)
    s.c(f'{driver}.cf "P1NCoasterTrial.Begin" {car} 14 1 0');rows=[];turn=look(s);t0=time.perf_counter();n=0
    while time.perf_counter()-t0<T+1:
        turn(time.perf_counter()-t0);a=s.get(car);b=s.get('14');t=time.perf_counter()-t0;name=f'look-{n:03d}';r=x.capture(path=str(s.root/(name+'.png')),timeoutMs=6000);assert r['saved']
        rows.append(dict(shot=name,t=[t,t],before=a,after=a,rider=b));n+=1
    s.log['runs']['look']=dict(eye=[0,0,0],look=[0,1,0],rows=rows);s.note('gap max',round(max(math.dist(q['before'][0],q['rider'][0]) for q in rows)),'sitting',s.stat('player.getsitting'))
    s.c(f'{driver}.cf "P1NCoasterTrial.Cease"');s.note('at end',[round(v) for v in s.get('14')[0]])
    s.call('input.button',key='event:Activate',holdMs=120);t0=time.perf_counter()
    for k in range(8):
        time.sleep(.7);s.note('exit %.1f'%(time.perf_counter()-t0),s.stat('player.getsitting'),[round(v) for v in s.get('14')[0]])
    s.note('done',x.call('harness.status')['state'])
def npc(x):
    """One settler on the course. Names: plain|held|noai, then -turn (rotation speed) or -angle (SetAngle), then -boat (drawn car).
    The free camera keeps the settler's reported position in the centre, so a settler drawn elsewhere shows at once."""
    s=Trial(x,'npc');s.boot();data=json.loads((R/'build/course.json').read_text('utf8'));o=data['origin'];T=data['rows'][-1][0];start=[a+b for a,b in zip(o,data['rows'][0][2:5])]
    s.call('hud.set',visible=False);driver=s.spawn(s.base,[C[0]-300,C[1],C[2]+40])
    def follow(p,wait=0):x.cam([p[0]+230,p[1]+170,p[2]+130],[p[0],p[1],p[2]+50],wait=wait)
    def state(w):return dict(sit=s.stat(w+'.getsitting'),dead=s.stat(w+'.getdead'),pos=[round(v) for v in s.get(w)[0]])
    for m in sys.argv[2:]:
        mode,*opt=m.split('-');who=s.spawn(SETTLER,[C[0]+120,C[1]+60,C[2]+40],actor=True);s.wait(60);s.note(m,'before',state(who))
        g=s.get(who)[0];seat=s.spawn(SEAT,[g[0]-60,g[1]-60,g[2]]);s.wait(30);s.note('snap',s.c(f'{who}.cf "Actor.SnapIntoInteraction" {seat}'))      # settlers walk to a seat, so it stands on the ground
        for _ in range(10):
            s.wait(40)
            if s.stat(who+'.getsitting').startswith('3'):break
        st=state(who);s.note(m,'seated',st,'seat',[round(v) for v in s.get(seat)[0]])
        if mode=='held':s.note('restrain',s.c(f'{who}.cf "Actor.SetRestrained" 1'))
        if mode=='noai':s.note('ai off',s.c(f'{who}.cf "Actor.EnableAI" 0'))
        car=s.spawn(BODIES['lifeboat'] if 'boat' in opt else XM,[start[0],start[1],start[2]-40]);follow(start,40)
        s.move(who,start)                                          # last thing before the start: an unheld settler falls
        s.c(f'{driver}.cf "P1NCoasterTrial.Begin" {car} {who} 1 {1 if "turn" in opt else 2 if "angle" in opt else 0}');rows=[];t0=time.perf_counter();n=0
        while (t:=time.perf_counter()-t0)<T+2.5:
            a=s.get(car);b=s.get(who);t=time.perf_counter()-t0;name=None
            if n%4==0 and 'quiet' not in opt:
                follow(b[0]);name=f'{m}-{n:03d}';r=x.capture(path=str(s.root/(name+'.png')),timeoutMs=6000);assert r['saved']
            rows.append([t,*a[0],*a[1],t,*b[0],*b[1],name]);n+=1
            if n%25==0:s.note(m,round(t,1),'sit',s.stat(who+'.getsitting'))
            if time.perf_counter()-t0-t>3:s.note(m,'STOPPED');break
        s.log['runs'][m]=[r[:-1] for r in rows];s.log.setdefault('shots',{})[m]=[[r[0],r[-1]] for r in rows if r[-1]]
        gap=[math.dist(r[1:4],r[8:11]) for r in rows];s.note(m,'samples',n,'gap median',round(sorted(gap)[n//2],1),'max',round(max(gap),1),'yaw car/settler',[round(math.degrees(rows[-1][k])) for k in(6,13)],'after ride',state(who))
        s.c(f'{driver}.cf "P1NCoasterTrial.Cease"')
        if mode=='held':s.c(f'{who}.cf "Actor.SetRestrained" 0')
        if mode=='noai':s.c(f'{who}.cf "Actor.EnableAI" 1')
        s.move(who,[C[0]+120,C[1]+60,C[2]+40])
        if 'idle' in opt:s.note('stand',s.c(f'{who}.playidle idlestop'))
        elif 'off' in opt:s.c(seat+'.disable')                     # take the furniture away
        else:s.note('stand',s.c(f'{who}.cf "Actor.SnapIntoInteraction" none'))
        s.c(who+'.evp');way=[]
        for _ in range(8):time.sleep(1.2);way.append(state(who))
        s.note(m,'10 s after',way[0],way[3],way[-1],'package',s.stat(who+'.getcurrentaipackage'))
        if 'again' in opt:                                         # does the settler walk and sit on their own feet again?
            g=s.get(who)[0];two=s.spawn(SEAT,[g[0]-260,g[1]-160,g[2]]);s.c(f'{who}.cf "Actor.SnapIntoInteraction" {two}');t0=time.perf_counter()
            while time.perf_counter()-t0<12:
                v=state(who);s.note('again %.1f'%(time.perf_counter()-t0),v['sit'],v['pos'])
                if v['sit'].startswith('3'):break
                time.sleep(.6)
            s.c(two+'.disable')
        for r in(who,car,seat):s.c(r+'.disable')
        s.wait(15)
    s.note('done',x.call('harness.status')['state'])
def rails(x):
    """Nuka-World rails joined end to end, the cart at speeds worked out from their height.  Views: eyes | side"""
    view=sys.argv[2];s=Trial(x,'rails-'+view);s.boot();d=json.loads((R/'build/rail_course.json').read_text('utf8'));legs=d['legs'];o=d['rails'][0]['pos']
    s.call('hud.set',visible=False);find=lambda spec:int(s.call('world.find',spec=spec)['formId'],16)
    for q in d['rails']:s.spawn(find(f"DLCNukaWorld.esm|{q['form']:#x}"),q['pos'],ang=q['ang'])
    driver=s.spawn(find(L.MOD+'.esp|0x801'),[C[0]-300,C[1],C[2]+40]);cart=s.spawn(find(L.MOD+'.esp|0x802'),legs[0]['pos'],ang=legs[0]['ang'])
    def snap(n):r=x.capture(path=str(s.root/(n+'.png')),timeoutMs=6000);assert r['saved'];return n
    if view=='fit':                                                # a settler shows how the seated body sits in the cart
        who=s.spawn(SETTLER,[C[0]+120,C[1]+60,C[2]+40],actor=True);s.wait(60);g=s.get(who)[0];seat=s.spawn(SEAT,[g[0]-60,g[1]-60,g[2]]);s.c(f'{who}.cf "Actor.SnapIntoInteraction" {seat}');s.wait(240);s.c(f'{who}.cf "Actor.SetRestrained" 1')
        p=legs[0]['pos']
        for k,(a,b,h) in enumerate(((0,-330,60),(-330,-60,120),(120,-200,260))):
            x.cam([p[0]+a,p[1]+b,p[2]+h],[p[0],p[1],p[2]+45],wait=30)
            s.move(who,legs[0]['rpos'],legs[0]['rang']);snap(f'fit-{k}')
        s.note('sit',s.stat(who+'.getsitting'));x.cam([o[0]+500,o[1]-2600,o[2]+1500],[o[0]-4200,o[1]+300,o[2]+300],wait=40);snap('course');return
    seat=s.spawn(SEAT,legs[0]['rpos'],ang=legs[0]['rang']);s.wait(45);assert s.sit(seat).startswith('3');s.c(seat+'.disable') if 0 else None
    s.call('camera.set',mode='first') if view=='eyes' else x.cam([o[0]-3600,o[1]-3300,o[2]+1500],[o[0]-4200,o[1]+300,o[2]+500]);s.wait(30)
    second=s.spawn(find(L.MOD+'.esp|0x801'),[C[0]-300,C[1]+60,C[2]+40])
    for q in(driver,second):s.c(f'{q}.cf "P1NCoasterRails.Prepare"')
    s.wait(20);s.c(f'{second}.cf "P1NCoasterRails.Begin" {cart} 14 2 1 0 1');s.c(f'{driver}.cf "P1NCoasterRails.Begin" {cart} 14 1 1 0 1');rows=[];t0=time.perf_counter();n=0;T=sum(l['t'] for l in legs)
    while (t:=time.perf_counter()-t0)<T+2:
        a=s.get(cart);ta=time.perf_counter()-t0;b=s.get('14');rows.append([ta,*a[0],*a[1],time.perf_counter()-t0,*b[0],*b[1],snap(f'{view}-{n:03d}') if n%14==0 else None]);n+=1
        if time.perf_counter()-t0-t>6:s.note('STOPPED');break
    s.log['runs'][view]=[q[:-1] for q in rows];s.log['shots']=[[q[0],q[-1]] for q in rows if q[-1]]
    s.note('samples',n,'planned',round(T,1),'end miss',round(math.dist(rows[-1][1:4],legs[-1]['pos'])),'rider-cart',round(math.dist(rows[-1][1:4],rows[-1][8:11])),'sit',s.stat('player.getsitting'));[s.c(f'{q}.cf "P1NCoasterRails.Cease"') for q in(driver,second)]
def drift(x):
    """Which way of giving orders keeps the cart and the player together? From the top of the hill to the brakes, no pictures.
    Names: one|two (scripts), -long (two legs per order), -flat (cart in straight legs too). One name per launch: a second sit fails.
    The console's getdistance reads both in the same frame, so its numbers carry no timing error."""
    s=Trial(x,'drift');s.boot();d=json.loads((R/'build/rail_course.json').read_text('utf8'));legs=d['legs'];find=lambda n:int(s.call('world.find',spec=f'{L.MOD}.esp|{n:#x}')['formId'],16)
    first=next(i for i,l in enumerate(legs) if l['pos'][0]<d['rails'][4]['pos'][0]);at=legs[first-1];T=sum(l['t'] for l in legs[first:]);s.log['first']=first
    A,B=[s.spawn(find(0x801),[C[0]-300,C[1]+40*k,C[2]+40]) for k in(0,1)]
    for q in(A,B):s.c(f'{q}.cf "P1NCoasterRails.Prepare"')
    for m in sys.argv[2:]:
        cart=s.spawn(find(0x802),at['pos'],ang=at['ang']);seat=s.spawn(SEAT,at['rpos'],ang=at['rang']);s.wait(30)
        if not s.sit(seat).startswith('3'):s.note(m,'not seated');break
        k=2 if 'long' in m else 1;z=int('flat' in m);s.wait(10)
        if m.startswith('two'):s.c(f'{B}.cf "P1NCoasterRails.Begin" {cart} 14 2 {k} {first} {z}');s.c(f'{A}.cf "P1NCoasterRails.Begin" {cart} 14 1 {k} {first} {z}')
        else:s.c(f'{A}.cf "P1NCoasterRails.Begin" {cart} 14 0 {k} {first} {z}')
        rows=[];t0=time.perf_counter()
        while (t:=time.perf_counter()-t0)<T+1.5:
            d=float(s.stat(f'player.getdistance {cart}'));rows.append([time.perf_counter()-t0,d,*(s.get(cart)[0] if len(rows)%4==0 else [None]*3)])
            if time.perf_counter()-t0-t>2.5:s.note('STOPPED');break
        s.log['runs'][m]=rows;s.save();s.note(m,'samples',len(rows))
        for q in(A,B):s.c(f'{q}.cf "P1NCoasterRails.Cease"')
        s.c(seat+'.disable');s.c(cart+'.disable');s.wait(60)
        s.move('player',[C[0],C[1]-150,C[2]+60]);s.wait(60)
    s.note('done',x.call('harness.status')['state'])
if __name__=='__main__':
    sys.dont_write_bytecode=True
    L.run(dict(probe=probe,full=full,split=split,film=film,view=view,combo=combo,npc=npc,rails=rails,drift=drift)[sys.argv[1]],size=(1280,720))
