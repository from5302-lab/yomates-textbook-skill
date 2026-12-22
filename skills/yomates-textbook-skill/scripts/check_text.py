#!/usr/bin/env python3
"""원본 글자 대조: 한 글자도 바뀌지 않았는지 숫자로 본다.
  python3 check_text.py --blocks blocks.json --out book.pdf [--src 원본.pdf]

1) 블록 대조(가장 엄격): blocks.json의 글 조각(문단·문항·보기·표 칸·지문 줄)마다
   결과 PDF 글자 속에 그대로(띄어쓰기·줄바꿈만 무시) 들어 있는지 센다.
2) 원본 PDF 대조(--src): 원본 PDF 글자를 모두 세어, 결과 PDF에서 모자란 글자를 센다.
   띄어쓰기·줄바꿈·숫자(쪽 번호)는 빼고 센다. 결과에만 있는 글자는 표지·목차·머리글 같은 틀 글자다.
"""
import argparse, json, re, subprocess
from collections import Counter

norm = lambda s: re.sub(r"\s+", "", s)


def pdftext(p):
    return subprocess.run(["pdftotext", "-raw", p, "-"], capture_output=True, text=True).stdout


def pieces(B):
    out = []
    rt = lambda r: "".join(t for t, b in r)
    for b in B:
        k = b["k"]
        if k in ("sub", "final", "ch", "remember", "sec"): out.append(b["t"])
        elif k == "unit": out += [b["title"]] + [rt(p) for p in b.get("desc", [])] + b.get("nav", [])
        elif k == "p": out.append(rt(b["r"]))
        elif k == "ul": out += [rt(x) for x in b["items"]]
        elif k == "table": out += b["head"] + [c for r in b["rows"] for c in r]
        elif k == "tip": out += [rt(p) for p in b["ps"]]
        elif k == "ox": out.append(b["t"])
        elif k == "act": out += [b["t"]] + b["items"]
        elif k == "passage":
            out.append(b["t"].split(" | ", 1)[1]); out += [rt(p) for p in b["ps"] if p != "STANZA"]
        elif k == "q": out += [rt(b["r"])] + b.get("choices", [])
        elif k == "dialog": out += [b["t"]] + [x for l in b["lines"] for x in l]
        elif k == "sent": out += [b["n"], b.get("sp", ""), b["en"], b["ko"], b.get("pt", "")]
    return [p for p in out if norm(p)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--blocks", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--src")
    ap.add_argument("--report", help="build-report.json: 일부러 한 번만 실은 겹친 지문을 따로 센다")
    a = ap.parse_args()
    O = norm(pdftext(a.out))
    P = pieces(json.load(open(a.blocks)))
    miss = [p for p in P if norm(p) not in O]
    res = dict(block_pieces=len(P), found_verbatim=len(P) - len(miss), not_found=len(miss))
    if a.src:
        src = re.sub(r"[\s0-9]", "", pdftext(a.src))
        out = re.sub(r"[\s0-9]", "", pdftext(a.out))
        lack = Counter(src) - Counter(out)
        if a.report:
            dup = json.load(open(a.report)).get("dropped_duplicate_passages", [])
            dtxt = re.sub(r"[\s0-9]", "", "".join(b["t"] + "".join(t for p in b["ps"] if p != "STANZA" for t, _ in p) for b in dup))
            res["dropped_duplicate_passages"] = len(dup)
            res["dropped_duplicate_chars"] = len(dtxt)
            lack = lack - Counter(dtxt)
        res.update(src_chars=len(src), out_chars=len(out), src_chars_missing_in_out_after_dup=sum(lack.values()), missing_detail=dict(lack))
    print(json.dumps(res, ensure_ascii=False, indent=1))
    for m in miss[:20]: print("  못 찾음:", m[:60])


if __name__ == "__main__":
    main()
