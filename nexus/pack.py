"""Photos for the Nexus page.  nexus/instructions.py writes the instructions for uploading.  python -X utf8 nexus/pack.py"""
import sys,hashlib
from pathlib import Path
from PIL import Image
R=Path(__file__).resolve().parents[1];I=R/'nexus/images';V='1.1.0'
# name: (title, recorded shot, picture counted as part of the shot)
PHOTO={'02-photo-frost-dragon':('Frost Dragon, waiting at the brink','chase-dragon',.7),'03-photo-vertical-drop':('Looking straight down the drop','ride-dragon',.7),'04-photo-loop':('Upside down in the loop','ride-launch',.9),'05-photo-radstorm-launch':('Radstorm Launch','chase-launch',.3),
 '06-photo-double-dip':('Double Dip, placed in one go','set-rabbit',.7),'07-photo-swing-ship':('The swing ship','ship-out',.5),'08-photo-carousel':('Settlers on the carousel','carousel-out-1',.77),'17-photo-teacups':('Spinning Teacups at dusk','teacups-out',.5),'18-photo-teacups-close':('The teacups up close','teacups-close',.5),'19-photo-mine-cart':('The mine cart at the station','mine-cart',.5),'09-photo-nuka-wheel':('Nuka-World Ferris Wheel','big-dusk',.5),'10b-photo-ferris-wheel':('Ferris Wheel at dusk','ferris-dusk',.5),'10-photo-rolling-wheel':('Rolling Car Wheel','wheel-out',.9),
 '11-photo-rolling-car':('View from a rolling car','wheel-in',.35),'12-photo-drop-tower':('Drop tower with its ticket machine','drop-out',.25),'13-photo-monorail':('Monorail arriving at its station','mono-out',.75),'13b-photo-monorail-front':('Monorail, view from the front window','mono-front',.5),'14-photo-monorail-inside':('Companions and Dogmeat on board','mono-in',.25),'15-photo-raised-station':('Raised station with stair tower','high-station',.9),'16-photo-switches':('The passing cart turns on the lights','switch-wide',.3)}
GUIDE={'20-guide-build-a-coaster':'How to build a roller coaster','21-guide-raised-station':'How to raise the station','22-guide-switches':'How to use switches and stops','23-guide-rides':'How to ride the rides','24-guide-monorail':'How to run a monorail','30-parts-station-and-stairs':'Parts: station and stairs','31-parts-track-and-hills':'Parts: track and hills',
 '32-parts-lift-launch-and-drops':'Parts: lift, launch, drops and loop','33-parts-switches':'Parts: switches and camera','34-parts-supports':'Parts: supports','35-parts-rides':'Parts: rides','36-parts-monorail':'Parts: monorail','37-ready-made-coasters':'Ready-made coasters'}
SHIP=.3
# Taken in FO4 Lightbox from the packed mod, not in the running game: the title says so
rendered=lambda c:(R/'build/film11'/c).is_dir()
title=lambda v:v[0]+(' (preview render)' if rendered(v[1]) else ' (in-game)')
SUMMARY="Build roller coasters piece by piece and ride them with a camera that tilts with the track. Connect the track to the station with one key. Includes ten ready-made coasters, a 360-degree swing ship, a carousel, teacups, a drop tower, Ferris wheels, a monorail and switches the cart sets off."
def main():
    Image.open(R/'build/film-out/Thumbnail-nexus.jpg').save(I/'01-title.jpg',quality=92)
    for k,(t,c,u) in PHOTO.items():F=sorted(((R/'build/film11'/c) if (R/'build/film11'/c).is_dir() else R/'build/film'/c).glob('*.png'));Image.open(F[int((SHIP if u is None else u)*(len(F)-1))]).convert('RGB').save(I/(k+'.jpg'),quality=92)
    all=[('01-title','Wasteland Coasters (title image)')]+[(k,title(v)) for k,v in PHOTO.items()]+[(k,v+' (guide)') for k,v in GUIDE.items()]
    extra={p.stem for p in I.glob('*.jpg')}^{k for k,_ in all}
    if extra:raise SystemExit(f'pictures do not match: {extra}')
    Z=[];
    for f in(f'WastelandCoasters-{V}.zip',f'WastelandCoasters-Korean-{V}.zip'):b=(R/'dist'/f).read_bytes();Z.append((f,len(b),hashlib.sha256(b).hexdigest()))
    assert len(SUMMARY)<=350;print(len(all),'pictures',*Z)
if __name__=='__main__':main()
