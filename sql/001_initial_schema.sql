-- RetailGroup Leave Management - initial Supabase schema
-- Run in a NEW Supabase project. Do not run in the WeatherDine project.

create extension if not exists pgcrypto;

create table if not exists public.departments (
  id uuid primary key default gen_random_uuid(),
  name text not null unique,
  created_at timestamptz not null default now()
);

create table if not exists public.branches (
  id uuid primary key default gen_random_uuid(),
  name text not null,
  code text unique,
  location text,
  created_at timestamptz not null default now()
);

create table if not exists public.employees (
  id uuid primary key default gen_random_uuid(),
  auth_user_id uuid unique references auth.users(id) on delete set null,
  employee_number text not null unique,
  first_name text not null,
  last_name text not null,
  email text,
  phone text,
  position text,
  department_id uuid references public.departments(id),
  branch_id uuid references public.branches(id),
  manager_employee_id uuid references public.employees(id),
  date_of_engagement date,
  employment_status text not null default 'active'
    check (employment_status in ('active','inactive','terminated')),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table if not exists public.user_roles (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  role text not null check (role in ('employee','hr','manager','admin')),
  created_at timestamptz not null default now(),
  unique(user_id, role)
);

create table if not exists public.leave_types (
  id uuid primary key default gen_random_uuid(),
  name text not null unique,
  requires_document boolean not null default false,
  is_paid boolean not null default true,
  active boolean not null default true,
  created_at timestamptz not null default now()
);

insert into public.leave_types (name, requires_document, is_paid)
values
 ('Annual Leave', false, true),
 ('Maternity Leave', true, true),
 ('Unpaid Leave', false, false),
 ('Study Leave', true, true),
 ('Sick Leave', true, true),
 ('Compassionate Leave', true, true),
 ('Family Responsibility Leave', true, true)
on conflict (name) do nothing;

create table if not exists public.public_holidays (
  id uuid primary key default gen_random_uuid(),
  holiday_date date not null unique,
  name text not null,
  created_at timestamptz not null default now()
);

create table if not exists public.leave_balances (
  id uuid primary key default gen_random_uuid(),
  employee_id uuid not null references public.employees(id) on delete cascade,
  leave_type_id uuid not null references public.leave_types(id),
  opening_days numeric(7,2) not null default 0 check (opening_days >= 0),
  accrued_days numeric(7,2) not null default 0 check (accrued_days >= 0),
  adjustment_days numeric(7,2) not null default 0,
  used_days numeric(7,2) not null default 0 check (used_days >= 0),
  updated_at timestamptz not null default now(),
  unique(employee_id, leave_type_id)
);

create table if not exists public.leave_applications (
  id uuid primary key default gen_random_uuid(),
  reference_number text not null unique,
  employee_id uuid not null references public.employees(id),
  leave_type_id uuid not null references public.leave_types(id),
  start_date date not null,
  end_date date not null,
  total_days numeric(7,2) not null check (total_days > 0),
  out_of_office_contact text,
  reason text,
  return_to_work_date date,
  status text not null default 'submitted'
    check (status in ('submitted','hr_review','manager_pending','approved','declined','capture_pending','completed','cancelled')),
  submitted_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  check (end_date >= start_date)
);

create table if not exists public.leave_documents (
  id uuid primary key default gen_random_uuid(),
  application_id uuid not null references public.leave_applications(id) on delete cascade,
  storage_path text not null,
  file_name text not null,
  uploaded_by uuid references auth.users(id),
  uploaded_at timestamptz not null default now()
);

create table if not exists public.leave_approvals (
  id uuid primary key default gen_random_uuid(),
  application_id uuid not null references public.leave_applications(id) on delete cascade,
  stage text not null check (stage in ('hr_review','manager_approval')),
  decision text not null check (decision in ('pending','reviewed','approved','declined','returned')),
  comments text,
  actioned_by uuid references auth.users(id),
  actioned_at timestamptz,
  created_at timestamptz not null default now(),
  unique(application_id, stage)
);

create table if not exists public.leave_captures (
  id uuid primary key default gen_random_uuid(),
  application_id uuid not null unique references public.leave_applications(id) on delete cascade,
  vip_capture_date date,
  sabre_capture_date date,
  vip_captured_by uuid references auth.users(id),
  sabre_captured_by uuid references auth.users(id),
  notes text,
  updated_at timestamptz not null default now()
);

create table if not exists public.leave_audit_logs (
  id uuid primary key default gen_random_uuid(),
  application_id uuid references public.leave_applications(id) on delete set null,
  actor_user_id uuid references auth.users(id),
  action text not null,
  old_values jsonb,
  new_values jsonb,
  created_at timestamptz not null default now()
);

create or replace function public.current_user_has_role(required_role text)
returns boolean language sql stable security definer set search_path = public
as $$
  select exists (
    select 1 from public.user_roles
    where user_id = auth.uid() and role = required_role
  );
$$;

create or replace function public.current_employee_id()
returns uuid language sql stable security definer set search_path = public
as $$
  select id from public.employees where auth_user_id = auth.uid() limit 1;
$$;

create or replace function public.set_updated_at()
returns trigger language plpgsql
as $$
begin
  new.updated_at = now();
  return new;
end;
$$;

drop trigger if exists employees_set_updated_at on public.employees;
create trigger employees_set_updated_at before update on public.employees
for each row execute function public.set_updated_at();

drop trigger if exists applications_set_updated_at on public.leave_applications;
create trigger applications_set_updated_at before update on public.leave_applications
for each row execute function public.set_updated_at();

-- Enforce the sequence and update the balance exactly once, only on final manager approval.
create or replace function public.enforce_leave_transition()
returns trigger language plpgsql security definer set search_path = public
as $$
declare
  v_balance_id uuid;
  v_is_annual boolean;
begin
  if old.status = new.status then
    return new;
  end if;

  if new.status = 'hr_review' then
    if not (public.current_user_has_role('hr') or public.current_user_has_role('admin')) then
      raise exception 'Only HR can move an application into HR review';
    end if;
  elsif new.status = 'manager_pending' then
    if old.status <> 'hr_review' or not (public.current_user_has_role('hr') or public.current_user_has_role('admin')) then
      raise exception 'HR review must be completed before manager approval';
    end if;
  elsif new.status in ('approved','declined') then
    if old.status <> 'manager_pending' or not (public.current_user_has_role('manager') or public.current_user_has_role('admin')) then
      raise exception 'Only the assigned manager can make the final decision after HR review';
    end if;
  elsif new.status = 'capture_pending' then
    if old.status <> 'approved' then
      raise exception 'Only approved applications can enter capture';
    end if;
  elsif new.status = 'completed' then
    if old.status <> 'capture_pending' or not (public.current_user_has_role('hr') or public.current_user_has_role('admin')) then
      raise exception 'Only HR can complete capture';
    end if;
  end if;

  if new.status = 'approved' and old.status <> 'approved' then
    select lb.id, (lt.name = 'Annual Leave')
      into v_balance_id, v_is_annual
    from public.leave_balances lb
    join public.leave_types lt on lt.id = lb.leave_type_id
    where lb.employee_id = new.employee_id
      and lb.leave_type_id = new.leave_type_id
    for update;

    if v_balance_id is not null then
      if v_is_annual then
        update public.leave_balances
          set used_days = used_days + new.total_days, updated_at = now()
          where id = v_balance_id;
      else
        update public.leave_balances
          set used_days = used_days + new.total_days, updated_at = now()
          where id = v_balance_id;
      end if;
    end if;

    insert into public.leave_captures(application_id)
      values (new.id) on conflict (application_id) do nothing;
    new.status := 'capture_pending';
  end if;

  return new;
end;
$$;

drop trigger if exists leave_application_transition on public.leave_applications;
create trigger leave_application_transition before update of status on public.leave_applications
for each row execute function public.enforce_leave_transition();

-- RLS: enable on all business tables.
alter table public.departments enable row level security;
alter table public.branches enable row level security;
alter table public.employees enable row level security;
alter table public.user_roles enable row level security;
alter table public.leave_types enable row level security;
alter table public.public_holidays enable row level security;
alter table public.leave_balances enable row level security;
alter table public.leave_applications enable row level security;
alter table public.leave_documents enable row level security;
alter table public.leave_approvals enable row level security;
alter table public.leave_captures enable row level security;
alter table public.leave_audit_logs enable row level security;

-- Reference data readable by authenticated users; administration is restricted.
create policy "authenticated read departments" on public.departments for select to authenticated using (true);
create policy "authenticated read branches" on public.branches for select to authenticated using (true);
create policy "authenticated read leave types" on public.leave_types for select to authenticated using (true);
create policy "authenticated read holidays" on public.public_holidays for select to authenticated using (true);

create policy "employee and HR read employee records" on public.employees for select to authenticated
using (auth_user_id = auth.uid() or public.current_user_has_role('hr') or public.current_user_has_role('admin')
or public.current_user_has_role('manager'));
create policy "HR admin manage employees" on public.employees for all to authenticated
using (public.current_user_has_role('hr') or public.current_user_has_role('admin'))
with check (public.current_user_has_role('hr') or public.current_user_has_role('admin'));

create policy "users read own roles" on public.user_roles for select to authenticated
using (user_id = auth.uid() or public.current_user_has_role('admin'));
create policy "admin manage roles" on public.user_roles for all to authenticated
using (public.current_user_has_role('admin')) with check (public.current_user_has_role('admin'));

create policy "read own or HR manager balances" on public.leave_balances for select to authenticated
using (employee_id = public.current_employee_id() or public.current_user_has_role('hr')
or public.current_user_has_role('manager') or public.current_user_has_role('admin'));
create policy "HR admin manage balances" on public.leave_balances for all to authenticated
using (public.current_user_has_role('hr') or public.current_user_has_role('admin'))
with check (public.current_user_has_role('hr') or public.current_user_has_role('admin'));

create policy "read own or reviewers applications" on public.leave_applications for select to authenticated
using (employee_id = public.current_employee_id() or public.current_user_has_role('hr')
or public.current_user_has_role('manager') or public.current_user_has_role('admin'));
create policy "employees create own applications" on public.leave_applications for insert to authenticated
with check (employee_id = public.current_employee_id());
create policy "reviewers update applications" on public.leave_applications for update to authenticated
using (public.current_user_has_role('hr') or public.current_user_has_role('manager') or public.current_user_has_role('admin'))
with check (public.current_user_has_role('hr') or public.current_user_has_role('manager') or public.current_user_has_role('admin'));

create policy "read own or HR documents" on public.leave_documents for select to authenticated
using (exists (select 1 from public.leave_applications a where a.id = application_id
and (a.employee_id = public.current_employee_id() or public.current_user_has_role('hr')
or public.current_user_has_role('manager') or public.current_user_has_role('admin'))));
create policy "upload own application documents" on public.leave_documents for insert to authenticated
with check (uploaded_by = auth.uid() and exists (select 1 from public.leave_applications a
where a.id = application_id and a.employee_id = public.current_employee_id()));

create policy "read approvals for own or reviewers" on public.leave_approvals for select to authenticated
using (exists (select 1 from public.leave_applications a where a.id = application_id
and (a.employee_id = public.current_employee_id() or public.current_user_has_role('hr')
or public.current_user_has_role('manager') or public.current_user_has_role('admin'))));
create policy "HR manager create approvals" on public.leave_approvals for insert to authenticated
with check (public.current_user_has_role('hr') or public.current_user_has_role('manager') or public.current_user_has_role('admin'));
create policy "HR manager update approvals" on public.leave_approvals for update to authenticated
using (public.current_user_has_role('hr') or public.current_user_has_role('manager') or public.current_user_has_role('admin'))
with check (public.current_user_has_role('hr') or public.current_user_has_role('manager') or public.current_user_has_role('admin'));

create policy "HR and admin manage captures" on public.leave_captures for all to authenticated
using (public.current_user_has_role('hr') or public.current_user_has_role('admin'))
with check (public.current_user_has_role('hr') or public.current_user_has_role('admin'));

create policy "HR admin read audit" on public.leave_audit_logs for select to authenticated
using (public.current_user_has_role('hr') or public.current_user_has_role('admin'));
create policy "authenticated create audit" on public.leave_audit_logs for insert to authenticated
with check (actor_user_id = auth.uid());

-- IMPORTANT: Assign the first administrator manually after creating their Supabase Auth account.
-- Example (replace with the actual auth UUID):
-- insert into public.user_roles(user_id, role) values ('AUTH-USER-UUID', 'admin');
