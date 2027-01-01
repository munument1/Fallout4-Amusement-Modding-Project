"""The parts guide and the how-to pictures for the Nexus page, in English.  python -X utf8 nexus/sheets.py  -> nexus/images/2x-*.jpg, 3x-*.jpg"""
import sys,json
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageOps
R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'src'),str(R/'rides-kit')];sys.dont_write_bytecode=True
import coaster_kit as B,switches
G=R/'build/guide';OUT=R/'nexus/images';OUT.mkdir(parents=True,exist_ok=True);PAPER=(239,230,208);CARD=(250,245,232);INK=(44,36,30);SOFT=(112,98,84);RED=(150,42,32);GOLD=(214,160,54)
font=lambda n,z:ImageFont.truetype('C:/Windows/Fonts/'+n,z);HEAD=lambda z:font('georgiab.ttf',z);BOLD=lambda z:font('segoeuib.ttf',z);TEXT=lambda z:font('segoeui.ttf',z)
NAME={k:v[0] for D in(B.K.P,B.RIDES,B.STAND,B.MONOS,switches.KIND,B.F.B) for k,v in D.items()};NAME.update(post0='Support 6 m',post1='Support 15 m',post2='Support 34 m')
def wrap(d,t,f,w):
    out=[]
    for p in t.split('\n'):
        l=''
        for q in p.split():
            if d.textlength((l+' '+q).strip(),font=f)>w and l:out.append(l);l=q
            else:l=(l+' '+q).strip()
        out.append(l)
    return out
def page(title,sub,w,h):
    im=Image.new('RGB',(w,h),PAPER);d=ImageDraw.Draw(im);d.rectangle((0,0,w,128),fill=RED);d.rectangle((0,128,w,136),fill=GOLD);d.text((48,64),title,font=HEAD(54),fill=(255,246,226),anchor='lm');d.text((w-48,64),sub,font=TEXT(27),fill=(255,226,178),anchor='rm')
    d.text((w-48,h-26),'Wasteland Coasters  |  Fallout 4 settlement kit',font=TEXT(21),fill=SOFT,anchor='rm');return im,d
def paste(im,f,box,pad=10):
    x0,y0,x1,y1=box;q=Image.open(f).convert('RGBA');q=q.crop(q.getbbox());q.thumbnail((x1-x0-2*pad,y1-y0-2*pad),Image.Resampling.LANCZOS) if q.width>x1-x0-2*pad or q.height>y1-y0-2*pad else None
    if q.width<x1-x0-2*pad and q.height<y1-y0-2*pad:k=min((x1-x0-2*pad)/q.width,(y1-y0-2*pad)/q.height,1.5);q=q.resize((round(q.width*k),round(q.height*k)),Image.Resampling.LANCZOS)
    im.paste(q,((x0+x1-q.width)//2,(y0+y1-q.height)//2),q)
def size(k):
    z=np.load(G/f'npz/{k}.npz');P=np.concatenate([z[q].reshape(-1,5)[:,:3] for q in z.files]);P=P[P[:,2]>-60] if k.startswith('ride_') else P;s=(P.max(0)-P.min(0))/70;return s
def grid(no,title,sub,items,cols,cell=(452,392),note=None):
    """items: (part, what it is for) or (part, what, picture)"""
    rows=-(-len(items)//cols);gap=18;w=cols*(cell[0]+gap)-gap+96;h=136+34+rows*(cell[1]+gap)+56+(64 if note else 0);im,d=page(title,sub,w,h)
    for i,it in enumerate(items):
        k,t=it[:2];x=48+i%cols*(cell[0]+gap);y=170+i//cols*(cell[1]+gap);d.rounded_rectangle((x,y,x+cell[0],y+cell[1]),14,fill=CARD,outline=(214,200,172),width=2)
        L=wrap(d,t,TEXT(22),cell[0]-36);top=y+cell[1]-len(L)*28-52;paste(im,it[2] if len(it)>2 else G/f'png/{k}.png',(x,y,x+cell[0],top))
        d.text((x+18,top),NAME.get(k,k),font=BOLD(27),fill=INK);[d.text((x+18,top+38+28*j),l,font=TEXT(22),fill=SOFT) for j,l in enumerate(L)]
    if note:d.text((48,h-88),note,font=TEXT(25),fill=INK)
    im.save(OUT/f'{no}.jpg',quality=91);print(no,im.size)
FILM=R/'build/film';GAME=G/'game'
def steps(no,title,items,cols=3,note=None):
    """items: (what to do, picture from the game or names of parts to draw)"""
    cw,ih,ch=596,335,490;gap=18;rows=-(-len(items)//cols);w=cols*(cw+gap)-gap+96;h=136+34+rows*(ch+gap)+56+(64 if note else 0);im,d=page(title,'How to',w,h)
    for i,(t,p) in enumerate(items):
        x=48+i%cols*(cw+gap);y=170+i//cols*(ch+gap);d.rounded_rectangle((x,y,x+cw,y+ch),14,fill=CARD,outline=(214,200,172),width=2)
        if isinstance(p,(list,tuple)):
            k=len(p);[paste(im,G/f'png/{q}.png',(x+j*cw//k,y,x+(j+1)*cw//k,y+ih),14) for j,q in enumerate(p)]
        else:
            q=Image.open(p).convert('RGB');W,H=q.size;q=q.crop((round(W*.2),round(H*.2),round(W*.8),round(H*.8))) if Path(p).parent==GAME and 'menu' not in Path(p).stem and 'cart' not in Path(p).stem or 'prompt' in str(p) else q.crop((round(W*.25),round(H*.25),round(W*.75),round(H*.75))) if Path(p).parent==GAME else q;q=ImageOps.fit(q,(cw-4,ih),Image.Resampling.LANCZOS)
            im.paste(q,(x+2,y+2))
        d.ellipse((x+14,y+ih-34,x+78,y+ih+30),fill=RED,outline=GOLD,width=4);d.text((x+46,y+ih-3),str(i+1),font=HEAD(36),fill=(255,246,226),anchor='mm')
        for j,l in enumerate(wrap(d,t,TEXT(25),cw-118)):d.text((x+94,y+ih+12+32*j),l,font=TEXT(25),fill=INK)
    if note:d.text((48,h-88),note,font=TEXT(25),fill=INK)
    im.save(OUT/f'{no}.jpg',quality=91);print(no,im.size)
def film(c,k=.5):F=sorted((G.parent/'film11'/c).glob('*.png')) or sorted((FILM/c).glob('*.png'));return F[int(k*(len(F)-1))]
def guides():
    steps('20-guide-build-a-coaster','Build a Roller Coaster',[('Place a Station. Platform, rail and brakes come as one piece.',['station']),('Snap track onto its front end. Start with a chain lift or a launch rail so the cart gains speed.',['liftstart','boost']),('Add turns, drops and a loop. Put supports under the rails.',['left','loop','post1']),
        ('Leave workshop mode, look at any rail and press E to connect the track to the station.',film('connect-prompt')),('The game lays the missing track and brings a cart. If nothing fits, it tells you so.',film('connect-build',.95)),('Step up to the cart and press E to board.',GAME/'cart.png')],note='In a hurry? Small, Medium and Large Coasters hold ten finished rides that you place in one go.')
    steps('21-guide-raised-station','Raise the Station',[('Hold the Station where you want it and snap Platform Legs under the corners.',film('high-build',.3)),('Snap a Stair Tower Base to the platform side and add a Stair Tower Floor for each storey.',film('high-build',.72)),('Join them with a Stair Landing. Close open edges with Platform Railing.',film('high-station',.8))],note='One stair floor is 3.3 m, the same as a Platform Leg 3.3 m. Scaffolding from Contraptions Workshop snaps to the landing.')
    steps('22-guide-switches','Lights and Stops on the Track',[('Snap a yellow switch to a rail where the lights should come on.',['switch_on']),('Snap a red switch where they should go off. Alone it turns off every yellow one on the track; wired, only those on its wires.',['switch_off']),('Wire a generator to the yellow switch, and the switch to your lamps.',film('switch-wide',.3)),
        ('Or use one white switch: press E on it and type how many seconds the lights stay on.',['switch_blink']),('Hang a photo camera on a rail to hold the cart there. Press E on it and type the seconds.',['rail_stop']),('Ride past and watch. Rail switches work on the monorail too.',film('switch-on',.25))])
    steps('23-guide-rides','Ride the Rides',[('Place a ride. Lights, music box and ticket machine come with it.'.replace(', music box',''),film('carousel-out',.5)),('Walk up to the ticket machine and press E.',GAME/'ride_ship_machine.png'),('Choose Ride, or watch the others. Seats are drawn by lot.',GAME/'ride_ship_menu.png'),
        ('Companions and settlers close by get on as well.',film('carousel-out-1',.3)),('For the drop tower, snap as many sections as you like (up to 40) onto the base and finish with the top.',['ride_drop_base','ride_drop_mid','ride_drop_top']),('On the Rolling Car Wheel you pick the kind of car: fixed to the rim, or rolling inside it.',film('wheel-out',.5) if (FILM/'wheel-out').exists() else ['ride_coaster_wheel'])])
    steps('24-guide-monorail','Run a Monorail',[('Build a Monorail Station, then track, turns and climbs, and another station.',film('mono-out',.5)),('Snap pillars under the track. Extensions make them as long as you need.',['mono_post_512','mono_shaft_512','mono_foot']),('Use the panel to call a car.',GAME/'panel.png'),
        ('When it has stopped, step up to the car and press E.',film('mono-near')),('Choose left or right, and the next station or the end of the line.',GAME/'car_menu.png'),('Companions and Dogmeat sit with you. Press your view key (V) to look out of the front window.',film('mono-front'))],note='Put three or more stations on one line and get off anywhere. Coaster stairs and supports fit the monorail station too.')
def main():
    D=B.F.load();m=lambda v:f'{v/70:.0f}'
    grid('30-parts-station-and-stairs','Station and Stairs','Parts guide',[('station','Platform, rail and brakes in one piece. Every coaster starts here.'),('platform','Makes the platform wider or longer.'),('cart_mine',"The other cart. Choose it in the station's menu."),('brake','Slows the cart down.'),('hold','Stops the cart for as many seconds as you type in, then lets it go.'),
        ('deck_stairs','Steps for a low platform.'),('stairs_ground','First floor of a stair tower, on the ground.'),('stairs_u','Stack one per storey up to a raised platform.'),('stair_landing','Joins the tower to the platform. Scaffolding from Contraptions snaps here too.'),('deck_rail','Closes an open platform edge.')],5)
    grid('31-parts-track-and-hills','Track and Hills','Parts guide',[('straight','7.3 m of level track.'),('half','Half the length.'),('left','45° banked turn.'),('right','45° banked turn.'),('wideleft','45° turn with twice the radius.'),
        ('wideright','45° turn with twice the radius.'),('climbstart','Level to 30° up.'),('climb','30° up. The cart needs enough speed.'),('climbend','30° up to level.'),('dropstart','Level to 30° down.'),('drop','30° down.'),('dropend','30° down to level.'),
        ('up128','A bump up by 128 units (1.8 m).'),('down128','A dip by 128 units.'),('up64','A bump up by 64 units (0.9 m).')],5,note='Gentle Rise and Gentle Dip also come in 64 and 32 units, and Track Spacers in 128 and 64, for closing small gaps by hand.')
    grid('32-parts-lift-launch-and-drops','Lift, Launch, Drops and Loop','Parts guide',[('liftstart','Level to 30° up, with a chain that pulls the cart.'),('lift','Chain lift, 30° up. Repeat as often as you like.'),('liftend','Top of the lift, back to level.'),('boost','Level launch rail. Striped boards mark every launch piece.'),('launchhalf','Half the length.'),
        ('launchup','Launches up a 30° slope.'),('launchdown','Launches down a 30° slope.'),('launchdive','Level to straight down, with a push at the brink.'),('launchover','Level to 100°, past vertical, with a push.'),('launchfall','Straight down, still accelerating.'),
        ('divestart','Level to straight down.'),('dive','Straight down.'),('diveend','Straight down back to level.'),('overstart','Level to 100°, past vertical.'),('overend','100° back to level.'),('loop','A full vertical loop.')],6,(420,372))
    grid('33-parts-switches','Switches and Camera','Parts guide',[('switch_on','Turns its wires on when the cart passes.'),('switch_off','Turns the same wires off again.'),('switch_blink','Turns on, then off after the seconds you type in.'),('rail_stop','The cart waits here for the seconds you type in, then drives on.')],4,(452,420),note='All four hang on the side of any coaster rail. Rail switches also fit the monorail. Wire them from a generator to your lamps.')
    grid('34-parts-supports','Supports','Parts guide',[('post0','Snaps under any rail.'),('post1','For taller track.'),('post2','For the highest hills.'),('post_ext_128','Adds 1.8 m.'),('post_ext_256','Adds 3.7 m.'),('post_ext_512','Adds 7.3 m.'),
        ('post_ext_wide_256','For the thick 34 m support.'),('post_ext_wide_512','For the thick 34 m support.'),('platform_post_128','Leg under a platform corner.'),('platform_post_230','Same height as one stair floor.'),('platform_post_256','Leg, 3.7 m.'),('platform_post_512','Leg, 7.3 m.')],6,(420,400))
    grid('35-parts-rides','Rides','Parts guide',[('ride_ship','16 seats, full 360° swings. Built from the hull of the USS Constitution.'),('ride_carousel','Giddyup Buttercup horses, neon and working lights.'),('ride_teacups',"Kiddie Kingdom's teacups. Floor, plates and cups all turn. Two seats in each cup."),('ride_ferris','A small wheel for small settlements.'),('ride_coaster_wheel','Sit in a fixed car, or in one that rolls along tracks inside the wheel.'),
        ('ride_big_ferris',"The wheel from Nuka-World, with seats and neon.",G/'big.png'),('ride_drop_base','Bottom of the drop tower.'),('ride_drop_mid','Stack up to 40. The ride adapts.'),('ride_drop_top','Put this on last. The seat circles the top, then falls.')],5,note='Walk up to the ticket machine and press E. You can ride, or send others on and watch.')
    grid('36-parts-monorail','Monorail','Parts guide',[('mono_station','Platform with a call panel. Build two or more on one line.'),('mono_straight','3.7 m of track.'),('mono_half','Half the length.'),('mono_long','Twice the length.'),('mono_left','Tight turn.'),('mono_right','Tight turn.'),('mono_up','Gains 0.9 m.'),
        ('mono_down','Loses 0.9 m.'),('mono_post_256','Snaps under track.'),('mono_post_512','Snaps under track.'),('mono_post_1024','Snaps under track.'),('mono_shaft_512','Lengthens a pillar.'),('mono_shaft_1024','Lengthens a pillar.'),('mono_foot','Concrete foot for the bottom.'),('mono_car','Comes when you call it. Seats you, three companions and Dogmeat.')],5)
    fact=lambda k:f"{m(D[k]['box'][0])} × {m(D[k]['box'][1])} m, {m(D[k]['high'])} m high\nRide time {D[k]['sec']:.0f} s\nInspired by {B.F.B[k][2].split(',')[0]}"
    print({k:(D[k]['box'],D[k]['high']) for k in D});grid('37-ready-made-coasters','Ready-made Coasters','Place one piece, get the whole ride',[(k,fact(k),G/f'png/set_{k}.png') for k in B.F.B],5,(452,440),note='Each is placed in one go, with station, stair tower, supports and cart. You can change it afterwards like any other track.')
NAME.update(mono_car='Monorail Car',cart_mine='Mine Cart')
if __name__=='__main__':(guides() if 'guides' in sys.argv else main())
