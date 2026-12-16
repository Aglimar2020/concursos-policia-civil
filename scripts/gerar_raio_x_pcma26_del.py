#!/usr/bin/env python3
"""Gera a página "Raio-X PC-MA 2026 Delegado" (artefato) a partir de
dados/provas/analise_pcma26_del.json (classificação, pegadinhas, medidas das alternativas e gabarito definitivo, X = anulada),
do perfil de cobrança (dados/provas/cobranca_cebraspe.csv), das questões da base (média das outras provas de Delegado)
e dos cenários (MA 2018). Não usa enunciados.
Uso: python3 -I scripts/gerar_raio_x_pcma26_del.py SAIDA.html
As medidas de tamanho e de palavras absolutas foram calculadas uma vez sobre o caderno (que não fica na base)
e estão no JSON (campo alt de cada questão). Mesmos critérios do raio-x do Oficial Investigador."""
import json, re, csv, collections, statistics, html, sys, os
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = RAIZ + "/"
A = json.load(open(P + "dados/provas/analise_pcma26_del.json", encoding="utf-8"))
C = A["questoes"]
GAB = "".join(c["gab"] for c in C)
assert len(C) == 100 and [c["n"] for c in C] == list(range(1, 101))
E = html.escape
def f1(x): return f"{x:.1f}".replace('.', ',')

# ---------------- edital: itens do conteúdo programático (item 23.2 do edital nº 1/2026, 13/07/2026)
ED = {
'DDIG': [('1', 'Aspectos introdutórios ao Direito Digital'), ('2', 'Marco Civil da Internet'), ('3', 'LGPD'), ('4', 'Regulamentação da ANPD (portarias e Resolução 1/2021)'), ('5', 'Direito digital cível e consumerista (responsabilidade, startups, contratos, assinatura eletrônica)'), ('6', 'Novas tecnologias (blockchain, criptomoedas, IoT, big data, metaverso)'), ('7', 'Direito digital no campo processual (processo eletrônico, IA na decisão, jurimetria)')],
'DCIV': [('1', 'LINDB'), ('2', 'Pessoas (natureza, personalidade, direitos da personalidade, pessoa jurídica, domicílio)'), ('3', 'Bens'), ('4', 'Fato jurídico (negócio, defeitos, invalidade, atos ilícitos)'), ('5', 'Prescrição e decadência'), ('6', 'Direito das coisas (posse e propriedade)'), ('7', 'Responsabilidade civil'), ('8', 'Direito de empresa'), ('9', 'Legislação complementar (Decreto 9.830/2019, Lei 11.101/2005, Lei 13.874/2019)')],
'DPC': [('1', 'Jurisdição e ação (inclui habeas corpus, MS, HD, ação popular, ACP)'), ('2', 'Competência: critérios e modificações'), ('3', 'Competência interna e internacional; homologação de sentença estrangeira'), ('4', 'Tutela provisória (urgência e evidência)'), ('5', 'Poder geral de cautela')],
'DAGR': [('1', 'Teoria geral do Direito Agrário'), ('2', 'Função social, registro, usucapião rural e reforma agrária'), ('3', 'Desapropriação para reforma agrária'), ('4', 'Regularização fundiária'), ('5', 'Terras indígenas e quilombolas'), ('6', 'Contratos agrários')],
'DAMB': [('1', 'Princípios do direito ambiental'), ('2', 'Meio ambiente na Constituição'), ('3', 'Legislação florestal e Mata Atlântica'), ('4', 'Unidades de conservação (Lei 9.985/2000)'), ('5', 'Poder de polícia ambiental (crimes, infrações, licenciamento)'), ('6', 'SISNAMA, SNUC, PNMA, biossegurança'), ('7', 'Responsabilidade ambiental'), ('8', 'Unidades de conservação no Maranhão')],
'DA': [('1', 'Conceito, fontes e regime jurídico-administrativo'), ('2', 'Organização: descentralização, desconcentração, órgãos'), ('3', 'Administração indireta e entidades paralelas'), ('4', 'Atos administrativos (silêncio, cassação, revogação, anulação)'), ('5', 'Poderes da administração (hierárquico, disciplinar, polícia)'), ('6', 'Serviços públicos'), ('7', 'Intervenção do Estado na propriedade e na economia'), ('8', 'Bens públicos'), ('9', 'Licitações'), ('10', 'Contratos administrativos'), ('11', 'Convênios e consórcios'), ('12', 'Controle e responsabilização'), ('13', 'Agentes públicos'), ('14', 'Sistemas administrativos'), ('15', 'Administração pública (sentidos amplo, estrito, objetivo, subjetivo)'), ('16', 'Princípios e jurisprudência aplicada'), ('17', 'Agências reguladoras'), ('18', 'Processo administrativo'), ('19', 'Poderes e deveres (regulamentar, agir, eficiência, probidade, abuso)'), ('20', 'Legislação complementar (14.133, 12.846, 8.429, 9.784)')],
'DC': [('1', 'Noções gerais e ciclos constitucionais'), ('2', 'Classificação das constituições'), ('3', 'Poder constituinte e emendas'), ('4', 'Controle de constitucionalidade'), ('5', 'Interpretação constitucional'), ('6', 'Direitos e deveres fundamentais (inclui nacionalidade e tratados de DH)'), ('7', 'Organização do Estado'), ('8', 'Administração pública e servidores'), ('9', 'Organização dos poderes (CPI, freios e contrapesos)'), ('10', 'Poder Legislativo e processo legislativo'), ('11', 'Poder Executivo'), ('12', 'Poder Judiciário e funções essenciais à justiça'), ('13', 'Defesa do Estado e segurança pública'), ('14', 'Ordem social'), ('15', 'Teoria da constituição, neoconstitucionalismo, poder constituinte decorrente'), ('16', 'Sistema tributário nacional (limitações ao poder de tributar)'), ('17', 'Finanças públicas'), ('18', 'Ordem econômica e financeira'), ('19', 'Constituição do Estado do Maranhão')],
'ML': [('1', 'Perícia médico-legal, laudos, cadeia de custódia'), ('2', 'Traumatologia forense (lesões, Protocolo de Istambul, energias)'), ('3', 'Asfixiologia forense'), ('4', 'Tanatologia forense (morte, entomologia, necropsia, Protocolo de Minnesota)'), ('5', 'Sexologia forense, aborto e infanticídio'), ('6', 'Toxicologia forense'), ('7', 'Psicopatologia forense')],
'DH': [('1', 'Conceito, evolução e dimensões dos direitos humanos'), ('2', 'DIDH e direito brasileiro (incorporação e hierarquia dos tratados)'), ('3', 'Sistema global (ONU, DUDH, PIDCP, PIDESC)'), ('4', 'Sistema interamericano (Pacto de San José, Comissão, Corte)'), ('5', 'Controle de convencionalidade'), ('6', 'Direitos humanos na Constituição de 1988'), ('7', 'Grupos vulneráveis e povos originários'), ('8', 'Direitos humanos e atividade policial (tortura, uso da força, Regras de Mandela)')],
'DP': [('1', 'Princípios e garantias penais'), ('2', 'Política criminal, evolução epistemológica e escolas penais'), ('5', 'Lei penal: interpretação, analogia, tempo e espaço'), ('6', 'Teoria geral do crime (conduta, tentativa, erro, culpabilidade, concurso de agentes)'), ('7', 'Teoria geral da pena, ação penal e extinção da punibilidade (prescrição)'), ('8a', 'Crimes contra a pessoa'), ('8b', 'Crimes contra o patrimônio'), ('8c', 'Crimes contra a dignidade sexual'), ('8d', 'Demais crimes (incolumidade, paz, fé pública, administração, Estado democrático etc.)'), ('9', 'Disposições constitucionais aplicáveis'), ('10', 'Entendimento dos tribunais superiores')],
'DPP': [('P', 'Princípios, fontes, sistemas e lei processual no tempo'), ('I', 'Inquérito policial e Lei 12.830/2013'), ('A', 'Ação penal e ação civil ex delicto'), ('C', 'Competência, conexão e continência'), ('V', 'Provas (ilícitas, meios de prova, busca e apreensão)'), ('S', 'Sujeitos do processo'), ('J', 'Juizados especiais criminais e TCO'), ('R', 'Prisão, cautelares, liberdade provisória e fiança'), ('N', 'Sentença, coisa julgada, habeas corpus e mandado de segurança'), ('U', 'Citação e intimação'), ('O', 'Nulidades'), ('E', 'Recursos em geral'), ('K', 'Processo penal constitucional e entendimento dos tribunais'), ('M', 'Crimes de responsabilidade de funcionários e processo comum')],
'LPE': [('1', 'Lei de Introdução ao CP'), ('2', 'Contravenções penais'), ('3', 'Estatuto da Pessoa Idosa'), ('4', 'Ordem tributária (8.137)'), ('5', 'Crimes hediondos (8.072)'), ('6', 'Racismo (7.716)'), ('7', 'Tortura (9.455)'), ('8', 'Organização criminosa (12.694, 12.850)'), ('9', 'Marco Legal do Crime Organizado (15.358/2026)'), ('10', 'Crimes ambientais (9.605)'), ('11', 'Crimes de trânsito (9.503)'), ('12', 'Lei de Drogas (11.343)'), ('13', 'Abuso de autoridade (13.869)'), ('14', 'Estatuto do Desarmamento (10.826)'), ('15', 'Relações de consumo'), ('16', 'Maria da Penha (11.340)'), ('17', 'ECA (8.069)'), ('18', 'Documentos de identificação (5.553)'), ('19', 'Interceptação telefônica (9.296)'), ('20', 'Sistema financeiro (7.492)'), ('21', 'Crimes eleitorais'), ('22', 'Execução penal (7.210)'), ('23', 'Juizados especiais (9.099)'), ('24', 'Enriquecimento ilícito (8.429)'), ('25', 'Identificação criminal (12.037)'), ('26', 'Igualdade racial (12.288)'), ('27', 'Economia popular (1.521)'), ('28', 'Genocídio (2.889)'), ('29', 'Estatuto do Índio (6.001)'), ('30', 'Ordem econômica e combustíveis (8.176)'), ('31', 'Crimes da Lei de Licitações'), ('32', 'Práticas discriminatórias (9.029)'), ('33', 'Remoção de órgãos (9.434)'), ('34', 'Programa de computador (9.609)'), ('35', 'Direitos autorais (9.610)'), ('36', 'Lavagem de dinheiro (9.613)'), ('37', 'Proteção a vítimas e testemunhas (9.807)'), ('38', 'Lei Geral do Esporte (14.597)'), ('39', 'Crimes falimentares'), ('40', 'Biossegurança (11.105)'), ('41', 'Repercussão interestadual (10.446)'), ('42', 'Prisão temporária (7.960)'), ('43', 'Estatuto da OAB'), ('44', 'Decreto-Lei 201/1967'), ('45', 'Lei Anticorrupção (12.846)'), ('46', 'Corrupção de menores (12.015)'), ('47', 'Delitos informáticos (12.737)'), ('48', 'Estatuto da Pessoa com Deficiência'), ('49', 'Antiterrorismo (13.260)'), ('50', 'Tráfico de pessoas (13.344)'), ('51', 'Alienação parental (12.318)')],
'CRIM': [('1a', 'Conceito e métodos (empirismo, interdisciplinaridade)'), ('1b', 'Objetos: delito, delinquente, vítima e controle social'), ('2', 'Funções da criminologia, política criminal e direito penal'), ('3a', 'Teorias sociológicas'), ('3b', 'Prevenção do delito (primária, secundária, terciária)'), ('3c', 'Modelos de reação ao crime')],
}
NOME = {'DDIG': 'Direito Digital', 'DCIV': 'Direito Civil', 'DPC': 'Processo Civil', 'DAGR': 'Direito Agrário', 'DAMB': 'Direito Ambiental', 'DA': 'Direito Administrativo', 'DC': 'Direito Constitucional', 'ML': 'Medicina Legal', 'DH': 'Direitos Humanos', 'DP': 'Direito Penal', 'DPP': 'Processo Penal', 'LPE': 'Legislação Penal e Processual Penal Especial', 'CRIM': 'Criminologia'}
QED = {'DDIG': 4, 'DCIV': 4, 'DPC': 4, 'DAGR': 4, 'DAMB': 4, 'DA': 8, 'DC': 8, 'ML': 8, 'DH': 8, 'DP': 12, 'DPP': 12, 'LPE': 12, 'CRIM': 12}
GRUPO = {'DDIG': 'b', 'DCIV': 'b', 'DPC': 'b', 'DAGR': 'b', 'DAMB': 'b', 'DA': 'd', 'DC': 'd', 'ML': 'd', 'DH': 'd', 'DP': 'e', 'DPP': 'e', 'LPE': 'e', 'CRIM': 'e'}
GNOME = {'b': 'Grupo I (20 q)', 'd': 'Grupo II (32 q)', 'e': 'Grupo III (48 q)'}
ORDEM = list(QED)
real = collections.Counter(c["disc"] for c in C)
assert dict(real) == QED, real
for c in C:
    assert c["bloco"] in [b[0] for b in ED[c["disc"]]], (c["n"], c["disc"], c["bloco"])

# ---------------- médias: outras provas de Delegado da Cebraspe (questoes.csv) e MA 2018
Q = list(csv.DictReader(open(P + "dados/provas/questoes.csv", encoding="utf-8")))
pv = collections.defaultdict(collections.Counter)
for q in Q:
    if q["banca"] == "Cebraspe" and q["grupo_cargo"] == "delegado" and q["prova_id"] != "PCMA26_DEL":
        pv[q["prova_id"]][q["disciplina"]] += 1
NP = len(pv)
MED = collections.defaultdict(float)
for p, cnt in pv.items():
    t = sum(cnt.values())
    for d, k in cnt.items(): MED[d] += 100 * k / t / NP
MA18 = {d: k for d, k in pv["PCMA17_DEL"].items()}
t18 = sum(MA18.values()); MA18 = {d: 100 * k / t18 for d, k in MA18.items()}

# ---------------- tabela de disciplinas
disc_html = ''
mx = max(max(QED.values()), max(MED.get(d, 0) for d in ORDEM))
for d in ORDEM:
    a = QED[d]; m = MED.get(d, 0.0); h = MA18.get(d, 0.0); diff = a - m
    cls = 'pos' if diff > 0.5 else 'neg' if diff < -0.5 else ''
    disc_html += (f'<tr><td><span class="dot {GRUPO[d]}"></span><b>{E(NOME[d])}</b></td><td class="n">{GNOME[GRUPO[d]].split(" (")[0].replace("Grupo ", "")}</td><td class="n">{a}</td>'
                  f'<td class="n">{f1(m)}</td><td class="n">{f1(h) if h else "–"}</td><td class="n {cls}">{"+" if diff > 0 else ""}{f1(diff)}</td>'
                  f'<td><span class="bt"><i style="width:{a/mx*100:.0f}%"></i></span><span class="bt ref"><i style="width:{m/mx*100:.0f}%"></i></span></td></tr>')
ausentes = [(d, v) for d, v in sorted(MED.items(), key=lambda x: -x[1]) if d not in QED and v >= 1.0]
aus_txt = ', '.join(f'{ {"LP": "Língua Portuguesa", "LI": "Legislação Institucional", "REG": "Conhecimentos Regionais", "DFT": "Direito Financeiro e Tributário", "DEMP": "Direito Empresarial", "INF": "Informática", "DEL": "Direito Eleitoral", "ETI": "Ética"}.get(d, d)} ({f1(v)})' for d, v in ausentes)

# ---------------- temas por disciplina
bl_html = ''; cov_tot = 0; blk_tot = 0; unc_all = {}
for d in ORDEM:
    n = QED[d]; blocks = ED[d]; nb = len(blocks); exp = 100 / nb
    qs = collections.defaultdict(list)
    for c in C:
        if c['disc'] == d: qs[c['bloco']].append(c['n'])
    cov = [b for b in blocks if b[0] in qs]; unc = [b for b in blocks if b[0] not in qs]
    cov_tot += len(cov); blk_tot += nb; unc_all[d] = unc
    rowsb = ''
    for bid, lab in sorted(cov, key=lambda b: -len(qs[b[0]])):
        k = len(qs[bid]); sh = k / n * 100
        chips = ''.join(f'<a class="qc" href="#q{q}">{q}</a>' for q in qs[bid])
        rowsb += f'<div class="br"><div class="bl">{E(lab)}</div><div class="bt2"><i style="width:{sh:.0f}%"></i><u style="left:{exp:.0f}%"></u></div><div class="bv">{k} q · {sh:.0f}%</div><div class="bq">{chips}</div></div>'
    uncl = ''
    if unc: uncl = f'<p class="unc"><b>Não caíram ({len(unc)} de {nb} itens):</b> ' + '; '.join(E(l) for _, l in unc) + '.</p>'
    bl_html += f'<div class="card"><h3><span class="dot {GRUPO[d]}"></span>{E(NOME[d])} <span class="sub">· {n} questões · {len(cov)} de {nb} itens do edital cobrados · esperado uniforme {exp:.0f}% por item</span></h3>{rowsb}{uncl}</div>'

# ---------------- tabela de questões
FONTE = {'L': 'Lei', 'J': 'Jurisprudência', 'D': 'Doutrina', 'S': 'Conceito/sem citação'}
FMT = {'A': 'Assinale a correta', 'J': 'Julgar itens', 'C': 'Completar a frase'}
def bl_label(c): return dict(ED[c['disc']])[c['bloco']]
PEGN = {'TRC': 'Troca de conceito', 'ABS': 'Absoluto', 'EXC': 'Exceção', 'NUM': 'Número ou prazo', 'JUR': 'Tese de tribunal distorcida', 'INV': 'Inversão', 'PCE': 'Premissa certa', 'LEG': 'Lei nova ou antiga', 'CLA': 'Classificação', 'EXT': 'Extrapolação', 'RUI': 'Caso longo'}
qt = ''
for c in C:
    ch = ''.join(f'<span class="pg" data-p="{p}" title="{PEGN[p]}: clique para filtrar">{PEGN[p]}</span>' for p in c['peg'])
    qt += (f'<tr id="q{c["n"]}" data-d="{c["disc"]}" data-p="{" ".join(c["peg"])}"><td class="n"><b>{c["n"]}</b></td><td><span class="dot {GRUPO[c["disc"]]}"></span>{c["disc"]}</td>'
           f'<td>{E(bl_label(c))}<div class="as">{E(c["assunto"])}</div><div class="nt">{E(c["nota"])}</div></td>'
           f'<td>{E(FONTE[c["fonte"]])}<div class="as">{E(FMT[c["fmt"]])}</div></td><td class="n"><b>{c["gab"]}</b></td><td>{ch}</td></tr>')

# ---------------- pegadinhas
DEF = {
'TRC': ('Troca de conceito, papel ou órgão', 'A alternativa está bem escrita, mas atribui a função a outro instituto, polícia, teoria ou norma: Lei de Langer × Leis de Filhos, objetivo-formal × objetivo-material, sufocação direta × indireta, ácido × álcali, prevenção primária × secundária × terciária, STF × STJ, juízo estadual × federal.', 'Antes de ler as opções, diga com suas palavras quem faz o quê e o que cada instituto significa. Só então compare. Em Criminologia e Medicina Legal, faça tabela de pares que se confundem.'),
'ABS': ('Palavra absoluta', '"somente", "exclusivamente", "sempre", "jamais", "independentemente", "obrigatoriamente", "necessariamente", "em nenhuma hipótese". Tornam falsa uma regra que admite exceção. Foi a segunda pegadinha mais frequente e aparece forte em Medicina Legal, Direito Penal e Processo Penal.', 'Desconfie, mas não elimine por reflexo: 21% das alternativas corretas das questões de texto também trazem marcador de rigidez (exige, veda, impede).'),
'EXC': ('Regra sem exceção, ou exceção como regra', 'O texto legal tem ressalva e a alternativa a apaga (ou o contrário): flagrante, privilégio no furto, vedação de prisão civil, atribuição da PF, imunidade tributária.', 'Estude cada regra com a respectiva exceção, não só a regra.'),
'NUM': ('Número, prazo ou data alterado', 'O conceito está certo e o número não: 1 ano × 6 meses nos registros do Marco Civil, 10 dias no recurso, 30 dias × 15 × 5 na prisão temporária, 21 h às 5 h na busca, percentuais de progressão, três salários e 50% de produtividade.', 'Decore número junto com o dispositivo: prazo, quórum, percentual, horário.'),
'JUR': ('Tese de tribunal distorcida', 'O distrator cita o tribunal certo e inverte a tese, ou a leva além do que ela diz: reconhecimento fotográfico, testemunho indireto, HC contra condenação transitada, nexo causal no incêndio, tráfico privilegiado e hediondez, autolavagem.', 'Estude a tese com o caso original e o limite: quando vale, quando não vale. Prefira o enunciado do informativo ao resumo de cursinho.'),
'INV': ('Inversão ou negação trocada', 'A regra aparece com a negação invertida: o que "exige" vira "dispensa", o que cabe vira "vedado", o que a CPI não pode vira poder próprio de juiz.', 'Reescreva a regra em palavras simples e teste cada alternativa contra ela.'),
'PCE': ('Premissa certa, conclusão errada', 'A primeira metade é verdadeira e a conclusão falha. Nos julgamentos de itens, um item errado derruba a opção inteira.', 'Leia a alternativa até o fim e confira a segunda oração separadamente.'),
'LEG': ('Lei nova ou texto antigo', 'O distrator usa a redação anterior à mudança (improbidade antes da Lei 14.230/2021, injúria racial como injúria simples) ou a questão exige lei recente: Lei 14.994/2024 (feminicídio), Lei 15.358/2026, Lei 14.532/2023, estupro coletivo e registro de cena de intimidade sexual.', 'O edital manda cobrar alterações em vigor até a publicação (item 22.32). Acompanhe leis de 2023 a 2026.'),
'CLA': ('Classificação trocada', 'Natureza ou classificação invertida: dimensão dos direitos humanos, crime habitual × instantâneo, ação penal, prevenção primária × terciária, conceito de tortura.', 'Monte uma tabela de classificações por instituto e revise com frequência.'),
'EXT': ('Extrapolação ou analogia indevida', 'Um fato verdadeiro vira conclusão maior do que suporta: analogia in malam partem, "a docimásia prova absolutamente", "o uso da força admitido contra ameaça ao patrimônio".', 'Pergunte o que o dado prova de fato e o que não prova.'),
'RUI': ('Caso longo com ruído', 'Enunciado longo, com dados e personagens que não mudam a resposta. Concentrou-se em Medicina Legal (Q38, Q39, Q40 e Q43), mais o caso de três agentes da Q54 e o da vitimização na Q92.', 'Leia a pergunta final primeiro e colha do caso só o que ela exige.'),
}
pc_cnt = collections.Counter(p for c in C for p in c['peg'])
pc_q = collections.defaultdict(list)
for c in C:
    for p in c['peg']: pc_q[p].append(c['n'])
pg_html = ''
for p in ['TRC', 'ABS', 'EXC', 'NUM', 'JUR', 'INV', 'PCE', 'LEG', 'CLA', 'EXT', 'RUI']:
    t, desc, how = DEF[p]; k = pc_cnt[p]
    chips = ''.join(f'<a class="qc" href="#q{q}">{q}</a>' for q in pc_q[p][:60])
    pg_html += f'<div class="card pgc"><div class="pgh"><b>{E(t)}</b><span class="cnt">{k} questões</span></div><p>{E(desc)}</p><p class="how"><b>Como se defender:</b> {E(how)}</p><div class="bq">{chips}</div></div>'
# pegadinhas por grupo
def peg_grupo(g):
    qs = [c for c in C if GRUPO[c['disc']] == g]; k = collections.Counter(p for c in qs for p in c['peg'])
    return len(qs), k
pgg = {g: peg_grupo(g) for g in 'bde'}

# ---------------- gabarito e tamanho
let = collections.Counter(g for g in GAB if g != 'X'); lmax = max(let.values())
NVAL = sum(let.values()); ANUL = [c['n'] for c in C if c.get('anulada')]
let_html = ''.join(f'<div class="lb"><div class="lbar"><i style="height:{let[l]/lmax*100:.0f}%"></i></div><b>{l}</b><span>{let[l]}</span></div>' for l in 'ABCDE')
pares = [(GAB[i - 1], GAB[i]) for i in range(1, 100) if GAB[i] != 'X' and GAB[i - 1] != 'X']
runs = sum(1 for a, b in pares if a == b); runs_n = len(pares)
est = [c for c in C if not c.get('anulada') and c['alt']['media_len'] >= 70 and c['alt']['itens'] == 0]
N = len(est)
rk = collections.Counter(c['alt']['rank'] for c in est)
longest = rk[1]; top2 = rk[1] + rk[2]; short = rk[5]
lenc = statistics.mean(c['alt']['len_correta'] for c in est); lenw = statistics.mean(c['alt']['len_erradas'] for c in est)
abc = statistics.mean(c['alt']['abs_correta'] for c in est); abw = statistics.mean(c['alt']['abs_erradas'] for c in est)
abc_share = 100 * sum(1 for c in est if c['alt']['abs_correta'] > 0) / N
hed_share = 100 * sum(1 for c in est if c['alt']['hed_correta'] > 0) / N
hedc = statistics.mean(c['alt']['hed_correta'] for c in est); hedw = statistics.mean(c['alt']['hed_erradas'] for c in est)
rk_html = ''.join(f'<div class="b"><div class="bl">{lab}</div><span class="bt"><i style="width:{rk.get(i,0)/N*100/0.55:.0f}%"></i></span><div class="bv">{rk.get(i,0)} · {rk.get(i,0)/N*100:.0f}%</div></div>' for i, lab in [(1, 'Mais longa'), (2, '2ª mais longa'), (3, '3ª'), (4, '4ª'), (5, 'Mais curta')])
def grp_len(g):
    s = [c for c in est if GRUPO[c['disc']] == g]
    return len(s), sum(1 for c in s if c['alt']['rank'] == 1), sum(1 for c in s if c['alt']['rank'] <= 2), statistics.mean(c['alt']['len_correta'] for c in s), statistics.mean(c['alt']['len_erradas'] for c in s)
gl = {g: grp_len(g) for g in 'bde'}
grp_rows = ''.join(f'<tr><td>{GNOME[g]}</td><td class="n">{gl[g][0]}</td><td class="n">{gl[g][1]} · {100*gl[g][1]/gl[g][0]:.0f}%</td><td class="n">{100*gl[g][2]/gl[g][0]:.0f}%</td><td class="n">{gl[g][3]:.0f} × {gl[g][4]:.0f}</td></tr>' for g in 'bde')

# ---------------- cobrança (perfil) comparado
CR = list(csv.DictReader(open(P + "dados/provas/cobranca_cebraspe.csv", encoding="utf-8")))
def sel(prova=None, grupo=None, disc=None, excl=None):
    return [r for r in CR if (prova is None or r['prova_id'] == prova) and (grupo is None or r['grupo'] == grupo) and (disc is None or r['disciplina'] in disc) and (excl is None or r['prova_id'] not in excl)]
def pct(x, f): return 100 * sum(1 for r in x if r['fonte'] == f) / len(x) if x else 0
def hip(x): return 100 * sum(int(r['hipotetico']) for r in x) / len(x) if x else 0
DIR = ['DP', 'DPP', 'LPE', 'DA', 'DC', 'DH']
def mine(disc, kind):
    q = [c for c in C if c['disc'] in disc]
    if kind == 'J': return 100 * sum(1 for c in q if c['auto_fonte'] == 'J') / len(q)
    return 100 * sum(c['auto_hip'] for c in q) / len(q)
cob_rows = ''
for lab, ds in [('Direito Penal', ['DP']), ('Processo Penal', ['DPP']), ('Legislação Especial', ['LPE']), ('Direito Administrativo', ['DA']), ('Direito Constitucional', ['DC']), ('Direitos Humanos', ['DH']), ('Medicina Legal', ['ML']), ('Criminologia', ['CRIM']), ('Grupo I (Digital, Civil, Proc. Civil, Agrário, Ambiental)', ['DDIG', 'DCIV', 'DPC', 'DAGR', 'DAMB'])]:
    hd = sel(grupo='delegado', disc=ds, excl=['PCMA26_DEL']); oi = sel(prova='PCMA26_OI', disc=ds)
    oi_j = f'{pct(oi, "J"):.0f}%' if oi else '–'; oi_h = f'{hip(oi):.0f}%' if oi else '–'
    cob_rows += (f'<tr><td><b>{E(lab)}</b></td><td class="n">{pct(hd, "J"):.0f}%</td><td class="n">{oi_j}</td><td class="n hl">{mine(ds, "J"):.0f}%</td>'
                 f'<td class="n">{hip(hd):.0f}%</td><td class="n">{oi_h}</td><td class="n hl">{mine(ds, "H"):.0f}%</td></tr>')
qd = [c for c in C]; hd_all = sel(grupo='delegado', excl=['PCMA26_DEL']); oi_all = sel(prova='PCMA26_OI', disc=DIR)
tot_rows = ''
hd_dir = sel(grupo='delegado', disc=DIR + ['DCIV', 'DPC', 'DAGR', 'DAMB', 'DDIG'], excl=['PCMA26_DEL'])
qdir = [c for c in C if c['disc'] in DIR + ['DCIV', 'DPC', 'DAGR', 'DAMB', 'DDIG']]
for f, lab in [('J', 'Cita jurisprudência ou súmula'), ('L', 'Cita lei, artigo ou código'), ('D', 'Cita doutrina ou teoria'), ('S', 'Sem citação (conceito)')]:
    mv = 100 * sum(1 for c in qdir if c['auto_fonte'] == f) / len(qdir)
    rv = 100 * sum(1 for c in qdir if c['fonte'] == f) / len(qdir)
    oi_dir = sel(prova='PCMA26_OI', disc=DIR)
    tot_rows += f'<tr><td>{lab}</td><td class="n">{pct(hd_dir, f):.0f}%</td><td class="n">{pct(oi_dir, f):.0f}%</td><td class="n hl">{mv:.0f}%</td><td class="n">{rv:.0f}%</td></tr>'
leit = collections.Counter(c['fonte'] for c in C)
nJ = sum(1 for c in C if c['fmt'] == 'J'); nC = sum(1 for c in C if c['fmt'] == 'C'); nA = 100 - nJ - nC
hip_tot = sum(c['auto_hip'] for c in C)
jur_tot = sum(1 for c in C if c['auto_fonte'] == 'J')

if len(sys.argv) == 1:
    print('NP', NP, 'cov', cov_tot, blk_tot)
    print('N', N, 'longest', longest, 'top2', top2, 'short', short, 'lenc', round(lenc), 'lenw', round(lenw), 'abc', round(abc, 2), 'abw', round(abw, 2), 'abc_share', round(abc_share), 'hed', round(hed_share), round(hedc, 2), round(hedw, 2))
    print('let', dict(let), 'NVAL', NVAL, 'runs', runs, runs_n, 'anul', ANUL, 'fmt', nA, nJ, nC, 'fonte leit', dict(leit), 'hip', hip_tot, 'jur', jur_tot)
    print('pegs', pc_cnt, {g: (v[0], dict(v[1])) for g, v in pgg.items()})
    print('grp len', gl)
    print('aus', aus_txt)
    for d in ORDEM: print(d, QED[d], round(MED.get(d, 0), 1), round(MA18.get(d, 0), 1), [l for _, l in unc_all[d]][:0], len(unc_all[d]), '/', len(ED[d]))
    raise SystemExit

# ---------------- visual compartilhado (raio_x_visual.py)
sys.path.insert(0, P + 'scripts')
import raio_x_visual as V
bl_html, cov_tot, blk_tot = V.cov_cards(ORDEM, NOME, GRUPO, QED, ED, C)
qt = V.qrows(C, GRUPO, bl_label, FONTE, FMT, PEGN)
pg_html = V.pg_cards(DEF, C)
heat = V.heat(C, ORDEM, NOME)
div_html = V.div_bars([(NOME[d], GRUPO[d], QED[d], MED.get(d, 0.0), MA18.get(d, 0.0)) for d in ORDEM], 'MA 2018')
stack = V.stack_bar([('Grupo I', 20, 'b'), ('Grupo II', 32, 'd'), ('Grupo III', 48, 'e')]) + '<p class="stackn">Grupo I: Digital, Civil, Processo Civil, Agrário e Ambiental · Grupo II: Administrativo, Constitucional, Medicina Legal e Direitos Humanos · Grupo III: Penal, Processo Penal, Legislação Especial e Criminologia.</p>'
qmap = V.qmap(C, GRUPO, FONTE, [('b', 'Grupo I (20)'), ('d', 'Grupo II (32)'), ('e', 'Grupo III (48)')])
PEGORD = ['TRC', 'ABS', 'EXC', 'NUM', 'JUR', 'INV', 'PCE', 'LEG', 'CLA', 'EXT', 'RUI']

# ---------------- montagem
_l = sorted(let.items(), key=lambda x: -x[1])
LTXT = f'{_l[0][0]} aparece {_l[0][1]} vezes e {_l[-1][0]} só {_l[-1][1]}'
data = dict(css=V.css(), stack=stack, qmap=qmap, heat=heat, div_html=div_html, disc_html=disc_html, bl_html=bl_html, qt=qt, pg_html=pg_html, let_html=let_html, rk_html=rk_html, cob_rows=cob_rows, tot_rows=tot_rows, grp_rows=grp_rows,
            cov_tot=cov_tot, blk_tot=blk_tot, cov_pct=f'{100*cov_tot/blk_tot:.0f}', N=N, longest=longest, longest_pct=f'{100*longest/N:.0f}', top2=top2, top2_pct=f'{100*top2/N:.0f}', short=short, short_pct=f'{100*short/N:.0f}',
            lenc=f'{lenc:.0f}', lenw=f'{lenw:.0f}', abc=f1(abc), abw=f1(abw), abc_share=f'{abc_share:.0f}', hedgec=f'{hed_share:.0f}', hedgecm=f1(hedc), hedgewm=f1(hedw),
            nval=NVAL, runs_n=runs_n, runs_pct=f'{100*runs/runs_n:.0f}', lesp=f'{NVAL/5:.0f}', ltxt=LTXT, gI=f'{gl["b"][3]:.0f}', gIw=f'{gl["b"][4]:.0f}', gII=f'{gl["d"][3]:.0f}', gIIw=f'{gl["d"][4]:.0f}', gIII=f'{gl["e"][3]:.0f}', gIIIw=f'{gl["e"][4]:.0f}',
            la=let['A'], lb=let['B'], lc=let['C'], ld=let['D'], le=let['E'], runs=runs, nJ=nJ, nC=nC, nA=nA, aus_txt=aus_txt, NP=NP,
            jur_tot=jur_tot, hip_tot=hip_tot, leitJ=leit['J'], leitL=leit['L'], leitD=leit['D'],
            js=V.js(json.dumps([[d, d] for d in ORDEM], ensure_ascii=False), json.dumps(V.pegs_filter(PEGN, PEGORD), ensure_ascii=False)))
for k in ['TRC', 'ABS', 'EXC', 'NUM', 'JUR', 'INV', 'PCE', 'LEG', 'CLA', 'EXT', 'RUI']: data['c_' + k] = pc_cnt[k]
t = open(P + "scripts/raio_x_pcma26_del_modelo.html", encoding="utf-8").read()
for k, val in data.items(): t = t.replace('{{' + k + '}}', str(val))
left = re.findall(r'\{\{(\w+)\}\}', t)
assert not left, left
open(sys.argv[1], 'w', encoding='utf-8').write('<!DOCTYPE html>\n' + t)
print('ok', len(t))
