---
trigger: model_decision
description: Regras para leitura, limpeza e exportação de planilhas (.xlsx, .csv, .tsv) no projeto
---

# Regras para Planilhas e CSVs (adaptado de `xlsx`)

- **Escolha de ferramenta:**
  - Para **CSVs** da base (`dados/provas/*.csv`, `entrada/*.csv`): usar `csv` padrão do Python 3 com `encoding="utf-8"` e `newline=""` (ou `pandas` para análises em lote), preservando exatamente as colunas esperadas pelo esquema do projeto.
  - Para **`.xlsx` / `.xlsm`**: usar `openpyxl` ao criar/editar com fórmulas e formatação, ou `pandas` (`read_excel`, `to_excel`) para carga/extração em lote.
- **Cuidados obrigatórios:**
  - Sempre especificar `encoding="utf-8"` (ou `utf-8-sig` quando o destino for Excel no Windows) para evitar corrupção de acentos em português.
  - Nunca alterar manualmente cabeçalhos ou tipos de colunas usadas por `adicionar_caderno.py`, `construir_cenarios.py` e `testes.py`.
  - Ao trabalhar com fórmulas no `openpyxl`, usar fórmulas padrão (`=SUM(...)`) e nunca valores pré-calculados estáticos como substitutos de fórmula.
