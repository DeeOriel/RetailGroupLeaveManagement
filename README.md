# RetailGroup Leave Management

Streamlit + Supabase leave-management portal for a dedicated RetailGroup deployment.

## Included
- `app.py`: image-led sidebar navigation (no radio navigation), compact sign-in experience, employee dashboard, leave requests, application history, balances, HR review, manager approval, VIP/SABRE capture and administration screens.
- `sql/001_initial_schema.sql`: initial PostgreSQL schema, workflow guard and starter RLS policies.
- `RetailGroup_Employee_Import_Template.xlsx`: employee import workbook template.

## Setup
1. Create a dedicated Supabase project for RetailGroup. Do not use the WeatherDine Supabase project.
2. Run `sql/001_initial_schema.sql` in the Supabase SQL Editor.
3. Create the first admin user in Supabase Authentication and assign the admin role using the SQL comment at the bottom of the migration.
4. Configure `SUPABASE_URL` and `SUPABASE_ANON_KEY` as Streamlit secrets or Render environment variables.
5. Install dependencies: `pip install -r requirements.txt`
6. Run locally: `streamlit run app.py`
7. Deploy to Render with start command: `streamlit run app.py --server.port $PORT --server.address 0.0.0.0`

## Workflow
Employee submits → HR reviews → Approving Manager approves/declines → approved leave balance is updated → HR records VIP and SABRE dates.

## Production checks still required
This is a starter implementation, not a production-certified HR/payroll system. HR must confirm leave policy rules, accrual, weekends/public holidays, carry-over, negative balances, half-days, maternity rules and the meaning of the 1000hrs notification in the source form. The current app counts weekdays only and does not yet exclude configured public holidays. Review and test Supabase RLS policies using separate employee, HR, manager and administrator accounts before loading real employee data. Manager access should be restricted to assigned teams. Keep the Supabase service-role key out of the client app and all employee-facing code.
