---
description: Gera o pacote estático paineis/web/ e publica no Cloudflare Workers
---

# Publicar Web (Cloudflare Workers + Supabase)

1. Confirmar que `config/cloud.json` possui `supabase_url` e `supabase_anon_key` preenchidos.
2. Rodar a suíte de testes antes do deploy:
   ```powershell
   python scripts/testes.py
   ```
3. Gerar `paineis/web/` e publicar no Cloudflare Workers (`https://radar-pcto.aglimar2.workers.dev`):
   ```powershell
   py -3 -X utf8 -I scripts/deploy_web.py
   ```
4. Caso haja alterações no schema do Supabase (ex.: `scripts/supabase_mestre_usuarios.sql`), lembrar de executar o SQL manualmente no SQL Editor do Supabase.
