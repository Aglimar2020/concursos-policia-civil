#!/usr/bin/env python3
"""Planejador de estudos (seção 10.3) → paineis/planejador.html.

Lê os dados embutidos nos radares já gerados (paineis/radar_pcto_*.html), para usar exatamente os mesmos cenários,
assuntos, núcleos e questões: qualquer correção nas estatísticas chega ao cronograma ao rodar este script depois de
gerar_radar.py. Parâmetros em config/planejador.json. Página única com seletor de cargo; o cronograma é calculado
no navegador. Progresso, acertos e materiais ficam só no navegador (exportar/importar JSON); nada pessoal é embutido.

Também indexa materiais/<disciplina>/<assunto>/ em materiais/indice.json (pasta local, fora do git), para importar
na página.

Uso: py -3 -X utf8 -I scripts/gerar_planejador.py
"""
import json
import os
import re
import sys
from datetime import date

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import configuracao as cfg  # noqa: E402

RAIZ = cfg.RAIZ
RADARES = {"delegado": ("radar_pcto_delegado.html", "delegado"), "oi": ("radar_pcto_oi.html", "oficial_investigador")}


def ler_radar(arq):
    with open(os.path.join(RAIZ, "paineis", arq), encoding="utf-8") as f:
        m = re.search(r'<script type="application/json" id="dados">(.*?)</script>', f.read(), re.S)
    return json.loads(m.group(1).replace("<\\/", "</"))


def cargo(chave, arq, ficha):
    X = ler_radar(arq)
    conc = json.load(open(os.path.join(RAIZ, "dados", "concurso_pcto.json"), encoding="utf-8"))["cargos"][ficha]
    usadas = set()
    ass = {}
    for b, L in X["assuntos"].items():
        ass[b] = [[a["disc"], a["sub"], a["nucleo"], a["rank"], a["indice"], a["prio"], a["recortes"]] for a in L]
        for a in L:
            usadas.update(a["recortes"])
    # só as questões que aparecem nos recortes (treino por assunto); índices remapeados
    ordem = sorted(usadas)
    novo = {i: k for k, i in enumerate(ordem)}
    for b in ass:
        for a in ass[b]:
            a[6] = [novo[i] for i in a[6]]
    img_path = os.path.join(RAIZ, "dados", "provas", "imagens_disponiveis.json")
    img_disp = {}
    if os.path.exists(img_path):
        with open(img_path, encoding="utf-8") as fi:
            img_disp = {k: set(v) for k, v in json.load(fi).items()}
    q = [[X["base"][i][0], X["base"][i][1], X["base"][i][4], X["base"][i][8], X["base"][i][5],
          1 if X["base"][i][1] in img_disp.get(X["provas"][X["base"][i][0]]["id"], set()) else 0] for i in ordem]
    provas = [[p["label"], p["banca"], [[x["ini"], x["fim"], x["caderno"]] for x in p["partes"]], p["id"], p.get("formato", "mc5")] for p in X["provas"]]
    cens = {c["id"]: {"nome": c["nome"], "total": c["total"], "itens": [[i["codigo"], i["esp"], i["faixa"]] for i in c["itens"]],
                      "fora": [f["nome"] for f in (c.get("fora_do_numero") or [])]} for c in X["cenarios"]}
    por_banca = {}
    for p in X["provas"]:
        b = p["banca"]
        por_banca[b] = por_banca.get(b, {"provas": 0, "questoes": 0})
        por_banca[b]["provas"] += 1
        por_banca[b]["questoes"] += p.get("n", 0)
    resumo_radar = {
        "n_provas": len(X["provas"]),
        "n_questoes": X.get("n_lidas", len(X["base"])),
        "por_banca": por_banca,
        "selo": X.get("selo_hip", {}),
        "metodo": X.get("metodo", ""),
        "provas_nomes": [f"{p['banca']} · {p['label']} ({p.get('n', 0)} q)" for p in X["provas"]],
        "provas_detalhe": [{"banca": p["banca"], "uf": p.get("uf", ""), "cargo": p.get("cargo", ""), "ano": p.get("ano_prova") or p.get("ano") or ""} for p in X["provas"]],
    }
    return {"id": chave, "titulo": X["titulo"], "radar": arq, "total": X["total"], "padrao": X["padrao"],
            "vistas": [{"id": v["id"], "rotulo": v["rotulo"], "cor": v["cor"]} for v in X["vistas"]], "cen": cens,
            "nomes": X["nomes"], "ass": ass, "ass_pcto26": assuntos_pcto26(chave, ass.get("Cebraspe", [])),
            "q": q, "provas": provas, "discursiva": X["discursiva"],
            "conc": {"vagas": conc["vagas"], "corrigidas": conc.get("discursivas_corrigidas"), "fases": conc["fases"],
                     "discursiva": conc["discursiva"], "status": conc["status"]},
            "local": X["local"], "resumo_radar": resumo_radar}


def assuntos_pcto26(chave, ass_ceb):
    """Camada pós-edital limpa para CEBRASPE_PCTO26 / CEBRASPE_PCTO26_OI:
    - remove ruído de outros estados/PF e itens fora do edital;
    - consolida subtemas fragmentados (INF, CONT, DA) somando índices e recalculando Pareto (N1–N4);
    - injeta tópicos oficiais de REG (Tocantins), LI (leis PC-TO 2026) e INF (Delegado).
    Não altera ass['Cebraspe'] original (preserva paridade com os radares históricos).
    """
    EXCLUIR = {
        ("DA", "Estatuto Policial Federal"),
        ("DA", "Legislação estadual do MA"),
        ("DA", "Direito Administrativo"),
        ("DA", "Direito Administrativo, PAD e contratação"),
        ("DA", "Lei Orgânica Nacional das Polícias Civis"),
        ("CONT", "Contabilidade pública"),
        ("CONT", "Contabilidade geral"),
    }
    SINONIMOS = {
        "CONT": {
            "Balanço patrimonial": "Patrimônio, Contas e Balanço Patrimonial",
            "Patrimônio": "Patrimônio, Contas e Balanço Patrimonial",
            "Balanço patrimonial e patrimônio": "Patrimônio, Contas e Balanço Patrimonial",
            "Contas": "Patrimônio, Contas e Balanço Patrimonial",
            "Escrituração": "Escrituração, Atos/Fatos e Regime de Competência",
            "Escrituração e regime de competência": "Escrituração, Atos/Fatos e Regime de Competência",
            "Atos e fatos administrativos": "Escrituração, Atos/Fatos e Regime de Competência",
            "DRE": "DRE e Demonstrações Contábeis (DFC)",
            "DRE e DFC": "DRE e Demonstrações Contábeis (DFC)",
        },
        "INF": {
            "Segurança da informação": "Segurança da Informação, Malware e Firewall",
            "Segurança: firewall": "Segurança da Informação, Malware e Firewall",
            "Segurança: malware": "Segurança da Informação, Malware e Firewall",
            "Evidência digital e hash": "Segurança da Informação, Malware e Firewall",
            "Windows e Linux": "Sistemas Operacionais (Windows e Linux)",
            "Sistemas operacionais": "Sistemas Operacionais (Windows e Linux)",
            "Linux: links simbólicos": "Sistemas Operacionais (Windows e Linux)",
            "Windows: atalhos": "Sistemas Operacionais (Windows e Linux)",
            "Redes e nuvem": "Redes de Computadores, Protocolos e Nuvem",
            "Redes e protocolos": "Redes de Computadores, Protocolos e Nuvem",
            "Modelos OSI/TCP-IP": "Redes de Computadores, Protocolos e Nuvem",
            "Redes: IPv6": "Redes de Computadores, Protocolos e Nuvem",
            "Computação em nuvem": "Redes de Computadores, Protocolos e Nuvem",
            "Internet, navegadores e e-mail": "Internet, Navegadores, Busca e E-mail",
            "Navegadores e internet": "Internet, Navegadores, Busca e E-mail",
            "Correio eletrônico": "Internet, Navegadores, Busca e E-mail",
            "Mecanismos de busca": "Internet, Navegadores, Busca e E-mail",
            "Editores de texto e planilhas": "Editores de Texto e Planilhas (Word/Excel/Calc)",
            "Editores de texto (Word/Writer)": "Editores de Texto e Planilhas (Word/Excel/Calc)",
            "Planilhas (Excel/Calc)": "Editores de Texto e Planilhas (Word/Excel/Calc)",
            "Banco de dados, big data e programação": "Banco de Dados, Big Data e Sistemas de Informação",
            "Banco de dados e informação": "Banco de Dados, Big Data e Sistemas de Informação",
            "Programação e desenvolvimento": "Banco de Dados, Big Data e Sistemas de Informação",
            "Sistemas de informação e teoria da informação": "Banco de Dados, Big Data e Sistemas de Informação",
            "Ciência de dados e IA": "Ciência de Dados e Inteligência Artificial",
            "Inteligência artificial": "Ciência de Dados e Inteligência Artificial",
        },
        "DA": {
            "Licitações": "Licitações e Contratos (Lei 14.133/2021)",
            "Licitações e contratos": "Licitações e Contratos (Lei 14.133/2021)",
            "Licitações (Lei 14.133/2021)": "Licitações e Contratos (Lei 14.133/2021)",
            "Licitações e contratos, concessões e PPP": "Licitações e Contratos (Lei 14.133/2021)",
            "Poderes administrativos": "Poderes Administrativos e Abuso de Poder",
            "Poderes administrativos e abuso de poder": "Poderes Administrativos e Abuso de Poder",
            "Atos administrativos": "Atos Administrativos",
            "Atos administrativos em espécie": "Atos Administrativos",
            "Atos e processo administrativo": "Atos Administrativos",
            "Princípios e serviços públicos": "Princípios da Administração e Serviços Públicos",
            "Fontes e princípios": "Princípios da Administração e Serviços Públicos",
            "Serviços públicos": "Princípios da Administração e Serviços Públicos",
            "Processo administrativo": "Processo Administrativo e PAD",
            "Processo administrativo federal": "Processo Administrativo e PAD",
            "Processo administrativo disciplinar": "Processo Administrativo e PAD",
            "Bens públicos": "Bens Públicos e Intervenção na Propriedade",
            "Intervenção na propriedade": "Bens Públicos e Intervenção na Propriedade",
            "Bens públicos e intervenção na propriedade": "Bens Públicos e Intervenção na Propriedade",
            "Controle da administração": "Controle da Administração Pública",
            "Controle da Administração": "Controle da Administração Pública",
        },
    }
    SUBSTITUIR_DISCS = {"REG", "LI"} | ({"INF"} if chave == "delegado" else set())
    por_disc = {}
    for row in ass_ceb:
        d, sub, nuc, rnk, idx, prio, rec = row
        if d in SUBSTITUIR_DISCS or (d, sub) in EXCLUIR:
            continue
        sub_limpo = SINONIMOS.get(d, {}).get(sub, sub)
        slot = por_disc.setdefault(d, {}).setdefault(sub_limpo, {"idx": 0.0, "rec": [], "prio": prio})
        slot["idx"] += float(idx or 0.0)
        for qi in (rec or []):
            if qi not in slot["rec"]:
                slot["rec"].append(qi)
        if len(str(prio or "")) > len(str(slot["prio"] or "")):
            slot["prio"] = prio

    # Injetar tópicos oficiais PC-TO 2026 para REG, LI e INF (Delegado)
    oficiais = {
        "REG": [
            ("História do Tocantins: criação, emancipação e formação", 3.2, "★★★"),
            ("Geografia física, hidrografia e biomas do Tocantins", 2.8, "★★★"),
            ("Aspectos socioeconômicos, demografia e regiões do TO", 2.0, "★★"),
            ("Organização política, símbolos e cultura do Tocantins", 1.4, "★"),
        ],
        "LI": (
            [
                ("Estatuto PC-TO (Lei 3.461/2019): organização e carreira", 3.5, "★★★"),
                ("Estatuto PC-TO (Lei 3.461/2019): regime disciplinar e direitos", 3.0, "★★★"),
                ("Lei Orgânica Nacional das Polícias Civis (LONPC · Lei 14.735/2023)", 2.2, "★★"),
                ("Unificação Oficial Investigador (Lei Estadual 4.653/2025)", 1.8, "★★"),
            ] if chave == "oi" else [
                ("Estatuto PC-TO (Lei 3.461/2019): regime jurídico e disciplinar", 3.5, "★★★"),
                ("Carreira e organização de Delegado (Lei 2.314/2010 e Lei 4.948/2025)", 3.0, "★★★"),
                ("Lei Orgânica Nacional das Polícias Civis (LONPC · Lei 14.735/2023)", 2.2, "★★"),
            ]
        ),
    }
    if chave == "delegado":
        oficiais["INF"] = [
            ("Segurança da Informação, Malware e Criptografia", 3.2, "★★★"),
            ("Redes de Computadores, Internet e Nuvem", 2.8, "★★★"),
            ("Sistemas Operacionais (Windows e Linux)", 2.4, "★★"),
            ("Editores de Texto e Planilhas (Office/LibreOffice)", 2.0, "★★"),
            ("Banco de Dados, Ciência de Dados, IA e LGPD", 1.6, "★"),
        ]
    for d, lista in oficiais.items():
        por_disc[d] = {sub: {"idx": idx, "rec": [], "prio": prio} for sub, idx, prio in lista}

    # Recalcular Pareto (N1 <=50%, N2 <=67%, N3 <=80%, Cauda >80%) por disciplina
    saida = []
    for d in sorted(por_disc):
        itens = sorted(por_disc[d].items(), key=lambda kv: (-kv[1]["idx"], kv[0]))
        soma = sum(v["idx"] for _, v in itens) or 1.0
        acum = 0.0
        for rnk, (sub, v) in enumerate(itens, 1):
            frac_antes = acum / soma
            acum += v["idx"]
            if rnk == 1 or frac_antes < 0.50:
                nuc = 1
            elif frac_antes < 0.67:
                nuc = 2
            elif frac_antes < 0.80:
                nuc = 3
            else:
                nuc = 4
            prio = v["prio"] or ("★★★" if nuc == 1 else "★★" if nuc == 2 else "★")
            saida.append([d, sub, nuc, rnk, round(v["idx"], 3), prio, v["rec"]])
    return saida


def indexar_materiais():
    """materiais/<disciplina>/<assunto>/<arquivos> → materiais/indice.json {"itens": {"DISC|assunto": [caminhos]}}."""
    raiz = os.path.join(RAIZ, "materiais")
    os.makedirs(raiz, exist_ok=True)
    itens = {}
    for d in sorted(os.listdir(raiz)):
        pd = os.path.join(raiz, d)
        if not os.path.isdir(pd):
            continue
        for s in sorted(os.listdir(pd)):
            ps = os.path.join(pd, s)
            if os.path.isdir(ps):
                arqs = sorted(f for f in os.listdir(ps) if os.path.isfile(os.path.join(ps, f)))
                if arqs:
                    itens[f"{d}|{s}"] = [f"materiais/{d}/{s}/{f}" for f in arqs]
    ind = {"_doc": "Índice dos materiais de estudo (seção 10.3), privado e fora do git. Gerado por scripts/gerar_planejador.py a partir "
                   "de materiais/<código da disciplina>/<assunto exatamente como no radar>/. Importe na página do planejador "
                   "(botão 'Importar materiais'); os caminhos são relativos à raiz do projeto.",
           "gerado_em": date.today().isoformat(), "itens": itens}
    with open(os.path.join(raiz, "indice.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(ind, f, ensure_ascii=False, indent=1)
    return len(itens)


def main():
    cloud_path = os.path.join(RAIZ, "config", "cloud.json")
    cloud = {}
    if os.path.exists(cloud_path):
        with open(cloud_path, encoding="utf-8") as fc:
            cloud = json.load(fc)
    dados = {"cargos": {k: cargo(k, *v) for k, v in RADARES.items()}, "params": cfg.carregar("planejador"),
             "cloud": {"url": cloud.get("supabase_url", ""), "key": cloud.get("supabase_anon_key", ""), "fase": cloud.get("fase_padrao", "pre_edital"), "modo_full": bool(cloud.get("modo_full_liberado", False)), "whatsapp": cloud.get("whatsapp_suporte", "")},
             "gerado_em": date.today().strftime("%d/%m/%Y")}
    carga = json.dumps(dados, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    with open(os.path.join(AQUI, "planejador_modelo.html"), encoding="utf-8") as f:
        html = f.read().replace("__DADOS__", carga)
    for marca, arq in (("__VISUAL_CSS__", "visual.css"), ("__VISUAL_JS__", "visual.js"),
                       ("__APPROVAL_TECHNIQUES__", "approval-techniques.js")):
        with open(os.path.join(AQUI, arq), encoding="utf-8") as fv:
            html = html.replace(marca, fv.read())
    saida = os.path.join(RAIZ, "paineis", "planejador.html")
    with open(saida, "w", encoding="utf-8", newline="\n") as f:
        f.write(html)
    n = indexar_materiais()
    print(f"{saida} {os.path.getsize(saida)} bytes | cargos: {', '.join(dados['cargos'])} | materiais indexados: {n} assuntos")


if __name__ == "__main__":
    main()
