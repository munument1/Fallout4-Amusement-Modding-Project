"""Fills UPLOAD-YouTube with both videos, their texts, thumbnails and the instructions.  python -X utf8 film/upload.py"""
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
s=(R/'gpt/B-지시서.md').read_text('utf8')
s=s.replace('새 영상 한 편을 **Lius2 Tul** 채널에 **일부 공개(Unlisted)**로 올린다.','새 영상 **두 편**을 **Lius2 Tul** 채널에 **일부 공개(Unlisted)**로 올린다. 소개 영상을 먼저, 쇼케이스를 다음에 올린다.')
i=s.index('1. 프로젝트의 `UPLOAD-YouTube`');j=s.index('3. [YouTube Studio]')
s=s[:i]+f"""1. `{U}` 폴더의 파일만 쓴다. 크기와 SHA-256이 다르면 올리지 말고 사용자에게 알린다.

| 영상 | 파일 | 글과 썸네일 | 바이트 | SHA-256 |
|---|---|---|---|---|
| 소개 영상 | `{a[0]}` | 같은 폴더의 Title.txt, Description.txt, Thumbnail.jpg | {a[1]} | `{a[2]}` |
| 쇼케이스 | `Showcase\\{b[0]}` | `Showcase` 폴더의 Title.txt, Description.txt, Thumbnail.jpg | {b[1]} | `{b[2]}` |

2. 두 설명 모두 영어가 먼저 나오고 그 뒤에 한국어가 있다. 음악 출처(OpenRCT2, Allister Brimble, CC BY-SA 4.0)와 0:00부터 시작하는 챕터가 들어 있는지 확인한다.
"""+s[j:]
s=s.replace('## 새 영상 설정\n','## 새 영상 설정 (두 편 모두 같게)\n').replace('최종 영상 한 편을 선택한다','위 표의 영상을 한 편씩 선택한다').replace('**새 영상 링크, 채널 이름','**새 영상 두 편의 링크, 채널 이름')
s+='\n넥서스 페이지의 영상 칸에는 소개 영상을 먼저, 쇼케이스를 그다음에 넣는다.\n'
(U/'지시서.md').write_text(s,'utf8',newline='\n');print(a,b)
