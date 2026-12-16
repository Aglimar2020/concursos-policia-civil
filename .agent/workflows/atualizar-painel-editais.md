---
description: Atualiza o painel de monitoramento de editais a partir de dados/editais.json
---

# Atualizar Painel de Editais

1. Conferir o site oficial da banca e fontes relevantes, ajustando `dados/editais.json` (especialmente os campos `edital_oficial`, `caderno`, `fonte_oficial`, `url_gabarito` e `ressalvas`).
2. Executar o gerador do painel de editais:
   ```powershell
   py -3 -X utf8 -I scripts/gerar_painel_editais.py
   ```
3. Validar a integridade com a suíte de testes:
   ```powershell
   python scripts/testes.py
   ```
4. Se o build web precisar refletir a atualização, executar `py -3 -X utf8 -I scripts/publicar_artefatos.py --web`.
