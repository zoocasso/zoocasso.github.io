# draws the wide moving diagrams and small figures of the work and research pages in three languages (12/22, en/ja 12/24)
# the Korean words sit in the drawings below; fig_words.json holds [English, Japanese] for each of them
import re, sys, math, json
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
WORDS = json.loads((ROOT / 'tools/fig_words.json').read_text(encoding='utf-8')); LANG = 'ko'
def tr(s): return s if LANG == 'ko' or not re.search('[가-힣]', s) else WORDS[s][LANG == 'ja']
def by(ko, en, ja): return dict(ko=ko, en=en, ja=ja)[LANG]

def r(v): return f'{v:.3f}'.rstrip('0').rstrip('.')
def T(x, y, s, cls='t'): return f'<text class="{cls}" x="{r(x)}" y="{r(y)}">{tr(s)}</text>'
def box(x, y, w, h, cls='bx', rx=0): return f'<rect class="{cls}" x="{r(x)}" y="{r(y)}" width="{r(w)}" height="{r(h)}"' + (f' rx="{rx}"' if rx else '') + '/>'
def P(d, cls='gl', i=''): return f'<path class="{cls}" d="{d.replace(" M", "M")}"' + (f' id="{i}"' if i else '') + '/>'

def anim(attr, wins, on, off, dur):
    """attr is `on` inside each (start, end) part of the cycle (0..1), `off` elsewhere"""
    kt, v, m = [0], [off], []
    for s, e in sorted(wins):
        s, e = max(s, .001), min(e, .997)
        if m and s <= m[-1][1] + .003: m[-1] = (m[-1][0], max(m[-1][1], e))
        else: m.append((s, e))
    for s, e in m: kt += [s, s + .001, e, e + .001]; v += [off, on, on, off]
    kt.append(1); v.append(off)
    return f'<animate attributeName="{attr}" dur="{r(dur)}s" repeatCount="indefinite" keyTimes="{";".join(r(k) for k in kt)}" values="{";".join(str(x) for x in v)}"/>'
def show(body, wins, dur, off=0): return f'<g opacity="{off}">{body}{anim("opacity", wins, 1, off, dur)}</g>'
def tok(path, a, b, dur, cls='tok', stop=1, hold=0, sq=False):
    el = '<rect x="-6" y="-4.5" width="12" height="9" rx="1.5" ' if sq else '<circle r="5" '
    return (el + f'class="{cls}" opacity="0"><animateMotion dur="{r(dur)}s" repeatCount="indefinite" calcMode="linear" keyPoints="0;0;{r(stop)};{r(stop)}" keyTimes="0;{r(a)};{r(b)};1"><mpath href="#{path}"/></animateMotion>'
            + anim('opacity', [(a, b + hold)], 1, 0, dur) + ('</rect>' if sq else '</circle>'))
def mv(x, y, *body): return f'<g class="mv" style="--x:{r(x)}px;--y:{r(y)}px">{"".join(body)}</g>'   # moves here on phones (lb.js switches the frame)
def wd(*body): return f'<g class="wd">{"".join(body)}</g>'                                                     # wide layout only
def down(*pts): return f'<g class="dn">{"".join(P(f"M{r(x)},{r(a)}V{r(b)}", "wire") for x, a, b in pts)}</g>'      # phone layout only: the lines between stacked parts
def svg(w, h, still, aria, body, cls='sys wide', phone=''):
    return f'<svg class="{cls}" viewBox="0 0 {w} {h}"' + (f' data-phone="0 0 {phone}"' if phone else '') + f' role="img" aria-label="{tr(aria)}" data-still="{r(still)}">{body}</svg>'
def person(x, y, k=1.0): return P(f'M{r(x-9*k)},{r(y+17*k)} c0,{r(-13*k)} {r(18*k)},{r(-13*k)} {r(18*k)},0') + f'<circle class="gl" cx="{r(x)}" cy="{r(y-1*k)}" r="{r(5.5*k)}"/>'
def photo(x, y, w, h): return box(x, y, w, h, 'ph') + P(f'M{r(x+4)},{r(y+h-4)} l{r(w*.24)},{r(-h*.42)} l{r(w*.17)},{r(h*.24)} l{r(w*.13)},{r(-h*.17)} l{r(w*.22)},{r(h*.35)}', 'gl me')
def cyl(x, y, w, h): return f'<path class="gl solid" d="M{x-w},{y-h} v{2*h} a{w},{r(w*.34)} 0 0 0 {2*w},0 v{-2*h}"/><ellipse class="gl solid" cx="{x}" cy="{y-h}" rx="{w}" ry="{r(w*.34)}"/>'

# ------------------------------------------------ 1. Hitachi: cameras -> one program -> dataset
def hitachi():
    D, S = 14.4, 3.6                      # one shot = 3.6 s, four shots fill the dataset
    b = []
    for i, y in enumerate((62, 116, 170)):
        b += [P(f'M66,{y+18} C170,{y+18} 170,178 262,178', 'wire', f'h{i}')]
        b += [box(0, y, 66, 36, rx=4), box(10, y - 7, 18, 7, rx=1), f'<circle class="gl" cx="33" cy="{y+18}" r="11"/><circle class="gl" cx="33" cy="{y+18}" r="4.5"/>']
        b += [''.join(tok(f'h{i}', (k * S + .1) / D, (k * S + .95) / D, D, sq=True) for k in range(4))]
    b += [T(0, 236, '머신비전 카메라 여러 대'), T(0, 257, 'USB3', 's')]
    b += [box(1, 292, 30, 38), P('M8,303 h16 M8,311 h16 M8,319 h9'), T(46, 308, '샘플과 기준 판정'), T(46, 328, '학습 데이터의 정답', 's'), P(f'M{by(182, 206, 200)},311 C{by(222, 238, 234)},311 214,262 262,262', 'wire', 'h9')]
    # program window
    b += [T(262, 26, '제가 만든 프로그램', 'tag'), box(262, 40, 768, 310, 'mine fillw'), box(262, 40, 768, 36, 'bar2'), box(262, 40, 768, 310, 'mine'),
          ''.join(f'<circle class="dot" cx="{x}" cy="58" r="4.5"/>' for x in (280, 295, 310)), T(330, 63, '실행 파일 하나 · PyQt 화면', 'lbl hi')]
    b += [person(676, 14), T(696, 26, '<tspan class="b">쓰는 사람</tspan>&#160;&#160;비개발자 연구원 · 네덜란드 현지 히타치 담당자', 'lbl hi')]
    X = (284, 536, 788); w = 220
    txt = (('카메라 제어 · 촬영', '권장 SDK(PySpin)로 여러 대를', '같은 조건에서 촬영'), ('측정 · 해석', '촬영 결과에서', '필요한 값을 추출'), ('데이터셋 전처리', '정제해', '학습용 형태로 정리'))
    for i, (x, t) in enumerate(zip(X, txt)):
        b += [box(x, 98, w, 230, 'row'), box(x, 98, w, 118, 'pic')]
        wins = [((k * S + 1.0 + i * .75) / D, (k * S + 1.75 + i * .75) / D) for k in range(4)]
        b += [show(box(x, 98, w, 230, 'act'), wins, D)]
        b += [T(x + 16, 246, str(i + 1), 'tag'), T(x + 32, 246, t[0]), T(x + 16, 272, t[1], 's'), T(x + 16, 292, t[2], 's')]
        if i: b += [T(x - 16, 162, '→', 'arr c')]
    # 1 viewfinder and three frames, 2 guides on a plain shape, 3 tidy rows
    b += [P('M334,126 v-10 h10 M444,126 v-10 h-10 M334,160 v10 h10 M444,160 v10 h-10'), '<circle class="gl" cx="389" cy="143" r="13"/>']
    b += [box(334 + 38 * k, 182, 34, 22, 'bx') + show(photo(334 + 38 * k, 182, 34, 22), [((s * S + 1.0 + .12 * k) / D, (s * S + 3.5) / D) for s in range(4)], D, .12) for k in range(3)]
    b += [box(604, 128, 84, 52, 'bx', 8), P('M604,192 h84 M604,188 v8 M688,188 v8 M698,128 v52 M694,128 h8 M694,180 h8', 'gl me'), P('M646,116 v76 M594,154 h104', 'guide')]
    for k in range(3):
        y = 118 + 27 * k
        b += [box(828, y, 26, 19), P(f'M866,{y+6} h64 M866,{y+13} h44'), P(f'M946,{y+9} l4,5 l8,-10', 'gl me')]
    # dataset
    b += [P('M1030,178 L1084,178', 'wire', 'h8')]
    b += [''.join(tok('h8', (k * S + 3.2) / D, (k * S + 3.55) / D, D, sq=True) for k in range(4))]
    b += [T(1096, 92, '학습용 데이터셋')]
    for k in range(4):
        for j in range(5):
            x, y = 1096 + 47 * j, 110 + 38 * k
            b += [box(x, y, 40, 31), show(photo(x, y, 40, 22) + P(f'M{x+5},{y+26.5} h16', 'ln'), [((k * S + 3.55 + .06 * j) / D, .995)], D, .1)]
    b += [T(1096, 288, '샘플 이미지와', 's'), T(1096, 308, '기준 판정을 묶은 것', 's')]
    return svg(1328, 352, 13.0, '카메라 여러 대의 사진과 기준 판정이 제가 만든 실행 파일 하나로 들어가, 촬영과 측정·해석과 전처리를 차례로 거쳐 학습용 데이터셋으로 쌓입니다', ''.join(b))

def hitachi_swap():
    D, S = 11.0, 3.2
    b = []; q = []; z = [box(0, 92, 132, 56), T(66, 125, '같은 입력', 't c')]
    w = [P('M132,120 C176,120 170,58 214,58', 'wire', 's0'), P('M132,120 C176,120 170,182 214,182', 'wire', 's1')]
    for lane, (y, name) in enumerate(((58, '기존 코드'), (182, '새 코드'))):
        b += [box(214, y - 44, 470, 88, 'bx' if lane == 0 else 'mine fillw'), T(234, y + 5, name, 't' if lane == 0 else 't me')]
        for k in range(3):
            x = 336 + 114 * k
            b += [box(x, y - 26, 100, 52, 'row'), T(x + 50, y + 5, f'{k+1}단계', 't v c')]
            b += [show(box(x, y - 26, 100, 52, 'act'), [((k * S + .3) / D, (k * S + 2.2) / D)], D)]
            if lane == 0: b += [show(box(x, y - 26, 100, 52, 'off') + T(x + 50, y + 5, '교체됨', 'lbl c'), [((k * S + 2.6) / D, .99)], D)]
            else: b += [show(box(x, y - 26, 100, 52, 'sqf') + T(x + 50, y + 5, f'{k+1}단계', 't inv c'), [((k * S + 2.6) / D, .99)], D)]
    w += [P('M684,58 C730,58 720,120 760,120', 'wire', 's2'), P('M684,182 C730,182 720,120 760,120', 'wire', 's3')]
    for k in range(3):
        w += [tok(p, (k * S + .1) / D, (k * S + .5) / D, D) for p in ('s0', 's1')] + [tok(p, (k * S + 1.4) / D, (k * S + 1.9) / D, D) for p in ('s2', 's3')]
    q += ['<circle class="nd" cx="790" cy="120" r="29"/>', T(790, 128, '=', 'eq c'), show('<circle class="act" cx="790" cy="120" r="29"/>', [((k * S + 1.9) / D, (k * S + 2.8) / D) for k in range(3)], D), T(790, 176, '값 비교', 't c')]
    q += [P('M819,120 L862,120', 'wire', 's4'), box(864, 92, 136, 56, 'bx hiL'), show(box(864, 92, 136, 56, 'act'), [((k * S + 2.5) / D, (k * S + 3.1) / D) for k in range(3)], D), T(932, 125, '맞으면 교체', 't c')]
    return svg(1000, 240, 6.0, '같은 입력을 기존 코드와 새 코드에 넣어 값을 비교하고, 맞으면 한 단계씩 새 코드로 바꿨습니다',
               down((236, 57, 90), (236, 178, 214), (236, 302, 334)) + wd(*w) + mv(170, -91, *z) + mv(-213, 76, *b) + mv(-554, 244, *q), phone='472 424')

# ------------------------------------------------ 2. KISTI
def kisti():
    D = 6.0
    b = [P('M206,124 C246,124 236,122 280,122 L1130,122', 'wire', 'k0'), P('M206,264 C250,264 226,122 280,122 L1130,122', 'wire', 'k1')]
    b += [tok(('k0', 'k1')[k % 2], (k * .62) / D, (k * .62 + 2.0) / D, D) for k in range(6)]
    for y, t, s, g in ((82, '공공 조달 데이터', ('조달청 공공데이터 API', '나라장터'), 0), (222, '쇼핑몰', ('다나와', '아마존'), 1)):
        b += [box(0, y, 206, 88, 'bx dash'), T(18, y + 28, t), T(18, y + 52, s[0], 's'), T(18, y + 71, s[1], 's')]
    b += [T(256, 26, '제가 맡은 범위 · 회사 쪽 데이터 엔지니어', 'tag'), box(256, 40, 816, 286, 'mine')]
    X = [272 + 202 * k for k in range(4)]; w = 178
    txt = (('수집', '크롤러 · API 수집기', '출처마다 수집기를', '따로 만들어 정기 실행'), ('적재', '중앙 MySQL', '형식이 다른 데이터를', '한곳에 정리'), ('분석', '분석 모델 3개', '직접 개발', ''), ('서빙', 'FastAPI · 관리 화면', '필터, 모델 순차 실행,', '엑셀 다운로드'))
    for x, t in zip(X, txt):
        b += [box(x, 56, w, 254, 'bx'), box(x + .75, 56.75, w - 1.5, 130, 'pic'), T(x + 16, 214, t[0], 'tag'), T(x + 16, 240, t[1]), T(x + 16, 266, t[2], 's'), T(x + 16, 286, t[3], 's')]
    x = X[0]                                                     # pages dropping into one tray
    for k in range(3):
        px = x + 29 + 44 * k
        b += [box(px, 78, 32, 40, 'bx'), P(f'M{px+7},88 h18 M{px+7},96 h18 M{px+7},104 h11'), show(box(px, 78, 32, 40, 'act'), [((k * 2 + .2) / D, (k * 2 + 1.8) / D)], D)]
    b += [P(f'M{x+89},126 v22 m-7,-7 l7,7 l7,-7', 'gl me'), P(f'M{x+29},152 v12 h120 v-12')]
    x = X[1] + w / 2                                             # one database, filling
    b += [cyl(r(x) if 0 else int(x), 124, 40, 32)] + [show(P(f'M{int(x)-40},{136+0-15*k} a40,13.6 0 0 0 80,0', 'gl me'), [((k * 1.2 + .8) / D, .99)], D, .15) for k in range(3)]
    x = X[2]                                                     # the three models, lit in turn
    for k, n in enumerate(('과제–기업 키워드', '가격대별 상품 군집', '리뷰 품질 키워드')):
        b += [box(x + 16, 74 + 34 * k, w - 32, 27, 'row'), show(box(x + 16, 74 + 34 * k, w - 32, 27, 'act'), [((k * 2 + .2) / D, (k * 2 + 1.9) / D)], D), T(x + w / 2, 92 + 34 * k, n, 'lbl hi c')]
    x = X[3] - 6                                                 # the admin screen
    b += [box(x + 28, 76, 134, 94, 'bx', 3), box(x + 28, 76, 134, 16, 'bar2'), ''.join(f'<circle class="dot" cx="{x+37+8*k}" cy="84" r="2.5"/>' for k in range(3)),
          box(x + 38, 100, 52, 9, 'bar2'), ''.join(P(f'M{x+38},{121+12*k} h84') for k in range(4)), P(f'M{x+142},116 v26 m-7,-7 l7,7 l7,-7 M{x+133},152 h18', 'gl me')]
    b += [box(1132, 78, 196, 154, 'bx'), person(1161, 108, 1.15), person(1191, 108, 1.15), person(1221, 108, 1.15), T(1150, 164, 'KISTI 연구진'), T(1150, 190, '정기 기술 회의에서', 's'), T(1150, 210, '결과를 직접 발표', 's')]
    return svg(1328, 328, 1.4, '공공 조달 데이터와 쇼핑몰 데이터를 수집해 중앙 MySQL에 쌓고, 분석 모델 3개와 FastAPI 서비스를 거쳐 KISTI 연구진이 씁니다. 수집부터 서빙까지가 제가 맡은 범위입니다', ''.join(b))

def model_link():
    b = [T(0, 16, '과제', 'lbl'), T(155, 16, '키워드', 'lbl c'), T(310, 16, '기업', 'lbl e')]
    L = [(0, 0), (0, 1), (1, 1), (2, 1), (2, 2), (3, 2)]; R = [(0, 0), (0, 1), (1, 1), (1, 2), (2, 3), (2, 2)]
    yk, yb = lambda k: 58 + 42 * k, lambda k: 40 + 34 * k
    b += [P(f'M64,{yb(a)} C95,{yb(a)} 95,{yk(k)} 126,{yk(k)}', 'wire' + (' hot' if k == 1 else '')) for a, k in L] + [P(f'M184,{yk(k)} C215,{yk(k)} 215,{yb(c)} 246,{yb(c)}', 'wire' + (' hot' if k == 1 else '')) for k, c in R]
    for k in range(4): b += [box(0, yb(k) - 12, 64, 24), P(f'M10,{yb(k)-3} h36 M10,{yb(k)+4} h24'), box(246, yb(k) - 12, 64, 24), P(f'M256,{yb(k)+6} v-12 h12 v12 M268,{yb(k)-1} h10 v7')]
    for k in range(3): b += [box(126, yk(k) - 13, 58, 26, 'bx hiL' if k == 1 else 'bx', 13), P(f'M142,{yk(k)} h26', 'gl me' if k == 1 else 'gl')]
    return svg(310, 168, 0, '그림: 과제와 기업이 같은 키워드로 이어집니다', ''.join(b), 'sys fig')

def model_cluster():
    import random; g = random.Random(7); b = [P('M14,8 V146 H306', 'axis'), T(306, 164, '가격', 'lbl e')]
    for (cx, cy, rx, ry, n, c) in ((66, 104, 34, 22, 12, 'p1'), (158, 70, 36, 26, 13, 'p2'), (252, 44, 34, 20, 9, 'p3')):
        b += [f'<ellipse class="ring {c}" cx="{cx}" cy="{cy}" rx="{rx+10}" ry="{ry+10}"/>']
        for _ in range(n):
            a, q = g.random() * 2 * math.pi, math.sqrt(g.random()); b += [f'<circle class="{c}" cx="{r(cx+rx*q*math.cos(a))}" cy="{r(cy+ry*q*math.sin(a))}" r="4"/>']
    return svg(310, 168, 0, '그림: 상품이 가격대별로 세 무리로 묶입니다', ''.join(b), 'sys fig')

def model_review():
    b = []
    for k, (seg, y) in enumerate((((('조용해서', 1), (' 밤에도 써요', 0)), 30), ((('배터리가', 1), (' 오래가요', 0)), 64), ((('무게가', 1), (' 조금 아쉬워요', 0)), 98))):
        b += [box(0, y - 20, 188, 27), T(10, y - 1.5, ''.join(f'<tspan class="hot">{w}</tspan>' if hot else w for w, hot in seg), 'lbl hi')]
        b += [P(f'M190,{y-6} H224', 'wire hot'), box(226, y - 20, 84, 27, 'bx hiL', 13), T(268, y - 1, ('소음', '배터리', '무게')[k], 'tag c')]
    b += [T(0, 146, '매일 도는 배치로 갱신', 'lbl')]
    return svg(310, 168, 0, '예시 그림: 리뷰 문장에서 소음, 배터리, 무게 같은 품질 키워드를 뽑습니다', ''.join(b), 'sys fig')

# ------------------------------------------------ 3. genomics: one variant row, four public sources
def genomics():
    D = 10.0; F = 150; b = []
    C = (('dbSNP', '위치 · 염기로 연결', '변이 ID', ('rs20541',), 1), ('GWAS Catalog', '변이 ID로 연결', '질병 · 형질', ('천식 (Asthma)', '→ 위험도 점수'), 0), ('1000 Genomes', '위치 · 염기로 연결', '집단별 빈도', ('26개 집단별',), 0), ('UniProt', '변이 ID로 연결', '유전자 · 아미노산 변화', ('IL13', 'p.Gln144Arg'), 1))
    b += [box(0, F + 10, 196, 96, 'bx dash'), T(18, F + 40, '사용자 유전체 파일'), T(18, F + 65, 'VCF · 칩', 's'), T(18, F + 85, '시퀀싱 원본(FASTQ)', 's'), P(f'M196,{F+58} L246,{F+58}', 'wire', 'b0'), tok('b0', .01, .05, D)]
    b += [T(248, F - 14, '제가 만든 부분', 'tag'), box(248, F, 862, 116, 'mine fillw'), box(248, F, 862, 34, 'bar2'), T(264, F + 22, '위치 · 염기', 'lbl hi'), T(264, F + 66, '파일의', 't v dim'), T(264, F + 88, '변이 한 줄', 't v dim')]
    for k, (n, key, col, val, mono) in enumerate(C):
        x = 390 + 180 * k; a = .08 + .2 * k; cx = x + 80
        b += [box(x, 4, 160, 66), T(x + 14, 30, n), T(x + 14, 52, key, 's'), show(box(x, 4, 160, 66, 'act'), [(a, a + .16)], D), P(f'M{cx},70 V{F}', 'wire', f'b{k+1}'), tok(f'b{k+1}', a + .01, a + .06, D)]
        b += [P(f'M{x},{F} V{F+116}', 'sep'), T(x + 14, F + 22, col, 'lbl hi'), show(''.join(T(x + 14, F + (66 if len(val) > 1 else 77) + 22 * i, v, 't v' + (' mono' if mono else '') + (' me' if '→' in v else '')) for i, v in enumerate(val)), [(a + .06, .985)], D)]
    b += [box(248, F, 862, 116, 'mine'), T(0, 30, '공개 데이터 네 곳', 't'), T(0, 52, '차례로 연결', 's'), P(f'M{by(150, 190, 150)},37 H376', 'guide')]
    b += [P(f'M1110,{F+58} L1160,{F+58}', 'wire', 'b9'), tok('b9', .84, .88, D)]
    y = F - 18
    b += [box(1162, y, 166, 152, 'mine fillw', 3), box(1162, y, 166, 24, 'bar2'), box(1162, y, 166, 152, 'mine', 3), ''.join(f'<circle class="dot" cx="{1174+10*k}" cy="{y+12}" r="3.2"/>' for k in range(3)), T(1212, y + 17, '리포트 화면', 'lbl hi')]
    b += [T(1178, y + 54 + 26 * k, t, 't v') for k, t in enumerate(('질병별 위험도', '근거 논문', '의약품 · 한약재'))] + [show(box(1162, y, 166, 152, 'act', 3), [(.88, .985)], D), T(1178, y + 134, '내부 IP로만 접근', 's')]
    return svg(1328, 286, 9.4, '사용자 파일의 변이 한 줄에 dbSNP의 변이 ID rs20541, GWAS Catalog의 천식과 위험도 점수, 1000 Genomes의 26개 집단별 빈도, UniProt의 유전자 IL13과 아미노산 변화 p.Gln144Arg가 차례로 붙어 리포트가 됩니다', ''.join(b))

# ------------------------------------------------ 4. game server: the path and the traffic of an update day
def game():
    D = 10.0; Y = 118
    N = ((62, '', '게임 클라이언트', '곡마다 차트 8개의', '플레이 횟수를 보냄'), (468, '앞단', 'Cloudflare', '프록시 · WAF', '서버 앞에서 요청을 거름'), (832, 'API 서버', 'FastAPI', 'Docker · AWS EC2', '기록을 검사하고 저장'), (1186, '저장', 'MySQL', 'AWS RDS', '기기 · 곡 · 차트별 기록'))
    b = [T(326, 26, '제가 만들고 운영한 부분', 'tag'), box(326, 40, 1002, 232, 'mine fillw'), P(f'M62,{Y} H1186', 'wire', 'g0')]
    quiet = [.02, .10, .18, .76, .84, .92]; rush = [.30 + .0135 * k for k in range(24)]; bad = [.34, .39, .43, .47, .52, .56]
    b += [tok('g0', a, a + .14, D) for a in quiet + rush if a + .14 < .995]
    stop = (468 - 40 - 62) / (1186 - 62)
    b += [tok('g0', a, a + .14 * stop, D, 'tok bad', stop, .03) for a in bad]
    for k, (x, tag, t, s1, s2) in enumerate(N):
        b += [f'<circle class="nd" cx="{x}" cy="{Y}" r="36"/>']
        b += [(T(x, 184, tag, 'tag c') if tag else ''), T(x, 208 if k else 186, t, 't c'), T(x, 232 if k else 210, s1, 's c'), T(x, 252 if k else 230, s2, 's c')]
    b += [P(f'M54,{Y-14} L76,{Y} L54,{Y+14} z'), P(f'M468,{Y-18} l15,6 v9 c0,10 -7,17 -15,20 c-8,-3 -15,-10 -15,-20 v-9 z'), T(832, Y + 7, '{ }', 'gl-t c'), cyl(1186, Y + 1, 17, 11)]
    b += [T(468, 70, '일부 요청은 여기서 차단', 'lbl c')]
    # traffic
    cv = 'M0,412 L330,408 C400,406 420,328 480,328 C545,328 565,400 640,406 L1328,412'
    b += [P(cv + ' V426 H0 Z', 'area'), P(cv, 'curve', 'g1'), P('M0,426 H1328', 'sep'), T(0, 344, '접속량', 'lbl hi'), T(0, 364, '모양만 나타낸 그림', 's'), T(480, 312, '업데이트 날', 't c')]
    b += [f'<circle r="6" class="head"><animateMotion dur="{r(D)}s" repeatCount="indefinite" calcMode="linear" keyPoints="0;.25;.5;1" keyTimes="0;.28;.66;1"><mpath href="#g1"/></animateMotion></circle>']
    return svg(1328, 428, 4.6, '게임 클라이언트가 보낸 플레이 기록이 Cloudflare, FastAPI, MySQL을 거쳐 저장됩니다. 업데이트 날에는 접속이 몰리고 일부 요청은 Cloudflare에서 차단됩니다', ''.join(b))

def crowd():
    b = [f'<circle class="p1" cx="{7+13.5*(k%15):g}" cy="{7+13.5*(k//15):g}" r="4.2"/>' for k in range(60)]
    return svg(203, 55, 0, '동시 요청 60개가 모두 응답을 받은 그림', ''.join(b), 'sys fig')

# ------------------------------------------------ 5. research: the pixel rearrangement of RIM and iRIM (view u = pixel u of every lens)
N, V, C = 10, 3, 10                                    # lenses per side, directions per side, pixel size
def scene(x, y, u, v):                                 # a near ball that moves with the direction, a far block that stays
    if (x - 6.1 - .9 * (u - 1)) ** 2 + (y - 6 - .9 * (v - 1)) ** 2 < 6.6: return 'p1'
    return 'p2' if 1 <= x <= 4 and 1 <= y <= 3 else 'px'
def runs(cells, w):                                    # {class: [(x, y)]} -> one path a class, joining neighbours
    out = []
    for c, pts in cells.items():
        d, last = [], None
        for x, y in sorted(pts, key=lambda q: (q[1], q[0])):
            if last and last[1] == y and last[0] + last[2] == x: last[2] += w
            else: last = [x, y, w]; d.append(last)
        out.append(P(''.join(f'M{r(a)},{r(b)}h{r(k)}v{w}h{-k}z' for a, b, k in d), c))
    return ''.join(out)
def group(cells): 
    g = {}
    for c, x, y in cells: g.setdefault(c, []).append((x, y))
    return runs(g, C)
def lens_side(x0, y0, u, v): return group([(scene(i, j, u, v), x0 + i * (V * C + 3) + u * C, y0 + j * (V * C + 3) + v * C) for i in range(N) for j in range(N)])
def view_side(x0, y0, u, v): return group([(scene(i, j, u, v), x0 + u * (N * C + 13.5) + i * C, y0 + v * (N * C + 13.5) + j * C) for i in range(N) for j in range(N)])
def fade(body, a, dur, low): return f'<g opacity="{low}">{body}{anim("opacity", [(a, .97)], 1, low, dur)}</g>'
def rearrange(inverse):
    D, S, Y, Z = 12.0, 1.0, 44, 56; W = N * (V * C + 3) - 3; R0 = 1328 - W; L0 = 664 - 1.5 * Z; M = Y + W / 2 - 12; A = []; B = []; b = []; w = []
    w += [P(f'M{W},{r(M)} H{r(L0)}', 'wire', 'r1'), P(f'M{r(L0+3*Z)},{r(M)} H{R0}', 'wire', 'r2')]
    b += [box(L0, M - 1.5 * Z, 3 * Z, 3 * Z, 'bx fillw')]
    for k in range(V * V):
        u, v = k % V, k // V; a, e = (k * S + .15) / D, (k * S + 1.1) / D
        src, dst = (view_side(0, Y, u, v), lens_side(R0, Y, u, v)) if inverse else (lens_side(0, Y, u, v), view_side(R0, Y, u, v))
        A += [f'<g opacity=".3">{src}{anim("opacity", [(a, e), (9.6 * S / D, .97)], 1, .3, D)}</g>']; B += [fade(dst, (k * S + .8) / D, D, .1)]
        cell = box(L0 + Z * u, M + Z * (v - 1.5), Z, Z, 'sqf')
        b += [f'<g opacity="0">{cell}{anim("opacity", [(a, .97)] if inverse else [(a, e), (9.6 * S / D, .97)], .9, 0, D)}</g>']
        w += [tok('r1', a, a + .4 / D, D, sq=True), tok('r2', a + .4 / D, a + .8 / D, D, sq=True)]
    b += [P(''.join(f'M{r(L0+Z*k)},{r(M-1.5*Z)}v{3*Z}M{r(L0)},{r(M+Z*(k-1.5))}h{3*Z}' for k in (1, 2)), 'gap'), box(L0, M - 1.5 * Z, 3 * Z, 3 * Z, 'mine')]
    t = (('카메라 여러 대의 사진', '위치마다 한 장', '가상의 렌즈 배열 영상', '3D 디스플레이용', '사진 한 장이', '렌즈마다 한 칸씩 채움', '모든 방향이 빠짐없이 담김') if inverse else
         ('렌즈 배열 사진', '렌즈마다 작은 그림', '방향별 사진', '화소 수는 그대로', '렌즈마다 같은 자리의 화소를 모아', '방향 하나의 사진으로', '버리거나 겹치는 화소 없이 1:1'))
    t = [tr(x) for x in t]
    A += [T(0, 24, f'<tspan class="b">{t[0]}</tspan>&#160;&#160;<tspan class="sm">{t[1]}</tspan>')]; B += [T(R0, 24, f'<tspan class="b">{t[2]}</tspan>&#160;&#160;<tspan class="sm">{t[3]}</tspan>')]
    b += [T(664, M - 1.5 * Z - 14, '렌즈 하나', 'lbl c'), T(664, M + 1.5 * Z + 32, t[4], 't c'), T(664, M + 1.5 * Z + 56, t[5], 't c'), T(664, M + 1.5 * Z + 80, t[6], 's c')]
    aria = ('여러 카메라의 사진에서 화소를 한 칸씩 옮겨 렌즈마다 채우면 가상의 렌즈 배열 영상이 됩니다' if inverse else '렌즈마다 같은 자리에 있는 화소를 모으면 방향별 사진이 됩니다. 화소는 하나도 버리거나 겹치지 않습니다')
    X = (440 - W) / 2; Q = Y + W + 44 - (M - 1.5 * Z - 28); E = Q + M + 1.5 * Z + 112   # phone: photo, one lens, result from top to bottom
    return svg(1328, Y + W + 6, 11.2, aria, down((220, Y + W + 8, Y + W + 38), (220, E - 24, E + 2)) + wd(*w) + mv(X, 0, *A) + mv(220 - 664, Q, *b) + mv(X - R0, E, *B), phone=f'440 {r(E + Y + W + 6)}')
def rim(): return rearrange(False)
def irim(): return rearrange(True)

def origin():                                          # 81 candidate reconstructions against one computed origin
    D, G = 12.0, 23
    def grid(x0): return P(''.join(f'M{x0+G*i},{40+G*j}h19v19h-19z' for j in range(9) for i in range(9)), 'cell')
    b = [T(0, 22, '반복 방식', 'lbl hi'), grid(0)]; z = []
    end = .9
    for j in range(9): b += [fade(P(''.join(f'M{G*i},{40+G*j}h19v19h-19z' for i in range(9)), 'done'), end * (j + 1) / 9, D, 0)]
    xs, ys, kt = [], [], []
    for k in range(81): xs.append(str(G * (k % 9))); ys.append(str(40 + G * (k // 9))); kt.append(r(end * k / 81))
    q = lambda n, v: f'<animate attributeName="{n}" dur="{r(D)}s" repeatCount="indefinite" calcMode="discrete" keyTimes="{";".join(kt)}" values="{";".join(v)}"/>'
    b += [f'<rect class="cur" width="19" height="19" x="0" y="40">{q("x", xs)}{q("y", ys)}</rect>']
    b += [T(232, 126, '재구성 81번', 't'), T(232, 151, '후보마다 단면을 만들어', 's'), T(232, 171, '화질을 비교', 's')]
    z += [T(490, 22, '제안 방식', 'tag'), box(490, 98, 134, 88, 'mine fillw'), T(557, 137, '카메라 설정값', 't c'), T(557, 160, '으로 계산', 's c'), P('M624,142 H676', 'wire', 'o1'), tok('o1', .01, .05, D)]
    z += [grid(684), fade(box(684 + G * 3, 40 + G * 3, 19, 19, 'sqf'), .05, D, 0)]
    z += [T(912, 147, '재구성 <tspan class="hot">1번</tspan>', 't')]
    return svg(1000, 250, 6.0, '반복 방식은 기준점 후보 81곳마다 단면을 재구성해 비교하고, 제안 방식은 카메라 설정값으로 기준점을 계산해 한 번만 재구성합니다', mv(0, 0, *b) + mv(-488, 292, *z), phone='510 544')

def depth():                                           # one detection, then refocusing inside each box only
    D = 9.0; b = [T(0, 26, '입력', 'lbl hi'), T(330, 26, '데스크톱 GPU에서 실시간', 'tag'), box(330, 40, 998, 268, 'mine fillw')]
    X = (0, 354, 694, 1040); obj = (('p1', 58, 118, 30), ('p2', 140, 84, 22), ('p3', 206, 70, 16))
    def pic(x, y): return box(x, y, 256, 160, 'pic') + ''.join(f'<circle class="{c}" cx="{x+cx}" cy="{y+cy-6}" r="{q}"/>' for c, cx, cy, q in obj)
    b += [pic(0, 64), P(''.join(f'M{16*i},64v160' for i in range(1, 16)) + ''.join(f'M0,{64+16*j}h256' for j in range(1, 10)), 'net')]
    b += [T(0, 254, '렌즈 배열 영상'), T(0, 278, '전처리를 마친 영상', 's'), P('M256,144 H354', 'wire', 'd0'), tok('d0', .01, .08, D)]
    b += [pic(X[1], 64)] + [show(box(X[1] + cx - q - 9, 64 + cy - 6 - q - 9, 2 * q + 18, 2 * q + 18, 'act hit'), [(.12 + .02 * i, .985)], D, .12) for i, (c, cx, cy, q) in enumerate(obj)]
    b += [T(X[1], 254, '<tspan class="tag">1</tspan>&#160;&#160;물체 검출'), T(X[1], 278, '처음에 한 번만', 's'), P(f'M{X[1]+256},144 H{X[2]}', 'wire', 'd1'), tok('d1', .2, .26, D)]
    best = (1, 3, 5)
    for i, (c, cx, cy, q) in enumerate(obj):
        y = 64 + 56 * i
        for k in range(7):
            x = X[2] + 36 * k; near = abs(k - best[i]); w = .28 + .022 * (7 * i + k)
            b += [box(x, y, 32, 48, 'bx'), f'<circle class="{c}" cx="{x+16}" cy="{y+24}" r="{r(8 + 1.6 * near)}" opacity="{r(max(.16, 1 - .3 * near))}"/>', show(box(x, y, 32, 48, 'act'), [(w, w + .022)] + ([(.76, .985)] if not near else []), D)]
    b += [T(X[2], 254, '<tspan class="tag">2</tspan>&#160;&#160;상자 안에서만 초점 이동'), T(X[2], 278, '가장 또렷한 거리를 고름', 's'), P(f'M{X[2]+248},144 H{X[3]}', 'wire', 'd2'), tok('d2', .74, .8, D)]
    b += [P(f'M{X[3]+14},204 H{X[3]+250}', 'axis'), T(X[3] + 14, 228, '가까이', 's'), T(X[3] + 250, 228, '멀리', 's e')]
    for i, (c, cx, cy, q) in enumerate(obj):
        x = X[3] + 14 + 236 * (best[i] + .5) / 7
        b += [show(P(f'M{r(x)},204 V{r(116 + 14 * i + q)}', 'guide') + f'<circle class="{c}" cx="{r(x)}" cy="{116 + 14 * i}" r="{q}"/>', [(.8 + .02 * i, .985)], D, .1)]
    b += [T(X[3], 254, '<tspan class="tag">3</tspan>&#160;&#160;물체마다 깊이'), T(X[3], 278, '앞뒤로 어디쯤 있는지', 's')]
    return svg(1328, 312, 8.0, '전처리한 렌즈 배열 영상에서 물체를 한 번 찾고, 상자 안에서만 초점을 옮겨 가장 또렷한 거리를 골라 물체마다 깊이를 구합니다', ''.join(b))

FIGS = dict(hitachi=hitachi, swap=hitachi_swap, kisti=kisti, m1=model_link, m2=model_cluster, m3=model_review, genomics=genomics, game=game, crowd=crowd,
            rim=rim, irim=irim, origin=origin, depth=depth)
if __name__ == '__main__':
    for LANG, d in (('ko', '.'), ('en', 'en'), ('ja', 'jp')):
      for f in sorted([*(ROOT / d).glob('work/*.html'), *(ROOT / d).glob('research/*.html')]):
        s = f.read_text(encoding='utf-8')
        n = re.sub(r'<!--fig:(\w+)-->.*?<!--/fig-->', lambda m: f'<!--fig:{m[1]}-->{FIGS[m[1]]()}<!--/fig-->', s, flags=re.S)
        if n != s: f.write_text(n, encoding='utf-8'); print('drawn', LANG, f.name)
