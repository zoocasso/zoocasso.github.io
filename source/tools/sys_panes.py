# generates the four system-view panes for the home preview window (12/16)
import json
W, H = 640, 560
def r(v): return f'{v:.3f}'.rstrip('0').rstrip('.')
def sc(t): return 's m' if t.isascii() else 's'

def svg(label, still, body, aria):
    return (f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="{aria}" data-still="{still}">\n'
            f'<text class="lbl" x="24" y="36">{label}</text>\n{body}</svg>')

def window_anim(attr, windows, on, off, dur, extra=''):
    """attr goes to `on` inside each (start, end) window of the cycle, `off` elsewhere"""
    kt, vals = [0], [off]
    merged = []                                   # overlapping windows would make keyTimes go backwards (invalid SMIL)
    for s, e in sorted(windows):
        if merged and s <= merged[-1][1] + .002:
            merged[-1] = (merged[-1][0], max(merged[-1][1], e))
        else:
            merged.append((s, e))
    for s, e in merged:
        kt += [s, s + .002, e, e + .002]; vals += [off, on, on, off]
    kt.append(1); vals.append(off)
    return (f'<animate attributeName="{attr}" dur="{dur}s" repeatCount="indefinite" calcMode="linear" '
            f'keyTimes="{";".join(r(k) for k in kt)}" values="{";".join(str(v) for v in vals)}"{extra}/>')

def mover(path_id, a, b, dur, cls='tok', shape='c', stop=1.0, hold=0.0):
    """a token that waits, travels the path from 0 to `stop` between cycle fractions a and b, holds `hold`, then vanishes"""
    el = '<circle r="4" ' if shape == 'c' else '<rect x="-5" y="-3.5" width="10" height="7" rx="1" '
    end = min(b + hold, .996)
    return (el + f'class="{cls}" opacity="0">'
            f'<animateMotion dur="{dur}s" repeatCount="indefinite" calcMode="linear" keyPoints="0;0;{r(stop)};{r(stop)}" '
            f'keyTimes="0;{r(a)};{r(b)};1"><mpath href="#{path_id}"/></animateMotion>'
            + window_anim('opacity', [(a, end)], 1, 0, dur) + ('</circle>' if shape == 'c' else '</rect>'))

def node(cx, cy, glyph, tag, title, sub, ty=None):
    ty = ty or cy + 52
    t = ''.join(f'<text class="t c" x="{cx}" y="{ty + 22 + 18 * i}">{line}</text>' for i, line in enumerate(title))
    s = f'<text class="{sc(sub)} c" x="{cx}" y="{ty + 22 + 18 * len(title) + 2}">{sub}</text>' if sub else ''
    return (f'<circle class="nd" cx="{cx}" cy="{cy}" r="24"/>{glyph}'
            f'<text class="tag c" x="{cx}" y="{ty}">{tag}</text>{t}{s}\n')

cyl = lambda x, y: f'<g class="gl"><ellipse cx="{x}" cy="{y-7}" rx="11" ry="4"/><path d="M{x-11},{y-7} v14 a11,4 0 0 0 22,0 v-14"/></g>'
shield = lambda x, y: f'<path class="gl" d="M{x},{y-12} l10,4 v6 c0,7 -5,11 -10,13 c-5,-2 -10,-6 -10,-13 v-6 z"/>'
braces = lambda x, y: f'<text class="gl-t c" x="{x}" y="{y+5}">{{ }}</text>'
down = lambda x, y: f'<path class="gl" d="M{x},{y-10} v14 m-6,-6 l6,6 6,-6 M{x-9},{y+10} h18"/>'
play = lambda x, y: f'<path class="gl" d="M{x-5},{y-9} L{x+9},{y} L{x-5},{y+9} z"/>'

# ---------------- 1. Hitachi: cameras -> one program (3 steps) -> dataset ----------------
def hitachi():
    T = 2.4; b = []
    cams = (170, 250, 330)
    for y in cams:
        b.append(f'<rect class="bx" x="30" y="{y-18}" width="62" height="36" rx="4"/><rect class="bx" x="40" y="{y-25}" width="16" height="7" rx="1"/><circle class="gl" cx="61" cy="{y}" r="10"/>')
        b.append(f'<path id="h-w{y}" class="wire" d="M92,{y} C130,{y} 140,255 176,255"/>')
    b.append('<text class="lbl" x="24" y="384">머신비전 카메라</text><text class="lbl" x="24" y="402">여러 대</text>')
    b.append('<rect class="mine" x="164" y="100" width="312" height="322"/><text class="tag" x="164" y="90">제가 만든 프로그램</text>')
    b.append('<rect class="bx" x="176" y="112" width="288" height="298"/><rect class="bar2" x="176" y="112" width="288" height="30"/>'
             + ''.join(f'<circle class="dot" cx="{x}" cy="127" r="4"/>' for x in (191, 203, 215))
             + '<text class="lbl hi" x="230" y="132">실행 파일 하나 · PyQt 화면</text>')
    steps = (('1', '카메라 제어 · 촬영', 'PySpin'), ('2', '측정 · 해석', '필요한 값 추출'), ('3', '데이터셋 전처리', '학습용 형태로'))
    for k, (n, t, s) in enumerate(steps):
        y = 185 + 70 * k
        b.append(f'<rect class="row" x="190" y="{y-27}" width="260" height="54"/><text class="tag" x="206" y="{y+5}">{n}</text>'
                 f'<text class="t" x="230" y="{y-3}">{t}</text><text class="{sc(s)}" x="230" y="{y+16}">{s}</text>')
    b.append(f'<rect class="act" x="190" y="158" width="260" height="54"><animate attributeName="y" dur="{T}s" repeatCount="indefinite" calcMode="discrete" keyTimes="0;.333;.667" values="158;228;298"/></rect>')
    b.append('<text class="lbl" x="190" y="396">코드를 열지 않고 화면에서 실행</text>')
    # dataset
    b.append('<text class="lbl" x="504" y="190">학습용 데이터셋</text><path id="h-out" class="wire" d="M464,255 L500,250"/>')
    M = 12.0
    for i in range(12):
        c, rr = i % 3, i // 3
        k = ((rr + 1) * T - .25) / M
        b.append(f'<rect class="tile" x="{504 + c * 32}" y="{204 + rr * 26}" width="26" height="20" opacity=".16">'
                 + window_anim('opacity', [(k, .985)], 1, .16, M) + '</rect>')
    for y in cams:
        b.append(mover(f'h-w{y}', .02, .30, T, shape='r'))
    for j in range(3):
        b.append(mover('h-out', .80 + j * .04, .90 + j * .04, T, shape='r'))
    b.append('<line class="sep" x1="24" y1="452" x2="616" y2="452"/><text class="t big" x="24" y="488">네덜란드 현지에 배포</text>'
             '<text class="lbl" x="24" y="512">2026.09 – 10 · 히타치 담당자들이 직접 데이터 생성</text>')
    return svg('구조도 · 실제 화면과 시료는 공동연구 기밀', 11, '\n'.join(b),
               '구조도: 카메라 여러 대의 사진이 제가 만든 실행 파일 하나로 들어가 촬영, 측정·해석, 데이터셋 전처리를 차례로 거쳐 학습용 데이터셋이 쌓입니다')

# ---------------- 5. KISTI: sources -> collect -> store -> 3 models -> serve -> KISTI platform ----------------
def kisti():
    T = 4.0; b = []
    b.append('<rect class="mine" x="140" y="104" width="476" height="262"/><text class="tag" x="140" y="94">제가 맡은 범위 · 회사 쪽 데이터 엔지니어</text>')
    for y, lab in ((170, '웹 페이지'), (290, '공개 API')):
        b.append(f'<circle class="nd sm" cx="60" cy="{y}" r="18"/><text class="lbl c" x="60" y="{y+40}">{lab}</text>')
        b.append(f'<path id="k-p{y}" class="wire" d="M78,{y} C112,{y} 120,230 166,230 L600,230 L600,412"/>')
    b.append('<path class="wire" d="M600,230 L600,412"/>')
    xs = (190, 300, 410, 520)
    sq = ''.join(f'<rect class="sq" x="{410 - 12 + 9 * j}" y="226" width="7" height="7">'
                 + window_anim('opacity', [(j / 3, j / 3 + .30)], 1, .25, 1.8) + '</rect>' for j in range(3))
    b.append(node(190, 230, down(190, 230), '수집', ('크롤러 ·', 'API 수집기'), None))
    b.append(node(300, 230, cyl(300, 230), '적재', ('중앙 MySQL',), None))
    b.append(node(410, 230, sq, '분석', ('분석 모델 3개',), '직접 개발'))
    b.append(node(520, 230, braces(520, 230), '서빙', ('FastAPI ·', '관리 화면'), None))
    b.append('<rect class="bx" x="440" y="412" width="176" height="56"/><text class="t" x="456" y="445">KISTI 플랫폼</text>')
    for k in range(8):
        y = 170 if k % 2 == 0 else 290
        a = k / 8 * .9
        b.append(f'<circle r="4" class="tok" opacity="0"><animateMotion dur="{T}s" begin="{r(a * T)}s" repeatCount="indefinite" calcMode="linear" keyPoints="0;1" keyTimes="0;1"><mpath href="#k-p{y}"/></animateMotion>'
                 f'<animate attributeName="opacity" dur="{T}s" begin="{r(a * T)}s" repeatCount="indefinite" keyTimes="0;.03;.95;1" values="0;1;1;0"/></circle>')
    b.append('<text class="t big" x="24" y="488">후속 본사업 계약으로 이어짐</text><text class="lbl" x="24" y="512">KISTI 발주 · 2022.08 – 2024.11</text>')
    return svg('구조도 · 빨간 선 안이 제가 맡은 부분', 2, '\n'.join(b),
               '구조도: 웹 페이지와 공개 API에서 모은 데이터가 수집, 중앙 MySQL 적재, 분석 모델 3개, FastAPI 서빙을 거쳐 KISTI 플랫폼으로 갑니다. 수집부터 서빙까지가 제 부분입니다')

# ---------------- 6. Game server: client -> Cloudflare -> FastAPI -> MySQL, surge on update days ----------------
def game():
    T = 8.0; b = []
    b.append('<rect class="mine" x="150" y="168" width="466" height="170"/><text class="tag" x="150" y="158">제가 만들고 운영한 부분</text>')
    b.append(f'<path id="g-p" class="wire" d="M94,220 L530,220"/>')
    b.append(f'<circle class="nd" cx="70" cy="220" r="24"/>{play(70, 220)}<text class="t c" x="70" y="272">게임</text><text class="t c" x="70" y="290">클라이언트</text>')
    b.append(node(230, 220, shield(230, 220), '앞단', ('Cloudflare',), '프록시 · WAF'))
    b.append(node(380, 220, braces(380, 220), 'API 서버', ('FastAPI',), 'Docker · AWS EC2'))
    b.append(node(530, 220, cyl(530, 220), '저장', ('MySQL',), 'AWS RDS'))
    travel, cut = .15, (230 - 94) / (530 - 94)
    steady = (.02, .12, .22, .30, .64, .72, .80)
    burst = [.37 + .01 * i for i in range(21)]
    blocked = {.22, .42, .48, .53}
    win = []
    for a in steady + tuple(burst):
        a = round(a, 3)
        if a in blocked:
            e = a + travel * cut
            b.append(mover('g-p', a, e, T, cls='tok bad', stop=cut, hold=.035)); win.append((e, e + .05))
        else:
            b.append(mover('g-p', a, a + travel, T))
    b.append('<text class="lbl bad-t c" x="230" y="184" opacity="0">차단' + window_anim('opacity', win, 1, 0, T) + '</text>')
    # traffic sketch with a playhead
    b.append('<text class="lbl" x="24" y="388">접속량 (그림)</text><text class="lbl c" x="318" y="388">업데이트 날</text>')
    b.append('<path id="g-c" class="curve" d="M24,462 L250,458 C280,458 292,400 318,400 C344,400 356,456 386,458 L616,462"/>')
    b.append(f'<circle r="5" class="head"><animateMotion dur="{T}s" repeatCount="indefinite" calcMode="linear"><mpath href="#g-c"/></animateMotion></circle>')
    b.append('<text class="t big" x="24" y="512">실사용 서비스로 운영</text><text class="lbl" x="24" y="534">업데이트 날마다 접속이 몰림 · 2023.08 – 2024.02</text>')
    return svg('실제 서비스 구조', 4, '\n'.join(b),
               '구조도: 게임 클라이언트가 보낸 플레이 기록이 Cloudflare, FastAPI, MySQL을 거쳐 저장됩니다. 업데이트 날 접속이 몰리고, 일부 요청은 Cloudflare에서 차단됩니다')

# ---------------- 7. Genomics: one real row of the service, filled by four public sources in turn ----------------
def genomics():
    T = 10.0; b = []
    b.append('<rect class="bx" x="24" y="56" width="592" height="40"/><text class="t" x="40" y="82">사용자 유전체 파일</text><text class="s" x="190" y="81">VCF · 칩 → 변이 한 줄씩</text>')
    b.append('<rect class="mine" x="226" y="132" width="390" height="304"/><text class="tag" x="226" y="122">제가 만든 부분</text>')
    b.append('<text class="lbl" x="24" y="184">공개 데이터 네 곳 · 차례로 연결</text>')
    rows = (('위치 · 염기', '파일의 변이 한 줄', 'v dim'),
            ('변이 ID', 'rs20541', 'v mono'),
            ('질병 · 형질', '천식 (Asthma) → 위험도 점수', 'v'),
            ('집단별 빈도', '1000 Genomes 26개 집단별 빈도', 'v'),
            ('유전자 · 아미노산 변화', 'IL13 · p.Gln144Arg', 'v mono'))
    dbs = (('dbSNP', '위치 · 염기로 연결'), ('GWAS Catalog', '변이 ID로 연결'), ('1000 Genomes', '위치 · 염기로 연결'), ('UniProt', '변이 ID로 연결'))
    for k, (lab, val, cls) in enumerate(rows):
        y = 168 + 60 * k
        if k: b.append(f'<line class="sep" x1="238" y1="{y-26}" x2="604" y2="{y-26}"/>')
        txt = f'<text class="lbl" x="246" y="{y-6}">{lab}</text><text class="t {cls}" x="246" y="{y+16}">{val}</text>'
        if k == 0:
            b.append(txt)
        else:
            s = .08 + .2 * (k - 1)
            b.append(f'<g opacity="0">{txt}' + window_anim('opacity', [(s + .06, .96)], 1, 0, T) + '</g>')
            db, how = dbs[k - 1]
            b.append(f'<rect class="bx" x="24" y="{y-22}" width="170" height="48"/><text class="t" x="38" y="{y-1}">{db}</text><text class="s" x="38" y="{y+17}">{how}</text>')
            b.append(f'<rect class="act" x="24" y="{y-22}" width="170" height="48" opacity="0">' + window_anim('opacity', [(s, s + .16)], 1, 0, T) + '</rect>')
            b.append(f'<path id="b-w{k}" class="wire" d="M194,{y+2} L234,{y+2}"/>')
            b.append(mover(f'b-w{k}', s + .01, s + .06, T))
    b.append('<path class="wire" d="M420,436 L420,456"/>')
    b.append('<g opacity="0"><rect class="bx hiL" x="226" y="456" width="390" height="60"/><text class="t" x="242" y="482">리포트 · 질병별 위험도와 근거 논문</text>'
             '<text class="s" x="242" y="502">관련 의약품 · 한약재 문헌까지</text>' + window_anim('opacity', [(.86, .97)], 1, 0, T) + '</g>')
    b.append('<text class="lbl" x="24" y="482">값은 실제 서비스</text><text class="lbl" x="24" y="500">천식 항목의 한 줄</text>')
    return svg('실제 서비스 데이터 한 줄 · 2023', 9.2, '\n'.join(b),
               '사용자 파일의 변이 한 줄에 dbSNP의 변이 ID rs20541, GWAS Catalog의 질병 천식과 위험도, 1000 Genomes의 26개 집단별 빈도, UniProt의 유전자 IL13과 아미노산 변화 p.Gln144Arg가 차례로 붙어 리포트가 됩니다')

if __name__ == '__main__':
  json.dump({'hitachi': hitachi(), 'kisti': kisti(), 'game': game(), 'genomics': genomics()},
          open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), 'sys_panes.json'), 'w'), ensure_ascii=False)
  print('ok')
