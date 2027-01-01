"""Getting on, with our own eyes and the real E key, one ride after the other in one game: bash film/scenes.sh rec boards [ride ...]  -> build/film/board-<ride>"""
import sys,time,math,json
from pathlib import Path
R=Path(__file__).resolve().parents[1]
ALL=('wizard','ship','carousel','drop_base','coaster_wheel','big_ferris')
def add(S,g):globals().update({k:v for k,v in g.items() if k not in('R','add') and k[:2]!='__'});S['boards']=boards
def boards(s):
    base(s);s.c('fov 85 85');s.call('camera.set',mode='first');menu=lambda:'MessageBoxMenu' in str(s.menus())
    for key in [k for k in sys.argv[2:]] or ALL:
        s.c('set gamehour to '+('12' if key=='wizard' else '18.9'));made=[]
        if key=='wizard':
            low,up,cart,st=M.lay(s,key,120.);place_=lambda d:([170.+d*.35,256.-d,up+B.BASE+4],0);q,h,pitch=[170.,60.,up+B.BASE+6],0.,20.;turn=270.
        else:
            k='ride_'+key;p=json.loads((R/f'build/rides/{k}.json').read_text());bx,by,a=p.get('booth',B.BIGBOOTH);made=[place(s,s.base+B.RIDE+list(B.RIDES).index(k),[0,0,0])]
            if key=='drop_base':
                for i in range(1,4):made.append(place(s,s.base+B.RIDE+list(B.RIDES).index('ride_drop_mid'),[0,0,62+256.*i]))
                made.append(place(s,s.base+B.RIDE+list(B.RIDES).index('ride_drop_top'),[0,0,62+256.*4]))
            h=a%360;r=math.radians(a);d=430.;q=[bx-d*math.sin(r),by-d*math.cos(r),6.];pitch=2.
            if key!='big_ferris':people=[s.call('world.place',form='00020593')['formId'][2:] for _ in range(4)];[s.move(v,[bx-700*math.sin(r)+170*i-250,by-700*math.cos(r),20],0) for i,v in enumerate(people)];[s.c(f'{v}.setlinkedref {W.WS} 54ba6') for v in people];made+=people
        s.wait(200);s.move('player',q,h);s.wait(40);s.c(f'player.setangle x {pitch}');s.wait(20);s.call('hud.set',visible=True);state=dict(n=0,t=0.,g=None);c=Clock(s);goal=([bx-112*math.sin(r),by-112*math.cos(r)] if key!='wizard' else None)
        def act(t):
            """walk up, E, yes; then the ride itself"""
            n=state['n']
            if n==0 and t>1.:
                state['n']=1
                if goal:
                    left=430-112;s.call('input.button',key='W',holdMs=int(left/.36))
                else:
                    for i in range(1,31):s.c(f'player.setangle z {-90*i/30%360}');s.c(f'player.setangle x {20+14*i/30}');time.sleep(.02)
                    s.c(f'player.setpos y {C[1]+256}')
            elif n==1 and t>2.6:
                if goal:
                    w=s.pos('14')['position'];print(key,'stands',[round(w[i]-C[i]-goal[i]) for i in(0,1)],flush=True)
                state['n']=2;s.key('E',d=.05);state['t']=t
            elif n==2 and key!='wizard' and t>state['t']+.8 and menu():time.sleep(.5);s.key('Enter',d=.05);state['n']=3;state['g']=t
            elif n==2 and key=='wizard':state['n']=3;state['g']=t
            elif n==3 and t>state['g']+.8 and not menu():s.call('hud.set',visible=False);state['n']=4
            return False
        secs=dict(wizard=21.,big_ferris=40.,coaster_wheel=26.,drop_base=26.).get(key,24.);stretch(s,c,'board-'+key,.4,secs,None,1.,None,stop=act);print(key,'step',state['n'],s.c('player.getsitting').split('>>')[-1].strip(),flush=True);s.call('hud.set',visible=False)
        if key=='wizard':t=time.time()
        else:s.c(made[0]+'.cf "P1NRCRide.CancelRide"');time.sleep(3);s.c(made[0]+'.cf "P1NRCRide.Unhang"')
        if key=='wizard':
            while time.time()-t<90 and not s.c('player.getsitting').split('>>')[-1].strip().startswith('0'):time.sleep(.4)
            s.move('player',(-900,-900,60));made=[f'{i:x}' for i in range(low,s.mark()+1)]
        for v in made:s.c(v+'.disable')
        s.wait(60)
