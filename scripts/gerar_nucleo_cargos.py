#!/usr/bin/env python3
"""Gera o artefato 'Núcleo de disciplinas por cargo' (Cebraspe × FGV, provas de 2021 a 2026).
Uso: python3 -I scripts/gerar_nucleo_cargos.py SAIDA.html
Dados: dados/provas/questoes.csv e provas.json via scripts/nucleo_calculo.py. Só contagens por disciplina."""
import sys, os, html, json
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
sys.path.insert(0, P + 'scripts')
import raio_x_visual as V
import nucleo_calculo as N

E = html.escape
sel, disc = N.carregar(); est = N.estatisticas(sel)
CURTO = {'LP': 'Português', 'INF': 'Informática', 'DC': 'Dir. Constitucional', 'DP': 'Dir. Penal', 'DPP': 'Proc. Penal', 'LOC': 'Leg. institucional e regionais',
         'DA': 'Dir. Administrativo', 'CONT': 'Contabilidade', 'LPE': 'Leg. Penal Especial', 'RLM': 'Raciocínio lógico', 'EST': 'Estatística', 'DH': 'Direitos Humanos',
         'ML': 'Medicina Legal', 'ADM': 'Administração', 'CRIM': 'Criminologia', 'ETI': 'Ética', 'ING': 'Inglês', 'DAMB': 'Dir. Ambiental', 'DFT': 'Dir. Fin. e Tributário',
         'ARQ': 'Arquivologia', 'DCIV': 'Dir. Civil', 'DPC': 'Proc. Civil', 'DEMP': 'Dir. Empresarial', 'DDIG': 'Dir. Digital', 'DAGR': 'Dir. Agrário', 'ATU': 'Atualidades', 'DEL': 'Dir. Eleitoral'}
CLS = {'comum': ('Núcleo nas duas', 'nucleo'), 'so_cebraspe': ('Núcleo só na Cebraspe', 'nucleo'), 'so_fgv': ('Núcleo só na FGV', 'nucleo'),
       'compl_ambas': ('Complementar', 'compl'), 'uma_banca': ('Só uma banca cobra', 'ev'), 'eventual': ('Eventual', 'ev')}
f1 = lambda x: f'{x:.1f}'.replace('.', ',')
f0 = lambda x: f'{x:.0f}'
nome = lambda c: CURTO.get(c, disc[c]['nome'])
CG = dict(N.CARGOS)
ID = {'investigador_agente': 'inv', 'escrivao': 'esc', 'delegado': 'del'}
CRU = {cg: N.cruzar(est, cg) for cg, _ in N.CARGOS}


def share(lin, cls_set, banca):
    k = 'pc' if banca == 'Cebraspe' else 'pf'
    return sum(x[k] for x in lin if x['cls'] in cls_set)


def tier_chip(f):
    t = {'nucleo': ('núcleo', 'nucleo'), 'compl': ('complementar', 'compl'), 'eventual': ('eventual', 'ev'), 'ausente': ('não cai', 'ev')}[f]
    return f'<span class="tier t-{t[1]}">{t[0]}</span>'


def butterfly(lin, minimo=0.0):
    mx = max(max(x['pc'], x['pf']) for x in lin) or 1
    out = ('<div class="bfh"><span></span><span class="bfl"><i style="--c:var(--gb)"></i>Cebraspe (peso médio, % das questões)</span>'
           '<span class="bfr"><i style="--c:var(--gd)"></i>FGV</span><span></span></div>')
    for x in lin:
        if x['pc'] < minimo and x['pf'] < minimo and x['cls'] not in ('comum', 'so_cebraspe', 'so_fgv'): continue
        lab, tcls = CLS[x['cls']]
        def side(v, f, col, left):
            w = v / mx * 100
            bar = f'<i class="bar f-{f}" style="width:{w:.1f}%;--c:{col}"></i>'
            num = f'<b>{f1(v)}%</b>' if v else '<b class="z">não cai</b>'
            return f'<span class="tr {"l" if left else "r"}">{num + bar if left else bar + num}</span>'
        out += (f'<div class="bf"><div class="nm">{E(nome(x["cod"]))}</div>{side(x["pc"], x["fa"], "var(--gb)", True)}{side(x["pf"], x["fb"], "var(--gd)", False)}'
                f'<div class="cl"><span class="tier t-{tcls}">{lab}</span></div></div>')
    return out


def lista(lin, cargo_nome):
    grupos = [('Núcleo nas duas bancas', ['comum']), ('Núcleo só em uma banca', ['so_cebraspe', 'so_fgv']), ('Complementares', ['compl_ambas']), ('Eventuais ou de uma banca só', ['uma_banca', 'eventual'])]
    out = '<div class="grid2">'
    for t, cl in grupos:
        itens = [x for x in lin if x['cls'] in cl]
        if not itens: continue
        li = ''
        for x in itens:
            tag = ''
            if x['cls'] == 'so_cebraspe': tag = ' <span class="sub">(Cebraspe)</span>'
            if x['cls'] == 'so_fgv': tag = ' <span class="sub">(FGV)</span>'
            if x['cls'] == 'uma_banca': tag = ' <span class="sub">(' + ('Cebraspe' if x['b'] is None else 'FGV') + ')</span>'
            li += f'<li><b>{E(nome(x["cod"]))}</b>{tag}<span class="sub"> · C {f1(x["pc"])}% · F {f1(x["pf"])}%</span></li>'
        out += f'<div class="card"><h3>{t}</h3><ul class="plain">{li}</ul></div>'
    return out + '</div>'


def detalhe(cg):
    rows = ''
    for x in CRU[cg]:
        def c(s): return (f'<td class="n">{f1(s["peso"])}%</td><td class="n">{f0(s["pres"]*100)}%</td><td class="n">{f1(s["pmin"])}–{f1(s["pmax"])}%</td>' if s else '<td class="n">–</td><td class="n">–</td><td class="n">–</td>')
        rows += f'<tr><td>{E(nome(x["cod"]))}</td>{c(x["a"])}{c(x["b"])}</tr>'
    return ('<details class="dt"><summary>Ver a tabela com peso médio, presença e variação</summary><div class="tw"><table><thead><tr><th rowspan="2">Disciplina</th><th colspan="3" class="n">Cebraspe</th><th colspan="3" class="n">FGV</th></tr>'
            '<tr><th class="n">Peso médio</th><th class="n">Presença</th><th class="n">Menor–maior</th><th class="n">Peso médio</th><th class="n">Presença</th><th class="n">Menor–maior</th></tr></thead><tbody>' + rows + '</tbody></table></div>'
            '<p class="sub">Peso = % das questões da prova. Presença = % das provas em que a disciplina aparece. Menor–maior = menor e maior peso entre as provas.</p></details>')


# ---------------- cobertura
def cobertura():
    out = '<div class="tw"><table><thead><tr><th>Cargo</th><th>Banca</th><th class="n">Provas</th><th>Quais (UF, ano da prova, nº de questões)</th></tr></thead><tbody>'
    for cg, nm in N.CARGOS:
        for b in N.BANCAS:
            e = est.get((cg, b))
            if not e: continue
            chips = ''.join(f'<span class="qc{" oi" if "oficial" in p["cargo"].lower() else ""}" title="{E(p["nome"])}">{p["uf"]} {p["ano_prova"]} · {p["total"]}</span> ' for p in e['provas'])
            aviso = ' <span class="tier t-ev">amostra mínima</span>' if e['n'] == 1 else ''
            out += f'<tr><td>{E(nm)}</td><td>{b}</td><td class="n">{e["n"]}{aviso}</td><td class="chips">{chips}</td></tr>'
    return out + '</tbody></table></div>'


MINI = {'LP': 'Port.', 'INF': 'Inf.', 'DC': 'Const.', 'DP': 'Penal', 'DPP': 'Proc. Penal', 'LOC': 'Leg. inst. e reg.', 'DA': 'Adm.', 'CONT': 'Cont.', 'LPE': 'Leg. Pen. Esp.', 'RLM': 'Rac. lóg.', 'EST': 'Est.', 'DH': 'Dir. Hum.', 'ML': 'Med. Legal', 'ADM': 'Noç. Adm.'}
# ---------------- matriz prova × disciplina (investigador)
def matriz():
    cols = [x['cod'] for x in CRU['investigador_agente'] if x['media'] >= 2.0]
    ps = sorted([p for p in sel.values() if p['grupo_cargo'] == 'investigador_agente'], key=lambda p: (p['banca'], p['ano_prova'], p['id']))
    mx = 22.0
    out = '<div class="tw"><table class="mt"><thead><tr><th>Prova</th>' + ''.join(f'<th class="n" title="{E(disc[c]["nome"])}">{E(MINI.get(c, nome(c)))}</th>' for c in cols) + '<th class="n">Total</th></tr></thead><tbody>'
    prev = None
    for p in ps:
        if p['banca'] != prev:
            out += f'<tr class="sep"><td colspan="{len(cols)+2}">{p["banca"]}</td></tr>'; prev = p['banca']
        oi = ' <span class="tier t-nucleo">OI</span>' if 'oficial' in p['cargo'].lower() else ''
        cg = p['cargo'].replace(' de Polícia', '').replace(' de Investigação', '')
        out += f'<tr><td>{p["uf"]} {p["ano_prova"]} · {E(cg)}{oi}</td>'
        for c in cols:
            v = 100 * p['cont'].get(c, 0) / p['total']
            a = 0 if v == 0 else 12 + 70 * min(v, mx) / mx
            out += f'<td class="n" style="--a:{a:.0f}%" title="{p["cont"].get(c, 0)} questões">{f0(v) if v else ""}</td>'
        out += f'<td class="n">{p["total"]}</td></tr>'
    return out + '</tbody></table></div><p class="sub">Cada célula é o % das questões da prova. A cor segue o peso. O total é o número de questões da prova.</p>'


inv = CRU['investigador_agente']; dele = CRU['delegado']; esc = CRU['escrivao']
com_inv = [x for x in inv if x['cls'] == 'comum']; com_del = [x for x in dele if x['cls'] == 'comum']; com_esc = [x for x in esc if x['cls'] == 'comum']
sc_inv = [x for x in inv if x['cls'] == 'so_cebraspe']
n_prov = len(sel); n_c = sum(1 for p in sel.values() if p['banca'] == 'Cebraspe'); n_f = n_prov - n_c
n_inv = sum(1 for p in sel.values() if p['grupo_cargo'] == 'investigador_agente')
sh_inv_c = share(inv, {'comum'}, 'Cebraspe'); sh_inv_f = share(inv, {'comum'}, 'FGV')
sh_del_c = share(dele, {'comum'}, 'Cebraspe'); sh_del_f = share(dele, {'comum'}, 'FGV')
join = lambda xs: ', '.join(nome(x['cod']) for x in xs[:-1]) + ' e ' + nome(xs[-1]['cod']) if len(xs) > 1 else nome(xs[0]['cod'])
# maiores diferenças entre bancas (investigador, disciplinas presentes nas duas)
amb = [x for x in inv if x['a'] and x['b']]
d_f = max(amb, key=lambda x: x['pf'] - x['pc']); d_c = max(amb, key=lambda x: x['pc'] - x['pf'])
# provas nomeadas Oficial Investigador
oi = [p for p in sel.values() if 'oficial' in p['cargo'].lower() and p['grupo_cargo'] == 'investigador_agente']
oi_txt = ''
for p in sorted(oi, key=lambda p: p['ano_prova']):
    nuc = sum(p['cont'].get(x['cod'], 0) for x in com_inv) / p['total'] * 100
    top = sorted(p['cont'].items(), key=lambda kv: -kv[1])[:4]
    oi_txt += f'{p["uf"]} {p["ano_prova"]} ({p["banca"]}): {f0(nuc)}% das questões no núcleo comum; mais cobradas: ' + ', '.join(f'{nome(c)} {f0(100*q/p["total"])}%' for c, q in top) + '. '

arq = next(x for x in esc if x['cod'] == 'ARQ'); adm = next(x for x in esc if x['cod'] == 'ADM')
cards = [
    ('{}'.format(len(com_inv)), 'disciplinas no núcleo das duas bancas (investigador)',
     f'{join(com_inv)}. Juntas valem {f0(sh_inv_c)}% das questões na Cebraspe e {f0(sh_inv_f)}% na FGV.',
     'Núcleo = disciplina presente em pelo menos 80% das provas do cargo e com peso médio de pelo menos 5% das questões, nas duas bancas.'),
    (f'{len(sc_inv)}', 'disciplinas que só a Cebraspe trata como núcleo',
     f'{join(sc_inv)}. Na FGV, ' + '; '.join(f'{nome(x["cod"])} pesa {f1(x["pf"])}%' for x in sc_inv) + '.',
     'A FGV não tem nenhuma disciplina de núcleo que a Cebraspe trate como menor: o núcleo da FGV está todo contido no da Cebraspe.' if not [x for x in inv if x['cls'] == 'so_fgv'] else ''),
    (f'{f0(d_f["pf"]-d_f["pc"])} p.p.', f'{nome(d_f["cod"])}: a maior diferença a favor da FGV',
     f'{f1(d_f["pf"])}% das questões na FGV contra {f1(d_f["pc"])}% na Cebraspe. A maior diferença a favor da Cebraspe é {nome(d_c["cod"])}: {f1(d_c["pc"])}% contra {f1(d_c["pf"])}%.',
     'p.p. = pontos percentuais. Diferença entre os pesos médios das provas de investigador, agente e oficial investigador.'),
    (f'{len(com_del)}', 'disciplinas no núcleo das duas bancas (delegado)',
     f'{join(com_del)}: {f0(sh_del_c)}% das questões na Cebraspe e {f0(sh_del_f)}% na FGV. Direito Civil é núcleo só na Cebraspe e Direitos Humanos só na FGV.',
     'Delegado tem 9 provas da Cebraspe e 5 da FGV no período.'),
    (f'{len(com_esc)}', 'disciplinas no núcleo das duas bancas (escrivão)',
     f'{join(com_esc)}. Atenção: a FGV tem uma única prova de escrivão (PC-AM 2022), então o núcleo dela é só um retrato, não uma regra.',
     f'Nessa prova a FGV dá 12,5% a Arquivologia e 12,5% a Administração. A Cebraspe cobra Arquivologia em {f0(arq["a"]["pres"]*100)}% das provas de escrivão ({f1(arq["a"]["peso"])}% em média) e Administração em {f0(adm["a"]["pres"]*100)}% ({f1(adm["a"]["peso"])}%).'),
    ('2', 'provas com o nome Oficial Investigador', oi_txt.strip(), 'São só duas provas, por isso o núcleo é calculado sobre toda a família investigador, agente e inspetor.'),
]
cards_html = ''.join(f'<div class="fc2"><div class="big">{b}</div><h3>{E(h)}</h3><p>{E(p)}</p>' + (f'<details><summary>Ver detalhe</summary><p>{E(d)}</p></details>' if d else '') + '</div>' for b, h, p, d in cards)

pr = lambda i, c: 100 * sel[i]['cont'].get(c, 0) / sel[i]['total']
FOGEM = (f"PC-PR 2026 Agente (FGV) põe {f0(pr('PCPR26_AGT','LP') + pr('PCPR26_AGT','INF'))}% das questões em Português e Informática e só {f0(pr('PCPR26_AGT','DP'))}% em Direito Penal. "
         f"As duas provas da PC-RJ 2022 (FGV) dão {f0(pr('PCRJ22_INV','LP'))}% ao Português e quase não têm legislação institucional e regional (Inspetor {f0(pr('PCRJ22_INSP','LOC'))}%, Investigador {f0(pr('PCRJ22_INV','LOC'))}%). "
         'Nas demais provas o núcleo aparece com pesos parecidos.')
# ---------------- leis específicas
import csv, re
import nucleo_leis as L
leis_tab, leis_rank, leis_st = L.montar(sel, P, n_prov)
def _q(cod, ini):
    for r_ in L.CAT[cod]['rows']:
        if r_[0].startswith(ini): return sum(L.contar(sel, L.carregar_linhas(sel, P)[1], L.CAT[cod]['discs'], set(r_[2]))[:2])
TXT = {
 'DC': f'A Constituição é a norma central; as leis aparecem como apoio dos remédios e do controle de constitucionalidade. Depois dos direitos e garantias, os blocos que mais geram questão são a segurança pública (art. 144) e a ordem social, com {_q("DC", "Segurança pública")} e {_q("DC", "Ordem social")} questões.',
 'DP': 'Todas as questões vêm do Código Penal. A Parte Especial (pessoa, patrimônio, dignidade sexual e administração pública) é maior que a Parte Geral. As leis abaixo do código entram como cobrança própria em Legislação Penal Especial.',
 'DPP': 'O Código de Processo Penal concentra a disciplina, com peso especial em inquérito policial, prisões e cautelares e provas. A Lei 13.964/2019 (pacote anticrime) reescreveu cadeia de custódia, audiência de custódia e juiz das garantias.',
 'LI': 'Aqui cada UF cobra a sua lei. A base só registra o número quando o assunto da questão o traz (MG, PE) ou quando o edital o cita (PI). Para as outras UFs, o número deve ser conferido no edital. A Lei 14.735/2023 é a única norma nacional dessa disciplina.',
 'DA': 'Cobrança concentrada em poderes administrativos, responsabilidade civil, agentes públicos, improbidade e licitações (Lei 14.133/2021). Em algumas provas as leis da carreira (Lei 14.735/2023, Lei 4.878/1965, estatuto estadual) caem aqui, e não em Legislação institucional.',
 'LPE': 'É a disciplina em que o número da lei decide a questão. Maria da Penha, abuso de autoridade, drogas, organizações criminosas e crimes hediondos concentram a maior parte; a FGV carrega mais em Maria da Penha (11 de 13).',
}
leis_blocos = ''.join(L.bloco(c, leis_tab[c], leis_st[c], E(TXT[c])) for c in L.ORDEM)
_ids = {i for i, p_ in sel.items() if p_['grupo_cargo'] == 'investigador_agente'}
_rows = [r for r in csv.DictReader(open(P + 'dados/provas/questoes.csv', encoding='utf-8')) if r['prova_id'] in _ids]
n_q = len(_rows)
n_num = sum(1 for r in _rows if re.search(r'(Lei|LC|Decreto|EC)\s*(n[ºo°.]*\s*)?\d[\d./]*', r['assunto'] + ' ' + r['subtema']))
leis_nota = ('Cada subtema da base foi ligado à norma que o rege e as questões foram somadas por banca; uma questão conta uma vez só, mas o mesmo assunto pode ser regido por mais de uma norma '
             '(por exemplo, prisão temporária entre o Código de Processo Penal e a Lei 7.960/1989). Os números de lei que não estão na base nem no edital do PC-PI vêm do tema da norma. '
             'As leis do edital do PC-PI foram conferidas no Anexo I do cargo Oficial Investigador (edital nº 02/2025, FGV). Linhas sem questão na base são normas que o edital cita, mas que a base classifica em outra disciplina ou ainda não cobrou.')
data = dict(fogem=FOGEM,     css=V.css() + open(P + 'scripts/nucleo_cargos.css', encoding='utf-8').read(),
    n_prov=n_prov, n_c=n_c, n_f=n_f, n_inv=n_inv, n_com_inv=len(com_inv), sh_inv_c=f0(sh_inv_c), sh_inv_f=f0(sh_inv_f),
    cards=cards_html, cobertura=cobertura(),
    bf_inv=butterfly(inv, 1.0), lista_inv=lista(inv, 'inv'), det_inv=detalhe('investigador_agente'), matriz=matriz(),
    bf_del=butterfly(dele, 1.0), lista_del=lista(dele, 'del'), det_del=detalhe('delegado'),
    bf_esc=butterfly(esc, 1.0), lista_esc=lista(esc, 'esc'), det_esc=detalhe('escrivao'),
    n_esc_c=est[('escrivao', 'Cebraspe')]['n'], n_del_c=est[('delegado', 'Cebraspe')]['n'], n_del_f=est[('delegado', 'FGV')]['n'],
    n_inv_c=est[('investigador_agente', 'Cebraspe')]['n'], n_inv_f=est[('investigador_agente', 'FGV')]['n'],
    sh_del_c=f0(sh_del_c), sh_del_f=f0(sh_del_f), oi_txt=E(oi_txt.strip()),
    ranking=L.ranking(leis_rank), leis_blocos=leis_blocos, leis_nota=leis_nota, n_num=n_num, n_q=n_q,
)
if len(sys.argv) == 1:
    for k in ('n_prov', 'n_inv', 'n_com_inv', 'sh_inv_c', 'sh_inv_f', 'sh_del_c', 'sh_del_f'): print(k, data[k])
    print(oi_txt); raise SystemExit
t = open(P + 'scripts/nucleo_cargos_modelo.html', encoding='utf-8').read()
for k, v in data.items(): t = t.replace('{{' + k + '}}', str(v))
import re
assert not re.search(r'\{\{\w+\}\}', t), re.findall(r'\{\{\w+\}\}', t)
open(sys.argv[1], 'w', encoding='utf-8').write('<!DOCTYPE html>\n' + t)
print('ok', len(t))
