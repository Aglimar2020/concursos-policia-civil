-- Fase 5 (Modo Full): Controle individual Free/Full + RLS real + RPC do Painel Mestre
-- Execute uma única vez no SQL Editor do Supabase (https://supabase.com -> SQL Editor)

-- 1) Coluna de plano na tabela de perfis ('free' por padrão; 'full' liberado pelo mestre)
alter table public.perfis
  add column if not exists plano text not null default 'free',
  add column if not exists plano_atualizado_em timestamptz;

do $$
begin
  if not exists (
    select 1 from pg_constraint where conname = 'perfis_plano_check'
  ) then
    alter table public.perfis
      add constraint perfis_plano_check check (plano in ('free', 'full'));
  end if;
end $$;

-- 2) Função auxiliar: retorna true se o usuário autenticado tem plano 'full' ou papel 'mestre'
create or replace function public.tem_acesso_full()
returns boolean
language sql
stable
security definer
set search_path = public
as $$
  select exists (
    select 1
    from public.perfis
    where id = auth.uid()
      and (plano = 'full' or papel = 'mestre')
  );
$$;

grant execute on function public.tem_acesso_full() to authenticated;

-- 3) RLS real nas tabelas de Teoria e Questões (proteção server-side contra acesso indevido)
drop policy if exists "materiais_auth_select" on public.materiais_conteudo;
create policy "materiais_full_select"
  on public.materiais_conteudo
  for select
  to authenticated
  using (public.tem_acesso_full());

drop policy if exists "qextras_auth_select" on public.questoes_extras;
create policy "qextras_full_select"
  on public.questoes_extras
  for select
  to authenticated
  using (public.tem_acesso_full());

-- Também protege questoes_texto se a tabela existir
do $$
begin
  if exists (select 1 from pg_tables where schemaname = 'public' and tablename = 'questoes_texto') then
    execute 'drop policy if exists "questoes_texto_auth_select" on public.questoes_texto';
    execute 'drop policy if exists "Leitura publica questoes_texto" on public.questoes_texto';
    execute 'drop policy if exists "questoes_texto_full_select" on public.questoes_texto';
    execute 'create policy "questoes_texto_full_select" on public.questoes_texto for select to authenticated using (public.tem_acesso_full())';
  end if;
end $$;

-- 4) RPC segura para o Painel Mestre liberar ou revogar o Modo Full em 1 clique
create or replace function public.mestre_alterar_plano(alvo_id uuid, novo_plano text)
returns void
language plpgsql
security definer
set search_path = public
as $$
begin
  if not exists (
    select 1 from public.perfis where id = auth.uid() and papel = 'mestre'
  ) then
    raise exception 'Acesso restrito ao perfil mestre.';
  end if;

  if novo_plano not in ('free', 'full') then
    raise exception 'Plano inválido: use free ou full.';
  end if;

  update public.perfis
     set plano = novo_plano,
         plano_atualizado_em = now()
   where id = alvo_id;
end;
$$;

grant execute on function public.mestre_alterar_plano(uuid, text) to authenticated;
