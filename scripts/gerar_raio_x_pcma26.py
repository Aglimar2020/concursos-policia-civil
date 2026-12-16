#!/usr/bin/env python3
"""Gera a página "Raio-X PC-MA 2026 Oficial Investigador" (artefato) a partir de
dados/provas/analise_pcma26_oi.json (classificação, pegadinhas, estatísticas de alternativas e gabarito),
dos cenários (média Cebraspe e MA 2018) e do perfil de cobrança. Não usa enunciados.
Uso: python3 -I scripts/gerar_raio_x_pcma26.py SAIDA.html
As estatísticas de tamanho das alternativas e de palavras absolutas foram calculadas uma vez sobre o caderno
(que não fica na base) e estão no JSON (campos est, sumry, hedge)."""
import json, re, csv, collections, statistics, html, sys, os
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = RAIZ + "/"
A = json.load(open(P + "dados/provas/analise_pcma26_oi.json", encoding="utf-8"))
GAB = A["gab"]; gab = {i + 1: g for i, g in enumerate(GAB)}
C = A["C"]; est = A["est"]; S = A["sumry"]; fx = A["fx"]
D = {"MED": None, "MA17": None}
cen = json.load(open(P + "dados/cenarios_banca_oi.json", encoding="utf-8"))["cenarios"]
def shares(i):
    s = [x for x in cen if x["id"] == i][0]; return {it["codigo"]: it["esp100"] for it in s["itens"]}
D["MED"] = shares("CEBRASPE_MEDIA_OI"); D["MA17"] = shares("CEBRASPE_MA17_INV")

ED={
'LP':[('1','Compreensão e interpretação'),('2','Tipos e gêneros textuais'),('3','Ortografia oficial'),('4','Coesão textual'),('5','Morfossintaxe, pontuação, concordância, regência, crase'),('6','Reescrita e significação'),('7','Correspondência oficial')],
'INF':[('1','Internet e intranet'),('2','Sistemas operacionais (Windows e Linux)'),('3','Editores de texto, planilhas e apresentações'),('4','Correio eletrônico'),('5','Navegação e busca'),('6','Redes de computadores'),('7','Computação em nuvem'),('8','Segurança da informação e investigação digital'),('9','Inteligência artificial e machine learning'),('10','Criptomoedas')],
'RLM':[('1','Estruturas lógicas'),('2','Lógica de argumentação'),('3','Lógica sentencial'),('4','Lógica de primeira ordem'),('5','Contagem e probabilidade'),('6','Operações com conjuntos'),('7','Problemas aritméticos, geométricos e matriciais')],
'CONT':[('1','Conceitos e objetivos'),('2','Patrimônio'),('3','Atos e fatos administrativos'),('4','Contas'),('5','Plano de contas'),('6','Escrituração'),('7','Contabilização de operações'),('8','Balancete'),('9','Balanço patrimonial'),('10','DRE'),('11','Lei 6.404/1976 e CPC'),('12','NBC TSP')],
'EST':[('1','Estatística descritiva'),('2','Probabilidade'),('3','Inferência estatística'),('4','Regressão linear'),('5','Técnicas de amostragem')],
'ADM':[('1','Administração gerencial e comportamento'),('2','Administração financeira e orçamentária')],
'REG':[('H','História do Maranhão (14 itens)'),('G','Geografia do Maranhão (15 itens)')],
'DP':[('1','Aplicação da lei penal'),('2','Teoria geral do crime: conceitos'),('3','Fato típico, ilicitude, culpabilidade, punibilidade'),('4','Imputabilidade penal'),('5','Concurso de pessoas'),('6','Crimes contra a pessoa'),('7','Crimes contra o patrimônio'),('8','Crimes contra a dignidade sexual'),('9','Crimes contra a incolumidade pública'),('10','Crimes contra a paz pública'),('11','Crimes contra a fé pública'),('12','Crimes contra a administração pública')],
'DPP':[('1','Princípios, conceito e sistemas'),('2','Inquérito policial'),('3','Prova (arts. 158 a 250)'),('4','Prisão em flagrante e preventiva'),('5','Prisão temporária (Lei 7.960)'),('6','Outras medidas cautelares')],
'DA':[('1','Estado, governo e administração'),('2','Organização administrativa da União'),('3','Lei 8.112/1990'),('4','Licitações (Lei 14.133/2021)'),('5','Atos administrativos'),('6','Lei 4.878/1965 (policiais federais e DF)'),('7','Improbidade (Lei 8.429/1992)'),('8','Poderes administrativos'),('9','Controle e responsabilidade civil'),('10','Leis estaduais do MA (8.508/2006 e 6.107/1994)'),('12','Lei estadual 10.238/2015'),('13','Lei 14.735/2023 (LONPC)')],
'DC':[('1','Estado e Constituição (classificação)'),('2','Preâmbulo, princípios e dignidade'),('3','Direitos e garantias fundamentais'),('4','Remédios constitucionais'),('5','Organização político-administrativa'),('6','Administração pública e servidores'),('7','Poder Executivo'),('8','Poder Legislativo'),('9','Poder Judiciário'),('10','Funções essenciais à Justiça'),('11','Segurança pública'),('12','Ordem social')],
'LPE':[('1','Lei de Drogas (11.343)'),('2','Abuso de autoridade (13.869)'),('3','Tortura (9.455)'),('4','ECA (8.069)'),('5','Desarmamento (10.826)'),('6','Crimes ambientais (9.605)'),('7','Maria da Penha (11.340)'),('8','Investigação criminal (12.830)'),('9','Lavagem de dinheiro (9.613)'),('10','Crimes hediondos (8.072)'),('11','Racismo (7.716)'),('12','Identificação criminal (12.037)'),('14','Juizados Especiais (9.099)'),('15','Estatuto do Idoso (10.741)'),('16','Crimes de trânsito (9.503)'),('17','Crimes eleitorais (4.737)'),('18','Organização criminosa e Lei 15.358/2026'),('20','Interceptação telefônica (9.296)')],
'DH':[('1','Conceito, evolução e dimensões'),('2','DIDH e direito interno (incorporação, hierarquia)'),('3','Sistema global (ONU, DUDH, PIDCP, PIDESC)'),('4','Sistema interamericano'),('5','Controle de convencionalidade'),('6','Direitos humanos na CF/88'),('7','Grupos vulneráveis'),('8','Direitos humanos e atividade policial')],
'ML':[('1','Conceitos e divisões'),('2','Corpo de delito, perícia e peritos'),('3','Documentos médico-legais e identificação'),('4','Métodos de identificação'),('5','Lesões e mortes (contusão, branca, PAF)'),('6','Morte: fenômenos cadavéricos, exumação, causa jurídica'),('7','Exame de locais de crime'),('8','Imputabilidade e capacidade civil')],
'CRIM':[('1','Conceito, métodos e objetos'),('2','Funções e política criminal'),('3','Modelos teóricos e prevenção')],
}
NOME={'LP':'Língua Portuguesa','INF':'Informática','RLM':'Raciocínio Lógico','CONT':'Contabilidade','EST':'Estatística','ADM':'Administração','REG':'Conhecimentos Regionais (MA)','DP':'Direito Penal','DPP':'Processo Penal','DA':'Direito Administrativo','DC':'Direito Constitucional','LPE':'Legislação Especial','DH':'Direitos Humanos','ML':'Medicina Legal','CRIM':'Criminologia'}
QED={'LP':10,'INF':12,'RLM':6,'CONT':6,'EST':4,'ADM':4,'REG':3,'DP':10,'DPP':8,'DA':8,'DC':8,'LPE':8,'DH':5,'ML':5,'CRIM':3}
ORDEM=list(QED)
real = collections.Counter(c["disc"] for c in C)
assert dict(real) == QED
def f1(x): return f"{x:.1f}".replace('.',',')
def pc(x): return f"{round(x)}%"
E=html.escape
PEGN = {"TRC":"Troca de conceito","ABS":"Absoluto","NUM":"Número ou prazo","JUR":"Tese de tribunal distorcida","PCE":"Premissa certa","CLA":"Classificação","EXC":"Exceção","LEG":"Lei nova ou antiga","RUI":"Caso longo","INV":"Inversão","EXT":"Extrapolação","CAL":"Cálculo","INT":"Interdisciplinar"}
GRUPO={'LP':'b','INF':'b','RLM':'b','CONT':'b','EST':'b','ADM':'b','REG':'b','DP':'d','DPP':'d','DA':'d','DC':'d','LPE':'d','DH':'d','ML':'e','CRIM':'e'}
# --- disciplinas
MEDv=lambda d:D['MED'].get(d,0.0)
MAv=lambda d:D['MA17'].get(d,0.0)
rows=[]
mx=max(max(QED.values()),max(MEDv(d) for d in ORDEM))
disc_html=''
for d in ORDEM:
    a=QED[d]; m=MEDv(d); h=MAv(d)
    diff=a-m
    cls='pos' if diff>0.5 else 'neg' if diff<-0.5 else ''
    disc_html+=f'<tr><td><b>{E(NOME[d])}</b></td><td class="n">{a}</td><td class="n">{real[d]}</td><td class="n">{f1(m)}</td><td class="n">{f1(h) if h else "–"}</td><td class="n {cls}">{"+" if diff>0 else ""}{f1(diff)}</td><td><span class="bt"><i style="width:{a/mx*100:.0f}%"></i></span><span class="bt ref"><i style="width:{m/mx*100:.0f}%"></i></span></td></tr>'
# --- blocos
bl_html=''
cov_tot=0;blk_tot=0
for d in ORDEM:
    n=QED[d]; blocks=ED[d]; nb=len(blocks); exp=100/nb
    qs=collections.defaultdict(list)
    for c in C:
        if c['disc']==d: qs[c['bloco']].append(c['n'])
    cov=[b for b in blocks if b[0] in qs]; unc=[b for b in blocks if b[0] not in qs]
    cov_tot+=len(cov); blk_tot+=nb
    rowsb=''
    for bid,lab in sorted(cov,key=lambda b:-len(qs[b[0]])):
        k=len(qs[bid]); sh=k/n*100
        chips=''.join(f'<a class="qc" href="#q{q}">{q}</a>' for q in qs[bid])
        rowsb+=f'<div class="br"><div class="bl">{E(lab)}</div><div class="bt2"><i style="width:{sh:.0f}%"></i><u style="left:{exp:.0f}%"></u></div><div class="bv">{k} q · {sh:.0f}%</div><div class="bq">{chips}</div></div>'
    uncl=''
    if unc: uncl=f'<p class="unc"><b>Não caíram ({len(unc)} de {nb} itens):</b> '+'; '.join(E(l) for _,l in unc)+'.</p>'
    gcls=GRUPO[d]
    bl_html+=f'<div class="card"><h3><span class="dot {gcls}"></span>{E(NOME[d])} <span class="sub">· {n} questões · {len(cov)} de {nb} itens do edital cobrados · esperado uniforme {exp:.0f}% por item</span></h3>{rowsb}{uncl}</div>'
# --- tabela de questões
FONTE={'L':'Lei','J':'Jurisprudência','D':'Doutrina','S':'Conceito/sem citação'}
FMT={'A':'Assinale a correta','J':'Julgar itens I a III','C':'Completar a frase'}
PEG={'ABS':'Palavra absoluta','PCE':'Premissa certa, conclusão errada','TRC':'Troca de conceito, papel ou órgão','NUM':'Número, prazo ou data alterado','JUR':'Tese de tribunal distorcida','EXC':'Regra sem exceção / exceção como regra','CLA':'Classificação trocada','LEG':'Lei nova ou texto antigo','RUI':'Caso longo com ruído','INV':'Inversão ou negação trocada','EXT':'Extrapolação ou analogia indevida','CAL':'Erro típico de cálculo','INT':'Interdisciplinar'}
def bl_label(c): return dict(ED[c['disc']])[c['bloco']]
qt=''
for c in C:
    ch=''.join(f'<span class="pg" data-p="{p}" title="{PEGN[p]}: clique para filtrar">{PEGN[p]}</span>' for p in c['peg'])
    qt+=f'<tr id="q{c["n"]}" data-d="{c["disc"]}" data-p="{" ".join(c["peg"])}"><td class="n"><b>{c["n"]}</b></td><td><span class="dot {GRUPO[c["disc"]]}"></span>{c["disc"]}</td><td>{E(bl_label(c))}<div class="as">{E(c["assunto"])}</div><div class="nt">{E(c["nota"])}</div></td><td>{E(FONTE[c["fonte"]])}<div class="as">{E(FMT[c["fmt"]])}</div></td><td class="n"><b>{c["gab"]}</b></td><td>{ch}</td></tr>'
# --- pegadinhas catálogo
pc_cnt=collections.Counter(p for c in C for p in c['peg'])
pc_q=collections.defaultdict(list)
for c in C:
    for p in c['peg']: pc_q[p].append(c['n'])
DEF={
'TRC':('Troca de conceito, papel ou órgão','A alternativa está bem escrita e usa o vocabulário certo, mas atribui a função a outro agente, instituto ou norma (controlador × operador, SMTP × IMAP, atos de poder disciplinar × poder de polícia).','Antes de ler as opções, diga com suas palavras quem faz o quê. Só então compare.'),
'ABS':('Palavra absoluta','"exclusivamente", "somente", "independentemente", "por si só", "automática", "inadmissível em qualquer hipótese". Tornam falsa uma regra que admite exceção.','Desconfie, mas não elimine por reflexo: 25% das alternativas corretas também têm marcador de rigidez (exige, veda, impede).'),
'NUM':('Número, prazo ou data alterado','O conceito está certo e o prazo ou a quantidade não (15 dias × 30, 18 membros × 47, turno único × dois turnos, 1838–41 × 1823).','Decore número junto com o dispositivo: prazo, quórum, composição, anos.'),
'JUR':('Tese de tribunal distorcida','O distrator cita o tribunal certo e inverte a tese, ou aplica a tese a um caso que ela não cobre ("STF reconheceu a atipicidade", "prejuízo concreto é sempre exigido").','Estude a tese com o caso original e o limite: quando vale, quando não vale.'),
'PCE':('Premissa certa, conclusão errada','A primeira metade é verdadeira e a conclusão ou a segunda metade falha. Em Informática, todas as opções abrem com a mesma verdade.','Leia a alternativa até o fim e confira a segunda oração separadamente.'),
'CLA':('Classificação trocada','Natureza ou classificação doutrinária invertida: crime formal × material, instantâneo × permanente, fato permutativo × modificativo, supralegal × constitucional.','Monte uma tabela de classificações por instituto e revise-a com frequência.'),
'EXC':('Regra sem exceção, ou exceção como regra','O texto legal tem uma ressalva e a alternativa a apaga, ou o contrário.','Estude cada regra com a respectiva exceção, não só a regra.'),
'LEG':('Lei nova ou texto antigo','O distrator reproduz a redação anterior à alteração (improbidade antes de 2021, pena do descumprimento de medida protetiva, injúria racial como injúria simples) ou a questão exige lei de 2023 a 2026.','Acompanhe alterações: Leis 14.230/2021, 14.532/2023, 14.735/2023 e 15.358/2026 apareceram.'),
'RUI':('Caso longo com ruído','Enunciado de 10 a 15 linhas com dados que não mudam a resposta. Concentrado em Medicina Legal (93 a 97).','Marque a pergunta final primeiro; depois só colha o que a pergunta exige.'),
'INV':('Inversão ou negação trocada','Quantificador, conectivo ou regra com negação invertida (∀ × ∃, "exige" × "dispensa", frase nominal × oração completa).','Reescreva a regra em palavras simples e teste cada alternativa contra ela.'),
'EXT':('Extrapolação ou analogia indevida','Uma evidência verdadeira vira conclusão maior do que ela suporta (o hash prova integridade, não origem; dano tecidual não prova velocidade), ou analogia in malam partem.','Pergunte o que o dado prova de fato e o que ele não prova.'),
'CAL':('Erro típico de cálculo','Opções numéricas que reproduzem os erros mais comuns (esquecer a raiz, só P(0), complemento).','Resolva antes de olhar as opções e desconfie do primeiro resultado que bate.'),
'INT':('Interdisciplinar','A questão de uma disciplina exige outra: Medicina Legal com CPP e Código Civil.','Estude Medicina Legal com os artigos do CPP (158 a 184) e do Código Civil ao lado.'),
}
# INT não está marcado nas linhas; marcado via RUI/INT? contar pelos registros
pg_html=''
for p in ['TRC','ABS','NUM','JUR','PCE','CLA','EXC','LEG','RUI','INV','EXT','CAL']:
    t,desc,how=DEF[p]; k=pc_cnt[p]; qs=pc_q[p]
    chips=''.join(f'<a class="qc" href="#q{q}">{q}</a>' for q in qs[:40])
    pg_html+=f'<div class="card pgc"><div class="pgh"><b>{E(t)}</b><span class="cnt">{k} questões</span></div><p>{E(desc)}</p><p class="how"><b>Como se defender:</b> {E(how)}</p><div class="bq">{chips}</div></div>'
# --- gabarito letras
let=collections.Counter(GAB); lmax=max(let.values())
let_html=''.join(f'<div class="lb"><div class="lbar"><i style="height:{let[l]/lmax*100:.0f}%"></i></div><b>{l}</b><span>{let[l]}</span></div>' for l in 'ABCDE')
# pos do tamanho
rk=S['rank_dist']; 
rk_html=''.join(f'<div class="b"><div class="bl">{lab}</div><span class="bt"><i style="width:{rk.get(str(i),0)/S["N"]*100/0.55:.0f}%"></i></span><div class="bv">{rk.get(str(i),0)} · {rk.get(str(i),0)/S["N"]*100:.0f}%</div></div>' for i,lab in [(1,'Mais longa'),(2,'2ª mais longa'),(3,'3ª'),(4,'4ª'),(5,'Mais curta')])

# ---------------- visual compartilhado (raio_x_visual.py)
sys.path.insert(0, P + 'scripts')
import raio_x_visual as V
bl_html, cov_tot, blk_tot = V.cov_cards(ORDEM, NOME, GRUPO, QED, ED, C)
qt = V.qrows(C, GRUPO, bl_label, FONTE, FMT, PEGN)
pg_html = V.pg_cards(DEF, C)
heat = V.heat(C, ORDEM, NOME)
div_html = V.div_bars([(NOME[d], GRUPO[d], QED[d], MEDv(d), MAv(d)) for d in ORDEM], 'MA 2018')
stack = V.stack_bar([('Conhecimentos gerais', 45, 'b'), ('Direito', 47, 'd'), ('Forense', 8, 'e')]) + '<p class="stackn">Conhecimentos gerais: Português, Informática, Raciocínio Lógico, Contabilidade, Estatística, Administração e regionais · Direito: Penal, Processo Penal, Administrativo, Constitucional, Legislação Especial e Direitos Humanos · Forense: Medicina Legal e Criminologia.</p>'
qmap = V.qmap(C, GRUPO, FONTE, [('b', 'Conhecimentos gerais (45)'), ('d', 'Direito (47)'), ('e', 'Medicina Legal e Criminologia (8)')])

# --- cobrança comparativa
CR=list(csv.DictReader(open(P+'dados/provas/cobranca_cebraspe.csv',encoding='utf-8')))
DIRS=['DP','DPP','DA','DC','LPE']
def hist(g,d,f): 
    x=[r for r in CR if r['grupo']==g and r['disciplina']==d]
    return 100*sum(1 for r in x if r['fonte']==f)/len(x) if x else 0
def histhip(g,d):
    x=[r for r in CR if r['grupo']==g and r['disciplina']==d]; return 100*sum(int(r['hipotetico']) for r in x)/len(x)
cob_rows=''
for d in DIRS:
    q=[c for c in C if c['disc']==d]; n=len(q)
    mj=100*sum(1 for c in q if fx[str(c['n'])][0]=='J')/n; mh=100*sum(fx[str(c['n'])][1] for c in q)/n
    cob_rows+=f'<tr><td><b>{E(NOME[d])}</b></td><td class="n">{hist("investigador_agente",d,"J"):.0f}%</td><td class="n">{hist("delegado",d,"J"):.0f}%</td><td class="n hl">{mj:.0f}%</td><td class="n">{histhip("investigador_agente",d):.0f}%</td><td class="n">{histhip("delegado",d):.0f}%</td><td class="n hl">{mh:.0f}%</td></tr>'
DIR6={'DP','DPP','DA','DC','LPE','DH'}
q=[c for c in C if c['disc'] in DIR6]
rd=lambda g,f: 100*sum(1 for r in CR if r['grupo']==g and r['disciplina'] in DIR6 and r['fonte']==f)/sum(1 for r in CR if r['grupo']==g and r['disciplina'] in DIR6)
tot_rows=''
for f,lab in [('J','Cita jurisprudência ou súmula'),('L','Cita lei, artigo ou código'),('D','Cita doutrina ou teoria'),('S','Sem citação (conceito)')]:
    mv=100*sum(1 for c in q if fx[str(c['n'])][0]==f)/len(q)
    rv=100*sum(1 for c in q if c['fonte']==f)/len(q)
    tot_rows+=f'<tr><td>{lab}</td><td class="n">{rd("investigador_agente",f):.0f}%</td><td class="n">{rd("delegado",f):.0f}%</td><td class="n hl">{mv:.0f}%</td><td class="n">{rv:.0f}%</td></tr>'
lp_h=[r for r in CR if r['disciplina']=='LP' and r['grupo']=='investigador_agente']
lp_rows=''
LPN={"G":"Gramática (morfossintaxe, pontuação, reescrita)","I":"Interpretação e tipologia","O":"Redação oficial","C":"Coesão e vocabulário"}
for k in 'GIOC':
    h=100*sum(1 for r in lp_h if r['lp']==k)/len(lp_h); m=sum(1 for c in C if c['disc']=='LP' and c['lp']==k)
    lp_rows+=f'<tr><td>{LPN[k]}</td><td class="n">{h:.0f}%</td><td class="n hl">{m*10}% ({m} q)</td></tr>'
# fonte por minha leitura por disciplina
# KPIs
nJ=sum(1 for c in C if c['fmt']=='J'); nC=sum(1 for c in C if c['fmt']=='C'); nA=100-nJ-nC
cov_pct=100*cov_tot/blk_tot
longest=S['longest']; N=S['N']
data=dict(css=V.css(), stack=stack, qmap=qmap, heat=heat, div_html=div_html, disc_html=disc_html,bl_html=bl_html,qt=qt,pg_html=pg_html,let_html=let_html,rk_html=rk_html,cob_rows=cob_rows,tot_rows=tot_rows,lp_rows=lp_rows,
  nJ=nJ,nC=nC,nA=nA,cov_tot=cov_tot,blk_tot=blk_tot,cov_pct=f'{cov_pct:.0f}',longest=longest,N=N,longest_pct=f'{100*longest/N:.0f}',top2=S['top2'],top2_pct=f'{100*S["top2"]/N:.0f}',short=S['shortest'],
  lenc=f'{S["mean_len_c"]:.0f}',lenw=f'{S["mean_len_w"]:.0f}',abc=f'{100*S["c_with_ab"]/N:.0f}',abw=f'{100*S["w_share_with_ab"]:.0f}')

data["hedgec"]=A["hedge"]["hedgec"]; data["hedgecm"]=A["hedge"]["hedgecm"]; data["hedgewm"]=A["hedge"]["hedgewm"]
let = collections.Counter(GAB)
for l in "abcde": data["l" + l] = let[l.upper()]
data["js"] = None
PEGN = {"TRC":"Troca de conceito","ABS":"Absoluto","NUM":"Número ou prazo","JUR":"Tese de tribunal distorcida","PCE":"Premissa certa","CLA":"Classificação","EXC":"Exceção","LEG":"Lei nova ou antiga","RUI":"Caso longo","INV":"Inversão","EXT":"Extrapolação","CAL":"Cálculo","INT":"Interdisciplinar"}
data["js"] = V.js(json.dumps([[d, d] for d in ORDEM], ensure_ascii=False), json.dumps(V.pegs_filter(PEGN, list(PEGN)), ensure_ascii=False))
t = open(P + "scripts/raio_x_pcma26_modelo.html", encoding="utf-8").read()
for k, val in data.items(): t = t.replace("{{" + k + "}}", str(val))
assert not re.findall(r"\{\{(\w+)\}\}", t)
saida = sys.argv[1] if len(sys.argv) > 1 else P + "scripts/_raio_x_pcma26.html"
open(saida, "w", encoding="utf-8").write("<!DOCTYPE html>\n" + t)
print(saida, len(t))
