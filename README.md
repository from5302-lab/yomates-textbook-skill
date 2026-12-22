# 교재 조판 스킬 (yomates-textbook-skill)

**3줄 사용법**
1. 설치: 터미널에 `npx skills add from5302-lab/yomates-textbook-skill` 입력 (클로드 코드·코덱스 둘 다 됨)
2. 부탁: 클로드 코드나 코덱스에 PDF를 넣고 "이 PDF를 문제집처럼 다시 조판해줘"
3. 결과: 작업 폴더의 `out/` 안에 새 PDF가 생깁니다

학원 교재·문제집 원고를 문제집 모양 A4 PDF로 짜 주는 AI 에이전트 스킬입니다.
글은 한 글자도 바꾸지 않고, 쪽 나눔과 모양만 맡습니다.

## 설치

```
npx skills add from5302-lab/yomates-textbook-skill
```

필요한 것: [Typst](https://typst.app) 0.15 이상, Python 3, PyMuPDF(`pip install pymupdf`), poppler(`pdftotext`, `pdftoppm`).
글꼴 파일은 들어 있지 않습니다. 컴퓨터에 있는 한글 글꼴(나눔스퀘어, Apple SD 산돌고딕 Neo, Noto Sans KR, 맑은 고딕 등)을 씁니다.

## 이 스킬이 지키는 것

1. 묶음 단위로 쪽을 나눕니다. 제목만 쪽 끝에 남지 않습니다. 서술형 STEP 묶음과 소단원 체크 문제는 머리와 첫 문항만 남기지 않고 묶음째 넘깁니다.
2. 쪽 번호와 머리글은 모든 쪽에서 같은 자리에 있습니다.
3. 원본 글자를 한 글자도 바꾸지 않습니다. 결과 PDF와 원본을 글자 단위로 대조하는 스크립트가 들어 있습니다.
4. 굿노트에서 바로 쓸 수 있는 A4 판형, 6mm 점 모눈 필기 칸. 가장 작은 글씨도 8pt 이상입니다.
5. 쪽 끝 빈자리는 앞 간격을 줄여 메웁니다. 한 쪽보다 긴 묶음은 자동으로 줄이거나 나눕니다.

## 쓰는 법

에이전트에게 "이 원고(또는 PDF)를 교재 조판 스킬로 A4 문제집 PDF로 만들어 줘"라고 하면 됩니다. 직접 돌릴 때는:

```
python3 skills/yomates-textbook-skill/scripts/build.py --blocks blocks.json --meta book.json --out out --name 내교재
python3 skills/yomates-textbook-skill/scripts/check_layout.py out/내교재.pdf out/build-report.json
python3 skills/yomates-textbook-skill/scripts/check_text.py --blocks blocks.json --out out/내교재.pdf --src 원본.pdf --report out/build-report.json
```

`skills/yomates-textbook-skill/examples/`에 작은 예시(blocks.json, book.json)가 있습니다. 블록 모양은 `skills/yomates-textbook-skill/references/blocks.md`, 전체 순서는 `skills/yomates-textbook-skill/SKILL.md`에 있습니다.

## 출처와 라이선스

이 스킬은 아래 두 MIT 스킬을 합쳐 고친 것입니다.

- [lucifer1004/claude-skill-typst](https://github.com/lucifer1004/claude-skill-typst): Typst 조판 문법과 검증 방법. 교재에 필요한 문서만 `skills/yomates-textbook-skill/references/typst/`에 옮겼고, 학술 논문·패키지 개발 부분은 뺐습니다.
- [chesley-veko/book_skill](https://github.com/chesley-veko/book_skill): 표지·자동 목차·단원 속표지 구조. 글을 새로 쓰는 단계와 그림 생성 단계는 뺐고, 기본 스타일은 학원 문제집용 `workbook`으로 새로 만들었습니다.

라이선스는 MIT입니다. 원작자 두 분과 from5302-lab의 저작권 표시는 [LICENSE](LICENSE)에 있습니다.
