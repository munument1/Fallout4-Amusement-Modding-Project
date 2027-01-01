"""Two 16:9 covers made exclusively from captured frames and type."""
from pathlib import Path
import json
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

ROOT = Path(__file__).resolve().parents[1]
SRC, OUT = ROOT/'build/film', ROOT/'build/film-out'


def cover(name, source, crop, right=False, k=1, top='FALLOUT 4'):
    with Image.open(source) as raw:
        im = raw.convert('RGB').crop(crop).resize((round(1280*k),round(720*k)),Image.Resampling.LANCZOS)
    im = ImageEnhance.Color(im).enhance(1.2)
    im = ImageEnhance.Contrast(im).enhance(1.08)
    shade = Image.new('L',(1280,1))
    shade.putdata([round(200*max(0,1-x/790)**1.15) for x in range(1280)])
    if right:
        shade = shade.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    im.paste((12,22,31),(0,0,*im.size),shade.resize(im.size))
    d = ImageDraw.Draw(im)
    x = (1228 if right else 52)*k
    anchor = 'rt' if right else 'lt'
    for line,pts,y,color in [(top,38,372,'#fff5df'),
                             ('WASTELAND',83,434,'#fff5df'),
                             ('COASTERS',98,536,'#ffbe52')]:
        face = 'arialbd.ttf' if pts==38 else 'georgiab.ttf'
        f = ImageFont.truetype('C:/Windows/Fonts/'+face,round(pts*k))
        d.text((x,(y+6)*k),line,font=f,anchor=anchor,fill='#111923',stroke_width=round(5*k))
        d.text((x,y*k),line,font=f,anchor=anchor,fill=color,stroke_width=round(3*k),stroke_fill='#111923')
    dest = OUT/f'Thumbnail-{name}.jpg'
    for quality in (94,88,80,70):
        im.save(dest,quality=quality,optimize=True,subsampling=0)
        if dest.stat().st_size<2000000:
            print(dest,source, dest.stat().st_size)
            return
    raise ValueError('JPEG too large')


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    dragon = SRC/'chase-dragon'
    cover('A',dragon/'00545.png',(170,225,1290,855))
    cover('showcase',SRC/'wheel-out/00200.png',(440,150,1920,982),True,top='RIDE SHOWCASE  |  FALLOUT 4')
    cover('nexus',dragon/'00545.png',(170,225,1290,855),k=1.5)
    launch = SRC/'chase-launch'
    meta = launch/'times.json'
    if meta.exists():
        t = json.loads(meta.read_text('utf8'))['t']
        # The tracking camera aims at the cart. Pick a moving, unobstructed view.
        candidates = []
        for i in range(len(t)//8,len(t)*3//4,max(1,len(t)//40)):
            path = launch/f'{i:05}.png'
            if path.exists():
                with Image.open(path) as im:
                    pixels = im.crop((770,320,1120,700)).resize((70,76)).convert('RGB')
                    score = sum(r>145 and r>g*1.65 and r>b*1.5 for r,g,b in pixels.getdata())
                    candidates.append((score,path))
        if candidates:
            cover('B',max(candidates)[1],(535,144,1799,855),True)
            return
    print('Missing chase-launch, using another Dragon view')
    cover('B',dragon/'00500.png',(640,155,1760,785),True)


if __name__ == '__main__':
    main()
