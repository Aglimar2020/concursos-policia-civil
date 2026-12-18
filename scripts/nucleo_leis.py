"""Seção 'Leis específicas' do artefato 'Núcleo de disciplinas por cargo'.
Cada norma é ligada aos subtemas que a base já guarda (classificação, nunca enunciado). A contagem é de
questões das 14 provas da família investigador (Cebraspe e FGV, 2021–2026) nesses subtemas.
Números de lei: os da própria base (assunto da questão), os do edital do PC-PI 2025 (FGV, Oficial Investigador)
e normas de conhecimento geral de cada tema. Estaduais só aparecem quando o número consta na base ou no edital."""
import csv, html, os, collections

E = html.escape
INV = 'investigador_agente'


def carregar_linhas(sel, P):
    ids = {i for i, p in sel.items() if p['grupo_cargo'] == INV}
    rows = []
    for r in csv.DictReader(open(P + 'dados/provas/questoes.csv', encoding='utf-8')):
        if r['prova_id'] in ids:
            rows.append((r['prova_id'], r['disciplina'], r['subtema']))
    return ids, rows


# (rótulo, número/dispositivo, subtemas da base, apoio, PC-PI, kind)  kind: cod = código/CF, lei = lei específica
# PC-PI: True quando o edital do Oficial Investigador cita a norma (ou o dispositivo) no conteúdo programático.
CAT = {
 'DC': dict(nome='Direito Constitucional', discs=('DC',), rows=[
  ('Princípios fundamentais e teoria da Constituição', 'CF/1988, arts. 1º a 4º e preâmbulo',
   ['Princípios fundamentais e outros', 'Princípios fundamentais e teoria da Constituição', 'Dignidade e princípios fundamentais', 'Classificação da Constituição'], '', True, 'cod'),
  ('Direitos e garantias fundamentais, direitos sociais e remédios', 'CF/1988, arts. 5º a 11',
   ['Direitos e garantias fundamentais e remédios', 'Direitos e garantias individuais', 'Direitos sociais', 'Direitos e garantias fundamentais', 'Remédios constitucionais'],
   'Remédios: Lei 12.016/2009 (mandado de segurança), Lei 9.507/1997 (habeas data), Lei 13.300/2016 (mandado de injunção), Lei 4.717/1965 (ação popular)', True, 'cod'),
  ('Nacionalidade, direitos políticos e partidos', 'CF/1988, arts. 12 a 17',
   ['Nacionalidade', 'Nacionalidade e direitos políticos', 'Direitos políticos e partidos'], 'Lei 9.096/1995 (partidos), LC 64/1990 (inelegibilidades)', True, 'cod'),
  ('Organização do Estado e competências', 'CF/1988, arts. 18 a 36', ['Organização do Estado e competências', 'Organização do Estado'], 'Bens da União (art. 20) e dos estados (art. 26)', True, 'cod'),
  ('Administração pública e servidores', 'CF/1988, arts. 37 a 41', ['Administração pública (arts. 37 a 41)', 'Administração pública e servidores', 'Administração pública'], 'EC 19/1998 (reforma administrativa)', False, 'cod'),
  ('Poderes, processo legislativo e controle de constitucionalidade', 'CF/1988, arts. 44 a 135',
   ['Poderes, processo legislativo e controle'], 'Lei 9.868/1999 (ADI e ADC), Lei 9.882/1999 (ADPF), LC 95/1998 (elaboração das leis)', True, 'cod'),
  ('Segurança pública', 'CF/1988, art. 144',
   ['Segurança pública (art. 144)', 'Segurança pública (art. 144) e defesa do Estado', 'Segurança pública'], 'EC 104/2019 (polícias penais), Lei 13.675/2018 (SUSP)', True, 'cod'),
  ('Ordem social', 'CF/1988, arts. 193 a 232', ['Ordem social'], 'Art. 227 e 228 (criança e adolescente), art. 230 (idoso), art. 231 (indígenas)', False, 'cod'),
  ('Constituição do Estado', 'Constituição estadual (Piauí no edital; Alagoas e Pernambuco na base)', [], 'Está em Legislação regional nas provas de AL e PE', True, 'cod'),
 ]),
 'DP': dict(nome='Direito Penal', discs=('DP',), rows=[
  ('Código Penal, Parte Geral', 'Decreto-Lei 2.848/1940, arts. 1º a 120',
   ['Lei penal no tempo e no espaço', 'Teoria do crime', 'Aplicação da pena', 'Iter criminis, tentativa e desistência', 'Ilicitude e excludentes', 'Concurso de crimes',
    'Ilicitude e culpabilidade', 'Concurso de crimes e de pessoas', 'Erro de tipo e de proibição', 'Culpabilidade e imputabilidade', 'Princípios penais', 'Culpabilidade'], '', True, 'cod'),
  ('Código Penal, crimes contra a pessoa', 'Decreto-Lei 2.848/1940, arts. 121 a 154-B',
   ['Crimes contra a pessoa', 'Lesão corporal', 'Abandono de incapaz', 'Crimes contra a honra', 'Crimes contra a liberdade pessoal'], 'Stalking: Lei 14.132/2021 (art. 147-A)', True, 'cod'),
  ('Código Penal, crimes contra o patrimônio', 'Decreto-Lei 2.848/1940, arts. 155 a 183', ['Crimes contra o patrimônio', 'Furto'], 'Fraude eletrônica: Lei 14.155/2021 (art. 171, § 2º-A)', True, 'cod'),
  ('Código Penal, crimes contra a dignidade sexual', 'Decreto-Lei 2.848/1940, arts. 213 a 234-C', ['Crimes contra a dignidade sexual'], '', True, 'cod'),
  ('Código Penal, crimes contra a administração pública e a justiça', 'Decreto-Lei 2.848/1940, arts. 312 a 359-H',
   ['Crimes contra a administração pública', 'Crimes contra a Administração Pública e a Justiça'], '', True, 'cod'),
  ('Código Penal, fé pública e saúde pública', 'Decreto-Lei 2.848/1940, arts. 267 a 311-A', ['Crimes contra a fé e a saúde pública', 'Crimes contra a fé pública'], '', True, 'cod'),
  ('Crimes informáticos', 'Lei 12.737/2012 (art. 154-A do CP) e Lei 14.155/2021', [], 'Na base caem em Informática (PC-PR 2026, 10 questões de crimes digitais)', True, 'lei'),
  ('Lei das Contravenções Penais', 'Decreto-Lei 3.688/1941', [], '', True, 'lei'),
  ('Estatuto do Idoso (crimes)', 'Lei 10.741/2003', [], 'Na base cai em Legislação Penal Especial quando aparece', True, 'lei'),
  ('Código de Defesa do Consumidor (crimes)', 'Lei 8.078/1990, Título II', [], '', True, 'lei'),
  ('Lei de Crimes Ambientais', 'Lei 9.605/1998', [], '', True, 'lei'),
  ('Estatuto da Pessoa com Deficiência (crimes)', 'Lei 13.146/2015', [], '', True, 'lei'),
 ]),
 'DPP': dict(nome='Direito Processual Penal', discs=('DPP',), rows=[
  ('Princípios, sistemas e aplicação da lei processual', 'Decreto-Lei 3.689/1941, arts. 1º a 3º', ['Lei processual e princípios', 'Princípios e sistemas'], '', False, 'cod'),
  ('Inquérito policial e investigação', 'Decreto-Lei 3.689/1941, arts. 4º a 23',
   ['Inquérito policial', 'Inquérito policial e investigação'], 'Lei 12.830/2013 (investigação criminal pelo delegado), Súmula Vinculante 14', True, 'cod'),
  ('Ação penal, competência e júri', 'Decreto-Lei 3.689/1941, arts. 24 a 91 e 406 a 497', ['Ação penal', 'Competência', 'Procedimento do júri'], '', False, 'cod'),
  ('Provas, busca e apreensão e cadeia de custódia', 'Decreto-Lei 3.689/1941, arts. 155 a 250 (arts. 158-A a 158-F pela Lei 13.964/2019)',
   ['Provas', 'Provas e busca e apreensão', 'Prova: reconhecimento de pessoas', 'Prova: cadeia de custódia', 'Cadeia de custódia'], '', True, 'cod'),
  ('Prisão em flagrante, preventiva e medidas cautelares', 'Decreto-Lei 3.689/1941, arts. 282 a 350 (Lei 12.403/2011)',
   ['Prisões e medidas cautelares', 'Prisão preventiva, cautelares e liberdade provisória', 'Prisão em flagrante', 'Prisões cautelares', 'Outras medidas cautelares'],
   'Lei 13.964/2019 (pacote anticrime) alterou o regime das cautelares', True, 'cod'),
  ('Prisão temporária', 'Lei 7.960/1989', ['Prisão temporária'], 'Combinada com a Lei 8.072/1990 quanto ao prazo nos crimes hediondos', True, 'lei'),
  ('Algemas e banco de mandados de prisão', 'Súmula Vinculante 11, Lei 13.434/2007, Resolução CNJ 417/2021 (BNMP 3.0)', ['Prisão: regras gerais (algemas, BNMP)'], '', True, 'lei'),
  ('Audiência de custódia e juiz das garantias', 'Resolução CNJ 213/2015; CPP, arts. 3º-A a 3º-F (Lei 13.964/2019)', ['Audiência de custódia', 'Juiz das garantias e arquivamento'], '', True, 'lei'),
  ('Nulidades', 'Decreto-Lei 3.689/1941, arts. 563 a 573', ['Nulidades'], '', True, 'cod'),
  ('Organizações criminosas e Maria da Penha no processo', 'Lei 12.850/2013 e Lei 11.340/2006 (aspectos processuais)', ['Organizações Criminosas', 'Lei Maria da Penha'], 'A mesma lei também gera questão em Legislação Penal Especial', True, 'lei'),
  ('Juizados Especiais Criminais e termo circunstanciado', 'Lei 9.099/1995 e Lei 10.259/2001', [], 'Na base caem em Legislação Penal Especial', True, 'lei'),
  ('Crimes de responsabilidade', 'Lei 1.079/1950 e Decreto-Lei 201/1967', [], '', True, 'lei'),
 ]),
 'DA': dict(nome='Direito Administrativo', discs=('DA',), rows=[
  ('Organização administrativa', 'Decreto-Lei 200/1967 e CF/1988, art. 37', ['Organização administrativa'], '', True, 'cod'),
  ('Princípios e serviços públicos', 'CF/1988, art. 37, caput; Lei 8.987/1995', ['Princípios e serviços públicos'], '', True, 'cod'),
  ('Atos e processo administrativo', 'Lei 9.784/1999 (processo administrativo federal) e Lei 13.655/2018 (LINDB)',
   ['Atos e processo administrativo', 'Atos administrativos', 'Atos administrativos em espécie', 'Processo administrativo disciplinar'], '', True, 'lei'),
  ('Poderes administrativos e abuso de poder', 'CF/1988, art. 37; Lei 13.869/2019 (abuso de autoridade)', ['Poderes administrativos e abuso de poder', 'Poderes administrativos'], '', True, 'cod'),
  ('Responsabilidade civil do Estado', 'CF/1988, art. 37, § 6º; Código Civil (Lei 10.406/2002), art. 43', ['Responsabilidade civil do Estado'], '', True, 'cod'),
  ('Agentes públicos e regime disciplinar', 'Lei 8.112/1990 (União) e estatutos estaduais', ['Agentes públicos e regime disciplinar', 'Servidores públicos (regime jurídico)'],
   'Estatuto Policial Federal e do DF: Lei 4.878/1965', True, 'lei'),
  ('Improbidade administrativa', 'Lei 8.429/1992 (redação da Lei 14.230/2021)', ['Improbidade administrativa'], '', True, 'lei'),
  ('Licitações e contratos', 'Lei 14.133/2021', ['Licitações e contratos', 'Licitações (Lei 14.133/2021)', 'Licitações'], '', True, 'lei'),
  ('Controle da Administração', 'CF/1988, arts. 70 a 75; Lei 12.016/2009', ['Controle da Administração'], '', False, 'cod'),
  ('Bens públicos e intervenção na propriedade', 'Código Civil, arts. 98 a 103; Decreto-Lei 3.365/1941', ['Bens públicos e intervenção na propriedade'], '', False, 'cod'),
  ('Lei Orgânica Nacional das Polícias Civis', 'Lei 14.735/2023', ['Lei Orgânica Nacional das Polícias Civis'], 'Na PC-MA 2026 cai aqui, não em Legislação institucional', True, 'lei'),
  ('Estatuto Policial Federal', 'Lei 4.878/1965', ['Estatuto Policial Federal'], '', False, 'lei'),
  ('Legislação estadual do Maranhão', 'Lei 8.508/2006 (Estatuto da PC-MA) e Lei 6.107/1994 (RJU), registradas na análise da PC-MA 2026', ['Legislação estadual do MA'], '', False, 'lei'),
 ]),
 'LI': dict(nome='Legislação institucional', discs=('LI',), rows=[
  ('Carreira, provimento e promoção', 'LC 129/2013 (MG, remoção por permuta), LC 137/2008 (PE), LC 37/2004 e LC 318/2025 (PI, no edital)', ['Carreira, provimento e promoção'], '', True, 'lei'),
  ('Regime disciplinar', 'Lei 5.406/1969 (MG, demissão e transgressões); LC 37/2004 (PI)', ['Regime disciplinar'], '', True, 'lei'),
  ('Regime jurídico dos servidores estaduais', 'Estatuto estadual (número não registrado na base); Lei 8.112/1990 na PC-DF', ['Regime jurídico dos servidores estaduais'], '', True, 'lei'),
  ('Direitos, vantagens e afastamentos', 'LC 129/2013 (MG, indenizações, gratificações e afastamento para cursos)', ['Direitos, vantagens e afastamentos'], '', True, 'lei'),
  ('Organização e atribuições da Polícia Civil', 'Lei orgânica estadual; Lei 14.735/2023 (nacional)', ['Organização e atribuições', 'Estatuto e organização da Polícia Civil'], '', True, 'lei'),
  ('Identificação criminal e perfil genético', 'Lei 12.037/2009 (identificação criminal) e Lei 12.654/2012 (perfil genético)', ['Identificação criminal e perfil genético'], '', False, 'lei'),
  ('Lei Orgânica Nacional das Polícias Civis', 'Lei 14.735/2023', [], 'Está no edital do PC-PI (item 3) e cai como Direito Administrativo na PC-MA 2026', True, 'lei'),
  ('Decreto estadual do PC-PI', 'Decreto 22.223/23', [], '', True, 'lei'),
 ]),
 'LPE': dict(nome='Legislação Penal Especial', discs=('LPE',), rows=[
  ('Lei Maria da Penha', 'Lei 11.340/2006 (Lei 14.188/2021: Sinal Vermelho)', ['Lei Maria da Penha'], '', True, 'lei'),
  ('Abuso de autoridade', 'Lei 13.869/2019', ['Abuso de Autoridade'], '', True, 'lei'),
  ('Lei de Drogas', 'Lei 11.343/2006', ['Lei de Drogas'], '', False, 'lei'),
  ('Organizações criminosas', 'Lei 12.850/2013 (Lei 15.358/2026 na PC-MA, conforme a base)', ['Organizações Criminosas', 'Organização criminosa'], '', True, 'lei'),
  ('Crimes hediondos', 'Lei 8.072/1990', ['Crimes Hediondos'], '', True, 'lei'),
  ('Execução penal', 'Lei 7.210/1984 (LEP)', ['Execução Penal (LEP)'], '', True, 'lei'),
  ('Interceptação telefônica', 'Lei 9.296/1996', ['Interceptação telefônica'], '', True, 'lei'),
  ('Juizados Especiais', 'Lei 9.099/1995', ['Juizados Especiais', 'Juizados Especiais Criminais'], '', True, 'lei'),
  ('Crimes de trânsito', 'Lei 9.503/1997 (CTB)', ['Crimes de trânsito (CTB)'], '', True, 'lei'),
  ('Lavagem de dinheiro', 'Lei 9.613/1998', ['Lavagem de dinheiro'], '', True, 'lei'),
  ('Estatuto da Criança e do Adolescente', 'Lei 8.069/1990', ['ECA – crimes', 'ECA'], '', True, 'lei'),
  ('Estatuto do Desarmamento', 'Lei 10.826/2003', ['Estatuto do Desarmamento'], '', True, 'lei'),
  ('Crimes de preconceito', 'Lei 7.716/1989 (Lei 14.532/2023: injúria racial)', ['Crimes de preconceito (Lei 7.716)', 'Lei 7.716/1989'], '', False, 'lei'),
  ('Crimes contra a ordem tributária', 'Lei 8.137/1990', ['Crimes contra a ordem tributária'], '', True, 'lei'),
  ('Identificação criminal', 'Lei 12.037/2009', ['Identificação criminal'], '', False, 'lei'),
  ('Tráfico de pessoas', 'Lei 13.344/2016', ['Tráfico de pessoas'], '', False, 'lei'),
  ('Tortura', 'Lei 9.455/1997', [], 'Aparece na análise da PC-MA 2026; sem subtema próprio na base', False, 'lei'),
  ('Crimes eleitorais', 'Lei 4.737/1965 (Código Eleitoral)', [], '', True, 'lei'),
  ('Marco Civil da Internet', 'Lei 12.965/2014', [], '', True, 'lei'),
 ]),
}
ORDEM = ['DC', 'DP', 'DPP', 'LI', 'DA', 'LPE']
ROT = {'DC': 'Constitucional', 'DP': 'Penal', 'DPP': 'Processual Penal', 'LI': 'Leg. institucional', 'DA': 'Administrativo', 'LPE': 'Leg. Penal Especial'}


def contar(sel, linhas, discs, subs):
    c = f = 0; ps = set()
    for pid, d, st in linhas:
        if d in discs and st in subs:
            if sel[pid]['banca'] == 'Cebraspe': c += 1
            else: f += 1
            ps.add(pid)
    return c, f, len(ps)


def montar(sel, P, n_prov):
    ids, linhas = carregar_linhas(sel, P)
    out = {}; rank = []; stats = {}
    for cod in ORDEM:
        cfg = CAT[cod]
        discs = cfg['discs']
        tot = [(pid, d, st) for pid, d, st in linhas if d in discs]
        usados = set(); tr = ''
        tc = sum(1 for pid, d, st in tot if sel[pid]['banca'] == 'Cebraspe'); tf = len(tot) - tc
        for nome, num, subs, apoio, pi, kind in cfg['rows']:
            c, f, np_ = contar(sel, linhas, discs, set(subs)); usados |= set(subs)
            ap = f'<div class="sub">{E(apoio)}</div>' if apoio else ''
            temas = ', '.join(subs) if subs else ''
            qtxt = f'<td class="n">{c + f}</td><td class="n">{c}</td><td class="n">{f}</td><td class="n">{np_}</td>' if subs else '<td class="n z" colspan="4">sem subtema próprio na base</td>'
            pic = '<span class="pi" title="O edital do PC-PI 2025 (Oficial Investigador, FGV) cita a norma ou o tema">PI</span>' if pi else ''
            tr += (f'<tr><td><b>{E(nome)}</b>{ap}</td><td class="num">{E(num)}</td>{qtxt}<td class="c">{pic}</td></tr>')
            if subs and kind == 'lei' and cod != 'LI':
                rank.append((c + f, c, f, np_, nome, num, ROT[cod]))
        resid = [(pid, d, st) for pid, d, st in tot if st not in usados]
        rc = sum(1 for pid, d, st in resid if sel[pid]['banca'] == 'Cebraspe'); rf = len(resid) - rc
        stats[cod] = dict(tot=len(tot), c=tc, f=tf, resid=len(resid))
        nota = ''
        if resid:
            nota = f'<p class="sub">{len(resid)} das {len(tot)} questões ficam em subtemas que a base não liga a uma norma única (por exemplo, subtemas mistos).</p>'
        out[cod] = (f'<div class="tw"><table class="lt"><thead><tr><th>Bloco ou norma</th><th>Número e dispositivo</th><th class="n">Questões</th><th class="n">Cebraspe</th><th class="n">FGV</th>'
                    f'<th class="n">Provas</th><th class="c" title="Marcado quando o edital do PC-PI 2025 cita a norma ou o tema. Em branco: não consta no edital ou não foi possível confirmar">PC-PI</th></tr></thead><tbody>{tr}</tbody></table></div>{nota}')
    rank.sort(key=lambda x: (-x[0], x[4]))
    return out, rank[:12], stats


def bloco(cod, tabela, st, texto):
    return (f'<details class="leis" id="lei-{cod.lower()}" open><summary><b>{E(CAT[cod]["nome"])}</b>'
            f'<span class="sub"> · {st["tot"]} questões nas 14 provas (Cebraspe {st["c"]}, FGV {st["f"]})</span></summary>'
            f'<p>{texto}</p>{tabela}</details>')


def ranking(rank):
    mx = rank[0][0]
    li = ''
    for q, c, f, n, nome, num, d in rank:
        li += (f'<li><span class="rk-n"><b>{E(nome)}</b><span class="sub"> · {E(num.split(" (")[0])} · {E(d)}</span></span>'
               f'<span class="rk-b"><i style="width:{100 * q / mx:.0f}%"></i><b>{q}</b></span><span class="sub rk-s">C {c} · F {f} · {n} de 14 provas</span></li>')
    return f'<ol class="rank">{li}</ol>'
