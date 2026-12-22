#!/usr/bin/env python3
"""blocks.json(원본 글자를 그대로 담은 블록 목록) -> book.typ -> book.pdf

  python3 build.py --blocks blocks.json --meta book.json --out 결과폴더 [--style workbook]

하는 일
1. 블록을 '묶음'으로 묶는다(제목+첫 문항, OX 묶음, 서술형 STEP 묶음 등).
   묶음은 쪽 사이에서 잘리지 않는다(block breakable: false).
2. typst eval로 묶음마다 시작·끝 쪽과 위치를 재고, 자동으로 고친다.
   - 한 쪽보다 긴 STEP 묶음: tight(안쪽 여백·답칸 줄임) -> 그래도 길면 문항마다 나눔
   - 다음 쪽으로 밀려 앞 쪽 끝에 빈자리가 크게 남은 묶음: 앞 쪽 묶음 간격을 줄여(squeeze) 당겨 봄.
     당겨지지 않으면 되돌린다.
3. 글자는 JSON 문자열을 그대로 Typst 문자열로 넣는다. 고치거나 줄이지 않는다.
"""
import argparse, json, os, shutil, subprocess, sys

SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = lambda s: json.dumps(s, ensure_ascii=False)
PAGE_H = 841.89
BOTTOM = PAGE_H - 22 * 2.8346  # 본문 아래 끝(pt)
TOP = 22 * 2.8346


def R(r):
    parts = [(f'strong({S(t)})' if b else S(t)) for t, b in r if t]
    if not parts:
        return '""'
    return '(' + ', '.join(parts) + (',' if len(parts) == 1 else '') + ').join()'


def A(xs):
    return '(' + ', '.join(xs) + (',' if len(xs) == 1 else '') + ')'


def code(b):
    k = b['k']
    if k == 'unit':
        return f"#unit(n: {S(b['n'])}, title: {S(b['title'])}, desc: {R(b['desc'][0]) if b.get('desc') else '[]'}, nav: {A([S(x) for x in b.get('nav', [])])})"
    if k == 'sub': return f"#sub({S(b['t'])})"
    if k == 'final': return f"#final({S(b['t'])})"
    if k == 'ch': return f"#ch({S(b['t'])})"
    if k == 'p': return f"#para({R(b['r'])})"
    if k == 'ul': return f"#ul({A([R(x) for x in b['items']])})"
    if k == 'table': return f"#ktable({A([S(x) for x in b['head']])}, {A([A([S(c) for c in r]) for r in b['rows']])})"
    if k == 'tip': return f"#tip({R(b['ps'][0])})"
    if k == 'remember': return f"#remember({S(b['t'])})"
    if k == 'sec': return f"#sec({S(b['t'])})"
    if k == 'ox': return f"#ox({S(b['n'])}, {S(b['t'])})"
    if k == 'act': return f"#act({S(b['t'])}, {A([S(x) for x in b['items']])})"
    if k == 'passage':
        g, rest = b['t'].split(' | ', 1)
        ps = ['none' if p == 'STANZA' else R(p) for p in b['ps']]
        return f"#passage({S(g)}, {S(rest)}, {A(ps)})"
    if k == 'q':
        return (f"#q({S(b['n'])}, step: {S(b['step']) if b.get('step') else 'none'}, {R(b['r'])}, "
                f"label: {S(b.get('label', ''))}, choices: {A([S(c) for c in b.get('choices', [])])}, ans: {'true' if b.get('ans') else 'false'})")
    if k == 'dialog':
        return f"#dialog({S(b['t'])}, {A([A([S(x) for x in l]) for l in b['lines']])})"
    if k == 'sent':
        return f"#sent({S(b['n'])}, {S(b.get('sp', ''))}, {S(b['en'])}, {S(b['ko'])}, {S(b.get('pt', ''))})"
    raise SystemExit(f'모르는 블록 종류: {k}')


DROPPED = []


def make_groups(B):
    """[(kind, [block...]) ...] kind: None=낱개, 'ox', 'step', 'set'"""
    out, i = [], 0
    while i < len(B):
        b = B[i]; k = b['k']
        if k == 'sec' and i + 1 < len(B) and B[i + 1]['k'] == 'ox':
            j = i + 1
            while j < len(B) and B[j]['k'] == 'ox': j += 1
            out.append(('ox', B[i:j])); i = j; continue
        if k == 'sec':
            j = i + 1
            while j < len(B) and B[j]['k'] in ('passage', 'q'): j += 1
            run = B[i + 1:j]
            if any(x['k'] == 'q' and x.get('step') for x in run):
                # 서술형 STEP: 지문은 묶음 맨 앞에 한 번만, STEP 1~3은 그 아래
                seen, qs = [], []
                for x in run:
                    if x['k'] == 'passage':
                        if x not in seen: seen.append(x)
                        else: DROPPED.append(x)
                    else: qs.append(x)
                out.append(('step', [b] + seen + qs)); i = j; continue
            # 소단원 문제: 제목+지문+첫 문항은 함께(머리와 첫 문항만 쪽 끝에 남지 않게)
            j = i + 1; nq = 0
            while j < len(B) and B[j]['k'] in ('passage', 'q') and nq < 2:
                if B[j]['k'] == 'q': nq += 1
                j += 1
            out.append(('set', B[i:j])); i = j; continue
        if k in ('passage', 'q', 'act'):
            j = i
            while j < len(B) and B[j]['k'] == 'passage': j += 1
            if j < len(B) and B[j]['k'] in ('q', 'act'):
                out.append(('set', B[i:j + 1])); i = j + 1; continue
        out.append((None, [b])); i += 1
    return out


FRONT_SCALE = [1.0]


def front_code(meta, groups):
    """앞부속(구성 안내 + 목차). 한 쪽에 합칠지, 두 쪽으로 채울지는 theme.typ front()가 실제 높이를 재서 정한다."""
    h = meta.get('howto') or {}
    return (f"#front(title: {S(h.get('title',''))}, steps: {A([S(x) for x in h.get('steps', [])])}, "
            f"note: {S(h.get('note',''))}, scale: {FRONT_SCALE[0]:.3f})")


def render(meta, groups, fix):
    o = [f'#import "theme.typ": *', '#show: textbook']
    o.append(f"#cover(t1: {S(meta.get('t1',''))}, t2: {S(meta.get('t2',''))}, sub: {S(meta.get('sub',''))}, "
             f"kicker: {S(meta.get('kicker',''))}, fields: {A([S(x) for x in meta.get('fields', [])])}, guide: {A([S(x) for x in meta.get('guide', [])])}, "
             f"credit: {S(meta['credit']) if meta.get('credit') else 'none'})")
    o.append(front_code(meta, groups))
    for gi, (kind, blocks) in enumerate(groups):
        gid = f'g{gi}'
        if kind is None:
            o.append(code(blocks[0])); continue
        f = fix.get(gid, {})
        if f.get('split'):
            o.append('#pagebreak(weak: true)')
            cur, n = [], 0
            for b in blocks:
                cur.append(code(b))
                if b['k'] == 'q':
                    o += wrap(f'{gid}s{n}', cur, f); cur = []; n += 1
            if cur: o += wrap(f'{gid}s{n}', cur, f)
            continue
        o += wrap(gid, [code(b) for b in blocks], f)
    return '\n'.join(o) + '\n'


def wrap(gid, codes, f):
    pre, post = [], []
    if f.get('tight'): pre.append('#tight.update(true)'); post.insert(0, '#tight.update(false)')
    if f.get('squeeze'): pre.append('#squeeze.update(true)'); post.insert(0, '#squeeze.update(false)')
    if f.get('roomy'): pre.append(f"#roomy.update({f['roomy']})"); post.insert(0, '#roomy.update(0)')
    body = f'#block(breakable: false, width: 100%)[\n#metadata("{gid}") <gs>\n' + '\n'.join(codes) + f'\n#metadata("{gid}") <ge>\n]'
    return pre + [body] + post


def measure(typ):
    q = '(query(<gs>).map(x => (x.value, x.location().page(), x.location().position().y.pt())), query(<ge>).map(x => (x.value, x.location().page(), x.location().position().y.pt())))'
    r = subprocess.run(['typst', 'eval', '--in', typ, q], capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr[:2000])
    a, b = json.loads(r.stdout)
    E = {g: (p, y) for g, p, y in b}
    return [(g, p, y, E[g][0], E[g][1]) for g, p, y in a]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--blocks', required=True)
    ap.add_argument('--meta', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--style', default='workbook')
    ap.add_argument('--name', default='book')
    a = ap.parse_args()
    B = json.load(open(a.blocks)); meta = json.load(open(a.meta))
    os.makedirs(a.out, exist_ok=True)
    shutil.copy(os.path.join(SKILL, 'styles', a.style, 'theme.typ'), os.path.join(a.out, 'theme.typ'))
    typ = os.path.join(a.out, a.name + '.typ')
    groups = make_groups(B)
    kinds = {f'g{i}': k for i, (k, _) in enumerate(groups)}
    fix = {}

    def build():
        open(typ, 'w').write(render(meta, groups, fix))
        return measure(typ)

    log = []
    # 1) 한 쪽보다 긴 묶음: tight -> split
    for rnd in range(3):
        M = build()
        over = [g.split('s')[0] for g, p, y, pe, ye in M if pe != p or ye > BOTTOM + 1]
        if not over: break
        for g in set(over):
            f = fix.setdefault(g, {})
            if not f.get('tight'): f['tight'] = True; log.append(f'{g}: 한 쪽보다 길어 tight')
            elif not f.get('split'): f['split'] = True; log.append(f'{g}: tight로도 넘쳐 문항마다 나눔')
    # 2) 쪽 끝 빈자리 메우기: 다음 쪽 맨 위로 밀린 묶음을 앞 쪽 간격을 줄여 당겨 봄
    M = build()
    for g, p, y, pe, ye in list(M):
        if 's' in g[1:] or y > TOP + 40:
            continue
        prev = [m for m in M if m[3] == p - 1]
        if not prev: continue
        gap = BOTTOM - max(m[4] for m in prev)
        h = ye - y
        if gap < 60 or h > gap + 110:
            continue
        saved = json.dumps(fix)
        for m in prev:
            gg = m[0].split('s')[0]
            fix.setdefault(gg, {})['squeeze'] = True
        fix.setdefault(g, {})['squeeze'] = True
        if kinds.get(g) == 'step': fix[g]['tight'] = True
        M2 = build()
        now = {m[0]: m for m in M2}
        if g in now and now[g][1] == p - 1 and now[g][3] == p - 1:
            log.append(f'{g}: 앞 쪽 간격을 줄여 {p - 1}쪽으로 당김(빈자리 {gap:.0f}pt)')
            M = M2
        else:
            fix.clear(); fix.update(json.loads(saved)); M = build()
    M = build()
    pdf = os.path.join(a.out, a.name + '.pdf')
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import check_layout
    # 3) 절반 넘게 빈 앞부속 쪽은 남기지 않는다: 검사해서 앞부속이 걸리면 칸·줄 높이를 키워 다시 짠다
    for rnd in range(5):
        r = subprocess.run(['typst', 'compile', typ, pdf], capture_output=True, text=True)
        if r.returncode: sys.exit(r.stderr[:2000])
        half = check_layout.main(pdf, None, quiet=True)['half_empty_pages']
        if not half['front']:
            break
        FRONT_SCALE[0] *= 0.9
        log.append(f'앞부속 {half["front"]}쪽이 반 넘게 빔(목차가 넘친 것): 목차 줄 높이 x{FRONT_SCALE[0]:.2f}로 다시 짬')
        M = build()
    else:
        log.append('앞부속 빈 쪽을 못 메움: book.json 구성 안내를 늘리거나 toc를 확인')
    # 4) 본문 묶음이 통째로 넘어가 반 넘게 빈 쪽: 앞 간격 당기기(2)로도 안 되면 그 쪽 문항의 답칸·간격을 키워 채운다
    def compile_check():
        r = subprocess.run(['typst', 'compile', typ, pdf], capture_output=True, text=True)
        if r.returncode: sys.exit(r.stderr[:2000])
        return check_layout.main(pdf, None, quiet=True)['half_empty_pages']
    for pg in list(half['body']):
        on = sorted({m[0].split('s')[0] for m in M if m[1] == pg})
        if not on: continue
        for lvl in (1, 2, 3):
            saved = json.dumps(fix)
            for g in on: fix.setdefault(g, {})['roomy'] = lvl
            M2 = build()
            cut2 = [m for m in M2 if m[3] != m[1] or m[4] > BOTTOM + 1]
            moved = any(m[1] != pg for m in M2 if m[0] in on)
            h2 = compile_check()
            if not cut2 and not moved and pg not in h2['body'] and not h2['front'] and len(h2['body']) < len(half['body']):
                log.append(f'{pg}쪽: 다음 묶음이 못 올라와 그 쪽 답칸·간격을 {lvl}단계 키워 채움')
                M, half = M2, h2
                break
            fix.clear(); fix.update(json.loads(saved)); M = build(); compile_check()
    half = compile_check()
    if half['body']:
        log.append(f'본문 묶음이 통째로 넘어가 반 넘게 빈 쪽 {half["body"]}: 앞 간격 당기기로도 못 올림(묶음이 앞 쪽 빈자리보다 큼)')
    cut = [g for g, p, y, pe, ye in M if pe != p or ye > BOTTOM + 1]
    json.dump(dict(groups=len(M), cut=cut, fix=fix, log=log, half_empty_pages=half, dropped_duplicate_passages=DROPPED), open(os.path.join(a.out, 'build-report.json'), 'w'), ensure_ascii=False, indent=1)
    print('\n'.join(log))
    if DROPPED: print(f'서술형 묶음에서 겹친 지문 {len(DROPPED)}개는 맨 앞에 한 번만 실음(build-report.json에 기록)')
    print(f'묶음 {len(M)}개, 잘린 묶음 {len(cut)}개 {cut} -> {pdf}')


if __name__ == '__main__':
    main()
