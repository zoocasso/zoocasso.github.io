# genomics page walkthrough (12/16): the six 2023 service screens, redrawn in the site's style.
# Items and values are read off the original screenshots in img/s0*.png; nothing is added. Personal results stay out.
import re, os
HERE = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(HERE, '..', 'work', 'genomics.html')

def table(cols, rows, cls=''):
    h = ''.join(f'<th>{c}</th>' for c in cols)
    b = ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in rows)
    return f'<table class="rs-t {cls}"><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table>'

MASK = '<span class="rs-mask">개인 결과 · 뺌</span>'

def s1():
    up = lambda t: (f'<div class="rs-up"><b>{t}</b><span class="rs-file"><span class="rs-btn">파일 선택</span>'
                    f'<span class="rs-dim">선택된 파일 없음</span></span><span class="rs-btn me">제출</span></div>')
    return (up('Upload VCF file') + up('Upload array file') +
            '<p class="rs-h">User list</p>'
            '<div class="rs-users"><span class="rs-chip">SRR062634</span><span class="rs-chip off">이름 · 뺌</span></div>')

def s2():
    items = ['Bone mineral density (hip)', 'Lipoprotein-associated phospholipase A2 activity and mass', 'C-reactive protein',
             'Blood pressure', 'Endometriosis', 'Lentiform nucleus volume', 'Life threatening arrhythmia',
             'IgE grass sensitization', 'Airflow obstruction', 'Axial length', 'Multiple sclerosis', 'Smoking behavior']
    return ('<div class="rs-search"><span class="rs-k">DISEASE_TRAIT</span><span class="rs-in">검색</span></div>'
            '<ul class="rs-list">' + ''.join(f'<li>{i}</li>' for i in items) + '</ul>'
            '<p class="rs-pager"><span>1</span><span>2</span><span>3</span><span>4</span><span>5</span><span>Next</span><span>Last</span></p>')

def s3():
    snps = ['rs20541', 'rs3894194', 'rs2305479', 'rs12123821', 'rs4129267']
    return ('<p class="rs-tabs"><b>Overview</b><span>Scientific Detail</span></p>'
            '<p class="rs-title">Asthma</p>'
            '<p class="rs-sum">What is asthma? Asthma is a chronic (long-term) lung disease. …</p>'
            '<p class="rs-h">변이별 위험도</p>' +
            table(['SNP', 'risk_score · risk_level'], [[f'<span class="m">{s}</span>', MASK] for s in snps], 'mask-cols') +
            '<div class="rs-two"><div><p class="rs-h">MedlinePlus</p><ul class="rs-mini">'
            '<li>Lung Function Tests</li><li>Spirometry for Asthma: When You Need the Test — and Why</li>'
            '<li>Inhaled Asthma Medications</li><li>Asthma Management Guidelines and Your Care</li></ul></div>'
            '<div><p class="rs-h">관련 한약재</p><ul class="rs-mini">'
            '<li>관동화 · Farfarae Flos</li><li>나복자 · Raphani Semen</li><li>마황 · Ephedrae Herba</li>'
            '<li>사간 · Belamcandae Rhizoma</li><li>행인 · Armeniacae Semen</li></ul></div></div>')

def s4():
    v = [['rs20541', 'p.Gln144Arg', 'IL13', 'missense'], ['rs3894194', 'p.Arg18Gln', 'GSDMA', 'missense'],
         ['rs2305479', 'p.Gly282Arg 외 3', 'GSDMB', 'missense'], ['rs12123821', '', '', 'intron']]
    refs = [['29273806', 'Demenais F', 'Nat Genet', 'Multiancestry association study identifies new asthma risk loci …'],
            ['20860503', 'Moffatt MF', 'N Engl J Med', 'A large-scale, consortium-based genomewide association study of asthma.'],
            ['30929738', 'Ferreira MAR', 'Am J Hum Genet', 'Genetic Architectures of Childhood- and Adult-Onset Asthma Are Partly Distinct.'],
            ['17611496', 'Moffatt MF', 'Nature', 'Genetic variants regulating ORMDL3 expression contribute to the risk of childhood asthma.']]
    return ('<p class="rs-tabs"><span>Overview</span><b>Scientific Detail</b></p><p class="rs-title">Asthma</p>' +
            table(['SNP', '아미노산 변화', '유전자', '종류'], [[f'<span class="m">{a}</span>', f'<span class="m">{b}</span>', c, d] for a, b, c, d in v]) +
            '<p class="rs-h">근거 논문 <span class="rs-dim">PubMed</span></p>' +
            table(['PMID', '저자', '학술지', '제목'], [[f'<span class="m">{p}</span>', a, j, t] for p, a, j, t in refs], 'refs'))

def s5():
    pops = [('ACB', 80, 'AFR', 'African Caribbean'), ('ASW', 81, 'AFR', 'African Ancestry SW'), ('BEB', 74, 'SAS', 'Bengali'),
            ('CDX', 59, 'EAS', 'Dai Chinese'), ('CEU', 77, 'EUR', 'CEPH'), ('CHB', 67, 'EAS', 'Han Chinese'),
            ('CHS', 60, 'EAS', 'Southern Han Chinese'), ('CLM', 69, 'AMR', 'Colombian'), ('ESN', 79, 'AFR', 'Esan'),
            ('FIN', 66, 'EUR', 'Finnish'), ('GBR', 84, 'EUR', 'British'), ('GIH', 79, 'SAS', 'Gujarati'),
            ('GWD', 80, 'AFR', 'Gambian Mandinka')]
    rows = ''.join(f'<li><span class="m">{c}</span><span class="rs-sp">{s}</span><span class="rs-pn">{n}</span>'
                   f'<span class="rs-bar"><i style="width:{v}%"></i></span><span class="m v">{v}%</span></li>' for c, v, s, n in pops)
    return ('<p class="rs-h">1000 Genomes · 집단별 비율</p>'
            f'<ul class="rs-pop">{rows}</ul>'
            '<p class="rs-pager"><span class="on">1</span><span>2</span><span>Next</span><span>Last</span>'
            '<em class="rs-dim">26개 집단 중 첫 쪽</em></p>')

def s6():
    refs = ['대한민국약전 제11개정', '대만중약전', '중국식물지, 77(1):93-4.', '한약재감별도감 · 식품의약품안전청', '동의보감']
    return ('<p class="rs-title">관동화 <span class="rs-dim">Farfarae Flos · TKM038</span></p>'
            '<p class="rs-h">전임상 연구 <span class="rs-dim">OASIS</span></p>' +
            table(['대상', '모델', '효과'], [['항결핵', '<span class="m">in vitro</span> · <i>Mycobacterium tuberculosis</i>', '항 결핵 활성']]) +
            '<p class="rs-h">참고 문헌</p><ol class="rs-refs">' + ''.join(f'<li>{r}</li>' for r in refs) + '</ol>')

STEPS = [
    ('파일 올리기', s1, 's01-upload.png',
     'VCF나 칩 파일을 올리면 분석이 돌고, 아래 목록에 그 사람의 버튼이 생깁니다.'),
    ('질병·형질 목록', s2, 's02-list.png',
     '그 사람의 변이와 이어진 질병·형질이 목록으로 나옵니다. 위 칸에 입력해 찾을 수 있습니다.'),
    ('항목 개요', s3, 's03-overview.png',
     '항목 설명, 변이별 위험도, 참고 자료, 관련 한약재와 의약품을 한 화면에 모았습니다.'),
    ('근거 논문', s4, 's06-detail-table.png',
     '변이마다 유전자, 아미노산 변화, 근거가 된 논문 목록을 보여 줍니다.'),
    ('집단별 빈도', s5, 's04-populations.png',
     '같은 변이가 1000 Genomes 26개 집단에서 각각 얼마나 흔한지 봅니다.'),
    ('한약재 문헌', s6, 's05-herb.png',
     '한약재를 누르면 전임상 연구와 참고 문헌까지 따라갑니다.'),
]

def build():
    figs = []
    for i, (name, fn, orig, cap) in enumerate(STEPS):
        figs.append(f'<figure data-i="{i}"{" class=\"on\"" if i == 0 else ""}><div class="walk-img rs">'
                    f'<div class="rs-screen" role="img" aria-label="{name} 화면을 다시 그린 그림">{fn()}</div></div>'
                    f'<figcaption><b><span class="mono">{i + 1}</span> {name}</b>{cap}'
                    f'<a class="rs-orig" href="../img/{orig}" target="_blank" rel="noopener">2023 원래 화면 ↗</a></figcaption></figure>')
    return '\n      '.join(figs)

if __name__ == '__main__':
    s = open(PAGE, encoding='utf-8').read()
    s, n = re.subn(r'(<div class="walk-view">\n      ).*?(\n    </div>\n  </div>\n</div></div>)', lambda m: m.group(1) + build() + m.group(2), s, flags=re.S)
    assert n == 1, n
    open(PAGE, 'w', encoding='utf-8').write(s)
    print('walkthrough rebuilt')
