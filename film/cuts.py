"""The video: which pictures, how fast, what is written on them."""
S=lambda key,en,ko,**k:dict(cut='set-'+key,en=en,ko=ko,**k)
CUTS=[
 dict(cut='set-dragon',en='Wasteland Coasters',ko='황무지 롤러코스터 · 폴아웃 4 정착지 모드 (개발 중)',big=True,chapter='Wasteland Coasters'),
 dict(cut='connect-prompt',en='Build a track, look at a rail, press E',ko='레일을 짓다가 아무 레일이나 보고 E를 누르면',up=120,chapter='One-button track completion'),
 dict(cut='connect-build',en='The way back to the station is laid for you',ko='정거장까지 남은 선로가 자동으로 이어지고 카트가 나타납니다',rate=4.),
 dict(cut='high-station',en='Raise the station',ko='승강장에 다리와 계단통을 붙여 높은 정거장도 만들 수 있습니다',chapter='Raised stations'),
 S('wizard','Little Wizard · small','꼬마 마법사 · 소형 | 경주월드 위자드 레이스를 본뜸',chapter='Nine ready-made coasters'),
 S('eight','Figure Eight 1902 · small','8자 열차 1902 · 소형 | 립더딥스를 본뜸'),
 S('switchback','Switchback 1884 · small','스위치백 1884 · 소형 | 코니아일랜드 스위치백 철도를 본뜸'),
 S('mouse','Mad Molerat · medium','미친 두더지쥐 · 중형 | 와일드 마우스를 본뜸'),
 S('rabbit','Double Dip · medium','더블 딥 · 중형 | 케니우드 잭 래빗을 본뜸'),
 S('wolves','Twin Wolves · medium','쌍둥이 늑대 · 중형 | 경주월드 스콜앤하티를 본뜸'),
 S('cyclone','Commonwealth Twister · large','커먼웰스 트위스터 · 대형 | 코니아일랜드 사이클론을 본뜸'),
 S('pretzel','Long Haul · large','롱 홀 · 대형 | 매그넘 XL-200을 본뜸'),
 dict(cut='chase-dragon',en='Frost Dragon · large',ko='서리 드래곤 · 대형 | 경주월드 드라켄을 본뜸',hold=6,chapter='Frost Dragon: hold, vertical drop, loop',**{'from':2.,'to':28.5}),
 dict(cut='ride-dragon',en='Take a seat',ko='직접 타 보기 · 시점이 레일을 따라 돕니다',hold=5,chapter='First-person ride',**{'from':1.,'to':11.}),
 dict(cut='ride-dragon',**{'from':20.5}),
]
