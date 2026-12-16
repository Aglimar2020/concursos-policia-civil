---
trigger: always_on
---

# Regras de Dados, Fontes e Negócio (Concursos Polícia Civil)

- **Idioma de trabalho:** Português do Brasil.
- **Foco principal:** Preparação para concursos da Polícia Civil com foco no **PC-TO (Tocantins)** — cargos de **Delegado** (`delegado`) e **Oficial Investigador de Polícia** (`oi`).
- **Sigilo da base privada:** Nunca incluir `dados/`, `scripts/`, `provas/` ou `materiais/` nos builds públicos/web (`paineis/publico/` e `paineis/web/`).
- **Rastreabilidade de fontes:**
  - Todo dado novo precisa de `fonte` (URL) e `data_consulta`.
  - Fontes de blog ou preparatório devem ser marcadas como `fonte_oficial = false` com pedido de conferência no edital.
  - Lacunas devem ser registradas explicitamente, nunca preenchidas por suposição.
- **Legislação local do PC-TO:**
  - Estatuto vigente da Polícia Civil do Tocantins: **Lei nº 3.461/2019**.
  - A **Lei nº 1.818/2007** (servidores civis gerais) **NÃO entra** nas previsões/radares.
  - A **Lei nº 1.654/2006** é citada apenas como referência histórica do edital de 2014 (Fundação Aroeira).
- **Cenário padrão e nomenclatura:**
  - Abertura padrão do Planejador: **Cebraspe PC-TO 2026** (80 questões previstas para Oficial Investigador e 100 para Delegado).
  - Termos de estudo sempre em maiúsculas: `TEORIA`, `QUESTÕES`, `REVISÃO`, `SIMULADO`, `DISCURSIVA`.
- **Regras de acesso e nuvem (Planejador e Approval OS):**
  - Acesso bloqueado até o aluno estar autenticado via Supabase Auth.
  - Cadastro exige **cargo pretendido** (`delegado` ou `oi`), **banca de referência** (`Cebraspe` ou `FGV`), **WhatsApp com DDD** e consentimento (`aceita_whats`).
  - Ranking da turma é visível **apenas** no Painel Mestre (`painel_mestre.html`); o aluno vê apenas o próprio ranking de erros e acertos por assunto.
