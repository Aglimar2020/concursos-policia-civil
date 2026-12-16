---
description: Inclui um novo caderno de prova na base e regenera cenários, radares e painéis
---

# Incluir Caderno de Prova

1. Preparar o CSV de entrada em `entrada/<concurso>.csv` com a classificação de disciplina, subtema, assunto, número e gabarito (sem enunciados).
2. Executar o script de inclusão:
   ```powershell
   py -3 -X utf8 -I scripts/adicionar_caderno.py entrada/<concurso>.csv
   ```
3. Recalcular os cenários e regenerar radares e painéis:
   ```powershell
   py -3 -X utf8 -I scripts/construir_cenarios.py
   py -3 -X utf8 -I scripts/gerar_radar.py
   py -3 -X utf8 -I scripts/gerar_pcto_cebraspe.py
   py -3 -X utf8 -I scripts/publicar_artefatos.py --web
   ```
4. Validar toda a base e interfaces com:
   ```powershell
   python scripts/testes.py
   ```
