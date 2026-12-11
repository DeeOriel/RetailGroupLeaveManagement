
import { createClient } from "https://esm.sh/@supabase/supabase-js@2";

const SUPABASE_URL = Deno.env.get("SUPABASE_URL")!;
const SUPABASE_ANON_KEY = Deno.env.get("SUPABASE_ANON_KEY")!;
const APP_SITE_URL = Deno.env.get("APP_SITE_URL") || "";

const html = `<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>RetailGroup | Set Your Password</title>
<style>
body {
  margin: 0;
  font-family: Arial, sans-serif;
  background: #f3f6fb;
  color: #172b4d;
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 100vh;
}
.container {
  background: white;
  padding: 36px;
  border-radius: 14px;
  width: min(420px, calc(100% - 64px));
  box-shadow: 0 8px 30px rgba(0,0,0,.08);
}
h1 { margin-top: 0; font-size: 25px; }
p { color: #64748b; line-height: 1.5; }
input {
  box-sizing: border-box;
  width: 100%;
  padding: 13px;
  margin: 8px 0 16px;
  border: 1px solid #cbd5e1;
  border-radius: 7px;
}
button {
  width: 100%;
  padding: 14px;
  background: #123b67;
  color: white;
  border: 0;
  border-radius: 7px;
  cursor: pointer;
  font-weight: bold;
}
button:disabled { opacity: .6; cursor: wait; }
#message { margin-top: 16px; font-size: 14px; }
</style>
</head>
<body>
<div class="container">
<h1>Welcome to RetailGroup</h1>
<p>Set your password to activate your employee account.</p>
<form id="passwordForm">
<label for="password">New password</label>
<input id="password" type="password" minlength="8" required autocomplete="new-password">
<label for="confirmPassword">Confirm password</label>
<input id="confirmPassword" type="password" minlength="8" required autocomplete="new-password">
<button id="submitButton" type="submit">Set Password</button>
</form>
<div id="message" role="status"></div>
</div>
<script type="module">
import { createClient } from "https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2/+esm";

const supabase = createClient(
  "${SUPABASE_URL}",
  "${SUPABASE_ANON_KEY}"
);

const message = document.getElementById("message");
const form = document.getElementById("passwordForm");
const button = document.getElementById("submitButton");

async function initialise() {
  const hash = new URLSearchParams(window.location.hash.slice(1));
  const accessToken = hash.get("access_token");
  const refreshToken = hash.get("refresh_token");

  if (accessToken && refreshToken) {
    const { error } = await supabase.auth.setSession({
      access_token: accessToken,
      refresh_token: refreshToken
    });

    if (error) {
      message.textContent = "Your invitation could not be verified. Please request a new invitation.";
      return;
    }

    history.replaceState(null, "", window.location.pathname);
    return;
  }

  const { data } = await supabase.auth.getSession();

  if (!data.session) {
    message.textContent = "No valid invitation session was found. Please open the latest invitation email.";
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();

  const password = document.getElementById("password").value;
  const confirmPassword = document.getElementById("confirmPassword").value;

  if (password.length < 8) {
    message.textContent = "Your password must contain at least 8 characters.";
    return;
  }

  if (password !== confirmPassword) {
    message.textContent = "The passwords do not match.";
    return;
  }

  button.disabled = true;
  button.textContent = "Saving password...";
  message.textContent = "";

  const { error } = await supabase.auth.updateUser({ password });

  if (error) {
    message.textContent = error.message;
    button.disabled = false;
    button.textContent = "Set Password";
    return;
  }

  message.textContent = "Password saved successfully. Redirecting to RetailGroup...";

  if ("${APP_SITE_URL}") {
    setTimeout(() => {
      window.location.href = "${APP_SITE_URL}";
    }, 1800);
  }
});

initialise();
</script>
</body>
</html>`;

Deno.serve(async (req: Request) => {
  if (req.method !== "GET") {
    return new Response("Method not allowed", { status: 405 });
  }

  if (!SUPABASE_URL || !SUPABASE_ANON_KEY) {
    return new Response("Authentication configuration is missing.", { status: 500 });
  }

  return new Response(html, {
    headers: {
      "Content-Type": "text/html; charset=utf-8",
      "Cache-Control": "no-store",
      "X-Content-Type-Options": "nosniff",
      "Referrer-Policy": "no-referrer"
    }
  });
});
