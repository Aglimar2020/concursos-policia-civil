# Concursos Polícia Civil — Documentação Unificada (`CLAUDE.md` / `GEMINI.md`)

Projeto de preparação e inteligência de provas para concursos de **Polícia Civil**, com foco principal no **PC-TO (Tocantins)** — cargos de **Delegado** (`delegado`) e **Oficial Investigador de Polícia** (`oi`).  
Idioma de trabalho: **português do Brasil**.

---

## 1. Arquitetura Atual e Stack

- **Geração estática (Python 3):** scripts em `scripts/` leem os dados estruturados (`dados/`, `config/`, `entrada/`) e geram painéis HTML autossuficientes em `paineis/`, `paineis/publico/` e `paineis/web/`.
- **Frontend (HTML/CSS/JS puro):** modelos em `scripts/*_modelo.html`, estilização compartilhada em `scripts/visual.css` e `scripts/visual.js` (paleta unificada PC-TO nos modos claro e escuro), além de `scripts/approval-schema.js` e `scripts/raio_x_visual.py`.
- **Backend / Nuvem (Supabase):**
  - Autenticação (`Supabase Auth` com renovação automática via `refresh_token`), perfis (`public.perfis`), progresso (`progresso_alunos`), histórico (`historico_planos`) e textos de questões (`questoes_texto`).
  - Configuração de conexão em `config/cloud.json` e schema em `config/supabase_schema.sql` (+ `scripts/supabase_mestre_usuarios.sql`).
- **Hospedagem Web (Cloudflare Workers Static Assets):**
  - Configurada em `wrangler.jsonc` (`assets.directory = "./paineis/web"`).
  - Publicação via `scripts/deploy_web.py` para `https://radar-pcto.aglimar2.workers.dev`.
- **Suíte de Testes:** `scripts/testes.py` (valida base de questões, gabaritos, cenários, radares, Planejador, Approval OS e biblioteca).

---

## 2. Estrutura de Pastas

- `config/`: configurações do modelo (`cenarios_delegado.json`, `cenarios_oi.json`, `taxonomia.json`, `faixas.json`, `filtros.json`, `pesos_cargo.json`, `recencia.json`, `planejador.json`, `biblioteca.json`, `tema.json`, `cloud.json`, `supabase_schema.sql`).
- `dados/`:
  - `dados/brutos/`: extrações brutas (sem alteração manual).
  - `dados/provas/`: base principal (`questoes.csv`, `provas.json`, `biblioteca.json`, `estrutura.csv`, `paginas.csv`, `cobranca_cebraspe.csv`, `imagens_disponiveis.json`, `analise_pcma26_del.json`, `analise_pcma26_oi.json`).
  - `dados/editais.json` e `dados/cenarios_banca_oi.json`.
- `entrada/`: CSVs individuais por concurso/cargo para inclusão via `adicionar_caderno.py`.
- `scripts/`: geradores, pipelines de dados, deploy e suíte de testes:
  - **Painéis:** `gerar_radar.py`, `gerar_radar_multibanca.py`, `gerar_pcto_cebraspe.py`, `gerar_painel_editais.py`, `gerar_planejador.py`, `gerar_approval_os.py`, `gerar_painel_mestre.py`, `gerar_tutorial.py`, `publicar_artefatos.py`.
  - **Raio-X e Previsão:** `gerar_previsao_pcto.py`, `gerar_raio_x_cebraspe.py`, `gerar_raio_x_pcma26.py`, `gerar_raio_x_pcma26_del.py`, `raio_x_visual.py`.
  - **Base e Questões:** `adicionar_caderno.py`, `construir_cenarios.py`, `reclassificar_oi_cebraspe.py`, `recortar_questoes.py`, `extrair_textos_questoes.py`, `subir_questoes_supabase.py`, `subir_textos_supabase.py`, `mapear_paginas.py`.
  - **Deploy e QA:** `deploy_web.py`, `testes.py`, `backtest.py`, `verificar_links.py`.
- `paineis/`:
  - `paineis/web/`: pacote publicado no Cloudflare Workers (`index.html`, `planejador.html`, `approval_os.html`, `painel_mestre.html`, `tutorial.html`).
  - `paineis/publico/`: versão pública sem dados privados.
  - Raiz de `paineis/`: HTMLs completos locais (radares, editais, planejador, approval_os, painel_mestre, tutorial).
- `questoes_img/`: 3.447 PNGs recortados e `questoes_texto.json` (3.920 questões extraídas, ~251 MB — **não versionar no Git**).
- `provas/`, `editais/`, `materiais/`: PDFs e materiais protegidos/privados (**não versionar no Git**).
- `docs/`: metodologia, backtest, guias (`COMO_ATUALIZAR.md`, `DEPLOY_ONLINE.md`), lacunas e raios-X.
- `.agent/`: regras (`.agent/rules/`) e workflows (`.agent/workflows/`) sincronizados para o Antigravity.

---

## 3. Regras de Negócio e Decisões Consolidadas

### 3.1. Modelo Probabilístico e Fontes
- Peso da questão = `recência × tipo de cargo` (Delegado = 1,0; escrivão FGV = 0,7; escrivão Cebraspe = 1,0 em `CEBRASPE_MEDIA_OI` por decisão de 17/11/2026; papiloscopista = 0,6).
- Disciplinas em faixas A/B/C; assuntos com índice, prioridade (★) e Pareto em núcleos 1 a 4.
- Todo dado precisa de `fonte` (URL) e `data_consulta`; fontes não oficiais recebem `fonte_oficial = false`. Lacunas são registradas, nunca preenchidas por suposição.
- **Legislação local do PC-TO:** estatuto vigente é a **Lei nº 3.461/2019** (a Lei nº 1.818/2007 não entra; a Lei nº 1.654/2006 aparece apenas como referência histórica do edital Aroeira 2014).
- **Cenário padrão:** abertura no Planejador em **Cebraspe PC-TO 2026** (80 questões previstas para OI e 100 para Delegado).

### 3.2. Planejador, Approval OS e Caderno de Questões
- **Acesso e Nuvem:** acesso bloqueado até o login; cadastro exige **cargo** (`delegado` ou `oi`), **banca de referência** (`Cebraspe` ou `FGV`), **WhatsApp com DDD** e consentimento (`aceita_whats`). Botão explícito **💾 Salvar na nuvem**.
- **Terminologia:** termos de estudo em maiúsculas (`TEORIA`, `QUESTÕES`, `REVISÃO`, `SIMULADO`, `DISCURSIVA`).
- **Identidade e Visões:**
  - **Resumo:** KPIs coloridos, cards de divisão de horas e mini-cards semanais clicáveis.
  - **Calendário:** paleta de 28 disciplinas (`DISC_ESTILO`), etiqueta lateral `T`/`Q`/`R`, altura proporcional à duração, filtros por Semana e Tipo.
  - **Checklist:** filtros por disciplina/núcleo/busca, Expandir/Recolher todas, 7 botões de fase (`T`, `Q`, `+1`, `+7`, `+14`, `+21`, `+30`).
  - **Approval OS:** 6 abas + `Ver tudo`, filtros locais, protocolos agrupados por disciplina, agenda de revisões e plano semanal (sessões ≤ 90 min, distribuição 50/30/20).
  - **Caderno de Questões:** integrado ao Planejador via Supabase (`questoes_texto`), tesoura para eliminar alternativas (`✂`), cronômetro em duas fases (2/3 resolução + 1/3 revisão), gabarito/justificativas apenas ao final, filtro/refazer erros e atualização automática de acertos e ranking pessoal.
- **Tutorial (`tutorial.html`):** tema policial/concursos, 5 passos atualizados, guia de menus e botão de suporte WhatsApp (`5563992417541`).

### 3.3. Painel Mestre (`painel_mestre.html`)
- Ranking da turma visível **apenas** no Painel Mestre (o aluno vê apenas **Meu ranking de erros e acertos por assunto**).
- Ordenação (`Ranking`, `Progresso`, `Mais recente`), filtro `Acerto < 70%`, exibição de alunos sem plano sincronizado e busca por nome, e-mail ou telefone.
- Ações do professor: **Copiar orientação para WhatsApp**, **Enviar no WhatsApp** (`wa.me/55...`), **Enviar reset de senha**, **Resetar progresso**, **Excluir usuário** e exportação **CSV** com `Telefone` e `AceitaWhats`.

### 3.4. Fluxo de Atualização Padrão
```powershell
py -3 -X utf8 -I scripts/adicionar_caderno.py entrada/<arquivo>.csv
py -3 -X utf8 -I scripts/construir_cenarios.py
py -3 -X utf8 -I scripts/gerar_radar.py
py -3 -X utf8 -I scripts/publicar_artefatos.py --web
python scripts/testes.py
```
Para publicar online: `py -3 -X utf8 -I scripts/deploy_web.py`.

---

## 4. Pendências / Próximos Passos

1. **Restaurar campo `partes` em `dados/provas/provas.json` (divergência detectada na auditoria):**
   - `scripts/radar_pcto_modelo.html` já contém a correção em `bibDrive(p)`, mas na working tree atual `dados/provas/provas.json` está com `0` provas contendo o campo `partes` (as 20 provas multi-caderno do Cebraspe precisam desse campo para que questões de Conhecimentos Gerais/Básicos não abram o caderno de Específicos).
2. **Suíte de Testes (`scripts/testes.py` — atualmente `170 OK, 36 FALHA, 2 PENDENTE de 208`):**
   - **4 falhas do Planejador no próprio script de teste:** atualizar asserts para os cenários/seletores atuais (`CEBRASPE`/`CEBRASPE_OI`, gráfico de carga semanal e aba de protocolos).
   - **32 falhas de metadados, biblioteca e painéis legados:** padronização de `provas.json` (`formato`, `ano_prova`, `gabarito_situacao`, `status`), alinhamento `estrutura.csv`/`entrada/*.csv` × `questoes.csv`, taxonomia (subtemas novos/sem uso), link `PCMA26_DEL`, cópias no Drive, `radar_pcto_oi.html` e 4 painéis legados.
   - **2 pendências documentadas:** 53 provas sem fonte formal de `ano_edital` e 3 lacunas de caderno (`PCTO14_DEL`, `PCTO14_AGT`, `PCMA26_OI`).
3. **Ações manuais e Deploy:**
   - Confirmar se `scripts/supabase_mestre_usuarios.sql` já foi executado no SQL Editor do Supabase.
   - Executar `py -3 -X utf8 -I scripts/deploy_web.py` após regenerar os painéis atualizados (último build local de `paineis/web/` em `15/12/2026`).
   - Remover o arquivo temporário `if` da raiz do repositório (resíduo de comando shell).
4. **Evoluções futuras:**
   - Envio automático/em massa de notificações no WhatsApp (via WhatsApp Cloud API, n8n ou Edge Function agendada).
   - Atualizar raio-X geral da Cebraspe e artefatos publicados com `PCMA26_OI` e gabarito definitivo de `PCMA26_DEL`.
