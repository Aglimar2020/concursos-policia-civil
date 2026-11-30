#!/usr/bin/env python3
"""Gera o raio-x da banca Cebraspe (policial) a partir de dados/provas/questoes.csv.
Saidas: scripts/_raio_x_cebraspe.html (artefato) e docs/raio_x_cebraspe.md. Guarda so classificacao/gabarito."""
import csv, collections, html, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rows = [r for r in csv.DictReader(open(f"{ROOT}/dados/provas/questoes.csv", encoding="utf-8")) if r["banca"] == "Cebraspe"]
import json
DISC = {d["codigo"]:d["nome"] for d in json.load(open(f"{ROOT}/dados/disciplinas.json",encoding="utf-8"))}
def grp(r): return "DEL" if r["grupo_cargo"]=="delegado" else "OI"
def share(R, top=10):
    c=collections.Counter(r["disciplina"] for r in R); n=len(R)
    return [(k,100*v/n,v) for k,v in c.most_common(top)]
def period(R,lo,hi): return [r for r in R if lo<=int(r["ano"])<=hi]
DEL=[r for r in rows if grp(r)=="DEL"]; OI=[r for r in rows if grp(r)=="OI"]
GEN={"Direito Constitucional","Direito Administrativo","Direito Penal","Criminologia","Direito Civil","Processo penal e investigação","Direito Penal, parte geral e especial","Legislação penal extravagante","Medicina legal"}
def recorr(R):
    R=[r for r in R if r["subtema"].strip() not in GEN]
    prov=collections.defaultdict(set); cnt=collections.Counter()
    for r in R:
        k=(r["disciplina"],r["subtema"].strip()); prov[k].add(r["prova_id"]); cnt[k]+=1
    n=len(R); np_=len({r["prova_id"] for r in R})
    cov={m:100*sum(v for k,v in cnt.items() if len(prov[k])>=m)/n for m in (2,3,4,5)}
    top=sorted(cnt,key=lambda k:(-len(prov[k]),-cnt[k]))[:12]
    return cov,[(k,len(prov[k]),cnt[k]) for k in top],np_
covD,topD,nD=recorr(DEL); covO,topO,nO=recorr(OI)
anul=collections.Counter(r["disciplina"] for r in rows if r["gabarito"]=="X"); tot=collections.Counter(r["disciplina"] for r in rows)
anul_rank=sorted([(k,100*anul[k]/tot[k],anul[k],tot[k]) for k in tot if tot[k]>=40],key=lambda x:-x[1])
nX=sum(anul.values())
e=html.escape
def bars(items,maxv=None,fmt="{:.1f}%"):
    maxv=maxv or max(v for _,v,*_ in items)
    out=['<div class="bars">']
    for lab,v,*_ in items:
        out.append(f'<div class="b"><span class="bl">{e(lab)}</span><span class="bt"><i style="width:{100*v/maxv:.1f}%"></i></span><span class="bv">{fmt.format(v)}</span></div>')
    out.append('</div>'); return "".join(out)
def sh(R,top=10): return [(DISC.get(k,k),v,n) for k,v,n in share(R,top)]
def table(head,body,cls=""):
    h="".join(f"<th>{e(x)}</th>" for x in head)
    b="".join("<tr>"+"".join(f"<td>{x}</td>" for x in r)+"</tr>" for r in body)
    return f'<div class="tw"><table class="{cls}"><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'
def subt(top): return table(["Disciplina","Subtema","Provas","Questões"],[[e(DISC.get(d,d)),e(s),str(p),str(q)] for (d,s),p,q in top])
D1,D2,D3=period(DEL,2016,2018),period(DEL,2021,2024),period(DEL,2025,2026)
O1,O2=period(OI,2016,2018),period(OI,2021,2023)
def shifts(a,b,top=8):
    ca=dict((k,v) for k,v,_ in share(a,40)); cb=dict((k,v) for k,v,_ in share(b,40))
    d=[(DISC.get(k,k),cb.get(k,0)-ca.get(k,0)) for k in set(ca)|set(cb)]
    d.sort(key=lambda x:-abs(x[1])); return d[:top]
shD=shifts(D2,D3)
def diverge(items):
    m=max(abs(v) for _,v in items); o=['<div class="bars">']
    for l,v in sorted(items,key=lambda x:-x[1]):
        cls="pos" if v>=0 else "neg"
        o.append(f'<div class="b"><span class="bl">{e(l)}</span><span class="bt {cls}"><i style="width:{100*abs(v)/m:.1f}%"></i></span><span class="bv">{v:+.1f} pp</span></div>')
    o.append("</div>"); return "".join(o)
TAB_NOTA=table(["Modelo","Como pontua","Concursos"],[
 ["Certo/errado líquido","Cada item errado desconta um acerto (+1 / −1)","DF 2026 (120 itens; mínimo de 36 no conjunto)"],
 ["Certo/errado normalizado","Nota líquida convertida por 50÷(50−n)","AL 2021, DF 2019, DF 2020, AL 2022, AL 2026"],
 ["Múltipla escolha com desconto","Erro desconta 0,25","SE 2016, GO 2016, GO 2016 Delegado, MT 2017"],
 ["Múltipla escolha sem desconto","Acerto +1, erro 0","MA 2017, RO 2022, ES 2022, PE 2023, CE 2025, MA 2026, PE 2026"]])
TAB_CR=table(["Situação do CR","Delegado (15 editais)","Linha OI (13 editais)"],[
 ["Com quantitativo","MA 2017 (80), AL 2022, CE 2025 (200), MA 2026 (174), DF 2026 (100)","MA 2017 (Inv. 140, Esc. 60), DF 2020 (1.200), MA 2026 (714), AL 2026 (Agente 65, Esc. 85)"],
 ["Sim, sem número fixo","PE 2016 (até 4× as vagas)","PE 2016 (até 4× as vagas)"],
 ["Só no nome do concurso","PB 2021, RO 2022, MT 2017 (só CR)","DF 2019, PB 2021, RO 2022"],
 ["Exclui expressamente","GO 2016","GO 2016, AL 2021"],
 ["Não menciona","SE 2018, RJ 2021, ES 2022, PE 2023, PE 2026","SE 2021, PE 2023, PE 2026"]])

# ---- perfil de cobranca (dados/provas/cobranca_cebraspe.csv: heuristica de palavras-chave; nao guarda enunciados)
cob=list(csv.DictReader(open(f"{ROOT}/dados/provas/cobranca_cebraspe.csv",encoding="utf-8")))
YR={}
import json as _j
_P=_j.load(open(f"{ROOT}/dados/provas/provas.json",encoding="utf-8")); _P=_P if isinstance(_P,list) else _P.get("provas",list(_P.values()))
for _p in _P: YR[_p["id"]]=_p["ano"]
def pc(v,n): return f"{100*v/n:.0f}%"
def cob_table(codes):
    body=[]
    for d in codes:
        S=[r for r in cob if r["disciplina"]==d]
        if len(S)<13: continue
        n=len(S); c=collections.Counter(r["fonte"] for r in S)
        body.append((n,[e(DISC.get(d,d)),str(n),pc(c["J"],n),pc(c["D"],n),pc(c["L"],n),pc(c["S"],n),pc(sum(r["hipotetico"]=="1" for r in S),n)]))
    body.sort(key=lambda x:-x[0]); return table(["Disciplina","Questões","Jurisprudência","Doutrina/teoria","Lei citada","Sem marcador","Caso hipotético"],[b for _,b in body])
JUR=["DP","DPP","DC","DA","LPE","DCIV","DAMB","DH","DFT","DEMP","DPC","LI","REG"]
OUT=["ML","CRIM","CONT","ARQ","INF"]
lp=[r for r in cob if r["disciplina"]=="LP"]
lpc=collections.Counter(r["lp"] for r in lp)
LPN={"G":"Gramática (morfossintaxe, pontuação, reescrita)","I":"Interpretação e tipologia","O":"Redação oficial","C":"Coesão e vocabulário"}
LPB=bars([(LPN[k],100*lpc[k]/len(lp)) for k in "GIOC"],100)
inf=[r for r in cob if r["disciplina"]=="INF"]; INFP=100*sum(r["ferramenta"]=="1" for r in inf)/len(inf)
JURS=[r for r in cob if r["disciplina"] in set(JUR[:11])]
def per_rows(S):
    n=len(S); c=collections.Counter(r["fonte"] for r in S); return [str(n),pc(c["J"],n),pc(c["D"],n),pc(c["L"],n),pc(c["S"],n),pc(sum(r["hipotetico"]=="1" for r in S),n)]
TAB_TREND=table(["Recorte (disciplinas jurídicas)","Questões","Jurisprudência","Doutrina/teoria","Lei citada","Sem marcador","Caso hipotético"],
 [["Delegado"]+per_rows([r for r in JURS if r["grupo"]=="delegado"]),
  ["Agente, Investigador e Escrivão"]+per_rows([r for r in JURS if r["grupo"]!="delegado"]),
  ["Delegado 2016–18"]+per_rows([r for r in JURS if r["grupo"]=="delegado" and YR[r["prova_id"]]<=2018]),
  ["Delegado 2021–24"]+per_rows([r for r in JURS if r["grupo"]=="delegado" and 2021<=YR[r["prova_id"]]<=2024]),
  ["Delegado 2025–26"]+per_rows([r for r in JURS if r["grupo"]=="delegado" and YR[r["prova_id"]]>=2025])])
PAGE=open(f"{ROOT}/scripts/raio_x_cebraspe_modelo.html",encoding="utf-8").read()
vars_={
 "TAB_NOTA":TAB_NOTA,"TAB_JUR":cob_table(JUR),"TAB_OUT":cob_table(OUT),"TAB_TREND":TAB_TREND,"BARS_LP":LPB,"N_COB":str(len(cob)),"PCT_COB":f"{100*len(cob)/len(rows):.0f}","N_LP":str(len(lp)),"INF_P":f"{INFP:.0f}","N_INF":str(len(inf)),"TAB_CR":TAB_CR,"N_TOT":f"{len(rows):,}".replace(",","."),"N_DEL":str(len(DEL)),"N_OI":str(len(OI)),
 "BARS_DEL":bars(sh(DEL,10)),"BARS_OI":bars(sh(OI,10)),
 "N_D1":str(len(D1)),"N_D2":str(len(D2)),"N_D3":str(len(D3)),"BARS_D3":bars(sh(D3,8)),"BARS_D2":bars(sh(D2,8)),"BARS_D1":bars(sh(D1,8)),
 "SHIFT_D":diverge(shD),
 "COV_D":bars([(f"em ≥{m} provas",covD[m]) for m in (2,3,4,5)],100),
 "COV_O":bars([(f"em ≥{m} provas",covO[m]) for m in (2,3,4,5)],100),
 "GEN_D":f"{100*sum(r['subtema'].strip() in GEN for r in DEL)/len(DEL):.0f}","NP_D":str(nD),"NP_O":str(nO),
 "TOP_D":subt(topD),"TOP_O":subt(topO),
 "ANUL":bars([(DISC.get(k,k),v) for k,v,_,_ in anul_rank[:8]],12),
 "N_X":str(nX),"PCT_X":f"{100*nX/len(rows):.1f}".replace(".",","),
 "C95":f"{covD[3]:.1f}".replace(".",","),"O95":f"{covO[3]:.1f}".replace(".",","),
}
for k,v in vars_.items(): PAGE=PAGE.replace("{{"+k+"}}",v)
assert "{{" not in PAGE,[x for x in PAGE.split("{{")[1:3]]
open(f"{ROOT}/scripts/_raio_x_cebraspe.html","w",encoding="utf-8").write(PAGE)
print("ok",len(PAGE),covD,covO)
for k in ("DEL","OI"): pass
print("TOP D",topD[:5]); print("TOP O",topO[:6]); print("ANUL",anul_rank[:5]); print("shift",shD)
