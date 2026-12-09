# 천하쟁패 194

삼국지 시대 턴제 전략 게임입니다.

- **휴대폰 앱(APK):** 휴대폰에서 https://github.com/JangJunyoung76/chunha194-pwa/releases/latest 를 열고 `chunha194.apk`를 눌러 설치합니다.
- **웹 앱(PWA):** Settings → Pages에서 Branch를 `main`, 폴더를 `/docs`로 정하면 `https://jangjunyoung76.github.io/chunha194-pwa/`에서 실행되고, 휴대폰 Chrome의 "앱 설치"로 설치할 수 있습니다.

게임 본체는 `docs/index.html` 한 파일입니다.

## 사용한 외부 자료
- 장수 얼굴: [Lorelei](https://www.figma.com/community/file/1198749693280469639) (디자이너 Lisa Wischofsky, CC0 1.0 퍼블릭 도메인), [DiceBear](https://www.dicebear.com/) 라이브러리(MIT)로 생성
- 지도(해안선·주요 강·호수): © [OpenStreetMap](https://www.openstreetmap.org/copyright) 기여자, ODbL 1.0. `docs/data/osm-china.json`은 OSM에서 간추린 파생 데이터이며 ODbL을 따릅니다. 추출 작업은 Actions의 "OSM 지도 데이터 추출"(`tools/osm2.mjs`, `tools/pack.mjs`)로 다시 만들 수 있습니다.
