# slides.json 형식

기획.md를 확정하면 Claude가 이 파일을 만든다. cn.py의 gen·draft·prep·fit·preview·render·capcut이 모두 이 파일을 읽는다.

```json
{
  "title": "출산하던 날",
  "style": {
    "font": "Bold",
    "text_color": "#FFFFFF",
    "accent_color": "#FFD54A",
    "shadow": true,
    "stroke": 0
  },
  "design_prompt": "따뜻한 필름 사진 톤, 부드러운 자연광, 채도 낮은 베이지와 올리브",
  "slides": [
    {
      "no": 1,
      "role": "표지",
      "bg": {
        "source": "video",
        "file": "내소재/IMG_0412.MOV",
        "start": 5, "end": 9,
        "focus": 0.4,
        "prompt": ""
      },
      "motion": {"use": false, "prompt": ""},
      "texts": [
        {"text": "아내가 [출산]하던 날,", "size": 92, "weight": "Bold", "x": 0.06, "y": 0.58, "align": "left"},
        {"text": "제가 제일 걱정한 건\n다름 아닌…", "size": 64, "weight": "SemiBold", "x": 0.06, "y": 0.70, "align": "left"}
      ],
      "text_area": "bottom",
      "duration": 5
    }
  ]
}
```

## 필드

style (전체 공통, 장마다 texts에서 덮어쓸 수 있음)
- family: 글꼴 종류. 고딕(기본, Pretendard), 명조, 나눔고딕, 둥근, 손글씨. texts마다 덮어쓸 수 있다.
- font: 기본 굵기. Regular, Medium, SemiBold, Bold, ExtraBold, Black. 그 글꼴에 없는 굵기면 가장 가까운 굵기를 쓴다. 다른 글꼴을 쓰려면 .ttf/.otf 경로를 적는다.
- text_color, accent_color: 기본 글자색과 [강조] 색.
- shadow: 글자 그림자. 사진 배경이면 켠다.
- stroke: 외곽선 두께(px). 0이면 없음.
- ink: true면 글자에 인쇄 잉크 질감(가장자리 번짐, 옅은 얼룩)을 입힌다. 종이·인쇄물·빈티지 콘셉트용. ink_amount로 세기(기본 1.0).

design_prompt: 디자인.md의 핵심을 한두 문장으로. 모든 AI 배경 생성에 붙는다.

character: 캐릭터 기준 그림 경로(프로젝트 폴더 기준, 보통 `캐릭터.png`). `SIL character <번호>`가 적는다. 있으면 `CN gen`이 이 그림을 첫 참고로 넘겨 같은 캐릭터를 그린다. 우리가 만든 그림만.

bg
- source: `ai`, `photo`, `video`.
- file: photo·video일 때 프로젝트 폴더 기준 경로. 소재가 아직 없으면 비워 둔다.
- desc: 기획표의 "보이는 것". 소재가 없을 때 홀더에 적히고, 통파일에서 장면을 고르는 기준이 된다.
- start, end: video 구간(초). 없으면 처음부터 duration만큼.
- focus: 자를 때 세로 기준점. 0은 위, 0.5는 가운데, 1은 아래. 얼굴이 잘리면 조정.
- prompt: ai일 때 배경 설명. 글자 자리는 text_area로 자동으로 덧붙는다.

motion
- use: 힉스필드 애니메이션 여부. video 장은 항상 false.
- prompt: 힉스필드에 보낼 움직임 설명(영어 권장).

texts (한 장에 여러 덩어리)
- text: `\n` 줄바꿈, `[단어]` 강조.
- size: 1080 폭 캔버스 기준 px. 제목 80~110, 본문 48~64가 보통.
- weight, color: 생략하면 style 값.
- x, y: 글자 덩어리 왼쪽 위 모서리. 캔버스 비율(0~1). align이 center면 x는 덩어리 가운데.
- align: left, center, right.
- line_gap: 줄 간격 배수, 기본 1.3.
- hero: true면 그 장의 주인공(가장 커야 하는 글자). 목록형 세트의 항목 이름에 단다. `SIL text-check`가 이보다 큰 글자가 있으면 알린다.
- max_size: hero의 최대 크기. `SIL text-check --fit`이 여기서 시작해 폭에 맞는 가장 큰 size로 고쳐 적는다(이름이 길면 줄어든다).

text_area: `top`, `middle`, `bottom`. AI 배경을 그릴 때 비워 둘 자리.

duration: mp4 장 길이(초). 애니메이션 장은 힉스필드 결과 길이가 우선한다.

## 파일 규칙

| 단계 | 파일 |
|---|---|
| 클린 | `2_클린/NN_클린.png` (video 장은 `NN_클린.mp4`) |
| 시안 | `1_시안/NN_시안.png` |
| 애니 | `3_애니/NN_원본.mp4` → `NN_애니.mp4` |
| 미리보기 | `1_시안/NN_미리보기.png` |
| 완성 | `5_최종/NN.png` 또는 `NN.mp4` |

NN은 no를 두 자리로 쓴 것(01, 02 …).
