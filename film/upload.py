"""Fills UPLOAD-YouTube with both videos, their texts and thumbnails; nexus/pack.py writes the instructions.  python -X utf8 film/upload.py"""
import hashlib,re,shutil
from pathlib import Path
from PIL import Image
R=Path(__file__).resolve().parents[1];U=R/'UPLOAD-YouTube';O=R/'build/film-out'
def put(d,video,chapters,title,text,thumb):
    d.mkdir(parents=True,exist_ok=True);shutil.copy2(video,d/video.name);shutil.copy2(title,d/'Title.txt');shutil.copy2(thumb,d/'Thumbnail.jpg')
    t=text.read_text('utf8');assert t.count('{{CHAPTERS}}')==1;t=t.replace('{{CHAPTERS}}','Chapters\n'+chapters.read_text('utf8').strip());(d/'Description.txt').write_text(t,'utf8',newline='\n');assert len(t)<5000,len(t)
    b=(d/video.name).read_bytes();return video.name,len(b),hashlib.sha256(b).hexdigest()
a=put(U,O/'WastelandCoasters.mp4',O/'chapters.txt',R/'gpt/B-Title.txt',R/'gpt/B-Description.txt',O/'Thumbnail-A.jpg')
b=put(U/'Showcase',O/'cuts3/WastelandCoasters-Showcase.mp4',O/'cuts3/chapters.txt',R/'gpt/B-Showcase-Title.txt',R/'gpt/B-Showcase-Description.txt',O/'Thumbnail-showcase.jpg')
print(a,b)
