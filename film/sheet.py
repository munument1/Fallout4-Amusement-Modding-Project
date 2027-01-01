"""python film/sheet.py <out.jpg> <pictures per cut> <cut> [...]   a contact sheet of the filmed cuts"""
import sys,json;from pathlib import Path;from PIL import Image,ImageDraw
D=Path(__file__).resolve().parents[1]/'build/film';n=int(sys.argv[2]);L=[]
for c in sys.argv[3:]:
    t=json.loads((D/c/'times.json').read_text())['t'];L+=[(c,t[k],D/c/f'{k:05d}.png') for k in(int(i*(len(t)-1)/max(1,n-1)) for i in range(n))]
o=Image.new('RGB',(1920,270*-(-len(L)//4)))
for i,(c,t,f) in enumerate(L):q=Image.open(f).convert('RGB').resize((480,270));ImageDraw.Draw(q).text((6,6),f'{c} {t:.1f}',fill=(255,0,0));o.paste(q,(i%4*480,i//4*270))
o.save(sys.argv[1],quality=90)
