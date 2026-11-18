#!/usr/bin/env python3
"""Aplica a verificação de 31/10/2026 em dados/editais.json.

Acrescenta a cada concurso:
  cargos_painel      lista com "delegado" e/ou "oficial_investigador" (ou "outros")
  edital_oficial     {confirmado, url, nota}
  caderno            {status, url, nota}
  ressalvas          lista de avisos para o usuário

status do caderno:
  nao_aplicada          prova ainda não aconteceu
  aplicada_nao_confirmado   prova feita, mas não confirmei a publicação do caderno
  disponivel_confirmado     caderno e gabarito localizados e já usados na base

Uso: py -3 -X utf8 -I scripts/atualizar_verificacao.py
"""
import sys as _sys
if "--forcar" not in _sys.argv[1:]:
    _sys.exit("Script histórico da rodada de 31/10/2026: regrava dados/editais.json com o que foi lido naquele dia "
              "e pode desfazer atualizações posteriores. Não reexecute. Use --forcar só se tiver certeza.")
import json
import os

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # scripts/rodadas/ -> raiz
ARQ = os.path.join(RAIZ, "dados", "editais.json")
HOJE = "2026-10-31"

SEM_ACESSO = "Página da banca não abriu nesta sessão; dado vem de fonte secundária."

PATCH = {
    "PCMA26_DEL": {
        "status": "prova_marcada",
        "cargos_painel": ["delegado"],
        "edital_oficial": {"confirmado": False, "url": "http://www.cebraspe.org.br/concursos/pc_ma_26_delegado", "nota": SEM_ACESSO},
        "caderno": {"status": "nao_aplicada", "url": "", "nota": "Prova objetiva em 01/11/2026. Incluir o caderno e o gabarito após a aplicação."},
        "ressalvas": [
            "Número de questões por disciplina não foi publicado nas fontes lidas, só por grupo (20, 32 e 48).",
            "O levantamento anterior estava desatualizado (dizia só 'Cebraspe já contratado').",
        ],
    },
    "PCMA26_OI": {
        "cargos_painel": ["oficial_investigador"],
        "edital_oficial": {"confirmado": False, "url": "http://www.cebraspe.org.br/concursos/pc_ma_26_investigador", "nota": SEM_ACESSO},
        "caderno": {"status": "nao_aplicada", "url": "", "nota": "Prova em 06/12/2026."},
        "ressalvas": ["Número por disciplina vem de preparatório (soma 100); conferir no edital."],
    },
    "PCTO26": {
        "cargos_painel": ["delegado", "oficial_investigador"],
        "edital_oficial": {"confirmado": False, "url": "", "nota": "Edital ainda não publicado."},
        "caderno": {"status": "nao_aplicada", "url": "", "nota": "Sem prova marcada."},
        "ressalvas": ["Banca não definida: os radares trabalham com cenários de banca, não com previsão única."],
    },
    "PCPE26": {
        "status": "inscricoes_abertas",
        "cargos_painel": ["delegado"],
        "vagas": {"total": 1315, "delegado": 45, "agente": 1200, "escrivao": 70},
        "salario_inicial": 13560.00,
        "taxa": 350.00,
        "datas": {"inscricao_inicio": "2026-10-15", "inscricao_fim": "2026-12-16", "prova_objetiva": "2027-03-14", "prova_discursiva": "2027-03-14"},
        "edital_oficial": {"confirmado": False, "url": "https://www.cebraspe.org.br/concursos/PC_PE_26", "nota": "Edital nº 01/2026 publicado segundo fonte secundária; " + SEM_ACESSO},
        "caderno": {"status": "nao_aplicada", "url": "", "nota": "Prova de Delegado em 14/03/2027."},
        "ressalvas": [
            "O levantamento anterior dizia 'banca em definição'. Está desatualizado: banca é o Cebraspe e o edital saiu.",
            "Número de questões por disciplina do Delegado não aparece nas fontes lidas (o levantamento anterior cita 100 questões e 12 disciplinas).",
            "Taxa de R$ 350,00 e salário de R$ 13.560,00 são do Delegado.",
        ],
    },
    "PCAP26_DEL": {
        "status": "inscricoes_encerradas",
        "cargos_painel": ["delegado"],
        "vagas": {"total": 102, "cadastro_reserva": 102, "ampla": 97, "pcd": 5},
        "taxa": 200.00,
        "datas": {"inscricao_inicio": "2026-09-22", "inscricao_fim": "2026-10-19", "pagamento_ate": "2026-11-03", "prova_objetiva": "2026-12-06", "prova_discursiva": "2026-12-06", "resultado_preliminar_objetiva": "2027-01-19"},
        "prova": {"objetiva_questoes": 80, "duracao": "5h30 (objetiva e discursiva)",
                  "por_disciplina": {"DP": 17, "DPP": 17, "DA": 10, "DC": 10, "DCIV": 5, "DAMB": 4, "ML": 4, "CRIM": 4, "DFT": 3, "REG_HIST": 2, "REG_GEO": 2, "LI": 2}},
        "edital_oficial": {"confirmado": False, "url": "https://concursos.cesgranrio.org.br/portal/avaliacoes/29", "nota": "Portal oficial citado pela fonte; " + SEM_ACESSO},
        "caderno": {"status": "nao_aplicada", "url": "", "nota": "Prova em 06/12/2026."},
        "ressalvas": [
            "Fim das inscrições: uma fonte diz 19/10 e o levantamento anterior dizia 23/10. Usei 19/10; conferir no edital.",
            "Estrutura por disciplina vem do Focus Concursos (soma 80); conferir no edital da Cesgranrio.",
        ],
    },
    "PCAP26_OI": {
        "status": "inscricoes_encerradas",
        "cargos_painel": ["oficial_investigador"],
        "vagas": {"total": 294, "cadastro_reserva": 294, "ampla": 279, "pcd": 15},
        "taxa": 150.00,
        "datas": {"inscricao_inicio": "2026-09-22", "inscricao_fim": "2026-10-19", "pagamento_ate": "2026-11-03", "prova_objetiva": "2026-12-06"},
        "edital_oficial": {"confirmado": False, "url": "https://concursos.cesgranrio.org.br/portal/avaliacoes/29", "nota": SEM_ACESSO},
        "caderno": {"status": "nao_aplicada", "url": "", "nota": "Prova em 06/12/2026."},
        "ressalvas": ["Estrutura da prova do Oficial Investigador não aparece nas fontes lidas."],
    },
    "PCBA26": {
        "status": "prova_marcada",
        "cargos_painel": ["delegado", "oficial_investigador"],
        "datas": {"inscricao_inicio": "2026-08-07", "inscricao_fim": "2026-09-08", "convocacao_provas": "2026-11-24", "prova_objetiva": "2026-12-06", "prova_discursiva": "2026-12-06", "gabarito_preliminar_previsto": "2026-12-07"},
        "inscritos_delegado": 10049,
        "edital_oficial": {"confirmado": False, "url": "", "nota": "Edital publicado em 30/07/2026 segundo fontes secundárias; link oficial do Instituto AOCP não localizado."},
        "caderno": {"status": "nao_aplicada", "url": "", "nota": "Prova em 06/12/2026 (Salvador); gabarito preliminar previsto para 07/12."},
        "ressalvas": [
            "Delegado: 100 questões (40 gerais e 60 específicas, mínimo 70 pontos); sem detalhamento por disciplina nas fontes lidas.",
            "Inscritos para Delegado: 10.049 deferidos para 100 vagas, segundo o Estratégia.",
        ],
    },
    "PCAL26_AGT": {
        "cargos_painel": ["outros"],
        "edital_oficial": {"confirmado": False, "url": "", "nota": "Não verificado nesta rodada."},
        "caderno": {"status": "nao_aplicada", "url": "", "nota": "Prova em 06/12/2026."},
        "ressalvas": ["Agente e Escrivão: fora do foco (Delegado e Oficial Investigador); mantido só para referência."],
    },
    "PCDF26_DEL": {
        "cargos_painel": ["delegado"],
        "datas": {"inscricao_inicio": "2026-05-07", "inscricao_fim": "2026-05-25", "prova_objetiva": "2026-07-05", "prova_discursiva": "2026-07-05",
                  "gabarito_preliminar_previsto": "2026-07-07", "recursos": "2026-07-08/2026-07-14", "prova_oral": "2026-10-08/2026-10-11"},
        "edital_oficial": {"confirmado": True, "url": "https://cdn.cebraspe.org.br/concursos/pc_df_26_delegado/arquivos/AD7E2F4CE08CDF71156479BBBCF986508ECB955DFD0F9E252B4DA78101D40793.pdf", "nota": "Edital nº 4 (09/04/2026), do site do Cebraspe, lido nesta sessão; os PDFs lidos trazem só edital e cronograma."},
        "caderno": {"status": "aplicada_nao_confirmado", "url": "http://www.cebraspe.org.br/concursos/pc_df_26_delegado", "nota": "Prova aplicada em 05/07/2026. Não confirmei a publicação do caderno; o Cebraspe costuma divulgar após a aplicação. Páginas lidas são anteriores à prova."},
        "ressalvas": [
            "Formato certo/errado: 120 itens, 14 disciplinas, sem distribuição por disciplina nas fontes lidas. Não é comparável direto com provas de múltipla escolha.",
            "Valor do salário e demais dados do concurso não verificados nesta rodada.",
        ],
    },
    "PCPR26_DEL": {
        "cargos_painel": ["delegado"],
        "edital_oficial": {"confirmado": True, "url": "https://conhecimento.fgv.br/sites/default/files/concursos/cns101-delegado-de-policia-cns101-tipo-1.pdf", "nota": "Endereço do caderno registrado no Radar PC-TO Delegado."},
        "caderno": {"status": "disponivel_confirmado", "url": "https://conhecimento.fgv.br/sites/default/files/concursos/cns101-delegado-de-policia-cns101-tipo-1.pdf", "nota": "Já classificado na base (100 questões). Gabarito preliminar no Radar; trocar pelo definitivo quando sair."},
        "ressalvas": ["Gabarito ainda preliminar na base."],
    },
    "PCAC26": {
        "cargos_painel": ["delegado", "oficial_investigador"],
        "edital_oficial": {"confirmado": False, "url": "", "nota": "Só banca definida (Idecan); edital não publicado."},
        "caderno": {"status": "nao_aplicada", "url": "", "nota": "Sem prova marcada."},
        "ressalvas": ["Última checagem em 22/10/2026."],
    },
    "PCRJ26": {
        "cargos_painel": ["delegado"],
        "edital_oficial": {"confirmado": False, "url": "", "nota": "Edital esperado."},
        "caderno": {"status": "nao_aplicada", "url": "", "nota": "Sem prova marcada."},
        "ressalvas": ["Última checagem em 22/10/2026; não reverificado nesta rodada."],
    },
    "PCMT26": {
        "cargos_painel": ["delegado", "oficial_investigador"],
        "edital_oficial": {"confirmado": False, "url": "", "nota": "Banca em contratação; edital não publicado."},
        "caderno": {"status": "nao_aplicada", "url": "", "nota": "Sem prova marcada."},
        "ressalvas": ["Última checagem em 22/10/2026; não reverificado nesta rodada."],
    },
    "PCES25_OI": {
        "cargos_painel": ["oficial_investigador"],
        "edital_oficial": {"confirmado": False, "url": "https://pc.es.gov.br/Noticia/policia-civil-do-espirito-santo-abre-1-052-vagas-para-oficial-investigador-de-policia", "nota": "Notícia do órgão (pc.es.gov.br); edital da Ibade não aberto nesta sessão."},
        "caderno": {"status": "aplicada_nao_confirmado", "url": "", "nota": "Data da prova e publicação do caderno não verificadas."},
        "ressalvas": ["Inscrições encerraram em 16/11/2025; andamento posterior não verificado nesta rodada."],
    },
}


def main():
    with open(ARQ, encoding="utf-8") as f:
        dados = json.load(f)
    ids = {e["id"] for e in dados["editais"]}
    faltando = set(PATCH) - ids
    assert not faltando, f"ids inexistentes: {faltando}"
    for e in dados["editais"]:
        p = PATCH.get(e["id"])
        if not p:
            continue
        for k, v in p.items():
            if isinstance(v, dict) and isinstance(e.get(k), dict) and k in ("vagas", "datas", "prova"):
                e[k].update(v)
            else:
                e[k] = v
        if e["id"] in ("PCPE26", "PCAP26_DEL", "PCAP26_OI", "PCBA26", "PCMA26_DEL", "PCMA26_OI", "PCDF26_DEL"):
            e["ultima_verificacao"] = HOJE
    dados["_meta"]["verificacao_rodada"] = HOJE
    dados["_meta"]["legenda_caderno"] = {
        "nao_aplicada": "prova ainda não aconteceu; incluir o caderno depois",
        "aplicada_nao_confirmado": "prova feita, mas a publicação do caderno e do gabarito não foi confirmada",
        "disponivel_confirmado": "caderno e gabarito localizados e já classificados na base",
    }
    dados["_meta"]["ressalvas_gerais"] = [
        "Nenhum edital foi aberto diretamente no site da banca nesta rodada, salvo o do PC-DF (Cebraspe). Os demais vêm de notícias de preparatórios e foram marcados como não confirmados.",
        "Datas e vagas de blogs podem mudar por retificação. Conferir sempre no edital da banca antes de decidir.",
        "Estrutura por disciplina de editais ainda sem prova aplicada é a prevista, não a que cairá.",
    ]
    with open(ARQ, "w", encoding="utf-8", newline="\n") as f:
        json.dump(dados, f, ensure_ascii=False, indent=1)
    n_ed = sum(1 for e in dados["editais"] if e["edital_oficial"]["confirmado"])
    cad = {}
    for e in dados["editais"]:
        cad[e["caderno"]["status"]] = cad.get(e["caderno"]["status"], 0) + 1
    print("concursos:", len(dados["editais"]), "| edital oficial confirmado:", n_ed, "| cadernos:", cad)


if __name__ == "__main__":
    main()
