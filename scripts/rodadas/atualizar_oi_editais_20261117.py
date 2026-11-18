#!/usr/bin/env python3
"""Rodada de 17/11/2026 (noite): confere nos sites do Cebraspe os editais de 2026 que servem de referência
para Oficial Investigador (PC-MA OI, PC-AL Agente/Escrivão, PC-PE Agente/Escrivão) e atualiza dados/editais.json.
Idempotente: pode rodar de novo."""
import sys as _sys
if "--forcar" not in _sys.argv[1:]:
    _sys.exit("Script histórico da rodada de 17/11/2026: regrava dados/editais.json com o que foi lido naquele dia "
              "e pode desfazer atualizações posteriores. Não reexecute. Use --forcar só se tiver certeza.")
import json
import pathlib
R = pathlib.Path(__file__).resolve().parents[2].as_posix() + "/"  # raiz do projeto (funciona com \ e /)
p = R + "dados/editais.json"
d = json.load(open(p, encoding="utf-8"))
E = {e["id"]: e for e in d["editais"]}
HOJE = "2026-11-17"

ma = E["PCMA26_OI"]
ma["fonte_oficial"] = True
pdf_ma = "https://cdn.cebraspe.org.br/concursos/pc_ma_26_investigador/arquivos/9EE70E72CE79EB274C5319BEEB5B9B7D8519FF48DA21986A0830B5DB02C4F8B0.pdf"
ma["fontes"] = [pdf_ma, "http://www.cebraspe.org.br/concursos/pc_ma_26_investigador"]
ma["edital_oficial"] = {"confirmado": True, "url": pdf_ma, "nota": "Edital nº 1 – PCMA – Investigador (13/07/2026), aberto e lido no site do Cebraspe em 17/11/2026."}
ma["observacao"] = ("Quadro por disciplina conferido no edital oficial em 17/11/2026 (bate com o levantamento de preparatório). "
                    "Requisitos: nível superior em qualquer área e CNH tipo B. 100 questões de múltipla escolha com 5 opções (100 pontos), 5 horas; "
                    "discursiva: redação de até 30 linhas sobre tema da atualidade (20 pontos). Vagas conferem: 357 imediatas e 714 de cadastro de reserva. "
                    "A legislação estadual está dentro de Direito Administrativo (Lei 8.508/2006, Estatuto da PC-MA, e Lei 6.107/1994, regime jurídico único).")
ma["ressalvas"] = ["Datas e conteúdo podem mudar por retificação; conferir o edital atualizado."]
ma["ultima_verificacao"] = HOJE

al = E["PCAL26_AGT"]
pdf_al = "https://cdn.cebraspe.org.br/concursos/PC_AL_26/arquivos/5D5AD5B60F3E7BDD8865B1E3FB9965D652ADB351313D202E409B68BE1CEEFCC5.pdf"
al["fonte_oficial"] = True
al["fontes"] = [pdf_al, "https://www.cebraspe.org.br/concursos/PC_AL_26"]
al["edital_oficial"] = {"confirmado": True, "url": pdf_al, "nota": "Edital nº 1 – PC/AL (02/07/2026), aberto e lido no site do Cebraspe em 17/11/2026."}
al["vagas"] = {"total": 300, "imediatas": 150, "cadastro_reserva": 150, "agente_imediatas": 65, "escrivao_imediatas": 85}
al["prova"] = {
    "objetiva_itens": 120, "formato": "certo/errado", "duracao": "4h30 (objetivas e discursiva no mesmo turno)",
    "blocos": {"P1 conhecimentos básicos": 50, "P2 conhecimentos específicos": 70},
    "p1": ["Língua Portuguesa", "Tecnologia da Informação e Segurança Cibernética", "Raciocínio Lógico-Matemático", "Noções de Direitos Humanos", "Atualidades e Ética no Serviço Público"],
    "p2": ["Noções de Direito Penal", "Noções de Direito Processual Penal", "Noções de Direito Constitucional", "Noções de Direito Administrativo", "Legislação Institucional do Estado de Alagoas", "Legislação Penal Especial", "Noções de Contabilidade, Análise Financeira e Crimes contra a Ordem Tributária", "Estatística e Análise de Dados", "Crimes Cibernéticos e Segurança Digital"],
    "discursiva": "Atualidades (1)",
    "nota_estrutura": "Edital não publica o número de itens por disciplina, só por bloco (50 + 70). Não há Medicina Legal, Criminologia nem Administração. Legislação Institucional de AL traz Constituição estadual, Estatuto da PC (Lei 3.437/1975), RJU (Lei 5.247/1991) e Lei Orgânica Nacional das Polícias Civis."}
al["requisitos"] = "Nível superior em qualquer área e CNH categoria B ou superior."
al["observacao"] = "Estrutura conferida no edital oficial em 17/11/2026. Prova objetiva em 06/12/2026 (levantamento de 22/10; recursos do gabarito previstos para 8 a 15/12/2026 no cronograma do edital)."
al["ressalvas"] = ["Agente e Escrivão são cargos próximos do Oficial Investigador: entram como referência de estrutura e de presença das disciplinas, não no cálculo numérico por disciplina."]
al["cargos_painel"] = ["oficial_investigador"]
al["ultima_verificacao"] = HOJE

pe = E["PCPE26"]
pe["prova_agente_escrivao"] = {
    "objetiva_questoes": 60, "alternativas": 5, "pontos": 60,
    "blocos": {"P1 Noções de Direito": 20, "P2 Conhecimentos Específicos": 40},
    "p1": ["Legislação Estadual (CE-PE arts. 101 a 105-B, Lei 6.425/1972, Lei 6.123/1968, LC 137/2008, LC 317/2015)", "Noções de Direito Constitucional", "Noções de Direito Administrativo", "Noções de Direito Penal (inclui leis penais especiais)", "Noções de Direito Processual Penal"],
    "p2": ["Língua Portuguesa", "Informática", "Raciocínio Lógico", "Contabilidade Geral", "Estatística"],
    "discursiva": "Redação, 1 questão, 30 linhas, 30 pontos; Atualidades só na discursiva",
    "nota_estrutura": "Edital não publica o número de questões por disciplina nos específicos. Item 7.1.1 e 22.2.3 do edital nº 1/2026 (retificado), lidos em 17/11/2026."}
if "oficial_investigador" not in pe["cargos_painel"]:
    pe["cargos_painel"].append("oficial_investigador")
pe["ultima_verificacao"] = HOJE

json.dump(d, open(p, "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)
print("editais.json atualizado")
