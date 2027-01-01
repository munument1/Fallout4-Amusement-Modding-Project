"""Photos for the Nexus page and the one set of instructions for YouTube, Nexus and GitHub, with sizes and hashes.  python -X utf8 nexus/pack.py"""
import sys,hashlib
from pathlib import Path
from PIL import Image
R=Path(__file__).resolve().parents[1];I=R/'nexus/images';V='1.0.0'
# name: (title, recorded shot, picture counted as part of the shot)
PHOTO={'02-photo-frost-dragon':('Frost Dragon, waiting at the brink','chase-dragon',.7),'03-photo-vertical-drop':('Looking straight down the drop','ride-dragon',.7),'04-photo-loop':('Upside down in the loop','ride-launch',.9),'05-photo-radstorm-launch':('Radstorm Launch','chase-launch',.3),
 '06-photo-double-dip':('Double Dip, placed in one go','set-rabbit',.7),'07-photo-swing-ship':('The swing ship','ship-out',.5),'08-photo-carousel':('Settlers on the carousel','carousel-out-1',.77),'09-photo-nuka-wheel':('Nuka-World Ferris Wheel','big-out',.5),'10-photo-rolling-wheel':('Rolling Car Wheel','wheel-out',.9),
 '11-photo-rolling-car':('View from a rolling car','wheel-in',.35),'12-photo-drop-tower':('Drop tower with its ticket machine','drop-out',.25),'13-photo-monorail':('Monorail arriving at its station','mono-out',.75),'14-photo-monorail-inside':('Companions and Dogmeat on board','mono-in',.25),'15-photo-raised-station':('Raised station with stair tower','high-station',.9),'16-photo-switches':('The passing cart turns on the lights','switch-wide',.3)}
GUIDE={'20-guide-build-a-coaster':'How to build a roller coaster','21-guide-raised-station':'How to raise the station','22-guide-switches':'How to use switches and stops','23-guide-rides':'How to ride the rides','24-guide-monorail':'How to run a monorail','30-parts-station-and-stairs':'Parts: station and stairs','31-parts-track-and-hills':'Parts: track and hills',
 '32-parts-lift-launch-and-drops':'Parts: lift, launch, drops and loop','33-parts-switches':'Parts: switches and camera','34-parts-supports':'Parts: supports','35-parts-rides':'Parts: rides','36-parts-monorail':'Parts: monorail','37-ready-made-coasters':'Ready-made coasters'}
SHIP=.3
SUMMARY="Build roller coasters piece by piece and ride them with a camera that tilts with the track. Connect the track to the station with one key. Includes ten ready-made coasters, a 360-degree swing ship, a carousel, a drop tower, Ferris wheels, a monorail and switches the cart sets off."
def main():
    Image.open(R/'build/film-out/Thumbnail-nexus.jpg').save(I/'01-title.jpg',quality=92)
    for k,(t,c,u) in PHOTO.items():F=sorted((R/'build/film'/c).glob('*.png'));Image.open(F[int((SHIP if u is None else u)*(len(F)-1))]).convert('RGB').save(I/(k+'.jpg'),quality=92)
    all=[('01-title','Wasteland Coasters (title image)')]+[(k,v[0]+' (in-game)') for k,v in PHOTO.items()]+[(k,v+' (guide)') for k,v in GUIDE.items()]
    extra={p.stem for p in I.glob('*.jpg')}^{k for k,_ in all}
    if extra:raise SystemExit(f'pictures do not match: {extra}')
    Z=[];
    for f in(f'WastelandCoasters-{V}.zip',f'WastelandCoasters-Korean-{V}.zip'):b=(R/'dist'/f).read_bytes();Z.append((f,len(b),hashlib.sha256(b).hexdigest()))
    D=(R/'nexus/Description.bbcode').read_text('utf8');W=str(R);U=R/'UPLOAD-YouTube';T=[(f,(U/f).stat().st_size,hashlib.sha256((U/f).read_bytes()).hexdigest()) for f in('WastelandCoasters.mp4','Showcase/WastelandCoasters-Showcase.mp4')]
    assert len(SUMMARY)<=350
    (R/'GPT-지시서.md').write_text(f"""# 작업: Wasteland Coasters 유튜브 영상 2편과 넥서스 비공개 초안 올리기

내 Fallout 4 모드의 영상과 새 페이지를 브라우저에서 올려 줘. **1단계** 유튜브, **2단계** 넥서스 글과 그림, **3단계** 모드 파일까지 이어서 하고 멈춰서 보고해. **4단계 공개는 내가 "공개해"라고 말한 뒤에만 해.** 그 전에는 넥서스 Publish 버튼을 누르지 말고 GitHub 저장소도 비공개로 둬.

작업 폴더: `{W}`

## 지킬 것
1. 내가 로그인해 둔 브라우저를 써. 로그인 화면, 비밀번호, 인증 코드, CAPTCHA가 나오면 멈추고 나에게 넘겨. 채팅으로 받지 마.
2. 이미 올라간 것이 있는지 먼저 봐. 유튜브에 같은 영상이 있거나 내 넥서스 모드 목록에 "Wasteland Coasters"가 있으면 새로 만들지 말고 물어봐.
3. 내 다른 영상과 다른 모드 페이지, 채널 설정은 바꾸지 마. 보는 것만 괜찮아.
4. 약관 동의, 권한, 기부 설정처럼 내가 정해야 하는 칸은 임의로 고르지 말고 물어봐.
5. 화면이 이 지시서와 다르거나 확실하지 않으면 추측하지 말고 물어봐. 여기와 설명글에 없는 내용은 지어내지 마.
6. 파일을 올리기 전에 크기와 SHA-256을 대조하고, 다르면 올리지 말고 알려.

## 예전 지시서로 이미 올린 것이 있으면
자유낙하 탑을 40단까지 쌓을 수 있게 고쳐서 모드 파일과 설명이 바뀌었다. 모드를 직접 고치지 말고 아래 네 가지만 새것으로 바꿔. 유튜브 영상은 그대로라 다시 올리지 않는다.
1. 모드 파일 2개: 3단계 표의 크기와 SHA-256이 새 파일이다. 비공개 초안에 있는 예전 1.0.0 파일 2개를 지우고 새 파일을 올려. 페이지가 이미 공개돼 있으면 지우지 말고 물어봐.
2. 설명글: `nexus\\Description.bbcode` 전체를 다시 붙여 넣어.
3. 이미지 `23-guide-rides.jpg`
4. 이미지 `35-parts-rides.jpg` (둘 다 원래 순서 그대로)

아직 아무것도 올리지 않았으면 이 부분은 건너뛰고 1단계부터 해.

# 1단계: 유튜브 영상 2편 (일부 공개)

채널은 **{(R/'gpt/channel.txt').read_text('utf8').strip()}**. [YouTube Studio](https://studio.youtube.com/)에서 채널 이름을 확인하고, 다르면 멈추고 알려.

| 순서 | 영상 | 파일 | 바이트 | SHA-256 |
|---|---|---|---|---|
| 1 | 소개 영상 | `UPLOAD-YouTube\\WastelandCoasters.mp4` | {T[0][1]} | `{T[0][2]}` |
| 2 | 쇼케이스 | `UPLOAD-YouTube\\Showcase\\WastelandCoasters-Showcase.mp4` | {T[1][1]} | `{T[1][2]}` |

두 편 모두 이렇게 해.
- 제목과 설명은 영상과 같은 폴더의 `Title.txt`, `Description.txt`를 그대로 붙여 넣고, 썸네일은 같은 폴더의 `Thumbnail.jpg`. 줄바꿈, 음악 출처, 0:00부터 시작하는 챕터가 들어갔는지 확인해.
- 시청자층 **아니요, 아동용이 아닙니다**, 카테고리 **게임**, 게임 **Fallout 4**, 동영상 언어 **영어**.
- 저작권 검사가 끝날 때까지 기다려. 배경 음악은 출처를 적으면 쓸 수 있는 곡이다. 문제가 나오면 임의로 답하지 말고 알려.
- 공개 상태는 **일부 공개(Unlisted)**. 저장한 뒤 링크를 열어 재생, 썸네일, 챕터를 확인해.

예전 영상 `WastelandCoasters-preview`가 채널에 있으면 링크와 공개 상태만 알려 줘. 삭제나 비공개 전환은 내가 허락한 뒤에만 해.

# 2단계: 넥서스 글과 그림 (비공개 초안)

[Fallout 4 넥서스](https://www.nexusmods.com/fallout4)에 새 모드 페이지를 만들어.

| 칸 | 값 |
|---|---|
| Mod name | Wasteland Coasters |
| Version | {V} |
| Category | Player Settlement |
| Language | English |
| AI 표시 | 켠다 |
| DLC requirement | Nuka-World |
| Requirements (Nexus) | F4SE(42147), Address Library for F4SE Plugins(47327). 메모는 둘 다 `Only for the tilting camera and passengers` |
| Permissions | 내 토루 페이지(113148)에 지금 설정된 값을 읽어서 보여 주고, 같게 할지 물어봐 |

요구 모드를 고를 때 페이지 이름이 맞는지 확인해. 번호와 이름이 다르면 넣지 말고 알려.

**Summary** ({len(SUMMARY)}자, 그대로)

```
{SUMMARY}
```

**Description**: `{W}\\nexus\\Description.bbcode` 전체({len(D.encode())}바이트, {len(D)}자, UTF-8). BBCode 편집 모드에서 붙여 넣고 미리보기로 목록, 링크, 줄바꿈, 한글을 확인해. 안에 있는 GitHub 링크는 저장소가 아직 비공개라 다른 사람에게는 안 열린다. 지금은 그대로 두면 돼.

**이미지**: `{W}\\nexus\\images`에서 이 순서로 {len(all)}장. 첫 장이 대표 이미지. 제목 끝의 괄호를 빼지 말고, 안내 그림(guide)을 게임 화면이라고 적지 마.

| 순서 | 파일 | 제목 |
|---|---|---|
"""+'\n'.join(f'| {i+1} | {k}.jpg | {t} |' for i,(k,t) in enumerate(all))+f"""

**영상**: 1단계에서 올린 주소를 소개 영상, 쇼케이스 순서로 영상 칸에 넣어.

# 3단계: 모드 파일
2단계에서 만든 페이지에 올린다. 폴더 `{W}\\dist`.

| 파일 | 바이트 | SHA-256 |
|---|---|---|
"""+'\n'.join(f'| {f} | {n} | `{h}` |' for f,n,h in Z)+f"""

| 파일 | File name | Version | Category | 기본(주) 파일 | Description |
|---|---|---|---|---|---|
| {Z[0][0]} | Wasteland Coasters | {V} | Main | 예 | Main file, English. Requires the Nuka-World DLC. F4SE and Address Library are needed for the tilting camera and passengers. |
| {Z[1][0]} | Wasteland Coasters Korean | {V} | Optional | 아니요 | Korean ESP only. Install the main file first, then overwrite. Needs a Korean font mod. |

본 파일에는 시점을 기울이는 F4SE 플러그인(DLL)이 들어 있고, 그 소스도 같은 압축 안에 있다. 검사에서 DLL 때문에 걸리거나 격리되면 결과를 그대로 알려 줘. 파일을 고치거나 다시 묶지 마.

## 여기서 멈추고 보고
- 유튜브: 영상 두 편의 링크, 채널 이름, 공개 상태, 챕터 확인 결과, 예전 영상이 있는지
- 넥서스: 페이지 주소와 비공개 여부, 목록과 링크가 깨지지 않았는지, AI 표시, DLC와 요구 모드, 이미지 {len(all)}장의 순서와 대표 이미지
- 파일: 2개의 이름과 종류, 기본 파일이 영어 본편인지, 바이러스 검사 결과
- 비워 둔 칸, 이 지시서와 다르게 한 것

# 4단계: 공개 (내가 "공개해"라고 말한 뒤에만)
순서를 지켜 줘.

1. GitHub 저장소 `munument1/Fallout4-Amusement-Modding-Project`의 Settings → General → Danger Zone → Change visibility에서 이 저장소 **하나만** Public으로 바꿔. 누르기 전에 저장소 이름을 다시 확인해. 다른 저장소는 건드리지 마. 비밀번호나 인증을 요구하면 나에게 넘겨.
2. 로그인하지 않은 창에서 https://github.com/munument1/Fallout4-Amusement-Modding-Project 가 열리고 README가 보이는지 확인해.
3. 넥서스 페이지에서 Publish를 눌러.
4. 로그아웃한 창에서 넥서스 페이지, 파일 2개, 설명 속 GitHub 링크, 영상이 열리는지 확인해.
5. 1단계에서 올린 영상 두 편 설명의 첫 문단 바로 아래에 `Download: `와 넥서스 주소를 한 줄로 넣고 저장해. 영상의 공개 상태는 내가 따로 말할 때만 바꿔.

보고할 것: 넥서스 주소, 저장소 공개 여부, 확인한 링크, 문제가 있던 것.
""",'utf8');print(len(all),'pictures',*Z)
if __name__=='__main__':main()
