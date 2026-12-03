import hashlib, json, os
from pathlib import Path
import html
import httpx
from dotenv import load_dotenv
import pandas as pd
import plotly.express as px
import streamlit as st
from app.ui import chart_colors, chart_theme, empty_state, inject_theme, render_hero, render_table, section_heading
from app.effects import inject_smokey_cursor, worm_loader
from src.preprocessing.feature_schema import MODES
from src.data.ingestion import load_dataset

load_dotenv(os.getenv("PIVOT_ENV_FILE",".env"),override=False)
if not os.getenv("MONGODB_URI") and Path("atlas-credentials.env").exists(): load_dotenv("atlas-credentials.env",override=False)

st.set_page_config(page_title="PIVOT | Student Intelligence",page_icon="◈",layout="wide")
if "pivot_theme" not in st.session_state: st.session_state["pivot_theme"]="dark"
if "pivot-dark-mode" not in st.session_state: st.session_state["pivot-dark-mode"]=st.session_state["pivot_theme"]=="dark"
def sync_theme(): st.session_state["pivot_theme"]="dark" if st.session_state["pivot-dark-mode"] else "light"
inject_theme(st.session_state["pivot_theme"])
inject_smokey_cursor()
API=os.getenv("PIVOT_API_URL","http://127.0.0.1:8000")
def call_api(path,payload=None,quiet=False,timeout=20,method=None,params=None):
    headers={}
    token=st.session_state.get("pivot_access_token")
    if token: headers["Authorization"]=f"Bearer {token}"
    try:
        verb=(method or ("POST" if payload is not None else "GET")).upper()
        r=httpx.request(verb,API+path,json=payload,params=params,headers=headers,timeout=timeout)
        r.raise_for_status(); return r.json()
    except httpx.HTTPStatusError as e:
        if not quiet:
            try: detail=e.response.json().get("detail","")
            except ValueError: detail=""
            if isinstance(detail,list): detail="Please check the entered information and try again."
            if e.response.status_code==401 and token:
                st.session_state.pop("pivot_access_token",None)
                st.session_state["pivot_logout_pending"]=True
                st.rerun()
            st.error(detail or "We could not complete that request.")
        return None
    except httpx.TimeoutException:
        if not quiet: st.error("The service took too long to respond. Please try again.")
        return None
    except httpx.RequestError:
        if not quiet: st.error("PIVOT is temporarily unavailable. Please try again in a moment.")
        return None

def logout():
    # Clear widget values and cached results so the next account in this browser
    # cannot inherit another student's inputs, uploaded file, or prediction.
    for key in list(st.session_state.keys()):
        if key not in {"pivot_theme","pivot-dark-mode","nav-sign-out"}:
            del st.session_state[key]

setup_status=call_api("/auth/setup/status",quiet=True)
if setup_status is None:
    render_hero("PIVOT / Setup","Connect account storage","PIVOT needs its MongoDB account store before anyone can sign in.")
    st.error("Account storage is not available. Check MongoDB Atlas and restart the API.")
    st.stop()
if setup_status.get("setup_required"):
    render_hero("PIVOT / First-time setup","Create your administrator account","This one-time account will manage PIVOT users, educators and classes.")
    with st.form("first-admin-setup"):
        username=st.text_input("Administrator username")
        display_name=st.text_input("Your name")
        password=st.text_input("Create a strong password",type="password",help="Use at least 12 characters.")
        confirm=st.text_input("Confirm password",type="password")
        submitted=st.form_submit_button("Create administrator account",type="primary")
    if submitted:
        if password!=confirm: st.warning("The passwords do not match.")
        else:
            with worm_loader("Creating your administrator account…",overlay=True):
                response=call_api("/auth/setup",{"username":username,"display_name":display_name,"password":password})
            if response:
                st.session_state["pivot_access_token"]=response["access_token"]
                st.session_state["pivot_user"]=response["user"]
                st.rerun()
    st.stop()

if st.session_state.pop("pivot_logout_pending",False): logout()

active_user=None
if st.session_state.get("pivot_access_token"):
    if st.session_state.get("pivot_auth_transition"):
        with worm_loader("Preparing your PIVOT workspace…",overlay=True):
            active_user=call_api("/auth/me",quiet=True)
    else:
        active_user=call_api("/auth/me",quiet=True)
    if active_user is None: logout()
if active_user is None:
    with st.container(key="pivot-auth-shell"):
        art_col,form_col=st.columns([1.1,.9],gap="small",vertical_alignment="center")
        with art_col:
            st.markdown('''<div class="pivot-auth-brand">◈ &nbsp; PIVOT / STUDENT INTELLIGENCE</div>
<div class="pivot-auth-art">
<svg class="pivot-login-svg" viewBox="0 0 520 420" role="img" aria-label="Four friendly animated geometric characters">
<defs><linearGradient id="purpleBody" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#A986FF"/><stop offset="1" stop-color="#7149D7"/></linearGradient><linearGradient id="yellowBody" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#F8E96D"/><stop offset="1" stop-color="#E4B939"/></linearGradient><filter id="softShadow" x="-40%" y="-40%" width="180%" height="200%"><feGaussianBlur in="SourceAlpha" stdDeviation="8"/><feOffset dy="10"/><feComponentTransfer><feFuncA type="linear" slope=".28"/></feComponentTransfer><feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>
<ellipse cx="264" cy="359" rx="174" ry="20" fill="#0B0815" opacity=".25"/>
<g class="pivot-char pivot-char-purple" filter="url(#softShadow)"><rect x="92" y="126" width="132" height="173" rx="24" fill="url(#purpleBody)"/><path d="M112 151Q158 128 204 151" fill="none" stroke="#D8C8FF" stroke-opacity=".45" stroke-width="4" stroke-linecap="round"/><g fill="#20163D"><ellipse class="pivot-eye" cx="139" cy="199" rx="8" ry="11"/><ellipse class="pivot-eye" cx="178" cy="199" rx="8" ry="11"/></g><circle cx="137" cy="195" r="2.5" fill="#FFF"/><circle cx="176" cy="195" r="2.5" fill="#FFF"/><path d="M146 226Q158 237 172 226" fill="none" stroke="#35205E" stroke-width="4" stroke-linecap="round"/><circle cx="119" cy="218" r="7" fill="#FF9CB0" opacity=".7"/><circle cx="197" cy="218" r="7" fill="#FF9CB0" opacity=".7"/></g>
<g class="pivot-char pivot-char-orange" filter="url(#softShadow)"><path d="M244 291V228a72 72 0 0 1 144 0v63z" fill="#FF914D"/><path d="M258 225a58 58 0 0 1 116 0" fill="none" stroke="#FFC09A" stroke-width="5" stroke-linecap="round" opacity=".75"/><g fill="#542C1D"><ellipse class="pivot-eye" cx="290" cy="243" rx="7" ry="10"/><ellipse class="pivot-eye" cx="338" cy="243" rx="7" ry="10"/></g><path d="M302 266Q314 276 327 266" fill="none" stroke="#6A321A" stroke-width="4" stroke-linecap="round"/><circle cx="275" cy="258" r="6" fill="#FFB3A0" opacity=".75"/><circle cx="354" cy="258" r="6" fill="#FFB3A0" opacity=".75"/></g>
<g class="pivot-char pivot-char-yellow" filter="url(#softShadow)"><rect x="286" y="106" width="126" height="148" rx="29" fill="url(#yellowBody)"/><path d="M306 127Q350 106 393 127" fill="none" stroke="#FFF6A8" stroke-width="5" stroke-linecap="round" opacity=".8"/><g fill="#3B3217"><ellipse class="pivot-eye" cx="326" cy="174" rx="7" ry="10"/><ellipse class="pivot-eye" cx="367" cy="174" rx="7" ry="10"/></g><circle cx="324" cy="171" r="2" fill="#FFF"/><circle cx="365" cy="171" r="2" fill="#FFF"/><path d="M337 197Q348 206 359 197" fill="none" stroke="#524118" stroke-width="4" stroke-linecap="round"/><circle cx="307" cy="191" r="6" fill="#FF9E9D" opacity=".65"/><circle cx="385" cy="191" r="6" fill="#FF9E9D" opacity=".65"/></g>
<g class="pivot-char pivot-char-small" filter="url(#softShadow)"><rect x="202" y="282" width="50" height="62" rx="15" fill="#191823"/><g class="pivot-eyes" fill="#FFF"><ellipse class="pivot-eye" cx="218" cy="306" rx="3.5" ry="5"/><ellipse class="pivot-eye" cx="235" cy="306" rx="3.5" ry="5"/></g><path d="M218 321Q226 328 235 321" fill="none" stroke="#FFF" stroke-width="2.5" stroke-linecap="round"/><g class="pivot-hands" fill="none" stroke="#191823" stroke-width="7" stroke-linecap="round"><path d="M209 301l9 9"/><path d="M245 301l-9 9"/></g></g>
<circle cx="114" cy="101" r="5" fill="#55DED4"/><path d="M419 313l8 8 8-8" fill="none" stroke="#FF8FA4" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/><circle cx="425" cy="101" r="3" fill="#D8F477"/>
</svg><div class="pivot-auth-note">A brighter way to understand progress</div></div>''',unsafe_allow_html=True)
        with form_col:
            st.markdown('<div class="pivot-auth-plus">+</div><div class="pivot-auth-title">Welcome back!</div><div class="pivot-auth-subtitle">Sign in to continue to your learning space.</div>',unsafe_allow_html=True)
            role=st.radio("Account type",["student","educator","admin"],format_func=lambda value:{"student":"Student","educator":"Educator","admin":"Admin"}[value],horizontal=True,key="auth-role")
            username=st.text_input("Username",key="auth-username",placeholder="Your school-provided username",help="PIVOT accounts currently sign in with a username, not an email address.")
            password=st.text_input("Password",type="password",key="auth-password",placeholder="Enter your password",help="Use the eye icon to show or hide your password.")
            remember=st.checkbox("Remember me for 30 days",key="auth-remember")
            if st.button("Sign in",key="auth-submit",type="primary",use_container_width=True):
                if len(username.strip())<3:
                    st.warning("Enter the username provided by your school administrator.")
                elif len(password)<8:
                    st.warning("Enter your password (at least 8 characters).")
                else:
                    with worm_loader("Authenticating your account…",overlay=True):
                        response=call_api("/auth/login",{"username":username.strip(),"password":password,"role":role,"remember_me":remember})
                    if response:
                        st.session_state["pivot_access_token"]=response["access_token"]
                        st.session_state["pivot_user"]=response["user"]
                        st.session_state["pivot_auth_transition"]=True
                        st.rerun()
            st.markdown('<div class="pivot-auth-separator">PIVOT school account</div>',unsafe_allow_html=True)
            help_col,request_col=st.columns(2,gap="small")
            with help_col:
                if st.button("Forgot password?",key="auth-forgot",help="Password recovery information"):
                    st.session_state["auth-help-mode"]="forgot"
            with request_col:
                if st.button("Create account",key="auth-signup",help="Request an account from your school"):
                    st.session_state["auth-help-mode"]="signup"
            help_mode=st.session_state.get("auth-help-mode")
            if help_mode=="forgot":
                st.info("Self-service password reset is not configured. Contact your PIVOT administrator to restore access.")
            elif help_mode=="signup":
                st.info("PIVOT accounts are created by your school administrator so each account gets the correct student or educator access. Ask them to create your account.")
            st.markdown('<div class="pivot-auth-footer">Your school manages PIVOT accounts and access.</div>',unsafe_allow_html=True)
    st.stop()

if st.session_state.pop("pivot_auth_transition",False):
    st.toast("You’re signed in. Welcome to PIVOT.",icon="✅")

role=active_user["role"]
portal_pages={
    "student":[("Student Home","Home"),("My Performance","Performance"),("Study Habits","Study habits"),("My Attendance","Attendance"),("My Assignments","Assignments"),("Improvement Plan","Next steps"),("My Profile","Profile")],
    "educator":[("Educator Overview","Overview"),("My Classes","Classes"),("Student Management","Students"),("Attendance Management","Attendance"),("Marks & Assessments","Marks & assessments"),("Batch Predictions","Batch predictions"),("Academic Insights","Insights"),("Educator Profile","Profile")],
    "admin":[("Admin Overview","Overview"),("User Management","Users"),("Class Management","Classes"),("Academic Management","Academic records"),("Institutional Analytics","Analytics"),("Batch Predictions","Batch predictions"),("Model Monitoring","Model monitoring"),("Settings","Settings")],
}
allowed_pages=[item[0] for item in portal_pages[role]]
if st.session_state.get("workspace-page") not in allowed_pages:
    st.session_state["workspace-page"]=allowed_pages[0]
page=st.session_state["workspace-page"]
def navigate_to(destination): st.session_state["workspace-page"]=destination

with st.sidebar:
    first_initial=html.escape((active_user.get("display_name") or active_user.get("username") or "P").strip()[:1].upper())
    side_name=html.escape(active_user.get("display_name") or active_user.get("username") or "PIVOT user")
    st.markdown('<div class="pivot-brand"><span class="pivot-brand-mark">◈</span><strong>PIVOT</strong></div>',unsafe_allow_html=True)
    st.markdown(f'<div class="pivot-side-account"><span class="pivot-side-avatar">{first_initial}</span><div style="min-width:0"><div class="pivot-side-name">{side_name}</div><div class="pivot-side-role">{role.title()} workspace</div></div></div>',unsafe_allow_html=True)
    with st.container(key="pivot-side-mode"):
        st.toggle("Dark mode",key="pivot-dark-mode",on_change=sync_theme)
    st.markdown("**Workspace**")
    for destination,label in portal_pages[role]:
        st.button(label,key=f"nav-{destination.lower().replace(' ','-')}",use_container_width=True,
            type="primary" if page==destination else "secondary",on_click=navigate_to,args=(destination,))
    st.divider()
    st.button("Sign out",key="nav-sign-out",use_container_width=True,on_click=logout)

FEATURE_LABELS={"school":"School","sex":"Sex","age":"Age","address":"Home address type","famsize":"Family size","Pstatus":"Parents' cohabitation","Medu":"Mother's education","Fedu":"Father's education","Mjob":"Mother's job","Fjob":"Father's job","reason":"School choice reason","guardian":"Primary guardian","traveltime":"Travel time to school","studytime":"Weekly study time","failures":"Past class failures","schoolsup":"School support","famsup":"Family support","paid":"Paid classes","activities":"Extracurricular activities","nursery":"Attended nursery school","higher":"Plans for higher education","internet":"Internet access at home","romantic":"In a romantic relationship","famrel":"Family relationship quality","freetime":"Free time after school","goout":"Going out with friends","Dalc":"Weekday alcohol use","Walc":"Weekend alcohol use","health":"Current health","absences":"School absences","G1":"Period 1 grade (G1)","G2":"Period 2 grade (G2)"}
INPUT_RANGES={"age":(15,22),"Medu":(0,4),"Fedu":(0,4),"traveltime":(1,4),"studytime":(1,4),"failures":(0,4),"famrel":(1,5),"freetime":(1,5),"goout":(1,5),"Dalc":(1,5),"Walc":(1,5),"health":(1,5),"absences":(0,93),"G1":(0,20),"G2":(0,20)}
ORDINAL_CHOICES={
    "Medu":{"0":"No formal education","1":"Primary education, up to grade 4","2":"Grades 5 to 9","3":"Secondary education","4":"Higher education"},
    "Fedu":{"0":"No formal education","1":"Primary education, up to grade 4","2":"Grades 5 to 9","3":"Secondary education","4":"Higher education"},
    "traveltime":{"1":"Under 15 minutes","2":"15 to 30 minutes","3":"30 minutes to 1 hour","4":"Over 1 hour"},
    "studytime":{"1":"Under 2 hours per week","2":"2 to 5 hours per week","3":"5 to 10 hours per week","4":"Over 10 hours per week"},
    "famrel":{"1":"Very poor","2":"Poor","3":"Okay","4":"Good","5":"Very good"},
    "freetime":{"1":"Very little","2":"A little","3":"Some","4":"A lot","5":"Very much"},
    "goout":{"1":"Very rarely","2":"Rarely","3":"Sometimes","4":"Often","5":"Very often"},
    "Dalc":{"1":"Very low","2":"Low","3":"Moderate","4":"High","5":"Very high"},
    "Walc":{"1":"Very low","2":"Low","3":"Moderate","4":"High","5":"Very high"},
    "health":{"1":"Very poor","2":"Poor","3":"Okay","4":"Good","5":"Very good"},
}
def intro(kicker,title,desc):
    render_hero(kicker,title,desc,compact=page!="Overview")
def profile_card(user, portal, details):
    display=str(user.get("display_name") or user.get("username") or "PIVOT user").strip()
    username=str(user.get("username") or "Username unavailable")
    initials="".join(part[0] for part in display.split()[:2]).upper() or "P"
    items="".join(
        '<div class="pivot-profile-detail"><div class="pivot-profile-detail-label">'
        f'{html.escape(str(label))}</div><div class="pivot-profile-detail-value">{html.escape(str(value))}</div></div>'
        for label,value in details
    )
    st.markdown(
        '<section class="pivot-profile-card">'
        f'<div class="pivot-profile-avatar">{html.escape(initials)}</div>'
        f'<div class="pivot-profile-main"><div class="pivot-profile-kicker">PIVOT account</div>'
        f'<div class="pivot-profile-name">{html.escape(display)}</div>'
        f'<div class="pivot-profile-handle">@{html.escape(username)}</div>'
        f'<div class="pivot-profile-badge">✦ &nbsp;{html.escape(portal)} workspace</div></div>'
        f'<div class="pivot-profile-details">{items}</div></section>',
        unsafe_allow_html=True,
    )
def load_results():
    p=Path("reports/experiments/training_results.json")
    return json.loads(p.read_text()) if p.exists() else {}
def get_cohort():
    try:return load_dataset()
    except Exception:return pd.DataFrame()
def input_form(mode,key="predict"):
    cols=MODES[mode]; sample=get_cohort()
    with st.form(key):
        values={}
        academic=[c for c in ("G1","G2","studytime","failures","schoolsup","paid","higher") if c in cols]
        wellbeing=[c for c in ("famsup","activities","romantic","famrel","freetime","goout","Dalc","Walc","health","absences") if c in cols]
        context=[c for c in cols if c not in academic+wellbeing]
        sections=[("Student and family",context,"Personal, family, and school background."),("Learning and support",academic,"Grades, study habits, and academic support."),("Wellbeing and routine",wellbeing,"Daily routine, relationships, and wellbeing.")]
        tabs=st.tabs([name for name,_,_ in sections])
        for tab,(_,fields,description) in zip(tabs,sections):
            with tab:
                st.caption(description)
                if fields is context:
                    groups=[("Personal information",[c for c in fields if c in ("school","sex","age","address")]),
                            ("Family background",[c for c in fields if c in ("famsize","Pstatus","Medu","Fedu","Mjob","Fjob","guardian")]),
                            ("School context",[c for c in fields if c in ("reason","traveltime")])]
                elif fields is academic:
                    groups=[("Learning progress",[c for c in fields if c in ("G1","G2","studytime","failures")]),
                            ("Learning support",[c for c in fields if c in ("schoolsup","paid","higher")])]
                else:
                    groups=[("Wellbeing and relationships",[c for c in fields if c in ("famsup","activities","romantic","famrel","health")]),
                            ("Daily routine",[c for c in fields if c in ("freetime","goout","Dalc","Walc","absences")])]
                grouped={feature for _,items in groups for feature in items}
                groups.extend([("Additional details",[c for c in fields if c not in grouped])] if any(c not in grouped for c in fields) else [])
                for group_name,group_fields in groups:
                    if not group_fields:
                        continue
                    st.markdown(f'<div class="pivot-form-section">{group_name}</div>',unsafe_allow_html=True)
                    form_cols=st.columns(2,gap="medium")
                    for idx,c in enumerate(group_fields):
                        numeric=(pd.api.types.is_numeric_dtype(sample[c]) if len(sample) else c in INPUT_RANGES)
                        with form_cols[idx%2]:
                            label=FEATURE_LABELS.get(c,c); help_text="Enter the student's actual information."
                            if c in ORDINAL_CHOICES:
                                choices=list(ORDINAL_CHOICES[c])
                                selected=st.selectbox(label,choices,index=None,format_func=lambda value,options=ORDINAL_CHOICES[c]:options[value],placeholder="Choose an answer",key=f"{key}-{c}",help=help_text)
                                values[c]=int(selected) if selected is not None else None
                            elif numeric:
                                bounds=INPUT_RANGES.get(c,(None,None))
                                minimum=float(bounds[0]) if bounds[0] is not None else None
                                maximum=float(bounds[1]) if bounds[1] is not None else None
                                values[c]=st.number_input(label,min_value=minimum,max_value=maximum,value=None,step=1.0,key=f"{key}-{c}",help=help_text,placeholder="Enter a value")
                            else:
                                choices=sorted(sample[c].astype(str).unique().tolist()) if len(sample) else []
                                values[c]=st.selectbox(label,choices,index=None,placeholder="Choose an answer",key=f"{key}-{c}",help=help_text)
        submitted=st.form_submit_button("Check my performance",type="primary")
    return submitted,values
def render_prediction(result, audience="student"):
    if not result:return
    band=result.get("class_name","Satisfactory")
    messages={
        "At Risk":("May benefit from extra support.","Consider checking in with this student."),
        "Satisfactory":("On a steady track.","Encourage regular review and asking for help when a topic feels difficult."),
        "Strong":("Showing a strong track.","Encourage the student to keep building on what is working."),
    }
    if result.get("disagreement"):
        title="Mixed estimate"
        message=("The grade and performance estimates differ. Check the information before using this as guidance."
                 if audience!="student" else "The grade and performance estimates differ. Ask your educator to review the information with you.")
    else:
        title,message=messages.get(band,messages["Satisfactory"])
    if audience=="student" and not result.get("disagreement"):
        title=title.replace("May benefit","You may benefit").replace("On a steady track.","Your estimate is on a steady track.").replace("Showing a strong track.","Your estimate shows a strong track.")
        message={"At Risk":"Consider discussing your next steps with a teacher.","Satisfactory":"Keep reviewing regularly and ask for help when a topic feels difficult.","Strong":"Keep building on the habits that are working for you."}.get(band,message)
    label="Your predicted performance" if audience=="student" else "Latest student estimate"
    st.markdown(
        f'<section class="pivot-result"><div><div class="pivot-result-label">{label}</div>'
        f'<div class="pivot-result-title">{title}</div><div class="pivot-result-copy">{message}</div></div></section>',
        unsafe_allow_html=True,
    )
    grade=max(0.0,min(20.0,float(result.get("grade",0))))
    st.metric("Estimated final grade",f"{grade:.0f} / 20")
    st.progress(grade/20)
    st.caption("This is an estimate from the information provided, not a final grade or a guarantee.")
    if not result.get("history_saved",True):st.info("Your estimate is ready, but it couldn’t be saved to your profile. Try again later.")

def simple_history_table(history):
    labels={"At Risk":"May need support","Satisfactory":"Steady","Strong":"Strong"}
    rows=[]
    for item in history:
        timestamp=pd.to_datetime(item.get("created_at"),errors="coerce")
        rows.append({
            "Date":timestamp.strftime("%b %d, %Y") if not pd.isna(timestamp) else "Date unavailable",
            "Prediction timing":"Before term grades" if item.get("mode")=="early" else "After term grades",
            "Estimated final grade":f"{float(item['grade']):.0f} / 20" if item.get("grade") is not None else "Unavailable",
            "Performance":"Mixed estimate · ask your educator to review" if item.get("disagreement") else labels.get(item.get("class_name"),"Unavailable"),
        })
    return pd.DataFrame(rows)

if page in {"Student Home","My Performance","Study Habits","My Attendance","My Assignments","Improvement Plan","My Profile"}:
    with worm_loader("Loading your student records…",overlay=True):
        data=call_api("/student/overview",quiet=True)
    if not data:
        intro("PIVOT / Student","Your learning space","Your progress, learning records and next steps.")
        st.warning("Your student record is not available. Ask your school administrator to check your account and class setup.")
        st.stop()
    profile=data.get("profile",{}); attendance=data.get("attendance_summary",{}); assignment=data.get("assignment_summary",{})
    history=profile.get("recent_predictions",[])
    latest=max(history,key=lambda item:item.get("created_at","")) if history else None
    if page=="Student Home":
        intro("PIVOT / Student","Your learning space","A clear view of your progress and the support available to you.")
        st.subheader(f"Hello, {active_user.get('display_name','there')}.")
        if latest:
            render_prediction(latest)
        else: st.info("No performance estimate yet. Add your information under My Performance when you are ready.")
        a,b,c=st.columns(3)
        a.metric("Attendance",f"{attendance['percentage']}%" if attendance.get("percentage") is not None else "Not recorded")
        b.metric("Assignments to finish",assignment.get("pending",0) if assignment.get("total") else "Not recorded")
        c.metric("Classes",len(data.get("classes",[])))
        st.caption("These summaries use records entered by your educator. Missing information is shown as not recorded.")
    elif page=="My Performance":
        intro("PIVOT / My Performance","Your academic progress","A simple view of the latest estimate saved to your profile.")
        if latest: render_prediction(latest)
        else: empty_state("No estimate yet","Visit Study Habits to share information and check your performance.","○")
        if history:
            section_heading("Previous estimates",eyebrow="YOUR RECORD")
            render_table(simple_history_table(sorted(history,key=lambda r:r.get("created_at",""),reverse=True)),width="stretch",hide_index=True)
    elif page=="Study Habits":
        intro("PIVOT / Study Habits","Check your performance","Share the information you know. PIVOT uses only details supported by its student model.")
        mode=st.radio("When should we estimate?",["early","full"],format_func=lambda x:"Before term grades are available" if x=="early" else "After term grades are available",horizontal=True,key="student-mode")
        section_heading("Your information","Fill in what you know. We do not prefill another learner’s details.",eyebrow="STUDENT DETAILS")
        sent,values=input_form(mode,"student-form")
        missing=[FEATURE_LABELS.get(name,name) for name,value in values.items() if value is None or pd.isna(value)] if sent else []
        if sent and missing: st.warning("Please complete the missing information: "+", ".join(missing[:8])+ (" and more." if len(missing)>8 else "."))
        elif sent:
            with worm_loader("Running your performance prediction…",overlay=True):
                result=call_api("/predict",{"mode":mode,"model":"dnn","student_id":active_user.get("student_id"),"features":values})
            if result: st.session_state["pivot_student_result"]=result
        result=st.session_state.get("pivot_student_result")
        if result: render_prediction(result)
        st.caption("This is an estimate from the information you provided, not a final grade or a guarantee.")
    elif page=="My Attendance":
        intro("PIVOT / My Attendance","Attendance","Attendance entries recorded for your classes.")
        records=data.get("attendance",[])
        if attendance.get("percentage") is not None:
            st.metric("Recorded attendance",f"{attendance['percentage']}%")
            st.progress(attendance["percentage"]/100)
            st.caption(f"{attendance.get('present',0)} classes attended · {attendance.get('absent',0)} missed · {attendance.get('recorded',0)} recorded")
        else: empty_state("No attendance recorded","Your educator has not entered attendance records yet.","○")
        if records: render_table(pd.DataFrame([{"Date":r.get("date"),"Status":"Present" if r.get("status")=="present" else "Absent"} for r in records]),width="stretch",hide_index=True)
    elif page=="My Assignments":
        intro("PIVOT / My Assignments","Assignments and marks","Review work and scores shared by your educator.")
        records=data.get("academic_records",[])
        if records:
            rows=[{"Item":r.get("title"),"Type":"Assignment" if r.get("kind")=="assignment" else "Mark","Score":f"{r.get('score')} / {r.get('max_score')}" if r.get("status")!="pending" else "Not graded","Due":r.get("due_date") or "Not set","Status":r.get("status","completed").title()} for r in records]
            render_table(pd.DataFrame(rows),width="stretch",hide_index=True)
        else: empty_state("No assignments or marks yet","Records added by your educator will appear here.","○")
    elif page=="Improvement Plan":
        intro("PIVOT / Improvement Plan","A few next steps","Suggestions based only on information available in your records.")
        features=(latest or {}).get("features",{}); steps=[]
        if features.get("absences",0)>5: steps.append("Talk with your educator about a plan for attending classes more consistently.")
        if features.get("studytime",0)<=2: steps.append("Try setting a regular weekly study time that fits your schedule.")
        if features.get("failures",0)>0: steps.append("Ask a teacher which topic to review first and what support is available.")
        if latest and latest.get("class_name")=="At Risk": steps.append("Arrange a supportive check-in with your educator to agree on one manageable goal.")
        if not latest: st.info("Complete an estimate or wait for verified school records before recommendations can be shown.")
        elif not steps: st.success("Your recorded information does not point to a specific next step right now. Keep up your current routine.")
        else:
            for idx,step in enumerate(steps,1): st.markdown(f"**{idx}.** {step}")
            st.caption("These are general suggestions from recorded information, not a diagnosis or a guarantee.")
    else:
        intro("PIVOT / Student profile","Your identity hub","Your account, school link and connected classes in one place.")
        student_classes=data.get("classes",[])
        profile_card(active_user,"Student",[("Student ID",active_user.get("student_id") or "Not linked"),("Classes",len(student_classes)),("Account", "Active")])
        left,right=st.columns([1,1.25],gap="large")
        with left:
            with st.container(border=True):
                section_heading("Personal details","Change the name shown in your PIVOT workspace.",eyebrow="ACCOUNT SETTINGS")
                with st.form("student-profile-update"):
                    display=st.text_input("Display name",value=active_user.get("display_name",""))
                    save_profile=st.form_submit_button("Save changes",type="primary")
                if save_profile:
                    updated=call_api("/auth/profile",{"display_name":display},method="PATCH")
                    if updated:
                        st.session_state["pivot_user"]=updated; active_user=updated; st.success("Your profile was saved.")
        with right:
            with st.container(border=True):
                section_heading("Your classes",eyebrow="SCHOOL CONNECTION")
                if student_classes:
                    render_table(pd.DataFrame([{k:v for k,v in row.items() if k in ("name","subject")} for row in student_classes]),hide_index=True,width="stretch")
                else:
                    empty_state("No class linked yet","Ask your school administrator to connect your student account to a class.")
elif page=="Batch Predictions":
    intro("PIVOT / Batch Predictions","Estimate a class together","Upload one row per student. Every row must include a student ID and all required model inputs.")
    if role=="educator":
        st.info("Student IDs must belong to a class assigned to your account. An administrator can add students to your classes.")
    mode=st.radio("Prediction timing",["early","full"],format_func=lambda value:"Before term grades (early)" if value=="early" else "After term grades (full)",horizontal=True,key="batch-prediction-mode")
    template=pd.DataFrame(columns=["student_id",*MODES[mode]]).to_csv(index=False).encode("utf-8")
    st.download_button("Download CSV template",template,file_name=f"pivot_{mode}_batch_template.csv",mime="text/csv")
    upload=st.file_uploader("Choose a student CSV",type=["csv"],key="batch-prediction-file",help="Maximum 500 students. Include student_id and the fields shown in the template.")
    if not upload:
        empty_state("No file selected","Download the template, fill it with each student's actual details, and upload it here.","⇧")
    else:
        upload_hash=hashlib.sha256(upload.getvalue()).hexdigest()
        try:
            batch_frame=pd.read_csv(upload,dtype={"student_id":"string"})
            if batch_frame.empty:
                st.warning("The CSV has column names but no student rows.")
            elif len(batch_frame)>500:
                st.error("Upload up to 500 students at a time.")
            else:
                missing_columns=set(["student_id",*MODES[mode]])-set(batch_frame.columns)
                if missing_columns:
                    st.error("The file is missing required columns. Download the template and add every listed field.")
                elif batch_frame[["student_id",*MODES[mode]]].isna().any().any():
                    st.error("Some student IDs or required details are blank. Complete those cells before continuing.")
                elif batch_frame["student_id"].astype(str).str.strip().eq("").any():
                    st.error("Every student row needs a valid student ID.")
                elif batch_frame["student_id"].astype(str).str.strip().duplicated().any():
                    st.error("Each student ID must appear only once in the file.")
                else:
                    st.caption(f"{len(batch_frame):,} student records are ready. Extra columns will be ignored.")
                    if st.button("Create DNN estimates",type="primary",key="run-batch-predictions"):
                        records=batch_frame[["student_id",*MODES[mode]]].to_dict("records")
                        with worm_loader("Running performance predictions…",overlay=True):
                            response=call_api("/predict/batch",{"mode":mode,"model":"dnn","records":records},timeout=180)
                        if response:
                            st.session_state["pivot_batch_predictions"]={"hash":upload_hash,"mode":mode,"predictions":response["predictions"]}
                    saved=st.session_state.get("pivot_batch_predictions")
                    if saved and saved["hash"]==upload_hash and saved["mode"]==mode:
                        predictions=saved["predictions"]
                        output=pd.DataFrame([{"Student ID":item.get("student_id"),"Estimated performance":"Mixed estimate · ask educator to review" if item.get("disagreement") else {"At Risk":"May need support","Satisfactory":"Steady","Strong":"Strong"}.get(item.get("class_name"),"Review needed"),"Estimated final grade":f"{float(item['grade']):.0f} / 20" if item.get("grade") is not None else "Unavailable","Saved to profile":"Yes" if item.get("history_saved") else "No"} for item in predictions])
                        section_heading("Student estimates",eyebrow="RESULTS")
                        render_table(output,width="stretch",hide_index=True)
                        st.download_button("Download estimates",output.to_csv(index=False).encode("utf-8"),file_name="pivot_batch_estimates.csv",mime="text/csv")
        except (UnicodeDecodeError,pd.errors.ParserError) as exc:
            st.error(f"We couldn't read that CSV. Check that it is a valid comma-separated file. ({exc})")
elif page in {"Educator Overview","My Classes","Student Management","Attendance Management","Marks & Assessments","Academic Insights","Educator Profile"}:
    if page!="Educator Profile":
        intro("PIVOT / Educator","Your classes and learners","Record progress, attendance and coursework for the classes assigned to you.")
    with worm_loader("Loading your classes and student summaries…",overlay=True):
        overview=call_api("/educator/overview",quiet=True)
        classes=call_api("/educator/classes",quiet=True)
    if overview is None or classes is None:
        st.warning("Class information is temporarily unavailable. Check the API and Atlas connection, then try again.")
        st.stop()
    class_rows=classes.get("classes",[])
    if page in {"Educator Overview","Educator Profile"}:
        if page=="Educator Profile":
            intro("PIVOT / Educator profile","Your teaching identity","Your account and assigned classes, gathered in one workspace.")
            profile_card(active_user,"Educator",[("Assigned classes",len(class_rows)),("Account","Active"),("Workspace access","Educator")])
            left,right=st.columns([1,1.25],gap="large")
            with left:
                with st.container(border=True):
                    section_heading("Personal details","Update the name shown to your classes.",eyebrow="ACCOUNT SETTINGS")
                    with st.form("educator-profile-update"):
                        display=st.text_input("Display name",value=active_user.get("display_name",""))
                        save_profile=st.form_submit_button("Save changes",type="primary")
                    if save_profile:
                        updated=call_api("/auth/profile",{"display_name":display},method="PATCH")
                        if updated: st.session_state["pivot_user"]=updated; active_user=updated; st.success("Your profile was saved.")
            with right:
                with st.container(border=True):
                    section_heading("Assigned classes",eyebrow="TEACHING SPACE")
                    if class_rows:
                        render_table(pd.DataFrame([{k:v for k,v in row.items() if k in ("name","subject","academic_year")} for row in class_rows]),hide_index=True,width="stretch")
                    else:
                        empty_state("No classes assigned","An administrator can assign classes to your educator account.")
        else:
            a,b,c=st.columns(3); a.metric("Assigned classes",len(class_rows)); b.metric("Students",overview.get("student_count",0)); c.metric("Latest estimates",overview.get("latest_predictions",0))
            att=overview.get("attendance_summary",{}); asg=overview.get("assignment_summary",{})
            d,e=st.columns(2); d.metric("Recorded attendance",f"{att['percentage']}%" if att.get("percentage") is not None else "Not recorded"); e.metric("Pending assignments",asg.get("pending",0) if asg.get("total") else "Not recorded")
            st.caption("Only assigned classes and entered records are included.")
            counts=overview.get("support_counts",{})
            if counts:
                fig=px.bar(x=list(counts),y=list(counts.values()),labels={"x":"Student progress","y":"Students"},title="Latest student progress",color_discrete_sequence=chart_colors()[:1])
                fig.update_layout(showlegend=False); fig.update_yaxes(dtick=1,title=None); st.plotly_chart(chart_theme(fig,280),width="stretch",config={"displaylogo":False})
            if class_rows: render_table(pd.DataFrame([{k:v for k,v in row.items() if k in ("name","subject","academic_year")} for row in class_rows]),hide_index=True,width="stretch")
    elif not class_rows:
        empty_state("No classes assigned","Ask an administrator to create a class and assign it to your account.","○")
    elif page=="My Classes":
        st.dataframe(pd.DataFrame([{k:v for k,v in row.items() if k in ("name","subject","academic_year")} for row in class_rows]),hide_index=True,use_container_width=True)
    else:
        class_options={f"{r['name']} · {r['subject']}":r for r in class_rows}
        chosen=st.selectbox("Choose a class",list(class_options),key="educator-class")
        classroom=class_options[chosen]; cid=classroom["class_id"]
        roster=call_api(f"/educator/classes/{cid}/students",quiet=True) or {}; profiles=roster.get("students",[])
        student_ids=[r.get("student_id") for r in profiles if r.get("student_id")]
        if page=="Student Management":
            section_heading("Class roster",eyebrow="STUDENTS")
            if profiles:
                student_search=st.text_input("Find a student by ID",placeholder="Type a student ID",key=f"student-search-{cid}").strip().casefold()
                visible_profiles=[p for p in profiles if student_search in p.get("student_id","").casefold()]
                rows=[]
                for profile in visible_profiles:
                    estimates=profile.get("recent_predictions",[]); newest=max(estimates,key=lambda x:x.get("created_at","")) if estimates else None
                    band=("Review estimate" if newest.get("disagreement") else {"At Risk":"May need support","Satisfactory":"Steady","Strong":"Strong"}.get(newest.get("class_name"),"Not available")) if newest else "Not available"
                    rows.append({"Student ID":profile.get("student_id"),"Latest estimate":band,"Saved estimates":len(estimates)})
                render_table(pd.DataFrame(rows),hide_index=True,width="stretch")
                visible_ids=[p["student_id"] for p in visible_profiles]
                if not visible_ids:
                    st.info("No student ID matches that search.")
                else:
                    selected_student=st.selectbox("Open a student profile",visible_ids,key=f"educator-profile-{cid}")
                    with worm_loader("Loading this student’s profile…",overlay=True):
                        detail=call_api(f"/students/{selected_student}",quiet=True)
                    if detail:
                        st.markdown(f"### {selected_student}")
                        history=detail.get("recent_predictions",[])
                        if history: render_prediction(max(history,key=lambda r:r.get("created_at","")),audience="educator")
                        else: st.info("No performance estimate has been saved for this student yet.")
                        student_att=[r for r in (call_api(f"/educator/classes/{cid}/attendance",quiet=True) or {}).get("attendance",[]) if r.get("student_id")==selected_student]
                        if student_att:
                            present=sum(r.get("status")=="present" for r in student_att)
                            st.metric("Recorded attendance",f"{round(100*present/len(student_att))}%",f"{present} present of {len(student_att)} records")
                        else: st.caption("Attendance has not been recorded for this student in this class.")
            else: empty_state("No students in this class","An administrator can assign student accounts to this class.","○")
        elif page=="Attendance Management":
            section_heading(f"Attendance · {classroom['name']}",eyebrow="CLASS RECORDS")
            if not student_ids: st.info("Assign students to this class before recording attendance.")
            else:
                with st.form(f"attendance-{cid}"):
                    date=st.date_input("Attendance date")
                    saved=call_api(f"/educator/classes/{cid}/attendance",quiet=True,params={"date":date.isoformat()}) or {}
                    old={r.get("student_id"):r.get("status") for r in saved.get("attendance",[])}
                    statuses={sid:st.selectbox(sid,["present","absent"],index=0 if old.get(sid,"present")=="present" else 1,format_func=str.title,key=f"att-{cid}-{sid}") for sid in student_ids}
                    save=st.form_submit_button("Save attendance",type="primary")
                if save:
                    result=call_api(f"/educator/classes/{cid}/attendance",{"date":date.isoformat(),"records":[{"student_id":sid,"status":value} for sid,value in statuses.items()]})
                    if result: st.success(f"Attendance saved for {result['saved']} students.")
                existing=call_api(f"/educator/classes/{cid}/attendance",quiet=True) or {}
                if existing.get("attendance"): render_table(pd.DataFrame(existing["attendance"])[[c for c in ("date","student_id","status") if c in existing["attendance"][0]]],hide_index=True,width="stretch")
        elif page=="Marks & Assessments":
            section_heading(f"Add a mark or assignment · {classroom['name']}",eyebrow="CLASS RECORDS")
            if not student_ids: st.info("Assign students to this class first.")
            else:
                with st.form(f"academic-{cid}"):
                    sid=st.selectbox("Student",student_ids); title=st.text_input("Item name"); kind=st.selectbox("Record type",["mark","assignment"],format_func=str.title)
                    score=st.number_input("Score",min_value=0.0,value=0.0); max_score=st.number_input("Maximum score",min_value=0.1,value=20.0); due=st.text_input("Due date (optional)",placeholder="YYYY-MM-DD"); status=st.selectbox("Status",["completed","pending"],format_func=str.title)
                    submit=st.form_submit_button("Save record",type="primary")
                if submit:
                    result=call_api(f"/educator/classes/{cid}/records",{"student_id":sid,"title":title,"kind":kind,"score":score,"max_score":max_score,"due_date":due or None,"status":status})
                    if result: st.success("Record saved.")
                records=call_api(f"/educator/classes/{cid}/records",quiet=True) or {}
                record_rows=records.get("records",[])
                if record_rows:
                    render_table(pd.DataFrame([{k:r.get(k) for k in ("title","student_id","kind","score","max_score","due_date","status")} for r in record_rows]),hide_index=True,width="stretch")
                    selected_record=st.selectbox("Correct a saved record",record_rows,format_func=lambda r:f"{r['title']} · {r['student_id']}",key=f"record-edit-{cid}")
                    with st.form(f"record-update-{cid}"):
                        edit_sid=st.selectbox("Student",student_ids,index=student_ids.index(selected_record["student_id"]) if selected_record["student_id"] in student_ids else 0,key=f"edit-sid-{cid}")
                        edit_title=st.text_input("Item name",value=selected_record.get("title","")); edit_kind=st.selectbox("Record type",["mark","assignment"],index=0 if selected_record.get("kind")=="mark" else 1,key=f"edit-kind-{cid}")
                        edit_max=float(selected_record.get("max_score",20)); edit_max=max(edit_max,0.1)
                        edit_score=st.number_input("Score",min_value=0.0,max_value=edit_max,value=min(float(selected_record.get("score",0)),edit_max),key=f"edit-score-{cid}")
                        edit_due=st.text_input("Due date (optional)",value=selected_record.get("due_date") or "",key=f"edit-due-{cid}"); edit_status=st.selectbox("Status",["completed","pending"],index=0 if selected_record.get("status")=="completed" else 1,key=f"edit-status-{cid}")
                        update_record=st.form_submit_button("Save correction")
                    if update_record:
                        updated=call_api(f"/educator/classes/{cid}/records/{selected_record['record_id']}",{"student_id":edit_sid,"title":edit_title,"kind":edit_kind,"score":edit_score,"max_score":edit_max,"due_date":edit_due or None,"status":edit_status},method="PUT")
                        if updated: st.success("Record corrected."); st.rerun()
                    confirm_delete=st.checkbox("I confirm this record should be deleted",key=f"confirm-delete-{selected_record['record_id']}")
                    if st.button("Delete this record",disabled=not confirm_delete,key=f"delete-record-{selected_record['record_id']}"):
                        deleted=call_api(f"/educator/classes/{cid}/records/{selected_record['record_id']}",method="DELETE")
                        if deleted: st.success("Record deleted."); st.rerun()
        else:
            records=call_api(f"/educator/classes/{cid}/records",quiet=True) or {}; attendance_data=call_api(f"/educator/classes/{cid}/attendance",quiet=True) or {}
            recs=records.get("records",[]); ats=attendance_data.get("attendance",[])
            present=sum(r.get("status")=="present" for r in ats)
            completed=sum(r.get("kind")=="assignment" and r.get("status")=="completed" for r in recs)
            assignments=sum(r.get("kind")=="assignment" for r in recs)
            a,b,c=st.columns(3); a.metric("Marks and assignments",len(recs)); b.metric("Recorded attendance",f"{round(100*present/len(ats))}%" if ats else "Not recorded"); c.metric("Assignments completed",f"{completed} / {assignments}" if assignments else "Not recorded")
            if recs: render_table(pd.DataFrame([{k:r.get(k) for k in ("title","student_id","kind","score","max_score","status")} for r in recs]),hide_index=True,width="stretch")
            else: st.info("No classwork has been recorded yet.")
elif page in {"Admin Overview","User Management","Class Management","Academic Management","Institutional Analytics","Model Monitoring","Settings"}:
    intro("PIVOT / Administrator","Institution management","Manage access and review school records with clear boundaries.")
    with worm_loader("Loading institutional analytics…",overlay=True):
        overview=call_api("/admin/overview",quiet=True)
    if overview is None:
        st.warning("Institution information is temporarily unavailable. Check the API and Atlas connection, then try again.")
        st.stop()
    if page=="Admin Overview":
        counts=overview.get("users",{}); a,b,c,d=st.columns(4); a.metric("Students",counts.get("student",0)); b.metric("Educators",counts.get("educator",0)); c.metric("Classes",overview.get("classes",0)); d.metric("Latest estimates",overview.get("latest_predictions",0))
        system=overview.get("system",{}); st.success("Prediction service is ready." if system.get("artifacts") else "Prediction model artifacts need attention.")
    elif page=="User Management":
        section_heading("Create an account",eyebrow="ACCESS")
        with st.form("admin-create-user"):
            username=st.text_input("Username"); display=st.text_input("Display name"); role_new=st.selectbox("Account type",["student","educator","admin"],format_func=str.title); password=st.text_input("Temporary password (12+ characters)",type="password"); sid=st.text_input("Student profile ID (students only)")
            create=st.form_submit_button("Create account",type="primary")
        if create:
            created=call_api("/admin/users",{"username":username,"display_name":display,"role":role_new,"password":password,"student_id":sid or None})
            if created: st.success(f"Account created for {created['display_name']}.")
        users=call_api("/admin/users",quiet=True) or {}
        if users.get("users"):
            render_table(pd.DataFrame([{k:u.get(k) for k in ("display_name","username","role","student_id","active")} for u in users["users"]]),hide_index=True,width="stretch")
            selected_user=st.selectbox("Manage account",users["users"],format_func=lambda u:f"{u['display_name']} · {u['role']}",key="admin-account-select")
            with st.form(f"edit-user-{selected_user['user_id']}"):
                edit_name=st.text_input("Display name",value=selected_user.get("display_name",""))
                role_choices=["student","educator","admin"]
                edit_role=st.selectbox("Role",role_choices,index=role_choices.index(selected_user.get("role","student")))
                edit_student_id=st.text_input("Student profile ID",value=selected_user.get("student_id") or "",disabled=selected_user.get("role")=="student",help="Student IDs are fixed after records are linked. Required when assigning the student role.")
                save_user=st.form_submit_button("Save account details")
            if save_user:
                updated=call_api(f"/admin/users/{selected_user['user_id']}",{"display_name":edit_name,"role":edit_role,"student_id":edit_student_id or None},method="PUT")
                if updated: st.success("Account details updated. If the role changed, assign the account to the appropriate class again."); st.rerun()
            if selected_user["user_id"]!=active_user["user_id"]:
                target_active=st.selectbox("Account access",[True,False],index=0 if selected_user.get("active",True) else 1,format_func=lambda value:"Active" if value else "Deactivated",key=f"active-{selected_user['user_id']}")
                if target_active!=selected_user.get("active",True) and st.checkbox("Confirm this access change",key=f"confirm-active-{selected_user['user_id']}") and st.button("Save account access",key=f"save-active-{selected_user['user_id']}"):
                    changed=call_api(f"/admin/users/{selected_user['user_id']}/active",method="PATCH",params={"active":str(target_active).lower()})
                    if changed: st.success("Account access updated."); st.rerun()
    elif page=="Class Management":
        with st.form("admin-create-class"):
            name=st.text_input("Class name"); subject=st.text_input("Subject"); year=st.text_input("Academic year",placeholder="2026-2027"); create=st.form_submit_button("Create class",type="primary")
        if create:
            out=call_api("/admin/classes",{"name":name,"subject":subject,"academic_year":year})
            if out: st.success(f"Class {name} created.")
        class_data=call_api("/admin/classes",quiet=True) or {}; user_data=call_api("/admin/users",quiet=True) or {}; all_classes=class_data.get("classes",[]); all_users=user_data.get("users",[])
        if all_classes:
            st.dataframe(pd.DataFrame([{k:r.get(k) for k in ("name","subject","academic_year")} for r in all_classes]),hide_index=True,use_container_width=True)
            selected_class=st.selectbox("Class to assign",all_classes,format_func=lambda r:f"{r['name']} · {r['subject']}",key="admin-class-select")
            with st.form(f"edit-class-{selected_class['class_id']}"):
                edit_class_name=st.text_input("Class name",value=selected_class.get("name","")); edit_subject=st.text_input("Subject",value=selected_class.get("subject","")); edit_year=st.text_input("Academic year",value=selected_class.get("academic_year",""))
                save_class=st.form_submit_button("Save class details")
            if save_class:
                updated=call_api(f"/admin/classes/{selected_class['class_id']}",{"name":edit_class_name,"subject":edit_subject,"academic_year":edit_year},method="PUT")
                if updated: st.success("Class details updated."); st.rerun()
            educators=[u for u in all_users if u.get("role")=="educator"]; students=[u for u in all_users if u.get("role")=="student"]
            with st.form("admin-assign-educator"):
                e=st.selectbox("Educator",educators,format_func=lambda u:u["display_name"]) if educators else None
                assign_e=st.form_submit_button("Assign educator")
            if assign_e and e:
                out=call_api(f"/admin/classes/{selected_class['class_id']}/educators",{"user_id":e["user_id"]})
                if out: st.success("Educator assigned.")
            with st.form("admin-assign-student"):
                s=st.selectbox("Student",students,format_func=lambda u:f"{u['display_name']} · {u.get('student_id','')}") if students else None
                assign_s=st.form_submit_button("Assign student")
            if assign_s and s:
                out=call_api(f"/admin/classes/{selected_class['class_id']}/students",{"user_id":s["user_id"]})
                if out: st.success("Student assigned.")
            assigned_educators=[u for u in educators if u.get("user_id") in selected_class.get("educator_ids",[])]
            assigned_students=[u for u in students if u.get("student_id") in selected_class.get("student_ids",[])]
            if assigned_educators:
                with st.form("admin-remove-educator"):
                    remove_e=st.selectbox("Remove educator",assigned_educators,format_func=lambda u:u["display_name"])
                    confirm_remove_e=st.checkbox("Confirm this class access change")
                    remove_educator=st.form_submit_button("Remove educator from class",disabled=not confirm_remove_e)
                if remove_educator:
                    out=call_api(f"/admin/classes/{selected_class['class_id']}/educators/{remove_e['user_id']}",method="DELETE")
                    if out: st.success("Educator removed from this class."); st.rerun()
            if assigned_students:
                with st.form("admin-remove-student"):
                    remove_s=st.selectbox("Remove student",assigned_students,format_func=lambda u:f"{u['display_name']} · {u.get('student_id','')}")
                    confirm_remove_s=st.checkbox("Confirm this class access change")
                    remove_student=st.form_submit_button("Remove student from class",disabled=not confirm_remove_s)
                if remove_student:
                    out=call_api(f"/admin/classes/{selected_class['class_id']}/students/{remove_s['user_id']}",method="DELETE")
                    if out: st.success("Student removed from this class."); st.rerun()
        else: st.info("Create a class before assigning accounts.")
    elif page=="Academic Management":
        attendance_data=call_api("/admin/attendance",quiet=True) or {}; record_data=call_api("/admin/academic-records",quiet=True) or {}
        a,b=st.columns(2); a.metric("Attendance entries",len(attendance_data.get("attendance",[]))); b.metric("Academic records",len(record_data.get("records",[])))
        if record_data.get("records"): render_table(pd.DataFrame([{k:r.get(k) for k in ("title","student_id","class_id","kind","score","max_score","status")} for r in record_data["records"]]),hide_index=True,width="stretch")
        if attendance_data.get("attendance"): render_table(pd.DataFrame([{k:r.get(k) for k in ("date","student_id","class_id","status")} for r in attendance_data["attendance"]]),hide_index=True,width="stretch")
        if not record_data.get("records") and not attendance_data.get("attendance"): st.info("School records will appear here after educators enter them.")
    elif page=="Institutional Analytics":
        performance=overview.get("performance",{}); a,b,c=st.columns(3); a.metric("May need support",performance.get("At Risk",0)); b.metric("Steady",performance.get("Satisfactory",0)); c.metric("Strong",performance.get("Strong",0))
        if performance:
            fig=px.bar(x=list(performance),y=list(performance.values()),labels={"x":"Latest estimate","y":"Students"},title="Latest student performance overview",color_discrete_sequence=chart_colors()[:1]); fig.update_layout(showlegend=False); fig.update_yaxes(dtick=1,title=None); st.plotly_chart(chart_theme(fig,280),width="stretch",config={"displaylogo":False})
        st.caption("Counts use the latest saved estimate for each profile.")
        attendance_data=call_api("/admin/attendance",quiet=True) or {}; attendance_rows=attendance_data.get("attendance",[])
        if attendance_rows:
            present=sum(r.get("status")=="present" for r in attendance_rows)
            st.metric("Recorded attendance",f"{round(100*present/len(attendance_rows))}%",f"{present} present of {len(attendance_rows)} recorded entries")
            class_data=call_api("/admin/classes",quiet=True) or {}; class_names={r.get("class_id"):r.get("name",r.get("class_id")) for r in class_data.get("classes",[])}
            by_class={}
            for row in attendance_rows:
                key=row.get("class_id")
                if key:
                    by_class.setdefault(key,[0,0]); by_class[key][1]+=1; by_class[key][0]+=row.get("status")=="present"
            if by_class:
                chart_data=pd.DataFrame([{"Class":class_names.get(key,key),"Attendance":round(100*count[0]/count[1])} for key,count in by_class.items()])
                fig=px.bar(chart_data,x="Class",y="Attendance",title="Recorded attendance by class",labels={"Attendance":"Present entries (%)"},range_y=[0,100],color_discrete_sequence=chart_colors()[:1]); fig.update_layout(showlegend=False); st.plotly_chart(chart_theme(fig,280),width="stretch",config={"displaylogo":False})
        else: st.info("Attendance analytics will appear after educators enter attendance.")
    elif page=="Settings":
        st.write(f"**Administrator:** {active_user.get('display_name')} · {active_user.get('username')}")
        system=overview.get("system",{}); first,second=st.columns(2)
        first.metric("Database",system.get("database","Unavailable").title())
        second.metric("Prediction artifacts","Ready" if system.get("artifacts") else "Needs attention")
        section_heading("Access rules",eyebrow="PERMISSIONS")
        st.markdown("- **Students** can view their own profile, attendance, assignments and estimates.\n- **Educators** can work with students in classes assigned to them.\n- **Administrators** can manage accounts, classes and institutional records.")
        st.caption("Use the Light/Dark control in the top bar to change appearance. Update account access in User Management.")
    elif page=="Model Monitoring":
        intro("PIVOT / Advanced ML","Model monitoring","Technical evaluation details for administrators and project reviewers.")
    if page=="Model Monitoring":
        results=load_results(); report_dir=Path("reports/experiments")
        mlflow_status=results.get("mlflow_status",{})
        if mlflow_status:st.caption(f"MLflow tracking · {mlflow_status.get('status','status unavailable')} · {mlflow_status.get('runs',0)} recorded runs")
        evidence_tab,analysis_tab,explain_tab=st.tabs(["Model evidence","Feature & subgroup analysis","Explanations & run record"])
        with evidence_tab:
            section_heading("Evaluation comparison","Held-out and recorded metrics from the existing experiment results.",eyebrow="MODEL EVIDENCE")
            rows=[]
            for mode in MODES:
                rf_reg=results.get(f"{mode}_rf_regression",{}); rf_cls=results.get(f"{mode}_rf_classification",{})
                rows.append({"Model":"Random Forest","Mode":mode.title(),"MAE":rf_reg.get("mae"),"RMSE":rf_reg.get("rmse"),"R²":rf_reg.get("r2"),"Accuracy":rf_cls.get("accuracy"),"Macro F1":rf_cls.get("macro_f1")})
                dnn_key=next((key for key in results if key.startswith(f"{mode}_dnn_")),None)
                dnn=results.get(dnn_key,{}) if dnn_key else {}
                reg=dnn.get("regression",{}); cls=dnn.get("classification",{})
                rows.append({"Model":"Multi-task DNN","Mode":mode.title(),"MAE":reg.get("mae"),"RMSE":reg.get("rmse"),"R²":reg.get("r2"),"Accuracy":cls.get("accuracy"),"Macro F1":cls.get("macro_f1")})
            available=[row for row in rows if row["MAE"] is not None or row["Accuracy"] is not None]
            if available:render_table(pd.DataFrame(available).round(3),hide_index=True,width="stretch")
            else:empty_state("No evaluation results","Run the training command to create model evidence.","∅")
            group_path=report_dir/"feature_groups.json"
            if group_path.exists():
                group_data=json.loads(group_path.read_text(encoding="utf-8")); group_rows=[]
                for name,item in group_data.items():
                    metrics=item.get("metrics",{}); parts=name.split("_")
                    group_rows.append({"Mode":parts[0].title(),"Feature group":" ".join(parts[1:-1]).title(),"Task":parts[-1].title(),"MAE":metrics.get("mae"),"RMSE":metrics.get("rmse"),"R²":metrics.get("r2"),"Accuracy":metrics.get("accuracy"),"Macro F1":metrics.get("macro_f1")})
                with st.expander("Feature-group experiment comparison"):
                    render_table(pd.DataFrame(group_rows).round(3),hide_index=True,width="stretch")
            for filename,title in [("feature_groups.json","Feature-group experiment records"),("ablation_results.json","Architecture validation ablation"),("single_task_results.json","Single-task vs multi-task validation")]:
                report=report_dir/filename
                if report.exists():
                    report_data=json.loads(report.read_text(encoding="utf-8"))
                    if filename=="ablation_results.json":
                        ablation_rows=[]
                        for key,value in report_data.items():
                            reg=value.get("validation_regression",{}); cls=value.get("validation_classification",{})
                            ablation_rows.append({"Variant":key,"MAE":reg.get("mae"),"RMSE":reg.get("rmse"),"R²":reg.get("r2"),"Accuracy":cls.get("accuracy"),"Macro F1":cls.get("macro_f1")})
                        with st.expander(title):
                            render_table(pd.DataFrame(ablation_rows).round(3),hide_index=True,width="stretch")
                            st.json(report_data,expanded=False)
                    elif filename=="single_task_results.json":
                        task_rows=[]
                        for key,value in report_data.items():
                            metric=value.get("validation",{}); parts=key.split("_")
                            task_rows.append({"Mode":parts[0].title(),"Task":parts[1].title(),"MAE":metric.get("mae"),"RMSE":metric.get("rmse"),"R²":metric.get("r2"),"Accuracy":metric.get("accuracy"),"Macro F1":metric.get("macro_f1")})
                        with st.expander(title):
                            render_table(pd.DataFrame(task_rows).round(3),hide_index=True,width="stretch")
                            st.json(report_data,expanded=False)
                    else:
                        with st.expander(title):st.json(report_data,expanded=False)
        with analysis_tab:
            section_heading("Development feature rankings","Recorded mutual information and permutation scores from the development split.",eyebrow="FEATURE ANALYSIS")
            feature_path=report_dir/"feature_selection.json"
            if feature_path.exists():
                feature_data=json.loads(feature_path.read_text(encoding="utf-8"))
                selector_col,task_col,score_col=st.columns(3)
                rank_mode=selector_col.selectbox("Pipeline",["full","early"],format_func=lambda x:x.title(),key="rank-mode")
                rank_task=task_col.selectbox("Task",["regression","classification"],format_func=lambda x:x.title(),key="rank-task")
                score_type=score_col.selectbox("Ranking method",["mutual_information_top20","permutation_top20"],format_func=lambda x:"Mutual information" if x.startswith("mutual") else "Permutation importance",key="rank-score")
                ranking=feature_data[rank_mode][rank_task][score_type]
                score_key="score" if score_type.startswith("mutual") else "score_mean"
                rank_df=pd.DataFrame([{"Feature":item["feature"],"Score":item[score_key],"SD":item.get("score_std",0)} for item in ranking[:15]])
                rank_df=rank_df.sort_values("Score",ascending=True)
                rank_fig=px.bar(rank_df,x="Score",y="Feature",orientation="h",color_discrete_sequence=[chart_colors()[0]],error_x="SD" if score_type.startswith("permutation") else None,labels={"Score":"Recorded score","Feature":"Feature"},title=f"{rank_mode.title()} · {rank_task.title()} · {'Mutual information' if score_type.startswith('mutual') else 'Permutation importance'}")
                rank_fig.update_traces(hovertemplate="%{y}<br>Score: %{x:.3f}<extra></extra>")
                st.plotly_chart(chart_theme(rank_fig,max(360,len(rank_df)*26)),width="stretch",config={"displaylogo":False,"responsive":True})
                with st.expander("Full feature ranking records"):st.json(feature_data,expanded=False)
            else:empty_state("Feature rankings unavailable","No feature-selection report was found.","∅")
            fairness_path=report_dir/"fairness.json"
            if fairness_path.exists():
                section_heading("Subgroup performance · Random Forest","Held-out subgroup summaries; group sizes are shown alongside metrics.",eyebrow="SUBGROUP ANALYSIS")
                fdata=json.loads(fairness_path.read_text(encoding="utf-8")); frows=[{"Mode":m.title(),**row} for m,items in fdata.items() for row in items]
                render_table(pd.DataFrame(frows).rename(columns={"feature":"Feature","group":"Group","n":"N","mae":"MAE","recall_macro":"Macro recall"}).round(3),hide_index=True,width="stretch")
            interactions_path=report_dir/"interactions.json"
            if interactions_path.exists():
                section_heading("Pairwise partial-dependence probe","Largest recorded pairwise interaction scores.",eyebrow="INTERACTIONS")
                interaction_data=json.loads(interactions_path.read_text(encoding="utf-8"))
                interaction_rows=[{"Mode":mode.title(),"Feature pair":" × ".join(item["features"]),"Interaction RMS":item["pdp_interaction_rms"]} for mode,items in interaction_data.items() for item in items]
                if interaction_rows:
                    interaction_df=pd.DataFrame(interaction_rows).sort_values("Interaction RMS")
                    palette=chart_colors()
                    interaction_fig=px.bar(interaction_df,x="Interaction RMS",y="Feature pair",color="Mode",orientation="h",color_discrete_sequence=[palette[0],palette[2]],labels={"Interaction RMS":"Partial-dependence interaction RMS"},title="Recorded pairwise interaction scores")
                    interaction_fig.update_traces(hovertemplate="%{y}<br>RMS: %{x:.4f}<extra></extra>")
                    st.plotly_chart(chart_theme(interaction_fig,max(350,len(interaction_df)*21)),width="stretch",config={"displaylogo":False,"responsive":True})
                with st.expander("View interaction records"):st.json(interaction_data,expanded=False)
        with explain_tab:
            section_heading("Local explanation example · LIME","Recorded local perturbation explanation and its caution statement.",eyebrow="EXPLAINABILITY")
            lime_path=report_dir/"lime_full_row0.json"
            if lime_path.exists():
                lime=json.loads(lime_path.read_text(encoding="utf-8"))
                if lime.get("explanation"):
                    lime_df=pd.DataFrame(lime["explanation"])
                    if {"rule","weight"}.issubset(lime_df.columns):
                        lime_df=lime_df.sort_values("weight")
                        lime_scale=chart_colors()
                        lime_fig=px.bar(lime_df,x="weight",y="rule",orientation="h",color="weight",color_continuous_scale=lime_scale,labels={"weight":"Local explanation weight","rule":"Feature condition"},title="Recorded LIME explanation")
                        lime_fig.update_coloraxes(showscale=False)
                        st.plotly_chart(chart_theme(lime_fig,max(320,len(lime_df)*28)),width="stretch",config={"displaylogo":False,"responsive":True})
                st.caption(lime.get("caution",""))
                with st.expander("View raw LIME record"):st.json(lime,expanded=False)
            else:empty_state("LIME example unavailable","No local explanation record was found.","∅")
            section_heading("Full run record","Expandable source record from the completed training run.",eyebrow="EXPERIMENT RECORD")
            if results:st.json(results,expanded=False)
            else:empty_state("No training run record","Run training to populate experiment metadata.","∅")
