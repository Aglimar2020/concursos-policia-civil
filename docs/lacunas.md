# Lacunas registradas

O que **não** se sabe ou não foi feito. Lacuna é registrada, nunca preenchida por suposição. Estado em 18/11/2026.

## Sobre o concurso PC-TO 2026

| Lacuna | Efeito | Como fechar |
|---|---|---|
| Edital não publicado (sem prazo oficial) | disciplinas, nº de questões, pesos, conteúdo, datas e regras são projeção | ler o edital, preencher `dados/concurso_pcto.json` com `fonte_oficial = true`, ativar o modo `edital_oficial` (CLAUDE.md, seção 13) |
| Termo de Referência original não conferido (só resumos de imprensa e imagens) | vagas, fases e discursivas estão marcadas "TR (preliminar)" | obter o arquivo ou a URL do TR |
| URL do extrato do contrato no Diário Oficial | valor e data do contrato vêm de imprensa (`fonte_oficial = false`) | registrar a URL |
| Lei estadual que exigiria História e Geografia do TO | Conhecimentos Regionais ficam fora do número, com ressalva | ler a lei e o edital |
| Qual lei vale em Legislação Institucional (Lei 3.461/2019 × Leis 14.735/2023 e 2.314/2010) | referência de conteúdo é a Lei 3.461/2019 (decisão de 17/11/2026) | conferir no edital |
| Data da prova | o planejador usa hoje + 180 dias, marcado como hipótese | trocar na página quando houver data |
| Formato Certo/Errado × múltipla escolha | o TR indica 5 alternativas (múltipla escolha) | confirmar no edital |
| Peso de cargo do escrivão FGV (0,7) × cargo unificado "Oficial Investigador" | afeta só a média FGV da linha OI | revisar com o edital |

## Sobre a base de provas

| Lacuna | Efeito | Como fechar |
|---|---|---|
| `ano_edital` sem fonte em 15 provas FGV | só informativo (o cálculo usa o ano de aplicação) | registrar a fonte de cada uma |
| Provas Aroeira 2014 (Delegado e Agente) sem caderno na base | 140 questões sem "p. N" | colocar o caderno à mão se houver fonte |
| Gabarito definitivo do PC-MA Delegado 2026 pendente | a base usa o preliminar | reprocessar quando sair |
| PC-AL 2021 (agente e escrivão): caderno do Cebraspe com fonte ilegível na capa; classificação feita com cópia do QConcursos, conferida só por amostra | itens podem estar fora do lugar | conferir item a item |
| Cadernos PC-PE 2023/24 (só gabaritos) e PC-GO 2016 Delegado (nada publicado) | provas fora da base | incluir se aparecerem |
| PC-SE 2021: a data de aplicação (19/09/2021) vem de imprensa, não do caderno; ano do edital do PC-DF 2020 pelo nome da página (não verificado no edital) | o peso de recência usa o ano da prova (2021); o ano do edital é só informativo | conferir na página do Cebraspe ou no edital |
| PC-DF 2020, itens 1 a 50, em PDF sem camada de texto (classificados pelas imagens; páginas gravadas à mão) | "p. N" desses itens depende da leitura manual | substituir se o Cebraspe publicar caderno com texto |
| Disciplina ING (Língua Inglesa) criada para o PC-DF 2019 e 2020; sem presença em 2025–26 | fica fora do número do PC-TO, com ressalva | se o edital do PC-TO trouxer inglês, passa a entrar |
| Backtest da linha OI: 70/30 (adotada em 18/11/2026) erra 29,44; copiar a última prova erra 29,72 | o método supera a regra ingênua por pouco (0,3 ponto) | refazer com as provas Cebraspe de 2026 e o edital |
| Provas "aguardando" (PC-MA 2026 OI, PC-AL 2026, PC-PE 2026) | a linha OI não tem prova Cebraspe depois de 2022 | incluir o caderno quando forem aplicadas |
| Linha OI no Cebraspe (11 provas anteriores à E15): as 880 questões foram conferidas item a item contra os cadernos oficiais em 18/11/2026 (33 correções). Não se conferiu, nessa passada, a resposta certa de cada questão, só a matéria | resíduo de erro de julgamento em itens que misturam matérias (ex.: GO 2016 q62) | revisão por amostra quando o edital sair |
| Cadernos de tipos diferentes (FGV) | mapeia-se só o tipo 1 / único; as páginas de outros tipos diferem | avisar na tabela (já avisado na biblioteca) |

## Sobre o modelo

| Lacuna | Efeito | Como fechar |
|---|---|---|
| Backtest com 8 provas-alvo (Delegado) e 10 (OI); no Delegado as misturas diferem < 0,1 ponto | 70/30 não é conclusivo | refazer com mais provas e com o edital |
| Recência escolhida por método, não ajustada estatisticamente; sem recência o erro do Delegado é igual ou menor | a recência não melhora o teste de forma mensurável | decisão do usuário sobre manter a recência |
| Tabelas de recência FGV e Cebraspe separadas | comparabilidade entre bancas | decisão do usuário (CLAUDE.md, 14.2) |
| Selo de confiança da hipótese limitado a "média" | sem edital oficial | cai o teto quando o edital sair |
| Disciplinas fora do número com ressalva (Delegado: REG, LP, INF, DEL; OI: ARQ, DEL, DFT) | podem aparecer no edital | revisar com o edital |

## Sobre as páginas

| Lacuna | Como fechar |
|---|---|
| Páginas testadas em Chrome sem janela até 500 px; **celular real não testado** | abrir no celular e avisar problemas |
| "p. N": links `#page=N` são ignorados por navegadores de celular | usar o texto "p. N" (já exibido) |
| Artefatos antigos no Claude ("Previsão PC-TO", "Radar PC-TO Delegado", "Radar FGV Polícia Civil") estão desatualizados; os radares novos e o planejador estão publicados em https://claude.ai/artifact/HUzFiVU2iz5tCA1ppFVmbR | republicar só se o usuário pedir |
| No artefato publicado, o link com filtros (`#chave=valor`) entre páginas pode não carregar o filtro; downloads e impressão são bloqueados (o planejador mostra o texto para copiar) | abrir os arquivos locais de `paineis/` quando precisar de download ou impressão |
| Fontes na pilha de reserva (sem WOFF2 embutido), por decisão do usuário | embutir se quiser a tipografia original |
