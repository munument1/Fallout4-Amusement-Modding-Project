# 황무지 놀이공원 (Wasteland Coasters)

Fallout 4 정착지에 롤러코스터와 놀이기구를 짓는 모드의 소스다. 시험판이며 배포본이 아니다. 진행 상황과 시험 결과는 [작업 기록](WORKLOG.ko.md)에 있다.

| 폴더 | 내용 |
|---|---|
| `src` | 레일·프리팹 설계, 플러그인과 NIF 생성, Papyrus 스크립트 |
| `station-kit` | 고가 정거장 부품: 승강장, 계단통, 발판, 다리 |
| `rides-kit` | 바이킹, 자유낙하 탑, 관람차, 회전목마: 원화(`ref`), Blender 모형 코드(`model`), 굽기와 게임 모형 변환 |
| `view-plugin` | 시점을 카트와 좌석에 맞춰 기울이는 F4SE 플러그인(CommonLibF4, GPL-3.0) |
| `test` | 격리된 시험용 게임에서 돌리는 검사 |
| `film`, `UPLOAD-YouTube` | 소개 영상 촬영·편집과 업로드 지시서 |

## 다시 만들기

1. `python rides-kit/model/…`의 시트를 Blender 4.5에서 굽는다: `blender -b -P rides-kit/model/bake.py -- 2048 <시트 이름들>`
2. `python rides-kit/export.py`, `export_drop.py`, `export_ferris.py`, `export_caro.py`
3. `python src/coaster_kit.py` → `build/kit/P1NCoaster.zip`
4. 시점 플러그인: `view-plugin/build.bat <CommonLibF4> <spdlog> <출력 폴더>`

함께 쓰는 코드가 이 저장소 밖에 있다: `../american-roads/src/tools`(NIF·BA2·ESM 읽기와 쓰기), `../p1n-workshop/src/compiler.py`(Papyrus 컴파일). 보관 위치는 `munument1/Fallout-4-Modding-Project`의 `sources/local-draw`다.
정식으로 설치한 Fallout 4와 누카월드 DLC가 있어야 한다. 게임 원본과 그것을 고친 모형, 빌드 결과, 영상은 이 저장소에 넣지 않는다.
