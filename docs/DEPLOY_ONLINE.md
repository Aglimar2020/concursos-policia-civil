# Publicação Online (Cloudflare Pages + Supabase)

Este guia resume os 3 passos para colocar o **Planejador dos Alunos** e o **Painel Mestre** no ar sem expor a base privada (`dados/`, `scripts/`, `provas/`).

## 1. Configurar o Supabase (Gratuito)
1. Crie um projeto gratuito em [supabase.com](https://supabase.com).
2. Abra **SQL Editor** → cole e execute o arquivo `config/supabase_schema.sql` (cria `perfis`, `progresso_alunos`, `historico_planos` e as políticas RLS).
3. Em **Project Settings → API**, copie a **Project URL** e a **anon public key** e preencha `config/cloud.json`:
   ```json
   {
     "supabase_url": "https://SEU-PROJETO.supabase.co",
     "supabase_anon_key": "SUA_ANON_KEY",
     "fase_padrao": "pre_edital"
   }
   ```
4. Crie sua conta de professor pelo próprio Planejador (ou no menu *Authentication → Users* do Supabase) e promova-a a mestre no SQL Editor:
   ```sql
   update public.perfis set papel = 'mestre' where email = 'seu@email.com';
   ```

## 2. Gerar o pacote estático (`paineis/web/`)
Execute no terminal:
```powershell
py -3 -X utf8 -I scripts/publicar_artefatos.py --web
```
Isso gera em `paineis/web/` apenas:
- `index.html` (porta de entrada)
- `planejador.html` (com resumo do Radar embutido e login/sync na nuvem)
- `approval_os.html`
- `painel_mestre.html` (acesso restrito ao professor)

## 3. Publicar no Cloudflare Pages (Gratuito)
- **Opção A (upload direto, mais rápida)**: no painel do Cloudflare Pages → *Create application → Pages → Direct Upload*, arraste a pasta `paineis/web/`.
- **Opção B (via GitHub privado)**: conecte o repositório `Aglimar2020/concursos-policia-civil` deixando o *Build output directory* como `paineis/web`.
