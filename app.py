import streamlit as st
import json
import os
from datetime import datetime
from dotenv import load_dotenv
from week1_fda import get_fda_latest, get_federal_register_guidance, get_fda_drug_approvals
from week1_ema import get_ema_guidance, get_ema_news
from week2_summarizer import summarize_guidance, analyze_trial_impact
from week2_qa import answer_regulatory_question, compare_fda_ema

load_dotenv()

st.set_page_config(page_title="RegAI", layout="wide", page_icon="⚖️", initial_sidebar_state="collapsed")

if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = False

if st.session_state.dark_mode:
    BG="#0a0e1a";SURFACE="#0f172a";BORDER="#1e293b";TEXT="#f1f5f9";SUBTEXT="#94a3b8"
    ACCENT="#818cf8";GREEN="#22c55e";RED="#ef4444";MUTED="#334155"
    INFO_BG="rgba(129,140,248,0.1)";INFO_BOR="rgba(129,140,248,0.3)";INFO_COL="#a5b4fc"
    WARN_BG="rgba(251,191,36,0.1)";WARN_BOR="rgba(251,191,36,0.3)";WARN_COL="#fde68a"
    OK_BG="rgba(34,197,94,0.1)";OK_BOR="rgba(34,197,94,0.3)";OK_COL="#86efac"
    TAB_ACT="#4f46e5";THEME_ICON="☀️";THEME_LABEL="Light Mode"
else:
    BG="#f0f2f8";SURFACE="#ffffff";BORDER="#d1d5db";TEXT="#111827";SUBTEXT="#374151"
    ACCENT="#4f46e5";GREEN="#15803d";RED="#be123c";MUTED="#9ca3af"
    INFO_BG="#eef2ff";INFO_BOR="#c7d2fe";INFO_COL="#3730a3"
    WARN_BG="#fefce8";WARN_BOR="#fde047";WARN_COL="#713f12"
    OK_BG="#f0fdf4";OK_BOR="#86efac";OK_COL="#14532d"
    TAB_ACT="#111827";THEME_ICON="🌙";THEME_LABEL="Dark Mode"

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap');
html,body,[class*="css"]{{font-family:'Inter',sans-serif;}}
.stApp{{background:{BG};color:{TEXT};}}
#MainMenu,footer,header{{visibility:hidden;}}
.block-container{{padding-top:0!important;padding-bottom:2rem;max-width:1300px;}}

.navbar{{background:{SURFACE};border-bottom:2px solid {BORDER};padding:0 28px;height:60px;display:flex;align-items:center;justify-content:space-between;margin:-1rem -1rem 24px -1rem;box-shadow:0 2px 8px rgba(0,0,0,0.08);position:sticky;top:0;z-index:100;}}
.nav-logo{{font-size:22px;font-weight:800;color:{ACCENT};letter-spacing:-0.5px;}}
.nav-logo span{{color:{TEXT};}}
.nav-date{{font-size:12px;color:{SUBTEXT};font-family:'JetBrains Mono',monospace;font-weight:500;}}

.stTabs [data-baseweb="tab-list"]{{background:{SURFACE};border-radius:12px;padding:5px;border:1.5px solid {BORDER};gap:2px;box-shadow:0 1px 4px rgba(0,0,0,0.05);}}
.stTabs [data-baseweb="tab"]{{background:transparent;border-radius:8px;color:{SUBTEXT};font-weight:600;font-size:14px;padding:9px 22px;border:none;}}
.stTabs [aria-selected="true"]{{background:{TAB_ACT}!important;color:#ffffff!important;font-weight:700!important;}}

.kpi-card{{background:{SURFACE};border:1.5px solid {BORDER};border-radius:14px;padding:18px 22px;box-shadow:0 2px 8px rgba(0,0,0,0.06);}}
.kpi-label{{color:{SUBTEXT};font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:1.2px;margin-bottom:6px;}}
.kpi-value{{color:{TEXT};font-size:22px;font-weight:800;font-family:'JetBrains Mono',monospace;}}

.sec-header{{font-size:11px;font-weight:800;text-transform:uppercase;letter-spacing:1.5px;color:{SUBTEXT};padding:6px 0;border-bottom:2px solid {BORDER};margin:20px 0 14px 0;}}

.doc-card{{background:{SURFACE};border:1.5px solid {BORDER};border-radius:14px;padding:18px 22px;margin-bottom:10px;position:relative;overflow:hidden;box-shadow:0 2px 8px rgba(0,0,0,0.06);transition:box-shadow 0.2s,transform 0.15s;}}
.doc-card:hover{{box-shadow:0 6px 20px rgba(0,0,0,0.1);transform:translateY(-1px);}}
.doc-card::before{{content:'';position:absolute;left:0;top:0;bottom:0;width:4px;background:{ACCENT};border-radius:4px 0 0 4px;}}
.doc-title{{font-size:15px;font-weight:700;color:{TEXT};line-height:1.5;}}
.doc-meta{{font-size:12px;color:{SUBTEXT};margin-top:5px;font-family:'JetBrains Mono',monospace;font-weight:500;}}
.doc-summary{{font-size:13px;color:{SUBTEXT};line-height:1.7;margin-top:10px;font-weight:400;}}

.badge{{display:inline-flex;align-items:center;padding:3px 10px;border-radius:20px;font-size:11px;font-weight:700;margin-right:4px;}}
.b-high{{background:rgba(190,18,60,0.1);color:{RED};border:1px solid rgba(190,18,60,0.25);}}
.b-medium{{background:rgba(180,83,9,0.1);color:#b45309;border:1px solid rgba(180,83,9,0.25);}}
.b-low{{background:rgba(21,128,61,0.1);color:{GREEN};border:1px solid rgba(21,128,61,0.25);}}
.b-fda{{background:rgba(79,70,229,0.1);color:{ACCENT};border:1px solid rgba(79,70,229,0.25);}}
.b-ema{{background:rgba(37,99,235,0.1);color:#1d4ed8;border:1px solid rgba(37,99,235,0.25);}}
.b-neutral{{background:{BG};color:{SUBTEXT};border:1.5px solid {BORDER};font-weight:600;}}

.qa-card{{background:{SURFACE};border:1.5px solid {BORDER};border-radius:16px;padding:24px;margin-top:12px;box-shadow:0 2px 8px rgba(0,0,0,0.06);}}
.qa-answer{{font-size:15px;color:{TEXT};line-height:1.9;font-weight:400;}}

.info-pill{{background:{INFO_BG};border:1.5px solid {INFO_BOR};border-radius:10px;padding:12px 18px;color:{INFO_COL};font-size:13px;margin:8px 0;font-weight:600;}}
.warn-pill{{background:{WARN_BG};border:1.5px solid {WARN_BOR};border-radius:10px;padding:12px 18px;color:{WARN_COL};font-size:13px;margin:8px 0;font-weight:600;}}
.ok-pill{{background:{OK_BG};border:1.5px solid {OK_BOR};border-radius:10px;padding:12px 18px;color:{OK_COL};font-size:13px;margin:8px 0;font-weight:600;}}

.stButton>button{{background:{TAB_ACT};color:#ffffff;border:none;border-radius:10px;font-weight:700;font-size:14px;padding:11px 24px;box-shadow:0 3px 10px rgba(0,0,0,0.2);transition:all 0.2s;letter-spacing:0.2px;}}
.stButton>button:hover{{opacity:0.9;transform:translateY(-2px);box-shadow:0 5px 15px rgba(0,0,0,0.25);}}
div[data-testid="column"]:last-child .stButton>button{{background:transparent;color:{SUBTEXT};border:1.5px solid {BORDER};box-shadow:none;font-size:13px;padding:6px 14px;border-radius:8px;margin-top:-52px;float:right;}}
div[data-testid="column"]:last-child .stButton>button:hover{{background:{BG};transform:none;box-shadow:none;}}

.stSelectbox>div>div,.stTextInput>div>div>input,.stTextArea>div>div>textarea{{background:{SURFACE}!important;border:1.5px solid {BORDER}!important;border-radius:10px!important;color:{TEXT}!important;font-weight:500!important;}}
.stTextInput label,.stTextArea label,.stSelectbox label{{color:{TEXT}!important;font-weight:600!important;font-size:13px!important;}}
.streamlit-expanderHeader{{background:{SURFACE}!important;border:1.5px solid {BORDER}!important;border-radius:10px!important;color:{TEXT}!important;font-weight:700!important;}}
</style>
""", unsafe_allow_html=True)

# NAVBAR
st.markdown(f'<div class="navbar"><div class="nav-logo">Reg<span>AI</span> ⚖️</div><div class="nav-date">{datetime.now().strftime("%a, %b %d %Y")}</div></div>', unsafe_allow_html=True)
# Theme toggle — inline below navbar
toggle_col = st.columns([8,2])[1]
with toggle_col:
    if st.button(f"{THEME_ICON} {THEME_LABEL}", key="theme_toggle"):
        st.session_state.dark_mode = not st.session_state.dark_mode
        st.rerun()

tab1, tab2, tab3, tab4 = st.tabs(["📡  Monitor", "📄  Analyze", "💬  Ask", "⚖️  Compare"])

# ══════════════════════════════
# TAB 1: MONITOR
# ══════════════════════════════
with tab1:
    st.markdown('<div class="sec-header">Live Regulatory Feed — FDA + EMA</div>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        topic = st.text_input("Filter by topic", placeholder="e.g. oncology, CDISC, informed consent")
    with col2:
        days_back = st.selectbox("Time range", [7, 14, 30, 60, 90], index=2)

    if st.button("🔄 Load Latest Guidance"):
        col1, col2 = st.columns(2)

        with col1:
            st.markdown('<div class="sec-header">🇺🇸 FDA Documents</div>', unsafe_allow_html=True)
            with st.spinner("Fetching FDA..."):
                fda_docs = get_federal_register_guidance(topic, days_back=days_back, limit=8) if topic else get_fda_latest(limit=8)

            if fda_docs:
                for doc in fda_docs:
                    urgency = "HIGH" if any(w in doc['title'].lower() for w in ['safety','recall','warning','alert']) else "LOW"
                    urg_class = "b-high" if urgency == "HIGH" else "b-low"
                    abstract_html = f'<div class="doc-summary">{doc["abstract"][:200]}</div>' if doc.get("abstract") else ""
                    url_html = f'<a href="{doc["url"]}" target="_blank" style="font-size:12px;color:{ACCENT};text-decoration:none;margin-top:8px;display:inline-block;font-weight:600;">Read full document →</a>' if doc.get("url") else ""
                    st.markdown(f"""<div class="doc-card">
                        <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:8px;">
                            <div class="doc-title">{doc['title'][:100]}</div>
                            <div style="white-space:nowrap;"><span class="badge b-fda">FDA</span><span class="badge {urg_class}">{urgency}</span></div>
                        </div>
                        <div class="doc-meta">📅 {doc['date']} · {doc.get('type','Document')}</div>
                        {abstract_html}{url_html}
                    </div>""", unsafe_allow_html=True)
            else:
                st.markdown('<div class="info-pill">No FDA documents found for this filter.</div>', unsafe_allow_html=True)

        with col2:
            st.markdown('<div class="sec-header">🇪🇺 EMA Documents</div>', unsafe_allow_html=True)
            with st.spinner("Fetching EMA..."):
                ema_docs = get_ema_guidance(topic) if topic else get_ema_news()

            if ema_docs:
                for doc in ema_docs:
                    summary_html = f'<div class="doc-summary">{doc["summary"][:200]}</div>' if doc.get("summary") else ""
                    url_html = f'<a href="{doc["url"]}" target="_blank" style="font-size:12px;color:{ACCENT};text-decoration:none;margin-top:8px;display:inline-block;font-weight:600;">Read full document →</a>' if doc.get("url") else ""
                    st.markdown(f"""<div class="doc-card">
                        <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:8px;">
                            <div class="doc-title">{doc['title'][:100]}</div>
                            <span class="badge b-ema">EMA</span>
                        </div>
                        <div class="doc-meta">📅 {doc.get('date','Recent')}</div>
                        {summary_html}{url_html}
                    </div>""", unsafe_allow_html=True)
            else:
                st.markdown('<div class="info-pill">No EMA documents found.</div>', unsafe_allow_html=True)

        st.markdown('<div class="sec-header">💊 Recent FDA Drug Approvals</div>', unsafe_allow_html=True)
        with st.spinner("Fetching approvals..."):
            approvals = get_fda_drug_approvals(limit=5)
        cols = st.columns(5)
        for col, app in zip(cols, approvals):
            with col:
                st.markdown(f'<div class="kpi-card"><div class="kpi-label">FDA Approval</div><div class="kpi-value" style="font-size:13px;letter-spacing:0;font-weight:700;">{app["title"][:40]}</div><div style="color:{SUBTEXT};font-size:11px;margin-top:4px;font-weight:500;">{app["sponsor"][:30]}</div></div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="info-pill">📡 Click "Load Latest Guidance" to fetch live FDA + EMA regulatory documents.</div>', unsafe_allow_html=True)

# ══════════════════════════════
# TAB 2: ANALYZE
# ══════════════════════════════
with tab2:
    st.markdown('<div class="sec-header">AI Document Analysis + Trial Impact Assessment</div>', unsafe_allow_html=True)
    st.markdown('<div class="info-pill">📄 Paste a regulatory document below. AI will summarize it and assess the specific impact on your clinical trial.</div>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        st.markdown(f'<div style="font-size:14px;font-weight:700;color:{TEXT};margin-bottom:8px;">Document Details</div>', unsafe_allow_html=True)
        doc_title = st.text_input("Document title", placeholder="e.g. FDA Guidance on Oncology Clinical Trials")
        doc_abstract = st.text_area("Abstract / Summary", height=150, placeholder="Paste the document abstract or summary here...")
        doc_agency = st.selectbox("Agency", ["FDA", "EMA"])
        doc_date = st.text_input("Date", placeholder="e.g. 2026-04-01")

    with col2:
        st.markdown(f'<div style="font-size:14px;font-weight:700;color:{TEXT};margin-bottom:8px;">Your Trial Profile</div>', unsafe_allow_html=True)
        trial_name = st.text_input("Trial name", placeholder="e.g. Phase 2 NSCLC Study")
        trial_area = st.text_input("Therapeutic area", placeholder="e.g. Oncology")
        trial_phase = st.selectbox("Phase", ["Phase 1", "Phase 2", "Phase 3", "Phase 4"])
        trial_indication = st.text_input("Indication", placeholder="e.g. Non-Small Cell Lung Cancer")
        trial_status = st.selectbox("Status", ["Planning", "Ongoing", "Completed"])

    if st.button("🤖 Analyze Document"):
        if doc_title:
            doc = {"title": doc_title, "abstract": doc_abstract, "date": doc_date, "type": "Guidance"}
            trial = {"trial_name": trial_name, "therapeutic_area": trial_area,
                    "phase": trial_phase, "indication": trial_indication, "status": trial_status}

            col1, col2 = st.columns(2)
            with col1:
                with st.spinner("Summarizing document..."):
                    summary = summarize_guidance(doc, doc_agency)

                urgency = summary.get('urgency','LOW')
                urg_class = "b-high" if urgency == "HIGH" else ("b-medium" if urgency == "MEDIUM" else "b-low")
                action = summary.get('action_required','NO')
                key_points = ''.join([f"<div style='font-size:13px;color:{SUBTEXT};padding:4px 0;border-bottom:1px solid {BG};'>• {p}</div>" for p in summary.get('key_points',[])])
                impacts = ''.join([f"<div style='font-size:13px;color:{TEXT};padding:4px 0;'>→ {p}</div>" for p in summary.get('impact_on_trials',[])])

                st.markdown(f"""<div class="doc-card">
                    <div style="display:flex;gap:8px;margin-bottom:12px;flex-wrap:wrap;">
                        <span class="badge {'b-fda' if doc_agency=='FDA' else 'b-ema'}">{doc_agency}</span>
                        <span class="badge {urg_class}">Urgency: {urgency}</span>
                        <span class="badge {'b-high' if action=='YES' else 'b-low'}">Action Required: {action}</span>
                    </div>
                    <div class="doc-title">{summary.get('title','')}</div>
                    <div class="doc-summary" style="margin-top:10px;">{summary.get('summary','')}</div>
                    <div style="margin-top:14px;">
                        <div style="font-size:11px;font-weight:800;text-transform:uppercase;letter-spacing:1px;color:{SUBTEXT};margin-bottom:8px;">Key Points</div>
                        {key_points}
                    </div>
                    <div style="margin-top:14px;">
                        <div style="font-size:11px;font-weight:800;text-transform:uppercase;letter-spacing:1px;color:{SUBTEXT};margin-bottom:8px;">Impact on Trials</div>
                        {impacts}
                    </div>
                </div>""", unsafe_allow_html=True)

            with col2:
                with st.spinner("Analyzing trial impact..."):
                    impact = analyze_trial_impact(summary, trial)

                impact_level = impact.get('impact_level','LOW')
                imp_color = RED if impact_level == "HIGH" else ("#b45309" if impact_level == "MEDIUM" else GREEN)
                actions = ''.join([f"<div style='font-size:13px;color:{TEXT};padding:5px 0;border-bottom:1px solid {BG};'>✅ {a}</div>" for a in impact.get('required_actions',['No actions required'])])
                sections = ''.join([f'<span class="badge b-neutral">{s}</span>' for s in impact.get("affected_sections",[])])

                st.markdown(f"""<div class="doc-card">
                    <div style="font-size:24px;font-weight:800;color:{imp_color};margin-bottom:10px;">Impact: {impact_level}</div>
                    <div class="doc-summary">{impact.get('reasoning','')}</div>
                    <div style="margin-top:14px;">
                        <div style="font-size:11px;font-weight:800;text-transform:uppercase;letter-spacing:1px;color:{SUBTEXT};margin-bottom:8px;">Required Actions</div>
                        {actions}
                    </div>
                    <div style="margin-top:14px;">
                        <div style="font-size:11px;font-weight:800;text-transform:uppercase;letter-spacing:1px;color:{SUBTEXT};margin-bottom:6px;">Recommendation</div>
                        <div style="font-size:13px;color:{TEXT};font-weight:500;">{impact.get('recommendation','')}</div>
                    </div>
                    <div style="margin-top:14px;">
                        <div style="font-size:11px;font-weight:800;text-transform:uppercase;letter-spacing:1px;color:{SUBTEXT};margin-bottom:8px;">Affected Sections</div>
                        <div style="display:flex;gap:6px;flex-wrap:wrap;">{sections}</div>
                    </div>
                </div>""", unsafe_allow_html=True)
        else:
            st.markdown('<div class="warn-pill">⚠️ Please enter a document title to analyze.</div>', unsafe_allow_html=True)

# ══════════════════════════════
# TAB 3: ASK
# ══════════════════════════════
with tab3:
    st.markdown('<div class="sec-header">Ask Any Regulatory Question</div>', unsafe_allow_html=True)
    st.markdown('<div class="info-pill">💬 Ask questions about FDA/EMA regulations, trial requirements, and guidelines. AI searches live regulatory sources to answer.</div>', unsafe_allow_html=True)

    st.markdown(f'<div style="font-size:13px;font-weight:700;color:{SUBTEXT};margin-bottom:8px;">QUICK QUESTIONS</div>', unsafe_allow_html=True)
    suggested = [
        "What are FDA requirements for DSMB in Phase 3 oncology trials?",
        "What is the EMA position on adaptive trial designs?",
        "What does FDA require for pediatric study plans?",
        "What are ICH E6 GCP requirements for electronic records?",
        "When is a Type B meeting with FDA required?"
    ]
    cols = st.columns(3)
    for i, q in enumerate(suggested[:3]):
        with cols[i]:
            if st.button(q[:35]+"...", key=f"sq_{i}"):
                st.session_state.suggested_q = q

    question = st.text_area("Your question",
        value=st.session_state.get("suggested_q",""),
        height=80,
        placeholder="e.g. What are the FDA requirements for a Type B meeting request?")

    if st.button("🔍 Get Answer"):
        if question:
            with st.spinner("Searching regulatory sources..."):
                result = answer_regulatory_question(question)

            confidence = result.get('confidence','LOW')
            conf_color = GREEN if confidence == "HIGH" else ("#b45309" if confidence == "MEDIUM" else RED)
            refs = ''.join([f'<span class="badge b-neutral">{r}</span>' for r in result.get("key_references",[])])

            st.markdown(f"""<div class="qa-card">
                <div style="display:flex;align-items:flex-start;gap:12px;margin-bottom:16px;padding-bottom:16px;border-bottom:1.5px solid {BORDER};">
                    <span style="font-size:22px;">💬</span>
                    <span style="font-size:15px;font-weight:700;color:{TEXT};line-height:1.5;">{question}</span>
                </div>
                <div class="qa-answer">{result.get('answer','')}</div>
                <div style="margin-top:16px;display:flex;gap:8px;align-items:center;flex-wrap:wrap;">
                    <span style="font-size:12px;font-weight:700;color:{SUBTEXT};">CONFIDENCE:</span>
                    <span style="font-size:13px;font-weight:800;color:{conf_color};">{confidence}</span>
                    {refs}
                </div>
                {f'<div style="margin-top:12px;font-size:13px;color:{SUBTEXT};font-style:italic;padding:10px;background:{BG};border-radius:8px;">⚠️ {result.get("caveats","")}</div>' if result.get("caveats") else ""}
                {f'<div style="margin-top:10px;font-size:13px;color:{ACCENT};font-weight:600;">💡 Follow-up: {result.get("follow_up","")}</div>' if result.get("follow_up") else ""}
            </div>""", unsafe_allow_html=True)

            if result.get('sources'):
                with st.expander("📚 Sources used"):
                    for s in result['sources']:
                        if s.get('url'):
                            st.markdown(f"- [{s['title'][:80]}]({s['url']})")
        else:
            st.markdown('<div class="warn-pill">⚠️ Please enter a question.</div>', unsafe_allow_html=True)

# ══════════════════════════════
# TAB 4: COMPARE
# ══════════════════════════════
with tab4:
    st.markdown('<div class="sec-header">FDA vs EMA Regulatory Comparison</div>', unsafe_allow_html=True)
    st.markdown('<div class="info-pill">⚖️ Compare FDA and EMA requirements side by side. Essential for planning global clinical trials.</div>', unsafe_allow_html=True)

    topics = [
        "informed consent procedures",
        "safety reporting requirements",
        "adaptive trial design",
        "pediatric development plans",
        "biomarker validation",
        "real world evidence",
        "CDISC submission requirements",
        "orphan drug designation"
    ]
    col1, col2 = st.columns(2)
    with col1:
        selected_topic = st.selectbox("Select topic", topics)
    with col2:
        custom_topic = st.text_input("Or enter custom topic", placeholder="e.g. electronic patient reported outcomes")

    topic_to_use = custom_topic if custom_topic else selected_topic

    if st.button("⚖️ Compare FDA vs EMA"):
        with st.spinner(f"Comparing FDA and EMA on: {topic_to_use}..."):
            comparison = compare_fda_ema(topic_to_use)

        col1, col2 = st.columns(2)
        with col1:
            st.markdown(f"""<div class="doc-card">
                <div style="display:flex;align-items:center;gap:10px;margin-bottom:14px;">
                    <span style="font-size:24px;">🇺🇸</span>
                    <span style="font-size:17px;font-weight:800;color:{TEXT};">FDA Position</span>
                    <span class="badge b-fda">FDA</span>
                </div>
                <div class="doc-summary" style="font-size:14px;color:{TEXT};">{comparison.get('fda_position','')}</div>
            </div>""", unsafe_allow_html=True)

        with col2:
            st.markdown(f"""<div class="doc-card">
                <div style="display:flex;align-items:center;gap:10px;margin-bottom:14px;">
                    <span style="font-size:24px;">🇪🇺</span>
                    <span style="font-size:17px;font-weight:800;color:{TEXT};">EMA Position</span>
                    <span class="badge b-ema">EMA</span>
                </div>
                <div class="doc-summary" style="font-size:14px;color:{TEXT};">{comparison.get('ema_position','')}</div>
            </div>""", unsafe_allow_html=True)

        st.markdown('<div class="sec-header">Key Differences</div>', unsafe_allow_html=True)
        for d in comparison.get('key_differences',[]):
            st.markdown(f'<div style="background:{SURFACE};border:1.5px solid {BORDER};border-radius:10px;padding:12px 18px;margin-bottom:8px;font-size:14px;color:{TEXT};font-weight:500;">⚡ {d}</div>', unsafe_allow_html=True)

        st.markdown('<div class="sec-header">Harmonized Areas</div>', unsafe_allow_html=True)
        for h in comparison.get('harmonized_areas',[]):
            st.markdown(f'<div style="background:{OK_BG};border:1.5px solid {OK_BOR};border-radius:10px;padding:12px 18px;margin-bottom:8px;font-size:14px;color:{OK_COL};font-weight:600;">✅ {h}</div>', unsafe_allow_html=True)

        st.markdown(f'<div class="ok-pill">💡 <strong>Recommendation for Global Trials:</strong> {comparison.get("recommendation","")}</div>', unsafe_allow_html=True)

st.markdown(f'<div style="text-align:center;color:{MUTED};font-size:12px;padding:20px 0;border-top:2px solid {BORDER};margin-top:32px;font-weight:500;">⚠️ For research use only · All regulatory decisions require qualified expert review · RegAI 2026</div>', unsafe_allow_html=True)
