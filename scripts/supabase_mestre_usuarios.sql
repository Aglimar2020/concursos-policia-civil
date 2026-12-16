-- 1) Colunas de telefone/WhatsApp na tabela de perfis
alter table public.perfis
  add column if not exists telefone text,
  add column if not exists aceita_whats boolean default true;

-- 2) Funcao segura para o Mestre resetar o progresso e historico de um aluno
create or replace function public.mestre_resetar_aluno(alvo_id uuid)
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

  delete from public.progresso_alunos where user_id = alvo_id;
  delete from public.historico_planos where user_id = alvo_id;
end;
$$;

grant execute on function public.mestre_resetar_aluno(uuid) to authenticated;

-- 3) Funcao segura para o Mestre excluir o usuario por completo (dados + login)
create or replace function public.mestre_excluir_aluno(alvo_id uuid)
returns void
language plpgsql
security definer
set search_path = public, auth
as $$
begin
  if not exists (
    select 1 from public.perfis where id = auth.uid() and papel = 'mestre'
  ) then
    raise exception 'Acesso restrito ao perfil mestre.';
  end if;

  if alvo_id = auth.uid() then
    raise exception 'Nao e permitido excluir a propria conta mestre.';
  end if;

  delete from public.progresso_alunos where user_id = alvo_id;
  delete from public.historico_planos where user_id = alvo_id;
  delete from public.perfis where id = alvo_id;
  delete from auth.users where id = alvo_id;
end;
$$;

grant execute on function public.mestre_excluir_aluno(uuid) to authenticated;
