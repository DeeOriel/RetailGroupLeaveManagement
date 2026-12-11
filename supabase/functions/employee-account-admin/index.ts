import { createClient } from "https://esm.sh/@supabase/supabase-js@2";

const corsHeaders = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Headers": "authorization, x-client-info, apikey, content-type",
  "Access-Control-Allow-Methods": "POST, OPTIONS",
};
const json = (body: unknown, status = 200) => new Response(JSON.stringify(body), {
  status, headers: { ...corsHeaders, "Content-Type": "application/json" },
});

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: corsHeaders });
  if (req.method !== "POST") return json({ error: "Method not allowed" }, 405);

  try {
    const url = Deno.env.get("SUPABASE_URL")!;
    const anonKey = Deno.env.get("SUPABASE_ANON_KEY")!;
    const serviceKey = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!;
    if (!url || !anonKey || !serviceKey) throw new Error("Account service secrets are not configured.");

    const authHeader = req.headers.get("Authorization") ?? "";
    const jwt = authHeader.replace(/^Bearer\s+/i, "");
    if (!jwt) return json({ error: "Sign-in is required." }, 401);

    const userClient = createClient(url, anonKey, { global: { headers: { Authorization: `Bearer ${jwt}` } } });
    const { data: userData, error: userError } = await userClient.auth.getUser(jwt);
    if (userError || !userData.user) return json({ error: "Your session is invalid or expired. Please sign in again." }, 401);
    const actor = userData.user;

    const admin = createClient(url, serviceKey, { auth: { autoRefreshToken: false, persistSession: false } });
    const { data: actorRoles, error: roleReadError } = await admin.from("user_roles").select("role").eq("user_id", actor.id);
    if (roleReadError) throw roleReadError;
    const roles = new Set((actorRoles ?? []).map((r: { role: string }) => r.role));
    const isAdmin = roles.has("admin");
    const isHR = roles.has("hr");
    if (!isAdmin && !isHR) return json({ error: "HR or administrator access is required." }, 403);

    const body = await req.json();
    const action = String(body.action ?? "");
    const employeeId = body.employee_id ? String(body.employee_id) : null;
    const appRedirect = Deno.env.get("APP_REDIRECT_URL") || undefined;

    async function audit(actionName: string, empId: string | null, details: Record<string, unknown> = {}) {
      const { error } = await admin.from("employee_account_audit_logs").insert({
        actor_user_id: actor.id, actor_email: actor.email ?? null,
        employee_id: empId, action: actionName, details,
      });
      if (error) throw error;
    }
    async function getEmployee(id: string) {
      const { data, error } = await admin.from("employees")
        .select("id,employee_number,first_name,last_name,email,employment_status,auth_user_id")
        .eq("id", id).single();
      if (error) throw error;
      return data;
    }

    if (action === "invite") {
      if (!employeeId) return json({ error: "Employee selection is required." }, 400);
      const employee = await getEmployee(employeeId);
      if (employee.employment_status !== "active") return json({ error: "Only active employees can be invited." }, 400);
      if (employee.auth_user_id) return json({ error: "This employee is already linked to a login account." }, 409);
      const email = String(body.email ?? "").trim().toLowerCase();
      if (!/^\S+@\S+\.\S+$/.test(email)) return json({ error: "A valid invitation email is required." }, 400);
      const { data: invited, error: inviteError } = await admin.auth.admin.inviteUserByEmail(email, {
        redirectTo: appRedirect,
        data: { employee_id: employee.id, employee_number: employee.employee_number },
      });
      if (inviteError) throw inviteError;
      if (!invited.user) throw new Error("Supabase did not return the invited user.");
      const { error: updateError } = await admin.from("employees").update({ auth_user_id: invited.user.id, email }).eq("id", employee.id);
      if (updateError) {
        await admin.auth.admin.deleteUser(invited.user.id);
        throw updateError;
      }
      const { error: baseRoleError } = await admin.from("user_roles").upsert({ user_id: invited.user.id, role: "employee" }, { onConflict: "user_id,role", ignoreDuplicates: true });
      if (baseRoleError) throw baseRoleError;
      await audit("invite", employee.id, { email });
      return json({ message: `Invitation sent to ${email}.` });
    }

    if (action === "list_accounts") {
      const { data: employees, error: empError } = await admin.from("employees")
        .select("id,employee_number,first_name,last_name,email,employment_status,auth_user_id")
        .not("auth_user_id", "is", null).order("last_name");
      if (empError) throw empError;
      const { data: roleRows, error: rolesError } = await admin.from("user_roles").select("user_id,role");
      if (rolesError) throw rolesError;
      const roleMap = new Map<string, string[]>();
      for (const r of roleRows ?? []) roleMap.set(r.user_id, [...(roleMap.get(r.user_id) ?? []), r.role]);
      const { data: usersData, error: usersError } = await admin.auth.admin.listUsers({ page: 1, perPage: 1000 });
      if (usersError) throw usersError;
      const userMap = new Map((usersData.users ?? []).map((u) => [u.id, u]));
      const accounts = (employees ?? []).map((e) => {
        const u = userMap.get(e.auth_user_id);
        const banned = !!u?.banned_until && new Date(u.banned_until).getTime() > Date.now();
        const pending = !!u?.invited_at && !u?.last_sign_in_at;
        return {
          employee_id: e.id, employee_number: e.employee_number,
          employee_name: `${e.first_name} ${e.last_name}`, email: u?.email ?? e.email,
          employment_status: e.employment_status, auth_user_id: e.auth_user_id,
          account_status: !u ? "Auth user unavailable" : banned ? "Suspended" : pending ? "Invitation pending" : "Active",
          last_sign_in_at: u?.last_sign_in_at ?? null, roles: roleMap.get(e.auth_user_id) ?? [],
        };
      });
      return json({ accounts });
    }

    if (["resend_invitation", "password_recovery", "suspend", "restore", "role_update"].includes(action)) {
      if (!employeeId) return json({ error: "Employee selection is required." }, 400);
      const employee = await getEmployee(employeeId);
      if (!employee.auth_user_id) return json({ error: "This employee has no linked login account." }, 404);
      const { data: authUser, error: authUserError } = await admin.auth.admin.getUserById(employee.auth_user_id);
      if (authUserError || !authUser.user) throw authUserError ?? new Error("Linked Auth user was not found.");

      if (action === "resend_invitation") {
        if (authUser.user.last_sign_in_at) return json({ error: "This employee has already activated their account. Use password recovery instead." }, 409);
        const { error } = await admin.auth.resetPasswordForEmail(authUser.user.email!, { redirectTo: appRedirect });
        if (error) throw error;
        await audit("resend_invitation", employee.id, { email: authUser.user.email });
        return json({ message: "Account setup email requested. Check your Supabase email delivery settings." });
      }
      if (action === "password_recovery") {
        const { error } = await admin.auth.resetPasswordForEmail(authUser.user.email!, { redirectTo: appRedirect });
        if (error) throw error;
        await audit("password_recovery", employee.id, { email: authUser.user.email });
        return json({ message: "Password recovery email requested." });
      }
      if (action === "suspend" || action === "restore") {
        if (!isAdmin) return json({ error: "Only administrators can suspend or restore accounts." }, 403);
        const ban_duration = action === "suspend" ? "876000h" : "none";
        const { error } = await admin.auth.admin.updateUserById(employee.auth_user_id, { ban_duration });
        if (error) throw error;
        await audit(action, employee.id);
        return json({ message: action === "suspend" ? "Account access suspended." : "Account access restored." });
      }
      if (action === "role_update") {
        if (!isAdmin) return json({ error: "Only administrators can change roles." }, 403);
        const role = String(body.role ?? "");
        const operation = String(body.operation ?? "");
        if (!["employee", "manager", "hr", "admin"].includes(role) || !["assign", "remove"].includes(operation)) {
          return json({ error: "Invalid role operation." }, 400);
        }
        if (operation === "assign") {
          const { error } = await admin.from("user_roles").upsert({ user_id: employee.auth_user_id, role }, { onConflict: "user_id,role", ignoreDuplicates: true });
          if (error) throw error;
        } else {
          if (employee.auth_user_id === actor.id && role === "admin") return json({ error: "You cannot remove your own administrator role." }, 400);
          const { error } = await admin.from("user_roles").delete().eq("user_id", employee.auth_user_id).eq("role", role);
          if (error) throw error;
        }
        await audit("role_update", employee.id, { role, operation });
        return json({ message: `Role ${role} ${operation === "assign" ? "assigned" : "removed"}.` });
      }
    }

    if (action === "audit_history") {
      const { data, error } = await admin.from("employee_account_audit_logs")
        .select("id,created_at,action,employee_id,actor_user_id,actor_email,details,employees(first_name,last_name,employee_number)")
        .order("created_at", { ascending: false }).limit(500);
      if (error) throw error;
      const events = (data ?? []).map((r: any) => ({
        ...r, employee_name: r.employees ? `${r.employees.first_name} ${r.employees.last_name} (${r.employees.employee_number})` : null,
      }));
      return json({ events });
    }
    return json({ error: "Unsupported account-management action." }, 400);
  } catch (error) {
    console.error("employee-account-admin error", error);
    return json({ error: error instanceof Error ? error.message : "Unexpected account service error." }, 500);
  }
});
