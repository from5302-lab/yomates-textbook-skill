---
name: yomates-textbook-skill
description: 학원 교재·문제집을 A4 PDF로 조판하는 스킬. 원고나 원본 PDF의 글자를 한 글자도 바꾸지 않고, 묶음 단위로 쪽을 나누고(제목만 쪽 끝에 남지 않게), 쪽 번호·머리글을 모든 쪽 같은 자리에 두고, 굿노트에서 바로 쓸 수 있는 A4 점 모눈 필기 칸을 넣는다. 교재, 문제집, 워크북, 개념 정리 책, 학습지 PDF를 만들거나 다시 조판할 때 쓴다. Typst로 조판한다.
---

# 교재 조판 스킬

## 0. 시작 전: typst가 없으면 설치부터
`typst --version`이 안 되면 먼저 깐다.
- 맥: `brew install typst`
- 윈도우: `winget install --id Typst.Typst`
그 밖에 Python 3, `pip install pymupdf`, poppler(맥 `brew install poppler`, 윈도우 `winget install --id oschwartz10612.Poppler`)가 있어야 점검 스크립트가 돈다.
스크립트 경로는 이 SKILL.md가 있는 폴더 기준이다(`scripts/build.py`).
결과 PDF는 쌤이 작업하는 폴더의 `out/` 안에 생긴다.

학원쌤이 가진 원고(또는 원본 PDF)를 문제집 모양 A4 PDF로 다시 짠다.
글은 쓰지 않는다. 있는 글자를 그대로 옮기고, 모양과 쪽 나눔만 책임진다.

바탕: [claude-skill-typst](https://github.com/lucifer1004/claude-skill-typst)(Typst 조판)와
[book_skill](https://github.com/chesley-veko/book_skill)(표지·목차·단원 속표지 구조)를 합쳐 고쳤다.

## 지키는 규칙 (모두 숫자로 확인한다)

1. **묶음 단위로 쪽 나누기.** 제목만 쪽 끝에 남지 않는다.
   - OX 묶음: 묶음 제목 + OX 전부를 한 쪽에.
   - 소단원 체크 문제: 묶음 제목 + 지문 + 첫 문항은 함께 넘긴다. 머리와 첫 문항만 쪽 끝에 남기지 않는다.
   - 서술형 STEP 묶음: 지문을 묶음 맨 앞에 한 번만 싣고 STEP 1~3을 그 아래 한 쪽 안에. 원본에서 같은 지문이 STEP마다 되풀이되면 한 번만 싣고 그 사실을 build-report.json에 남긴다.
   - 작품 연결 활동: 머리띠 + 첫 문항이 함께.
   - 소단원·개념 제목은 다음 내용과 붙는다(sticky).
2. **쪽 번호·머리글은 모든 쪽 같은 자리.** 여백이 다른 쪽(속표지 등)이 있어도 쪽 배경(page background)에 절대 위치로 그린다. 쪽 번호는 표지 뒤 모든 쪽 아래 가운데, 머리글은 본문 쪽 위 왼쪽.
3. **원본 글자를 한 글자도 바꾸지 않기.** 맞춤법·띄어쓰기·문장 부호도 고치지 않는다. 글자는 blocks.json 문자열을 그대로 Typst 문자열로 넣는다. 원본이 PDF면 줄바꿈 때문에 끊긴 낱말만 이어 붙인다(새 글자를 만들지 않음).
4. **굿노트용 A4 필기 칸.** 판형 A4, 서술형·활동 답칸은 6mm 점 모눈, 단답은 "답" 칸. 본문 10.5pt, 가장 작은 글씨도 8pt 이상(폰·태블릿 가독성).
5. **쪽 끝 빈자리는 앞 간격을 줄여 메운다.** 다음 쪽 맨 위로 밀린 묶음이 앞 쪽 빈자리보다 조금 크면, 앞 쪽 묶음들의 위 간격을 줄여(squeeze) 당겨 본다. 당겨지지 않으면 되돌린다.
6. **절반 넘게 빈 쪽은 단원 끝 말고는 남기지 않는다.** check_layout.py가 반 넘게 빈 쪽을 종류별로 나누고 build.py가 스스로 고친다.
   - 앞부속(구성 안내·목차): 내용이 적으면 한 쪽에 합친다(위 구성 안내, 아래 목차). 목차 줄 높이·글자 크기는 쪽 높이에 맞춰 키운다. 한 쪽에 안 들어가면 두 쪽으로 나누되 각 쪽을 채우는 높이로 짠다. Typst가 실제 높이를 재서 정한다.
   - 단원·소단원 끝 쪽(다음 쪽이 속표지나 새 소단원): 허용.
   - 본문 묶음이 통째로 넘어가 생긴 빈 쪽: 먼저 앞 간격을 줄여 당겨 보고(규칙 5), 안 되면 그 쪽 문항의 답칸과 간격을 1~3단계 키워 채운다(굿노트 필기 칸이 넓어짐). 그래도 남으면 build-report.json과 화면에 쪽 번호를 낸다.
7. **한 쪽보다 긴 묶음.** 먼저 tight(지문 여백·답칸을 줄임), 그래도 넘치면 문항마다 나눈다. build.py가 자동으로 한다.

## 하지 않는 것
- 글을 새로 쓰거나 줄이거나 고치지 않는다. 고칠 곳이 보이면 쌤께 묻는다.
- 그림을 새로 그리지 않는다. 원본에 있는 그림만 쓴다.
- 표지·본문에 "연필로 풀어 보세요", "수정·배포 금지" 같은 안내 문구를 넣지 않는다.
- 학술 논문 서식, 참고문헌, Typst 패키지 개발은 이 스킬 범위가 아니다.

## 순서

```
원고/원본 PDF → blocks.json(글자 그대로) → build.py → book.pdf → check_layout.py · check_text.py → 전 쪽 PNG 눈으로 확인
```

1. **글 뽑기.** 원본이 PDF면 `scripts/pdf_spans.py 원본.pdf lines.json`으로 글 조각을 크기·색·굵기·위치와 함께 뽑는다. 원본마다 서식이 달라서, lines.json을 blocks.json으로 바꾸는 작은 변환기를 그 책에 맞춰 쓴다(예: `examples/adapter-pdf-example.py`). 원고가 워드·한글·마크다운이면 같은 blocks.json 모양으로 옮긴다. 블록 종류는 `references/blocks.md`.
2. **책 정보.** `book.json`에 표지 제목, 부제, 이름 칸, 안내 줄, '이 책의 구성' 쪽을 적는다(`examples/book.json`).
3. **조판.** `python3 scripts/build.py --blocks blocks.json --meta book.json --out out --name 책이름`
   - 묶음을 만들고, typst eval로 묶음마다 시작·끝 쪽을 재서 위 규칙 5·6을 자동으로 적용한 뒤 PDF를 만든다.
4. **숫자 점검.**
   - `python3 scripts/check_layout.py out/책이름.pdf out/build-report.json`: 잘린 묶음, 외톨이 제목, 쪽 번호 자리 종류, 머리글 자리 종류, 8pt 미만 글자, 반 넘게 빈 쪽(front·unit_end·body).
   - `python3 scripts/check_text.py --blocks blocks.json --out out/책이름.pdf --src 원본.pdf --report out/build-report.json`: 블록 글 조각이 결과에 그대로 있는지, 원본 PDF 글자 중 결과에 없는 글자 수.
   - 합격선: fail false, 반 넘게 빈 쪽 front 0·body 0(unit_end는 허용), 잘린 묶음 0, 외톨이 제목 0, 쪽 번호 자리 1, 머리글 자리 1, 8pt 미만 0, 못 찾은 글 조각 0, 원본에서 빠진 글자 0(한 번만 실은 겹친 지문은 따로 셈).
5. **눈으로 확인.** `pdftoppm -r 110 -png out/책이름.pdf out/pages/p` 로 전 쪽 PNG를 뽑아 한 쪽씩 본다. 넘친 글자, 잘린 표, 빈 쪽, 깨진 글꼴. body로 남은 쪽이 있으면 다음 묶음이 왜 못 올라왔는지 본다.

## 스타일
- `styles/workbook/theme.typ` 하나가 기본이다. 먹색 표지, 단원 속표지(반쪽 색 띠), 자동 목차, 단원색 4~6개.
- 새 스타일은 `styles/<이름>/theme.typ`를 만들고 같은 함수 이름(cover, howto, toc, unit, sub, final, ch, para, ul, ktable, tip, remember, sec, ox, q, passage, act, dots)을 둔다. `--style <이름>`으로 고른다.
- 한 시리즈는 같은 스타일을 쓴다. 바꾸기 전에 지금 theme.typ를 백업한다.

## 글꼴
글꼴 파일은 넣지 않았다. 컴퓨터에 있는 글꼴을 쓴다(NanumSquare_ac → Apple SD Gothic Neo → Noto Sans KR → 맑은 고딕 순). `typst fonts`로 확인하고, 없으면 theme.typ 위쪽 글꼴 목록을 바꾼다.

## Typst 참고
조판 문법·표·쿼리·디버깅은 `references/typst/`(원본 typst 스킬에서 교재에 필요한 것만 가져옴). 묶음 위치는 `typst eval --in book.typ 'query(<gs>)...'`로 읽는다(`references/typst/query.md`).
