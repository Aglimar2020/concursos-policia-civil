---
description: Recorta imagens, extrai textos das questões e envia para o Supabase
---

# Atualizar Questões (Imagens e Textos) no Supabase

1. Recortar os PNGs das questões a partir dos PDFs locais (se houver novas provas):
   ```powershell
   py -3 -X utf8 -I scripts/recortar_questoes.py
   ```
2. Extrair os textos e justificativas para `questoes_img/questoes_texto.json`:
   ```powershell
   py -3 -X utf8 -I scripts/extrair_textos_questoes.py
   ```
3. Enviar imagens e textos para o Supabase (Storage / tabela `questoes_texto`):
   ```powershell
   py -3 -X utf8 -I scripts/subir_questoes_supabase.py
   py -3 -X utf8 -I scripts/subir_textos_supabase.py
   ```
