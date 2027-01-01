"""Snap the rails through the real workshop menu, window hidden.  python test/workshop.py <host> <piece> [<host> <piece> ...]
A host rail stands in front of the player; the wanted piece is picked in the menu, aimed at the host's far end and built.
A pass means the held piece jumps to the exact joint for several aims, and stays there once built."""
import sys,json,math,time,datetime
sys.dont_write_bytecode=True
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'test'),str(R/'src')]
import lab as L,pieces as K,coaster_kit as B
C=[75008.,-62848.,964.];WS='161f4b'
NAMES={B.PIECE[k]:k for k in B.ORDER}|{B.HALL+i:k for i,k in enumerate(B.STAND)}|{B.POSTS+i:f'post{i}' for i in range(3)}|{B.SETS+i:k for i,k in enumerate(B.F.B)}|{B.RIDE+i:k for i,k in enumerate(B.RIDES)}|{B.WIRES+i:k for i,k in enumerate(B.switches.KIND)}|{B.MONO+i:k for i,k in enumerate(B.MONOS)}
def right(h):h=math.radians(h);return lambda p:[p[0]*math.cos(h)+p[1]*math.sin(h),-p[0]*math.sin(h)+p[1]*math.cos(h),p[2]]
class Shop:
    def __init__(s,x,name):
        s.x=x;s.call=x.call;s.c=x.c;s.wait=x.wait;s.root=R/'qa'/(datetime.datetime.now().strftime('%m%d-%H%M%S')+'-shop-'+name);s.root.mkdir(parents=True);s.log=[]
    def note(s,*a):print(*a,flush=True);s.log.append([str(v) for v in a]);(s.root/'log.json').write_text(json.dumps(s.log,ensure_ascii=False,indent=0),'utf8')
    def pos(s,i):
        try:q=s.x.pos(i if isinstance(i,str) else f'{i:08x}')
        except Exception:return None
        return None if not q or q.get('deleted') or q.get('disabled') else q
    def move(s,w,p,yaw=0):
        for a,v in zip('xyz',(0,0,yaw)):s.c(f'{w}.setangle {a} {v}')
        for a,v in zip('xyz',p):s.c(f'{w}.setpos {a} {C["xyz".index(a)]+v}')
    def put(s,k,p,yaw=0):
        r=s.call('world.place',form=hex(s.base+B.PIECE[k]))['formId'][2:];s.c(r+'.disable');s.move(r,p,yaw);s.c(r+'.enable');return r
    def boot(s):
        s.c('coc SpectacleIslandExt10');time.sleep(3);s.call('wait.state',state='ingame',timeoutMs=82000);s.wait(94)
        for c in ('tgm','set timescale to 0','set gamehour to 12','fw 2b52a','tdetect',WS+'.cf "WorkshopScript.SetOwnedByPlayer" 1','player.additem 1eed7 1','player.equipitem 1eed7 1'):s.c(c)
        s.base=int(s.call('world.find',spec=L.MOD+'.esp|0x800')['formId'],16)-0x800;s.move('player',(0,-200,100));s.wait(92);s.c('kah')
        for v in (0x731a4,0x106d99,0x731a3,0x69085):s.c(f'{WS}.additem {v:x} 400 1')
    def menus(s):return s.call('input.state')['menus']
    def key(s,k,n=1,d=.36):
        for _ in range(n):s.call('input.button',key=k,holdMs=72);time.sleep(d)
    def open(s):
        s.call('camera.set',mode='first');s.call('hud.set',visible=True);s.c('enableplayercontrols');s.c('cgf "Game.SetInChargen" false false false')
        s.c(WS+'.cf "ObjectReference.StartWorkshop" 1');time.sleep(2.7)
        for _ in range(4):
            if 'MessageBoxMenu' not in s.menus():break
            s.key('Enter',d=1)
        assert 'WorkshopMenu' in s.menus(),s.menus()
    def shut(s):
        if 'WorkshopMenu' in s.menus():s.c(WS+'.cf "ObjectReference.StartWorkshop" 0');time.sleep(2.2)
    def pick(s,k,first):
        """Walk the menu, reading back what the player holds: that tells where the menu stands."""
        where=lambda n:next(((g,q[2].index(n)) for g,q in enumerate(B.GROUPS) if n in q[2]),None);g,n=where(k)
        if not first:s.key('Down',4,.45);s.key('Left',12,.2);time.sleep(.3)      # back to the first tab
        if 1:
            for key,m in (('Up',1),('Right',30),('Up',1),('Up',1)):s.key(key,m,.26 if m>20 else .39);time.sleep(.27)
        for _ in range(9):
            time.sleep(.5);r=s.held();at=r and where(r[1])
            if not at:
                s.key('Up',1);continue
            if at==(g,n):return r
            if at[0]!=g:s.key('Down',1);d=g-at[0]
            else:d=n-at[1]
            s.key('Right' if d>0 else 'Left',abs(d),.3)
            if at[0]!=g:s.key('Up',1)
        s.note('pick',k,'ended at',at);return None
    seen=()      # what stood there before the menu opened
    def held(s):
        q=[r for r in s.ours(s.top,s.mark()) if r[0] not in s.seen];return q[0] if q else None
    top=0
    def mark(s):
        # the game hands out freed numbers again, so the newest thing need not have the highest one: look a little further than the highest seen
        m=int(s.call('world.place',form='0x3b')['formId'],16);s.c(f'{m:x}.disable');s.top=max(s.top,m)
        while any(s.pos(i) for i in range(s.top+1,s.top+13)):s.top+=12
        return s.top
    def ours(s,low,high):
        out=[]
        for i in range(high+6,low-60,-1):
            q=s.pos(i)
            if q and NAMES.get(int(q['baseId'],16)-s.base):out.append((i,NAMES[int(q['baseId'],16)-s.base],[a-b for a,b in zip(q['position'],C)],round(math.degrees(q['angle'][2])%360,2)))
        return out
def run(x):
    pairs=list(zip(sys.argv[1::2],sys.argv[2::2]));s=Shop(x,'-'.join(sys.argv[1:3]));s.boot();host,want=pairs[0];z=40.
    e,h=K.end(host);dist=190.;target=[0.,dist,z];o=right(0)(e);start=[target[0]-o[0],target[1]-o[1],z-o[2]]
    s.put(host,start,0);s.move('player',(100,-60,20));s.c('player.setangle x 18');s.wait(60);s.open();low=s.mark();s.seen=[r[0] for r in s.ours(low,low)];s.pick(want,True);time.sleep(1.5)
    expect=(target,h%360)
    def held():
        q=[r for r in s.ours(low,s.mark()) if r[1]==want];return q[0] if q else None
    r=held()
    if not r:s.key('Enter',d=1.1);r=held()
    s.note('held',r,s.menus())      # no picture while the workshop is open: the game died right after it, twice
    if not r:return
    good=0;first=None
    for yaw in (-28,-22,-16,-10):
        for a in (4,10,16,22):
            s.c(f'player.setangle z {yaw}');s.c(f'player.setangle x {a}');time.sleep(.45);q=s.pos(r[0]);p=[u-v for u,v in zip(q['position'],C)];w=math.degrees(q['angle'][2])%360
            miss=math.dist(p,target);turn=abs((w-expect[1]+180)%360-180);ok=miss<.5 and turn<.5;good+=ok
            if ok and first is None:first=(yaw,a)
            s.note('aim',yaw,a,'miss %.1f turned %.1f'%(miss,turn),'SNAP' if ok else [round(v) for v in p],round(w))
    s.note('snapped in',good,'of 16 aims')
    if first:
        s.c(f'player.setangle z {first[0]}');s.c(f'player.setangle x {first[1]}');time.sleep(.6);s.key('Enter',d=1.3);s.shut();s.wait(60)
        b=[q for q in s.ours(low,s.mark()) if q[1]==want and math.dist(q[2],target)<1];s.note('built',b)
    s.shut();s.call('hud.set',visible=False);x.cam([C[0]+900,C[1]-300,C[2]+500],[C[0],C[1]+300,C[2]],40);x.capture(path=str(s.root/'after.png'),timeoutMs=9000)
if __name__=='__main__':L.run(run,size=(1280,720))
