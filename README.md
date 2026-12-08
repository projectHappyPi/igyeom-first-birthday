# 박이겸 첫 번째 생일 초대장

정적 HTML 페이지입니다. 빌드 과정 없이 Vercel에 그대로 배포됩니다.

- `index.html` : 초대장 페이지
- `img/` : 사진 (00.jpg 표지, 01~08.jpg 갤러리)
- 배경음악: 유튜브 영상 ID는 `index.html`의 `const VID` 값에서 바꿀 수 있습니다.

## 돌잔치 영상 (video/)

- `video/babyflix-park-yigyeom.mp4` : 돌잔치 영상 (1280×720, 약 1분 30초). 초대장 첫 화면의 "돌잔치 영상 보기" 버튼이 이 파일을 재생합니다. 영상을 바꾸려면 이 파일을 교체하거나 `index.html`의 `const VIDEO` 경로를 바꾸세요.
- `video/src/` : 영상용 원본 사진 (00 = 메인, 01~08 = 에피소드)
- `video/make_video.py` : 예시 영상을 만드는 스크립트 (실행하면 `video/igyeom-dol.mp4` 생성)

다시 만들기: `python3 video/make_video.py` (Python Pillow, ffmpeg 필요)
사진·제목 바꾸기: `video/src/` 사진을 교체하고 `make_video.py` 위쪽 `EPISODES`, `TITLE`, `DESC`, `END` 를 고친 뒤 다시 실행하세요.
