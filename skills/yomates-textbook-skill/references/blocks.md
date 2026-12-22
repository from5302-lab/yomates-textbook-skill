# blocks.json 모양

blocks.json은 블록의 목록이다. 책에 나오는 순서 그대로 둔다. 글자는 원본 그대로.

글 조각(runs)은 `[[글자, 굵게여부], ...]` 모양이다. 예: `[["시", true], ["는 느낌과 생각을...", false]]`

| k | 뜻 | 필드 |
|---|---|---|
| unit | 단원 속표지 | n(단원 번호 "1"), title, desc(runs 목록의 목록, 첫 것을 씀), nav(소단원 이름 목록) |
| sub | 소단원 제목(목차에 들어감) | t |
| final | 대단원 마무리(새 쪽에서 시작) | t |
| ch | 개념 제목(① ② ...) | t |
| p | 문단 | r(runs) |
| ul | 글머리 목록 | items(runs 목록) |
| table | 표 | head(머리 칸 목록), rows(줄 목록, 줄은 칸 목록) |
| tip | 회색 도움 상자 | ps(runs 목록, 첫 것을 씀) |
| remember | 꼭 기억 띠 | t |
| sec | 묶음 제목(바로바로 개념 체크, 소단원 체크 문제, 서술형 3단계) | t |
| ox | OX 문항 | n, t |
| q | 문항 | n, step(없으면 null, "STEP 1 기초"처럼), r(runs), label(객관식·단답형·서술형), choices(보기 목록), ans(답 칸 여부) |
| passage | 지문 | t("갈래 \| 제목"), ps(문단 runs 목록, 연 바꿈은 "STANZA") |
| act | 작품 연결 활동 | t(머리띠 글), items(문항 목록) |
| dialog | 영어 대화문(해석 붙음) | t(제목), lines([화자, 영어, 해석] 목록) |
| sent | 본문 문장 분석 | n(번호), sp(화자, 없으면 ""), en(원문), ko(해석), pt(구문 포인트, 없으면 "") |

## 묶음 규칙(build.py make_groups)
- sec 다음에 ox가 오면: sec + ox 전부
- sec 다음 q 중 step이 있으면: 서술형 STEP 묶음(지문은 한 번만, 겹친 지문은 report에 기록)
- 그 밖의 sec: sec + 지문 + 문항 2개까지
- 지문 다음 문항, 활동 앞 지문: 지문 + 다음 문항(또는 활동)
- label에 "서술"이 들어가면 점 모눈 칸(STEP 1 42mm, STEP 2 48mm, STEP 3 60mm, tight 때 24·30·42mm)
