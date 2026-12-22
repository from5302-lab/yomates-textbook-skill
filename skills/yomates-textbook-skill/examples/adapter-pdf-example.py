# 예시 변환기: 한 원본 PDF(국어 1-1 개념 문제집)의 lines.json을 blocks.json으로 바꾼 것.
# 원본마다 글자 크기·색이 다르므로 이 파일을 본떠 책마다 새로 쓴다. 글자는 바꾸지 않고, 줄바꿈으로 끊긴 곳만 잇는다.
# 사용: (lines.json이 있는 폴더에서) python3 adapter-pdf-example.py  -> ir.json(=blocks.json)
import json,re
L=json.load(open('lines.json'))
WHITE=0xffffff;INK=0x222222
CIRC='①②③④⑤'
# rows
rows=[]
for pg in range(3,40):
  ls=[l for l in L if l['p']==pg]
  ls=[l for l in ls if not (l['sp'][0]['sz']==9.0 and l['sp'][0]['c']==0)]
  ls.sort(key=lambda l:(l['sp'][0]['y0'],l['sp'][0]['x0']))
  cur=[]
  for l in ls:
    y=l['sp'][0]['y0']
    if cur and abs(cur[0]['sp'][0]['y0']-y)<4: cur.append(l)
    else:
      if cur: rows.append((pg,cur))
      cur=[l]
  if cur: rows.append((pg,cur))
def spans(row): return [s for l in sorted(row,key=lambda l:l['sp'][0]['x0']) for s in l['sp']]
def txt(sp): return ''.join(s['t'] for s in sp)
def runs(sp):
  r=[]
  for s in sp:
    b=bool(s['b'])
    if r and r[-1][1]==b: r[-1][0]+=s['t']
    else: r.append([s['t'],b])
  return r
def addruns(a,b):
  for t,bb in b:
    if a and a[-1][1]==bb: a[-1][0]+=t
    else: a.append([t,bb])
  return a
# blocks with line-joined text: list of lines (runs,x1,y0)
B=[]
def lineobj(sp,pg): return dict(r=runs(sp),x1=max(s['x1'] for s in sp),y=sp[0]['y0'],pg=pg)
JOINLOG=[]
SPACE=[]  # 줄바꿈 자리에 원래 띄어쓰기가 있던 곳: (앞 줄 끝, 다음 줄 앞) 짝을 책마다 원본과 대조해 적는다
def needsp(a,b):
  if a.endswith(' ') or b.startswith(' '): return False
  for x,y in SPACE:
    if a.endswith(x) and b.startswith(y): return True
  return False

def joinlines(lines,poem=False,R=None):
  if not lines: return []
  if R is None: R=max(max(l['x1'] for l in lines),530)
  paras=[[]];prev=None
  for l in lines:
    if prev is not None:
      t=''.join(x[0] for x in prev['r'])
      gap=l['y']-prev['y'] if l['pg']==prev['pg'] else 15
      g=R-prev['x1']
      if gap>22: paras.append('STANZA'); paras.append([])
      elif t.endswith(' '): JOINLOG.append(('SP',t[-12:],l['r'][0][0][:8]))
      elif g>=40: paras.append([])
      elif needsp(t,l['r'][0][0]):
        addruns(paras[-1],[[' ',False]]); JOINLOG.append(('ADDSP %.0f'%g,t[-12:],l['r'][0][0][:8]))
      else: JOINLOG.append(('NOSP %.0f'%g,t[-12:],l['r'][0][0][:8]))
    addruns(paras[-1],[list(x) for x in l['r']])
    prev=l
  return paras
def wrapjoin(lines,R=None):
  ps=joinlines(lines,R=R)
  return ps
i=0
mode=None
def isq(sp): return sp[0]['c']==WHITE and sp[0]['b'] and sp[0]['sz']==9.5 and sp[0]['t'].strip().isdigit()
def is_label(s): return s['sz']==8.0 and s['c']==0x555555
while i<len(rows):
  pg,row=rows[i];sp=spans(row);s0=sp[0];t=txt(sp)
  if s0['sz']==48.0:
    title=txt(spans(rows[i+1][1])); j=i+2; desc=[]
    while spans(rows[j][1])[0]['sz']==10.5: desc.append(lineobj(spans(rows[j][1]),pg)); j+=1
    nav=[s['t'] for s in spans(rows[j][1])]
    B.append(dict(k='unit',n=t,title=title,desc=joinlines(desc),nav=nav,color=hex(spans(rows[j][1])[0]['c'])));i=j+1;continue
  if s0['sz']==14.0:
    B.append(dict(k='sub' if t!='대단원 마무리 체크' else 'final',t=t));mode='concept';i+=1;continue
  if s0['sz']==11.0 and t[0] in CIRC:
    B.append(dict(k='ch',t=t));i+=1
    # body
    lines=[];kind='p'
    while i<len(rows):
      sp2=spans(rows[i][1]);a=sp2[0]
      if a['sz']==10.0 and a['c']==INK:
        lines.append(lineobj(sp2,rows[i][0]));
        if a['x0']>64: kind='ul'
        i+=1
      else: break
    if lines:
      if kind=='ul': B.append(dict(k='ul',items=[l['r'] for l in lines]))
      else:
        for p in joinlines(lines): B.append(dict(k='p',r=p))
    continue
  if s0['sz']==9.5 and s0['c']==WHITE and not s0['t'].strip().isdigit():
    head=[s['t'] for s in sp];xs=[s['x0'] for s in sp];i+=1;body=[]
    while i<len(rows):
      sp2=spans(rows[i][1])
      if sp2[0]['sz']==9.5 and sp2[0]['c']==INK and len(sp2)>=2 and not txt(sp2).startswith(('비유를','새말을')):
        body.append([s['t'] for s in sp2]);i+=1
      else: break
    B.append(dict(k='table',head=head,rows=body));continue
  if s0['sz']==9.5 and s0['c']==INK:
    lines=[]
    while i<len(rows) and spans(rows[i][1])[0]['sz']==9.5 and spans(rows[i][1])[0]['c']==INK:
      lines.append(lineobj(spans(rows[i][1]),rows[i][0]));i+=1
    B.append(dict(k='tip',ps=joinlines(lines)));continue
  if s0['c']==WHITE and t.startswith('꼭 기억'):
    B.append(dict(k='remember',t=t));i+=1;continue
  if s0['c']==WHITE and s0['sz']==10.0:
    B.append(dict(k='sec',t=t));mode=t;i+=1;continue
  if s0['sz']==10.0 and s0['b'] and s0['c'] not in (INK,WHITE) and t.startswith('교과서 작품 연결 활동'):
    i+=1
    while spans(rows[i][1])[0]['c']==s0['c'] and spans(rows[i][1])[0]['b'] and spans(rows[i][1])[0]['sz']==10.0:
      nt=txt(spans(rows[i][1])); t+=(' ' if needsp(t,nt) else '')+nt;i+=1
    items=[]
    while i<len(rows):
      sp2=spans(rows[i][1])
      if sp2[0]['sz']==10.0 and sp2[0]['c']==INK and re.match(r'\d\.',txt(sp2)):
        items.append(txt(sp2));i+=1
      else: break
    B.append(dict(k='act',t=t,items=items));continue
  if s0['sz']==10.0 and s0['b'] and s0['c'] not in (INK,WHITE) and ' | ' in t:
    i+=1;lines=[]
    while i<len(rows):
      sp2=spans(rows[i][1])
      if sp2[0]['sz']==10.0 and sp2[0]['c']==INK: lines.append(lineobj(sp2,rows[i][0]));i+=1
      else: break
    B.append(dict(k='passage',t=t,title_runs=runs(sp),ps=joinlines(lines)));continue
  if isq(sp):
    num=s0['t'].strip();rest=sp[1:]
    if rest and rest[-1]['t'].strip()=='( O / X )':
      B.append(dict(k='ox',n=num,t=txt(rest[:-1])));i+=1;continue
    step=None
    if rest and rest[0]['sz']==8.5: step=rest[0]['t'];rest=rest[1:]
    qr=[];label=''
    for s in rest:
      if is_label(s): label+=s['t']
      else: addruns(qr,[[s['t'],bool(s['b'])]])
    i+=1;choices=[];ans=False
    while i<len(rows):
      sp2=spans(rows[i][1]);a=sp2[0]
      if isq(sp2): break
      if any(is_label(s) for s in sp2) and not (a['sz']==10.0 and a['t'][0] in CIRC):
        for s in sp2:
          if is_label(s): label+=s['t']
          else:
            pt=''.join(x[0] for x in qr)
            if needsp(pt,s['t']): addruns(qr,[[' ',False]])
            JOINLOG.append(('QL',pt[-10:],s['t'][:8]))
            addruns(qr,[[s['t'],bool(s['b'])]])
        i+=1
      elif a['sz']==10.0 and a['c']==INK and a['b'] and not choices:
        pt=''.join(x[0] for x in qr); nr=runs(sp2)
        if needsp(pt,nr[0][0]): addruns(qr,[[' ',False]])
        JOINLOG.append(('Q',pt[-10:],nr[0][0][:8]))
        addruns(qr,nr);i+=1
      elif a['sz']==10.0 and a['c']==INK and a['t'][0] in CIRC and not a['b']:
        choices.append(txt(sp2));i+=1
      elif a['c']==0x777777: ans=True;i+=1
      else: break
    B.append(dict(k='q',n=num,step=step,r=qr,label=label,choices=choices,ans=ans,mode=mode));continue
  print('UNHANDLED',pg,repr(t[:60]),s0['sz'],hex(s0['c']));i+=1
[print(*x) for x in JOINLOG]
json.dump(B,open('ir.json','w'),ensure_ascii=False,indent=0)
import collections;print(collections.Counter(b['k'] for b in B))
