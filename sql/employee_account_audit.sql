create table if not exists public.employee_account_audit_logs (
  id uuid primary key default gen_random_uuid(),
  actor_user_id uuid not null,
  actor_email text,
  employee_id uuid references public.employees(id) on delete set null,
  action text not null,
  details jsonb not null default '{}'::jsonb,
  created_at timestamptz not null default now()
);

create index if not exists employee_account_audit_logs_created_at_idx
  on public.employee_account_audit_logs (created_at desc);
create index if not exists employee_account_audit_logs_employee_id_idx
  on public.employee_account_audit_logs (employee_id);

alter table public.employee_account_audit_logs enable row level security;
revoke all on public.employee_account_audit_logs from anon, authenticated;
grant all on public.employee_account_audit_logs to service_role;
