"""Titles, descriptions and thumbnails of the all-rides film and the Vault 88 film, in UPLOAD-YouTube/AllRides and /Vault88.
The films stay in build/film-out.  python -X utf8 film/upload_extra.py   (FFMPEG in the environment)"""
import io, os, re, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
R = Path(__file__).resolve().parents[1]; U = R/'UPLOAD-YouTube'; C = R/'build/film'
FILM = {'AllRides': (R/'build/film-out/cuts4/WastelandCoasters-AllRides.mp4', 166), 'Vault88': (R/'build/film-out/vault/WastelandCoasters-Vault88.mp4', 187)}
TITLE = {'AllRides': 'Wasteland Coasters: Every Ride Running | Fallout 4 Settlement Mod', 'Vault88': 'Wasteland Coasters: Vault 88 Monorail Tour | Fallout 4 Settlement Mod'}
TEXT = {'AllRides': """All sixteen rides in Wasteland Coasters while they run: ten ready-made roller coasters, a carousel, a drop tower, two Ferris wheels, a 360° swing ship and a monorail.

Eight of the coasters, from Switchback 1884 to Commonwealth Twister, were rendered outside the game with the mod's own parts and its speed rules, so they have no passengers. Everything else was recorded in the game.

Wasteland Coasters is a settlement mod for Fallout 4. It requires the Nuka-World DLC. The camera that tilts with the track and the passengers need F4SE and Address Library.

Music: “Main Theme” from OpenRCT2 by Allister Brimble, licensed under CC BY-SA 4.0.
https://openrct2.io/
https://www.youtube.com/watch?v=PDB38MNFvnQ
https://creativecommons.org/licenses/by-sa/4.0/
The music is used whole. Our edit of this video is shared under the same licence.

This mod is unaffiliated with any real amusement park.

Chapters
0:00 Switchback 1884
0:16 Figure Eight 1902
0:27 Carousel and Little Wizard
0:44 Mad Molerat
0:55 Drop Tower and Double Dip
1:15 Twin Wolves
1:26 Ferris wheels
1:40 Long Haul
1:51 Commonwealth Twister
2:02 360° Swing Ship
2:14 Monorail and Radstorm Launch
2:29 Frost Dragon

한국어 설명
황무지 롤러코스터의 놀이기구 16종이 움직이는 모습을 모았습니다. 완성형 롤러코스터 10종, 회전목마, 자유낙하 탑, 대관람차 2종, 360도 바이킹, 모노레일이 나옵니다.

Switchback 1884부터 Commonwealth Twister까지 롤러코스터 8종은 모드의 실제 부품과 속도 규칙을 써서 게임 밖에서 렌더링했으며, 그래서 승객이 없습니다. 나머지는 게임 안에서 녹화했습니다.

폴아웃 4 본편과 누카월드 DLC가 필요합니다. 레일을 따라 기우는 시점과 동료 탑승에는 F4SE와 Address Library가 필요합니다.

음악: OpenRCT2의 〈Main Theme〉(Allister Brimble), CC BY-SA 4.0.
이 모드는 실제 놀이공원과 제휴 관계가 없습니다.

#Fallout4 #Fallout4Mods #SettlementBuilding
""", 'Vault88': """A slow front-window tour of Vault 88 on the monorail from Wasteland Coasters, through the caverns and in and out of vault rooms through openings in their walls.

This tour was rendered outside the game with the mod's own track and the Vault 88 caverns. The car's sound was recorded in the game. The line and the vault rooms were laid out for this video and are not included in the mod; the monorail parts are.

Wasteland Coasters is a settlement mod for Fallout 4. It requires the Nuka-World DLC. Vault 88 belongs to the Vault-Tec Workshop DLC, which the mod itself does not need.

This mod is unaffiliated with any real amusement park.

한국어 설명
황무지 롤러코스터의 모노레일을 타고 볼트 88을 느긋하게 한 바퀴 도는 영상입니다. 앞 창가 시점으로 동굴을 지나며, 벽의 구멍을 통해 볼트 방 안으로 들어갔다가 나옵니다.

모드의 실제 레일과 볼트 88 동굴을 써서 게임 밖에서 렌더링했고, 객차 소리는 게임 안에서 녹음했습니다. 이 노선과 볼트 방은 영상을 위해 배치한 것이라 모드에 들어 있지 않습니다. 모노레일 부품은 모드에 들어 있습니다.

폴아웃 4 본편과 누카월드 DLC가 필요합니다. 볼트 88은 볼트텍 워크숍 DLC의 장소이며, 모드 자체에는 이 DLC가 없어도 됩니다.
이 모드는 실제 놀이공원과 제휴 관계가 없습니다.

#Fallout4 #Fallout4Mods #Vault88
"""}
font = lambda n, s: ImageFont.truetype('C:/Windows/Fonts/'+n, s)


def grade(im, c=1.12, k=1.08): return ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(c)).enhance(k)


def words(im, lines):
    """-> the picture with centred lettering on a soft dark ground; lines: text, font, colour, top"""
    at = lambda t, f: (im.width-f.getlength(t))/2; s = Image.new('L', im.size); d = ImageDraw.Draw(s)
    for t, f, c, y in lines: d.text((at(t, f), y), t, font=f, fill=255, stroke_width=14)
    s = s.filter(ImageFilter.GaussianBlur(16)).point(lambda v: min(215, int(v*1.6))); im.paste((12, 9, 8), (0, 0), s); d = ImageDraw.Draw(im)
    for t, f, c, y in lines: d.text((at(t, f), y), t, font=f, fill=c, stroke_width=3, stroke_fill=(18, 14, 12))
    return im


def still(clip, part, zoom=1., cx=.5, cy=.5):
    F = sorted((C/clip).glob('*.png')); im = Image.open(F[int(part*(len(F)-1))]).convert('RGB'); w, h = im.width/zoom, im.height/zoom; x, y = (im.width-w)*cx, (im.height-h)*cy
    return grade(im.crop((int(x), int(y), int(x+w), int(y+h))).resize((637, 357), Image.LANCZOS))


def main():
    WHITE, AMBER = (255, 248, 234), (246, 178, 96); big = font('georgiab.ttf', 92)
    a = Image.new('RGB', (1280, 720), (12, 9, 8))
    for i, im in enumerate((still('chase-dragon', .7, 1.5, .5, .4), still('big-out', .5, 1.25, .5, .3), still('ship-out-1', .2, 1.2, .5, .75), still('carousel-out-1', .77, 1.15))): a.paste(im, (i % 2*643, i//2*363))
    words(a, [('16 RIDES, ALL RUNNING', big, WHITE, 262), ('WASTELAND COASTERS  |  FALLOUT 4', font('arialbd.ttf', 44), AMBER, 378)])
    p = subprocess.run([os.environ['FFMPEG'], '-v', 'error', '-ss', '172', '-i', str(FILM['Vault88'][0]), '-frames:v', '1', '-f', 'image2pipe', '-c:v', 'png', '-'], capture_output=True, check=True).stdout
    v = grade(Image.open(io.BytesIO(p)).convert('RGB').resize((1280, 720), Image.LANCZOS), 1.25, 1.18); words(v, [('VAULT 88', font('georgiab.ttf', 128), AMBER, 24), ('MONORAIL TOUR  |  FALLOUT 4', font('arialbd.ttf', 46), WHITE, 180)])
    for k, im in (('AllRides', a), ('Vault88', v)):
        d = U/k; d.mkdir(exist_ok=True); im.save(d/'Thumbnail.jpg', quality=92); (d/'Title.txt').write_text(TITLE[k], 'utf8'); (d/'Description.txt').write_text(TEXT[k], 'utf8', newline='\n')
        assert len(TITLE[k]) <= 100 and len(TEXT[k]) < 5000 and not re.search('[<>]', TEXT[k]) and (d/'Thumbnail.jpg').stat().st_size < 2e6
        t = [int(m)*60+int(s) for m, s in re.findall(r'^(\d+):(\d\d) ', TEXT[k], re.M)]; gap = [y-x for x, y in zip(t, t[1:]+[FILM[k][1]])]
        assert not t or t[0] == 0 and min(gap) >= 10; print(k, len(TITLE[k]), len(TEXT[k]), 'chapters', len(t), 'shortest', min(gap, default=None))


if __name__ == '__main__': main()
