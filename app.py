import streamlit as st
from supabase import create_client, Client
from datetime import date, timedelta
import pandas as pd
import os
import requests
import calendar as month_calendar

st.set_page_config(page_title="RetailGroup Leave Management", page_icon="📅", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
:root{--navy:#102746;--blue:#1268df;--ink:#14243a;--bg:#f3f6fb;--line:#dce4ef}
.stApp{background:var(--bg);color:var(--ink);font-family:'DM Sans',sans-serif}
section[data-testid="stSidebar"]{background:linear-gradient(180deg,#102746,#0d2340)!important;min-width:234px!important;max-width:234px!important;width:234px!important}
section[data-testid="stSidebar"] *{color:#f7fbff}
button[data-testid="stSidebarCollapseButton"],button[data-testid="collapsedControl"]{display:none!important}
section[data-testid="stSidebar"] .block-container{padding-top:1.1rem}
section[data-testid="stSidebar"] [data-testid="stButton"] button{width:100%;text-align:left;justify-content:flex-start;border:1px solid transparent;background:transparent;color:#f7fbff;border-radius:10px;padding:.55rem .72rem;font-weight:600;min-height:43px}
section[data-testid="stSidebar"] [data-testid="stButton"] button:hover{background:rgba(255,255,255,.12)}
.block-container{max-width:1600px;padding:1rem 1.1rem 2rem}
h1,h2,h3{color:var(--navy)!important;font-family:'Manrope',sans-serif!important;font-weight:800!important;letter-spacing:-.025em}
[data-testid="stMetric"]{background:#fff;border:1px solid var(--line);border-radius:12px;padding:15px 17px}
.stButton>button,.stFormSubmitButton>button{background:var(--blue);color:white;border:0;border-radius:9px;padding:.55rem 1rem;font-weight:700;min-height:42px}
.stButton>button:hover,.stFormSubmitButton>button:hover{background:#0d56bd;color:white}
.stTextInput input,.stTextArea textarea,.stDateInput input,[data-baseweb="select"]{border-radius:8px!important}
.stTextInput input,.stDateInput input{min-height:42px}
[data-testid="stDataFrame"]{border:1px solid var(--line);border-radius:10px;overflow:hidden}
[data-testid="stVerticalBlockBorderWrapper"]{background:#fff;border:1px solid var(--line);border-radius:13px;box-shadow:0 3px 13px rgba(16,39,70,.045)}
.sidebar-brand{font-family:'Manrope',sans-serif;font-size:1.22rem;font-weight:800;letter-spacing:.04em;color:#fff;padding:.4rem .55rem .1rem}
.sidebar-sub{color:#b9c9d8!important;font-size:.7rem;letter-spacing:.08em;padding:0 .55rem}
.sidebar-user{color:#c5d4e4!important;font-size:.75rem;padding:.3rem .55rem .8rem}
.top-heading{background:#fff;border-bottom:1px solid #e4eaf2;padding:.15rem .1rem .65rem;margin-bottom:.8rem}
.top-heading h1{font-size:1.55rem!important;margin:0!important}
.top-heading p{margin:0;color:#233650;font-size:.98rem}
.hero-banner{min-height:118px;border-radius:12px;background-size:cover;background-position:center 52%;display:flex;flex-direction:column;justify-content:center;padding:20px 30px;color:white;box-shadow:0 4px 14px rgba(16,39,70,.10);margin-bottom:15px}
.hero-banner h2{color:#fff!important;font-size:2rem!important;margin:0!important}
.hero-banner p{color:#fff!important;margin:0;font-size:1.05rem}
.section-card{background:white;border:1px solid var(--line);border-radius:12px;padding:16px 18px;box-shadow:0 3px 12px rgba(16,39,70,.04)}
.section-title{color:#102746;font-family:'Manrope',sans-serif;font-size:1.08rem;font-weight:800;margin-bottom:14px}
.metric-label{color:#172b46;font-size:.9rem;font-weight:600}
.metric-value{color:#101827;font-family:'Manrope',sans-serif;font-size:1.35rem;font-weight:800}
.workflow{display:flex;align-items:center;justify-content:space-between;gap:6px;background:#f1f5ff;border-radius:10px;padding:14px 12px;text-align:center}
.workflow-step{flex:1;color:#132b4a;font-size:.8rem;line-height:1.35}
.workflow-num{display:inline-flex;width:30px;height:30px;border-radius:50%;align-items:center;justify-content:center;background:#1769df;color:#fff;font-weight:800;font-size:1rem;margin-bottom:7px}
.workflow-arrow{color:#657994;font-size:1.2rem}
.status-pill{display:inline-block;border-radius:20px;padding:4px 10px;font-size:.75rem;font-weight:700;background:#e3efff;color:#1354a2}
.status-approved{background:#d8f4e8;color:#087347}
@media(max-width:800px){.block-container{padding:.7rem .65rem 1.5rem}.hero-banner h2{font-size:1.5rem!important}.workflow{flex-wrap:wrap}.workflow-arrow{display:none}}

/* Professional sign-in page */
.login-page-spacer{height:4vh}
.login-eyebrow{font-family:'DM Sans',sans-serif!important;font-size:.72rem!important;font-weight:700!important;letter-spacing:.16em!important;text-transform:uppercase!important;color:#16834b!important;text-align:center!important;margin:1.05rem 0 .45rem!important}
.login-title{font-family:'Manrope',sans-serif!important;font-size:2rem!important;line-height:1.18!important;font-weight:800!important;letter-spacing:-.045em!important;color:#102746!important;text-align:center!important;margin:0 0 .55rem!important}
.login-copy{font-family:'DM Sans',sans-serif!important;font-size:.94rem!important;line-height:1.55!important;font-weight:400!important;color:#637187!important;text-align:center!important;margin:0 auto 1.45rem!important;max-width:360px!important}
.login-logo-row{display:flex;justify-content:center;align-items:center;width:100%;padding:.2rem 0 .1rem}
.login-footer{font-family:'DM Sans',sans-serif!important;font-size:.76rem!important;line-height:1.5!important;color:#8491a3!important;text-align:center!important;margin:1.35rem 0 .2rem!important}
[data-testid="stVerticalBlockBorderWrapper"]:has(.login-eyebrow){max-width:470px!important;margin:0 auto!important;background:#fff!important;border:1px solid #e3eaf2!important;border-radius:20px!important;box-shadow:0 18px 55px rgba(16,39,70,.10)!important;padding:1.1rem 1.5rem 1.2rem!important}
[data-testid="stVerticalBlockBorderWrapper"]:has(.login-eyebrow) [data-testid="stTextInput"]{margin-bottom:.9rem!important}
[data-testid="stVerticalBlockBorderWrapper"]:has(.login-eyebrow) [data-testid="stWidgetLabel"] p{font-family:'DM Sans',sans-serif!important;font-size:.83rem!important;font-weight:700!important;color:#263b56!important;letter-spacing:.01em!important;margin-bottom:.38rem!important}
[data-testid="stVerticalBlockBorderWrapper"]:has(.login-eyebrow) .stTextInput input{height:48px!important;border:1px solid #d9e2ed!important;border-radius:10px!important;background:#fbfcfe!important;padding:0 14px!important;font-family:'DM Sans',sans-serif!important;font-size:.92rem!important;color:#172b46!important;box-shadow:none!important}
[data-testid="stVerticalBlockBorderWrapper"]:has(.login-eyebrow) .stTextInput input:focus{border-color:#1769df!important;box-shadow:0 0 0 3px rgba(23,105,223,.10)!important}
[data-testid="stVerticalBlockBorderWrapper"]:has(.login-eyebrow) .stFormSubmitButton button{height:49px!important;margin-top:.35rem!important;border-radius:10px!important;background:linear-gradient(100deg,#1268df,#0d55b8)!important;font-family:'DM Sans',sans-serif!important;font-size:.94rem!important;font-weight:700!important;letter-spacing:.01em!important;box-shadow:0 5px 12px rgba(18,104,223,.18)!important}
[data-testid="stVerticalBlockBorderWrapper"]:has(.login-eyebrow) .stFormSubmitButton button:hover{background:#0d55b8!important;transform:translateY(-1px)!important}
@media(max-width:800px){
 .login-title{font-size:1.7rem!important}
 [data-testid="stVerticalBlockBorderWrapper"]:has(.login-eyebrow){padding:.9rem 1rem 1rem!important;border-radius:16px!important}
}

</style>
""",unsafe_allow_html=True)

url = st.secrets.get("SUPABASE_URL", os.getenv("SUPABASE_URL", ""))
key = st.secrets.get("SUPABASE_ANON_KEY", os.getenv("SUPABASE_ANON_KEY", ""))
if not url or not key:
    st.title("RetailGroup Leave Management")
    st.warning("Configure SUPABASE_URL and SUPABASE_ANON_KEY in Streamlit secrets or Render environment variables.")
    st.stop()

supabase: Client = create_client(url, key)

ACCOUNT_ADMIN_URL = st.secrets.get(
    "ACCOUNT_ADMIN_URL", os.getenv("ACCOUNT_ADMIN_URL", f"{url.rstrip('/')}/functions/v1/employee-account-admin")
)

def account_admin_request(action, payload=None):
    """Call the protected Edge Function using the signed-in user's JWT."""
    active_session = st.session_state.session
    response = requests.post(
        ACCOUNT_ADMIN_URL,
        headers={
            "Authorization": f"Bearer {active_session.access_token}",
            "apikey": key,
            "Content-Type": "application/json",
        },
        json={"action": action, **(payload or {})},
        timeout=30,
    )
    try:
        body = response.json()
    except ValueError:
        body = {"error": response.text[:500]}
    if not response.ok:
        raise RuntimeError(body.get("error") or f"Account service returned HTTP {response.status_code}.")
    return body

def current_role(user_id):
    rows = supabase.table("user_roles").select("role").eq("user_id", user_id).execute().data or []
    assigned = {row.get("role") for row in rows}
    # Resolve multi-role accounts consistently, favouring operational privileges.
    for candidate in ("admin", "hr", "manager", "employee"):
        if candidate in assigned:
            return candidate
    return "employee"

def employee_record(user_id):
    rows = supabase.table("employees").select("*").eq("auth_user_id", user_id).limit(1).execute().data
    return rows[0] if rows else None


def required_leave_document(leave_name):
    """Return the required attachment label for the selected leave type."""
    name = (leave_name or "").strip().lower()
    if "sick" in name:
        return "Sick Leave Form"
    if "annual" in name:
        return "Handover Form"
    return None


def upload_leave_document(application_id, uploaded_file, user_id, document_label):
    """Upload a leave supporting document to private storage and register metadata."""
    allowed_types = {"application/pdf", "image/jpeg", "image/png"}
    if uploaded_file is None:
        raise ValueError(f"Please attach the required {document_label}.")
    if uploaded_file.type not in allowed_types:
        raise ValueError("Only PDF, JPG or PNG documents are accepted.")
    content = uploaded_file.getvalue()
    if not content or len(content) > 10 * 1024 * 1024:
        raise ValueError(f"The {document_label} must be non-empty and no larger than 10 MB.")
    safe_name = os.path.basename(uploaded_file.name).replace("\\", "_").replace("/", "_")
    storage_path = f"{user_id}/{application_id}/{safe_name}"
    supabase.storage.from_("leave-documents").upload(
        storage_path, content,
        file_options={"content-type": uploaded_file.type, "upsert": "false"}
    )
    supabase.table("leave_documents").insert({
        "application_id": application_id,
        "storage_path": storage_path,
        "file_name": safe_name,
        "uploaded_by": user_id
    }).execute()
    return storage_path


def show_application_documents(application_id):
    docs = supabase.table("leave_documents").select("file_name,storage_path,uploaded_at").eq("application_id", application_id).order("uploaded_at", desc=True).execute().data or []
    if not docs:
        st.warning("No supporting document is recorded for this application.")
        return
    for doc in docs:
        try:
            signed = supabase.storage.from_("leave-documents").create_signed_url(doc["storage_path"], 300)
            signed_url = signed.get("signedURL") or signed.get("signedUrl")
            if signed_url:
                st.link_button(f"View supporting document · {doc['file_name']}", signed_url)
            else:
                st.caption(doc["file_name"])
        except Exception as exc:
            st.caption(f"{doc['file_name']} · Could not create document link: {exc}")


if "session" not in st.session_state:
    st.session_state.session = None

if not st.session_state.session:
    st.markdown("<div class='login-page-spacer'></div>", unsafe_allow_html=True)
    left, center, right = st.columns([1, 1.35, 1])
    with center:
        with st.container(border=True):
            logo_path = os.path.join(os.path.dirname(__file__), "assets", "retailgroup_logo.png")
            if os.path.exists(logo_path):
                st.markdown("<div class='login-logo-row'>", unsafe_allow_html=True)
                logo_left, logo_center, logo_right = st.columns([1, 2, 1])
                with logo_center:
                    st.image(logo_path, width=280)
                st.markdown("</div>", unsafe_allow_html=True)
            else:
                st.warning("RetailGroup logo file is missing. Please ensure assets/retailgroup_logo.png is included.")

            st.markdown("""<div class="login-eyebrow">People Services</div>
              <p class="login-title">Welcome back</p>
              <p class="login-copy">Sign in to securely access your employee leave management portal.</p>""", unsafe_allow_html=True)
            with st.form("login", border=False):
                email = st.text_input("Company email", placeholder="name@retailgroup.co.bw")
                password = st.text_input("Password", type="password", placeholder="Enter your password")
                submitted = st.form_submit_button("Sign in securely", use_container_width=True)
            st.markdown("<div class='login-footer'>Authorised RetailGroup personnel only</div>", unsafe_allow_html=True)
    if submitted:
        if not email.strip() or not password:
            st.error("Enter your company email and password to continue.")
        else:
            try:
                result = supabase.auth.sign_in_with_password({
                    "email": email.strip().lower(),
                    "password": password
                })
                st.session_state.session = result.session
                st.rerun()
            except Exception:
                st.error("Sign-in unsuccessful. Check your details or contact your administrator.")
    st.stop()

# Restore the authenticated Supabase session on every Streamlit rerun
session = st.session_state.session

try:
    auth_response = supabase.auth.set_session(
        session.access_token,
        session.refresh_token
    )

    if getattr(auth_response, "session", None):
        st.session_state.session = auth_response.session
        session = auth_response.session

except Exception:
    st.session_state.session = None
    st.warning("Your session has expired. Please sign in again.")
    st.rerun()

user = session.user

session = st.session_state.session
user = session.user
role = current_role(user.id)
employee = employee_record(user.id)

# Presentation-only name: the linked Supabase employee record is read, not modified.
display_name = (
    f"{employee.get('first_name', '')} {employee.get('last_name', '')}".strip()
    if employee else ""
) or "Dee Chingabe"

# Image-led sidebar navigation (no radio controls).
nav_items = [
    ("Dashboard", "🏠", ["employee", "hr", "manager", "admin"]),
    ("Apply for Leave", "🗓️", ["employee", "hr", "manager", "admin"]),
    ("My Applications", "📄", ["employee", "hr", "manager", "admin"]),
    ("Leave Balance", "⚖️", ["employee", "hr", "manager", "admin"]),
    ("HR Review", "📋", ["hr", "admin"]),
    ("Manager Approval", "☑️", ["manager", "admin"]),
    ("Reports", "📊", ["hr", "manager", "admin"]),
    ("HR Executive Dashboard", "📈", ["hr", "admin"]),
    ("Workforce Availability", "🗓️", ["hr", "admin", "manager"]),
    ("VIP / SABRE", "🗄️", ["hr", "admin"]),
    ("Employee Management", "👥", ["hr", "admin"]),
    ("Employee Accounts", "🔐", ["hr", "admin"]),
    ("Manage Leave Balances", "⚖️", ["hr", "admin"]),
    ("Administration", "⚙️", ["admin"]),
]
allowed_pages = [name for name, _, roles in nav_items if role in roles]
if "active_page" not in st.session_state or st.session_state.active_page not in allowed_pages:
    st.session_state.active_page = "Dashboard"
with st.sidebar:
    st.markdown("<div class='sidebar-brand'>RETAILGROUP</div><div class='sidebar-sub'>LEAVE MANAGEMENT</div>", unsafe_allow_html=True)
    st.markdown("<div style='height:1px;background:rgba(255,255,255,.20);margin:1.05rem 0 .8rem'></div>", unsafe_allow_html=True)
    st.markdown(f"<div class='sidebar-user'>{display_name} · {role.title()}</div>", unsafe_allow_html=True)
    for name, glyph, roles in nav_items:
        if role not in roles:
            continue
        c1,c2=st.columns([.19,.81],gap="small")
        with c1:
            st.markdown(f"<div style='font-size:1.25rem;text-align:center;padding-top:.45rem'>{glyph}</div>",unsafe_allow_html=True)
        with c2:
            if st.button(name,key=f"nav_{name}",use_container_width=True,type="primary" if st.session_state.active_page==name else "secondary"):
                st.session_state.active_page=name
                st.rerun()
    st.markdown("<div style='height:1px;background:rgba(255,255,255,.20);margin:1.1rem 0'></div>",unsafe_allow_html=True)
    c1,c2=st.columns([.19,.81],gap="small")
    with c1: st.markdown("<div style='font-size:1.25rem;text-align:center;padding-top:.45rem'>↪</div>",unsafe_allow_html=True)
    with c2:
        if st.button("Logout",key="sign_out",use_container_width=True):
            try: supabase.auth.sign_out()
            finally:
                st.session_state.session=None
                st.session_state.pop("active_page",None)
                st.rerun()
page = st.session_state.active_page


if not employee:
    st.warning("Your login is not yet linked to an employee record. Please contact HR.")
    st.stop()

if page == "Dashboard":
    import base64
    banner_path = os.path.join(os.path.dirname(__file__), "assets", "dashboard_beach_banner.jpg")
    try:
        with open(banner_path, "rb") as f:
            banner_b64 = base64.b64encode(f.read()).decode("ascii")
        banner_style = f"background-image:linear-gradient(90deg,rgba(13,48,88,.72),rgba(13,48,88,.05)),url(data:image/jpeg;base64,{banner_b64})"
    except OSError:
        banner_style = "background:linear-gradient(100deg,#174d83,#6ba6d0)"
    st.markdown(f"<div class='top-heading'><h1>RetailGroup Leave Management</h1><p>Manage your leave with ease</p></div><div class='hero-banner' style='{banner_style}'><h2>Welcome, {display_name}!</h2><p>Here's your leave overview</p></div>",unsafe_allow_html=True)

    balances = supabase.table("leave_balances").select("*, leave_types(name)").eq("employee_id",employee["id"]).execute().data or []
    balance_by_name={}
    for item in balances:
        label=(item.get("leave_types") or {}).get("name","Leave")
        balance_by_name[label.lower()]=float(item.get("opening_days") or 0)+float(item.get("accrued_days") or 0)+float(item.get("adjustment_days") or 0)-float(item.get("used_days") or 0)
    annual=next((v for k,v in balance_by_name.items() if "annual" in k),0.0)
    sick=next((v for k,v in balance_by_name.items() if "sick" in k),0.0)
    available=sum(balance_by_name.values())
    pending=supabase.table("leave_applications").select("id",count="exact").eq("employee_id",employee["id"]).in_("status",["submitted","hr_review","manager_pending"]).execute().count or 0
    metrics=[("🗓️","Annual Leave Balance",f"{annual:.1f} days","#1672e8"),("✚","Sick Leave Balance",f"{sick:.1f} days","#13a66b"),("👥","Available Leave Days",f"{available:.1f} days","#8b4be5"),("▦","Pending Applications",str(pending),"#f39a24")]
    metric_cols=st.columns(4,gap="small")
    for col,(icon,label,value,color) in zip(metric_cols,metrics):
        with col:
            st.markdown(f"<div class='section-card' style='display:flex;align-items:center;gap:14px;min-height:94px;padding:14px'><div style='width:52px;height:52px;min-width:52px;border-radius:11px;background:{color};display:flex;align-items:center;justify-content:center;color:white;font-size:1.55rem;font-weight:800'>{icon}</div><div><div class='metric-label'>{label}</div><div class='metric-value'>{value}</div></div></div>",unsafe_allow_html=True)

    st.markdown("<div style='height:14px'></div>",unsafe_allow_html=True)
    left,right=st.columns([1.55,1],gap="small")
    with left:
        with st.container(border=True):
            st.markdown("<div class='section-title'>✎ &nbsp; Apply for Leave</div>",unsafe_allow_html=True)
            types=supabase.table("leave_types").select("id,name").eq("active",True).order("name").execute().data or []
            if not types: st.info("No active leave types are currently configured. Please contact HR.")
            else:
                leave_name=st.selectbox("Leave Type",[x["name"] for x in types], key="dashboard_leave_type")
                required_doc = required_leave_document(leave_name)
                with st.form("dashboard_leave_request",border=False):
                    c_from,c_to=st.columns(2)
                    with c_from: start=st.date_input("From Date",value=date.today()+timedelta(days=1))
                    with c_to: end=st.date_input("To Date",value=date.today()+timedelta(days=1))
                    days=sum(1 for d in pd.date_range(start,end) if d.weekday()<5) if end>=start else 0
                    st.text_input("Total Number of Days",value=f"{days} days",disabled=True)
                    reason=st.text_area("Reason for Leave",placeholder="Please provide a brief reason...",height=78)
                    contact=st.text_input("Contact while on leave",placeholder="Phone number or alternative contact")
                    document_label = required_doc or "Supporting Document (optional)"
                    leave_file=st.file_uploader(f"Attach {document_label}" + (" (required)" if required_doc else " (optional)"), type=["pdf","jpg","jpeg","png"], key="dashboard_leave_document")
                    st.caption("PDF, JPG or PNG · Maximum 10 MB")
                    st.info(f"You have {annual:.1f} days of annual leave available.")
                    submit_leave=st.form_submit_button("➤  Submit Application",use_container_width=True)
                if submit_leave:
                    if end<start: st.error("The end date cannot be before the start date.")
                    elif days<=0: st.error("The selected period contains no working days.")
                    elif not reason.strip(): st.error("Please provide a reason for your leave.")
                    elif required_doc and leave_file is None: st.error(f"Please attach the completed {required_doc} before submitting.")
                    else:
                        leave_id=next(x["id"] for x in types if x["name"]==leave_name)
                        ref_no="RG-"+date.today().strftime("%Y%m%d")+"-"+str(pd.Timestamp.now().value)[-6:]
                        try:
                            created = supabase.table("leave_applications").insert({"reference_number":ref_no,"employee_id":employee["id"],"leave_type_id":leave_id,"start_date":str(start),"end_date":str(end),"total_days":days,"out_of_office_contact":contact,"reason":reason.strip(),"status":"submitted"}).execute()
                            application_id = created.data[0]["id"]
                            if leave_file is not None:
                                upload_leave_document(application_id, leave_file, user.id, document_label)
                            st.success(f"Application and required documents submitted successfully. Reference: {ref_no}")
                            st.rerun()
                        except Exception as exc: st.error(f"Application/document submission encountered a problem: {exc}. If an application reference was created, contact HR before submitting again.")
    with right:
        with st.container(border=True):
            st.markdown("<div class='section-title'>◷ &nbsp; My Applications</div>",unsafe_allow_html=True)
            recent=supabase.table("leave_applications").select("reference_number,start_date,end_date,total_days,status,leave_types(name)").eq("employee_id",employee["id"]).order("submitted_at",desc=True).limit(5).execute().data or []
            if recent:
                table_rows=""
                for row in recent:
                    status=str(row.get("status","submitted")).replace("_"," ").title()
                    css_status="status-approved" if status.lower()=="approved" else ""
                    leave_type=(row.get("leave_types") or {}).get("name","Leave")
                    period=f"{pd.to_datetime(row['start_date']).strftime('%d %b')} – {pd.to_datetime(row['end_date']).strftime('%d %b %Y')}"
                    table_rows+=f"<tr><td>{pd.to_datetime(row['start_date']).strftime('%d %b %Y')}</td><td>{leave_type}</td><td>{period}</td><td><span class='status-pill {css_status}'>{status}</span></td></tr>"
                st.markdown(f"<div style='overflow-x:auto'><table style='width:100%;border-collapse:collapse;font-size:.78rem'><thead><tr style='background:#f1f5fb;text-align:left'><th style='padding:10px 7px'>Date</th><th>Leave Type</th><th>Period</th><th>Status</th></tr></thead><tbody>{table_rows}</tbody></table></div>",unsafe_allow_html=True)
            else: st.caption("Your submitted applications will appear here.")
            if st.button("View All applications →",key="dashboard_view_all"):
                st.session_state.active_page="My Applications"
                st.rerun()
        with st.container(border=True):
            st.markdown("<div class='section-title'>▦ &nbsp; Upcoming Leave</div>",unsafe_allow_html=True)
            upcoming=supabase.table("leave_applications").select("start_date,end_date,status,leave_types(name)").eq("employee_id",employee["id"]).eq("status","approved").gte("end_date",str(date.today())).order("start_date").limit(4).execute().data or []
            if upcoming:
                for item in upcoming:
                    typ=(item.get("leave_types") or {}).get("name","Leave")
                    period=f"{pd.to_datetime(item['start_date']).strftime('%d %b %Y')} – {pd.to_datetime(item['end_date']).strftime('%d %b %Y')}"
                    st.markdown(f"<div style='padding:9px 2px;border-bottom:1px solid #e5ebf2'><span style='color:#1769df'>●</span> &nbsp; <b>{period}</b><span style='float:right'>{typ}</span></div>",unsafe_allow_html=True)
            else: st.caption("No upcoming approved leave.")

    st.markdown("<div style='height:14px'></div>",unsafe_allow_html=True)
    wf,note=st.columns([2.1,.9],gap="small")
    with wf:
        with st.container(border=True):
            st.markdown("<div class='section-title'>▣ &nbsp; Leave Approval Workflow</div><div class='workflow'><div class='workflow-step'><span class='workflow-num'>1</span><br><b>Employee</b><br>Submits Application</div><div class='workflow-arrow'>→</div><div class='workflow-step'><span class='workflow-num'>2</span><br><b>HR</b><br>Reviews</div><div class='workflow-arrow'>→</div><div class='workflow-step'><span class='workflow-num'>3</span><br><b>Approving Manager</b><br>Approves</div><div class='workflow-arrow'>→</div><div class='workflow-step'><span class='workflow-num'>4</span><br><b>Leave Approved</b><br>Balance Updated</div><div class='workflow-arrow'>→</div><div class='workflow-step'><span class='workflow-num'>5</span><br><b>HR Records</b><br>VIP and SABRE Capture Dates</div></div>",unsafe_allow_html=True)
    with note:
        st.markdown("<div style='height:100%;min-height:132px;background:#e2f7ed;border:1px solid #9ddfc0;border-radius:12px;padding:18px;display:flex;flex-direction:column;justify-content:center'><div style='font-weight:800;color:#123d2d;font-size:1rem'>✓ &nbsp; Your application process is simple and transparent!</div><div style='color:#1e5140;font-size:.86rem;margin-top:9px'>Track your application progress in real time.</div></div>",unsafe_allow_html=True)

elif page == "Apply for Leave":
    st.subheader("Apply for Leave")
    types = supabase.table("leave_types").select("id,name").eq("active", True).order("name").execute().data
    leave_name = st.selectbox("Type of leave", [x["name"] for x in types], key="apply_page_leave_type")
    required_doc = required_leave_document(leave_name)
    with st.form("leave_request"):
        start = st.date_input("From (first day)", value=date.today() + timedelta(days=1))
        end = st.date_input("To (last day)", value=date.today() + timedelta(days=1))
        contact = st.text_input("Contacts while out of office")
        reason = st.text_area("Reason for leave")
        document_label = required_doc or "Supporting Document (optional)"
        leave_file = st.file_uploader(f"Attach {document_label}" + (" (required)" if required_doc else " (optional)"), type=["pdf", "jpg", "jpeg", "png"], key="apply_page_leave_document")
        st.caption("PDF, JPG or PNG · Maximum 10 MB")
        submit = st.form_submit_button("Submit application", use_container_width=True)
    if submit:
        if end < start:
            st.error("The end date cannot be before the start date.")
        elif not reason.strip():
            st.error("Please provide a reason for your leave.")
        elif required_doc and leave_file is None:
            st.error(f"Please attach the completed {required_doc} before submitting.")
        else:
            days = sum(1 for d in pd.date_range(start, end) if d.weekday() < 5)
            leave_id = next(x["id"] for x in types if x["name"] == leave_name)
            ref = "RG-" + date.today().strftime("%Y%m%d") + "-" + str(pd.Timestamp.now().value)[-6:]
            try:
                created = supabase.table("leave_applications").insert({
                    "reference_number": ref, "employee_id": employee["id"], "leave_type_id": leave_id,
                    "start_date": str(start), "end_date": str(end), "total_days": days,
                    "out_of_office_contact": contact, "reason": reason.strip(), "status": "submitted"
                }).execute()
                application_id = created.data[0]["id"]
                if leave_file is not None:
                    upload_leave_document(application_id, leave_file, user.id, document_label)
                st.success(f"Application and required documents submitted. Reference: {ref}")
            except Exception as exc:
                st.error(f"Application/document submission encountered a problem: {exc}. If an application reference was created, contact HR before submitting again.")

elif page == "My Applications":
    st.subheader("My Applications")
    rows = supabase.table("leave_applications").select("reference_number,start_date,end_date,total_days,status,leave_types(name)").eq("employee_id", employee["id"]).order("submitted_at", desc=True).execute().data
    if rows:
        df = pd.DataFrame([{"Reference": r["reference_number"], "Leave type": (r.get("leave_types") or {}).get("name", "—"),
                            "From": r["start_date"], "To": r["end_date"], "Days": r["total_days"],
                            "Status": str(r["status"]).replace("_", " ").title()} for r in rows])
        st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.info("You have not submitted any leave applications yet.")

if page == "Leave Balance":
    st.subheader("My Leave Balance")
    rows = supabase.table("leave_balances").select("*,leave_types(name)").eq("employee_id", employee["id"]).execute().data
    view = []
    for r in rows:
        view.append({"Leave type": r["leave_types"]["name"], "Opening": r["opening_days"], "Accrued": r["accrued_days"],
                     "Adjustments": r["adjustment_days"], "Used": r["used_days"],
                     "Available": float(r["opening_days"])+float(r["accrued_days"])+float(r["adjustment_days"])-float(r["used_days"])})
    st.dataframe(pd.DataFrame(view), use_container_width=True, hide_index=True)

elif page == "HR Executive Dashboard":
    if role not in ("hr", "admin"):
        st.error("HR or administrator access is required.")
    else:
        st.markdown("<div class='top-heading'><h1>HR Executive Dashboard</h1><p>Workforce overview, leave utilisation and approval pipeline</p></div>", unsafe_allow_html=True)
        st.caption("Live operational view from the RetailGroup leave-management records. Filters apply to the analysis below; no employee or ledger records are changed.")

        # Load the source records independently so a missing optional relation does not
        # prevent HR from seeing the rest of the dashboard.
        load_errors = []
        try:
            hr_employees = supabase.table("employees").select(
                "id,employee_number,first_name,last_name,employment_status,department_id,branch_id,departments(name),branches(name)"
            ).execute().data or []
        except Exception as exc:
            hr_employees = []
            load_errors.append(f"Employee directory: {exc}")
        try:
            hr_applications = supabase.table("leave_applications").select(
                "id,reference_number,employee_id,leave_type_id,start_date,end_date,total_days,status,submitted_at,employees(first_name,last_name,employee_number,department_id,branch_id,departments(name),branches(name)),leave_types(name)"
            ).order("start_date", desc=True).execute().data or []
        except Exception as exc:
            hr_applications = []
            load_errors.append(f"Leave applications: {exc}")
        try:
            hr_balances = supabase.table("leave_balances").select(
                "employee_id,opening_days,accrued_days,adjustment_days,used_days,leave_types(name)"
            ).execute().data or []
        except Exception as exc:
            hr_balances = []
            load_errors.append(f"Leave balances: {exc}")

        if load_errors:
            for message in load_errors:
                st.warning(f"Some dashboard information could not be loaded. {message}")

        employee_df = pd.DataFrame(hr_employees)
        app_rows = []
        for item in hr_applications:
            emp = item.get("employees") or {}
            leave_type = item.get("leave_types") or {}
            dept = emp.get("departments") or {}
            branch = emp.get("branches") or {}
            app_rows.append({
                "Reference": item.get("reference_number") or "—",
                "Employee ID": item.get("employee_id"),
                "Employee number": emp.get("employee_number") or "—",
                "Employee": " ".join(x for x in [emp.get("first_name"), emp.get("last_name")] if x) or "Unknown",
                "Department": dept.get("name") or "Unassigned",
                "Branch": branch.get("name") or "Unassigned",
                "Leave type": leave_type.get("name") or "Unknown",
                "From": item.get("start_date"),
                "To": item.get("end_date"),
                "Days": float(item.get("total_days") or 0),
                "Status": item.get("status") or "unknown",
                "Submitted": item.get("submitted_at"),
            })
        applications_df = pd.DataFrame(app_rows)
        if not applications_df.empty:
            applications_df["From"] = pd.to_datetime(applications_df["From"], errors="coerce")
            applications_df["To"] = pd.to_datetime(applications_df["To"], errors="coerce")
            applications_df["Submitted"] = pd.to_datetime(applications_df["Submitted"], errors="coerce")

        # Executive filters
        st.markdown("#### Dashboard filters")
        f1, f2, f3 = st.columns([1.2, 1, 1])
        with f1:
            default_from = date(date.today().year, 1, 1)
            selected_period = st.date_input(
                "Leave start date range", value=(default_from, date.today()),
                key="hr_exec_date_range"
            )
        dept_values = sorted({str(x.get("name") or "Unassigned") for x in hr_employees for x in [x.get("departments") or {}]})
        branch_values = sorted({str(x.get("name") or "Unassigned") for x in hr_employees for x in [x.get("branches") or {}]})
        with f2:
            selected_departments = st.multiselect("Department", dept_values, default=[], key="hr_exec_departments")
        with f3:
            selected_branches = st.multiselect("Branch", branch_values, default=[], key="hr_exec_branches")

        if isinstance(selected_period, tuple) and len(selected_period) == 2:
            period_start, period_end = selected_period
        else:
            period_start, period_end = default_from, date.today()
        if period_end < period_start:
            st.error("The end date must be on or after the start date.")
            period_start, period_end = period_end, period_start

        filtered_apps = applications_df.copy()
        if not filtered_apps.empty:
            filtered_apps = filtered_apps[
                filtered_apps["From"].dt.date.between(period_start, period_end)
            ]
            if selected_departments:
                filtered_apps = filtered_apps[filtered_apps["Department"].isin(selected_departments)]
            if selected_branches:
                filtered_apps = filtered_apps[filtered_apps["Branch"].isin(selected_branches)]

        filtered_employee_ids = set()
        for emp_row in hr_employees:
            emp_dept = (emp_row.get("departments") or {}).get("name") or "Unassigned"
            emp_branch = (emp_row.get("branches") or {}).get("name") or "Unassigned"
            if selected_departments and emp_dept not in selected_departments:
                continue
            if selected_branches and emp_branch not in selected_branches:
                continue
            filtered_employee_ids.add(emp_row.get("id"))
        filtered_employees = [x for x in hr_employees if x.get("id") in filtered_employee_ids]
        if not selected_departments and not selected_branches:
            filtered_employee_ids = {x.get("id") for x in hr_employees}
            filtered_employees = hr_employees

        # Workforce and workflow indicators
        active_count = sum(1 for x in filtered_employees if (x.get("employment_status") or "active").lower() == "active")
        inactive_count = sum(1 for x in filtered_employees if (x.get("employment_status") or "active").lower() == "inactive")
        on_leave_count = sum(1 for x in filtered_employees if (x.get("employment_status") or "active").lower() == "on_leave")
        total_requests = len(filtered_apps)
        status_series = filtered_apps["Status"].astype(str).str.lower() if not filtered_apps.empty else pd.Series(dtype=str)
        pending_hr = int(status_series.eq("submitted").sum())
        pending_manager = int(status_series.eq("manager_pending").sum())
        in_review = int(status_series.eq("hr_review").sum())
        approved = int(status_series.eq("approved").sum())
        declined = int(status_series.eq("declined").sum())
        capture_pending = int(status_series.eq("capture_pending").sum())
        completed = int(status_series.eq("completed").sum())
        approved_days = float(filtered_apps.loc[status_series.eq("approved"), "Days"].sum()) if not filtered_apps.empty else 0.0

        # Current balances are displayed as a snapshot for the selected workforce.
        balance_rows = []
        negative_balance_employees = set()
        for balance in hr_balances:
            if balance.get("employee_id") not in filtered_employee_ids:
                continue
            leave_label = (balance.get("leave_types") or {}).get("name") or "Unknown"
            opening = float(balance.get("opening_days") or 0)
            accrued = float(balance.get("accrued_days") or 0)
            adjustment = float(balance.get("adjustment_days") or 0)
            used = float(balance.get("used_days") or 0)
            available = opening + accrued + adjustment - used
            if available < 0:
                negative_balance_employees.add(balance.get("employee_id"))
            balance_rows.append({"Leave type": leave_label, "Opening": opening, "Accrued": accrued,
                                 "Adjustments": adjustment, "Used": used, "Available": available})
        balance_df = pd.DataFrame(balance_rows)

        st.markdown("#### Executive snapshot")
        k1, k2, k3, k4, k5 = st.columns(5)
        k1.metric("Active employees", f"{active_count:,}", help="Active employees in the selected departments and branches.")
        k2.metric("Leave requests", f"{total_requests:,}", help="Applications starting within the selected date range and filters.")
        k3.metric("Approved leave days", f"{approved_days:,.1f}")
        k4.metric("Awaiting HR review", f"{pending_hr + in_review:,}")
        k5.metric("Awaiting manager", f"{pending_manager:,}")

        s1, s2, s3, s4 = st.columns(4)
        s1.metric("On leave status", f"{on_leave_count:,}")
        s2.metric("Inactive employees", f"{inactive_count:,}")
        s3.metric("Negative leave balances", f"{len(negative_balance_employees):,}", help="Employees with at least one negative available balance.")
        s4.metric("Capture pending", f"{capture_pending:,}")

        st.markdown("#### Leave activity and workforce analysis")
        chart_left, chart_right = st.columns(2, gap="large")
        with chart_left:
            with st.container(border=True):
                st.markdown("**Monthly leave requests**")
                if not filtered_apps.empty:
                    monthly = filtered_apps.dropna(subset=["From"]).copy()
                    monthly["Month"] = monthly["From"].dt.to_period("M").astype(str)
                    monthly_counts = monthly.groupby("Month").size().sort_index()
                    if not monthly_counts.empty:
                        st.bar_chart(monthly_counts.rename("Applications"), use_container_width=True)
                    else:
                        st.info("No leave requests in this period.")
                else:
                    st.info("No leave requests in this period.")
        with chart_right:
            with st.container(border=True):
                st.markdown("**Approved leave days by department**")
                if not filtered_apps.empty:
                    dept_usage = filtered_apps[filtered_apps["Status"].astype(str).str.lower().eq("approved")].groupby("Department")["Days"].sum().sort_values(ascending=False)
                    if not dept_usage.empty:
                        st.bar_chart(dept_usage.rename("Approved days"), use_container_width=True)
                    else:
                        st.info("No approved leave days in this period.")
                else:
                    st.info("No leave requests in this period.")

        chart_left, chart_right = st.columns(2, gap="large")
        with chart_left:
            with st.container(border=True):
                st.markdown("**Requests by leave type**")
                if not filtered_apps.empty:
                    by_type = filtered_apps.groupby("Leave type").size().sort_values(ascending=False)
                    if not by_type.empty:
                        st.bar_chart(by_type.rename("Applications"), use_container_width=True)
                    else:
                        st.info("No leave-type data available.")
                else:
                    st.info("No leave-type data available.")
        with chart_right:
            with st.container(border=True):
                st.markdown("**Application status distribution**")
                if not filtered_apps.empty:
                    by_status = filtered_apps["Status"].astype(str).str.replace("_", " ").str.title().value_counts()
                    st.bar_chart(by_status.rename("Applications"), use_container_width=True)
                else:
                    st.info("No application status data available.")

        st.markdown("#### Leave balance overview")
        if not balance_df.empty:
            balance_summary = balance_df.groupby("Leave type")[["Opening", "Accrued", "Adjustments", "Used", "Available"]].sum().round(2).reset_index()
            st.dataframe(balance_summary, use_container_width=True, hide_index=True)
        else:
            st.info("No leave-balance records are available for the selected workforce.")

        st.markdown("#### Operational pipeline")
        pipe1, pipe2, pipe3, pipe4 = st.columns(4)
        pipe1.metric("Submitted", pending_hr)
        pipe2.metric("HR review", in_review)
        pipe3.metric("Manager approval", pending_manager)
        pipe4.metric("Completed", completed)

        st.markdown("#### Detailed leave register")
        if not filtered_apps.empty:
            detail = filtered_apps.copy()
            detail["From"] = detail["From"].dt.strftime("%d %b %Y")
            detail["To"] = detail["To"].dt.strftime("%d %b %Y")
            detail["Submitted"] = detail["Submitted"].dt.strftime("%d %b %Y %H:%M").fillna("—")
            display_columns = ["Reference", "Employee number", "Employee", "Department", "Branch", "Leave type", "From", "To", "Days", "Status", "Submitted"]
            st.dataframe(detail[display_columns].sort_values("From", ascending=False), use_container_width=True, hide_index=True)
            export_df = filtered_apps[display_columns].copy()
            export_df["From"] = pd.to_datetime(export_df["From"], errors="coerce").dt.strftime("%Y-%m-%d")
            export_df["To"] = pd.to_datetime(export_df["To"], errors="coerce").dt.strftime("%Y-%m-%d")
            export_df["Submitted"] = pd.to_datetime(export_df["Submitted"], errors="coerce").astype(str)
            st.download_button(
                "Download filtered leave register (CSV)",
                data=export_df.to_csv(index=False).encode("utf-8-sig"),
                file_name=f"retailgroup_leave_register_{period_start}_{period_end}.csv",
                mime="text/csv",
                use_container_width=False,
            )
        else:
            st.info("No applications match the selected filters and date range.")

        st.caption("Important: approved leave days are calculated from approved applications in the selected period. Current leave balances are a live snapshot, not a historical balance as at the selected dates. The dashboard does not alter the immutable leave-transactions ledger.")


elif page in ("HR Review", "Manager Approval"):
    needed = "hr" if page == "HR Review" else "manager"
    if role not in (needed, "admin"):
        st.error("You do not have permission to access this section.")
    else:
        st.subheader(page)
        target_status = "submitted" if needed == "hr" else "manager_pending"
        rows = supabase.table("leave_applications").select("*,employees(first_name,last_name,employee_number),leave_types(name)").eq("status", target_status).order("submitted_at").execute().data
        if not rows:
            st.info("No applications awaiting action.")
        for a in rows:
            with st.expander(f"{a['reference_number']} · {a['employees']['first_name']} {a['employees']['last_name']} · {a['leave_types']['name']}"):
                st.write(f"{a['start_date']} to {a['end_date']} · {a['total_days']} days")
                st.write(a.get("reason") or "No reason supplied")
                show_application_documents(a["id"])
                comment = st.text_area("Comments", key=f"comment_{a['id']}")
                if needed == "hr":
                    c1,c2 = st.columns(2)
                    if c1.button("Complete HR review", key=f"hr_{a['id']}"):
                        try:
                            supabase.table("leave_approvals").upsert({"application_id":a["id"],"stage":"hr_review","decision":"reviewed","comments":comment,"actioned_by":user.id,"actioned_at":pd.Timestamp.now(tz="UTC").isoformat()}, on_conflict="application_id,stage").execute()
                            # Move through both enforced workflow states in sequence.
                            supabase.table("leave_applications").update({"status":"hr_review"}).eq("id",a["id"]).execute()
                            supabase.table("leave_applications").update({"status":"manager_pending"}).eq("id",a["id"]).execute()
                            st.success("HR review completed and forwarded to the approving manager.")
                            st.rerun()
                        except Exception as exc: st.error(str(exc))
                    if c2.button("Decline at HR review", key=f"hr_decline_{a['id']}"):
                        st.error("HR review is a review stage, not the final approval. Return/rejection handling will be enabled in the next workflow refinement.")
                else:
                    c1,c2 = st.columns(2)
                    if c1.button("Approve leave", key=f"approve_{a['id']}"):
                        try:
                            supabase.table("leave_approvals").upsert({"application_id":a["id"],"stage":"manager_approval","decision":"approved","comments":comment,"actioned_by":user.id,"actioned_at":pd.Timestamp.now(tz="UTC").isoformat()}, on_conflict="application_id,stage").execute()
                            supabase.table("leave_applications").update({"status":"approved"}).eq("id",a["id"]).execute()
                            st.success("Approved. Balance deduction and capture tracking triggered.")
                            st.rerun()
                        except Exception as exc: st.error(str(exc))
                    if c2.button("Decline leave", key=f"decline_{a['id']}"):
                        if not comment.strip(): st.warning("A reason is required.")
                        else:
                            try:
                                supabase.table("leave_approvals").upsert({"application_id":a["id"],"stage":"manager_approval","decision":"declined","comments":comment,"actioned_by":user.id,"actioned_at":pd.Timestamp.now(tz="UTC").isoformat()}, on_conflict="application_id,stage").execute()
                                supabase.table("leave_applications").update({"status":"declined"}).eq("id",a["id"]).execute()
                                st.success("Application declined.")
                                st.rerun()
                            except Exception as exc: st.error(str(exc))

elif page == "Workforce Availability":
    if role not in ("hr", "admin", "manager"):
        st.error("HR, manager or administrator access is required.")
    else:
        st.markdown("<div class='top-heading'><h1>Workforce Availability Calendar</h1><p>Plan staffing levels around approved leave and identify pending requests separately.</p></div>", unsafe_allow_html=True)
        st.caption("Only approved applications reduce scheduled availability. Submitted, HR-review and manager-pending applications are shown as pending and are not treated as confirmed leave.")

        availability_errors = []
        try:
            availability_employees = supabase.table("employees").select(
                "id,employee_number,first_name,last_name,employment_status,departments(name),branches(name)"
            ).execute().data or []
        except Exception as exc:
            availability_employees = []
            availability_errors.append(f"Employee directory could not be loaded: {exc}")
        try:
            availability_apps = supabase.table("leave_applications").select(
                "id,reference_number,employee_id,start_date,end_date,total_days,status,employees(first_name,last_name,employee_number,departments(name),branches(name)),leave_types(name)"
            ).in_("status", ["approved", "submitted", "hr_review", "manager_pending"]).order("start_date").execute().data or []
        except Exception as exc:
            availability_apps = []
            availability_errors.append(f"Leave applications could not be loaded: {exc}")

        for message in availability_errors:
            st.error(message)

        if availability_errors:
            st.info("Resolve the data access issue above before relying on availability figures.")
        else:
            employee_lookup = {row.get("id"): row for row in availability_employees}
            availability_rows = []
            for item in availability_apps:
                emp = item.get("employees") or employee_lookup.get(item.get("employee_id"), {})
                dept = emp.get("departments") or {}
                branch = emp.get("branches") or {}
                leave_type = item.get("leave_types") or {}
                start_dt = pd.to_datetime(item.get("start_date"), errors="coerce")
                end_dt = pd.to_datetime(item.get("end_date"), errors="coerce")
                if pd.isna(start_dt) or pd.isna(end_dt):
                    continue
                availability_rows.append({
                    "Application ID": item.get("id"),
                    "Reference": item.get("reference_number") or "—",
                    "Employee ID": item.get("employee_id"),
                    "Employee number": emp.get("employee_number") or "—",
                    "Employee": " ".join(v for v in [emp.get("first_name"), emp.get("last_name")] if v) or "Unknown",
                    "Department": dept.get("name") or "Unassigned",
                    "Branch": branch.get("name") or "Unassigned",
                    "Leave type": leave_type.get("name") or "Leave",
                    "From": start_dt.date(),
                    "To": end_dt.date(),
                    "Days": float(item.get("total_days") or 0),
                    "Status": str(item.get("status") or "unknown").lower(),
                })
            availability_df = pd.DataFrame(availability_rows)
            if availability_df.empty:
                availability_df = pd.DataFrame(columns=["Application ID", "Reference", "Employee ID", "Employee number", "Employee", "Department", "Branch", "Leave type", "From", "To", "Days", "Status"])

            # Calendar controls and filters
            ctl1, ctl2, ctl3 = st.columns([1, 1.2, 1.2])
            with ctl1:
                chosen_month = st.date_input("Calendar month", value=date.today(), key="availability_month")
            all_departments = sorted({str(x.get("Department") or "Unassigned") for x in availability_rows} | {str((x.get("departments") or {}).get("name") or "Unassigned") for x in availability_employees})
            all_branches = sorted({str(x.get("Branch") or "Unassigned") for x in availability_rows} | {str((x.get("branches") or {}).get("name") or "Unassigned") for x in availability_employees})
            with ctl2:
                chosen_depts = st.multiselect("Department", all_departments, key="availability_departments")
            with ctl3:
                chosen_branches = st.multiselect("Branch", all_branches, key="availability_branches")

            month_start = date(chosen_month.year, chosen_month.month, 1)
            month_end = date(chosen_month.year, chosen_month.month, month_calendar.monthrange(chosen_month.year, chosen_month.month)[1])
            month_apps = availability_df[
                (availability_df["From"] <= month_end) & (availability_df["To"] >= month_start)
            ].copy() if not availability_df.empty else availability_df.copy()
            if chosen_depts:
                month_apps = month_apps[month_apps["Department"].isin(chosen_depts)]
            if chosen_branches:
                month_apps = month_apps[month_apps["Branch"].isin(chosen_branches)]

            approved_month = month_apps[month_apps["Status"] == "approved"]
            pending_month = month_apps[month_apps["Status"].isin(["submitted", "hr_review", "manager_pending"])]
            active_staff = []
            for emp in availability_employees:
                if str(emp.get("employment_status") or "active").lower() in ("inactive", "terminated", "left", "resigned"):
                    continue
                dept = (emp.get("departments") or {}).get("name") or "Unassigned"
                branch = (emp.get("branches") or {}).get("name") or "Unassigned"
                if chosen_depts and dept not in chosen_depts:
                    continue
                if chosen_branches and branch not in chosen_branches:
                    continue
                active_staff.append(emp)

            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Active workforce", f"{len(active_staff):,}")
            m2.metric("Approved leave applications", f"{len(approved_month):,}")
            m3.metric("Pending applications", f"{len(pending_month):,}")
            m4.metric("Days with approved leave", f"{approved_month[['From', 'To']].apply(lambda r: max(0, (min(r['To'], month_end) - max(r['From'], month_start)).days + 1), axis=1).sum() if not approved_month.empty else 0:,}")

            st.markdown("#### Monthly availability calendar")
            st.caption("Numbers in each day show approved employees away; pending requests are shown separately.")
            weekday_cols = st.columns(7)
            for col, label in zip(weekday_cols, ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]):
                col.markdown(f"**{label}**")
            cal = month_calendar.Calendar(firstweekday=0)
            for week in cal.monthdayscalendar(chosen_month.year, chosen_month.month):
                day_cols = st.columns(7)
                for col, day_num in zip(day_cols, week):
                    if day_num == 0:
                        col.markdown("<div style='min-height:82px;border:1px solid #e4eaf2;border-radius:8px;background:#f7f9fc'></div>", unsafe_allow_html=True)
                        continue
                    this_day = date(chosen_month.year, chosen_month.month, day_num)
                    approved_day = approved_month[(approved_month["From"] <= this_day) & (approved_month["To"] >= this_day)]
                    pending_day = pending_month[(pending_month["From"] <= this_day) & (pending_month["To"] >= this_day)]
                    away_count = approved_day["Employee ID"].nunique()
                    pending_count = pending_day["Employee ID"].nunique()
                    overlap_text = "<div style='color:#b45309;font-size:.68rem;font-weight:700'>Overlapping leave</div>" if len(approved_day) > 1 else ""
                    col.markdown(
                        f"<div style='min-height:82px;border:1px solid #dce4ef;border-radius:8px;padding:7px;background:white'>"
                        f"<div style='font-weight:800;color:#102746'>{day_num}</div>"
                        f"<div style='font-size:.72rem;color:#087347'>● {away_count} approved away</div>"
                        f"<div style='font-size:.72rem;color:#9a6700'>○ {pending_count} pending</div>{overlap_text}</div>",
                        unsafe_allow_html=True,
                    )

            default_day = date.today() if month_start <= date.today() <= month_end else month_start
            chosen_day = st.date_input("View staffing for a specific date", value=default_day, min_value=month_start, max_value=month_end, key="availability_selected_day")
            approved_day = month_apps[(month_apps["Status"] == "approved") & (month_apps["From"] <= chosen_day) & (month_apps["To"] >= chosen_day)]
            pending_day = month_apps[(month_apps["Status"].isin(["submitted", "hr_review", "manager_pending"])) & (month_apps["From"] <= chosen_day) & (month_apps["To"] >= chosen_day)]

            st.markdown(f"#### Staffing position · {chosen_day.strftime('%A, %d %B %Y')}")
            dept_staff = {}
            for emp in active_staff:
                dept = (emp.get("departments") or {}).get("name") or "Unassigned"
                dept_staff.setdefault(dept, {"headcount": 0, "away": set()})["headcount"] += 1
            for _, row in approved_day.iterrows():
                if row["Employee ID"] in employee_lookup:
                    dept = row["Department"]
                    if dept in dept_staff:
                        dept_staff[dept]["away"].add(row["Employee ID"])
            staffing_rows = []
            for dept, values in sorted(dept_staff.items()):
                away = len(values["away"])
                headcount = values["headcount"]
                available = max(0, headcount - away)
                staffing_rows.append({"Department": dept, "Active headcount": headcount, "Approved on leave": away, "Available staff": available, "Availability %": round((available / headcount * 100), 1) if headcount else 0})
            staffing_df = pd.DataFrame(staffing_rows)
            threshold = st.slider("Flag departments below this availability level", min_value=10, max_value=100, value=80, step=5, format="%d%%", key="availability_threshold")
            if not staffing_df.empty:
                reduced = staffing_df[staffing_df["Availability %"] < threshold]
                if not reduced.empty:
                    st.warning(f"{len(reduced)} department(s) are below the {threshold}% availability threshold on this date. Review coverage before confirming additional leave.")
                st.dataframe(staffing_df, use_container_width=True, hide_index=True)
            else:
                st.info("No active employees match the selected workforce filters.")

            st.markdown("#### Approved leave scheduled for this date")
            if not approved_day.empty:
                st.dataframe(approved_day[["Reference", "Employee number", "Employee", "Department", "Branch", "Leave type", "From", "To", "Days"]], use_container_width=True, hide_index=True)
            else:
                st.info("No approved leave is scheduled for this date.")

            st.markdown("#### Pending applications for this date")
            if not pending_day.empty:
                pending_view = pending_day[["Reference", "Employee number", "Employee", "Department", "Branch", "Leave type", "From", "To", "Days", "Status"]].copy()
                pending_view["Status"] = pending_view["Status"].str.replace("_", " ").str.title()
                st.dataframe(pending_view, use_container_width=True, hide_index=True)
            else:
                st.info("No pending applications overlap this date.")

            st.markdown("#### Department overlap watch · selected month")
            if not approved_month.empty:
                overlap_rows = []
                for dept, group in approved_month.groupby("Department"):
                    for day_offset in range((month_end - month_start).days + 1):
                        check_day = month_start + timedelta(days=day_offset)
                        concurrent = group[(group["From"] <= check_day) & (group["To"] >= check_day)]
                        people = concurrent["Employee ID"].nunique()
                        if people > 1:
                            overlap_rows.append({"Date": check_day, "Department": dept, "Employees on approved leave": people, "Applications": len(concurrent)})
                overlap_df = pd.DataFrame(overlap_rows)
                if not overlap_df.empty:
                    st.dataframe(overlap_df, use_container_width=True, hide_index=True)
                else:
                    st.success("No same-department overlapping approved leave was found in this month.")
            else:
                st.info("No approved leave is scheduled in the selected month.")

            st.markdown("#### Upcoming approved leave · next 30 days")
            today = date.today()
            next_30 = availability_df[(availability_df["Status"] == "approved") & (availability_df["To"] >= today) & (availability_df["From"] <= today + timedelta(days=30))].copy()
            if chosen_depts:
                next_30 = next_30[next_30["Department"].isin(chosen_depts)]
            if chosen_branches:
                next_30 = next_30[next_30["Branch"].isin(chosen_branches)]
            if not next_30.empty:
                st.dataframe(next_30[["Reference", "Employee number", "Employee", "Department", "Branch", "Leave type", "From", "To", "Days"]].sort_values("From"), use_container_width=True, hide_index=True)
            else:
                st.info("No upcoming approved leave was found in the next 30 days for the selected filters.")

elif page == "VIP / SABRE":
    if role not in ("hr","admin"):
        st.error("HR access only.")
    else:
        st.subheader("VIP / SABRE Capture")
        rows = supabase.table("leave_applications").select("id,reference_number,status,employees(first_name,last_name),leave_captures(*)").in_("status",["capture_pending","completed"]).execute().data
        for a in rows:
            capture = a.get("leave_captures") or {}
            with st.expander(a["reference_number"]):
                st.write(f"{a['employees']['first_name']} {a['employees']['last_name']}")
                vip = st.date_input("VIP capture date", value=date.fromisoformat(capture["vip_capture_date"]) if capture.get("vip_capture_date") else None, key=f"vip_{a['id']}")
                sabre = st.date_input("SABRE capture date", value=date.fromisoformat(capture["sabre_capture_date"]) if capture.get("sabre_capture_date") else None, key=f"sabre_{a['id']}")
                if st.button("Save capture dates", key=f"savecap_{a['id']}"):
                    data = {"application_id":a["id"],"vip_capture_date":str(vip) if vip else None,
                            "sabre_capture_date":str(sabre) if sabre else None,
                            "vip_captured_by":user.id if vip else None,"sabre_captured_by":user.id if sabre else None,
                            "updated_at":pd.Timestamp.now(tz="UTC").isoformat()}
                    supabase.table("leave_captures").upsert(data, on_conflict="application_id").execute()
                    if vip and sabre:
                        supabase.table("leave_applications").update({"status":"completed"}).eq("id",a["id"]).execute()
                    st.success("Capture records saved.")
                    st.rerun()

elif page == "Employee Management":
    if role not in ("hr", "admin"):
        st.error("HR or administrator access is required.")
    else:
        st.subheader("Employee Management")
        st.caption("Register employees and initialise their leave balances. Login accounts are created separately and linked later.")

        tab_add, tab_directory, tab_edit = st.tabs(["Add Employee", "Employee Directory", "Edit Employee Details"])

        with tab_add:
            departments = supabase.table("departments").select("id,name").order("name").execute().data or []
            branches = supabase.table("branches").select("id,name,code").order("name").execute().data or []
            managers = supabase.table("employees").select("id,employee_number,first_name,last_name").eq("employment_status", "active").order("last_name").execute().data or []
            active_leave_types = supabase.table("leave_types").select("id,name").eq("active", True).order("name").execute().data or []

            with st.form("create_employee_form", clear_on_submit=True):
                st.markdown("**Personal and employment details**")
                c1, c2 = st.columns(2)
                with c1:
                    employee_number = st.text_input("Employee number *", placeholder="e.g. RG-00123")
                    first_name = st.text_input("First name *")
                    last_name = st.text_input("Surname *")
                    email = st.text_input("Work email", placeholder="name@retailgroup.co.bw")
                    phone = st.text_input("Phone number")
                with c2:
                    position = st.text_input("Job title / position")
                    department_labels = ["Not assigned"] + [d["name"] for d in departments]
                    department_label = st.selectbox("Department", department_labels)
                    branch_labels = ["Not assigned"] + [b["name"] + (f" ({b['code']})" if b.get("code") else "") for b in branches]
                    branch_label = st.selectbox("Branch", branch_labels)
                    manager_labels = ["Not assigned"] + [f"{m['employee_number']} · {m['first_name']} {m['last_name']}" for m in managers]
                    manager_label = st.selectbox("Reporting manager", manager_labels)
                    engagement_date = st.date_input("Date of engagement", value=date.today())
                    employment_status = st.selectbox("Employment status", ["active", "inactive", "on_leave"])

                st.markdown("**Leave balance setup**")
                st.caption("The system will create a balance row for every active leave type with zero days. Any approved opening balance must be posted separately through the immutable leave-transactions ledger.")
                if not active_leave_types:
                    st.warning("No active leave types are configured. The employee can still be registered; balance rows can be created after leave types are configured.")

                create_employee = st.form_submit_button("Register Employee", use_container_width=True)

            if create_employee:
                if not employee_number.strip() or not first_name.strip() or not last_name.strip():
                    st.error("Employee number, first name and surname are required.")
                else:
                    try:
                        existing = supabase.table("employees").select("id").eq("employee_number", employee_number.strip()).limit(1).execute().data or []
                        if existing:
                            st.error("That employee number is already registered. Please check the number.")
                        else:
                            department_id = next((d["id"] for d in departments if d["name"] == department_label), None)
                            branch_id = next((b["id"] for b, label in zip(branches, branch_labels[1:]) if label == branch_label), None)
                            manager_id = next((m["id"] for m, label in zip(managers, manager_labels[1:]) if label == manager_label), None)
                            employee_payload = {
                                "employee_number": employee_number.strip(),
                                "first_name": first_name.strip(),
                                "last_name": last_name.strip(),
                                "email": email.strip().lower() or None,
                                "phone": phone.strip() or None,
                                "position": position.strip() or None,
                                "department_id": department_id,
                                "branch_id": branch_id,
                                "manager_employee_id": manager_id,
                                "date_of_engagement": str(engagement_date),
                                "employment_status": employment_status,
                                "auth_user_id": None
                            }
                            created_rows = supabase.table("employees").insert(employee_payload).execute().data or []
                            if not created_rows:
                                st.error("The employee record was not returned by the database. Please refresh and verify before retrying.")
                            else:
                                new_employee_id = created_rows[0]["id"]
                                balance_payload = [
                                    {"employee_id": new_employee_id, "leave_type_id": leave_type["id"],
                                     "opening_days": 0, "accrued_days": 0, "adjustment_days": 0, "used_days": 0}
                                    for leave_type in active_leave_types
                                ]
                                balance_warning = None
                                if balance_payload:
                                    try:
                                        supabase.table("leave_balances").insert(balance_payload).execute()
                                    except Exception as balance_exc:
                                        balance_warning = str(balance_exc)
                                st.success(f"Employee {employee_number.strip()} · {first_name.strip()} {last_name.strip()} registered successfully.")
                                st.info("No login account or system role was created. The employee can be linked to an authenticated account later by the authorised account-provisioning process.")
                                if balance_warning:
                                    st.warning("The employee record was created, but leave-balance initialisation needs attention. Do not register the employee again. Database message: " + balance_warning)
                                st.rerun()
                    except Exception as exc:
                        st.error(f"Could not register employee: {exc}")

        with tab_directory:
            search_text = st.text_input("Search employees", placeholder="Employee number, name or email")
            directory = supabase.table("employees").select("employee_number,first_name,last_name,email,position,employment_status,departments(name),branches(name)").order("last_name").execute().data or []
            if search_text.strip():
                term = search_text.strip().lower()
                directory = [r for r in directory if term in " ".join(str(r.get(k) or "") for k in ("employee_number", "first_name", "last_name", "email")).lower()]
            if directory:
                directory_rows = [{
                    "Employee number": r.get("employee_number"),
                    "First name": r.get("first_name"),
                    "Surname": r.get("last_name"),
                    "Email": r.get("email") or "—",
                    "Position": r.get("position") or "—",
                    "Department": (r.get("departments") or {}).get("name", "—"),
                    "Branch": (r.get("branches") or {}).get("name", "—"),
                    "Status": str(r.get("employment_status") or "active").replace("_", " ").title()
                } for r in directory]
                st.dataframe(pd.DataFrame(directory_rows), use_container_width=True, hide_index=True)
            else:
                st.info("No employees match your search.")

        with tab_edit:
            st.markdown("#### Update an employee record")
            st.caption("HR can update employment and contact details. Login links and system roles are protected and cannot be changed here.")

            edit_employees = (
                supabase.table("employees")
                .select("id,employee_number,first_name,last_name,email,phone,position,department_id,branch_id,manager_employee_id,date_of_engagement,employment_status,departments(name),branches(name)")
                .order("last_name")
                .order("first_name")
                .execute()
                .data or []
            )
            edit_departments = supabase.table("departments").select("id,name").order("name").execute().data or []
            edit_branches = supabase.table("branches").select("id,name,code").order("name").execute().data or []
            edit_managers = supabase.table("employees").select("id,employee_number,first_name,last_name").eq("employment_status", "active").order("last_name").execute().data or []

            if not edit_employees:
                st.info("No employee records are available to edit.")
            else:
                edit_employee_labels = {
                    f"{r['employee_number']} · {r['first_name']} {r['last_name']}": r
                    for r in edit_employees
                }
                chosen_edit_label = st.selectbox(
                    "Select employee",
                    list(edit_employee_labels.keys()),
                    key="edit_employee_selector",
                )
                chosen_employee = edit_employee_labels[chosen_edit_label]
                dept_names = ["Not assigned"] + [d["name"] for d in edit_departments]
                branch_labels_edit = ["Not assigned"] + [b["name"] + (f" ({b['code']})" if b.get("code") else "") for b in edit_branches]
                manager_options = [m for m in edit_managers if m["id"] != chosen_employee["id"]]
                manager_labels_edit = ["Not assigned"] + [f"{m['employee_number']} · {m['first_name']} {m['last_name']}" for m in manager_options]

                current_dept = next((d["name"] for d in edit_departments if d["id"] == chosen_employee.get("department_id")), "Not assigned")
                current_branch = next((label for b, label in zip(edit_branches, branch_labels_edit[1:]) if b["id"] == chosen_employee.get("branch_id")), "Not assigned")
                current_manager = next((f"{m['employee_number']} · {m['first_name']} {m['last_name']}" for m in manager_options if m["id"] == chosen_employee.get("manager_employee_id")), "Not assigned")
                current_status = chosen_employee.get("employment_status") or "active"
                if current_status not in ["active", "inactive", "on_leave"]:
                    current_status = "active"
                current_engagement = date.fromisoformat(chosen_employee["date_of_engagement"]) if chosen_employee.get("date_of_engagement") else date.today()

                with st.form("edit_employee_form", clear_on_submit=False):
                    st.markdown("**Personal and employment details**")
                    ec1, ec2 = st.columns(2)
                    with ec1:
                        edit_employee_number = st.text_input("Employee number *", value=chosen_employee.get("employee_number") or "")
                        edit_first_name = st.text_input("First name *", value=chosen_employee.get("first_name") or "")
                        edit_last_name = st.text_input("Surname *", value=chosen_employee.get("last_name") or "")
                        edit_email = st.text_input("Work email", value=chosen_employee.get("email") or "")
                        edit_phone = st.text_input("Phone number", value=chosen_employee.get("phone") or "")
                    with ec2:
                        edit_position = st.text_input("Job title / position", value=chosen_employee.get("position") or "")
                        edit_department_label = st.selectbox("Department", dept_names, index=dept_names.index(current_dept) if current_dept in dept_names else 0)
                        edit_branch_label = st.selectbox("Branch", branch_labels_edit, index=branch_labels_edit.index(current_branch) if current_branch in branch_labels_edit else 0)
                        edit_manager_label = st.selectbox("Reporting manager", manager_labels_edit, index=manager_labels_edit.index(current_manager) if current_manager in manager_labels_edit else 0)
                        edit_engagement_date = st.date_input("Date of engagement", value=current_engagement)
                        edit_employment_status = st.selectbox("Employment status", ["active", "inactive", "on_leave"], index=["active", "inactive", "on_leave"].index(current_status))

                    confirm_employee_update = st.checkbox("I confirm these employee details are correct.", key="confirm_employee_details_update")
                    save_employee_update = st.form_submit_button("Save Employee Changes", use_container_width=True)

                if save_employee_update:
                    new_number = edit_employee_number.strip()
                    if not new_number or not edit_first_name.strip() or not edit_last_name.strip():
                        st.error("Employee number, first name and surname are required.")
                    elif not confirm_employee_update:
                        st.error("Please confirm the changes before saving.")
                    else:
                        try:
                            duplicate = (
                                supabase.table("employees").select("id")
                                .eq("employee_number", new_number)
                                .neq("id", chosen_employee["id"])
                                .limit(1).execute().data or []
                            )
                            if duplicate:
                                st.error("That employee number is already assigned to another employee.")
                            else:
                                department_id_edit = next((d["id"] for d in edit_departments if d["name"] == edit_department_label), None)
                                branch_id_edit = next((b["id"] for b, label in zip(edit_branches, branch_labels_edit[1:]) if label == edit_branch_label), None)
                                manager_id_edit = next((m["id"] for m, label in zip(manager_options, manager_labels_edit[1:]) if label == edit_manager_label), None)
                                update_payload = {
                                    "employee_number": new_number,
                                    "first_name": edit_first_name.strip(),
                                    "last_name": edit_last_name.strip(),
                                    "email": edit_email.strip().lower() or None,
                                    "phone": edit_phone.strip() or None,
                                    "position": edit_position.strip() or None,
                                    "department_id": department_id_edit,
                                    "branch_id": branch_id_edit,
                                    "manager_employee_id": manager_id_edit,
                                    "date_of_engagement": str(edit_engagement_date),
                                    "employment_status": edit_employment_status,
                                    "updated_at": pd.Timestamp.now(tz="UTC").isoformat(),
                                }
                                updated_rows = (
                                    supabase.table("employees").update(update_payload)
                                    .eq("id", chosen_employee["id"]).execute().data or []
                                )
                                if updated_rows:
                                    st.success(f"Updated employee record for {new_number} · {edit_first_name.strip()} {edit_last_name.strip()}.")
                                    st.rerun()
                                else:
                                    st.error("No employee record was updated. Check the database UPDATE permission and RLS policy.")
                        except Exception as exc:
                            st.error(f"Could not update employee details: {exc}")

                st.markdown("#### Employee change history")
                try:
                    employee_change_rows = (
                        supabase.table("employee_change_logs")
                        .select("changed_at,changed_by,old_values,new_values")
                        .eq("employee_id", chosen_employee["id"])
                        .order("changed_at", desc=True)
                        .limit(20)
                        .execute()
                        .data or []
                    )
                    if employee_change_rows:
                        audit_view = [{
                            "Changed at": row.get("changed_at"),
                            "Changed by (Auth user ID)": row.get("changed_by") or "Unavailable",
                            "Previous details": row.get("old_values") or {},
                            "Updated details": row.get("new_values") or {},
                        } for row in employee_change_rows]
                        st.dataframe(pd.DataFrame(audit_view), use_container_width=True, hide_index=True)
                    else:
                        st.caption("No employee detail changes have been recorded yet.")
                except Exception as audit_exc:
                    st.warning(f"Change history is unavailable until the employee audit SQL has been installed: {audit_exc}")

elif page == "Manage Leave Balances":
    if role not in ("hr", "admin"):
        st.error("HR or administrator access is required.")
    else:
        st.subheader("Manage Leave Balances")
        st.caption(
            "Record an employee's initial opening balance through the secure database function. "
            "Opening-balance transactions are immutable and cannot be overwritten."
        )

        employees_for_balance = (
            supabase.table("employees")
            .select("id,employee_number,first_name,last_name,employment_status")
            .order("last_name")
            .order("first_name")
            .execute()
            .data or []
        )
        leave_types_for_balance = (
            supabase.table("leave_types")
            .select("id,name,active")
            .eq("active", True)
            .order("name")
            .execute()
            .data or []
        )

        if not employees_for_balance:
            st.info("No employee records are available.")
        elif not leave_types_for_balance:
            st.info("There are no active leave types configured.")
        else:
            employee_labels = {
                f"{r['employee_number']} · {r['first_name']} {r['last_name']} "
                f"({str(r.get('employment_status') or 'active').replace('_', ' ').title()})": r
                for r in employees_for_balance
            }

            st.markdown("#### Select employee")
            selected_employee_label = st.selectbox(
                "Employee",
                list(employee_labels.keys()),
                key="opening_balance_employee",
            )
            selected_balance_employee = employee_labels[selected_employee_label]
            selected_employee_id = selected_balance_employee["id"]

            current_balance_rows = (
                supabase.table("leave_balances")
                .select("*,leave_types(name)")
                .eq("employee_id", selected_employee_id)
                .execute()
                .data or []
            )
            current_balance_view = []
            for balance_row in current_balance_rows:
                leave_name = (balance_row.get("leave_types") or {}).get("name", "Leave")
                opening = float(balance_row.get("opening_days") or 0)
                accrued = float(balance_row.get("accrued_days") or 0)
                adjustments = float(balance_row.get("adjustment_days") or 0)
                used = float(balance_row.get("used_days") or 0)
                current_balance_view.append({
                    "Leave type": leave_name,
                    "Opening": opening,
                    "Accrued": accrued,
                    "Adjustments": adjustments,
                    "Used": used,
                    "Available": opening + accrued + adjustments - used,
                })

            st.markdown("#### Current leave balances")
            if current_balance_view:
                st.dataframe(
                    pd.DataFrame(current_balance_view),
                    use_container_width=True,
                    hide_index=True,
                )
            else:
                st.info("No leave-balance rows exist for this employee yet.")

            st.markdown("#### Record opening balance")
            leave_type_by_label = {item["name"]: item for item in leave_types_for_balance}
            with st.form("record_opening_balance_form", clear_on_submit=True):
                selected_leave_name = st.selectbox(
                    "Leave type",
                    list(leave_type_by_label.keys()),
                    key="opening_balance_leave_type",
                )
                c_days, c_date = st.columns(2)
                with c_days:
                    opening_days = st.number_input(
                        "Opening balance (days)",
                        value=0.0,
                        step=0.5,
                        format="%.2f",
                        help="Enter a positive or negative number. Zero does not create a ledger transaction.",
                    )
                with c_date:
                    effective_date = st.date_input(
                        "Effective date",
                        value=date.today(),
                        key="opening_balance_effective_date",
                    )
                opening_reason = st.text_area(
                    "Reason / explanation *",
                    placeholder="Explain the source and reason for this opening balance.",
                    height=95,
                )
                confirm_opening = st.checkbox(
                    "I confirm this is the correct initial opening balance.",
                    key="confirm_opening_balance",
                )
                save_opening = st.form_submit_button(
                    "Record opening balance",
                    use_container_width=True,
                )

            if save_opening:
                selected_leave_type = leave_type_by_label[selected_leave_name]
                if opening_days == 0:
                    st.error(
                        "Enter a non-zero opening balance. A zero balance needs no ledger transaction."
                    )
                elif not opening_reason.strip():
                    st.error("Please provide an explanation.")
                elif not confirm_opening:
                    st.error("Please confirm the opening-balance entry before saving.")
                else:
                    try:
                        rpc_result = supabase.rpc(
                            "record_employee_opening_balance",
                            {
                                "p_employee_id": selected_employee_id,
                                "p_leave_type_id": selected_leave_type["id"],
                                "p_days": float(opening_days),
                                "p_transaction_date": str(effective_date),
                                "p_description": opening_reason.strip(),
                            },
                        ).execute()
                        st.success(
                            "Opening balance recorded successfully. "
                            "The immutable ledger and balance record have been updated."
                        )
                        st.rerun()
                    except Exception as exc:
                        st.error(f"Could not record opening balance: {exc}")

            st.markdown("#### Opening-balance history")
            selected_leave_type_for_history = None
            history_rows = (
                supabase.table("leave_transactions")
                .select("transaction_date,transaction_type,days,description,created_at,leave_types(name)")
                .eq("employee_id", selected_employee_id)
                .eq("transaction_type", "opening_balance")
                .order("transaction_date", desc=True)
                .execute()
                .data or []
            )
            if history_rows:
                history_view = [{
                    "Effective date": row.get("transaction_date"),
                    "Leave type": (row.get("leave_types") or {}).get("name", "Leave"),
                    "Days": float(row.get("days") or 0),
                    "Explanation": row.get("description") or "",
                    "Recorded at": row.get("created_at"),
                } for row in history_rows]
                st.dataframe(
                    pd.DataFrame(history_view),
                    use_container_width=True,
                    hide_index=True,
                )
            else:
                st.caption("No opening-balance transactions have been recorded for this employee.")

            st.info(
                "An employee can have only one initial opening-balance transaction per leave type. "
                "If an existing opening balance needs correction, use a separately authorised "
                "adjustment process; do not edit or delete the original transaction."
            )

elif page == "Employee Accounts":
    if role not in ("hr", "admin"):
        st.error("HR or administrator access is required.")
    else:
        st.markdown("<div class='top-heading'><h1>Employee Account Management</h1><p>Securely invite employees and administer portal access</p></div>", unsafe_allow_html=True)
        st.info("Only existing active employee records can be invited. This page does not create employee records or automatically grant HR, manager or administrator privileges.")
        tab_invite, tab_accounts, tab_roles, tab_audit = st.tabs(["Invite employee", "Account directory", "Role management", "Audit history"])

        with tab_invite:
            eligible = supabase.table("employees").select(
                "id,employee_number,first_name,last_name,email,employment_status,auth_user_id"
            ).eq("employment_status", "active").order("last_name").order("first_name").execute().data or []
            not_linked = [r for r in eligible if not r.get("auth_user_id")]
            if not not_linked:
                st.success("All active employee records are already linked to login accounts, or there are no active employees available.")
            else:
                labels = {
                    f"{r['employee_number']} · {r['first_name']} {r['last_name']}" + (f" · {r.get('email')}" if r.get('email') else " · Email required"): r
                    for r in not_linked
                }
                with st.form("employee_account_invite_form"):
                    chosen_label = st.selectbox("Existing active employee", list(labels.keys()))
                    chosen = labels[chosen_label]
                    invite_email = st.text_input("Invitation email address", value=chosen.get("email") or "", help="A company or personal email address may be used.")
                    confirm_invite = st.checkbox("I have verified the employee identity and email address.")
                    send_invite = st.form_submit_button("Send secure invitation", use_container_width=True)
                if send_invite:
                    import re
                    normalized_email = invite_email.strip().lower()
                    if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", normalized_email):
                        st.error("Enter a valid email address.")
                    elif not confirm_invite:
                        st.error("Confirm the employee identity and email address before sending.")
                    else:
                        try:
                            result = account_admin_request("invite", {"employee_id": chosen["id"], "email": normalized_email})
                            st.success(result.get("message", "Invitation sent."))
                            st.rerun()
                        except Exception as exc:
                            st.error(f"Invitation could not be completed: {exc}")

        with tab_accounts:
            if st.button("Refresh account directory", key="refresh_employee_accounts"):
                st.rerun()
            try:
                account_data = account_admin_request("list_accounts")
                account_rows = account_data.get("accounts", [])
                if account_rows:
                    st.dataframe(pd.DataFrame([{
                        "Employee number": a.get("employee_number"),
                        "Employee": a.get("employee_name"),
                        "Email": a.get("email"),
                        "Employment": str(a.get("employment_status") or "").title(),
                        "Account": a.get("account_status"),
                        "Last sign-in": a.get("last_sign_in_at") or "Never",
                        "Roles": ", ".join(a.get("roles") or []),
                    } for a in account_rows]), use_container_width=True, hide_index=True)
                    st.markdown("#### Access controls")
                    account_options = {f"{a.get('employee_number')} · {a.get('employee_name')} ({a.get('email') or 'No email'})": a for a in account_rows if a.get("auth_user_id")}
                    if account_options:
                        selected_account_label = st.selectbox("Linked employee account", list(account_options.keys()), key="account_control_target")
                        selected_account = account_options[selected_account_label]
                        if selected_account.get("account_status") == "Invitation pending":
                            if st.button("Resend invitation email", use_container_width=True, key="resend_invitation"):
                                try:
                                    response = account_admin_request("resend_invitation", {"employee_id": selected_account["employee_id"]})
                                    st.success(response.get("message", "Invitation resent."))
                                except Exception as exc:
                                    st.error(str(exc))
                        action_col1, action_col2 = st.columns(2)
                        with action_col1:
                            if st.button("Send password recovery email", use_container_width=True, key="send_recovery"):
                                try:
                                    response = account_admin_request("password_recovery", {"employee_id": selected_account["employee_id"]})
                                    st.success(response.get("message", "Password recovery email requested."))
                                except Exception as exc:
                                    st.error(str(exc))
                        with action_col2:
                            if role == "admin":
                                desired_action = "restore" if selected_account.get("account_status") == "Suspended" else "suspend"
                                button_label = "Restore account access" if desired_action == "restore" else "Suspend account access"
                                if st.button(button_label, use_container_width=True, key="toggle_account_access"):
                                    try:
                                        response = account_admin_request(desired_action, {"employee_id": selected_account["employee_id"]})
                                        st.success(response.get("message", "Account access updated."))
                                        st.rerun()
                                    except Exception as exc:
                                        st.error(str(exc))
                else:
                    st.info("No employee accounts have been linked yet.")
            except Exception as exc:
                st.error(f"Could not load account directory: {exc}")
                st.caption("Confirm that the Edge Function has been deployed and ACCOUNT_ADMIN_URL is configured.")

        with tab_roles:
            st.caption("Role assignment is restricted to administrators. HR users may invite employees and manage permitted account operations, but cannot grant elevated roles.")
            if role != "admin":
                st.warning("Administrator access is required to change roles.")
            else:
                try:
                    linked = supabase.table("employees").select("id,employee_number,first_name,last_name,auth_user_id").order("last_name").execute().data or []
                    linked = [e for e in linked if e.get("auth_user_id")]
                    if linked:
                        target_labels = {f"{e['employee_number']} · {e['first_name']} {e['last_name']}": e for e in linked}
                        with st.form("account_role_management_form"):
                            target_label = st.selectbox("Employee account", list(target_labels.keys()))
                            target_employee = target_labels[target_label]
                            role_choice = st.selectbox("Role", ["employee", "manager", "hr", "admin"])
                            role_operation = st.radio("Action", ["Assign role", "Remove role"], horizontal=True)
                            role_confirm = st.checkbox("I authorise this role change.")
                            save_role = st.form_submit_button("Apply role change", use_container_width=True)
                        if save_role:
                            if not role_confirm:
                                st.error("Confirm the role change first.")
                            elif target_employee["auth_user_id"] == user.id and role_choice == "admin" and role_operation == "Remove role":
                                st.error("You cannot remove your own administrator role here.")
                            else:
                                try:
                                    response = account_admin_request("role_update", {
                                        "employee_id": target_employee["id"], "role": role_choice,
                                        "operation": "assign" if role_operation == "Assign role" else "remove"
                                    })
                                    st.success(response.get("message", "Role updated."))
                                    st.rerun()
                                except Exception as exc:
                                    st.error(f"Role change failed: {exc}")
                    else:
                        st.info("No linked employee accounts are available for role management.")
                except Exception as exc:
                    st.error(f"Could not load linked employee records: {exc}")

        with tab_audit:
            try:
                audit_data = account_admin_request("audit_history")
                audit_rows = audit_data.get("events", [])
                if audit_rows:
                    st.dataframe(pd.DataFrame([{
                        "Date/time": e.get("created_at"), "Action": e.get("action"),
                        "Employee": e.get("employee_name") or e.get("employee_id"),
                        "Performed by": e.get("actor_email") or e.get("actor_user_id"),
                        "Details": e.get("details") or {},
                    } for e in audit_rows]), use_container_width=True, hide_index=True)
                else:
                    st.info("No account-management events have been recorded yet.")
            except Exception as exc:
                st.error(f"Could not load account audit history: {exc}")

elif page == "Administration":
    if role != "admin":
        st.error("Administrator access only.")
    else:
        st.subheader("Administration")
        st.write("Employee import is performed using the supplied Excel template and a controlled HR import process.")
        st.info("Create Supabase Auth users first, then link each employee record to the matching Auth user. Assign roles only to authorised users.")
        st.write("For production, use a dedicated server-side import function with the Supabase service-role key stored only as a server secret. Never expose that key in the browser or employee-facing code.")
