-- Atualização incremental (Fase 5B): 3 níveis de plano (free / questoes / full) + Códigos de Acesso
-- Execute uma única vez no SQL Editor do Supabase (https://supabase.com/dashboard/project/tyvioorszotmbhjtqcqk/sql/new)

-- 1) Expandir perfis.plano para aceitar 'free', 'questoes' e 'full'
alter table public.perfis drop constraint if exists perfis_plano_check;
alter table public.perfis
  add constraint perfis_plano_check check (plano in ('free', 'questoes', 'full'));

-- 2) Função auxiliar separada para acesso a Questões ('questoes', 'full' ou 'mestre')
create or replace function public.tem_acesso_questoes()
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
      and (plano in ('questoes', 'full') or papel = 'mestre')
  );
$$;

grant execute on function public.tem_acesso_questoes() to authenticated;

-- 3) RLS diferenciada: Teoria exige 'full' (ou mestre); Questões aceita 'questoes' ou 'full' (ou mestre)
drop policy if exists "qextras_full_select" on public.questoes_extras;
create policy "qextras_questoes_select"
  on public.questoes_extras
  for select
  to authenticated
  using (public.tem_acesso_questoes());

do $$
begin
  if exists (select 1 from pg_tables where schemaname = 'public' and tablename = 'questoes_texto') then
    execute 'drop policy if exists "questoes_texto_full_select" on public.questoes_texto';
    execute 'drop policy if exists "questoes_texto_questoes_select" on public.questoes_texto';
    execute 'create policy "questoes_texto_questoes_select" on public.questoes_texto for select to authenticated using (public.tem_acesso_questoes())';
  end if;
end $$;

-- 4) Atualizar RPC do Painel Mestre para aceitar 'free', 'questoes' ou 'full'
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

  if novo_plano not in ('free', 'questoes', 'full') then
    raise exception 'Plano inválido: use free, questoes ou full.';
  end if;

  update public.perfis
     set plano = novo_plano,
         plano_atualizado_em = now()
   where id = alvo_id;
end;
$$;

grant execute on function public.mestre_alterar_plano(uuid, text) to authenticated;

-- 5) Tabela de Códigos de Acesso (cupons controlados pelo professor)
create table if not exists public.codigos_acesso (
  codigo text primary key,
  plano_destino text not null check (plano_destino in ('questoes', 'full')),
  descricao text not null default '',
  max_usos integer not null default 100,
  usos_atuais integer not null default 0,
  valido_ate timestamptz,
  ativo boolean not null default true,
  criado_em timestamptz not null default now()
);

alter table public.codigos_acesso enable row level security;

-- Apenas o mestre pode consultar/gerenciar diretamente os códigos
drop policy if exists "codigos_mestre_all" on public.codigos_acesso;
create policy "codigos_mestre_all"
  on public.codigos_acesso
  for all
  to authenticated
  using (exists (select 1 from public.perfis where id = auth.uid() and papel = 'mestre'))
  with check (exists (select 1 from public.perfis where id = auth.uid() and papel = 'mestre'));

-- 6) RPC segura para o aluno resgatar um código de acesso
create or replace function public.resgatar_codigo(p_codigo text)
returns jsonb
language plpgsql
security definer
set search_path = public
as $$
declare
  v_cod text := upper(trim(coalesce(p_codigo, '')));
  v_reg public.codigos_acesso%rowtype;
  v_atual text;
begin
  if auth.uid() is null then
    raise exception 'Faça login antes de ativar um código.';
  end if;

  select * into v_reg
  from public.codigos_acesso
  where upper(codigo) = v_cod
  for update;

  if not found or not v_reg.ativo then
    raise exception 'Código inválido ou inativo.';
  end if;

  if v_reg.valido_ate is not null and v_reg.valido_ate < now() then
    raise exception 'Este código expirou.';
  end if;

  if v_reg.usos_atuais >= v_reg.max_usos then
    raise exception 'Limite de ativações deste código atingido.';
  end if;

  select plano into v_atual from public.perfis where id = auth.uid();
  if v_atual = 'full' and v_reg.plano_destino = 'questoes' then
    return jsonb_build_object('ok', true, 'plano', 'full', 'mensagem', 'Sua conta já possui o Modo Full completo!');
  end if;

  update public.perfis
     set plano = v_reg.plano_destino,
         plano_atualizado_em = now()
   where id = auth.uid();

  update public.codigos_acesso
     set usos_atuais = usos_atuais + 1
   where codigo = v_reg.codigo;

  return jsonb_build_object(
    'ok', true,
    'plano', v_reg.plano_destino,
    'mensagem', case when v_reg.plano_destino = 'full' then 'Modo Full completo liberado!' else 'Caderno de Questões CEBRASPE liberado!' end
  );
end;
$$;

grant execute on function public.resgatar_codigo(text) to authenticated;

-- 7) Código inicial pronto para liberar Questões para a turma (você pode alterar ou criar outros depois)
insert into public.codigos_acesso (codigo, plano_destino, descricao, max_usos, ativo)
values ('PCTO2026', 'questoes', 'Acesso antecipado ao Caderno de Questões CEBRASPE · PC-TO 2026', 250, true)
on conflict (codigo) do nothing;
