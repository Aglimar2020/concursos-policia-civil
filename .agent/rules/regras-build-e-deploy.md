---
trigger: model_decision
description: Regras para geração de painéis, publicação web/Cloudflare, suíte de testes e higiene do Git
---

# Regras de Build, Testes e Git

- **Ordem de regeneração após alterar provas/cadernos:**
  1. `py -3 -X utf8 -I scripts/adicionar_caderno.py ...`
  2. `py -3 -X utf8 -I scripts/construir_cenarios.py`
  3. `py -3 -X utf8 -I scripts/gerar_radar.py`
  4. `py -3 -X utf8 -I scripts/publicar_artefatos.py --web`
- **Publicação online (Cloudflare Workers Static Assets):**
  - URL de produção: `https://radar-pcto.aglimar2.workers.dev`
  - Comando: `py -3 -X utf8 -I scripts/deploy_web.py` (gera `paineis/web/` e executa `wrangler deploy`).
- **Validação obrigatória:**
  - Sempre executar `python scripts/testes.py` após alterações em `dados/`, `scripts/` ou modelos HTML.
- **Higiene do repositório (Git):**
  - Nunca commitar PDFs de provas (`provas/`, `*.pdf`, `*.PDF`), materiais privados (`materiais/`), imagens geradas (`questoes_img/`), cache do Wrangler (`.wrangler/`), caches Python (`__pycache__/`) ou `.claude/settings.local.json`.
  - Nunca executar `git push` sem autorização explícita do usuário.
