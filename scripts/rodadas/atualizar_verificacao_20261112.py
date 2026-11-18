#!/usr/bin/env python3
"""Rodada de verificação de 12/11/2026: PE, AP, BA, DF e PR (sites oficiais das bancas).
Aplica as mudanças em dados/editais.json. Rode depois gerar_painel_editais.py."""
import sys as _sys
if "--forcar" not in _sys.argv[1:]:
    _sys.exit("Script histórico da rodada de 12/11/2026: regrava dados/editais.json com o que foi lido naquele dia "
              "e pode desfazer atualizações posteriores. Não reexecute. Use --forcar só se tiver certeza.")
import json
import os

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # scripts/rodadas/ -> raiz
F = os.path.join(RAIZ, "dados", "editais.json")
DATA = "2026-11-12"
CDN_PE = "https://cdn.cebraspe.org.br/concursos/PC_PE_26/arquivos/"
AP_PORTAL = "https://concursos.cesgranrio.org.br/portal/avaliacoes/26"
AP_EDITAL = "https://concursos.cesgranrio.org.br/media/gpoweb-prd-hibrido3/eventos/26/conteudos/3c95b94c-6b1a-452a-8738-ec58574ff8f2.pdf"
DF = "https://cdn.cebraspe.org.br/concursos/pc_df_26_delegado/arquivos/"

e = json.load(open(F, encoding="utf-8"))
E = {c["id"]: c for c in e["editais"]}

# ---------------- PE
c = E["PCPE26"]
c["edital_oficial"] = {"confirmado": True, "url": CDN_PE + "19E649EFD47D414D072E0EBB585FDBE3E315F1A3D8F6C94626FB29E70ECB66FB.pdf",
                       "nota": "Edital nº 1 (02/10/2026), versão atualizada até o Edital nº 3 (09/11/2026, publicado em 11/11), aberto no site do Cebraspe em 12/11/2026."}
c["fonte_oficial"] = True
c["fontes"] = ["https://www.cebraspe.org.br/concursos/PC_PE_26", CDN_PE + "19E649EFD47D414D072E0EBB585FDBE3E315F1A3D8F6C94626FB29E70ECB66FB.pdf"]
c["vagas"] = {"delegado": 45, "delegado_ac": 29, "delegado_pcd": 3, "delegado_pretos_pardos": 11, "delegado_indigena": 1, "delegado_quilombola": 1,
              "agente": 1200, "escrivao": 70, "total": 1315}
c["prova"] = {"objetiva_questoes": 100, "alternativas": 5, "duracao_horas": 5, "nota_minima": 50,
              "por_disciplina": {"DC": 12, "DA": 12, "DP": 15, "DPP": 15, "LPE": 10, "LI": 5, "ML": 5, "CRIM": 5, "DCIV": 6, "DH": 5, "DFT": 5, "DAMB": 5},
              "discursiva": "2 questões discursivas e 1 peça prático-profissional (Penal, Processo Penal, Constitucional e Legislação Penal Extravagante)",
              "nota_estrutura": "Quadro do item 7.1.2 do edital. 'Legislação Penal e Processual Penal Extravagante' = LPE; 'Legislação Estadual' = LI; 'Direito Civil e Empresarial' = DCIV."}
c["datas"] = {"inscricao_inicio": "2026-10-15", "inscricao_fim": "2026-12-16", "pagamento_ate": "2026-12-18", "isencao_pedido": "2026-10-15/2026-11-12",
              "inscricoes_deferidas_provisorio": "2027-01-18", "prova_objetiva": "2027-03-14", "prova_discursiva": "2027-03-14",
              "prova_agente_escrivao": "2027-03-07", "gabarito_preliminar_previsto": "2027-03-16/2027-03-18"}
c["caderno"] = {"status": "nao_aplicada", "url": "", "nota": "Prova objetiva de Delegado em 14/03/2027 (manhã) e discursiva à tarde. Agente e Escrivão em 07/03/2027."}
c["status"] = "inscricoes_abertas"
c["observacao"] = "Verificado no edital oficial em 12/11/2026."
c["ressalvas"] = ["Edital nº 2 (21/10/2026) retificou conteúdos de Noções de Direito Penal; Edital nº 3 (11/11/2026) retificou outros itens. Conferir o texto atualizado.",
                  "Datas do cronograma do edital são 'previstas' e podem mudar.",
                  "Taxa de R$ 350,00 e salário de R$ 13.560,00 vêm do levantamento anterior; conferir no edital."]
c["ultima_verificacao"] = DATA

# ---------------- AP
for k, cargo in (("PCAP26_DEL", "delegado"), ("PCAP26_OI", "oficial")):
    c = E[k]
    c["edital_oficial"] = {"confirmado": True, "url": AP_PORTAL,
                           "nota": "Edital nº 001/2026 e retificações 002, 003 e 004 abertos no portal da Fundação Cesgranrio em 12/11/2026 (o endereço antigo /avaliacoes/29 redireciona para /avaliacoes/26)."}
    c["fonte_oficial"] = True
    c["fontes"] = [AP_PORTAL, AP_EDITAL]
    c["ultima_verificacao"] = DATA
    c["status"] = "inscricoes_encerradas"
    c["caderno"] = {"status": "nao_aplicada", "url": "", "nota": "Prova objetiva em 06/12/2026; gabarito preliminar e questões em 07/12/2026."}
    d = c.setdefault("datas", {})
    d.update({"inscricao_inicio": "2026-09-22", "inscricao_fim": "2026-10-23", "pagamento_ate": "2026-11-03", "prova_objetiva": "2026-12-06",
              "gabarito_preliminar_previsto": "2026-12-07", "recursos_gabarito": "2026-12-07/2026-12-09",
              "resultado_preliminar_objetiva": "2027-01-19", "resultado_definitivo_objetiva": "2027-01-29"})
    d.pop("prova_discursiva", None)
    d["prova_dissertativa" if cargo == "delegado" else "redacao"] = "2026-12-06"
c = E["PCAP26_DEL"]
c["vagas"] = {"total": 102, "ampla": 97, "pcd": 5, "cadastro_reserva": 102}
c["salario_inicial"] = 31439.06
c["prova"] = {"objetiva_questoes": 80, "alternativas": 5, "duracao": "5h30", "nota_minima_percentual": 60,
              "por_disciplina": {"DA": 10, "DC": 10, "DP": 17, "DPP": 17, "DCIV": 4, "DFT": 4, "DAMB": 4, "ML": 4, "CRIM": 4, "REG": 6},
              "nota_estrutura": "Quadro do item 7.1.2. DCIV = Direito Civil/Empresarial; REG = História do Amapá, Geografia do Amapá e Legislação Institucional (6 questões somadas). Não há Legislação Penal Especial nem Direitos Humanos como disciplinas separadas.",
              "discursiva": "Prova dissertativa (1 questão) de Penal, Processo Penal, Criminologia e Medicina Legal"}
c["ressalvas"] = ["A estrutura anterior (por levantamento de preparatórios) tinha Civil 5, Tributário 3 e História/Geografia/Legislação em 2+2+2; o edital oficial traz Civil/Empresarial 4, Tributário 4 e 6 de História, Geografia e Legislação Institucional.",
                  "Zero em qualquer disciplina elimina o candidato; mínimo de 60% do total.",
                  "Fim das inscrições confirmado: 23/10/2026 (a divergência com 19/10 estava no levantamento anterior)."]
c = E["PCAP26_OI"]
c["vagas"] = {"total": 294, "ampla": 279, "pcd": 15, "cadastro_reserva": 294}
c["salario_inicial"] = 7327.04
c["prova"] = {"objetiva_questoes": 80, "alternativas": 5, "duracao": "5h30", "nota_minima_percentual": 60, "objetiva_oficial": True,
              "por_disciplina": {"LP": 8, "RLM": 8, "EST": 8, "CONT": 8, "INF": 12, "DP": 8, "DPP": 8, "DC": 5, "DA": 5, "DH": 4, "REG": 6},
              "nota_estrutura": "Quadro do item 7.2.3. DP inclui Legislação Penal Especial; DPP inclui Legislação Processual Penal Especial; REG = História, Geografia do Amapá e Legislação Institucional.",
              "discursiva": "Redação (1)"}
c["ressalvas"] = ["Zero em qualquer disciplina elimina o candidato; mínimo de 60% do total.",
                  "Não é exigida formação jurídica (qualquer curso superior e CNH B)."]

# ---------------- BA
c = E["PCBA26"]
c["edital_oficial"] = {"confirmado": True, "url": "https://arquivos-site.institutoaocp.org.br/publicacoes/b4ede8b8-2d46-453f-bd62-8db933257439.pdf",
                       "nota": "Edital SAEB nº 02/2026 (29/07/2026, retificado em 16/09/2026) aberto no site do Instituto AOCP em 12/11/2026. Página: https://www.institutoaocp.org.br/concursos/706"}
c["fonte_oficial"] = True
c["fontes"] = ["https://www.institutoaocp.org.br/concursos/706", "https://arquivos-site.institutoaocp.org.br/publicacoes/b4ede8b8-2d46-453f-bd62-8db933257439.pdf"]
c["datas"].update({"inscricao_fim": "2026-09-08", "cartao_informacao": "2026-11-30", "prova_objetiva": "2026-12-06", "prova_discursiva": "2026-12-06",
                   "gabarito_preliminar_previsto": "2026-12-07", "resultado_preliminar_objetiva": "2027-01-13", "resultado_definitivo_objetiva": "2027-02-23"})
c["prova"] = {"delegado_objetiva_questoes": 100, "alternativas": 5, "nota_minima": 70,
              "discursiva": "2 estudos de caso (20 pontos cada) e 1 peça cautelar ou de inquérito (60 pontos), 100 pontos no total; mínimo 70"}
c["ressalvas"] = ["Edital oficial confirmado: 100 questões de múltipla escolha (cinco alternativas), conhecimentos gerais e específicos, mínimo 70 pontos. A tabela com o número de questões por disciplina não pôde ser lida no texto do PDF; o conteúdo programático está no Anexo I.",
                  "Prova discursiva corrigida só para os mais bem classificados (260 candidatos de ampla concorrência para Delegado).",
                  "Inscritos para Delegado: 10.049 deferidos para 100 vagas, segundo o Estratégia (fonte não oficial)."]
c["caderno"] = {"status": "nao_aplicada", "url": "", "nota": "Prova objetiva em 06/12/2026; caderno e gabarito preliminar previstos para 07/12/2026."}
c["ultima_verificacao"] = DATA

# ---------------- DF
c = E["PCDF26_DEL"]
c["caderno"] = {"status": "disponivel_confirmado", "url": DF + "710BA7293977732DDD213CAE2E329E52507C348D3E446135F8978861CDA880F1.pdf",
                "url_gabarito": DF + "793E15AB2B5B357F2DD614A0ACAEE093B9DFE97618931164855D005CDFF89841.pdf",
                "nota": "Caderno com gabarito preliminar e justificativas, e gabarito definitivo, no site do Cebraspe. Incluído na base: 120 itens certo/errado, 9 anulados."}
c["fonte_oficial"] = True
c["datas"].update({"resultado_final_objetiva": "2026-09-02", "resultado_final_discursiva": "2026-09-30", "resultado_provisorio_prova_oral": "2026-10-26"})
c["status"] = "prova_realizada"
c["observacao"] = "Em andamento: prova oral (resultado provisório em 26/10/2026). A página do Cebraspe mostra 50 vagas."
c["ressalvas"] = ["Prova de 120 itens certo/errado em 05/07/2026 (diferente do padrão de múltipla escolha de PE e MA).",
                  "A coluna de vagas do painel registra 150 (total do levantamento); a página do Cebraspe mostra 50. Conferir no edital."]
c["ultima_verificacao"] = DATA

# ---------------- PR
c = E["PCPR26_DEL"]
c["status"] = "prova_realizada"
c["caderno"] = {"status": "disponivel_confirmado", "url": "https://conhecimento.fgv.br/sites/default/files/concursos/cns101-delegado-de-policia-cns101-tipo-1.pdf",
                "url_gabarito": "https://conhecimento.fgv.br/sites/default/files/concursos/gabaritodefinitivo-1.pdf",
                "nota": "Prova de 11/10/2026. Gabarito oficial definitivo publicado em 11/11/2026 e já aplicado na base (tipo 1: 2 anuladas; 3 respostas alteradas)."}
c["datas"] = {"prova_objetiva": "2026-10-11", "gabarito_preliminar": "2026-10-13", "gabarito_definitivo": "2026-11-11", "resultado_preliminar_objetiva": "2026-11-11"}
c["observacao"] = "Gabarito definitivo aplicado na base em 12/11/2026. Resultado preliminar da prova objetiva publicado em 11/11/2026."
c["ressalvas"] = ["Gabarito definitivo aplicado para o tipo 1 da prova; o PDF do FGV ainda traz o cabeçalho 'Gabaritos preliminares'.",
                  "Edital cria cadastro de reserva (sem número de vagas na página)."]
c["ultima_verificacao"] = DATA
e["_meta"]["verificacao_rodada"] = DATA
json.dump(e, open(F, "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)
print("ok")
