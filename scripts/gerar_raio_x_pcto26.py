#!/usr/bin/env python3
"""Raio-x do edital do PC-TO 2026 (Cebraspe), Oficial Investigador e Delegado, mesclado com o núcleo de disciplinas (Cebraspe × FGV),
com os raio-x do PC-MA 2026 e com o perfil de cobrança da Cebraspe.
Uso: python3 -I scripts/gerar_raio_x_pcto26.py oi|del SAIDA.html     (sem SAIDA: imprime números)
Dados: dados/provas/edital_pcto26.json (edital), questoes.csv e provas.json (histórico, só classificação), cobranca_cebraspe.csv,
cenarios_banca*.json (médias), previsão de 17/11 (scripts/gerar_previsao_pcto.py). Nenhum enunciado é lido ou guardado."""
import sys, os, re, csv, json, html, collections
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
sys.path.insert(0, P + 'scripts')
import raio_x_visual as V
import nucleo_calculo as N

E = html.escape
CARGO = sys.argv[1] if len(sys.argv) > 1 else 'oi'
assert CARGO in ('oi', 'del')
OI = CARGO == 'oi'
ED = json.load(open(P + 'dados/provas/edital_pcto26.json', encoding='utf-8'))[CARGO]
GRUPO = 'investigador_agente' if OI else 'delegado'
GRUPOS_HIST = ('investigador_agente', 'escrivao') if OI else ('delegado',)
T = ED['objetiva']['questoes']
f1 = lambda x: f'{x:.1f}'.replace('.', ',')
f0 = lambda x: f'{x:.0f}'
br = lambda n: f'{n:,}'.replace(',', '.')
disc = {d['codigo']: d['nome'] for d in json.load(open(P + 'dados/disciplinas.json', encoding='utf-8'))}
disc.update({'LOC': 'Legislação institucional e regionais'})
CURTO = {'LP': 'Língua Portuguesa', 'INF': 'Informática', 'RLM': 'Matemática e raciocínio lógico', 'CONT': 'Contabilidade', 'EST': 'Estatística', 'DH': 'Direitos Humanos',
         'REG': 'História e geografia do TO', 'LI': 'Legislação institucional (TO)', 'DA': 'Dir. Administrativo', 'DC': 'Dir. Constitucional', 'PEN': 'Dir. Penal + leis penais especiais',
         'DPP': 'Dir. Processual Penal', 'CRIM': 'Criminologia', 'DCIV': 'Dir. Civil', 'DEMP': 'Dir. Empresarial', 'DFT': 'Dir. Tributário', 'ML': 'Medicina Legal',
         'DAMB': 'Dir. Ambiental', 'LOC': 'Legislação institucional e regionais'}
nome = lambda c: CURTO.get(c, disc.get(c, c))
GCLS = {'DP': 'd', 'DPP': 'd', 'PEN': 'd', 'DC': 'd', 'DA': 'd', 'DCIV': 'd', 'DEMP': 'd', 'DFT': 'd', 'DAMB': 'd', 'LI': 'e', 'REG': 'e', 'LOC': 'e'}  # cor: d = Direito, b = demais áreas, e = locais
def gcls(c): return GCLS.get(c, 'b')

# ---------------------------------------------------------------- quadro do edital (códigos da base; DP já inclui LPE no edital)
Q = {x['cod']: x['q'] for x in ED['quadro']}
ITENS = {x['cod']: x['itens'] for x in ED['quadro']}
Q['PEN'] = Q.pop('DP'); ITENS['PEN'] = ITENS.pop('DP')
ORDEM = [c for c, _ in sorted(Q.items(), key=lambda kv: -kv[1])]

# ---------------------------------------------------------------- referências por disciplina (em % da prova)
def cen(f):
    d = json.load(open(P + f, encoding='utf-8')); L = d['cenarios'] if isinstance(d, dict) else d
    return {c['id']: {i['codigo']: i['esp100'] for i in c['itens']} for c in L}
CEN = cen('dados/cenarios_banca_oi.json' if OI else 'dados/cenarios_banca.json')
def fundir(d):
    d = dict(d); d['PEN'] = d.pop('DP', 0) + d.pop('LPE', 0); return d
MA = fundir(CEN['CEBRASPE_MA26_OI' if OI else 'CEBRASPE_MA26'])
MEDIA = fundir(CEN['CEBRASPE_MEDIA_OI' if OI else 'CEBRASPE_MEDIA'])
REFS = [('MA', 'PC-MA 2026 ' + ('OI' if OI else 'Delegado'), MA), ('MED', 'Média Cebraspe', MEDIA)]
if not OI:
    for k, r in (('CEBRASPE_PE26', 'PC-PE 2026'), ('CEBRASPE_DF26', 'PC-DF 2026'), ('CEBRASPE_CE25', 'PC-CE 2025')): REFS.append((k, r, fundir(CEN[k])))

# previsão publicada em 17/11 (mesma regra do script de previsão; roda o trecho de cálculo sem gerar HTML)
_src = open(P + 'scripts/gerar_previsao_pcto.py', encoding='utf-8').read()
_src = _src[:_src.index('# ---------- temas por disciplina')]
_g = {'__file__': P + 'scripts/x.py'}; _argv = sys.argv; sys.argv = ['x', '/dev/null']
exec(_src, _g); sys.argv = _argv
_rows = _g['Orows' if OI else 'Drows']; _peq = _g['Opeq' if OI else 'Dpeq']
PREV = {}
for r in _rows: PREV[r['c']] = PREV.get(r['c'], 0) + r['q']
PREV['PEN'] = PREV.pop('DP', 0) + PREV.pop('LPE', 0)
PREV_OUT = {c: q for c, q in PREV.items() if c not in Q and q > 0}   # previstas que não vieram
PREVP = {c: 100 * q / T for c, q in PREV.items()}
dentro1 = [c for c in Q if abs(Q[c] - PREV.get(c, 0)) <= 1]

# ---------------------------------------------------------------- núcleo (Cebraspe × FGV, 2021–2026)
sel, _d = N.carregar(); est = N.estatisticas(sel)
GRP = {'LOC': ['LOC']}
def comp_stats(banca, codes):
    e = est[(GRUPO, banca)]; per = [sum(100 * p['cont'].get(c, 0) / p['total'] for c in codes) for p in e['provas']]
    return dict(pres=sum(1 for x in per if x > 0) / len(per), peso=sum(per) / len(per), n=len(per))
NUC = {}
for c in Q:
    codes = {'PEN': ['DP', 'LPE'], 'LI': ['LOC'], 'REG': ['LOC']}.get(c, [c])
    NUC[c] = {b: comp_stats(b, codes) for b in N.BANCAS}
# LI e REG do edital compartilham a linha de LOC na base: comparar a soma
def nuc_linhas():
    lin = []; done = set()
    for c in ORDEM:
        g = 'LOC' if c in ('LI', 'REG') else c
        if g in done: continue
        done.add(g)
        qq = Q.get('LI', 0) + Q.get('REG', 0) if g == 'LOC' else Q[c]
        codes = {'PEN': ['DP', 'LPE'], 'LOC': ['LOC']}.get(g, [g])
        st = {b: comp_stats(b, codes) for b in N.BANCAS}
        lin.append(dict(cod=g, q=qq, p=100 * qq / T, C=st['Cebraspe'], F=st['FGV'], fC=N.faixa(st['Cebraspe']), fF=N.faixa(st['FGV'])))
    return sorted(lin, key=lambda x: -x['p'])
NL = nuc_linhas()
COMUM = {'PEN', 'INF', 'LP', 'DC', 'DPP', 'LOC', 'DA'} if OI else {'PEN', 'DPP', 'DC', 'DA', 'ML'}
sh_to = sum(x['p'] for x in NL if x['cod'] in COMUM)
sh_c = sum(x['C']['peso'] for x in NL if x['cod'] in COMUM); sh_f = sum(x['F']['peso'] for x in NL if x['cod'] in COMUM)
n_c = est[(GRUPO, 'Cebraspe')]['n']; n_f = est[(GRUPO, 'FGV')]['n']

# ---------------------------------------------------------------- histórico por lei (todas as provas completas da família, qualquer ano)
provas = {p['id']: p for p in json.load(open(P + 'dados/provas/provas.json', encoding='utf-8'))}
HIST = [p for p in provas.values() if p['uso'] == 'completa' and p['grupo_cargo'] in GRUPOS_HIST]
NP = {b: sum(1 for p in HIST if p['banca'].startswith(b[:4])) for b in ('Cebraspe', 'FGV')}
QS = [r for r in csv.DictReader(open(P + 'dados/provas/questoes.csv', encoding='utf-8')) if r['prova_id'] in {p['id'] for p in HIST}]
BAN = {p['id']: ('Cebraspe' if p['banca'].startswith('Cebr') else 'FGV' if p['banca'] == 'FGV' else 'outra') for p in HIST}
MAPA = {  # lei -> [(disciplina da base, subtemas)], aproximado?
 '8.072/1990': ([('LPE', ['Crimes Hediondos', 'Crimes hediondos'])], 0), '7.716/1989': ([('LPE', ['Crimes de preconceito (Lei 7.716)', 'Lei 7.716/1989', 'Lei de Combate ao Racismo'])], 0),
 '13.869/2019': ([('LPE', ['Abuso de Autoridade'])], 0), '9.455/1997': ([('LPE', ['Lei de Tortura'])], 0), '8.069/1990': ([('LPE', ['ECA', 'ECA – crimes'])], 0),
 '12.850/2013': ([('LPE', ['Organizações Criminosas', 'Organização criminosa', 'Organização criminosa e infiltração']), ('DPP', ['Organizações Criminosas'])], 0),
 '9.503/1997': ([('LPE', ['Crimes de trânsito (CTB)', 'Crimes de trânsito'])], 0), '11.340/2006': ([('LPE', ['Lei Maria da Penha']), ('DPP', ['Lei Maria da Penha'])], 0),
 '11.343/2006': ([('LPE', ['Lei de Drogas'])], 0), '14.344/2022': ([('LPE', ['Lei Henry Borel'])], 0), '9.605/1998': ([('LPE', ['Crimes ambientais']), ('DAMB', ['Crimes ambientais', 'Lei 9.605/1998'])], 0),
 '10.826/2003': ([('LPE', ['Estatuto do Desarmamento'])], 0), '7.960/1989': ([('LPE', ['Prisão temporária']), ('DPP', ['Prisão temporária'])], 0),
 '9.099/1995': ([('LPE', ['Juizados Especiais', 'Juizados Especiais Criminais'])], 0), '9.296/1996': ([('LPE', ['Interceptação telefônica'])], 0), '9.613/1998': ([('LPE', ['Lavagem de dinheiro'])], 0),
 '9.807/1999': ([('LPE', ['Proteção a testemunhas'])], 0), '12.037/2009': ([('LPE', ['Identificação criminal']), ('LI', ['Identificação criminal e perfil genético'])], 0),
 '8.137/1990': ([('LPE', ['Crimes contra a ordem tributária'])], 0), '8.078/1990': ([('LPE', ['Crimes contra as relações de consumo'])], 0),
 '10.741/2003': ([('LPE', ['Estatuto do Idoso', 'Estatuto da Pessoa Idosa'])], 0), '4.737/1965': ([('LPE', ['Crimes eleitorais'])], 0), 'Decreto-Lei 3.688/1941': ([('LPE', ['Contravenções penais'])], 0),
 '13.260/2016': ([('LPE', ['Lei Antiterrorismo'])], 0), '14.735/2023': ([('DA', ['Lei Orgânica Nacional das Polícias Civis']), ('LI', ['Lei Orgânica Nacional das Polícias Civis'])], 0),
 '13.709/2018': ([('INF', ['LGPD']), ('LI', ['LGPD e proteção de dados'])], 0), 'Decreto 6.514/2008': ([('DAMB', ['Decreto 6.514/2008'])], 0),
 '12.737/2012': ([('INF', ['Crimes digitais'])], 1), '13.964/2019': ([('DPP', ['Cadeia de custódia', 'Prova: cadeia de custódia', 'Audiência de custódia', 'Juiz das garantias e arquivamento'])], 1),
 '12.830/2013': ([('LI', ['Investigação criminal conduzida pelo delegado'])], 1)}
def hist_lei(num):
    if num not in MAPA: return None
    pares, apx = MAPA[num]
    cnt = {'Cebraspe': [0, set()], 'FGV': [0, set()]}
    for r in QS:
        b = BAN.get(r['prova_id'])
        if b not in cnt: continue
        for d, subs in pares:
            if r['disciplina'] == d and r['subtema'] in subs:
                cnt[b][0] += 1; cnt[b][1].add(r['prova_id']); break
    return dict(C=(cnt['Cebraspe'][0], len(cnt['Cebraspe'][1])), F=(cnt['FGV'][0], len(cnt['FGV'][1])), apx=apx)

# ---------------------------------------------------------------- perfil de cobrança da Cebraspe (cobranca_cebraspe.csv)
COB = [r for r in csv.DictReader(open(P + 'dados/provas/cobranca_cebraspe.csv', encoding='utf-8')) if r['grupo'] in GRUPOS_HIST]
def perfil(codes):
    S = [r for r in COB if r['disciplina'] in codes]; n = len(S)
    if not n: return None
    c = collections.Counter(r['fonte'] for r in S)
    return dict(n=n, J=100 * c['J'] / n, D=100 * c['D'] / n, L=100 * c['L'] / n, S=100 * c['S'] / n, H=100 * sum(r['hipotetico'] == '1' for r in S) / n)

# ================================================================ HTML
MINI = {'LP': 'Port.', 'INF': 'Inf.', 'RLM': 'Mat./RL', 'CONT': 'Cont.', 'EST': 'Est.', 'DH': 'DH', 'REG': 'Reg.', 'LI': 'Leg.', 'DA': 'Adm.', 'DC': 'Const.', 'PEN': 'Penal', 'DPP': 'Proc.',
        'CRIM': 'Crim.', 'DCIV': 'Civil', 'DEMP': 'Emp.', 'DFT': 'Trib.', 'ML': 'ML', 'DAMB': 'Amb.'}
def stackbar():
    tot = sum(Q.values()); segs = ''
    for c in ORDEM:
        n = Q[c]; pct = 100 * n / tot
        lab = (MINI.get(c, c) + ' ' + str(n)) if pct >= 5.5 else (str(n) if pct >= 3.2 else '')
        segs += f'<div class="g{gcls(c)}" style="flex:{n} 1 0;padding:0 2px" title="{E(nome(c))}: {n} questões">{E(lab)}</div>'
    return (f'<div class="stack" role="img" aria-label="Composição da prova por disciplina">{segs}</div><p class="stackn">Cada faixa é uma disciplina, da maior para a menor (passe o mouse ou toque para ver o nome). '
            'Azul: básicas e gerais; âmbar: jurídicas; verde-azulado: legislação e conhecimentos do Tocantins.</p>')

def divbars(refmap, rotulo, itens=None):
    rows = []
    for c in Q:
        a = 100 * Q[c] / T; m = refmap.get(c, 0.0); rows.append((c, a, m))
    for c, m in refmap.items():
        if c not in Q and m >= 1.0: rows.append((c, 0.0, m))
    rows.sort(key=lambda r: -(r[1] - r[2]))
    mx = max(abs(r[1] - r[2]) for r in rows) or 1
    out = f'<div class="dvh"><span>Disciplina</span><span class="dh2">À esquerda: o edital do TO dá menos que {E(rotulo)}. À direita: dá mais.</span><span style="text-align:right">Edital · referência (%)</span></div>'
    for c, a, m in rows:
        d = a - m; w = abs(d) / mx * 50
        bar = f'<i class="up" style="width:{w:.1f}%"></i>' if d >= 0 else f'<i class="dn" style="left:{50 - w:.1f}%;width:{w:.1f}%"></i>'
        sign = '+' if d > 0.05 else ''
        cls = 'up' if d > 0.7 else 'dn' if d < -0.7 else ''
        ausente = ' <span class="sub">(não vem no edital)</span>' if a == 0 else ''
        out += (f'<div class="dvr"><div class="nm"><span class="dot {gcls(c)}"></span><b>{E(nome(c))}</b>{ausente}</div>'
                f'<div class="dvt" role="img" aria-label="{E(nome(c))}: edital {f1(a)}%, referência {f1(m)}%">{bar}<u></u></div>'
                f'<div class="dvv"><b class="{cls}">{sign}{f1(d)}</b><span>{f1(a)} · {f1(m)}</span></div></div>')
    return out

def tabela_quadro():
    cols = [('Edital TO', None)] + [(r[1], r[0]) for r in REFS] + [('Previsão 17/11', 'PREV')]
    th = '<th>Disciplina</th><th class="n">Questões</th><th class="n">Edital (%)</th>' + ''.join(f'<th class="n">{E(l)} (%)</th>' for l, _ in cols[1:])
    codes = list(Q) + sorted({c for r in REFS for c, v in r[2].items() if c not in Q and v >= 1.0} | {c for c in PREV_OUT})
    body = ''
    for c in sorted(set(codes), key=lambda c: -(Q.get(c, 0) * 100 / T)):
        tds = ''.join(f'<td class="n">{f1(r[2].get(c, 0))}</td>' for r in REFS) + f'<td class="n">{f1(PREVP.get(c, 0))}</td>'
        body += f'<tr><td>{E(nome(c))}</td><td class="n hl">{Q.get(c, 0) if c in Q else "–"}</td><td class="n">{f1(100 * Q.get(c, 0) / T)}</td>{tds}</tr>'
    return (f'<details class="dt"><summary>Ver a tabela com todas as referências</summary><div class="tw"><table><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table></div>'
            '<p class="sub">Todas as colunas em % da prova, para comparar provas de 80, 100 e 120 questões. Penal inclui as leis penais especiais. Previsão 17/11 é o quadro publicado antes do edital.</p></details>')

def verdict(a, c, f):
    d = a - c
    if abs(d) <= 2: return ('alinhado', 'ev')
    return ('acima do histórico', 'nucleo') if d > 0 else ('abaixo do histórico', 'compl')

def bloco_nucleo():
    mx = max(max(x['p'], x['C']['peso'], x['F']['peso']) for x in NL) or 1
    h = ('<div class="nzh"><span>Disciplina</span><span><i style="--c:var(--ink)"></i>Edital do TO<i style="--c:var(--gb)"></i>Cebraspe, média histórica<i style="--c:var(--gd)"></i>FGV, média histórica</span><span>Leitura</span></div>')
    out = h
    for x in NL:
        t, cls = verdict(x['p'], x['C']['peso'], x['fC'])
        ch = lambda f: {'nucleo': 'núcleo', 'compl': 'complementar', 'eventual': 'eventual'}[f]
        bars = ''.join(f'<span class="nb"><i style="width:{v / mx * 100:.1f}%;background:{col}"></i><b>{f1(v)}%</b></span>' for v, col in
                       ((x['p'], 'var(--ink)'), (x['C']['peso'], 'var(--gb)'), (x['F']['peso'], 'var(--gd)')))
        comum = ' <span class="tier t-nucleo">núcleo comum</span>' if x['cod'] in COMUM else ''
        out += (f'<div class="nz"><div class="nm"><span class="dot {gcls(x["cod"])}"></span><b>{E(nome(x["cod"]))}</b>{comum}</div><div class="nbs">{bars}</div>'
                f'<div class="nv"><span class="tier t-{cls}">{t}</span><span class="sub">Cebraspe: {ch(x["fC"])} · FGV: {ch(x["fF"])}</span></div></div>')
    return out

def bloco_leis():
    por = collections.defaultdict(list)
    for l in ED['leis']: por[l['disc']].append(l)
    ordem = [d for d in (['LI', 'INF', 'DP', 'DPP'] if OI else ['LI', 'DC', 'DAMB', 'DP', 'DPP']) if d in por]
    NOMED = {'LI': 'Legislação institucional (estadual e nacional)', 'INF': 'Informática: legislação aplicada à investigação', 'DP': 'Direito Penal e leis penais especiais' if OI else 'Direito Penal: legislação complementar',
             'DPP': 'Direito Processual Penal: legislação complementar' if not OI else 'Direito Processual Penal', 'DC': 'Direito Constitucional: legislação complementar', 'DAMB': 'Direito Ambiental: legislação complementar'}
    todos = []; out = ''
    for d in ordem:
        tr = ''; ndisc = 0
        for l in por[d]:
            h = hist_lei(l['num']); todos.append((l, h, d))
            if h is None or (h['apx'] and h['C'][0] + h['F'][0] == 0): h = None
            if h is None: sit = '<span class="tier t-ev">sem subtema próprio na base</span>'; cc = ff = '<td class="n z">–</td>'
            else:
                (qc, pc), (qf, pf) = h['C'], h['F']; apx = ' ~' if h['apx'] else ''
                ff = f'<td class="n">{qf}{apx} <span class="sub">({pf} de {NP["FGV"]})</span></td>'; cc = f'<td class="n">{qc}{apx} <span class="sub">({pc} de {NP["Cebraspe"]})</span></td>'
                if qc >= 3 and pc >= 3: sit = '<span class="tier t-nucleo">recorrente na Cebraspe</span>'
                elif qc + qf > 0: sit = '<span class="tier t-compl">já caiu</span>'
                else: sit = '<span class="tier t-ev">sem questão registrada</span>'
            num = l['num'] if l['num'].startswith('Decreto') else f'Lei {l["num"]}'
            tr += f'<tr><td><b>{E(num)}</b><div class="sub">{E(l["nome"])}</div></td><td class="num">{E(l["item"])}</td>{cc}{ff}<td>{sit}</td></tr>'
        out += (f'<details class="leis" open><summary><b>{E(NOMED[d])}</b><span class="sub"> · {len(por[d])} normas numeradas no edital</span></summary>'
                f'<div class="tw"><table class="lt"><thead><tr><th>Norma</th><th>Onde no edital</th><th class="n">Cebraspe: questões (provas)</th><th class="n">FGV: questões (provas)</th><th>Situação</th></tr></thead><tbody>{tr}</tbody></table></div></details>')
    return out, todos

# ---- ranking das leis do edital por questões na Cebraspe
def ranking(todos):
    seen = {}
    for l, h, d in todos:
        if h is None or h['apx'] or (h['C'][0] + h['F'][0]) == 0: continue
        k = l['num']; v = (h['C'][0], h['F'][0], h['C'][1], l)
        if k not in seen or v[0] > seen[k][0]: seen[k] = v
    top = sorted(seen.values(), key=lambda v: (-(v[0] + v[1]), v[3]['num']))[:10]
    mx = (top[0][0] + top[0][1]) or 1
    li = ''
    for qc, qf, pc, l in top:
        num = l['num'] if l['num'].startswith('Decreto') else f'Lei {l["num"]}'
        li += (f'<li><span class="rk-n"><b>{E(l["nome"].split(" (")[0])}</b><span class="sub"> · {E(num)}</span></span>'
               f'<span class="rk-b"><i style="width:{100 * (qc + qf) / mx:.0f}%"></i><b>{qc + qf}</b></span><span class="sub rk-s">Cebraspe {qc} · FGV {qf} · {pc} de {NP["Cebraspe"]} provas da Cebraspe</span></li>')
    return f'<ol class="rank">{li}</ol>'

def densidade():
    rows = sorted(Q, key=lambda c: Q[c] / ITENS[c])
    mx = max(Q[c] / ITENS[c] for c in Q)
    tr = ''
    for c in rows:
        d = Q[c] / ITENS[c]
        tr += (f'<tr><td><span class="dot {gcls(c)}"></span> {E(nome(c))}</td><td class="n">{Q[c]}</td><td class="n">{ITENS[c]}</td>'
               f'<td style="min-width:140px"><span class="bt"><i style="width:{100 * d / mx:.0f}%"></i></span></td><td class="n">{f1(d)}</td></tr>')
    return ('<div class="tw"><table><thead><tr><th>Disciplina</th><th class="n">Questões</th><th class="n">Itens no edital</th><th>Questões por item</th><th class="n">Valor</th></tr></thead>'
            f'<tbody>{tr}</tbody></table></div>')

def tabela_perfil():
    GP = [('PEN', ['DP', 'LPE']), ('DPP', ['DPP']), ('DC', ['DC']), ('DA', ['DA'])] + ([('DH', ['DH'])] if OI else [('ML', ['ML']), ('CRIM', ['CRIM'])])
    tr = ''
    for c, codes in GP:
        p = perfil(codes)
        if not p: continue
        tr += (f'<tr><td>{E(nome(c))}</td><td class="n">{p["n"]}</td><td class="n">{f0(p["L"])}%</td><td class="n">{f0(p["J"])}%</td><td class="n">{f0(p["D"])}%</td><td class="n">{f0(p["S"])}%</td><td class="n">{f0(p["H"])}%</td></tr>')
    return ('<div class="tw"><table><thead><tr><th>Disciplina</th><th class="n">Questões</th><th class="n">Lei citada</th><th class="n">Jurisprudência</th><th class="n">Doutrina</th><th class="n">Sem marcador</th><th class="n">Caso hipotético</th></tr></thead>'
            f'<tbody>{tr}</tbody></table></div><p class="sub">Critério automático por palavras-chave sobre os cadernos de {len(set(r["prova_id"] for r in COB))} provas da Cebraspe ({"agente, investigador e escrivão" if OI else "Delegado"}); margem de alguns pontos.</p>')

# ---------------------------------------------------------------- números do edital
V_ = ED['vagas']; OB = ED['objetiva']; AP = OB['aprovados']
apr_total = sum(AP.values()); razao = apr_total / V_['total']
sal = f'R$ {ED["salario"]:,.2f}'.replace(',', 'X').replace('.', ',').replace('X', '.')
dta = lambda s: f'{s[8:]}/{s[5:7]}/{s[:4]}'
def etapas_tab():
    rows = [('Prova objetiva', f'{OB["questoes"]} questões · {OB["pontos"]} pontos · mínimo {OB["minimo"]}', 'Eliminatória e classificatória'),
            ('Prova discursiva', f'{ED["discursiva"]["pontos"]} pontos · mínimo {ED["discursiva"]["minimo"]} · {ED["discursiva"]["formato"]}', 'Eliminatória e classificatória')]
    if not OI:
        rows += [('Prova oral', f'{ED["oral"]["pontos"]} pontos · {ED["oral"]["formato"]}', 'Eliminatória e classificatória'), ('Avaliação de títulos', f'{ED["titulos"]["pontos"]} pontos', 'Classificatória')]
    rows += [('Exames médicos, aptidão física, avaliação psicológica e investigação social', 'Sem pontuação', 'Eliminatórias'), ('Curso de formação (ESPOL/TO)', 'Segunda etapa', 'Eliminatório')]
    tr = ''.join(f'<tr><td><b>{E(a)}</b></td><td>{E(b)}</td><td>{E(c)}</td></tr>' for a, b, c in rows)
    return f'<div class="tw"><table><thead><tr><th>Fase</th><th>Pontos e formato</th><th>Caráter</th></tr></thead><tbody>{tr}</tbody></table></div>'
def vagas_tab():
    L = [('Ampla concorrência', 'ampla'), ('Pessoas com deficiência', 'pcd'), ('Negros', 'negros'), ('Indígenas', 'indigenas'), ('Quilombolas', 'quilombolas')]
    tr = ''.join(f'<tr><td>{n}</td><td class="n">{V_[k]}</td><td class="n">{br(AP[k])}</td><td class="n">{AP[k] / V_[k]:.1f}'.replace('.', ',') + '×</td></tr>' for n, k in L)
    return (f'<div class="tw"><table><thead><tr><th>Cota</th><th class="n">Vagas</th><th class="n">Aprovados na objetiva</th><th class="n">Aprovados por vaga</th></tr></thead><tbody>{tr}'
            f'<tr><td><b>Total</b></td><td class="n"><b>{V_["total"]}</b></td><td class="n"><b>{br(apr_total)}</b></td><td class="n"><b>{razao:.1f}'.replace('.', ',') + '×</b></td></tr></tbody></table></div>')


# ---------------------------------------------------------------- funil de classificação (itens 8 a 17 dos editais)
def funil():
    n_amp, n_pcd, n_neg, n_ind, n_qui = (br(AP[k]) for k in ('ampla', 'pcd', 'negros', 'indigenas', 'quilombolas'))
    vag = V_['total']
    pc = f'{100 * vag / apr_total:.0f}'
    dmin = ED['discursiva']['minimo']; dpts = ED['discursiva']['pontos']
    if OI:
        total_pts = OB['pontos'] + dpts
        c1 = card(br(apr_total), f'candidatos têm a discursiva corrigida',
                  f'A prova discursiva é aplicada no mesmo turno da objetiva, mas só é corrigida para os aprovados na objetiva: nota mínima de {OB["minimo"]} de {OB["pontos"]} e estar entre os melhores de cada lista ({n_amp} na ampla, {n_pcd} PcD, {n_neg} negros, {n_ind} indígenas e {n_qui} quilombolas). Quem fica fora do corte é eliminado e não recebe classificação, mesmo com mais de {OB["minimo"]} pontos.',
                  'Os empates na última posição de cada lista entram, então o número real pode passar de ' + br(apr_total) + '. Quem se declarou cotista e entrou no corte da ampla concorrência não gasta lugar da cota (itens 5.1.6.15 e 5.2.3.1.2.1). Se uma cota não completar o quantitativo, os melhores da ampla ocupam o espaço até o total (item 8.11.5.1).')
        c2 = card('sem teto', 'Depois da discursiva não há corte por quantidade',
                  f'Passa quem tiver nota na redação (NPD) de pelo menos {dmin} de {dpts} pontos. Esses candidatos vão aos exames médicos, ao teste físico, à psicológica e à investigação social, e cada fase só elimina por critério próprio (apto ou inapto). O máximo possível é {br(apr_total)}; o número real só aparece nos editais de resultado.',
                  'O edital não diz quantos serão aprovados na discursiva nem quantos chegarão à investigação social, e a base não tem a taxa de aprovação da redação de provas anteriores do Cebraspe. Não há chamada de candidatos de fora do corte da objetiva para repor os eliminados (itens 8.11.5.2 e 9.7.2).')
        c3 = card(f'{pc}%', f'Só 1 em 5 dos aprovados na objetiva chega ao curso', f'O curso de formação convoca os {vag} primeiros da nota final (objetiva {OB["pontos"]} + discursiva {dpts} = {total_pts} pontos) dentro das vagas imediatas, o que é {pc}% dos {br(apr_total)} aprovados na objetiva. As eliminações das fases seguintes abrem espaço, mas a ordem de entrada é a nota final.',
                  'Se alguém não efetivar a matrícula, é chamado o próximo da ordem de classificação (item 15.2.2). Não há cadastro de reserva no edital; durante a validade do concurso a administração pode abrir novas turmas, na mesma ordem e respeitada a alternância das vagas reservadas, conforme interesse e orçamento (item 15.3).')
        cards_f = c1 + c2 + c3
    else:
        total_pts = OB['pontos'] + dpts + ED['oral']['pontos'] + ED['titulos']['pontos']
        c1 = card(br(apr_total), 'candidatos têm a discursiva corrigida',
                  f'A discursiva é aplicada à tarde, no dia da objetiva, mas só é corrigida para os aprovados nela: nota mínima de {OB["minimo"]} de {OB["pontos"]} e estar entre os melhores de cada lista ({n_amp} na ampla, {n_pcd} PcD, {n_neg} negros, {n_ind} indígenas e {n_qui} quilombolas). Quem fica fora do corte é eliminado sem classificação.',
                  'Os empates na última posição de cada lista entram, então o número real pode passar de ' + br(apr_total) + '. Cotista que entra no corte da ampla concorrência não gasta lugar da cota (itens 5.1.6.15 e 5.2.3.1.2.1). Se uma cota não completar o quantitativo, os melhores da ampla ocupam o espaço até o total (item 8.11.5.1).')
        c2 = card(f'até {br(apr_total)}', 'chegam à prova oral, e o edital não fixa quantos',
                  f'A oral convoca todos os candidatos indicados na investigação social, ou seja, quem fez pelo menos {dmin} de {dpts} pontos na discursiva (NPD) e foi apto nos exames médicos, no teste físico e na avaliação psicológica e não foi eliminado na investigação social. Não há corte por quantidade em nenhuma dessas fases: o teto é {br(apr_total)} e o número real só aparece nos editais de resultado.',
                  'O edital não diz quantos serão aprovados na discursiva, e a base não tem a taxa de aprovação das discursivas de Delegado do Cebraspe. Não há chamada de candidatos de fora do corte da objetiva para repor os eliminados (itens 8.11.5.2 e 9.7.2). Na oral, nota abaixo de 5,00 de 10,00 ou ausência elimina (item 14.7); os aprovados seguem para os títulos.')
        c3 = card(f'{pc}%', 'Só 1 em 5 dos aprovados na objetiva chega ao curso', f'O curso convoca os {vag} primeiros da nota final (objetiva {OB["pontos"]} + discursiva {dpts} + oral {ED["oral"]["pontos"]} + títulos {ED["titulos"]["pontos"]} = {total_pts} pontos) dentro das vagas imediatas, o que é {pc}% dos {br(apr_total)} aprovados na objetiva. As eliminações das fases seguintes abrem espaço, mas a ordem de entrada é a nota final.',
                  'Se alguém não efetivar a matrícula, é chamado o próximo da ordem de classificação (item 17.2.2). Não há cadastro de reserva no edital; durante a validade do concurso a administração pode abrir novas turmas, na mesma ordem e respeitada a alternância das vagas reservadas, conforme interesse e orçamento (item 17.3).')
        cards_f = c1 + c2 + c3
    # tabela do funil
    R = []
    R.append(('1', 'Prova objetiva', 'Todos os inscritos presentes.',
              f'Nota mínima <b>{OB["minimo"]}</b> de {OB["pontos"]} e estar nos <b>{br(apr_total)}</b> melhores (ampla {n_amp}, PcD {n_pcd}, negros {n_neg}, indígenas {n_ind}, quilombolas {n_qui}), com os empates da última posição.',
              f'Nota abaixo de {OB["minimo"]}, ficar fora do corte ou faltar. Resposta errada vale o mesmo que em branco (1 ponto por acerto, sem desconto).'))
    if OI:
        R.append(('2', 'Prova discursiva', f'Os {br(apr_total)} aprovados na objetiva (as demais não são corrigidas).',
                  f'NPD = NC − 4 × NE ÷ TL, de 0 a {dpts}; <b>mínimo {dmin}</b>. Redação de até 15 linhas. Sem corte por quantidade.',
                  'NPD abaixo de 10; nota zero para fuga ao tema, texto em branco ou NPD negativo; não devolver o documento de texto definitivo; qualquer marca que identifique o candidato anula a prova.'))
    else:
        R.append(('2', 'Prova discursiva', f'Os {br(apr_total)} aprovados na objetiva (as demais não são corrigidas).',
                  f'NPD = peça (NPPP, até 70) + questão 1 + questão 2 (até 15 cada); <b>mínimo {dmin}</b> de {dpts}. Cada texto desconta erros de escrita (peça: 14 × NE ÷ TL; questões: 3 × NE ÷ TL). Sem corte por quantidade.',
                  'NPD abaixo de 50; nota zero em texto com fuga ao tema, em branco ou negativo; não devolver o documento de texto definitivo; marca de identificação anula a prova.'))
    R.append(('3', 'Exames médicos', 'Todos os aprovados na discursiva. Cotistas fazem junto a avaliação biopsicossocial (PcD) e a heteroidentificação ou verificação documental.',
              'Apto ou inapto, por avaliação clínica e exames enviados por upload (laudos com até 180 dias; Beta-HCG 30; toxicológico 90). Sem corte por quantidade.',
              'Inapto ou não enviar os exames. Perde a vaga reservada quem não for confirmado PcD, negro, indígena ou quilombola, mas segue na ampla se tiver nota para as fases seguintes.'))
    R.append(('4', 'Teste de aptidão física', 'Todos os aptos nos exames médicos.',
              '<b>Quatro testes obrigatórios</b>, apto só se atingir o mínimo em todos: flexão de braços 25 (homens, 4 apoios) ou 20 (mulheres, 6 apoios); abdominal 35 ou 28; shuttle run em até 12 s ou 14 s; corrida de 12 min com 2.200 m ou 1.800 m.',
              'Ficar abaixo do mínimo em qualquer teste, não fazer um dos testes, faltar, não levar o atestado médico do Anexo IV ou recusar a filmagem. Flexão, abdominal e shuttle têm segunda tentativa; a corrida de 12 min é tentativa única.'))
    R.append(('5', 'Avaliação psicológica', 'Todos os aptos no teste físico.',
              'Apto ou inapto, pelos requisitos psicológicos do cargo (presença obrigatória). Sem corte por quantidade.',
              'Inapto ou faltar.'))
    R.append(('6', 'Investigação social', 'Todos os aprovados na discursiva enviam a ficha e os documentos, mas só são avaliados os aptos na psicológica.',
              'Eliminatória, pode ir até a homologação do resultado final. Olha só os antecedentes criminais, sociais e profissionais do próprio candidato.',
              'Contraindicação motivada em incompatibilidade comprovada com o cargo; omissão na Ficha de Informações Confidenciais, a qualquer tempo; não enviar a ficha ou os documentos no prazo. Boletim de ocorrência, inquérito ou ação penal sem trânsito em julgado não eliminam por si só (item 13.1.4).'))
    if not OI:
        R.append(('7', 'Prova oral', 'Todos os indicados na investigação social. <b>Não há corte por quantidade</b>: o teto é ' + br(apr_total) + '.',
                  f'Vale {ED["oral"]["pontos"]} pontos, média das notas da banca (dois avaliadores do Cebraspe, um Delegado de classe especial e um representante da OAB/TO); até 40 minutos, 10 por disciplina; <b>mínimo 5,00</b>. Critérios: domínio jurídico, raciocínio, argumentação e vernáculo.',
                  'Nota abaixo de 5,00, faltar ou divulgar a gravação da prova.'))
        R.append(('8', 'Avaliação de títulos', 'Todos os aprovados na oral.',
                  'Classificatória, até 25 pontos: doutorado 9, mestrado 4,5, especialização 2,5, obras ou artigos até 1,5 e 0,5 por ano de cargo policial civil ou federal (até 7,5).',
                  'Não elimina quem tem nota zero (não enviar os títulos gera nota zero). Só quem não for convocado, por ter sido eliminado antes, fica de fora.'))
        k = 9
    else:
        k = 7
    desemp = ('1º idade igual ou superior a 60 anos; 2º maior nota na prova objetiva; 3º ter sido jurado; 4º maior idade; por fim, hora de nascimento.' if OI else
              '1º idade igual ou superior a 60 anos; 2º maior nota na discursiva; 3º maior pontuação nos títulos; 4º ter sido jurado; 5º maior idade; por fim, hora de nascimento.')
    soma = f'objetiva + discursiva (máximo {total_pts})' if OI else f'objetiva + discursiva + oral + títulos (máximo {total_pts})'
    R.append((str(k), 'Nota final e classificação', 'Todos os que sobraram nas fases anteriores.', f'Nota final da primeira etapa = {soma}. Listas separadas para PcD, negros, indígenas e quilombolas, que também figuram na geral. Desempate: {desemp}', 'Não há outra eliminação nesta fase.'))
    R.append((str(k + 1), 'Curso de formação (ESPOL/TO)', f'Os classificados dentro das <b>{vag} vagas imediatas</b>, na ordem da nota final e com alternância das reservas. Vaga reservada sem candidato vai para a lista geral.',
              'Mínimo de 450 horas-aula em Palmas, em tempo integral. Aprovação com média final de <b>70</b> e nota mínima <b>50</b> em cada disciplina; frequência de 90% em cada disciplina.',
              'Não se matricular, se afastar do curso (salvo saúde ou maternidade comprovadas), faltar a mais de 10% de uma disciplina, média final abaixo de 70 ou nota abaixo de 50 em qualquer disciplina.'))
    R.append((str(k + 2), 'Convocações futuras', 'Não há cadastro de reserva no edital.',
              'Durante a validade do concurso, a administração pode convocar novas turmas de curso se houver vagas e orçamento, sempre na ordem da classificação da primeira etapa e com a alternância das reservas. Vagas reservadas sem candidato ou que vagarem na validade podem ser preenchidas conforme os itens 5.1 e 5.2.',
              'O edital não fixa prazo de validade nem número de vagas além das ' + str(vag) + '.'))
    tr = ''.join(f'<tr><td class="n">{a}</td><td><b>{b}</b></td><td>{c}</td><td>{d}</td><td>{e}</td></tr>' for a, b, c, d, e in R)
    tab = f'<div class="tw"><table class="funil"><thead><tr><th>#</th><th>Fase</th><th>Quem é convocado</th><th>Barreira e critério</th><th>O que elimina</th></tr></thead><tbody>{tr}</tbody></table></div>'
    # peso de cada etapa na nota final
    if OI:
        pp = [('Prova objetiva', OB['pontos'], OB['minimo']), ('Prova discursiva', dpts, dmin)]
    else:
        pp = [('Prova objetiva', OB['pontos'], OB['minimo']), ('Prova discursiva', dpts, dmin), ('Prova oral', ED['oral']['pontos'], 5), ('Avaliação de títulos', ED['titulos']['pontos'], None)]
    tp = ''.join(f'<tr><td><b>{n}</b></td><td class="n">{pt}</td><td class="n">{f1(100 * pt / total_pts)}%</td><td class="n">{"–" if m is None else m}</td></tr>' for n, pt, m in pp)
    tp += f'<tr><td><b>Total da primeira etapa</b></td><td class="n"><b>{total_pts}</b></td><td class="n"><b>100%</b></td><td class="n"></td></tr>'
    pts = f'<div class="tw"><table><thead><tr><th>Fase com nota</th><th class="n">Pontos</th><th class="n">Peso na nota final</th><th class="n">Mínimo</th></tr></thead><tbody>{tp}</tbody></table></div>'
    return cards_f, tab, pts

# ---------------------------------------------------------------- cartões de achado
def card(big, h, p, det=''):
    return f'<div class="fc2"><div class="big">{big}</div><h3>{E(h)}</h3><p>{p}</p>' + (f'<details><summary>Ver detalhe</summary><p>{det}</p></details>' if det else '') + '</div>'

def getn(c, b='Cebraspe'): return next(x[('C' if b == 'Cebraspe' else 'F')]['peso'] for x in NL if x['cod'] == c)
if OI:
    inf = Q['INF']; pen = Q['PEN']
    cards = [
        card(f'{inf}', 'Informática é o maior bloco: 21% da prova', f'São {inf} de {T} questões, contra {f1(getn("INF"))}% de peso médio nas provas de investigador da Cebraspe ({n_c} provas) e 12% no PC-MA 2026. Neste edital o programa é de investigação digital.',
             'O conteúdo traz IP, NAT e CGNAT, registros de conexão com fuso e porta lógica, cabeçalho de e-mail, ERB e IMEI, OSINT, criptoativos, preservação de evidência digital e hash, deepfake e inteligência artificial, além do Windows e do Office. Quatro normas numeradas fecham o bloco: Marco Civil, LGPD, Lei 12.737/2012 e a Convenção de Budapeste.'),
        card(f'{pen}', 'Direito Penal e leis especiais ficam com 5 questões', f'Pesam {f1(100 * pen / T)}% da prova, contra {f1(getn("PEN"))}% (Cebraspe) e {f1(getn("PEN", "FGV"))}% (FGV) de peso médio nas provas de investigador. São {ITENS["PEN"]} itens para 5 questões.',
             'Treze dos 21 itens do edital são leis penais especiais (hediondos, preconceito, abuso de autoridade, tortura, ECA, organizações criminosas, trânsito, Maria da Penha, drogas, Henry Borel, ambientais, desarmamento e Estatuto da Juventude). A disciplina separada de Legislação Penal Especial, que nas provas anteriores tinha 8 questões no PC-MA, não existe aqui.'),
        card(f'{Q["RLM"]}', 'Matemática e raciocínio lógico dobra o peso', f'Dez questões ({f1(100 * Q["RLM"] / T)}%), contra {f1(getn("RLM"))}% de peso médio na Cebraspe e 6% no PC-MA 2026. Junto com o Português, os dois básicos somam {f0(100 * (Q["RLM"] + Q["LP"]) / T)}% da prova.'),
        card(f'{len(dentro1)} de {len(Q)}', 'A previsão de 17/11 acertou pouco o quadro', f'Só {len(dentro1)} das {len(Q)} disciplinas vieram a até 1 questão do previsto. Previ 9 questões de Informática (vieram {Q["INF"]}), 14 de Penal com leis especiais (vieram {pen}) e 4 de raciocínio lógico (vieram {Q["RLM"]}). Medicina Legal, Administração, Criminologia e Ética, previstas, não aparecem.',
             'A previsão misturava a média histórica da Cebraspe com o PC-MA 2026, que tem 100 questões e 15 disciplinas. O edital do TO é um quadro de 80 questões em 12 disciplinas, sem Medicina Legal, Criminologia nem Administração.'),
        card(f'{f0(sh_to)}%', f'O núcleo comum das bancas vale {f0(sh_to)}% da prova', f'As sete disciplinas do núcleo comum Cebraspe × FGV somam {f0(sh_to)}% do edital, contra {f0(sh_c)}% (Cebraspe) e {f0(sh_f)}% (FGV) nas provas de investigador. Muda a composição: Informática sobe e o Penal cai.',
             'O núcleo comum aqui é Português, Informática, Constitucional, Penal com leis especiais, Processual Penal, Administrativo e a legislação institucional e regional. Contabilidade, Estatística e Raciocínio lógico são núcleo só na Cebraspe, e Direitos Humanos é complementar nas duas.'),
        card(f'{razao:.1f}×'.replace('.', ','), 'Barreira da objetiva: cinco vezes as vagas', f'{br(apr_total)} aprovados na objetiva para {V_["total"]} vagas (ampla concorrência: {br(AP["ampla"])} para {V_["ampla"]}). A nota mínima é {OB["minimo"]} de {OB["pontos"]} pontos e a prova tem 5 alternativas, sem desconto por erro.',
             'O edital não prevê cadastro de reserva: a convocação ao curso de formação segue a classificação dentro do número de vagas. A discursiva vale 20 pontos (mínimo 10) e só é corrigida para os aprovados na objetiva.')]
else:
    pen = Q['PEN']
    cards = [
        card(f'{pen}', 'Penal com legislação complementar: 25% da prova', f'É o maior bloco e fica na média histórica da Cebraspe ({f1(getn("PEN"))}%), abaixo da FGV ({f1(getn("PEN", "FGV"))}%). Dos {ITENS["PEN"]} itens, 34 são de legislação complementar, de hediondos a Lei Geral do Esporte.',
             'A lista inclui leis raras em prova, como Economia Popular (1.521/1951), Genocídio (2.889/1956), Parcelamento do solo (6.766/1979), Planejamento familiar (9.263/1996), Propriedade intelectual (9.609/1998), HIV (12.984/2014), Terrorismo (13.260/2016) e Lei Geral do Esporte (14.597/2023), além de "atos normativos que complementem" as leis.'),
        card(f'{Q["DPP"]}', 'Processual Penal pesa mais que na média da Cebraspe', f'Quinze questões ({f1(100 * Q["DPP"] / T)}%), contra {f1(getn("DPP"))}% de peso médio na Cebraspe e {f1(getn("DPP", "FGV"))}% na FGV. Penal e Processual juntos são 40% da objetiva.',
             'A legislação complementar de Processual Penal traz 14 normas: prisão temporária, hediondos, JECRIM, interceptação, lavagem, proteção a testemunhas, Maria da Penha, drogas, identificação criminal, organização criminosa, criança vítima ou testemunha, abuso de autoridade, Pacote Anticrime e Lei Henry Borel.'),
        card(f'{Q["LP"] + Q["INF"]}', 'Português (8) e Informática (5) entram na prova de Delegado', f'Treze questões em disciplinas que quase não aparecem no Delegado da Cebraspe ({f1(getn("LP"))}% de Português e {f1(getn("INF"))}% de Informática de peso médio, presentes em um terço das provas de 2021 a 2026).',
             'O PC-MA 2026, o PC-PE 2026, o PC-DF 2026 e o PC-CE 2025 não têm Português nem Informática no quadro de Delegado. É uma diferença deste edital em relação às provas recentes da banca.'),
        card(f'{Q["ML"]}', 'Medicina Legal cai para 3 questões', f'Contra {f1(getn("ML"))}% de peso médio na Cebraspe e 7 questões na previsão. Criminologia (5) fica no histórico e Direito Civil (5), Ambiental (3), Tributário (4) e Empresarial (4) seguem no quadro.'),
        card(f'{len(dentro1)} de {len(Q)}', 'A previsão de 17/11 acertou a espinha dorsal', f'Penal com leis especiais (previ 23, vieram {pen}), Tributário (4) e Criminologia, Civil e Regionais dentro de 1 questão. Errei Português e Informática (previ 2 e 1), Processual Penal (previ 11, vieram 15) e Medicina Legal (previ 7, vieram 3). Direitos Humanos e Processual Civil, previstos, não aparecem.',
             'A previsão usava a média da Cebraspe com mais peso em 2025 e 2026 (MA, PE, DF e CE). O edital do TO herda o desenho do Maranhão (múltipla escolha com 5 opções), mas muda o quadro.'),
        card('100 + 100', 'Objetiva e discursiva valem o mesmo', f'A objetiva tem {T} questões e mínimo de {OB["minimo"]} pontos; a discursiva tem duas questões de 15 linhas e uma peça de até 60 linhas (70 pontos), mínimo 50. Depois vêm a prova oral (10 pontos) e os títulos (25 pontos).',
             f'A peça e as questões discursivas cobram Constitucional, Penal, Processual Penal e Administrativo. Na objetiva, {br(apr_total)} candidatos são aprovados para {V_["total"]} vagas ({razao:.1f}'.replace('.', ',') + '×). O edital não prevê cadastro de reserva.')]

# ---------------------------------------------------------------- mescla com os raio-x do PC-MA e o raio-x geral da Cebraspe
if OI:
    MAFAT = [('36%', 'das questões jurídicas citaram jurisprudência ou súmula no PC-MA OI (agente e OI antes: 7%).'), ('50%', 'das corretas eram a alternativa mais longa (acaso: 20%); 67% entre as duas mais longas.'),
             ('53', 'questões com troca de conceito, papel ou órgão, a pegadinha líder, seguida de absoluto (35) e classificação trocada (19).'),
             ('5', 'leis recentes ou de redação nova cobradas: 14.230/2021, 14.532/2023, 14.735/2023, 15.358/2026 e a pena do descumprimento de medida protetiva.')]
    MALINK = ('https://claude.ai/artifact/RpzdLxgL3BY5zfXFECM6kk', 'Raio-x da prova do PC-MA 2026, Oficial Investigador')
    MATXT = ('A prova do PC-MA 2026 para Oficial Investigador (06/12/2026) é o melhor retrato do que a Cebraspe faz hoje no cargo. O edital do TO tem o mesmo formato (cinco alternativas, um ponto por questão) e o mesmo contratado, mas um quadro bem diferente. '
             'Use o raio-x do Maranhão para o como (pegadinhas e formato) e este edital para o quanto.')
else:
    MAFAT = [('24%', 'das questões jurídicas citaram tribunal ou súmula no PC-MA Delegado (Delegado antes: 19%; OI do MA: 36%).'), ('48%', 'das corretas eram a alternativa mais longa nas 77 válidas (acaso: 20%); no Grupo III, sem vantagem.'),
             ('60', 'questões com troca de conceito, papel ou órgão, a pegadinha líder, seguida de absoluto (45) e regra sem exceção (20).'),
             ('11', 'questões anuladas no gabarito definitivo (de 100); Medicina Legal em caso concreto, Criminologia de doutrina e DPP com tese de tribunal.')]
    MALINK = ('https://claude.ai/artifact/EDSku1wnRWpvbNhgf9cKfs', 'Raio-x da prova do PC-MA 2026, Delegado')
    MATXT = ('A prova do PC-MA 2026 para Delegado (01/11/2026) é a referência mais recente da Cebraspe no cargo, com 100 questões de cinco alternativas, o mesmo formato do edital do TO. '
             'Use o raio-x do Maranhão para o como (pegadinhas e formato) e este edital para o quanto. O quadro do TO é bem diferente: lá não havia Português, Informática nem Direito Tributário.')
mafatos = ''.join(f'<div class="fc2"><div class="big">{b}</div><p>{E(t)}</p></div>' for b, t in MAFAT)

# direcionamentos (inferências, marcadas como tais)
def direcionamentos():
    L = []
    if OI:
        L.append(('Trate Informática como disciplina principal.', f'Com {Q["INF"]} questões em {ITENS["INF"]} blocos, rende {f1(Q["INF"] / ITENS["INF"])} questão por item, contra {f1(Q["PEN"] / ITENS["PEN"])} do Penal e {f1(Q["DC"] / ITENS["DC"])} do Constitucional. O foco do programa está em investigação digital, não em Office.'))
        L.append(('Estude as leis penais especiais por frequência, não por ordem do edital.', 'O Penal tem 21 itens para 5 questões. Na base da Cebraspe (agente, investigador e escrivão), Juizados Especiais, abuso de autoridade, drogas e ECA lideram; Estatuto da Juventude e Henry Borel não têm questão registrada nesses cargos.'))
        L.append(('Não abandone Matemática e Raciocínio Lógico.', f'São {Q["RLM"]} questões (12,5%), mais que o dobro do histórico, e o edital lista 15 itens, de lógica proposicional a probabilidade.'))
        L.append(('Aprenda as três leis de Legislação especial.', 'Lei 3.461/2019 (estatuto), Lei 14.735/2023 (LONPC) e Lei 4.653/2025 (adaptação estadual) valem 4 questões e quase não têm histórico: a LONPC tem uma única questão registrada na linha de investigador (em Administrativo, no PC-MA) e as duas leis do Tocantins nenhuma.'))
        L.append(('Não gaste tempo com o que o edital não traz.', 'Medicina Legal, Criminologia e Administração, cobradas no PC-MA, não estão no edital do TO.'))
    else:
        L.append(('O centro é Penal e Processual Penal com a legislação complementar.', f'{Q["PEN"] + Q["DPP"]} das {T} questões e {ITENS["PEN"] + ITENS["DPP"]} dos {sum(ITENS.values())} itens do conteúdo programático. Comece pelas leis de maior frequência na base da Cebraspe (Drogas, Maria da Penha, Juizados, Estatuto do Desarmamento, organizações criminosas).'))
        L.append(('Português e Informática valem 13 questões.', 'O conteúdo é pequeno (7 e 3 itens) para 13 questões, em duas disciplinas que o Delegado da Cebraspe quase não cobrava.'))
        L.append(('A discursiva pede peça prático-profissional.', 'A peça vale 70 dos 100 pontos da discursiva e cobra Constitucional, Penal, Processual Penal e Administrativo: treine peça, não só teoria.'))
        L.append(('Cuidado com as disciplinas "de fora".', 'Direito Civil (5), Tributário (4), Empresarial (4) e Ambiental (3) somam 16 questões com 35 itens de conteúdo: pouca densidade de questões por item.'))
        L.append(('Medicina Legal e Criminologia perderam peso.', 'ML caiu para 3 questões e a Criminologia ficou em 5, bem abaixo do que o PC-MA 2026 cobrou (8 e 12).'))
    return ''.join(f'<div class="dir"><b>{E(a)}</b><span>{E(b)}</span></div>' for a, b in L)

# ---------------------------------------------------------------- montagem
leis_html, todos = bloco_leis()
n_leis = len(todos)
def _u(f):
    s_ = set()
    for l, h, d in todos:
        if f(h): s_.add(l['num'])
    return s_
uniq = len({l['num'] for l, _, _ in todos})
n_ja = len(_u(lambda h: h and h['C'][0] + h['F'][0] > 0)); n_cnu = len(_u(lambda h: h and h['C'][0] >= 3 and h['C'][1] >= 3))
n_sem = len(_u(lambda h: h is None or (h['apx'] and h['C'][0] + h['F'][0] == 0)) - _u(lambda h: h and h['C'][0] + h['F'][0] > 0))
FUNIL_CARDS, FUNIL_TAB, FUNIL_PTS = funil()
TIT = 'Raio-X do edital PC-TO 2026 Oficial Investigador' if OI else 'Raio-X do edital PC-TO 2026 Delegado'
SUB_ED = ED['edital']
data = dict(
    css=V.css() + open(P + 'scripts/nucleo_cargos.css', encoding='utf-8').read() + open(P + 'scripts/raio_x_pcto26.css', encoding='utf-8').read(),
    title=TIT, cargo=ED['cargo'], eyebrow=f'PC-TO 2026 · {ED["cargo"]} · Cebraspe · prova em {dta(ED["datas"]["prova"])}',
    h1='Raio-X do edital do PC&#8209;TO: Oficial Investigador' if OI else 'Raio-X do edital do PC&#8209;TO: Delegado',
    meta=('Edital nº 1 do PC-TO 2026 para Oficial Investigador (Cebraspe) lido por inteiro: quadro por disciplina contra a previsão, o núcleo das bancas, o PC-MA 2026 e as leis numeradas do edital com o histórico de cobrança.' if OI else
          'Edital nº 1 do PC-TO 2026 para Delegado (Cebraspe) lido por inteiro: quadro por disciplina contra a previsão, o núcleo das bancas, o PC-MA 2026 e as leis numeradas do edital com o histórico de cobrança.'),
    lede=(f'O edital de 17/12/2026 lido item a item e cruzado com o que a base já sabe: o quadro de {T} questões contra a previsão que fizemos em 17/11, contra o PC-MA 2026 e contra o núcleo de disciplinas da Cebraspe e da FGV, '
          'mais as leis numeradas do conteúdo programático com o histórico de cobrança de cada uma.'),
    kpis=f'<div class="k"><b>{T}</b><span>questões, 5 alternativas, {len(Q)} disciplinas</span></div><div class="k"><b>{V_["total"]}</b><span>vagas, {br(apr_total)} aprovados na objetiva ({razao:.1f}×)'.replace('.', ',') + f'</span></div><div class="k"><b>{sal}</b><span>remuneração, {ED["jornada"]} h semanais</span></div><div class="k"><b>{dta(ED["datas"]["prova"])[:5]}/2027</b><span>prova objetiva; inscrições de 11/01 a 01/02/2027</span></div>',
    stack=stackbar(), cards=''.join(cards),
    etapas=etapas_tab(), vagas=vagas_tab(), funil_cards=FUNIL_CARDS, funil_tab=FUNIL_TAB, funil_pts=FUNIL_PTS,
    div_prev=divbars(PREVP, 'a previsão de 17/11'), div_med=divbars(REFS[1][2], 'a média da Cebraspe'), div_ma=divbars(MA, 'o PC-MA 2026'), tab_quadro=tabela_quadro(),
    nucleo=bloco_nucleo(), sh_to=f0(sh_to), sh_c=f0(sh_c), sh_f=f0(sh_f), n_c=n_c, n_f=n_f, n_comum=len(COMUM),
    leis=leis_html, rank=ranking(todos), n_leis=uniq, n_ja=n_ja, n_cnu=n_cnu, n_sem=n_sem, np_c=NP['Cebraspe'], np_f=NP['FGV'],
    dens=densidade(), perfil=tabela_perfil(), mafatos=mafatos, matxt=E(MATXT), malink=MALINK[0], malink_t=E(MALINK[1]), dir=direcionamentos(),
    edital=E(SUB_ED), pagina=ED['pagina'], prev_fora=', '.join(f'{nome(c)} ({q})' for c, q in sorted(PREV_OUT.items(), key=lambda kv: -kv[1])),
    grupo_hist=('agente, investigador e escrivão' if OI else 'Delegado'),
    n_aprov=br(apr_total), gab_ma=('preliminar (reconferir com o definitivo quando sair)' if OI else 'definitivo, com 11 questões anuladas'),
)
if len(sys.argv) < 3:
    print('quadro', Q, 'sum', sum(Q.values())); print('prev', PREV, 'fora', PREV_OUT, 'dentro1', dentro1)
    print('nucleo share TO/C/F', sh_to, sh_c, sh_f, 'n', n_c, n_f)
    for x in NL: print(f"  {x['cod']:5} TO {x['p']:5.1f} C {x['C']['peso']:5.1f} {x['fC']:8} F {x['F']['peso']:5.1f} {x['fF']}")
    print('leis', n_leis, 'únicas', uniq, 'já caiu', n_ja, 'recorrentes', n_cnu, 'sem subtema', n_sem, 'NP', NP)
    for l, h, d in todos: print(' ', d, l['num'], h)
    raise SystemExit
t = open(P + 'scripts/raio_x_pcto26_modelo.html', encoding='utf-8').read()
for k, v in data.items(): t = t.replace('{{' + k + '}}', str(v))
t = t.replace('{{ofd}}', 'oi' if OI else 'del')
assert not re.search(r'\{\{\w+\}\}', t), re.findall(r'\{\{\w+\}\}', t)
open(sys.argv[2], 'w', encoding='utf-8').write('<!DOCTYPE html>\n' + t)
print('ok', len(t))
