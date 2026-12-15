-- =============================================================================
-- 009 — Fiado / contas a receber
-- =============================================================================
-- Por quê: nos testes com gestores de pequenas e micro empresas, boa parte das
-- anotações é "fiado": a pessoa leva a mercadoria hoje e paga outro dia, aos
-- poucos. A planilha mistura dois tipos de linha:
--
--   - a VENDA a prazo   (produto, quantidade, valor, forma "A prazo"/"Fiado");
--   - o PAGAMENTO depois (sem produto, só cliente, data e valor recebido).
--
-- Até aqui as duas iam para fato_item_venda (ou o pagamento era rejeitado por
-- "produto em branco"). Se o pagamento entrasse como venda, o faturamento
-- contaria o mesmo dinheiro duas vezes: na venda a prazo e no pagamento.
--
-- O modelo passa a separar:
--   - fato_item_venda.a_prazo  -> a venda foi fiado (continua sendo
--                                  faturamento: regime de competência);
--   - fato_recebimento         -> dinheiro recebido de um cliente para abater
--                                  o fiado (NÃO é faturamento).
-- Saldo do cliente = vendas a prazo - recebimentos.
--
-- Idempotente: pode rodar mais de uma vez. Rodar DEPOIS da 006 e da 007
-- (refaz a função excluir_planilha da 007 incluindo a tabela nova).
-- =============================================================================

-- ---------------------------------------------------------------------------
-- 1. Venda a prazo: atributo da venda (dimensão degenerada, como canal)
-- ---------------------------------------------------------------------------
alter table fato_item_venda
  add column if not exists a_prazo boolean not null default false;

create index if not exists idx_fato_a_prazo
  on fato_item_venda (empresa_id, cliente_id) where a_prazo;

-- staging: como a linha foi classificada (venda | recebimento), para auditoria
alter table staging_venda
  add column if not exists tipo_lancamento text;

-- ---------------------------------------------------------------------------
-- 2. Recebimentos (pagamentos de fiado)
-- Grão = UM pagamento de um cliente numa data. Só o valor é medida.
-- ---------------------------------------------------------------------------
create table if not exists fato_recebimento (
  id                bigint generated always as identity primary key,
  empresa_id        uuid not null references empresa(id),
  data_id           bigint not null references dim_data(id),
  cliente_id        bigint references dim_cliente(id),
  forma_pagamento   text,                          -- como pagou (pix, dinheiro...)
  valor             numeric(12,2) not null check (valor > 0),
  origem_importacao uuid references importacao(id),
  linha_origem      integer,                       -- nº da linha na planilha
  -- idempotência: a mesma linha da mesma importação não entra duas vezes
  unique (empresa_id, origem_importacao, linha_origem)
);

create index if not exists idx_receb_empresa_cliente on fato_recebimento (empresa_id, cliente_id);
create index if not exists idx_receb_data            on fato_recebimento (data_id);

-- ---------------------------------------------------------------------------
-- 3. Acesso (mesmo desenho da 006): o app lê e grava só na empresa declarada
-- ---------------------------------------------------------------------------
alter table fato_recebimento enable row level security;

do $$
begin
  if exists (select 1 from pg_roles where rolname = 'intellix_app') then
    grant select, insert on fato_recebimento to intellix_app;
    grant usage on all sequences in schema public to intellix_app;
    execute 'drop policy if exists app_tenant on fato_recebimento';
    execute
      'create policy app_tenant on fato_recebimento to intellix_app '
      'using (empresa_id = nullif(current_setting(''app.empresa_id'', true), '''')::uuid) '
      'with check (empresa_id = nullif(current_setting(''app.empresa_id'', true), '''')::uuid)';
  end if;
  -- a API REST do Supabase não lê a tabela (ver 006, seção 4)
  if exists (select 1 from pg_roles where rolname = 'anon') then
    revoke all on fato_recebimento from anon;
  end if;
  if exists (select 1 from pg_roles where rolname = 'authenticated') then
    revoke all on fato_recebimento from authenticated;
  end if;
end $$;

-- ---------------------------------------------------------------------------
-- 4. "Minhas planilhas": apagar um dataset apaga também os recebimentos
-- (mesma função da 007, com a tabela nova antes das dimensões/importação)
-- ---------------------------------------------------------------------------
create or replace function public.excluir_planilha(p_empresa uuid, p_dono uuid)
returns boolean
language plpgsql
security definer
set search_path = ''
as $$
begin
  if p_dono is null or not exists (
    select 1 from public.empresa where id = p_empresa and dono_id = p_dono
  ) then
    return false;
  end if;

  -- ordem das chaves estrangeiras (nenhuma tem on delete cascade)
  delete from public.fato_recebimento where empresa_id = p_empresa;
  delete from public.fato_item_venda  where empresa_id = p_empresa;
  delete from public.staging_venda    where empresa_id = p_empresa;
  delete from public.log_consulta     where empresa_id = p_empresa;
  delete from public.importacao       where empresa_id = p_empresa;
  delete from public.dim_produto      where empresa_id = p_empresa;
  delete from public.dim_cliente      where empresa_id = p_empresa;
  delete from public.dim_vendedor     where empresa_id = p_empresa;
  delete from public.empresa          where id = p_empresa;

  refresh materialized view public.mv_faturamento_mensal;
  refresh materialized view public.mv_ranking_produtos;
  refresh materialized view public.mv_desempenho_vendedor;
  return true;
end;
$$;

revoke all on function public.excluir_planilha(uuid, uuid) from public;
do $$
begin
  if exists (select 1 from pg_roles where rolname = 'anon') then
    revoke all on function public.excluir_planilha(uuid, uuid) from anon;
  end if;
  if exists (select 1 from pg_roles where rolname = 'authenticated') then
    revoke all on function public.excluir_planilha(uuid, uuid) from authenticated;
  end if;
  if exists (select 1 from pg_roles where rolname = 'intellix_app') then
    grant execute on function public.excluir_planilha(uuid, uuid) to intellix_app;
  end if;
end $$;

-- Conferência (rodar depois):
--   select column_name from information_schema.columns
--    where table_name = 'fato_item_venda' and column_name = 'a_prazo';     -> 1 linha
--   select relrowsecurity from pg_class where relname = 'fato_recebimento'; -> true
