#!/usr/bin/env python3
"""Leitura do edital PC-BA (SAEB 02/2026): Tabela 7.1 e Anexo I. Só estrutura, sem enunciados."""
import sys as _sys
if "--forcar" not in _sys.argv[1:]:
    _sys.exit("Script histórico da rodada de 12/11/2026: regrava dados/editais.json com o que foi lido naquele dia "
              "e pode desfazer atualizações posteriores. Não reexecute. Use --forcar só se tiver certeza.")
import json, os
raiz = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # scripts/rodadas/ -> raiz
p = os.path.join(raiz, "dados", "editais.json")
d = json.load(open(p, encoding="utf-8"))
lista = d["editais"] if isinstance(d, dict) and "editais" in d else d
e = next(x for x in lista if x["id"] == "PCBA26")
e["prova"]["tabela_7_1"] = {"gerais": 40, "especificos": 60, "pontos_por_questao": 1.0, "minimo": 70}
e["prova"]["disciplinas_delegado"] = {
    "gerais_40q": ["Língua Portuguesa", "Raciocínio Lógico", "Atualidades", "Informática",
                   "Promoção da Igualdade Racial e de Gênero", "Medicina Legal",
                   "Legislação Geral (Estatuto do Servidor BA, licitações BA, processo administrativo BA, Lei Orgânica da PC-BA, Estatuto da Advocacia)"],
    "especificos_60q": ["Direito Administrativo", "Direito Civil e Empresarial", "Direito Constitucional", "Direito Penal",
                        "Direito Processual Penal", "Direito Processual Civil", "Direito Tributário", "Direito Ambiental",
                        "Legislação Penal e Processual Penal Extravagante", "Criminologia"]}
e["prova"]["desempate"] = "1º específicos; 2º Igualdade Racial e de Gênero; 3º Língua Portuguesa; 4º discursiva"
e["ressalvas"][0] = ("Edital lido em 12/11/2026 (Tabela 7.1): 100 questões, 40 conhecimentos gerais + 60 específicos, 1 ponto cada, "
                     "mínimo 70. O edital NÃO divide as questões por disciplina; só lista as disciplinas no Anexo I. "
                     "Medicina Legal e Legislação Geral (leis estaduais da Bahia) são conhecimentos gerais, comuns a todos os cargos.")
json.dump(d, open(p, "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)
