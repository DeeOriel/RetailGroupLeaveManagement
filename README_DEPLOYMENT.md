# RetailGroup Employee Account Admin Edge Function

This function implements the exact actions called by the supplied Streamlit app:
`invite`, `list_accounts`, `resend_invitation`, `password_recovery`, `suspend`, `restore`, `role_update`, and `audit_history`.

## 1. Database
Run `sql/employee_account_audit.sql` in the Supabase SQL Editor. It creates only the account audit table and indexes; it does not modify employees, leave balances, leave applications, transactions, or existing roles.

## 2. Create Edge Function
In Supabase Dashboard > Edge Functions > Deploy a new function > Open Editor, create a function named exactly:

`employee-account-admin`

Replace the editor's starter code with `supabase/functions/employee-account-admin/index.ts`, then deploy.

## 3. Function secrets
In the function's Secrets settings, configure:

- `SUPABASE_URL` = `https://wijyelbyzbamniafiybk.supabase.co`
- `SUPABASE_ANON_KEY` = the project's anon/publishable key
- `SUPABASE_SERVICE_ROLE_KEY` = the project's service-role/secret key
- `APP_REDIRECT_URL` = the public URL of the Streamlit app, followed by `/` (configure the matching URL in Supabase Auth URL Configuration as an allowed redirect URL)

Never put the service-role key in Streamlit secrets, source control, or browser code. It must exist only in Edge Function secrets.

## 4. Streamlit URL
The application already defaults to:
`https://wijyelbyzbamniafiybk.supabase.co/functions/v1/employee-account-admin`

No extra Streamlit URL setting is required unless you want to override it. If configured, set `ACCOUNT_ADMIN_URL` to that exact URL.

## 5. Auth email delivery
Invitation and recovery emails use Supabase Auth email delivery. Confirm SMTP/email provider settings and the allowed redirect URL in Authentication settings before testing.

## 6. Test safely
First test `list_accounts` while signed in as an existing administrator or HR user. Then invite one existing active employee using a verified email. Do not invite inactive employees. Do not create employee rows or bulk-assign roles.

## Important implementation notes
- The function verifies the caller's JWT and checks `user_roles` on the server for every request.
- HR/admin can invite and view accounts. Only admin can suspend/restore or change roles.
- The default `employee` role is assigned on invitation; elevated roles require a separate admin action.
- Resend invitation requests a password/setup email for users who have not signed in. For activated accounts, use password recovery.
- Supabase Auth email delivery limits and SMTP settings apply.
