// workbook 스타일: 학원 문제집 모양 교재 조판 템플릿
// 바탕: typst 스킬(lucifer1004/claude-skill-typst, MIT)의 조판 문법 +
//       book 스킬(chesley-veko/book_skill, MIT)의 표지·자동 목차·단원 속표지 구조를 합쳐 고침.
// 규칙: ① 묶음 단위 쪽 나눔 ② 머리글·쪽 번호는 쪽 배경(background)에 절대 위치로 고정
//       ③ 원본 글자는 build.py가 JSON 문자열 그대로 넣음 ④ 굿노트용 A4 점 모눈 필기 칸(6mm)

// ---------- 색 ----------
#let ink = rgb("#1B1B1F")
#let mut = rgb("#5E5E66")
#let hair = rgb("#DEDEE3")
#let tint = rgb("#F5F5F7")
#let accent = rgb("#C8643F")
#let palette = (rgb("#3F7F6A"), rgb("#4F63A8"), rgb("#A8731F"), rgb("#7A5A9E"), rgb("#2E7D99"), rgb("#9E4F5A"))

// ---------- 글꼴(파일은 넣지 않음. 없으면 뒤 글꼴로 넘어감) ----------
#let sans = ("NanumSquare_ac", "NanumSquare", "Apple SD Gothic Neo", "Noto Sans KR", "Malgun Gothic")
#let body-f = ("Apple SD Gothic Neo", "NanumGothic", "Noto Sans KR", "Malgun Gothic")
#let serif = ("NanumMyeongjo", "AppleMyungjo", "Noto Serif KR", "Batang")

// ---------- 상태 ----------
#let tight = state("tight", false)     // 묶음이 한 쪽을 넘을 때 build.py가 켬: 안쪽 여백·답칸을 줄임
#let squeeze = state("squeeze", false)
#let roomy = state("roomy", 0)   // 쪽이 반 넘게 빌 때 build.py가 켬: 그 쪽 문항 답칸·간격을 키워 채움(1~3단계) // 쪽 끝 빈자리를 메울 때 build.py가 켬: 묶음 앞 간격을 줄임
#let ucol = state("ucol", accent)
#let uname = state("uname", "")
#let uno = state("uno", "")
#let furniture = state("furniture", true) // 이 쪽에 머리글을 그릴지(표지·목차·속표지는 끔)

// ---------- 쪽 틀: 머리글·쪽 번호를 여백과 상관없이 같은 자리에 ----------
#let HEADER-Y = 11mm   // 머리글 윗선
#let FOLIO-Y = 12mm    // 쪽 번호: 쪽 아래 끝에서 위로
#let page-bg = context {
  let p = here().page()
  if p > 1 {
    // 쪽 번호: 표지 뒤 모든 쪽, 같은 자리(가운데 아래)
    place(bottom + center, dy: -FOLIO-Y, text(font: sans, size: 9pt, fill: mut, str(p)))
  }
  let show-head = query(<nohead>).filter(x => x.location().page() == p).len() == 0
  if p > 1 and show-head and uno.get() != "" {
    place(top + left, dx: 19mm, dy: HEADER-Y, box(width: 210mm - 38mm, {
      set text(font: sans, size: 8.5pt, fill: mut)
      grid(columns: (auto, 1fr), column-gutter: 8pt, align: horizon,
        box(fill: ucol.get(), inset: (x: 6pt, y: 3pt), text(fill: white, weight: "bold", uno.get() + "단원")),
        uname.get())
      v(-4pt)
      line(length: 100%, stroke: 0.5pt + hair)
    }))
  }
}

#let textbook(body) = {
  set page(paper: "a4", margin: (x: 19mm, top: 22mm, bottom: 22mm), header: none, footer: none, background: page-bg)
  set text(font: body-f, size: 10.5pt, fill: ink, lang: "ko")
  set par(justify: true, leading: 0.82em, spacing: 1.0em)
  set smartquote(enabled: false)
  show heading: it => none
  body
}
#let nohead = [#metadata("nohead") <nohead>]

// ---------- 굿노트용 필기 칸: 6mm 점 모눈 ----------
#let dots(h) = layout(sz => block(width: 100%, height: h, stroke: 0.6pt + hair, radius: 3pt, clip: true, {
  let s = 6mm
  let nx = int(sz.width / s)
  let ny = int(h / s)
  for j in range(1, ny + 1) { for i in range(1, nx + 1) { place(dx: i * s - 0.6pt, dy: j * s - 0.6pt, circle(radius: 0.6pt, fill: rgb("#B9B9C2"))) } }
}))
#let tag(t) = box(stroke: 0.6pt + hair, inset: (x: 4pt, y: 2pt), radius: 2pt, baseline: 1.5pt, text(font: sans, size: 8pt, fill: mut, t))

// ---------- 표지 (book 스킬 표지 구조) ----------
#let cover(t1: "", t2: "", sub: "", kicker: "", fields: (), guide: (), credit: none) = page(fill: ink, margin: (x: 24mm, top: 34mm, bottom: 30mm), background: none)[
  #nohead
  #if credit != none { place(bottom + center, dy: 18mm, text(font: ("Menlo", "Apple SD Gothic Neo"), size: 8pt, fill: rgb("#9A9AA4"), credit)) }
  #set text(fill: white)
  #grid(columns: (1fr,) * 4, ..palette.slice(0, 4).map(c => box(width: 100%, height: 5pt, fill: c)))
  #v(14mm)
  #if kicker != "" { text(font: sans, weight: "bold", size: 10pt, tracking: 2pt, fill: rgb("#B9B9C2"), kicker) }
  #v(6mm)
  #text(font: sans, weight: "extrabold", size: if t1.clusters().len() > 8 { 38pt } else { 52pt }, t1)
  #v(4pt)
  #text(font: sans, weight: "bold", size: 27pt, t2)
  #v(12pt)
  #text(font: sans, size: 11.5pt, fill: rgb("#B9B9C2"), sub)
  #place(bottom + left, block(width: 100%, {
    for f in fields {
      grid(columns: (28mm, 90mm), align: bottom, text(font: sans, weight: "bold", size: 12pt, f), line(length: 100%, stroke: 0.8pt + white))
      v(10mm)
    }
    v(2mm)
    set text(size: 10pt, fill: rgb("#D8D8DE"))
    for (i, g) in guide.enumerate() { block(above: 6pt, grid(columns: (16pt, 1fr), text(font: sans, weight: "bold", fill: palette.at(calc.rem(i, 4)), "0" + str(i + 1)), g)) }
  }))
]

// ---------- 앞부속: 이 책의 구성 + 목차 ----------
// 규칙: 절반 넘게 빈 앞부속 쪽을 남기지 않는다.
//  - build.py가 목차 줄 수(n)를 세어 mode를 정한다: "one"이면 한 쪽에 구성(위)+목차(아래), "two"면 두 쪽.
//  - 목차 줄 높이(rowh)와 구성 칸 높이(boxh)는 build.py가 쪽 높이에 맞춰 계산해 넘긴다.
#let howto-body(title, steps, note, boxh) = {
  text(font: sans, weight: "extrabold", size: 24pt, title)
  v(14pt)
  grid(columns: (1fr, 1fr, 1fr), column-gutter: 10pt, row-gutter: 10pt,
    ..steps.enumerate().map(((i, s)) => block(width: 100%, height: boxh, fill: tint, inset: 12pt, radius: 3pt, {
      text(font: sans, weight: "extrabold", size: 26pt, fill: palette.at(calc.rem(i, 4)), str(i + 1))
      v(4pt)
      set par(justify: false)
      text(weight: "bold", size: 11pt, s)
    })))
  if note != "" { v(12pt); block(width: 100%, stroke: (left: 2pt + accent), inset: (x: 12pt, y: 8pt), text(size: 10.5pt, note)) }
}
#let toc-body(rowh, big) = {
  text(font: sans, weight: "extrabold", size: if big { 30pt } else { 24pt }, "목차")
  v(12pt)
  context {
    let fs1 = if rowh > 12mm { 16pt } else { 14pt }
    let fs2 = if rowh > 11mm { 13pt } else { 11pt }
    for h in query(heading) {
      let pg = h.location().page()
      if h.level == 1 {
        v(6pt)
        block(width: 100%, height: rowh, fill: tint, inset: (x: 10pt), align(horizon, grid(columns: (1fr, auto), text(font: sans, weight: "extrabold", size: fs1, h.body), text(font: sans, weight: "bold", size: fs1, str(pg)))))
      } else {
        block(above: 0pt, below: 0pt, width: 100%, height: rowh, inset: (x: 10pt), stroke: (bottom: 0.4pt + hair), align(horizon, grid(columns: (1fr, auto), text(size: fs2, h.body), text(fill: mut, size: fs2 - 1pt, str(pg)))))
      }
    }
  }
}
#let FRONT-W = 210mm - 38mm
#let FRONT-H = 297mm - 44mm - 2mm
// 실제 높이를 재서 정한다: 구성 안내 아래 남는 높이로 목차 줄이 7mm 이상 나오면 한 쪽, 아니면 두 쪽(각 쪽을 채우는 높이로)
#let front-plan(title, steps, note, scale) = {
  let hs = query(heading)
  let n = calc.max(hs.len(), 1)
  let n1 = hs.filter(h => h.level == 1).len()
  let fixed = 24pt * 1.4 + 12pt + n1 * 6pt + 8pt
  let hb = if steps.len() > 0 { measure(block(width: FRONT-W, howto-body(title, steps, note, 30mm))).height + 16pt } else { 0pt }
  let one = calc.min(14mm, (FRONT-H - hb - fixed) / n) * scale
  if steps.len() == 0 or one >= 7mm { (mode: "one", rowh: calc.min(one, 14mm)) }
  else {
    let rows = calc.ceil(steps.len() / 3)
    let rest = measure(block(width: FRONT-W, howto-body(title, steps, note, 0mm))).height
    (mode: "two", rowh: calc.min(16mm, (FRONT-H - (30pt * 1.4 + 12pt + n1 * 6pt + 8pt)) / n * scale), boxh: calc.min(80mm, (FRONT-H - rest - 10pt) / rows - 10pt))
  }
}
#let front(title: "", steps: (), note: "", scale: 1.0) = {
  page[#nohead #context {
    let pl = front-plan(title, steps, note, scale)
    if pl.mode == "one" {
      if steps.len() > 0 { howto-body(title, steps, note, 30mm); v(16pt) }
      toc-body(pl.rowh, false)
    } else { howto-body(title, steps, note, pl.boxh) }
  }]
  context {
    let pl = front-plan(title, steps, note, scale)
    if pl.mode == "two" { page[#nohead #toc-body(pl.rowh, true)] }
  }
}
// 예전 이름도 그대로 쓸 수 있게 둠
#let howto(title: "", steps: (), note: "") = page[#nohead #howto-body(title, steps, note, 42mm)]
#let toc() = page[#nohead #toc-body(9mm, true)]

// ---------- 단원 속표지 (book 스킬 chapter-divider 구조) ----------
#let unit(n: "", title: "", desc: [], nav: ()) = {
  let c = palette.at(calc.rem(int(n) - 1, palette.len()))
  ucol.update(c); uno.update(n); uname.update(title)
  page(margin: 0pt)[
    #nohead
    #heading(level: 1, n + "  " + title)
    #block(width: 100%, height: 150mm, fill: c, inset: (x: 24mm, bottom: 18mm), {
      place(top + right, dy: 14mm, text(font: sans, weight: "extrabold", size: 180pt, fill: white.transparentize(70%), n))
      place(bottom + left, {
        text(font: sans, weight: "bold", size: 12pt, fill: white, n + "단원")
        v(4pt)
        text(font: sans, weight: "extrabold", size: 40pt, fill: white, title)
      })
    })
    #pad(x: 24mm, top: 16mm, {
      block(width: 90%, text(size: 12pt, desc))
      v(14mm)
      for (i, x) in nav.enumerate() {
        block(above: 0pt, below: 0pt, inset: (y: 10pt), stroke: (bottom: 0.6pt + hair),
          grid(columns: (28pt, 1fr), text(font: sans, weight: "extrabold", size: 13pt, fill: c, "0" + str(i + 1)), text(font: sans, weight: "bold", size: 12.5pt, x)))
      }
    })
  ]
}

// ---------- 본문 블록 ----------
#let sp(a, b) = context if squeeze.get() { b } else { a }
#let sub(t) = context {
  heading(level: 2, t)
  block(width: 100%, above: if squeeze.get() { 12pt } else { 22pt }, below: 14pt, sticky: true, breakable: false, {
    text(font: sans, weight: "extrabold", size: 20pt, fill: ucol.get(), t)
    v(-3pt)
    grid(columns: (40mm, 1fr), box(width: 100%, height: 3pt, fill: ucol.get()), box(width: 100%, height: 0.6pt, fill: hair))
  })
}
#let final(t) = { pagebreak(weak: true); sub(t) }
#let ch(t) = context block(above: if squeeze.get() { 9pt } else { 14pt }, below: 6pt, sticky: true, text(font: sans, weight: "extrabold", size: 12.5pt, fill: ucol.get().darken(10%), t))
#let para(c) = par(c)
#let ul(items) = context list(marker: text(fill: ucol.get(), weight: "bold", "›"), ..items)
#let ktable(h, rows) = block(breakable: false, above: 8pt, below: 12pt, width: 100%, table(columns: h.len(), stroke: none, inset: (x: 10pt, y: 8pt),
  fill: (x, y) => if y == 0 { ink } else if calc.odd(y) { tint } else { none },
  ..h.map(x => text(font: sans, weight: "bold", size: 9.5pt, fill: white, x)),
  ..rows.flatten().map(x => text(size: 10pt, x))))
#let tip(c) = block(width: 100%, inset: 11pt, above: 8pt, below: 12pt, fill: tint, radius: 3pt, text(size: 10pt, c))
#let remember(t) = block(width: 100%, above: 12pt, below: 12pt, fill: ink, inset: 12pt, radius: 3pt,
  text(font: sans, weight: "bold", size: 10.5pt, fill: white, t))
#let sec(t) = context block(above: if squeeze.get() { 10pt } else { 22pt }, below: if squeeze.get() { 6pt } else { 10pt }, sticky: true,
  grid(columns: (auto, auto), column-gutter: 8pt, align: horizon,
    box(width: 10pt, height: 10pt, fill: ucol.get()), text(font: sans, weight: "extrabold", size: 13pt, t)))
#let ox(n, t) = block(width: 100%, breakable: false, above: 5pt, below: 0pt, fill: tint, inset: (x: 10pt, y: 8pt), radius: 3pt,
  grid(columns: (22pt, 1fr, auto), column-gutter: 6pt, align: horizon,
    context text(font: sans, weight: "extrabold", size: 12pt, fill: ucol.get(), n), t,
    box(fill: white, inset: (x: 8pt, y: 4pt), radius: 2pt, text(font: sans, weight: "bold", size: 11.5pt, fill: accent, "( O / X )"))))
#let q(n, step: none, body, label: "", choices: (), ans: false) = context block(width: 100%, breakable: false, above: if squeeze.get() { 9pt } else { 16pt + roomy.get() * 8pt }, below: 6pt, {
  let c = ucol.get()
  block(below: 6pt, grid(columns: (28pt, 1fr), column-gutter: 4pt,
    box(width: 24pt, height: 22pt, stroke: 1.2pt + c, radius: 3pt, align(center + horizon, text(font: sans, weight: "extrabold", size: 11pt, fill: c, n))),
    {
      if step != none { box(fill: c, inset: (x: 5pt, y: 2pt), radius: 2pt, baseline: 1.5pt, text(font: sans, weight: "bold", size: 8.5pt, fill: white, step)); h(6pt) }
      text(weight: "bold", body); h(5pt); tag(label)
    }))
  if choices.len() > 0 { pad(left: 32pt, grid(columns: (1fr, 1fr), column-gutter: 12pt, row-gutter: 7pt, ..choices)) }
  let rm = roomy.get()
  if choices.len() > 0 and rm > 0 { v(rm * 4pt) }
  if ans and rm > 0 { v(6pt); pad(left: 32pt, { text(font: sans, weight: "bold", size: 9pt, fill: mut, "답"); v(2pt); dots(if rm == 1 { 18mm } else if rm == 2 { 30mm } else { 48mm }) }) }
  else if ans { v(6pt); pad(left: 32pt, block(width: 100%, stroke: 0.6pt + hair, radius: 3pt, inset: (x: 10pt, y: 10pt), text(font: sans, weight: "bold", fill: mut, "답"))) }
  if label.contains("서술") {
    let s3 = step != none and step.contains("3")
    let s1 = step != none and step.contains("1")
    let hh = if tight.get() { if s3 { 42mm } else if s1 { 24mm } else { 30mm } } else if s3 { 60mm } else if s1 { 42mm } else { 48mm }
    pad(left: 32pt, dots(hh))
  }
})
#let passage(g, t, ps) = context block(width: 100%, breakable: false, above: 14pt, below: 10pt, stroke: 0.8pt + ucol.get().lighten(40%), radius: 3pt, inset: if tight.get() { (x: 11pt, y: 8pt) } else { (x: 16pt, y: 13pt) }, {
  box(fill: ucol.get().lighten(85%), inset: (x: 6pt, y: 3pt), radius: 2pt, text(font: sans, weight: "bold", size: 9.5pt, fill: ucol.get().darken(20%), g + " | " + t))
  v(7pt)
  let poem = g.starts-with("시")
  set text(font: serif, size: if tight.get() { 9.8pt } else { 10.8pt })
  set par(justify: not poem, leading: if tight.get() { 0.75em } else { 0.95em }, spacing: if poem { 0.6em } else { 0.9em })
  for p in ps { if p == none { v(9pt) } else { par(p) } }
})
#let act(t, items) = context block(width: 100%, above: 18pt, below: 10pt, {
  block(sticky: true, below: 0pt, width: 100%, fill: ucol.get(), inset: (x: 12pt, y: 8pt), radius: (top: 3pt), text(font: sans, weight: "bold", size: 10.5pt, fill: white, t))
  block(width: 100%, stroke: 0.8pt + ucol.get(), inset: 12pt, above: 0pt, {
    for it in items { block(breakable: false, above: 6pt, below: 10pt, { text(weight: "bold", it); v(5pt); dots(30mm) }) }
  })
})

// ---------- 영어 교재용 블록 ----------
// 대화문: 화자 + 영어 줄, 그 아래 회색 해석
#let dialog(t, lines) = context block(width: 100%, breakable: false, above: 14pt, below: 10pt, stroke: 0.8pt + ucol.get().lighten(40%), radius: 3pt, inset: (x: 14pt, y: 11pt), {
  box(fill: ucol.get().lighten(85%), inset: (x: 6pt, y: 3pt), radius: 2pt, text(font: sans, weight: "bold", size: 9.5pt, fill: ucol.get().darken(20%), t))
  v(6pt)
  for (sp, en, ko) in lines {
    block(above: 7pt, below: 0pt, grid(columns: (58pt, 1fr), column-gutter: 6pt,
      text(font: sans, weight: "bold", size: 10pt, fill: ucol.get().darken(10%), sp),
      { text(size: 10.5pt, en); linebreak(); text(size: 9.5pt, fill: mut, ko) }))
  }
})
// 문장 분석: 번호 · (화자) · 원문 / 해석 / 구문 포인트
#let sent(n, sp, en, ko, pt) = context block(width: 100%, breakable: false, above: 0pt, below: 0pt, inset: (y: 7pt), stroke: (bottom: 0.4pt + hair),
  grid(columns: (24pt, 1fr), column-gutter: 6pt,
    box(width: 22pt, height: 18pt, fill: ucol.get().lighten(85%), radius: 3pt, align(center + horizon, text(font: sans, weight: "extrabold", size: 9.5pt, fill: ucol.get().darken(20%), n))),
    {
      if sp != "" { text(font: sans, weight: "bold", size: 9.5pt, fill: ucol.get().darken(10%), sp); h(4pt) }
      text(weight: "bold", size: 10.5pt, en)
      linebreak()
      text(size: 10pt, fill: ink.lighten(15%), ko)
      if pt != "" { linebreak(); box(fill: tint, inset: (x: 5pt, y: 2pt), radius: 2pt, text(size: 9pt, fill: mut, pt)) }
    }))
