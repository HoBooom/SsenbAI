# -*- coding: utf-8 -*-
"""Refinement gate for ml/gradient-boosting-gbdt :: churn-e2e-review.

Proven by REJECTED versions failing, not by the current draft passing.
Every count/label/value is derived from the asset HTML — never from the manuscript.
Usage: python3 gate-gradient-boosting-gbdt.py <section.json> [-v]
"""
import json,sys,re,html

VZ='/Users/hobongs/Desktop/SsenbAI/_workspace/content/ml/gradient-boosting-gbdt/visualizations/'
_raw={}
def raw(v):
    if v not in _raw: _raw[v]=open(VZ+v+'.html',encoding='utf-8').read()
    return _raw[v]
def screen(v): return re.sub(r'\s+',' ',html.unescape(raw(v)))
def btnmap(v):  # visible label -> data-s state id
    return {html.unescape(l).strip():s for s,l in
            re.findall(r'<button[^>]*data-s="([^"]*)"[^>]*>([^<]*)</button>', raw(v))}
def frametext(v,state):
    m=re.search(r'data-s="%s"><svg.*?</svg>'%re.escape(state), raw(v), re.S)
    return re.sub(r'\s+',' ',html.unescape(m.group(0))) if m else ''
def frames(v): return {s:frametext(v,s) for s in btnmap(v).values()}

def counted():
    ev=frametext('ml-09-07-evidence-chain','full-bundle')
    pf=frametext('ml-09-07-canary-rollback','promote')
    og=screen('ml-09-07-observation-gap')
    seg=og.split('허용 로 처리 입력')[1].split('금지 로 처리 입력')[0]
    n=len(re.findall(r'o:',ev))
    return {'노드':n,'구성요소':n,'해시':len(re.findall(r'sha:',ev)),
            '단계':len(re.findall(r'트래픽',pf)),
            '게이트':len(re.findall(r'>(?:통과|대기|실패)<',frametext('ml-09-07-canary-rollback','promote'))),
            '열':len(re.findall(r'기술 값 — ',seg))}
NUM={'한':1,'두':2,'세':3,'네':4,'다섯':5,'여섯':6,'일곱':7,'여덟':8,'아홉':9,'열두':12,'열':10}

def gate_value(viz,state,gatename):
    toks=re.findall(r'>([^<>]{1,40})<',frametext(viz,state))
    toks=[html.unescape(x).strip() for x in toks if x.strip()]
    for i,t in enumerate(toks):
        if t==gatename and i+1<len(toks): return toks[i+1]
    return None

ANCHORS=["라벨이 아직 없다면 운영 안정성만 판단하며 성능 승격은 보류합니다",
"호환되는 transformer·calibrator·threshold·schema·policy 전체를 이전 bundle로 되돌립니다",
"manifest와 model checksum이 다르면 확률을 비교하기 전에 배포를 거부합니다",
"PSI 변화는 조사 신호이지 recall 하락의 증거가 아닙니다",
"처음 9개월 집계이고 다음 3개월은 planning gap이며 라벨은 12개월 말입니다",
"실습의 pickle 왕복은 교육용 동등성 검사이지 장기 생산 형식 권고가 아닙니다",
"UCI 실제 24행","익명 ID, 정의가 불명확한 `Status`, `Age`와 중복되는 `Age Group`"]
PROTECTED=["리텐션 팀","되짚을 수 없다면 되돌릴 수도 없습니다",
"요청을 흘려보내되 결과는 쓰지 않는 shadow",
"새 전처리기(transformer)가 만든 특징 위에서 옛 임곗값이 돌고",
"분포는 새 캠페인이나 상류 로그 변경으로도 움직이며, 어느 쪽도 모델이 덜 맞힌다는 뜻은 아닙니다",
"연락한 캠페인이 효과를 낼 시간도 필요하므로",
"12개월 말에야 확정되고","트래픽 5%만 받는 canary",
"금지 입력에 이탈 라벨·`Status`·연령·`anonymous_id`가 놓인다",
"되돌림은 판정만이 아니라 트래픽까지 이전 bundle로 돌리는 일입니다",
"연결선의 강조와 버전 표기를 바꿉니다","여섯 해시(`sha:`)",
"세 지표의 잠금만 바꿉니다","`[잠김]`이 `라벨 준비`에서 `[사용 가능]`으로",
"보정기(calibrator)","임곗값(threshold)","배포 묶음(bundle)","계획 간격(planning gap)",
"구성 명세(manifest)","지문(checksum)","분포 이동 지표 PSI","재현율, recall",
"전처리기(transformer)","행동 정책(policy)","묶음(cohort)","`status` 열이 하나 더 붙은 요청"]

def check(path,verbose=False):
    d=json.load(open(path,encoding='utf-8')); f=[]; log=[]
    flow=d['body']['flow']
    main="".join(b['body_md'] for b in flow if b['type']!='collapse')
    for a in ANCHORS:
        if a not in main: f.append("anchor lost: "+a[:34])
    for p in PROTECTED:
        if p not in main: f.append("protected lost: "+p[:34])
    if '심의' in json.dumps(d,ensure_ascii=False): f.append("'심의' present")
    if '어디에 쓰이나요' in main or 'TL;DR' in main: f.append("old hook frame")
    if 'created_at' in main: f.append("'created_at' not on screen")
    if not d['title'].startswith('실전 사례 — '): f.append("title prefix")

    C=counted()
    for w,n in re.findall(r'(한|두|세|네|다섯|여섯|일곱|여덟|아홉|열두|열)\s*(노드|구성요소|해시|단계|게이트|열)', main):
        if NUM[w]!=C[n]: f.append(f"count '{w} {n}'={NUM[w]} but asset shows {C[n]}")

    # percentages anywhere in the main flow must exist on some screen
    allscreen=" ".join(screen(b['viz']) for b in flow if b['type']=='visual')
    for pct in re.findall(r'\d+%', main):
        if pct not in allscreen: f.append(f"'{pct}' appears on no screen")

    for b in flow:
        if b['type']!='visual': continue
        v=b['viz']; sc=screen(v); bm=btnmap(v); fr=frames(v); body=b['body_md']
        for tok in re.findall(r'`([^`]+)`',body)+re.findall(r'\d+\.\d+',body):
            if re.sub(r'\s+',' ',tok) not in sc: f.append(f"{v}: '{tok}' not on screen")
        # (1) button existence — token run before '버튼', allowing a Korean numeral/'상태'
        ran=[]
        for m in re.finditer(r'((?:`[^`]+`[·,\s]*)+)'
                             r'(?:(?:한|두|세|네|다섯|여섯|일곱|여덟|아홉|열|열두)\s*)?(?:상태\s*)?버튼', body):
            for tok in re.findall(r'`([^`]+)`',m.group(1)):
                ran.append(tok)
                if tok not in bm: f.append(f"{v}: `{tok}` is not a real button {sorted(bm)}")
        log.append((v,ran))
        if not ran: f.append(f"{v}: button-existence check never ran (no button clause)")
        # (2) state attribution — a token exclusive to one frame may only be claimed for that state
        excl={}
        for st,txt in fr.items():
            for tok in set(re.findall(r'`([^`]+)`',body)):
                if tok in bm: continue
                if re.sub(r'\s+',' ',tok) in txt: excl.setdefault(tok,set()).add(st)
        for sent in re.split(r'(?<=다)\.\s*',body):
            named={bm[t] for t in re.findall(r'`([^`]+)`',sent) if t in bm}
            if not named: continue
            # origin side of an explicit `A`에서/이/가 `B`로 change belongs to the other state
            origin={m[0] for m in re.findall(r'`([^`]+)`\s*(?:에서|이|가)\s*`([^`]+)`\s*로',sent)}
            for tok in re.findall(r'`([^`]+)`',sent):
                if tok in bm or tok in origin: continue
                owners=excl.get(tok)
                if owners and len(owners)<len(fr) and not (owners & named):
                    f.append(f"{v}: `{tok}` belongs to {sorted(owners)}, claimed for {sorted(named)}")
        # (3) gate polarity — value asserted for a named gate must match the frame
        for st_label,st in bm.items():   # anchor on real button labels, not a free run
            pat=re.escape('`'+st_label+'`')+r'[^.]{0,25}?(라벨 준비|점수|스키마\(schema\)|지연\(latency\)) 게이트[^.]{0,25}?`([^`]+)`'
            for gname,val in re.findall(pat,body):
                real=gate_value(v,st,gname)
                if real and val!=real:
                    f.append(f"{v}: {gname} gate in `{st_label}` is '{real}', body says '{val}'")
    print(f"[report] main flow = {len(main)} chars" + ("   *** EXCEEDS 4,200 — leader judgement required ***" if len(main)>4200 else ""))
    if verbose:
        print("button-existence check executed on:")
        for v,ran in log: print(f"   {v}: {ran}")
    return f

if __name__=='__main__':
    vb='-v' in sys.argv
    fails=check(sys.argv[1],vb)
    print(("FAIL " if fails else "PASS ")+sys.argv[1].split('/')[-1])
    for x in fails: print("   -",x)
    sys.exit(1 if fails else 0)
