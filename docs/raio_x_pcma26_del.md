# Raio-X da prova PC-MA 2026, Delegado de Polícia Civil (Cebraspe)

Prova objetiva de 01/11/2026, 100 questões de múltipla escolha (5 alternativas), gabarito **definitivo** (lido em 15/12/2026; PDF `BEC521E9...91A1.pdf`): 11 questões anuladas (1, 7, 19, 22, 23, 31, 46, 51, 52, 58, 76) e Q16 alterada de C para A (os três itens ficaram errados). Na base, anulada = `X` / "Anulada". Já estava na base como `PCMA26_DEL` (grupo `delegado`, cenário `CEBRASPE_MA26`). Este raio-x usa os mesmos critérios e os mesmos 13 códigos de pegadinha do raio-x do Oficial Investigador (`docs/raio_x_pcma26_oi.md`).

Artefato publicado: https://claude.ai/artifact/EDSku1wnRWpvbNhgf9cKfs (gerador `scripts/gerar_raio_x_pcma26_del.py`, modelo `scripts/raio_x_pcma26_del_modelo.html`, dados `dados/provas/analise_pcma26_del.json`).

## Edital × prova
- Edital nº 1 (13/07/2026), item 7.1 e 23.2: só o total por grupo (I 20, II 32, III 48). A prova dividiu em partes iguais: Grupo I = DDIG, DCIV, DPC, DAGR, DAMB com 4 cada; Grupo II = DA, DC, ML, DH com 8 cada; Grupo III = DP, DPP, LPE, CRIM com 12 cada. Sem Português, Informática ou Raciocínio Lógico.
- Itens do conteúdo programático cobrados: 75 de 171 (44%, itens agrupados em DP, DPP e CRIM). Não caíram, por exemplo: 40 das 51 leis de LPE, 14 de 19 itens de DC (controle de constitucionalidade, Executivo, Legislativo, Judiciário), 12 de 20 de DA (licitações, contratos, controle, serviços públicos).
- Contra a média simples das outras 13 provas de Delegado da base: CRIM 12 (média 4,6), DH 8 (1,3), DDIG 4 (0,1), DAGR 4 (0,1); DA 8 (11,0), DC 8 (9,7), DCIV 4 (6,0).

## Perfil de cobrança (palavras-chave, mesmo critério de `cobranca_cebraspe.csv`)
- Disciplinas jurídicas: cita tribunal ou súmula em 24% (Delegado antes: 19%; OI MA 2026: 36%). Situação hipotética em 36 questões (ML 7 de 8, DP 7, LPE 7).
- Leitura da fonte exigida: lei 53, doutrina 29, jurisprudência 18. Formato: assinale a correta 67, completar 25, julgar itens 8.
- ML em caso concreto (28% antes), CRIM 12 de doutrina (8 de completar), LPE 9 de 12 de completar, DPP com 6 de 12 de tese de tribunal.

## Engenharia reversa (77 questões válidas com alternativas de texto; as anuladas ficam fora)
- Correta é a mais longa em 37 (48%; acaso 20%), entre as 2 mais longas em 49 (64%), a mais curta em 12 (16%). Média 195 caracteres na correta e 175 nas erradas. Grupo I: 222 × 186; Grupo II: 188 × 153; Grupo III: 190 × 183 (sem vantagem). Com o gabarito preliminar eram 87 questões, 45% e 61%.
- Letras do gabarito (89 válidas): A 20, B 17, C 21, D 12, E 19; 13 repetições consecutivas em 80 pares válidos (16%).
- Absolutos pesam contra: 0,21 marcador por alternativa na correta contra 0,43 nas erradas; 19% das corretas têm algum marcador.
- Pegadinhas (questões): troca de conceito/papel/órgão 60, absoluto 45, regra sem exceção 20, número/prazo 18, tese de tribunal distorcida 16, inversão 12, premissa certa 9, lei nova ou texto antigo 8, classificação 7, extrapolação 7, caso longo com ruído 6.
- Lei recente ou redação nova: Lei 14.994/2024 (Q61), 15.358/2026 (Q86), estupro coletivo e registro de cena de intimidade sexual (Q59), receptação (Q60), 7.716 (Q78), 14.230/2021 como distrator (Q28).

## Limites
- Gabarito definitivo: as anuladas contam para cobertura, disciplina e pegadinha (a pegadinha delas parte da chave preliminar), mas não para letra e tamanho. Classificação de tema, fonte e pegadinha feita pelo modelo na leitura do caderno; comparação com provas antigas por critério automático. Medidas de tamanho e de absolutos calculadas sobre o texto extraído do PDF (quebras de palavra, margem pequena). Prova discursiva e oral fora do escopo. Enunciados e alternativas não são guardados (só classificação, gabarito e medidas numéricas em `dados/provas/analise_pcma26_del.json`).


## Gabarito definitivo (15/12/2026)
Base atualizada: `questoes.csv` (X/Anulada nas 11 anuladas, Q16 = A), `provas.json`, `editais.json`, `analise_pcma26_del.json` (campos `gab`, `anulada`, `gabarito_definitivo`). Raio-x republicado com letras e tamanho recalculados sobre as válidas.

## Visual (15/12/2026)
Página redesenhada com o módulo `scripts/raio_x_visual.py`: faixa de grupos, cartões de achado, barras divergentes, quadrados por item do edital, mapa das 100 questões, famílias de pegadinha e tabela em cartões no celular. Os dados e as conclusões não mudaram.
