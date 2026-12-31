"""UPLOAD-YouTube/Thumbnail.jpg from one picture of the chase"""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance
H=Path(__file__).resolve().parents[1];im=Image.open(H/'build/film/chase-dragon/00545.png').convert('RGB');x,y,w=0,60,1560;im=im.crop((x,y,x+w,y+w*9//16)).resize((1280,720),Image.LANCZOS);im=ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.12)).enhance(1.06)
f=lambda n,s:ImageFont.truetype('C:/Windows/Fonts/'+n,s);T=[('WASTELAND',f('georgiab.ttf',88),(48,392)),('COASTERS',f('georgiab.ttf',104),(48,486)),('Fallout 4 settlement mod',f('malgunbd.ttf',38),(52,620))]
s=Image.new('L',im.size);d=ImageDraw.Draw(s)
for t,q,p in T:d.text(p,t,font=q,fill=255,stroke_width=12)
s=s.filter(ImageFilter.GaussianBlur(18)).point(lambda v:min(190,int(v*1.4)));im.paste(Image.new('RGB',im.size,(14,9,6)),(0,0),s);d=ImageDraw.Draw(im)
for t,q,p in T:d.text(p,t,font=q,fill=(255,248,234) if q.size!=104 else (246,178,96))
im.save(H/'UPLOAD-YouTube/Thumbnail.jpg',quality=93);print(im.size)
