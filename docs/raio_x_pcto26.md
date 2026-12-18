# Raio-X dos editais do PC-TO 2026 (Cebraspe)

Edital nº 1 de 17/12/2026, lido em 18/12/2026. Dois artefatos: Oficial Investigador (https://claude.ai/artifact/W6gQZpgBQ94Xapu9iyUXa6) e Delegado (https://claude.ai/artifact/VwnTWuB5SMBCruwk6H5TwR).

Dados: `dados/provas/edital_pcto26.json` (gerado por `scripts/atualizar_pcto26_edital.py`). Gerador: `python3 -I scripts/gerar_raio_x_pcto26.py oi|del SAIDA.html`.

## Seções de cada artefato
1. Em resumo: achados do edital.
2. Edital em números: vagas, etapas, datas, quadro por disciplina.
3. Quadro × previsão de 17/11, × média da Cebraspe, × PC-MA 2026 (em pontos percentuais da prova).
4. Núcleo das bancas (regras de `nucleo_calculo.py`: presença ≥80% e peso médio ≥5%, provas 2021–2026).
5. Leis numeradas do edital com a contagem histórica por banca (qualquer ano; vínculo por subtema, aproximado).
6. Itens do conteúdo por questão.
7. PC-MA 2026 e perfil de cobrança da Cebraspe (`cobranca_cebraspe.csv`).
8. Direcionamentos e limites.

## Limites
Só edital, sem prova aplicada. Perito Oficial Criminal não lido. Cenários e radares não incluem o quadro do TO.

## Funil de classificação (18/12/2026)
- Corte numérico só na objetiva: OI 1.615 (ampla 1.130, PcD 165, negros 160, indígenas 80, quilombolas 80); Delegado 345 (245, 35, 35, 15, 15), respeitados os empates na última posição. Só esses têm a discursiva corrigida.
- Depois: sem teto por quantidade, só mínimos e aptidão. Delegado vai à oral com todos os indicados na investigação social (teto 345).
- Curso: 323 (OI) e 69 (Delegado) dentro da nota final (OI 100 pontos; Delegado 235 = 100 + 100 + 10 + 25).
- Radares multibanca: cenários `CEBRASPE_TO26` e `CEBRASPE_TO26_OI`.

## Núcleo do PC-TO 2026 (18/12/2026)
Artefato https://claude.ai/artifact/LcvbDvkPswG6hRK6cedFHw (`scripts/gerar_nucleo_pcto26.py`). Núcleo duro = núcleo nas duas bancas + ≥5% do edital + presente no PC-MA 2026. OI: INF, LP, LOC, DA, DC, DPP, PEN (55 de 80). Delegado: PEN, DPP, DC, DA (56 de 100).
