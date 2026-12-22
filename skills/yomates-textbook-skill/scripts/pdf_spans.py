#!/usr/bin/env python3
"""원본 PDF의 글자를 줄·조각(span) 단위로 그대로 뽑아 lines.json으로 저장한다.
글자는 고치지 않는다. 크기(sz)·색(c)·굵기(b)·위치(x0,x1,y0)는 블록을 나누는 단서로만 쓴다.
사용: python3 pdf_spans.py 원본.pdf lines.json
"""
import json, sys
import fitz  # PyMuPDF


def is_bold(s):
    return bool(s["flags"] & 16) or "Bold" in s["font"]


def main(src, out):
    doc = fitz.open(src)
    L = []
    for pno, page in enumerate(doc, start=1):
        for blk in page.get_text("dict")["blocks"]:
            for ln in blk.get("lines", []):
                sp = [dict(t=s["text"], sz=round(s["size"], 1), c=s["color"], b=1 if is_bold(s) else 0,
                           x0=round(s["bbox"][0], 1), x1=round(s["bbox"][2], 1), y0=round(s["bbox"][1], 1))
                      for s in ln["spans"] if s["text"] != ""]
                if sp:
                    L.append(dict(p=pno, sp=sp))
    json.dump(L, open(out, "w"), ensure_ascii=False)
    print(f"{len(doc)}쪽, 줄 {len(L)}개 -> {out}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
