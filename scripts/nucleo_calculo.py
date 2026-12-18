#!/usr/bin/env python3
"""Cálculo do núcleo de disciplinas por cargo e banca (Cebraspe e FGV, provas de 2021 a 2026).
Fonte: dados/provas/questoes.csv (disciplina de cada questão) e provas.json. Só contagem por disciplina; nenhum enunciado."""
import csv, json, collections, os

P = os.environ.get('PC_RAIZ', os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BANCAS = ('Cebraspe', 'FGV')
ANO0, ANO1 = 2021, 2026
# o campo ano da base é o ano da prova na maioria dos casos; PC-DF Escrivão (edital 2019) foi aplicada com a de Agente, em agosto de 2021
ANO_PROVA = {'PCDF19_ESC': 2021}
# LI e REG se confundem entre provas (a mesma questão local cai em uma ou outra), então entram juntas
JUNTA = {'LI': 'LOC', 'REG': 'LOC'}
CARGOS = [('investigador_agente', 'Investigador, agente e oficial investigador'), ('escrivao', 'Escrivão'), ('delegado', 'Delegado')]
NUCLEO_PRES, NUCLEO_PESO, COMPL_PESO = 0.80, 5.0, 2.0


def carregar():
    provas = {p['id']: p for p in json.load(open(os.path.join(P, 'dados/provas/provas.json'), encoding='utf-8'))}
    disc = {d['codigo']: d for d in json.load(open(os.path.join(P, 'dados/disciplinas.json'), encoding='utf-8'))}
    disc['LOC'] = {'codigo': 'LOC', 'nome': 'Legislação institucional e conhecimentos regionais', 'bloco': 'Institucionais'}
    cont = collections.defaultdict(collections.Counter)
    for r in csv.DictReader(open(os.path.join(P, 'dados/provas/questoes.csv'), encoding='utf-8')):
        cont[r['prova_id']][JUNTA.get(r['disciplina'], r['disciplina'])] += 1
    sel = {}
    for i, p in provas.items():
        a = ANO_PROVA.get(i, p['ano'])
        if p['banca'] in BANCAS and ANO0 <= a <= ANO1 and p['uso'] == 'completa' and p['grupo_cargo'] in dict(CARGOS):
            sel[i] = dict(p, ano_prova=a, cont=cont[i], total=sum(cont[i].values()))
    return sel, disc


def estatisticas(sel):
    """(cargo, banca) -> {disc: dict(n_provas, pres, peso, pmin, pmax, qmed)}; também por prova."""
    out = {}
    for cg, _ in CARGOS:
        for b in BANCAS:
            ps = [p for p in sel.values() if p['grupo_cargo'] == cg and p['banca'] == b]
            if not ps: continue
            codes = sorted({c for p in ps for c in p['cont']})
            d = {}
            for c in codes:
                pesos = [100 * p['cont'].get(c, 0) / p['total'] for p in ps]
                qs = [p['cont'].get(c, 0) for p in ps]
                pres = sum(1 for q in qs if q > 0) / len(ps)
                peso = sum(pesos) / len(ps)
                d[c] = dict(pres=pres, peso=peso, pmin=min(pesos), pmax=max(pesos), qmed=sum(qs) / len(qs), pesos=pesos)
            out[(cg, b)] = dict(n=len(ps), provas=sorted(ps, key=lambda p: (p['ano_prova'], p['id'])), disc=d)
    return out


def faixa(s):
    if s is None: return 'ausente'
    if s['pres'] >= NUCLEO_PRES and s['peso'] >= NUCLEO_PESO: return 'nucleo'
    if s['peso'] >= COMPL_PESO: return 'compl'
    return 'eventual'


def cruzar(est, cg):
    """Por disciplina: faixa em cada banca e classe de coincidência."""
    a, b = est.get((cg, 'Cebraspe')), est.get((cg, 'FGV'))
    codes = sorted({c for x in (a, b) if x for c in x['disc']})
    lin = []
    for c in codes:
        sa = a['disc'].get(c) if a else None; sb = b['disc'].get(c) if b else None
        fa, fb = faixa(sa), faixa(sb)
        if fa == 'nucleo' and fb == 'nucleo': cls = 'comum'
        elif fa == 'nucleo' or fb == 'nucleo': cls = 'so_cebraspe' if fa == 'nucleo' else 'so_fgv'
        elif sa and sb: cls = 'compl_ambas' if (fa != 'eventual' or fb != 'eventual') else 'eventual'
        elif sa or sb: cls = 'uma_banca'
        else: cls = 'eventual'
        pc = sa['peso'] if sa else 0.0; pf = sb['peso'] if sb else 0.0
        lin.append(dict(cod=c, a=sa, b=sb, fa=fa, fb=fb, cls=cls, pc=pc, pf=pf, media=(pc + pf) / 2))
    return sorted(lin, key=lambda x: -x['media'])

if __name__ == '__main__':
    sel, disc = carregar(); est = estatisticas(sel)
    print(len(sel), 'provas')
    for cg, nome in CARGOS:
        print('\n==', nome)
        for b in BANCAS:
            e = est.get((cg, b)); print(' ', b, e['n'] if e else 0, [p['id'] for p in e['provas']] if e else '')
        for x in cruzar(est, cg):
            f = lambda s: f"{s['peso']:.1f}% ({s['pres']*100:.0f}%)" if s else '-'
            print(f"  {x['cod']:5} {x['cls']:12} C {f(x['a']):16} {x['fa']:8} | F {f(x['b']):16} {x['fb']}")
