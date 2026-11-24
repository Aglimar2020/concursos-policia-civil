# Roteiro de Validação — Radar 2.0 (Trilha A) · Oficial Investigador

**Data:** Novembro 2026
**Objetivo:** Validar se os 4 protótipos visuais resolvem a paralisia de decisão do candidato ao cargo de Oficial Investigador da PC-TO 2026.
**Amostra alvo:** 5-8 participantes, divididos em Grupo A (protótipos puros) e Grupo B (contexto real).

---

## 1. Particularidades do Cargo OI

Este roteiro difere da versão Delegado nos seguintes pontos críticos:

- **Total de questões:** 80 (não 100) — todas as métricas de "questões esperadas" são sobre base 80
- **Disciplinas gerais presentes:** LP (10,93), INF (9,2), RLM (3,99), CONT (3,85), EST (2,71), ADM (4,0) — no Delegado, LP e INF estão fora do cenário
- **Confiança menor:** sem provas Cebraspe da linha OI após 2022; anel de confiança deve refletir isso ("média", não "alta")
- **Redação:** TR prevê redação sobre conhecimentos específicos (20 pts); verificar se a Fila reserva tempo para prática de escrita
- **Cargo unificado:** Lei 4.653/2025 unificou escrivão e investigador em "Oficial Investigador de Polícia"; alguns participantes podem se identificar como "escrivão" ou "investigador" — usar o termo oficial mas aceitar ambas as identidades
- **Backtest limitado:** método supera cópia da última prova por apenas 0,3 ponto; comunicar essa limitação no painel de incertezas

### Ordem fixa das telas
1. **Bússola** → "Onde focar hoje?" (decisão imediata)
2. **Fila da Semana** → "O que fazer esta semana?" (ação executável)
3. **Linha do Tempo** → "Por que confiar nessa recomendação?" (evidência temporal)
4. **Mapa de Apostas** → "Qual o peso relativo de cada disciplina?" (magnitude visual)

---

## 2. Protocolo de Teste

### Recrutamento
- **Perfil**: candidatos ativos ao cargo de Oficial Investigador (PC-TO, PC de outros estados, PF agente/escrivão), estudando há ≥ 2 meses
- **Segmentação**: 50% iniciantes (< 6 meses), 50% experientes (> 1 ano)
- **Atenção**: incluir pelo menos 1 participante que se identifica como "escrivão" (cargo antigo) para testar compreensão da unificação

### Formato
- **Sessão individual**, 45-60 min, presencial ou videochamada com compartilhamento de tela
- **Think-aloud**: pedir que narrem pensamentos enquanto exploram
- **Tarefa livre primeiro** (2 min por tela sem instrução), depois perguntas guiadas
- **Gravação**: áudio + tela (com consentimento)

### Divisão dos grupos
- **Grupo A (protótipos puros, 3-4 pessoas)**: começa do zero, vê as 4 telas na ordem, sem contexto prévio
- **Grupo B (contexto real, 3-4 pessoas)**: começa no hub atual (`paineis/index.html`), escolhe OI, abre o radar denso por 2 minutos, e só então vê a Bússola

### Materiais necessários
- HTMLs: `radar2/static/buscola_oi.html`, `fila_semana_oi.html`, `linha_tempo_oi.html`, `mapa_apostas_oi.html`
- Hub: `radar2/validacao/hub_validacao_trilha_a_oi.html`
- Formulário: `radar2/docs/formulario_feedback_oi.md`
- Cronômetro e escala Likert impressa

---

## 3. Tela 1: Bússola (OI)

### Hipótese sendo validada
> Um cartão único com "seu risco nº 1" + anel de confiança média + linha do tempo dá ao candidato OI clareza imediata sobre onde focar, mesmo com base de provas limitada (sem Cebraspe OI pós-2022).

### Problema específico do OI
Candidatos à linha agente/investigador/escrivão têm menos referências recentes que Delegado. A incerteza é maior e a paralisia mais frequente. A Bússola precisa funcionar mesmo com confiança "média".

### Métricas de sucesso
- **Tempo até primeira ação**: ≤ 15s para verbalizar "hoje vou estudar X"
- **Compreensão da confiança limitada**: ≥ 80% entendem que "confiança média" significa base de provas insuficiente, não erro do sistema
- **Taxa de clique no CTA**: ≥ 60% clicam em "Ver meus próximos 7 dias"
- **Painel de incerteza**: ≥ 70% expandem e leem o aviso sobre backtest limitado

### Perguntas específicas para OI
1. *(Antes)* "Você se identifica como Oficial Investigador, escrivão ou investigador? Qual termo usa?"
2. *(Após 10s)* "Sem rolar: o que você deveria estudar hoje?"
3. "O anel mostra confiança 'média'. Isso te preocupa? Você confiaria menos na recomendação por causa disso?"
4. "Os avisos mencionam 'sem provas Cebraspe OI após 2022'. Essa informação era nova para você?"
5. "A recomendação inclui disciplinas gerais (Português, Informática)? Você esperava ver só jurídicas?"
6. "Se essa fosse sua única ferramenta esta semana, ela seria suficiente?"

### Sinais de falha específicos
- Usuário questiona por que LP/INF aparecem ("não é só direito?")
- Confiança "média" é interpretada como "não serve pra nada"
- Usuário procura menção a "escrivão" e não encontra
- Aviso de backtest limitado passa despercebido

---

## 4. Tela 2: Fila da Semana (OI)

### Hipótese sendo validada
> Blocos diários com teoria/questões/revisão + disciplinas gerais e jurídicas fazem o candidato OI sentir que tem um plano executável para 80 questões, incluindo preparação para redação.

### Problema específico do OI
Com 80 questões distribuídas entre gerais e jurídicas, o candidato não sabe quanto tempo dedicar a cada bloco. A Fila precisa equilibrar LP/INF/RLM com DP/DPP/LPE e reservar espaço para redação.

### Métricas de sucesso
- **Percepção de executabilidade**: ≥ 75% dizem "conseguiria seguir amanhã" (Likert ≥ 4)
- **Equilíbrio gerais/jurídicas**: ≥ 70% acham a proporção adequada
- **Redação contemplada**: ≥ 60% percebem que há tempo reservado para escrita (ou sentem falta se não houver)
- **Carga horária realista**: usuário estima ±1h o total semanal

### Perguntas específicas para OI
1. "A proporção entre disciplinas gerais e jurídicas parece certa para você?"
2. "Há tempo suficiente para praticar redação nesta semana? Onde?"
3. "Raciocínio Lógico e Contabilidade aparecem. Você estuda essas matérias? Elas fazem sentido para o cargo?"
4. "As horas por dia são compatíveis com sua rotina de trabalho/estudo?"
5. "Você sente falta de blocos específicos para legislação institucional (Estatuto da PC)?"
6. "Este plano substitui ou complementa seu método atual?"

### Sinais de falha específicos
- Usuário ignora blocos de disciplinas gerais ("não vou estudar Português")
- Ausência de redação é notada como falha grave
- CONT/EST são vistos como "matérias de outro concurso"
- Carga total parece irreal para quem trabalha em turno integral

---

## 5. Tela 3: Linha do Tempo (OI)

### Hipótese sendo validada
> Mostrar a evolução temporal da cobrança ajuda o candidato OI a distinguir assuntos recorrentes de pontuais, mesmo com base histórica limitada (provas até 2022).

### Problema específico do OI
Com poucas provas recentes, a timeline pode mostrar poucos pontos. O teste precisa validar se isso comunica "assunto pouco cobrado recentemente" vs "assunto irrelevante".

### Métricas de sucesso
- **Uso dos filtros**: ≥ 70% testam filtro de camada
- **Interpretação de poucos pontos**: ≥ 70% entendem que poucos pontos = poucas provas recentes, não necessariamente baixa importância
- **Valor percebido**: ≥ 65% dizem que a timeline ajuda a decidir prioridade
- **Descoberta de padrão**: ≥ 50% identificam tendência

### Perguntas específicas para OI
1. "Alguns assuntos têm poucos pontos na timeline. O que isso significa para você?"
2. "Disciplinas gerais (LP, INF) têm timelines diferentes das jurídicas? Isso faz sentido?"
3. "Você consegue identificar um assunto que está 'esfriando' e um 'aquecendo'?"
4. "A timeline te dá mais ou menos confiança nas recomendações, sabendo que a base é limitada?"
5. "Faltou alguma informação? Frequência absoluta? Banca específica?"
6. "Você usaria essa tela para planejar ou só para validar decisões?"

### Sinais de falha específicos
- Poucos pontos são interpretados como "bug" ou "dados incompletos"
- Timeline de disciplinas gerais é ignorada
- Usuário espera ver dados de 2023-2026 e fica frustrado
- Filtros não são descobertos espontaneamente

---

## 6. Tela 4: Mapa de Apostas (OI)

### Hipótese sendo validada
> Círculos proporcionais às horas estimadas dão intuição visual imediata do peso relativo entre disciplinas gerais e jurídicas num cenário de 80 questões.

### Problema específico do OI
Com disciplinas gerais representativas (~25% da prova), o mapa precisa mostrar claramente que LP+INF+RLM juntos competem com DP ou DPP em magnitude.

### Métricas de sucesso
- **Comparação instantânea**: ≥ 85% acertam qual disciplina demanda mais horas sem ler números
- **Legenda compreendida**: ≥ 90% associam cor → camada
- **Proporção gerais/jurídicas**: usuário percebe visualmente o equilíbrio
- **Ação derivada**: ≥ 60% verbalizam decisão de alocação baseada no mapa

### Perguntas específicas para OI
1. "Sem ler números: qual bloco de disciplinas exige mais tempo — gerais ou jurídicas?"
2. "O tamanho dos círculos de LP e INF surpreende você? Esperava maior/menor?"
3. "As cores significam o quê? Onde está o maior risco?"
4. "Se tivesse que cortar 20% do tempo, qual círculo reduziria?"
5. "Prefere essa visão ou uma tabela ordenada por horas?"
6. "O mapa reflete sua percepção do que é importante para o cargo?"

### Sinais de falha específicos
- Círculos de disciplinas gerais são ignorados ("não importam")
- Usuário tenta clicar esperando drill-down
- Cor "aposta" é confundida com "perigo"
- Proporção visual não corresponde à expectativa do usuário

---

## 7. Critério de Sucesso Global (OI)

O Radar 2.0 OI será considerado **validado para Trilha A** quando:
- ≥ 70% dos participantes articularem um plano concreto após ver as 4 telas
- Nenhuma falha crítica persistir em > 30% da amostra
- A Bússola for identificada como "ponto de entrada natural" por ≥ 80%
- ≥ 70% compreenderem e aceitarem a confiança "média" como limitação transparente
- Pelo menos 2 participantes disserem "eu usaria isso no lugar do meu método atual"

### Critérios específicos OI
- ≥ 60% acharem o equilíbrio gerais/jurídicas adequado
- ≥ 60% perceberem a redação como componente do plano (ou sentirem falta de forma construtiva)
- Nenhum participante interpretar "confiança média" como "ferramenta inútil"

---

## 8. Análise Pós-Teste

1. Consolidar padrões por tela
2. Classificar achados: crítico / importante / cosmético
3. Cruzar com métricas quantitativas
4. Priorizar correções por impacto × esforço
5. Documentar resultados neste arquivo

### Decisão de integração (pós-validação)
Mesmas prioridades da versão Delegado, com adição:
- **Alta prioridade adicional**: comunicar claramente a limitação de provas recentes em todos os componentes integrados
- **Média prioridade adicional**: garantir que disciplinas gerais tenham representação proporcional nas integrações

---

## Histórico de Execuções

| Data | Amostra | Grupo A | Grupo B | Resultado | Achados Principais |
|------|---------|---------|---------|-----------|-------------------|
| *pendente* | - | - | - | - | - |