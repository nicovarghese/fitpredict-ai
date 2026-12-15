import streamlit as st


def apply_styles():
    """Set app metadata and inject the shared FitPredict visual system once."""
    st.set_page_config(page_title="FitPredict · Fitness Gain Predictor", layout="wide", initial_sidebar_state="expanded")
    st.markdown("""
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap" rel="stylesheet">
    <style>
    :root{--bg:#070B07;--sidebar:#0B110B;--card:#0F160F;--line:#1C261C;--lime:#B6FF3B;--orange:#FF9A62;--text:#F2F5EE;--muted:#A0AE9B;--faint:#83917E}
    html,body,[class*="css"]{font-family:Inter,sans-serif;color:var(--text)}
    h1,h2,h3,.brand,.section-title{font-family:"Space Grotesk",sans-serif}
    .stApp{background:var(--bg);color:var(--text)}
    [data-testid="stHeader"],[data-testid="stToolbar"],footer,#MainMenu{visibility:hidden;height:0}
    .block-container{max-width:1480px;padding:1.25rem 2.5rem 3rem}
    [data-testid="stSidebar"]{display:none}
    [data-testid="stSidebar"]>div:first-child{padding-top:1.15rem}
    [data-testid="stSidebar"] .block-container{padding:1.2rem 1rem}
    .brand{display:flex;align-items:center;gap:10px;font-weight:700;font-size:1.35rem;letter-spacing:-.04em;padding:.15rem 0 1.7rem;color:var(--text)}
    .brand-mark{width:36px;height:36px;background:var(--lime);color:#10150C;border-radius:10px;display:inline-flex;align-items:center;justify-content:center}
    .brand .ai{color:var(--lime)}
    .top-brand,.top-brand:visited,.top-brand:hover,.top-brand:focus{text-decoration:none!important;color:var(--text)}
    .top-brand{display:flex;align-items:center;gap:10px;padding:8px 0 12px}
    [data-testid="stHorizontalBlock"]>[data-testid="column"]:first-child [data-testid="stPageLink"] a{display:flex;justify-content:flex-start;align-items:center;gap:9px;min-height:48px;padding:0 2px;background:transparent!important;border:0!important;color:var(--text)!important;font:700 1.25rem "Space Grotesk",sans-serif;text-decoration:none!important;white-space:nowrap}
    [data-testid="stHorizontalBlock"]>[data-testid="column"]:first-child [data-testid="stPageLink"] a:hover{background:transparent!important;color:var(--text)!important;text-decoration:none!important}
    [data-testid="stHorizontalBlock"]>[data-testid="column"]:first-child [data-testid="stPageLink"] [data-testid="stIconMaterial"]{color:var(--lime)!important}
    .brand-word{font:700 1.25rem "Space Grotesk",sans-serif;color:var(--text)}
    .brand-word .ai{color:var(--lime)}
    .fp-home-hero{display:flex;flex-wrap:wrap;align-items:center;gap:32px;padding:3rem 1rem 4rem;max-width:1180px;margin:0 auto}
    .fp-home-copy{flex:1 1 380px;display:flex;flex-direction:column;align-items:flex-start;gap:16px}
    .fp-home-copy h1{font:700 clamp(38px,5vw,62px)/1.05 "Space Grotesk",sans-serif;letter-spacing:-.045em;margin:.2rem 0;color:var(--text)}
    .fp-home-copy p{color:var(--muted);font-size:1.05rem;max-width:540px}
    .fp-home-cta{display:inline-flex;align-items:center;gap:10px;background:var(--lime);color:#10150C!important;min-height:46px;padding:0 20px;border-radius:10px;font-weight:700;text-decoration:none!important;transition:transform .18s ease,background .18s ease}
    .fp-home-cta:hover{background:#C7FF70;transform:translateY(-2px)}
    .fp-log-card{flex:1 1 320px;padding:22px;background:linear-gradient(180deg,#121912,#0C120C);border:1px solid var(--line);border-radius:16px}
    .fp-week-chart{height:190px;display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:10px;align-items:end}
    .fp-week-chart i{display:block;background:var(--lime);border-radius:6px 6px 3px 3px;animation:page-enter .5s ease-out both}
    .fp-week-chart i.blank{height:100%!important;background:transparent;border:1.5px dashed #64705F}
    .fp-week-labels{display:grid;grid-template-columns:repeat(7,1fr);gap:10px;color:var(--muted);font-size:11px;text-align:center;margin-top:10px}
    .fp-log-card p{margin:14px 0 0;color:var(--muted);font-size:.82rem}.fp-log-card p span{color:#71806D}
    .fp-home-band{background:linear-gradient(180deg,#101710,#0B110B);border-top:1px solid var(--line);border-bottom:1px solid var(--line)}
    .fp-home-content{max-width:760px;margin:0 auto;padding:3.5rem 1.25rem;display:flex;flex-direction:column;gap:16px}
    .fp-home-content h2,.fp-home-goals h2{font:600 clamp(28px,4vw,40px)/1.1 "Space Grotesk",sans-serif;margin:0;color:var(--text)}
    .fp-home-content p{font-size:1rem;line-height:1.7;color:var(--muted)}
    .fp-home-goals{max-width:1180px;margin:0 auto;padding:3.5rem 1.25rem;display:grid;grid-template-columns:minmax(200px,.8fr) 1.5fr;gap:36px;align-items:start}
    .fp-home-goals>div>p{color:var(--muted);margin-top:12px}
    .fp-home-goals ul{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:20px}
    .fp-home-goals li{border-top:3px solid var(--lime);padding:14px 0;color:var(--text);font:500 18px/1.4 "Space Grotesk",sans-serif}
    .fp-home-muted,.fp-home-footer{color:var(--muted)!important;font-size:.88rem!important}
    .fp-home-footer{max-width:760px;margin:0 auto;padding:1.75rem 1.25rem}
    @keyframes page-enter{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:translateY(0)}}
    @keyframes nav-glow{0%,100%{text-shadow:0 0 0 rgba(182,255,59,0)}50%{text-shadow:0 0 10px rgba(182,255,59,.28)}}
    .block-container{animation:page-enter .42s ease-out both}
    [data-testid="stVerticalBlockBorderWrapper"]{transition:border-color .2s ease,transform .2s ease}
    [data-testid="stVerticalBlockBorderWrapper"]:hover{border-color:#2B3D25;transform:translateY(-1px)}
    [data-testid="stHorizontalBlock"] [data-testid="stPageLink"] a{transition:color .18s ease,text-shadow .18s ease}
    [data-testid="stHorizontalBlock"] [data-testid="stPageLink"] a:hover{animation:nav-glow .8s ease-in-out}
    .stButton>button,.stDownloadButton>button{transition:transform .16s ease,background-color .16s ease,border-color .16s ease}
    .stButton>button:hover,.stDownloadButton>button:hover{transform:translateY(-1px)}
    @media(prefers-reduced-motion:reduce){*,*::before,*::after{animation-duration:.01ms!important;animation-iteration-count:1!important;scroll-behavior:auto!important;transition-duration:.01ms!important}}
    .top-brand .nav-label{margin:0 0 0 auto}
    [data-testid="stHorizontalBlock"] [data-testid="stPageLink"]{margin:0}
    [data-testid="stHorizontalBlock"] [data-testid="stPageLink"] a,[data-testid="stHorizontalBlock"] [data-testid="stPageLink"] a:visited{display:flex;justify-content:flex-end;align-items:center;min-height:44px;padding:0 4px;border:0;border-radius:0;background:transparent!important;color:#B6FF3B!important;font-size:14px;font-weight:500;text-decoration:none;white-space:nowrap}
    [data-testid="stHorizontalBlock"] [data-testid="stPageLink"] a:hover{background:transparent!important;color:#B6FF3B!important;text-decoration:underline;text-underline-offset:5px}
    [data-testid="stRadio"] [role="radio"][aria-checked="true"]{color:var(--lime)!important}
    [data-testid="stRadio"] [role="radio"][aria-checked="true"]>div:first-child{border-color:var(--lime)!important;background:var(--lime)!important}
    [data-testid="stCheckbox"] [role="checkbox"][aria-checked="true"],[data-testid="stToggle"] [role="switch"][aria-checked="true"]{background-color:var(--lime)!important;border-color:var(--lime)!important}
    .eyebrow{font-size:10px;line-height:1.4;letter-spacing:.12em;text-transform:uppercase;color:var(--muted);font-weight:700}
    .hero{display:flex;justify-content:space-between;align-items:flex-end;gap:24px;margin:1.1rem 0 1.7rem}
    .hero h1{font-size:34px;line-height:1.12;letter-spacing:-.04em;margin:.45rem 0;color:var(--text);font-weight:700}
    .hero p,.muted{color:var(--muted);font-size:.92rem;margin:0}
    .breadcrumb{display:flex;justify-content:space-between;align-items:center;color:var(--muted);font-size:.82rem;padding:.1rem 0 .55rem;border-bottom:1px solid #142014}
    .card,[data-testid="stVerticalBlockBorderWrapper"]{background:linear-gradient(180deg,#0F160F,#0A0F0A);border:1px solid var(--line);border-radius:16px;padding:14px 18px;margin-bottom:14px}
    [data-testid="stVerticalBlockBorderWrapper"]>div{border:0!important}
    .section-title{font-size:17px;font-weight:600;margin:.3rem 0 .85rem;color:var(--text)}
    .icon-tile{width:36px;height:36px;border-radius:10px;background:#152015;color:var(--lime);display:inline-flex;align-items:center;justify-content:center}
    .icon-tile.orange{color:var(--orange);background:#21170F}
    .nav-label{color:var(--muted);font-size:10px;letter-spacing:.14em;font-weight:700;margin:.15rem 0 .45rem}
    .custom-nav{position:relative;display:flex;align-items:center;min-height:44px;padding-left:11px;border-radius:9px;color:var(--muted);margin:3px 0}
    .custom-nav.active{background:#142014;border-left:2px solid var(--lime);color:var(--lime)}
    .custom-nav .nav-icon{position:absolute;left:12px;top:13px;z-index:2;pointer-events:none}
    .custom-nav .nav-active-dot{position:absolute;right:11px;width:6px;height:6px;border-radius:50%;background:var(--lime)}
    .custom-nav [data-testid="stPageLink"]{width:100%;margin:0}
    .custom-nav [data-testid="stPageLink"] a{min-height:44px;padding:0 10px 0 35px;background:transparent;border:0;color:inherit;font-weight:600;text-decoration:none}
    .custom-nav [data-testid="stPageLink"] a:hover{background:#111A11;color:var(--text)}
    .stButton>button,.stDownloadButton>button{min-height:44px;border-radius:10px;border:1px solid #293629;background:transparent;color:var(--text);font-weight:600}
    .stButton>button[kind="primary"],.stFormSubmitButton>button[kind="primary"]{background:#B6FF3B!important;border-color:#B6FF3B!important;color:#10150C!important}
    [data-testid="stFormSubmitButton"] button,[data-testid="stBaseButton-primary"],[data-testid="stBaseButton-primaryFormSubmit"]{background:#B6FF3B!important;background-color:#B6FF3B!important;border-color:#B6FF3B!important;color:#10150C!important}
    .stButton>button:hover{border-color:var(--lime);color:var(--lime)}
    .stButton>button[kind="primary"]:hover{background:#C7FF70;color:#10150C}
    .stFormSubmitButton>button[kind="primary"]:hover{background:#C7FF70!important;color:#10150C!important}
    :focus-visible{outline:2px solid var(--lime)!important;outline-offset:2px!important}
    [data-testid="stMetric"]{background:linear-gradient(180deg,#0F160F,#0A0F0A);border:1px solid var(--line);border-radius:16px;padding:1rem 1.1rem}
    [data-testid="stMetricLabel"]{color:var(--muted)} [data-testid="stMetricValue"]{color:var(--text);font-family:"Space Grotesk",sans-serif}
    [data-testid="stDataFrame"]{border:1px solid var(--line);border-radius:12px;overflow:hidden}
    [data-testid="stProgressBar"]>div>div{background:var(--lime)}
    [data-testid="stAlert"]{border:1px solid var(--line);background:#0C130C;color:var(--muted)}
    input,textarea,[data-baseweb="select"]>div{background:#0C130C!important;color:var(--text)!important;border-color:var(--line)!important;min-height:44px}
    [data-testid="stExpander"]{border-color:var(--line);border-radius:12px}
    .note-bar{border:1px solid var(--line);border-radius:10px;padding:12px 14px;color:var(--muted);display:flex;gap:10px;align-items:center;background:#0B120B}
    .empty-state{text-align:center;color:var(--muted);padding:24px 12px}
    .empty-state .icon-tile{width:44px;height:44px;margin:0 auto 12px;border-radius:13px}
    @media(max-width:800px){
      .block-container{padding:.75rem .85rem 1.5rem}
      .hero{align-items:flex-start;flex-direction:column;gap:12px;margin:.8rem 0 1.2rem}
      .hero h1{font-size:29px}
      [data-testid="stHorizontalBlock"]{flex-wrap:wrap;gap:.45rem}
      [data-testid="stHorizontalBlock"]>[data-testid="column"]{min-width:min(100%,280px)!important;flex:1 1 100%}
      .top-brand{padding:5px 0}
      .top-brand .brand-mark{width:34px;height:34px}
      [data-testid="stHorizontalBlock"] [data-testid="stPageLink"] a{justify-content:flex-start;padding:0 6px;font-size:13px}
      .breadcrumb{font-size:.74rem;gap:8px;flex-wrap:wrap}
      [data-testid="stVerticalBlockBorderWrapper"]{padding:12px!important;border-radius:13px}
      [data-testid="stMetric"]{padding:.75rem!important}
      [data-testid="stMetricValue"]{font-size:1.25rem}
      input,textarea,[data-baseweb="select"]>div{font-size:16px!important}
      .stButton>button,.stDownloadButton>button{width:100%;white-space:normal}
      .fp-home-hero{padding:2rem .25rem 2.5rem;gap:22px}
      .fp-week-chart{height:150px;gap:6px}
      .fp-week-labels{gap:6px;font-size:10px}
      .fp-home-goals{grid-template-columns:1fr;gap:20px;padding:2.5rem 1rem}
      .fp-home-goals ul{grid-template-columns:1fr;gap:10px}
      .fp-home-content{padding:2.5rem 1rem}
    }
    @media(max-width:480px){
      .block-container{padding:.55rem .65rem 1.2rem}
      .hero h1{font-size:26px}
      [data-testid="stHorizontalBlock"]>[data-testid="column"]{min-width:100%!important}
      [data-testid="stDataFrame"]{overflow-x:auto}
      .note-bar{align-items:flex-start;font-size:.85rem}
    }
    </style>
    """, unsafe_allow_html=True)

