# Roteiro de Validação — Radar 2.0 (Trilha A)

**Data:** Novembro 2026
**Objetivo:** Validar se os 4 protótipos visuais (Bússola, Fila da Semana, Linha do Tempo, Mapa de Apostas) resolvem a paralisia de decisão do concurseiro em fase pré-edital.
**Amostra alvo:** 5-8 participantes (saturação qualitativa), divididos em Grupo A (protótipos puros) e Grupo B (contexto real).

---

## 1. Visão Geral do Produto

O Radar 2.0 é um sistema de 4 telas que transforma dados estatísticos de provas anteriores em **orientação visual de estudo** para concursos policiais. A proposta de valor central: **reduzir a paralisia de decisão** do concurseiro diante de editais não publicados, substituindo tabelas densas por sinais visuais acionáveis.

### Ordem fixa das telas (fluxo narrativo intencional)
1. **Bússola** → "Onde focar hoje?" (decisão imediata)
2. **Fila da Semana** → "O que fazer esta semana?" (ação executável)
3. **Linha do Tempo** → "Por que confiar nessa recomendação?" (evidência temporal)
4. **Mapa de Apostas** → "Qual o peso relativo de cada disciplina?" (magnitude visual)

---

## 2. Protocolo de Teste

### Recrutamento
- **Perfil**: candidatos ativos a concursos policiais (PC, PF, PRF), estudando há ≥ 2 meses
- **Segmentação**: 50% iniciantes (< 6 meses), 50% experientes (> 1 ano)
- **Cargo**: testar Delegado e OI separadamente se possível; senão, focar no cargo do participante

### Formato
- **Sessão individual**, 45-60 min, presencial ou videochamada com compartilhamento de tela
- **Think-aloud**: pedir que narrem pensamentos enquanto exploram
- **Tarefa livre primeiro** (2 min por tela sem instrução), depois perguntas guiadas
- **Gravação**: áudio + tela (com consentimento); anotações em tempo real

### Divisão dos grupos
- **Grupo A (protótipos puros, 3-4 pessoas)**: começa do zero, vê as 4 telas na ordem Bússola → Fila → Timeline → Mapa, sem contexto prévio. Mede compreensão autônoma.
- **Grupo B (contexto real, 3-4 pessoas)**: começa no hub atual (`paineis/index.html`), escolhe cargo, abre o radar denso por 2 minutos, e só então vê a Bússola como "resumo alternativo". Mede valor agregado.

### Materiais necessários
- HTMLs abertos localmente (offline, sem dependências): `radar2/static/buscola_delegado.html`, `fila_semana_delegado.html`, `linha_tempo_delegado.html`, `mapa_apostas_delegado.html`
- Formulário de feedback pós-sessão (`radar2/docs/formulario_feedback.md`)
- Cronômetro para medir tempo até primeira ação na Bússola
- Escala Likert impressa para avaliações rápidas

---

## 3. Tela 1: Bússola

### Hipótese sendo validada
> Um cartão único com "seu risco nº 1" + anel de confiança + linha do tempo do concurso dá ao usuário, em < 10 segundos, clareza sobre **onde focar hoje** e **quanta certeza tem nessa recomendação**, sem precisar navegar por tabelas.

### Problema do usuário resolvido
Concurseiros abrem radares tradicionais e veem 30+ disciplinas ranqueadas. Sem saber por onde começar, estudam aleatoriamente ou seguem cursinhos genéricos. A Bússola elimina esse custo cognitivo inicial apontando **uma única ação prioritária**.

### Métricas de sucesso
- **Tempo até primeira ação**: usuário consegue verbalizar "hoje vou estudar X" em ≤ 15s após abrir a página
- **Compreensão da confiança**: ≥ 80% dos testados explicam corretamente o que o anel significa (alta/média/baixa) sem ler documentação
- **Taxa de clique no CTA**: ≥ 60% clicam em "Ver meus próximos 7 dias"
- **Painel de incerteza**: ≥ 70% expandem o `<details>` e leem pelo menos 2 avisos

### Perguntas para o teste
1. *(Antes de mostrar)* "Quando você abre um radar de estudos hoje, qual é a primeira coisa que procura?"
2. *(Após 10s olhando a Bússola)* "Sem rolar a página, me diga: o que você deveria estudar hoje e por quê?"
3. "O anel mostra XX%. Na sua cabeça, isso é muito ou pouco? O que você acha que ele mede?"
4. "Você clicaria em 'Ver meus próximos 7 dias'? Por que sim ou por que não?"
5. *(Após expandir incertezas)* "Algum desses avisos mudou sua confiança na recomendação? Qual?"
6. "Se essa fosse a única tela que você tivesse acesso esta semana, ela seria suficiente?"

### Sinais de falha a observar
- Usuário ignora o cartão de risco e rola direto para o rodapé
- Usuário pergunta "mas e as outras disciplinas?" antes de interagir com o CTA
- Ninguém expande o painel de incerteza espontaneamente
- Usuário confunde "confiança do cenário" com "probabilidade de aprovação"

---

## 4. Tela 2: Fila da Semana

### Hipótese sendo validada
> Traduzir a recomendação da Bússola em **blocos de estudo diários com tipo (teoria/questões/revisão), disciplina, assunto e horas** faz o usuário sentir que tem um plano executável, não apenas uma lista de prioridades.

### Problema do usuário resolvido
Mesmo sabendo "estude Direito Penal", o concurseiro trava em "quanto tempo? teoria ou questões? qual subtema?". A Fila elimina essa segunda camada de decisão, entregando blocos prontos com duração e tipo definidos.

### Métricas de sucesso
- **Percepção de executabilidade**: ≥ 75% dizem "eu conseguiria seguir isso amanhã" (escala Likert 1-5, nota ≥ 4)
- **Clareza dos tipos**: ≥ 90% distinguem visualmente teoria, questões e revisão pelas cores/tags
- **Carga horária percebida**: usuário estima corretamente (±1h) o total semanal sem somar manualmente
- **Dias de folga compreendidos**: ≥ 80% entendem que dias vazios são intencionais (não erro)

### Perguntas para o teste
1. "Olhando esta semana planejada, você conseguiria começar amanhã sem alterar nada?"
2. "A distribuição entre teoria, questões e revisão parece equilibrada para você? O que mudaria?"
3. "As horas por dia (Xh) são realistas para sua rotina? Quantas horas você realmente tem?"
4. "Você sente falta de alguma informação no bloco? Link para questões? Material sugerido?"
5. "Se pudesse editar algo, o que moveria de dia ou trocaria de tipo?"
6. "Este plano substitui seu método atual de organizar a semana ou complementa?"

### Sinais de falha a observar
- Usuário conta blocos manualmente para verificar carga
- Bloco de revisão é ignorado ou considerado "menos importante"
- Usuário procura botão de editar/personalizar e fica frustrado ao não encontrar
- Disciplina repetida no mesmo dia causa confusão ("é erro?")

---

## 5. Tela 3: Linha do Tempo

### Hipótese sendo validada
> Mostrar a **evolução temporal da cobrança de cada assunto** (em quais anos apareceu, tendência de alta/baixa/estável) ajuda o usuário a distinguir assuntos recorrentes de pontuais e a confiar mais nas recomendações do modelo.

### Problema do usuário resolvido
Rankings estáticos não mostram se um assunto está "em alta" ou se foi cobrado só uma vez há 5 anos. O concurseiro estuda temas obsoletos com a mesma intensidade que temas quentes. A Timeline adiciona a dimensão temporal que tabelas não têm.

### Métricas de sucesso
- **Uso dos filtros**: ≥ 70% testam pelo menos um filtro de camada (Garantia/Aposta/Loteria)
- **Interpretação correta**: ≥ 80% explicam que pontos = anos de cobrança e que posição horizontal = cronologia
- **Valor percebido**: ≥ 65% dizem "essa informação me ajudou a decidir prioridade" (Likert ≥ 4)
- **Descoberta de padrão**: ≥ 50% identificam espontaneamente um assunto com tendência de alta ou queda

### Perguntas para o teste
1. "O que cada ponto nesta linha representa? E a posição dele?"
2. *(Após usar filtro)* "A filtragem por camada mudou sua percepção de algum assunto?"
3. "Você consegue identificar um assunto que está 'esfriando' e um que está 'aquecendo'?"
4. "Essa visualização te dá mais ou menos confiança no ranking tradicional? Por quê?"
5. "Faltou alguma informação na timeline? Frequência absoluta? Banca específica?"
6. "Você usaria essa tela para planejar ou só para validar decisões já tomadas?"

### Sinais de falha a observar
- Usuário não clica nos filtros (não descobre que existem)
- Timeline é interpretada como gráfico de desempenho pessoal
- Assuntos com poucos pontos são desvalorizados excessivamente ("só apareceu 2x, ignoro")
- Mensagem "nenhum assunto nesta camada" causa confusão (usuário acha que quebrou)

---

## 6. Tela 4: Mapa de Apostas

### Hipótese sendo validada
> Representar disciplinas como **círculos proporcionais às horas estimadas de estudo**, coloridos por camada (garantia/aposta/loteria), cria uma representação mental espacial do esforço necessário que tabelas numéricas não conseguem transmitir.

### Problema do usuário resolvido
Números abstratos ("Direito Penal: 13,4 questões esperadas") não comunicam peso relativo. O concurseiro não sabe se DP é "muito maior" que DC ou "quase igual". Círculos proporcionais dão intuição visual imediata de magnitude e composição do esforço.

### Métricas de sucesso
- **Comparação instantânea**: ≥ 85% acertam qual disciplina demanda mais horas sem ler números
- **Legenda compreendida**: ≥ 90% associam corretamente cor → camada de risco
- **Proporcionalidade percebida**: usuário estima razão entre dois círculos dentro de ±30% da razão real
- **Ação derivada**: ≥ 60% verbalizam uma decisão de alocação de tempo baseada no mapa

### Perguntas para o teste
1. "Sem ler os números, qual disciplina exige mais tempo de estudo? Como você sabe?"
2. "As cores significam o quê? Se eu te perguntasse 'onde está o maior risco', onde você apontaria?"
3. "O tamanho do círculo representa o quê? É proporcional a quê?"
4. "Você consegue estimar quantas horas totais este mapa representa?"
5. "Se tivesse que cortar 20% do tempo de estudo, qual círculo você reduziria? Por quê?"
6. "Prefere essa visão ou uma tabela ordenada por horas? Em que contexto usaria cada uma?"

### Sinais de falha a observar
- Usuário lê apenas os números e ignora o tamanho dos círculos
- Cor "aposta" (laranja) é confundida com "atenção/alerta" em vez de "camada intermediária"
- Círculos pequenos são ignorados completamente (efeito de invisibilidade da cauda longa)
- Usuário tenta clicar nos círculos esperando drill-down

---

## 7. Critério de Sucesso Global

O Radar 2.0 será considerado **validado para Trilha A** quando:
- ≥ 70% dos participantes conseguirem articular um plano de estudo concreto após ver as 4 telas
- Nenhuma falha crítica (bloqueio de compreensão) persistir em > 30% da amostra
- A Bússola for identificada como "ponto de entrada natural" por ≥ 80% dos testados
- Pelo menos 2 participantes disserem "eu usaria isso no lugar do meu método atual"

Se esses critérios não forem atingidos, iterar nos protótipos e retestar antes de prosseguir para integração com os painéis principais (`paineis/`).

---

## 8. Análise Pós-Teste

1. Consolidar padrões por tela (o que funcionou × o que falhou)
2. Classificar achados: **crítico** (bloqueia uso), **importante** (degrada experiência), **cosmético**
3. Cruzar com métricas quantitativas coletadas
4. Priorizar correções por impacto × esforço
5. Documentar resultados neste arquivo com data e amostra

### Decisão de integração (pós-validação)
Se validado, priorizar integrações por impacto × esforço:
1. **Alta prioridade**: Bússola como hub (`paineis/index.html`) e Painel de Incerteza como componente reutilizável
2. **Média prioridade**: Componente "Risco nº 1" no cabeçalho dos radares, vocabulário de camadas (garantia/aposta/loteria)
3. **Baixa prioridade**: Timeline na ficha da disciplina, Mapa de Apostas como vista do plano de horas — dependem de validação positiva

---

## Histórico de Execuções

| Data | Amostra | Grupo A | Grupo B | Resultado | Achados Principais |
|------|---------|---------|---------|-----------|-------------------|
| *pendente* | - | - | - | - | - |