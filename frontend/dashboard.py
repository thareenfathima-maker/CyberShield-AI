"""PromptShield AI dashboard frontend foundation."""

import streamlit as st
from pages.findings import render_findings_page
from pages.risk_analysis import render_risk_analysis
from pages.security_testing import render_security_testing


st.set_page_config(
    page_title="PromptShield AI | Security workspace",
    page_icon="P",
    layout="wide",
    initial_sidebar_state="collapsed",
)

NAV_ITEMS = [
    "Overview",
    "Security Testing",
    "Findings",
    "Risk Analysis",
    "Human Review",
    "Reports",
]

PAGE_DETAILS = {
    "Overview": (
        "Your AI security workspace",
        "A clear view of assessment activity, review work, and reporting as your team connects its security workflow.",
    ),
    "Security Testing": (
        "Plan a security assessment",
        "Set up and track authorized security testing for your AI systems.",
    ),
    "Findings": (
        "Assessment findings",
        "Review evidence and validated observations from connected assessments.",
    ),
    "Risk Analysis": (
        "Understand assessment risk",
        "Explore risk summaries and prioritization when assessment data is available.",
    ),
    "Human Review": (
        "Human review queue",
        "Inspect items that need a reviewer’s context and decision.",
    ),
    "Reports": (
        "Assessment reports",
        "Organize assessment results into clear reports for your team.",
    ),
}

st.markdown(
    """
    <style>
    :root {
        --ps-navy: #142B4A;
        --ps-blue: #2563EB;
        --ps-teal: #0D9488;
        --ps-canvas: #F4F7FB;
        --ps-muted: #64748B;
        --ps-line: #E2E8F0;
        --ps-white: #FFFFFF;
    }

    .stApp {
        background: var(--ps-canvas);
        color: var(--ps-navy);
    }
    [data-testid="stHeader"] { background: transparent; }
    [data-testid="stSidebar"] { display: none; }
    .block-container {
        max-width: 1460px;
        padding: 1.25rem 2.3rem 2.5rem;
    }
    h1, h2, h3 { color: var(--ps-navy); letter-spacing: -0.035em; }
    h2 { font-size: 1.45rem !important; }
    p, [data-testid="stCaptionContainer"] { color: var(--ps-muted); }

    .topbar {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 1.5rem;
        padding: 0.45rem 0 1rem;
        border-bottom: 1px solid var(--ps-line);
    }
    .brand-lockup { display: flex; align-items: center; gap: 0.72rem; }
    .brand-mark {
        display: grid;
        place-items: center;
        width: 2.45rem;
        height: 2.45rem;
        border-radius: 0.8rem;
        background: var(--ps-navy);
        color: white;
        font-size: 1.05rem;
        font-weight: 800;
        box-shadow: 0 5px 14px rgba(20, 43, 74, 0.18);
    }
    .brand-name {
        color: var(--ps-navy);
        font-size: 1.08rem;
        line-height: 1.1;
        font-weight: 800;
        letter-spacing: -0.035em;
    }
    .brand-name span { color: var(--ps-blue); }
    .brand-caption {
        color: var(--ps-muted);
        font-size: 0.68rem;
        margin-top: 0.22rem;
        letter-spacing: 0.02em;
    }
    .connection-tag {
        display: inline-flex;
        align-items: center;
        gap: 0.48rem;
        padding: 0.5rem 0.75rem;
        border: 1px solid #D5E4F2;
        border-radius: 999px;
        background: rgba(255,255,255,0.8);
        color: #47617D;
        white-space: nowrap;
        font-size: 0.75rem;
        font-weight: 650;
    }
    .connection-dot {
        width: 0.45rem;
        height: 0.45rem;
        background: #94A3B8;
        border-radius: 50%;
    }

    div[data-testid="stRadio"] > label { display: none; }
    div[data-testid="stRadio"] > div {
        display: flex;
        flex-wrap: wrap;
        gap: 0.35rem;
        padding: 0.38rem;
        border: 1px solid var(--ps-line);
        border-radius: 0.9rem;
        background: rgba(255,255,255,0.8);
    }
    div[data-testid="stRadio"] [role="radiogroup"] label {
        min-height: 2.15rem;
        margin: 0;
        padding: 0.4rem 0.78rem;
        border-radius: 0.62rem;
        color: #52657B;
        font-size: 0.82rem;
        font-weight: 650;
        transition: background 120ms ease, color 120ms ease;
    }
    div[data-testid="stRadio"] [role="radiogroup"] label:has(input:checked) {
        background: var(--ps-navy);
        color: white;
        box-shadow: 0 3px 9px rgba(20,43,74,0.15);
    }
    div[data-testid="stRadio"] [role="radiogroup"] label p { color: inherit; }
    div[data-testid="stRadio"] input { display: none; }

    .hero {
        position: relative;
        overflow: hidden;
        margin: 1.65rem 0 1.65rem;
        padding: clamp(1.5rem, 4vw, 2.55rem);
        border: 1px solid #DCE7F3;
        border-radius: 1.35rem;
        background: linear-gradient(112deg, #FFFFFF 0%, #FFFFFF 62%, #EDF5FF 100%);
        box-shadow: 0 12px 30px rgba(20,43,74,0.045);
    }
    .hero:after {
        content: "";
        position: absolute;
        width: 17rem;
        height: 17rem;
        right: -6rem;
        top: -8rem;
        border: 1px solid rgba(37,99,235,0.1);
        border-radius: 50%;
        box-shadow: 0 0 0 2.3rem rgba(37,99,235,0.025), 0 0 0 4.6rem rgba(13,148,136,0.025);
        pointer-events: none;
    }
    .eyebrow {
        margin-bottom: 0.65rem;
        color: var(--ps-teal);
        font-size: 0.71rem;
        font-weight: 800;
        letter-spacing: 0.13em;
        text-transform: uppercase;
    }
    .hero h1 {
        position: relative;
        z-index: 1;
        margin: 0;
        color: var(--ps-navy);
        font-size: clamp(2rem, 4vw, 3rem);
        line-height: 1.08;
        letter-spacing: -0.055em;
        font-weight: 800;
    }
    .hero-copy {
        position: relative;
        z-index: 1;
        max-width: 720px;
        margin: 0.75rem 0 0;
        color: #607188;
        font-size: 0.96rem;
        line-height: 1.65;
    }
    .section-heading {
        display: flex;
        align-items: baseline;
        justify-content: space-between;
        gap: 1rem;
        margin: 1.8rem 0 0.9rem;
    }
    .section-heading h2 {
        margin: 0;
        color: var(--ps-navy);
        font-size: 1.22rem;
        font-weight: 760;
    }
    .section-heading span { color: var(--ps-muted); font-size: 0.78rem; }

    .surface-card {
        height: 100%;
        min-height: 155px;
        padding: 1.25rem 1.3rem;
        border: 1px solid var(--ps-line);
        border-radius: 1rem;
        background: var(--ps-white);
        box-shadow: 0 7px 20px rgba(20,43,74,0.035);
    }
    .card-kicker {
        display: flex;
        align-items: center;
        gap: 0.55rem;
        color: #6B7C90;
        font-size: 0.77rem;
        font-weight: 700;
    }
    .card-accent {
        width: 0.48rem;
        height: 0.48rem;
        border-radius: 0.16rem;
        background: var(--ps-blue);
    }
    .card-title {
        margin-top: 1.1rem;
        color: var(--ps-navy);
        font-size: 1.03rem;
        font-weight: 760;
        letter-spacing: -0.02em;
    }
    .card-copy {
        margin-top: 0.35rem;
        color: var(--ps-muted);
        font-size: 0.84rem;
        line-height: 1.55;
    }
    .workflow-card { min-height: 142px; }
    .workflow-number {
        color: var(--ps-blue);
        font-size: 0.73rem;
        font-weight: 850;
        letter-spacing: 0.1em;
    }
    .workflow-card .card-title { margin-top: 0.72rem; }
    .empty-state {
        padding: 2.6rem 1.4rem;
        border: 1px dashed #C5D2E1;
        border-radius: 1.1rem;
        background: rgba(255,255,255,0.75);
        text-align: center;
    }
    .empty-icon {
        display: inline-grid;
        place-items: center;
        width: 2.65rem;
        height: 2.65rem;
        margin-bottom: 0.85rem;
        border-radius: 0.85rem;
        background: #EAF2FF;
        color: var(--ps-blue);
        font-size: 1rem;
        font-weight: 850;
    }
    .empty-title {
        color: var(--ps-navy);
        font-size: 1.05rem;
        font-weight: 760;
    }
    .empty-copy {
        max-width: 560px;
        margin: 0.4rem auto 0;
        color: var(--ps-muted);
        font-size: 0.87rem;
        line-height: 1.6;
    }
    .setup-note {
        padding: 1rem 1.1rem;
        border-left: 3px solid var(--ps-teal);
        border-radius: 0 0.7rem 0.7rem 0;
        background: #EAF8F6;
        color: #326D68;
        font-size: 0.83rem;
        line-height: 1.55;
    }
    .footer {
        display: flex;
        justify-content: space-between;
        gap: 1rem;
        margin-top: 2.6rem;
        padding-top: 1rem;
        border-top: 1px solid var(--ps-line);
        color: #8190A2;
        font-size: 0.74rem;
    }
    @media (max-width: 760px) {
        .block-container { padding: 1rem 1rem 2rem; }
        .topbar { align-items: flex-start; }
        .connection-tag { font-size: 0.68rem; }
        .footer { flex-direction: column; }
    }
    footer { visibility: hidden; }
    </style>
    """,
    unsafe_allow_html=True,
)


def section_heading(title, detail=""):
    """Render a consistent section heading."""
    st.markdown(
        f'<div class="section-heading"><h2>{title}</h2><span>{detail}</span></div>',
        unsafe_allow_html=True,
    )


def empty_state(title, message, symbol="–"):
    """Show an honest empty state while no backend is connected."""
    st.markdown(
        f"""
        <div class="empty-state">
            <div class="empty-icon">{symbol}</div>
            <div class="empty-title">{title}</div>
            <div class="empty-copy">{message}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def info_card(label, title, description, accent="blue", workflow=False):
    """Render a small information card without implying live metrics."""
    card_class = "surface-card workflow-card" if workflow else "surface-card"
    if workflow:
        kicker = f'<div class="workflow-number">{label}</div>'
    else:
        kicker = (
            f'<div class="card-kicker"><span class="card-accent" '
            f'style="background:{accent}"></span>{label}</div>'
        )
    st.markdown(
        f"""
        <div class="{card_class}">
            {kicker}
            <div class="card-title">{title}</div>
            <div class="card-copy">{description}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# Brand and connection state
st.markdown(
    """
    <div class="topbar">
        <div class="brand-lockup">
            <div class="brand-mark">P</div>
            <div>
                <div class="brand-name">PromptShield <span>AI</span></div>
                <div class="brand-caption">AI security assessment platform</div>
            </div>
        </div>
        <div class="connection-tag"><span class="connection-dot"></span>Backend not connected</div>
    </div>
    """,
    unsafe_allow_html=True,
)

# Compact top-level navigation keeps the full canvas available for the workspace.
selected_section = st.radio(
    "Workspace navigation",
    NAV_ITEMS,
    horizontal=True,
    label_visibility="collapsed",
    key="promptshield_navigation",
)

page_title, page_copy = PAGE_DETAILS[selected_section]
st.markdown(
    f"""
    <section class="hero">
        <div class="eyebrow">Security workspace / {selected_section}</div>
        <h1>{page_title}</h1>
        <p class="hero-copy">{page_copy}</p>
    </section>
    """,
    unsafe_allow_html=True,
)


if selected_section == "Overview":
    section_heading("Workspace at a glance", "Data will appear when a backend is connected")
    overview_columns = st.columns(3, gap="medium")
    overview_cards = [
        ("ASSESSMENTS", "No assessment data", "Connect an assessment source to view testing activity.", "#2563EB"),
        ("FINDINGS", "No findings data", "Validated observations will be available here.", "#0D9488"),
        ("HUMAN REVIEW", "No review data", "Items that need reviewer attention will appear here.", "#7290C4"),
    ]
    for column, card in zip(overview_columns, overview_cards):
        with column:
            info_card(*card)

    section_heading("A clear path from testing to action", "Assessment workflow")
    workflow_columns = st.columns(4, gap="medium")
    workflow_items = [
        ("01 / SCOPE", "Configure", "Define the system and assessment scope."),
        ("02 / TEST", "Assess", "Run approved checks against the AI system."),
        ("03 / REVIEW", "Validate", "Review evidence and confirm observations."),
        ("04 / SHARE", "Report", "Communicate outcomes in a clear report."),
    ]
    for column, (step, title, description) in zip(workflow_columns, workflow_items):
        with column:
            info_card(step, title, description, workflow=True)

    st.markdown(
        '<div class="setup-note" style="margin-top:1.25rem">This workspace is a frontend preview. '
        'Assessment activity, findings, and risk summaries are not yet connected.</div>',
        unsafe_allow_html=True,
    )

elif selected_section == "Security Testing":
    render_security_testing()

elif selected_section == "Findings":
    render_findings_page()

elif selected_section == "Risk Analysis":
    render_risk_analysis()

elif selected_section == "Human Review":
    section_heading("Review queue", "Human validation")
    empty_state(
        "No review items to display",
        "Items requiring a human decision will appear here when the review workflow is connected.",
        "04",
    )

elif selected_section == "Reports":
    section_heading("Report library", "Share assessment outcomes")
    empty_state(
        "No reports available",
        "Reports can be prepared here after assessment data is connected.",
        "05",
    )

st.markdown(
    """
    <div class="footer">
        <span>PromptShield AI · Security assessment workspace</span>
        <span>Frontend foundation</span>
    </div>
    """,
    unsafe_allow_html=True,
)
