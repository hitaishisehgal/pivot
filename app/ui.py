"""Shared PIVOT design system, chart palette, and theme-aware components."""
import streamlit as st

MIDNIGHT = "#201A35"
DEEP_TEAL = "#1B1530"
TEAL = "#168A90"
BLUE_GREY = "#817894"
WARM_CREAM = "#F4F2FA"
BURNT_ORANGE = "#FF7E98"

LIGHT_CHART_COLORS = ["#7654D6", "#168A90", "#E77088", "#A8C94A", "#A99CBD"]
DARK_CHART_COLORS = ["#B49AFF", "#55DED4", "#FF8FA4", "#D8F477", "#F5EEFF"]


def chart_colors():
    return DARK_CHART_COLORS if st.session_state.get("pivot_theme", "light") == "dark" else LIGHT_CHART_COLORS


def inject_theme(theme="light"):
    """Inject the single PIVOT component stylesheet for the active mode."""
    dark = theme == "dark"
    tokens = (
        "--pivot-bg:#100D1C;--pivot-surface:#19152A;--pivot-card:#211C37;--pivot-raised:#2C2546;"
        "--pivot-primary:#B49AFF;--pivot-sidebar:#151024;--pivot-sidebar-text:#F5F0FF;--pivot-sidebar-muted:#BEB4D5;--pivot-accent:#55DED4;--pivot-teal:#55DED4;"
        "--pivot-heading:#F5F0FF;--pivot-deep-teal:#F5F0FF;--pivot-rose:#FF8FA4;--pivot-text:#F0EBFA;--pivot-muted:#C1B9D3;--pivot-border:#3A3154;"
        "--pivot-input:#19152A;--pivot-placeholder:#BEB4D5;--pivot-hover:#32294D;--pivot-focus:rgba(180,154,255,.3);--pivot-shadow:rgba(3,1,12,.3);--pivot-nav-active:#B49AFF;--pivot-nav-active-text:#18112B"
        if dark else
        "--pivot-bg:#F4F2FA;--pivot-surface:#FBFAFF;--pivot-card:#FFFFFF;--pivot-raised:#EFEBF8;"
        "--pivot-primary:#7654D6;--pivot-sidebar:#1B1530;--pivot-sidebar-text:#F5F0FF;--pivot-sidebar-muted:#C8BFDC;--pivot-accent:#55CFC8;--pivot-teal:#168A90;"
        "--pivot-heading:#201A35;--pivot-deep-teal:#201A35;--pivot-rose:#E77088;--pivot-text:#342D45;--pivot-muted:#6F6780;--pivot-border:#DDD5EC;"
        "--pivot-input:#FFFFFF;--pivot-placeholder:#777087;--pivot-hover:#E9E2F5;--pivot-focus:rgba(118,84,214,.2);--pivot-shadow:rgba(45,29,86,.08);--pivot-nav-active:#B49AFF;--pivot-nav-active-text:#201A35"
    )
    st.markdown(f"""<style>
:root{{{tokens}}}
html,body,[data-testid="stAppViewContainer"],.stApp{{background:var(--pivot-bg)!important;color:var(--pivot-text)!important;font-family:"Segoe UI",Arial,sans-serif}}
[data-testid="stMain"]{{position:relative;background:radial-gradient(ellipse at 86% 2%,color-mix(in srgb,var(--pivot-primary) 15%,transparent),transparent 34%),radial-gradient(ellipse at 12% 48%,color-mix(in srgb,var(--pivot-accent) 8%,transparent),transparent 32%),transparent!important;background-size:140% 140%;animation:pivot-canvas-drift 22s ease-in-out infinite alternate}}
header[data-testid="stHeader"],.stAppHeader{{background:var(--pivot-bg)!important}}
[data-testid="stToolbar"]{{background:transparent!important}}
.block-container{{max-width:1280px;padding:.8rem clamp(1rem,2.3vw,2rem) 1.8rem}}
[data-testid="stMainBlockContainer"]{{--st-vertical-gap:.72rem;--st-horizontal-gap:1rem}}
.stApp h1,.stApp h2,.stApp h3,.stApp h4{{font-family:"Segoe UI",Arial,sans-serif!important;color:var(--pivot-heading)!important;letter-spacing:-.035em;font-weight:650!important}}
.stApp h1{{font-size:clamp(1.9rem,2.6vw,2.35rem)!important;line-height:1.15!important}}
.stApp h2{{font-size:1.45rem!important}}
.stApp h3{{font-size:1.12rem!important}}
.stApp h1,.stApp h2,.stApp h3{{margin-top:.12rem!important;margin-bottom:.3rem!important}}
[data-testid="stMainBlockContainer"] [data-testid="stVerticalBlock"]{{gap:.72rem!important}}
.stApp p,.stApp li,.stApp [data-testid="stCaptionContainer"] p{{color:var(--pivot-muted)}}
.stApp [data-testid="stMarkdownContainer"] a{{color:var(--pivot-teal)!important}}
[data-testid="stSidebar"]{{background:linear-gradient(165deg,var(--pivot-sidebar),color-mix(in srgb,var(--pivot-sidebar) 82%,var(--pivot-primary)))!important;border-right:1px solid var(--pivot-border);min-width:16rem!important;max-width:16rem!important}}
[data-testid="stSidebar"] > div:first-child{{padding:.9rem .7rem 1rem}}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p{{margin:.25rem 0 .4rem}}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] strong{{display:block;padding:.55rem .55rem .3rem;color:var(--pivot-sidebar-text)!important;font:600 .68rem "Segoe UI",sans-serif;letter-spacing:.1em;text-transform:uppercase}}
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p{{color:var(--pivot-sidebar-muted)!important;font-size:.77rem;letter-spacing:.02em;font-weight:500}}
.pivot-brand{{display:flex;align-items:center;gap:.65rem;margin:.1rem 0 .3rem}}
.pivot-brand-mark{{display:grid;place-items:center;width:34px;height:34px;border:1px solid color-mix(in srgb,var(--pivot-sidebar-text) 25%,transparent);border-radius:10px;background:color-mix(in srgb,var(--pivot-sidebar-text) 8%,transparent);color:var(--pivot-sidebar-text)!important;font:700 .95rem "Segoe UI",sans-serif}}
.pivot-brand strong{{color:var(--pivot-sidebar-text)!important;font:700 1.25rem "Segoe UI",sans-serif;letter-spacing:-.04em}}
[data-testid="stSidebar"] [data-testid="stButton"]{{margin:0 0 4px}}
[data-testid="stSidebar"] [data-testid="stButton"] button{{width:100%;min-height:39px;justify-content:flex-start;text-align:left;padding:.45rem .65rem;font-size:.86rem;font-weight:550;white-space:nowrap}}
[data-testid="stSidebar"] hr{{border-color:color-mix(in srgb,var(--pivot-text) 20%,transparent)!important;margin:.65rem 0}}
[data-testid="stMetric"]{{height:100%;padding:.8rem 1rem;background:var(--pivot-card);border:1px solid var(--pivot-border);border-radius:11px;box-shadow:0 3px 12px var(--pivot-shadow)}}
[data-testid="stMetricLabel"] p{{color:var(--pivot-muted)!important;font-size:.81rem!important;font-weight:600}}
[data-testid="stMetricValue"]{{font-family:"Segoe UI",Arial,sans-serif!important;color:var(--pivot-heading)!important;font-size:1.45rem!important;line-height:1.15;white-space:normal;overflow-wrap:anywhere;font-weight:700}}
[data-testid="stForm"]{{padding:.1rem 0 .25rem;background:transparent;border:0;border-radius:0;box-shadow:none}}
[data-testid="stWidgetLabel"] p,[data-testid="stWidgetLabel"] label{{color:var(--pivot-text)!important;font-size:.85rem!important;font-weight:600!important;line-height:1.35}}
[data-testid="stTextInput"] input,[data-testid="stNumberInput"] input,[data-testid="stTextArea"] textarea,[data-baseweb="select"]>div{{background:var(--pivot-input)!important;color:var(--pivot-text)!important;border:1px solid var(--pivot-border)!important;border-radius:7px!important;min-height:44px}}
[data-testid="stTextInput"] input,[data-testid="stNumberInput"] input{{padding:.55rem .75rem}}
[data-baseweb="select"]>div{{padding-left:.55rem}}
[data-testid="stTextInput"] input::placeholder,[data-testid="stTextArea"] textarea::placeholder{{color:var(--pivot-placeholder)!important;opacity:1}}
[data-testid="stTextInput"] input:focus,[data-testid="stNumberInput"] input:focus,[data-testid="stTextArea"] textarea:focus,[data-baseweb="select"]>div:focus-within{{border-color:var(--pivot-teal)!important;box-shadow:0 0 0 3px var(--pivot-focus)!important}}
[data-testid="stRadio"] label,[data-testid="stCheckbox"] label{{min-height:32px;color:var(--pivot-text)!important}}
input[type="checkbox"],input[type="radio"]{{accent-color:var(--pivot-rose)}}
[data-baseweb="popover"] ul,[data-baseweb="popover"] [role="listbox"]{{background:var(--pivot-card)!important}}
[data-baseweb="popover"] [role="option"]{{background:var(--pivot-card)!important;color:var(--pivot-text)!important}}
[data-baseweb="popover"] [role="option"]:hover{{background:var(--pivot-hover)!important}}
[data-baseweb="select"] svg,[data-testid="stNumberInput"] button svg{{color:var(--pivot-text)!important;fill:var(--pivot-text)!important}}
[role="tooltip"]{{background:var(--pivot-deep-teal)!important;color:var(--pivot-bg)!important;border:1px solid var(--pivot-border)!important;border-radius:7px!important}}
[data-testid="stTabs"] [data-baseweb="tab-list"]{{gap:.3rem;border-bottom:1px solid var(--pivot-border)}}
[data-testid="stTabs"] [data-baseweb="tab-highlight"]{{height:3px;background:var(--pivot-rose)!important}}
[data-testid="stTabs"] [data-baseweb="tab-border"]{{background:var(--pivot-border)!important}}
.pivot-form-section{{margin:.75rem 0 .25rem;padding:0 0 .35rem;border-bottom:1px solid var(--pivot-border);background:transparent;color:var(--pivot-muted);font:600 .72rem "Segoe UI",sans-serif;letter-spacing:.07em;text-transform:uppercase}}
.pivot-hero{{position:relative;display:flex;align-items:center;justify-content:space-between;gap:1.25rem;overflow:hidden;padding:1.25rem 1.5rem;margin:0 0 1rem;border:1px solid var(--pivot-border);border-radius:14px;background:linear-gradient(115deg,var(--pivot-card) 0%,var(--pivot-surface) 100%);box-shadow:0 4px 16px var(--pivot-shadow)}}
.pivot-hero:before{{content:'';position:absolute;left:0;top:14px;bottom:14px;width:3px;background:var(--pivot-accent)}}
.pivot-hero.compact{{min-height:0;padding:1.1rem 1.4rem;margin-bottom:.85rem}}
.pivot-hero:after{{content:'';position:absolute;right:7%;top:-115px;width:210px;height:210px;border:1px solid color-mix(in srgb,var(--pivot-primary) 18%,transparent);border-radius:50%;box-shadow:0 0 0 24px color-mix(in srgb,var(--pivot-primary) 4%,transparent);pointer-events:none}}
.pivot-hero-copy{{position:relative;z-index:1;max-width:850px}}
.stApp .pivot-eyebrow,.stApp .pivot-section-kicker{{color:var(--pivot-teal)!important;font:600 .7rem "Segoe UI",sans-serif;letter-spacing:.1em;text-transform:uppercase}}
.pivot-hero h1{{margin:.3rem 0 .4rem;font-size:clamp(1.85rem,2.5vw,2.25rem)!important}}
.pivot-hero.compact h1{{font-size:clamp(1.65rem,2.3vw,2rem)!important}}
.pivot-hero p{{max-width:720px;margin:0;color:var(--pivot-muted)!important;font-size:.94rem;line-height:1.5}}
.pivot-hero-art{{position:relative;isolation:isolate;z-index:1;flex:0 0 110px;height:74px;margin-right:1.25rem;overflow:hidden;border-radius:16px}}
.pivot-hero-art .pivot-orbit,.pivot-hero-art .pivot-orbit-dot,.pivot-hero-art .pivot-signal-card{{z-index:2}}
.pivot-hero.compact .pivot-hero-art{{transform:scale(.8);transform-origin:right center}}
.pivot-orbit{{position:absolute;border:1px solid color-mix(in srgb,var(--pivot-primary) 30%,transparent);border-radius:50%;transform:rotate(-24deg)}}
.pivot-orbit.one{{width:92px;height:44px;right:3px;top:18px}}.pivot-orbit.two{{width:66px;height:66px;right:16px;top:7px;border-color:color-mix(in srgb,var(--pivot-accent) 45%,transparent)}}
.pivot-orbit-dot{{position:absolute;width:9px;height:9px;right:16px;top:13px;background:var(--pivot-accent);border:2px solid var(--pivot-card);border-radius:50%}}
.pivot-signal-card{{position:absolute;left:8px;top:27px;display:grid;place-items:center;width:32px;height:32px;border:1px solid var(--pivot-border);border-radius:10px;background:var(--pivot-card);box-shadow:0 3px 9px var(--pivot-shadow)}}
.pivot-signal-card strong{{color:var(--pivot-primary);font:700 1rem "Segoe UI",sans-serif}}
.stApp .pivot-section-kicker{{display:flex;align-items:center;gap:.6rem;margin:.2rem 0 .2rem;letter-spacing:.1em}}
.pivot-section-kicker:after{{content:'';height:1px;flex:1;max-width:180px;background:linear-gradient(90deg,var(--pivot-border),transparent)}}
[data-testid="stVerticalBlockBorderWrapper"]{{background:var(--pivot-card)!important;border-color:var(--pivot-border)!important;border-radius:12px}}
[data-testid="stExpander"]{{background:var(--pivot-card);border:1px solid var(--pivot-border);border-radius:10px}}
[data-testid="stDataFrame"]{{border:1px solid var(--pivot-border);border-radius:9px;overflow:hidden}}
[data-testid="stFileUploader"] section{{background:var(--pivot-card);border:1px dashed var(--pivot-border);border-radius:10px}}
[data-testid="stFileUploader"] section:hover{{border-color:var(--pivot-rose)}}
[data-testid="stAlert"]{{border-radius:9px;border:1px solid var(--pivot-border)}}
[data-testid="stCaptionContainer"] p{{color:var(--pivot-muted)!important}}
[data-testid="stMain"] [data-testid="stButton"] button[data-testid="stBaseButton-primary"]{{background:var(--pivot-primary)!important;color:var(--pivot-bg)!important;border:1px solid var(--pivot-primary)!important;border-radius:8px!important;min-height:40px;padding:.48rem .95rem;font-weight:650!important;transition:background .16s ease,border-color .16s ease,transform .16s ease}}
[data-testid="stMain"] [data-testid="stButton"] button[data-testid="stBaseButton-primary"]:hover{{background:var(--pivot-heading)!important;border-color:var(--pivot-heading)!important;transform:translateY(-1px)}}
[data-testid="stMain"] [data-testid="stButton"] button[data-testid="stBaseButton-primary"] *{{color:var(--pivot-bg)!important}}
[data-testid="stMain"] [data-testid="stButton"] button[data-testid="stBaseButton-primary"]:hover *{{color:var(--pivot-surface)!important}}
[data-testid="stMain"] [data-testid="stForm"] button,[data-testid="stMain"] [data-testid="stFormSubmitButton"] button{{background:var(--pivot-primary)!important;color:var(--pivot-bg)!important;border:1px solid var(--pivot-primary)!important;border-radius:8px!important;min-height:40px;padding:.48rem .95rem;font-weight:650!important}}
[data-testid="stMain"] [data-testid="stForm"] button p,[data-testid="stMain"] [data-testid="stFormSubmitButton"] button p{{color:var(--pivot-bg)!important}}
[data-testid="stMain"] [data-testid="stButton"] button[data-testid="stBaseButton-secondary"]{{background:var(--pivot-card)!important;color:var(--pivot-text)!important;border:1px solid var(--pivot-border)!important}}
[data-testid="stMain"] [data-testid="stButton"] button[data-testid="stBaseButton-secondary"] *{{color:var(--pivot-text)!important}}
[data-testid="stSidebar"] button[data-testid="stBaseButton-secondary"]{{background:transparent!important;color:var(--pivot-sidebar-text)!important;border-color:transparent!important}}
[data-testid="stSidebar"] button[data-testid="stBaseButton-secondary"] *{{color:var(--pivot-sidebar-text)!important}}
[data-testid="stSidebar"] button[data-testid="stBaseButton-secondary"]:hover{{background:color-mix(in srgb,var(--pivot-primary) 15%,transparent)!important;border-color:color-mix(in srgb,var(--pivot-primary) 30%,transparent)!important;transform:translateX(3px)}}
[data-testid="stSidebar"] button[data-testid="stBaseButton-primary"]{{background:linear-gradient(100deg,var(--pivot-nav-active),color-mix(in srgb,var(--pivot-nav-active) 70%,var(--pivot-accent)))!important;color:var(--pivot-nav-active-text)!important;border-color:transparent!important;box-shadow:0 5px 18px color-mix(in srgb,var(--pivot-primary) 25%,transparent),inset 3px 0 var(--pivot-accent)!important}}
[data-testid="stSidebar"] button[data-testid="stBaseButton-primary"] *{{color:var(--pivot-nav-active-text)!important}}
.st-key-pivot-topbar{{display:flex;justify-content:flex-end;margin-bottom:.5rem;padding:0 .25rem .35rem;border-bottom:1px solid var(--pivot-border)}}
.st-key-pivot-topbar [data-testid="stToggle"]{{min-width:120px}}
.st-key-pivot-topbar [data-testid="stToggle"] label{{font-size:.81rem!important;font-weight:600!important;color:var(--pivot-text)!important;white-space:nowrap}}
html body .stApp [data-testid="stTabs"] button[role="tab"]{{min-height:42px;padding:0 .9rem;color:var(--pivot-muted)!important;background-color:var(--pivot-surface)!important;font-size:.86rem;font-weight:600;border-radius:8px 8px 0 0}}
html body .stApp [data-testid="stTabs"] button[role="tab"] *{{color:inherit!important}}
html body .stApp [data-testid="stTabs"] button[role="tab"][aria-selected="true"]{{color:var(--pivot-heading)!important;background-color:var(--pivot-hover)!important}}
html body .stApp [data-testid="stTabs"] button[role="tab"]:hover{{color:var(--pivot-heading)!important;background-color:var(--pivot-hover)!important}}
html body .stApp [data-testid="stNumberInput"] button{{background:var(--pivot-raised)!important;color:var(--pivot-text)!important;border:1px solid var(--pivot-border)!important;min-width:38px}}
html body .stApp [data-testid="stNumberInput"] button:hover{{background:var(--pivot-hover)!important}}
html body .stApp [data-testid="stNumberInput"] button:disabled{{background:var(--pivot-raised)!important;color:var(--pivot-muted)!important}}
html body .stApp [data-testid="stNumberInput"] button svg{{color:var(--pivot-text)!important;fill:var(--pivot-text)!important}}
.stApp button:disabled,[data-testid="stDownloadButton"] button:disabled{{opacity:1!important;background:var(--pivot-raised)!important;border-color:var(--pivot-border)!important;color:var(--pivot-muted)!important}}
.stApp button:disabled *{{color:var(--pivot-muted)!important}}
.stApp button,.stApp [data-testid="stDownloadButton"] button{{border-radius:8px;transition:background .16s ease,border-color .16s ease}}
hr{{border-color:var(--pivot-border)!important}}
[data-testid="stSpinner"]{{width:fit-content;padding:.55rem .8rem;border:1px solid var(--pivot-border);border-radius:9px;background:var(--pivot-card);box-shadow:0 3px 12px var(--pivot-shadow);color:var(--pivot-text)!important}}
[data-testid="stSpinner"] p{{color:var(--pivot-text)!important;font-size:.88rem;font-weight:550}}
[data-testid="stSpinner"] svg{{color:var(--pivot-primary)!important;fill:var(--pivot-primary)!important}}
.pivot-result{{display:flex;align-items:center;gap:1rem;padding:1rem 1.2rem;margin:.35rem 0 .65rem;border:1px solid var(--pivot-border);border-left:4px solid var(--pivot-primary);border-radius:11px;background:var(--pivot-card);box-shadow:0 3px 12px var(--pivot-shadow)}}
.pivot-result-label{{color:var(--pivot-muted);font-size:.72rem;font-weight:650;letter-spacing:.08em;text-transform:uppercase}}
.pivot-result-title{{margin:.12rem 0 .18rem;color:var(--pivot-heading);font-size:1.35rem;font-weight:700;letter-spacing:-.025em}}
.pivot-result-copy{{color:var(--pivot-muted);font-size:.9rem;line-height:1.45}}
.pivot-hero{{isolation:isolate;border-color:color-mix(in srgb,var(--pivot-primary) 36%,var(--pivot-border));background:linear-gradient(118deg,color-mix(in srgb,var(--pivot-card) 96%,var(--pivot-primary)) 0%,color-mix(in srgb,var(--pivot-surface) 88%,var(--pivot-accent)) 58%,color-mix(in srgb,var(--pivot-card) 88%,var(--pivot-rose)) 100%);box-shadow:0 18px 42px var(--pivot-shadow),inset 0 1px rgba(255,255,255,.1);animation:pivot-hero-enter .65s cubic-bezier(.2,.8,.2,1) both}}
.pivot-hero:before{{width:5px;background:linear-gradient(180deg,var(--pivot-accent),var(--pivot-rose),var(--pivot-primary));box-shadow:0 0 20px var(--pivot-accent)}}
.pivot-hero:after{{right:8%;top:-140px;width:280px;height:280px;border-color:color-mix(in srgb,var(--pivot-accent) 60%,transparent);box-shadow:0 0 0 22px color-mix(in srgb,var(--pivot-primary) 9%,transparent),0 0 0 52px color-mix(in srgb,var(--pivot-rose) 8%,transparent),0 0 70px color-mix(in srgb,var(--pivot-primary) 34%,transparent);animation:pivot-orbit-breathe 7s ease-in-out infinite alternate}}
.pivot-orbit.one{{border-color:color-mix(in srgb,var(--pivot-accent) 85%,transparent);box-shadow:0 0 18px color-mix(in srgb,var(--pivot-accent) 30%,transparent);animation:pivot-orbit-spin 15s linear infinite}}
.pivot-orbit.two{{box-shadow:0 0 24px color-mix(in srgb,var(--pivot-primary) 28%,transparent);animation:pivot-orbit-spin 19s linear infinite reverse}}
.pivot-orbit-dot{{box-shadow:0 0 16px var(--pivot-rose);animation:pivot-dot-pulse 2.3s ease-in-out infinite}}
.pivot-signal-card{{border-color:color-mix(in srgb,var(--pivot-accent) 60%,var(--pivot-border));box-shadow:0 0 22px color-mix(in srgb,var(--pivot-primary) 24%,transparent);animation:pivot-float 4.2s ease-in-out infinite}}
[data-testid="stMetric"]{{position:relative;overflow:hidden;transition:transform .22s ease,border-color .22s ease,box-shadow .22s ease}}
[data-testid="stMetric"]:before{{content:"";position:absolute;inset:0 0 auto;height:3px;background:linear-gradient(90deg,var(--pivot-primary),var(--pivot-accent),var(--pivot-rose))}}
[data-testid="stMetric"]:hover{{transform:translateY(-4px);border-color:var(--pivot-primary);box-shadow:0 12px 28px var(--pivot-shadow)}}
[data-testid="stVerticalBlockBorderWrapper"]{{box-shadow:0 10px 30px var(--pivot-shadow)}}
.pivot-profile-card{{position:relative;display:flex;align-items:center;gap:1.25rem;overflow:hidden;padding:1.5rem;margin:.4rem 0 1rem;border:1px solid color-mix(in srgb,var(--pivot-primary) 40%,var(--pivot-border));border-radius:20px;background:linear-gradient(120deg,var(--pivot-card),color-mix(in srgb,var(--pivot-primary) 13%,var(--pivot-surface)) 58%,color-mix(in srgb,var(--pivot-accent) 15%,var(--pivot-card)));box-shadow:0 18px 42px var(--pivot-shadow)}}
.pivot-profile-card:after{{content:"";position:absolute;width:240px;height:240px;right:-90px;top:-130px;border:1px solid color-mix(in srgb,var(--pivot-primary) 42%,transparent);border-radius:50%;box-shadow:0 0 0 24px color-mix(in srgb,var(--pivot-accent) 7%,transparent),0 0 0 52px color-mix(in srgb,var(--pivot-rose) 7%,transparent);animation:pivot-orbit-breathe 6s ease-in-out infinite alternate}}
.pivot-profile-avatar{{position:relative;z-index:1;display:grid;place-items:center;flex:0 0 82px;width:82px;height:82px;border:2px solid color-mix(in srgb,var(--pivot-accent) 80%,white);border-radius:26px;background:linear-gradient(145deg,var(--pivot-primary),var(--pivot-accent) 58%,var(--pivot-rose));color:#17112B;font-size:1.8rem;font-weight:800;box-shadow:0 0 32px color-mix(in srgb,var(--pivot-primary) 38%,transparent);animation:pivot-avatar-glow 4s ease-in-out infinite alternate}}
.pivot-profile-main{{position:relative;z-index:1;min-width:0}}
.pivot-profile-kicker{{color:var(--pivot-teal);font-size:.7rem;font-weight:700;letter-spacing:.14em;text-transform:uppercase}}
.pivot-profile-name{{margin:.18rem 0;color:var(--pivot-heading);font-size:clamp(1.55rem,3vw,2.15rem);font-weight:750;letter-spacing:-.04em;overflow-wrap:anywhere}}
.pivot-profile-handle{{color:var(--pivot-muted);font-size:.93rem}}
.pivot-profile-badge{{display:inline-flex;align-items:center;gap:.38rem;margin-top:.6rem;padding:.35rem .65rem;border:1px solid color-mix(in srgb,var(--pivot-accent) 38%,transparent);border-radius:99px;background:color-mix(in srgb,var(--pivot-accent) 12%,var(--pivot-card));color:var(--pivot-heading);font-size:.75rem;font-weight:700;letter-spacing:.04em}}
.pivot-profile-details{{position:relative;z-index:1;display:grid;grid-template-columns:repeat(auto-fit,minmax(145px,1fr));gap:.65rem;margin-left:auto;max-width:48%}}
.pivot-profile-detail{{min-width:130px;padding:.65rem .8rem;border:1px solid var(--pivot-border);border-radius:12px;background:color-mix(in srgb,var(--pivot-card) 78%,transparent)}}
.pivot-profile-detail-label{{color:var(--pivot-muted);font-size:.68rem;font-weight:650;letter-spacing:.08em;text-transform:uppercase}}
.pivot-profile-detail-value{{margin-top:.15rem;color:var(--pivot-heading);font-size:.93rem;font-weight:700;overflow-wrap:anywhere}}
.pivot-side-account{{display:flex;align-items:center;gap:.65rem;padding:.7rem .45rem;margin:.65rem 0 .35rem;border:1px solid color-mix(in srgb,var(--pivot-sidebar-text) 15%,transparent);border-radius:13px;background:color-mix(in srgb,var(--pivot-sidebar-text) 5%,transparent)}}
.pivot-side-avatar{{display:grid;place-items:center;flex:0 0 34px;height:34px;border-radius:12px;background:linear-gradient(135deg,var(--pivot-primary),var(--pivot-accent));color:var(--pivot-nav-active-text);font-size:.8rem;font-weight:800}}
.pivot-side-name{{color:var(--pivot-sidebar-text);font-size:.82rem;font-weight:700;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}}
.pivot-side-role{{color:var(--pivot-sidebar-muted);font-size:.68rem;letter-spacing:.05em;text-transform:uppercase}}
.st-key-pivot-side-mode{{padding:.7rem .55rem;margin:.35rem 0 .65rem;border:1px solid color-mix(in srgb,var(--pivot-sidebar-text) 15%,transparent);border-radius:12px;background:color-mix(in srgb,var(--pivot-sidebar-text) 5%,transparent)}}
.st-key-pivot-side-mode [data-testid="stToggle"] label{{color:var(--pivot-sidebar-text)!important;font-size:.82rem;font-weight:650}}
.st-key-pivot-auth-shell{{max-width:1060px;margin:max(1.2rem,calc((100vh - 720px)/2)) auto 2rem}}
.stApp:has(.st-key-pivot-auth-shell) [data-testid="stAppViewContainer"]{{background:#F6F3FA!important}}
.stApp:has(.st-key-pivot-auth-shell) [data-testid="stMain"]{{background:radial-gradient(ellipse at 12% 6%,#EBE5FA,transparent 38%),radial-gradient(ellipse at 90% 85%,#E0F5F2,transparent 34%),transparent!important;animation:none}}
.st-key-pivot-auth-shell [data-testid="stHorizontalBlock"]:has(.pivot-auth-art){{gap:0!important;overflow:hidden;border:1px solid #E8E2F0;border-radius:26px;background:#FFFFFF;box-shadow:0 28px 90px rgba(34,20,66,.2)}}
.st-key-pivot-auth-shell [data-testid="stHorizontalBlock"]:has(.pivot-auth-art) > [data-testid="stColumn"]{{min-height:min(72vh,660px);padding:1.35rem;display:flex;flex-direction:column;justify-content:center}}
.st-key-pivot-auth-shell [data-testid="stHorizontalBlock"]:has(.pivot-auth-art) > [data-testid="stColumn"] > [data-testid="stVerticalBlock"]{{height:auto!important;margin-block:auto!important}}
.st-key-pivot-auth-shell [data-testid="stHorizontalBlock"]:has(.pivot-auth-art) > [data-testid="stColumn"]:first-child{{flex:1.1 1 55%;background:radial-gradient(circle at 25% 20%,rgba(117,81,215,.22),transparent 37%),radial-gradient(circle at 85% 78%,rgba(82,218,207,.19),transparent 34%),linear-gradient(145deg,#21183B,#302052 60%,#1A1736);border-radius:25px 0 0 25px}}
.st-key-pivot-auth-shell [data-testid="stHorizontalBlock"]:has(.pivot-auth-art) > [data-testid="stColumn"]:last-child{{flex:.9 1 45%;padding:1.35rem 2.15rem;background:#FFFFFF;border-radius:0 25px 25px 0}}
.st-key-pivot-auth-shell [data-testid="stHorizontalBlock"]:has(.pivot-auth-art) > [data-testid="stColumn"] > [data-testid="stVerticalBlock"]{{gap:.48rem!important}}
.pivot-auth-brand{{color:#E8E1FF;font-size:.76rem;font-weight:750;letter-spacing:.16em;text-transform:uppercase}}
.pivot-auth-art{{position:relative;isolation:isolate;display:flex;align-items:center;justify-content:center;min-height:min(47vh,370px);margin:.45rem 0;overflow:hidden;border:1px solid rgba(238,230,255,.13);border-radius:24px;background:radial-gradient(ellipse at 50% 80%,rgba(20,14,40,.42),transparent 66%),linear-gradient(145deg,rgba(255,255,255,.065),rgba(255,255,255,.015));box-shadow:inset 0 1px rgba(255,255,255,.08)}}
.pivot-login-svg,.pivot-auth-art .pivot-auth-note{{position:relative;z-index:2}}
.pivot-fluid-canvas{{position:absolute;inset:0;z-index:1;width:100%;height:100%;pointer-events:none;opacity:.82}}
.pivot-auth-art:before{{content:"";position:absolute;z-index:-1;width:280px;height:280px;border:1px solid rgba(85,222,212,.24);border-radius:50%;box-shadow:0 0 0 25px rgba(180,154,255,.05),0 0 0 58px rgba(255,143,164,.045);animation:pivot-orbit-breathe 7s ease-in-out infinite alternate}}
.pivot-auth-art:after{{content:"";position:absolute;z-index:-1;width:7px;height:7px;top:18%;right:21%;border-radius:50%;background:#D8F477;box-shadow:0 0 18px #D8F477;animation:pivot-dot-pulse 2.4s ease-in-out infinite}}
.pivot-login-svg{{width:min(100%,470px);height:auto;overflow:visible;filter:drop-shadow(0 18px 24px rgba(5,3,15,.28))}}
.pivot-login-svg .pivot-char{{transform-box:fill-box;transform-origin:center bottom}}
.pivot-char-purple{{animation:pivot-char-bob 3.4s ease-in-out infinite;animation-delay:var(--pivot-animation-clock,0s);--focus-x:5px;--focus-y:-4px;--focus-angle:2deg}}
.pivot-char-orange{{animation:pivot-char-bob 3.9s ease-in-out infinite;animation-delay:calc(var(--pivot-animation-clock,0s) - .9s);--focus-x:-4px;--focus-y:-3px;--focus-angle:-2deg}}
.pivot-char-yellow{{animation:pivot-char-sway 4.4s ease-in-out infinite;animation-delay:calc(var(--pivot-animation-clock,0s) - 1.2s);--focus-x:2px;--focus-y:-5px;--focus-angle:1deg}}
.pivot-char-small{{animation:pivot-char-bob 3.2s ease-in-out infinite;animation-delay:calc(var(--pivot-animation-clock,0s) - 1.6s);--focus-x:0px;--focus-y:-3px;--focus-angle:0deg}}
.pivot-eye{{transform-box:fill-box;transform-origin:center;animation:pivot-blink 5.3s infinite}}
.pivot-char-purple .pivot-eye{{animation-delay:calc(var(--pivot-animation-clock,0s) - 1.05s)}}
.pivot-char-orange .pivot-eye{{animation-delay:calc(var(--pivot-animation-clock,0s) - 2.45s)}}
.pivot-char-yellow .pivot-eye{{animation-delay:calc(var(--pivot-animation-clock,0s) - 3.7s)}}
.pivot-char-small .pivot-eye{{animation-delay:calc(var(--pivot-animation-clock,0s) - 4.6s)}}
.pivot-login-svg .pivot-char-small .pivot-hands{{opacity:0;transition:opacity .24s ease,transform .3s ease;transform:translateY(8px);stroke:#F2DFFF}}
.pivot-auth-art .pivot-auth-note{{position:absolute;left:1.2rem;bottom:1rem;color:rgba(244,239,255,.66);font-size:.72rem;letter-spacing:.1em;text-transform:uppercase}}
.pivot-auth-plus{{display:grid;place-items:center;width:32px;height:32px;margin-bottom:1rem;border:1px solid #E6E0EF;border-radius:11px;color:#7051C7;font-size:1.2rem;font-weight:500}}
.pivot-auth-title{{margin:0!important;color:#241B3D!important;font-size:2rem!important;letter-spacing:-.05em!important}}
.pivot-auth-subtitle{{margin:0 0 .2rem;color:#7A7289;font-size:.9rem;line-height:1.5}}
.st-key-pivot-auth-shell [data-testid="stWidgetLabel"] p{{color:#302844!important}}
.st-key-pivot-auth-shell [data-testid="stTextInput"] input{{background:#FFFFFF!important;color:#28223A!important;border:1px solid #E5DFED!important;border-radius:11px!important;min-height:46px}}
.st-key-pivot-auth-shell [data-testid="stTextInput"] input:focus{{border-color:#7958D6!important;box-shadow:0 0 0 3px rgba(121,88,214,.14)!important}}
.st-key-pivot-auth-shell [data-testid="stTextInput"] input::placeholder{{color:#948BA3!important}}
.st-key-pivot-auth-shell [data-testid="stRadio"] label,.st-key-pivot-auth-shell [data-testid="stRadio"] label *{{color:#433B54!important;opacity:1!important}}
.st-key-pivot-auth-shell [data-testid="stCheckbox"] label{{color:#5F586D!important;font-size:.8rem}}
.st-key-pivot-auth-shell [data-testid="stButton"] button[data-testid="stBaseButton-primary"]{{min-height:47px;border-radius:11px!important;background:linear-gradient(100deg,#7654D6,#9B72EC)!important;color:#FFFFFF!important;box-shadow:0 9px 22px rgba(118,84,214,.23)}}
.st-key-pivot-auth-shell [data-testid="stButton"] button[data-testid="stBaseButton-primary"] *{{color:#FFFFFF!important}}
.st-key-pivot-auth-shell .st-key-auth-password [data-testid="stTextInputRootElement"] button[aria-label*="password"]{{align-self:stretch!important;min-width:42px;background:#F5F2FA!important;color:#574582!important;border:0!important;border-left:1px solid #E5DFED!important;border-radius:0 10px 10px 0!important;box-shadow:none!important}}
.st-key-pivot-auth-shell .st-key-auth-password [data-testid="stTextInputRootElement"] button[aria-label*="password"] svg,.st-key-pivot-auth-shell .st-key-auth-password [data-testid="stTextInputRootElement"] button[aria-label*="password"] path{{fill:#574582!important;color:#574582!important}}
.st-key-pivot-auth-shell .st-key-auth-link button{{min-height:30px;padding:0 .25rem;background:transparent!important;border:0!important;color:#7254C3!important;font-size:.78rem}}
.st-key-pivot-auth-shell .st-key-auth-link button *{{color:#7254C3!important}}
.st-key-pivot-auth-shell .st-key-auth-forgot [data-testid="stButton"] button[data-testid="stBaseButton-secondary"],.st-key-pivot-auth-shell .st-key-auth-signup [data-testid="stButton"] button[data-testid="stBaseButton-secondary"]{{min-height:30px;padding:0 .25rem;background:transparent!important;border:0!important;color:#7254C3!important;font-size:.76rem;box-shadow:none!important}}
.st-key-pivot-auth-shell .st-key-auth-forgot button *,.st-key-pivot-auth-shell .st-key-auth-signup button *{{color:#7254C3!important}}
.st-key-pivot-auth-shell .st-key-auth-forgot [data-testid="stButton"] button[data-testid="stBaseButton-secondary"] *,.st-key-pivot-auth-shell .st-key-auth-signup [data-testid="stButton"] button[data-testid="stBaseButton-secondary"] *{{color:#7254C3!important}}
.st-key-pivot-auth-shell .st-key-auth-forgot [data-testid="stButton"] button:hover,.st-key-pivot-auth-shell .st-key-auth-signup [data-testid="stButton"] button:hover{{text-decoration:underline;background:transparent!important}}
.st-key-pivot-auth-shell .st-key-auth-submit button{{font-size:.95rem;letter-spacing:.01em}}
.st-key-pivot-auth-shell .st-key-auth-role [data-testid="stRadio"]{{padding:.45rem .65rem;border-radius:11px;background:#F6F3FB}}
.pivot-auth-separator{{display:flex;align-items:center;gap:.7rem;margin:.1rem 0;color:#9991A7;font-size:.73rem;white-space:nowrap}}
.pivot-auth-separator:before,.pivot-auth-separator:after{{content:"";height:1px;flex:1;background:#E9E4EF}}
.pivot-auth-footer{{color:#81798D;text-align:center;font-size:.8rem}}
.pivot-worm-inline{{display:flex;align-items:center;justify-content:center;gap:.75rem;min-height:52px;padding:.25rem .6rem;color:var(--pivot-text);font-size:.9rem;font-weight:600}}
.pivot-worm-overlay{{position:fixed;inset:0;z-index:9999;display:flex;align-items:center;justify-content:center;gap:1rem;background:rgba(10,12,22,.32);backdrop-filter:blur(3px);-webkit-backdrop-filter:blur(3px);color:#F6F4FB;font-size:1rem;font-weight:600;animation:pivot-worm-fade-in .18s ease-out both;pointer-events:none}}
.pivot-worm-svg{{width:48px;height:48px;flex:none;overflow:visible}}
.pivot-worm-track{{stroke:#D8DEE8}}
.pivot-worm-trail{{stroke:#199DFF;stroke-dasharray:43 77;stroke-dashoffset:0;transform:rotate(-90deg);transform-origin:26px 26px;filter:drop-shadow(0 0 5px rgba(25,157,255,.8));animation:pivot-worm-lap 2.85s cubic-bezier(.62,0,.35,1) infinite}}
.pivot-worm-inline.dark .pivot-worm-track{{stroke:#4B455F}}
.pivot-worm-inline.light .pivot-worm-track{{stroke:#D6D9E1}}
.pivot-worm-inline .pivot-worm-label{{color:var(--pivot-text)}}
.pivot-worm-overlay.dark .pivot-worm-track{{stroke:#5B536D}}
.pivot-worm-overlay.light{{background:rgba(247,246,251,.68);color:#342D45}}
.pivot-worm-overlay.light .pivot-worm-track{{stroke:#D2D7E1}}
.pivot-worm-overlay.light .pivot-worm-label{{color:#302844}}
.pivot-worm-overlay .pivot-worm-svg{{width:58px;height:58px}}
.pivot-worm-overlay .pivot-worm-trail{{stroke-width:5.5;filter:drop-shadow(0 0 8px rgba(25,157,255,.78))}}
@keyframes pivot-worm-lap{{0%{{stroke-dashoffset:0}}100%{{stroke-dashoffset:-120}}}}
@keyframes pivot-worm-fade-in{{from{{opacity:0}}to{{opacity:1}}}}
.stApp:has(.st-key-auth-username input:focus) .pivot-login-svg .pivot-char{{translate:var(--focus-x) var(--focus-y);rotate:var(--focus-angle);transition:translate .25s ease,rotate .25s ease}}
.stApp:has(.st-key-auth-password input:focus) .pivot-login-svg .pivot-char{{translate:0 -3px;rotate:0deg;transition:translate .25s ease,rotate .25s ease}}
.stApp:has(.st-key-auth-password input[type="password"]:focus:not(:placeholder-shown)) .pivot-char-small .pivot-eye{{opacity:0}}
.stApp:has(.st-key-auth-password input[type="password"]:focus:not(:placeholder-shown)) .pivot-char-small .pivot-hands{{opacity:1;transform:translateY(0)}}
@keyframes pivot-char-bob{{0%,100%{{transform:translateY(0) rotate(0)}}50%{{transform:translateY(-10px) rotate(2deg)}}}}
@keyframes pivot-char-sway{{0%,100%{{transform:translateY(0) rotate(0)}}50%{{transform:translateY(-7px) rotate(-3deg)}}}}
@keyframes pivot-blink{{0%,43%,47%,100%{{transform:scaleY(1)}}45%{{transform:scaleY(.12)}}}}
@keyframes pivot-canvas-drift{{0%{{background-position:0% 0%}}100%{{background-position:100% 60%}}}}
@keyframes pivot-hero-enter{{from{{opacity:0;transform:translateY(12px) scale(.99)}}to{{opacity:1;transform:translateY(0) scale(1)}}}}
@keyframes pivot-orbit-spin{{to{{transform:rotate(336deg)}}}}
@keyframes pivot-orbit-breathe{{from{{transform:scale(.96);opacity:.65}}to{{transform:scale(1.04);opacity:1}}}}
@keyframes pivot-dot-pulse{{0%,100%{{transform:scale(.8);opacity:.7}}50%{{transform:scale(1.15);opacity:1}}}}
@keyframes pivot-float{{0%,100%{{transform:translateY(0)}}50%{{transform:translateY(-5px)}}}}
@keyframes pivot-avatar-glow{{from{{box-shadow:0 0 18px color-mix(in srgb,var(--pivot-primary) 25%,transparent)}}to{{box-shadow:0 0 36px color-mix(in srgb,var(--pivot-accent) 48%,transparent)}}}}
*:focus-visible{{outline:2px solid var(--pivot-rose)!important;outline-offset:2px}}
@media(max-width:850px){{.block-container{{padding:1rem .9rem 1.5rem}}.pivot-hero{{padding:1.1rem 1.2rem}}.pivot-hero-art{{flex-basis:100px;transform:scale(.85);transform-origin:right center}}}}
@media(max-width:850px){{.st-key-pivot-auth-shell{{margin:.5rem auto 1.4rem}}.st-key-pivot-auth-shell [data-testid="stHorizontalBlock"]:has(.pivot-auth-art){{flex-direction:column}}.st-key-pivot-auth-shell [data-testid="stHorizontalBlock"]:has(.pivot-auth-art) > [data-testid="stColumn"]{{min-height:0!important;width:100%!important;flex:1 1 auto!important}}.st-key-pivot-auth-shell [data-testid="stHorizontalBlock"]:has(.pivot-auth-art) > [data-testid="stColumn"]:first-child{{border-radius:25px 25px 0 0;padding:1.15rem 1.35rem}}.st-key-pivot-auth-shell [data-testid="stHorizontalBlock"]:has(.pivot-auth-art) > [data-testid="stColumn"]:last-child{{border-radius:0 0 25px 25px;padding:1.25rem 1.5rem}}.pivot-auth-art{{min-height:clamp(200px,34vh,280px)}}.pivot-login-svg{{max-height:280px;width:min(100%,420px)}}}}
@media(max-height:820px) and (min-width:851px){{.st-key-pivot-auth-shell{{margin:max(.75rem,calc((100vh - 620px)/2)) auto 1rem}}.st-key-pivot-auth-shell [data-testid="stHorizontalBlock"]:has(.pivot-auth-art) > [data-testid="stColumn"]{{min-height:72vh;padding-top:1rem;padding-bottom:1rem}}.pivot-auth-art{{min-height:38vh}}.pivot-login-svg{{width:min(100%,420px)}}.pivot-auth-plus{{margin-bottom:.5rem}}}}
@media(max-width:850px){{.pivot-profile-card{{align-items:flex-start;flex-wrap:wrap}}.pivot-profile-details{{max-width:none;width:100%;margin-left:0}}}}
@media(max-width:600px){{[data-testid="stSidebar"]{{width:min(16rem,85vw)!important;min-width:min(16rem,85vw)!important;max-width:min(16rem,85vw)!important}}.pivot-hero{{padding:1rem;min-height:0}}.pivot-hero-art{{display:none}}.block-container{{padding:.8rem .7rem 1.2rem}}[data-testid="stMetric"]{{padding:.7rem}}.pivot-hero h1{{font-size:1.7rem!important}}[data-testid="stTabs"] [role="tab"]{{padding:0 .45rem;font-size:.77rem}}.pivot-result{{align-items:flex-start;padding:.85rem}}.pivot-profile-avatar{{flex-basis:64px;width:64px;height:64px;border-radius:20px}}.pivot-profile-card{{gap:.8rem;padding:1rem}}}}
@media(prefers-reduced-motion:reduce){{*,*::before,*::after{{scroll-behavior:auto!important;transition:none!important;animation:none!important}}}}
</style>""", unsafe_allow_html=True)


def render_hero(eyebrow, title, description, compact=False):
    size = " compact" if compact else ""
    st.markdown(
        f'<section class="pivot-hero{size}" aria-label="{eyebrow}"><div class="pivot-hero-copy">'
        f'<div class="pivot-eyebrow">{eyebrow}</div><h1>{title}</h1><p>{description}</p></div>'
        '<div class="pivot-hero-art" aria-hidden="true"><div class="pivot-orbit one"></div>'
        '<div class="pivot-orbit two"></div><div class="pivot-orbit-dot"></div>'
        '<div class="pivot-signal-card"><strong>+</strong></div>'
        '</div></section>',
        unsafe_allow_html=True,
    )


def section_heading(title, description=None, eyebrow=None):
    if eyebrow:
        st.markdown(f'<div class="pivot-section-kicker">{eyebrow}</div>', unsafe_allow_html=True)
    st.subheader(title)
    if description:
        st.caption(description)


def chart_theme(fig, height=360):
    """Apply the active brand palette and readable chart typography."""
    dark = st.session_state.get("pivot_theme", "light") == "dark"
    bg = "#17231D" if dark else "#FFFFFF"
    text = "#E9F0E9" if dark else MIDNIGHT
    muted = "#B6C4B9" if dark else "#596B60"
    grid = "#3C5144" if dark else "#E1E7E1"
    border = grid
    fig.update_layout(
        template="plotly_dark" if dark else "plotly_white",
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor=bg,
        font={"family": "Segoe UI, Arial, sans-serif", "size": 13, "color": text},
        title_text=fig.layout.title.text or "",
        title_font={"family": "Segoe UI, Arial, sans-serif", "size": 17, "color": text},
        margin={"l": 24, "r": 20, "t": 48, "b": 30},
        hoverlabel={"bgcolor": bg, "bordercolor": border, "font": {"color": text, "family": "Segoe UI, Arial, sans-serif", "size": 13}},
        legend={"bgcolor": "rgba(0,0,0,0)", "font": {"color": muted, "size": 12}},
    )
    fig.update_xaxes(gridcolor=grid, zerolinecolor=border, linecolor=border, tickfont={"color": muted, "size": 12}, title_font={"color": text})
    fig.update_yaxes(gridcolor=grid, zerolinecolor=border, linecolor=border, tickfont={"color": muted, "size": 12}, title_font={"color": text})
    return fig


def render_table(data, **kwargs):
    """Render a styled dataframe with contrast matching the active app theme."""
    dark = st.session_state.get("pivot_theme", "light") == "dark"
    surface = "#1B2922" if dark else "#FFFFFF"
    text = "#E9F0E9" if dark else MIDNIGHT
    alternate = "#26382E" if dark else "#EDF1EB"
    border = "#3C5144" if dark else "#D8E0D8"
    styler = data.style.set_properties(**{
        "background-color": surface,
        "color": text,
        "border-color": border,
        "font-size": "13px",
    }).set_table_styles([
        {"selector": "th", "props": [("background-color", alternate), ("color", text), ("font-weight", "600"), ("border-bottom", f"1px solid {border}")]},
        {"selector": "td", "props": [("color", text), ("border-bottom", f"1px solid {border}")]},
        {"selector": "tr:hover td", "props": [("background-color", alternate)]},
    ], overwrite=False)
    st.dataframe(styler, **kwargs)


def empty_state(title, description, icon="-"):
    st.markdown(
        f'<div style="padding:15px 17px;border:1px solid var(--pivot-border);border-radius:10px;background:var(--pivot-card);box-shadow:0 3px 12px var(--pivot-shadow)">'
        f'<div style="font-weight:650;color:var(--pivot-heading)">{icon}&nbsp; {title}</div>'
        f'<div style="margin-top:4px;color:var(--pivot-muted);font-size:.9rem;line-height:1.45">{description}</div></div>',
        unsafe_allow_html=True,
    )
