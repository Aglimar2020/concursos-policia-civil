-- Schema Supabase (Auth + Postgres + RLS) para Planejador PC-TO e Painel Mestre
-- Execute este script no SQL Editor do seu projeto Supabase.

-- 1. Perfis de usuários (alunos e mestre)
create table if not exists public.perfis (
  id uuid primary key references auth.users(id) on delete cascade,
  nome text not null default '',
  email text not null default '',
  turma text not null default 'Geral',
  papel text not null default 'aluno' check (papel in ('aluno', 'mestre')),
  criado_em timestamptz not null default now()
);

-- 2. Estado atual do Planejador por aluno e cargo
create table if not exists public.progresso_alunos (
  user_id uuid not null references auth.users(id) on delete cascade,
  cargo text not null check (cargo in ('delegado', 'oi')),
  cenario text not null default '',
  inicio date,
  prova date,
  horas_semana numeric(5,2) not null default 0,
  total_assuntos integer not null default 0,
  assuntos_feitos integer not null default 0,
  assuntos_revisao integer not null default 0,
  media_acertos numeric(5,2),
  estado_json jsonb not null,
  atualizado_em timestamptz not null default now(),
  primary key (user_id, cargo)
);

-- 3. Histórico de alterações de rotina (pré-edital -> pós-edital)
create table if not exists public.historico_planos (
  id bigserial primary key,
  user_id uuid not null references auth.users(id) on delete cascade,
  cargo text not null check (cargo in ('delegado', 'oi')),
  fase text not null default 'pre_edital' check (fase in ('pre_edital', 'pos_edital')),
  cenario text not null default '',
  horas_semana numeric(5,2) not null default 0,
  data_prova date,
  motivo text not null default 'Ajuste de rotina',
  snapshot_json jsonb not null,
  criado_em timestamptz not null default now()
);

-- Índices úteis para o Painel Mestre
create index if not exists idx_prog_atualizado on public.progresso_alunos (atualizado_em desc);
create index if not exists idx_hist_user_cargo on public.historico_planos (user_id, cargo, criado_em desc);

-- Função auxiliar para checar se o usuário logado é o mestre
create or replace function public.eh_mestre()
returns boolean
language sql
security definer
stable
as $$
  select exists (
    select 1 from public.perfis
    where id = auth.uid() and papel = 'mestre'
  );
$$;

-- Habilitar Row Level Security (RLS)
alter table public.perfis enable row level security;
alter table public.progresso_alunos enable row level security;
alter table public.historico_planos enable row level security;

-- Políticas: perfis
drop policy if exists "perfis_select" on public.perfis;
create policy "perfis_select" on public.perfis
  for select using (auth.uid() = id or public.eh_mestre());

drop policy if exists "perfis_insert" on public.perfis;
create policy "perfis_insert" on public.perfis
  for insert with check (auth.uid() = id and papel = 'aluno');

drop policy if exists "perfis_update" on public.perfis;
create policy "perfis_update" on public.perfis
  for update using (auth.uid() = id)
  with check (auth.uid() = id and papel = (select papel from public.perfis where id = auth.uid()));

-- Políticas: progresso_alunos
drop policy if exists "prog_select" on public.progresso_alunos;
create policy "prog_select" on public.progresso_alunos
  for select using (auth.uid() = user_id or public.eh_mestre());

drop policy if exists "prog_insert" on public.progresso_alunos;
create policy "prog_insert" on public.progresso_alunos
  for insert with check (auth.uid() = user_id);

drop policy if exists "prog_update" on public.progresso_alunos;
create policy "prog_update" on public.progresso_alunos
  for update using (auth.uid() = user_id)
  with check (auth.uid() = user_id);

-- Políticas: historico_planos
drop policy if exists "hist_select" on public.historico_planos;
create policy "hist_select" on public.historico_planos
  for select using (auth.uid() = user_id or public.eh_mestre());

drop policy if exists "hist_insert" on public.historico_planos;
create policy "hist_insert" on public.historico_planos
  for insert with check (auth.uid() = user_id);

-- Para promover sua conta de professor a 'mestre', rode após criar seu login:
-- update public.perfis set papel = 'mestre' where email = 'SEU_EMAIL_AQUI';
