#!/usr/bin/env python3
"""조판 결과 점검: 숫자로 답한다.
  python3 check_layout.py book.pdf [build-report.json]
- 잘린 묶음: build-report.json의 cut(묶음 시작 쪽과 끝 쪽이 다르거나 아래 여백을 넘은 것)
- 외톨이 제목: 쪽 맨 끝 줄이 제목(소단원 20pt·묶음 제목 13pt·개념 제목 12.5pt)인 쪽
- 쪽 번호 자리: 표지 뒤 모든 쪽에서 쪽 번호의 (가로 가운데, 세로 위치) 종류 수. 1이면 모두 같은 자리
- 머리글 자리: 머리글이 있는 쪽에서 'N단원' 띠의 (x, y) 종류 수
- 반 넘게 빈 쪽(내용이 쪽 높이 55% 위에서 끝난 쪽): 종류별로 front(앞부속, 실패), unit_end(단원·소단원 끝, 허용), body(본문 묶음이 통째로 넘어감, build.py가 당겨 봄)
- 작은 글씨: 8pt 미만 글자 조각 수(폰·태블릿 가독성)
"""
import json, sys
import fitz

HEAD_SIZES = (20.0, 13.0, 12.5)


def main(pdf, report=None, quiet=False):
    doc = fitz.open(pdf)
    folio, head, orphan, small, missing, pages = {}, {}, [], 0, [], []
    for pno, page in enumerate(doc, start=1):
        H = page.rect.height
        spans = []
        for b in page.get_text("dict")["blocks"]:
            for l in b.get("lines", []):
                for s in l["spans"]:
                    if s["text"].strip():
                        spans.append(s)
        for s in spans:
            if s["size"] < 7.95:
                small += 1
        if pno > 1:
            f = [s for s in spans if s["text"].strip() == str(pno) and s["bbox"][1] > H - 60]
            if f:
                x0, y0, x1, y1 = f[0]["bbox"]
                folio.setdefault((round((x0 + x1) / 2, 1), round(y0, 1)), []).append(pno)
            else:
                missing.append(pno)
            hb = [s for s in spans if s["text"].endswith("단원") and abs(s["size"] - 8.5) < 0.1 and s["bbox"][1] < 60]
            if hb:
                head.setdefault((round(hb[0]["bbox"][0], 1), round(hb[0]["bbox"][1], 1)), []).append(pno)
        info = dict(divider=any(s["size"] > 100 for s in spans), header=bool([s for s in spans if s["text"].endswith("단원") and abs(s["size"] - 8.5) < 0.1 and s["bbox"][1] < 60]))
        body = [s for s in spans if s["bbox"][1] > 50 and s["bbox"][1] < H - 60]
        info["first_size"] = round(min(body, key=lambda s: s["bbox"][1])["size"], 1) if body else 0
        dr = [d["rect"].y1 for d in page.get_drawings() if 60 < d["rect"].y1 < H - 60 and d["rect"].height < H * 0.9]
        info["bottom"] = max([s["bbox"][3] for s in body] + dr) if (body or dr) else 0
        info["H"] = H
        pages.append(info)
        if pno == 1 or not info["header"]:
            continue  # 표지·앞부속·속표지는 외톨이 제목을 보지 않음
        if body:
            last_y = max(s["bbox"][1] for s in body)
            last = [s for s in body if abs(s["bbox"][1] - last_y) < 3]
            if all(round(s["size"], 1) in HEAD_SIZES for s in last) and last_y > H * 0.5:
                orphan.append((pno, last[0]["text"][:20]))
    # 반 넘게 빈 쪽을 종류별로: 앞부속(실패) / 단원 끝(허용) / 본문(묶음이 통째로 넘어감)
    half = {"front": [], "unit_end": [], "body": []}
    first_div = next((i for i, x in enumerate(pages) if x["divider"]), len(pages))
    for i, x in enumerate(pages):
        pno = i + 1
        if pno == 1 or x["divider"] or x["bottom"] >= x["H"] * 0.55:
            continue
        if i < first_div:
            half["front"].append(pno)
        elif pno == len(pages) or pages[i + 1]["divider"] or pages[i + 1]["first_size"] == 20.0:
            half["unit_end"].append(pno)
        else:
            half["body"].append(pno)
    cut = None
    if report:
        cut = json.load(open(report))["cut"]
    res = dict(pages=len(doc), cut_groups=None if cut is None else len(cut), orphan_titles=len(orphan),
               folio_positions=len(folio), folio_missing_pages=missing, header_positions=len(head),
               header_pages=sum(len(v) for v in head.values()), small_text_spans=small, half_empty_pages=half,
               fail=bool(half["front"]) or bool(cut) or bool(orphan) or len(folio) > 1 or len(head) > 1)
    if quiet: return res
    print(json.dumps(res, ensure_ascii=False, indent=1))
    if orphan: print("외톨이 제목:", orphan)
    if len(folio) > 1: print("쪽 번호 자리:", folio)
    if len(head) > 1: print("머리글 자리:", head)
    return res


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
