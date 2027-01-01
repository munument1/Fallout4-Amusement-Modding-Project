"""python film/vault_sheet.py <shots folder> <out.jpg> names...   small pictures side by side, to look through"""
import sys
from pathlib import Path
from PIL import Image,ImageDraw
d=Path(sys.argv[1]);F=[f for f in sorted(d.glob('*.png')) if len(sys.argv)<4 or any(f.stem.startswith(n) for n in sys.argv[3:])];o=Image.new('RGB',(1920,360*((len(F)+2)//3)))
for i,f in enumerate(F):b=Image.open(f).convert('RGB').resize((640,360));ImageDraw.Draw(b).text((8,8),f.stem,fill=(255,60,60));o.paste(b,(i%3*640,i//3*360))
o.save(sys.argv[2],quality=90)
