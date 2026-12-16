-- Tabelas privadas para Teoria (Apostila Simplificada) e Questoes Extras Comentadas
-- Execute no SQL Editor do Supabase (https://supabase.com -> SQL Editor)

create table if not exists public.materiais_conteudo (
  id bigint generated always as identity primary key,
  disciplina text not null,
  assunto text not null,
  chave text generated always as (disciplina || '|' || assunto) stored,
  titulo text not null,
  aula_origem text not null default '',
  conteudo_html text not null,
  n_paginas integer not null default 0,
  atualizado_em timestamptz not null default now(),
  unique (disciplina, assunto, aula_origem)
);

create index if not exists idx_materiais_chave on public.materiais_conteudo (chave);

alter table public.materiais_conteudo enable row level security;

drop policy if exists "materiais_auth_select" on public.materiais_conteudo;
create policy "materiais_auth_select"
  on public.materiais_conteudo
  for select
  to authenticated
  using (true);

create table if not exists public.questoes_extras (
  id bigint generated always as identity primary key,
  disciplina text not null,
  assunto text not null,
  chave text generated always as (disciplina || '|' || assunto) stored,
  aula_origem text not null,
  numero integer not null,
  origem text not null default '',
  enunciado text not null,
  alternativas jsonb not null default '{}'::jsonb,
  gabarito text not null,
  comentario text not null default '',
  atualizado_em timestamptz not null default now(),
  unique (disciplina, assunto, aula_origem, numero)
);

create index if not exists idx_qextras_chave on public.questoes_extras (chave);

alter table public.questoes_extras enable row level security;

drop policy if exists "qextras_auth_select" on public.questoes_extras;
create policy "qextras_auth_select"
  on public.questoes_extras
  for select
  to authenticated
  using (true);
