# Raio-X da prova PC-MA 2026, Oficial Investigador (Cebraspe)

Prova de 06/12/2026, caderno Lisa, 100 questões de múltipla escolha (5 alternativas), gabarito **preliminar**. Incluída na base como `PCMA26_OI` (grupo `investigador_agente`, peso 1,0 em `CEB_OI`, cenário `CEBRASPE_MA26_OI_PROVA`). O cenário de edital `CEBRASPE_MA26_OI` continua existindo.

Artefato publicado: https://claude.ai/artifact/RpzdLxgL3BY5zfXFECM6kk (gerador `scripts/gerar_raio_x_pcma26.py`, modelo `scripts/raio_x_pcma26_modelo.html`, dados `dados/provas/analise_pcma26_oi.json`).

## Edital × prova
- As 15 disciplinas caíram na quantidade do edital: LP 10, INF 12, RLM 6, CONT 6, EST 4, ADM 4, REG 3 (história e geografia do MA), DP 10, DPP 8, DA 8, DC 8, LPE 8, DH 5, ML 5, CRIM 3. Faixas: LP 1-10, INF 11-22, RLM 23-28, CONT 29-34, EST 35-38, ADM 39-42, REG 43-45, DP 46-55, DPP 56-63, DA 64-71, DC 72-79, LPE 80-87, DH 88-92, ML 93-97, CRIM 98-100.
- Itens do conteúdo programático cobrados: 78 de 124 (63%). Não caíram, por exemplo: Poder Executivo, Legislativo e Judiciário (DC), Lei 8.112 e organização da União (DA), parte geral do DP (só culpabilidade), 10 dos 18 itens de LPE, Office (INF), Ortografia (LP).
- Peso uniforme por item é só referência: o edital não pesa os temas.
- Contra a média Cebraspe OI da base: ML 5 (média 1,4), ADM 4 (1,5), DH 5 (2,7), LP 10 (14,6).

## Perfil de cobrança (palavras-chave, mesmo critério de `cobranca_cebraspe.csv`)
- Direito (DP, DPP, DA, DC, LPE, DH): cita jurisprudência em 36% (agente/OI antes: 7%; Delegado antes: 21%).
- DP conceitual (nenhum caso concreto; antes 41-46%). DPP com 6 de 8 citando STF/STJ. LPE com 5 de 8 em situação hipotética.
- LP: redação oficial 3 de 10 (antes 16%).

## Engenharia reversa (72 questões com alternativas de texto)
- Correta é a alternativa mais longa em 36 (50%; acaso 20%), entre as 2 mais longas em 48 (67%), a mais curta em 5 (7%). Média 221 caracteres na correta e 190 nas erradas.
- Letras do gabarito: A 16, B 23, C 24, D 14, E 23; sem padrão.
- Absolutos não decidem: 25% das corretas têm marcador de rigidez contra 34% das erradas por opção.
- Pegadinhas (questões em que apareceram): troca de conceito/papel/órgão 53, absoluto 35, classificação trocada 19, número/prazo 15, tese de tribunal distorcida 14, regra sem exceção 12, inversão 8, premissa certa com conclusão errada 8, erro de cálculo 8, extrapolação 5, lei nova ou texto antigo 5, caso longo com ruído 5, interdisciplinar 3.
- Lei recente ou redação nova: Lei 14.230/2021 (improbidade, Q71), 14.532/2023 (injúria racial, Q83), 14.735/2023 (Q65), 15.358/2026 (Q86), pena atual do descumprimento de medida protetiva (Q81).

## Limites
- Gabarito preliminar; recursos podem mudar questões. Classificação de tema, fonte e pegadinha feita pelo modelo na leitura. Comparação com as provas antigas usa critério automático por palavras-chave (margem de alguns pontos). Enunciados não são guardados; as estatísticas de tamanho de alternativa foram calculadas uma vez sobre o caderno e ficam no JSON.
- Anotações por questão (item do edital, assunto, fonte, formato, pegadinhas e nota sobre os distratores) estão em `dados/provas/analise_pcma26_oi.json` (campo `C`).


## Visual (15/12/2026)
Página redesenhada com o módulo `scripts/raio_x_visual.py`: faixa de grupos, cartões de achado, barras divergentes, quadrados por item do edital, mapa das 100 questões, famílias de pegadinha e tabela em cartões no celular. Os dados e as conclusões não mudaram.
