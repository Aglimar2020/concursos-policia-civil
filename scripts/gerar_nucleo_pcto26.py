#!/usr/bin/env python3
"""Artefato 'Núcleo de disciplinas do PC-TO 2026': núcleo histórico (Cebraspe × FGV, 2021–2026) contra o edital do PC-TO (Oficial Investigador e Delegado),
com o PC-MA 2026 como referência, núcleo duro, prioridades e leis. Só contagens por disciplina; nenhum enunciado.
Uso: python3 -I scripts/gerar_nucleo_pcto26.py SAIDA.html      (sem SAIDA: imprime números)
Reaproveita o cálculo de scripts/gerar_raio_x_pcto26.py (executado até a seção HTML) e de scripts/nucleo_calculo.py."""
import sys, os, re, html, collections
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
sys.path.insert(0, P + 'scripts')
import raio_x_visual as V

E = html.escape
f1 = lambda x: f'{x:.1f}'.replace('.', ',')
f0 = lambda x: f'{x:.0f}'
SRC = open(P + 'scripts/gerar_raio_x_pcto26.py', encoding='utf-8').read()
SRC = SRC[:SRC.index('# ================================================================ HTML')]
NS = {}
_argv = sys.argv
for cg in ('oi', 'del'):
    ns = {'__file__': P + 'scripts/gerar_raio_x_pcto26.py'}
    sys.argv = ['x', cg, '/dev/null']
    exec(SRC, ns)
    NS[cg] = ns
sys.argv = _argv

NOME = {'LP': 'Língua Portuguesa', 'INF': 'Informática', 'RLM': 'Matemática e raciocínio lógico', 'CONT': 'Contabilidade', 'EST': 'Estatística', 'DH': 'Direitos Humanos',
        'LOC': 'Legislação institucional e regionais', 'DA': 'Dir. Administrativo', 'DC': 'Dir. Constitucional', 'PEN': 'Dir. Penal e leis penais especiais', 'DPP': 'Dir. Processual Penal',
        'CRIM': 'Criminologia', 'DCIV': 'Dir. Civil', 'DEMP': 'Dir. Empresarial', 'DFT': 'Dir. Tributário', 'ML': 'Medicina Legal', 'DAMB': 'Dir. Ambiental', 'ADM': 'Noções de Administração',
        'ETI': 'Ética no serviço público', 'ING': 'Inglês', 'DDIG': 'Dir. Digital', 'DPC': 'Processo Civil', 'DAGR': 'Dir. Agrário'}
nm = lambda c: NOME.get(c, c)
GR = {'PEN': 'd', 'DPP': 'd', 'DC': 'd', 'DA': 'd', 'DCIV': 'd', 'DEMP': 'd', 'DFT': 'd', 'DAMB': 'd', 'LOC': 'e'}
CL = {'duro': ('Núcleo duro', 'nucleo', 1), 'cebr': ('Núcleo da Cebraspe', 'nucleo', 2), 'reduz': ('Núcleo histórico, peso baixo no TO', 'compl', 3),
      'compl': ('Complementar no histórico', 'compl', 4), 'novo': ('Quase sem histórico no cargo', 'ev', 5)}


def dados(cg):
    ns = NS[cg]; OI = cg == 'oi'
    Q, ITENS, T = ns['Q'], ns['ITENS'], ns['T']
    CEN = ns['CEN']
    ma = ns['fundir'](CEN['CEBRASPE_MA26_OI_PROVA' if OI else 'CEBRASPE_MA26'])
    ma['LOC'] = ma.pop('REG', 0) + ma.pop('LI', 0)
    it = dict(ITENS); it['LOC'] = it.get('LI', 0) + it.get('REG', 0)
    rows = []
    for x in ns['NL']:
        c = x['cod']; p = x['p']; C, F = x['C'], x['F']; mv = ma.get(c, 0.0)
        if x['fC'] == 'nucleo' and x['fF'] == 'nucleo': cls = 'duro' if (p >= 5 and mv > 0) else 'reduz'
        elif x['fC'] == 'nucleo': cls = 'cebr' if p >= 5 else 'reduz'
        elif max(C['pres'], F['pres']) < 0.5: cls = 'novo'
        else: cls = 'compl'
        rows.append(dict(cod=c, q=x['q'], p=p, C=C, F=F, fC=x['fC'], fF=x['fF'], ma=mv, cls=cls, itens=it.get(c, 0)))
    rows.sort(key=lambda r: -r['q'])
    # histórico que o edital não traz (peso médio ≥ 1% em alguma banca)
    codes_to = {r['cod'] for r in rows}
    est = ns['est']; fora = {}
    for b in ('Cebraspe', 'FGV'):
        for c, s in est[(ns['GRUPO'], b)]['disc'].items():
            cc = 'PEN' if c in ('DP', 'LPE') else c
            if cc in codes_to or s['peso'] < 1.0: continue
            d = fora.setdefault(cc, {'C': None, 'F': None}); d['C' if b == 'Cebraspe' else 'F'] = s
    fora_l = []
    for c, d in fora.items():
        fora_l.append(dict(cod=c, C=d['C'], F=d['F'], ma=ma.get(c, 0.0)))
    fora_l.sort(key=lambda d: -((d['C']['peso'] if d['C'] else 0) + (d['F']['peso'] if d['F'] else 0)))
    # leis: normas numeradas do edital com contagem histórica
    leis = []
    seen = set()
    for l in ns['ED']['leis']:
        h = ns['hist_lei'](l['num'])
        if h is None or h['apx'] or h['C'][0] + h['F'][0] == 0 or l['num'] in seen: continue
        seen.add(l['num']); leis.append((l, h))
    leis.sort(key=lambda t: -(t[1]['C'][0] + t[1]['F'][0]))
    return dict(ns=ns, OI=OI, Q=Q, T=T, rows=rows, ma=ma, fora=fora_l, leis=leis, n_c=ns['n_c'], n_f=ns['n_f'], NP=ns['NP'],
                est=est, grupo=ns['GRUPO'], ed=ns['ED'], vag=ns['ED']['vagas'], apr=sum(ns['ED']['objetiva']['aprovados'].values()))


D = {cg: dados(cg) for cg in ('oi', 'del')}


def soma(d, *cls): return sum(r['q'] for r in d['rows'] if r['cls'] in cls)
def lista_nomes(rs):
    n = [nm(r['cod']) for r in rs]
    return n[0] if len(n) == 1 else ', '.join(n[:-1]) + ' e ' + n[-1]
def por(d, cls): return [r for r in d['rows'] if r['cls'] == cls]


# ------------------------------------------------------------ bloco de barras (TO × Cebraspe × FGV × PC-MA)
def verdict(a, c):
    dd = a - c
    if abs(dd) <= 2: return 'alinhado ao histórico da Cebraspe', 'ev'
    return ('acima do histórico da Cebraspe', 'nucleo') if dd > 0 else ('abaixo do histórico da Cebraspe', 'compl')


def barras(d):
    mx = max(max(r['p'], r['C']['peso'], r['F']['peso'], r['ma']) for r in d['rows']) or 1
    h = ('<div class="nzh"><span>Disciplina</span><span><i style="--c:var(--ink)"></i>Edital do TO<i style="--c:var(--gb)"></i>Cebraspe histórico<i style="--c:var(--gd)"></i>FGV histórico'
         '<i style="--c:var(--ge)"></i>PC-MA 2026</span><span>Leitura</span></div>')
    out = h
    ch = lambda f: {'nucleo': 'núcleo', 'compl': 'complementar', 'eventual': 'eventual'}[f]
    for r in d['rows']:
        lab, tc, _ = CL[r['cls']]
        v, vc = verdict(r['p'], r['C']['peso'])
        bars = ''.join(f'<span class="nb"><i style="width:{val / mx * 100:.1f}%;background:{col}"></i><b>{f1(val)}%</b></span>' for val, col in
                       ((r['p'], 'var(--ink)'), (r['C']['peso'], 'var(--gb)'), (r['F']['peso'], 'var(--gd)'), (r['ma'], 'var(--ge)')))
        out += (f'<div class="nz"><div class="nm"><span class="dot {GR.get(r["cod"], "b")}"></span><b>{E(nm(r["cod"]))}</b><span class="sub"> · {r["q"]} questões</span></div><div class="nbs">{bars}</div>'
                f'<div class="nv"><span class="tier t-{tc}">{lab}</span><span class="sub">{v}. Cebraspe: {ch(r["fC"])} em {f0(r["C"]["pres"] * 100)}% das provas · FGV: {ch(r["fF"])} em {f0(r["F"]["pres"] * 100)}%</span></div></div>')
    return out


def tab_prioridade(d):
    """Ordem de estudo: um bloco por classe."""
    OI = d['OI']; T = d['T']
    linhas = []
    pr = 1
    for cls in ('duro', 'cebr', 'reduz', 'compl', 'novo'):
        rs = por(d, cls)
        if not rs: continue
        q = sum(r['q'] for r in rs)
        det = '; '.join(f'<b>{E(nm(r["cod"]))}</b> {r["q"]} q (Cebraspe {f1(r["C"]["peso"])}%, FGV {f1(r["F"]["peso"])}%, MA {f1(r["ma"])}%)' for r in rs)
        why = {
            'duro': 'Núcleo das duas bancas, com 5% ou mais do edital e presente no PC-MA 2026. É o que mais se repete em qualquer banca e dá a base de nota.',
            'cebr': 'Núcleo na Cebraspe, banca do TO, mas não na FGV. Pesam 5% ou mais no edital: vale estudar mesmo sem garantia de que a banca repita o peso histórico.',
            'reduz': 'Foi núcleo no histórico, mas o edital do TO dá menos de 5%. Estude o essencial; não é onde a prova se decide.',
            'compl': 'Peso histórico de 2% a 5% e presença média. Rende na medida do edital, depois do núcleo.',
            'novo': 'Disciplinas que as provas do cargo quase não cobram (presença abaixo de 50%). O edital as trouxe: o histórico não ajuda a prever o assunto, só o programa.'}[cls]
        label = CL[cls][0]
        linhas.append(f'<tr><td class="n"><b>{pr}º</b></td><td><span class="tier t-{CL[cls][1]}">{label}</span></td><td class="n"><b>{q}</b><div class="sub">{f0(100 * q / T)}%</div></td><td>{det}<div class="sub" style="margin-top:6px">{why}</div></td></tr>')
        pr += 1
    return ('<div class="tw"><table class="pri"><thead><tr><th class="n">Ordem</th><th>Grupo</th><th class="n">Questões</th><th>Disciplinas (questões no edital e pesos históricos)</th></tr></thead><tbody>'
            + ''.join(linhas) + '</tbody></table></div>')


def contra_ma(d):
    OI = d['OI']; rows = d['rows']
    sobe = sorted([(r['q'] - r['ma'] * d['T'] / 100, r) for r in rows if r['q'] - r['ma'] * d['T'] / 100 >= 2 * d['T'] / 100 * 1 or r['q'] - r['ma'] * d['T'] / 100 >= 2], key=lambda t: -t[0])
    # diferenças em pontos percentuais da prova (comparáveis entre 80 e 100 questões)
    dif = sorted([(r['p'] - r['ma'], r) for r in rows], key=lambda t: t[0])
    sobe = [t for t in reversed(dif) if t[0] >= 2.5]
    desce = [t for t in dif if t[0] <= -2.5]
    sumiu = [x for x in d['fora'] if x['ma'] > 0]
    def li(t, sinal): return f'<li><b>{E(nm(t[1]["cod"]))}</b>: {f1(t[1]["p"])}% no TO contra {f1(t[1]["ma"])}% no PC-MA <span class="sub">({sinal}{f1(abs(t[0]))} p.p.)</span></li>'
    a = ''.join(li(t, '+') for t in sobe) or '<li>Nenhuma disciplina sobe mais de 2,5 pontos percentuais.</li>'
    b = ''.join(li(t, '−') for t in desce) or '<li>Nenhuma disciplina cai mais de 2,5 pontos percentuais.</li>'
    c = ''.join(f'<li><b>{E(nm(x["cod"]))}</b>: {f1(x["ma"])}% no PC-MA 2026, fora do edital do TO <span class="sub">(histórico: Cebraspe {f1(x["C"]["peso"]) if x["C"] else "0,0"}%, FGV {f1(x["F"]["peso"]) if x["F"] else "0,0"}%)</span></li>' for x in sumiu)
    out = f'<div class="grid2"><div class="card"><h3>Sobe em relação ao Maranhão</h3><ul class="plain">{a}</ul></div><div class="card"><h3>Cai em relação ao Maranhão</h3><ul class="plain">{b}</ul></div>'
    if c: out += f'<div class="card"><h3>Cobrado no Maranhão e fora do edital do TO</h3><ul class="plain">{c}</ul></div>'
    return out + '</div><p class="sub">p.p. = pontos percentuais da prova; assim se comparam provas de 80 e 100 questões. O PC-MA 2026 é a prova aplicada mais recente da Cebraspe no cargo e também entra na média histórica.</p>'


def fora_tab(d):
    if not d['fora']: return ''
    tr = ''
    for x in d['fora']:
        c, f = x['C'], x['F']
        tr += (f'<tr><td><b>{E(nm(x["cod"]))}</b></td><td class="n">{f1(c["peso"]) + "%" if c else "–"}<div class="sub">{f0(c["pres"] * 100) + "% das provas" if c else ""}</div></td>'
               f'<td class="n">{f1(f["peso"]) + "%" if f else "–"}<div class="sub">{f0(f["pres"] * 100) + "% das provas" if f else ""}</div></td><td class="n">{f1(x["ma"])}%</td></tr>')
    return ('<div class="tw"><table><thead><tr><th>Disciplina</th><th class="n">Cebraspe histórico</th><th class="n">FGV histórico</th><th class="n">PC-MA 2026</th></tr></thead><tbody>' + tr + '</tbody></table></div>')


def ranking_leis(d, n=8):
    top = d['leis'][:n]
    mx = (top[0][1]['C'][0] + top[0][1]['F'][0]) or 1
    li = ''
    for l, h in top:
        qc, pc = h['C']; qf, pf = h['F']
        num = l['num'] if l['num'].startswith('Decreto') else f'Lei {l["num"]}'
        rec = ' <span class="tier t-nucleo">recorrente na Cebraspe</span>' if qc >= 3 and pc >= 3 else ''
        li += (f'<li><span class="rk-n"><b>{E(l["nome"].split(" (")[0])}</b><span class="sub"> · {E(num)}</span>{rec}</span>'
               f'<span class="rk-b"><i style="width:{100 * (qc + qf) / mx:.0f}%"></i><b>{qc + qf}</b></span>'
               f'<span class="sub rk-s">Cebraspe {qc} questões em {pc} de {d["NP"]["Cebraspe"]} provas · FGV {qf} em {pf} de {d["NP"]["FGV"]} · no edital: {E(l["item"])}</span></li>')
    return f'<ol class="rank">{li}</ol>'


def cobertura(d):
    out = '<div class="chips">'
    for b in ('Cebraspe', 'FGV'):
        e = d['est'][(d['grupo'], b)]
        out += f'<p><b>{b}</b> · {e["n"]} provas: ' + ' '.join(f'<span class="qc{" oi" if "oficial" in p["cargo"].lower() else ""}" title="{E(p["nome"])}">{p["uf"]} {p["ano_prova"]} · {p["total"]}</span>' for p in e['provas']) + '</p>'
    return out + '</div>'


# ------------------------------------------------------------ textos de conclusão (todos os números vêm do cálculo)
def conclusao(cg):
    d = D[cg]; OI = d['OI']; T = d['T']; ns = d['ns']
    duro = por(d, 'duro'); cebr = por(d, 'cebr'); reduz = por(d, 'reduz'); novo = por(d, 'novo'); compl = por(d, 'compl')
    q_duro = soma(d, 'duro'); q_cebr = soma(d, 'cebr')
    R = {r['cod']: r for r in d['rows']}
    pts = []
    if OI:
        i = R['INF']; p_ = R['PEN']; rl = R['RLM']
        pts.append(('Informática é a maior aposta do edital.', f'{i["q"]} questões ({f1(i["p"])}%), contra {f1(i["C"]["peso"])}% na Cebraspe, {f1(i["F"]["peso"])}% na FGV e {f1(i["ma"])}% no PC-MA. É núcleo nas duas bancas (presença de {f0(i["C"]["pres"] * 100)}% e {f0(i["F"]["pres"] * 100)}%), mas o TO pesa quase o dobro do histórico. O programa é de investigação digital e rende {f1(i["q"] / i["itens"])} questão por item.'))
        pts.append(('O Direito Penal encolhe, mas segue sendo núcleo.', f'{p_["q"]} questões ({f1(p_["p"])}%) contra {f1(p_["C"]["peso"])}% na Cebraspe, {f1(p_["F"]["peso"])}% na FGV e {f1(p_["ma"])}% no PC-MA. O edital reúne Penal e leis penais especiais nessa disciplina, com {p_["itens"]} itens: estude as leis pela frequência histórica (seção de leis).'))
        pts.append(('Matemática e raciocínio lógico, Contabilidade e Estatística vêm da tradição da Cebraspe.', f'São núcleo só na Cebraspe e somam {q_cebr} questões ({f0(100 * q_cebr / T)}%) no TO. Na FGV, Estatística pesa {f1(R["EST"]["F"]["peso"])}% e Raciocínio lógico {f1(R["RLM"]["F"]["peso"])}%. Raciocínio lógico passa de {f1(rl["C"]["peso"])}% de peso histórico para {f1(rl["p"])}% no edital.'))
        pts.append(('Reserve pouco tempo para o que o histórico trazia e o edital cortou.', ', '.join(f'{nm(x["cod"])} (Cebraspe {f1(x["C"]["peso"]) if x["C"] else "0,0"}%, FGV {f1(x["F"]["peso"]) if x["F"] else "0,0"}%)' for x in d['fora'][:4]) + '. Nenhuma dessas disciplinas está no programa do TO.'))
    else:
        p_ = R['PEN']; dp = R['DPP']; lp = R['LP']; inf = R['INF']; ml = R['ML']
        pts.append(('Penal, Processual Penal, Constitucional e Administrativo formam o núcleo duro.', f'{q_duro} questões ({f0(100 * q_duro / T)}%): Penal {p_["q"]}, Processual Penal {dp["q"]}, Constitucional {R["DC"]["q"]} e Administrativo {R["DA"]["q"]}. São as quatro matérias que as duas bancas tratam como núcleo do Delegado e as mesmas que a discursiva do TO cobra (a peça vale 70 dos 100 pontos), então o estudo rende duas vezes.'))
        pts.append(('Processual Penal pesa mais que no histórico da Cebraspe.', f'{dp["q"]} questões ({f1(dp["p"])}%) contra {f1(dp["C"]["peso"])}% na Cebraspe e {f1(dp["F"]["peso"])}% na FGV; o PC-MA teve {f1(dp["ma"])}%. O Penal ({f1(p_["p"])}%) fica na média da Cebraspe ({f1(p_["C"]["peso"])}%) e abaixo da FGV ({f1(p_["F"]["peso"])}%).'))
        pts.append(('Português e Informática são novidade no cargo.', f'Somam {lp["q"] + inf["q"]} questões. Nas provas de Delegado da Cebraspe aparecem em {f0(lp["C"]["pres"] * 100)}% (Português, peso médio {f1(lp["C"]["peso"])}%) e {f0(inf["C"]["pres"] * 100)}% (Informática, {f1(inf["C"]["peso"])}%) das provas, e a FGV não os cobra no Delegado. O PC-MA 2026 não tem nenhum dos dois. O conteúdo é pequeno ({lp["itens"]} e {inf["itens"]} itens): bom retorno por hora.'))
        pts.append(('Medicina Legal e Criminologia perdem espaço.', f'Medicina Legal é núcleo nas duas bancas ({f1(ml["C"]["peso"])}% na Cebraspe e {f1(ml["F"]["peso"])}% na FGV), mas o TO dá {ml["q"]} questões; o PC-MA deu {f1(ml["ma"])}. Criminologia fica com {R["CRIM"]["q"]}, contra {f1(R["CRIM"]["ma"])} no Maranhão. Direitos Humanos, que pesa {f1(d["fora"][0]["F"]["peso"]) if d["fora"] and d["fora"][0]["F"] else "0,0"}% na FGV e {f1(next((x["ma"] for x in d["fora"] if x["cod"] == "DH"), 0))}% no PC-MA, não está no edital.'))
    return pts


def secao_conclusao(cg):
    d = D[cg]; OI = d['OI']; T = d['T']
    duro = por(d, 'duro'); q_duro = soma(d, 'duro'); q_cebr = soma(d, 'cebr')
    nom = 'Oficial Investigador' if OI else 'Delegado'
    abre = (f'<p class="lede2"><b>Núcleo duro do {nom}: {lista_nomes(duro)}</b> ({len(duro)} disciplinas, {q_duro} de {T} questões, {f0(100 * q_duro / T)}% da prova).</p>')
    if OI:
        abre += (f'<p>Somando as disciplinas que são núcleo só na Cebraspe ({lista_nomes(por(d, "cebr"))}), o conjunto chega a <b>{q_duro + q_cebr} questões ({f0(100 * (q_duro + q_cebr) / T)}%)</b>. '
                 f'A Cebraspe é a banca do concurso, então esse é o conjunto que mais merece horas.</p>')
    else:
        abre += (f'<p>Com Direito Civil (núcleo só na Cebraspe, {por(d, "cebr")[0]["q"]} questões) e Medicina Legal (núcleo nas duas, mas só {por(d, "reduz")[0]["q"]} questões no TO), o histórico cobre <b>{q_duro + q_cebr + soma(d, "reduz")} questões ({f0(100 * (q_duro + q_cebr + soma(d, "reduz")) / T)}%)</b>. '
                 f'O restante é complementar ou novo no cargo.</p>')
    pts = ''.join(f'<div class="dir"><b>{E(a)}</b><span>{E(b)}</span></div>' for a, b in conclusao(cg))
    return abre + '<h3 class="h3">Ordem de estudo sugerida</h3>' + tab_prioridade(d) + '<h3 class="h3">O que o histórico e o PC-MA dizem sobre este edital</h3>' + pts


def kpis():
    o, dl = D['oi'], D['del']
    qo = soma(o, 'duro'); qd = soma(dl, 'duro')
    return (f'<div class="k"><b>{qo} de {o["T"]}</b><span>questões do Oficial Investigador no núcleo duro ({f0(100 * qo / o["T"])}%)</span></div>'
            f'<div class="k"><b>{qd} de {dl["T"]}</b><span>questões do Delegado no núcleo duro ({f0(100 * qd / dl["T"])}%)</span></div>'
            f'<div class="k"><b>{len(por(o, "duro"))} · {len(por(dl, "duro"))}</b><span>disciplinas no núcleo duro (OI · Delegado)</span></div>'
            f'<div class="k"><b>{o["n_c"] + o["n_f"]} · {dl["n_c"] + dl["n_f"]}</b><span>provas no histórico (OI · Delegado), Cebraspe e FGV</span></div>')


PROVAS_TXT = {cg: f'{D[cg]["n_c"]} da Cebraspe e {D[cg]["n_f"]} da FGV' for cg in D}
data = dict(
    css=V.css() + open(P + 'scripts/nucleo_cargos.css', encoding='utf-8').read() + open(P + 'scripts/raio_x_pcto26.css', encoding='utf-8').read() + open(P + 'scripts/nucleo_pcto26.css', encoding='utf-8').read(),
    kpis=kpis(),
    conc_oi=secao_conclusao('oi'), conc_del=secao_conclusao('del'),
    bar_oi=barras(D['oi']), bar_del=barras(D['del']),
    ma_oi=contra_ma(D['oi']), ma_del=contra_ma(D['del']),
    fora_oi=fora_tab(D['oi']), fora_del=fora_tab(D['del']),
    leis_oi=ranking_leis(D['oi']), leis_del=ranking_leis(D['del']),
    cob_oi=cobertura(D['oi']), cob_del=cobertura(D['del']),
    pt_oi=PROVAS_TXT['oi'], pt_del=PROVAS_TXT['del'],
    ap_oi=f'{D["oi"]["vag"]["total"]}', ap_del=f'{D["del"]["vag"]["total"]}',
)
if len(sys.argv) < 2:
    for cg in D:
        d = D[cg]; print('==', cg, 'T', d['T'])
        for r in d['rows']: print(f"  {r['cod']:5} {r['cls']:6} q{r['q']:3} TO {r['p']:5.1f} C {r['C']['peso']:5.1f} F {r['F']['peso']:5.1f} MA {r['ma']:5.1f}")
        print('  duro', soma(d, 'duro'), 'cebr', soma(d, 'cebr'), 'reduz', soma(d, 'reduz'), 'compl', soma(d, 'compl'), 'novo', soma(d, 'novo'))
        print('  fora', [(x['cod'], round(x['C']['peso'], 1) if x['C'] else 0, round(x['F']['peso'], 1) if x['F'] else 0, x['ma']) for x in d['fora']])
        print('  leis', [(l['num'], h['C'][0], h['F'][0]) for l, h in d['leis'][:8]])
    raise SystemExit
t = open(P + 'scripts/nucleo_pcto26_modelo.html', encoding='utf-8').read()
for k, v in data.items(): t = t.replace('{{' + k + '}}', str(v))
assert not re.search(r'\{\{\w+\}\}', t), re.findall(r'\{\{\w+\}\}', t)
open(sys.argv[1], 'w', encoding='utf-8').write('<!DOCTYPE html>\n' + t)
print('ok', len(t))
