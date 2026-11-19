# Histórico da migração (18/11/2026)

Resumo das etapas que levaram a pasta do projeto "radares multibanca" ao projeto atual (CLAUDE.md "Radares PC-TO 2026"). Cada etapa foi validada e virou um commit local (sem remoto). Decisões e números detalhados estão na seção 16 do `CLAUDE.md`; este arquivo é o mapa.

| Etapa | Commit | O que mudou |
|---|---|---|
| Análise | – | relatório somente leitura da pasta × especificação nova, em etapas E0–E14 |
| E0 | `76cc685` | repositório git local e estado inicial |
| E1 | `77425e8` | caminhos compatíveis com Windows; comandos `py -3 -X utf8 -I` |
| E2 | `79ff88a` | travas contra perda de dados (`normalizar.py`, `adicionar_caderno.py`, scripts de rodada) |
| E3 | `d7951f4` | `scripts/testes.py` de base (seção 11) |
| E4 | `552da36` | parâmetros do modelo em `config/`; recência do Cebraspe por interpolação linear |
| E5 | `0529e6a` | base no esquema da seção 9.1 (`ano_prova`, `ano_edital`, `formato`, `status`); ficha do PC-TO |
| E6 | `c9bd0c5` | taxonomia única de subtemas; ARQ mantida; regras de classificação |
| E7 | `db20911` | regras do PC-TO: presença recente, mistura Cebraspe × FGV, Aroeira fora do cálculo |
| E8 | `34d9382` | 6 provas Cebraspe de Delegado classificadas item a item (580 itens, 22 mudanças de disciplina) |
| E9 | `faea9d4` | radares novos do Delegado e do Oficial Investigador com motor comum |
| E10 | `e8a1e2a` | biblioteca: 106 PDFs oficiais, "p. N" em 3.126 questões, links verificados, cópia no Drive |
| E11 | `3ca6be6` | filtros vinculados entre abas, barra global, página inicial (`paineis/index.html`) |
| – | `c0d2341` | PC-PB 2021 agente, questões 19 e 20 anuladas |
| E12 | `8b2e36c` | planejador de estudos (`paineis/planejador.html`) |
| E13 | `c313c47` | teste de acerto do método (`docs/backtest.md`) |
| – | `2e62033` | mistura 70/30 (Delegado) e 90/10 (Oficial Investigador), pelo backtest |
| E14 | `6e08ea4` | documentação: metodologia, lacunas, histórico, guia de atualização |
| – | `fe4335e` | reclassificação das 11 provas Cebraspe da linha OI com o vocabulário da FGV (880 questões; assuntos em comum com a FGV de 33 para 100) |
| – | `12963e1` | releitura completa e conferência item a item das 880 questões da linha OI: 33 correções, 3 mudanças de disciplina; assuntos em comum 98, assuntos de ouro 12 |
| E15 | `69b2f87` | inclusão das 8 provas Cebraspe que estavam fora da base (870 itens): Delegado 12 provas, linha OI 16; disciplina ING; backtest refeito |
| – | `b446c43` | radares e planejador publicados como artefato (build público em `paineis/publico/`) |
| – | (este commit) | mistura do Oficial Investigador de 90/10 para 70/30 (backtest da E15); artefato republicado |

## Decisões do usuário em ordem

- 17/11: Lei 3.461/2019 = estatuto da PC-TO; Lei 1.818/2007 fora; escrivães Cebraspe com peso de cargo 1,0; regime disciplinar e regime jurídico dos servidores em LI.
- 18/11 (desenho): Cebraspe como banca principal; mistura inicial 75/25 e 85/15; Aroeira 2014 fora do cálculo; Português e Informática fora do Delegado; Conhecimentos Regionais e Legislação Institucional "se o edital cobrar".
- 18/11 (E6 a E9): REG de outro estado fora do ranking; ARQ mantida; HTML dos radares publicados lidos e salvos em `paineis/modelo/`; fontes na pilha de reserva; cores das bancas (FGV roxo, Cebraspe magenta).
- 18/11 (E10 a E13): baixar todos os cadernos oficiais; espelhar em `G:\Meu Drive\concursos-policia-civil\provas`; inclusão das 8 provas fora da base ficou para depois (feita na E15); PC-PB 2021 agente, q19 e q20 anuladas; mistura 70/30 e 90/10.
- 18/11 (após a E14): reclassificar a linha OI do Cebraspe com o vocabulário da FGV (4 mudanças de disciplina: prisão temporária DPP → LPE); em seguida, releitura completa dos cadernos item a item (33 correções, 3 mudanças de disciplina).

## Números de partida e de chegada

| | Início | Agora |
|---|---|---|
| Provas na base | 40 | 48 |
| Questões | 3.266 | 4.136 |
| Provas Cebraspe de Delegado classificadas item a item | 3 de 9 | 9 de 9 |
| Questões com "p. N" | 0 | 3.996 |
| Testes automáticos | 0 | 168 (166 OK, 2 pendentes por lacuna de dado) |
| Páginas | 2 radares antigos, previsão, painel de editais | + radares PC-TO, planejador, página inicial |
| – | (este commit) | vistas de outros estados escondidas em "Outras referências"; Aroeira 2014 fora das vistas (só ressalva de Conhecimentos Regionais) |
| – | (este commit) | PDF do planejador em formato de planilha (A4 paisagem: resumo, horas por disciplina, calendário semanal, cronograma detalhado, checklist por assunto) |
| – | (este commit) | cronograma visual interativo no planejador (aba Visual) e exportação em HTML (scripts/visual.js e visual.css) |
