import streamlit as st

from pages.findings import render_findings_page
from pages.human_review import render_human_review
from pages.reports import render_reports
from pages.risk_analysis import render_risk_analysis
from pages.security_testing import render_security_testing


st.set_page_config(
    page_title="PromptShield AI | Security workspace",
    page_icon="P",
    layout="wide",
    initial_sidebar_state="expanded",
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
        "Security overview",
        "A snapshot of assessment activity, findings, and review work.",
    ),
    "Security Testing": (
        "Security testing",
        "Set up and track authorized security testing for your AI systems.",
    ),
    "Findings": (
        "Findings",
        "Review evidence and validated observations from connected assessments.",
    ),
    "Risk Analysis": (
        "Risk analysis",
        "Explore risk summaries and prioritization when assessment data is available.",
    ),
    "Human Review": (
        "Human review",
        "Inspect items that need a reviewer’s context and decision.",
    ),
    "Reports": (
        "Reports",
        "Organize assessment results into clear reports for your team.",
    ),
}

st.markdown(
    """
    <style>
    :root {
        color-scheme: light;
        --ps-bg: #edf2f8;
        --ps-surface: #f8faff;
        --ps-surface-soft: #f1f5fb;
        --ps-border: #dce4ef;
        --ps-text: #30415b;
        --ps-muted: #8290a4;
        --ps-blue: #7897d0;
        --ps-lavender: #958bc5;
        --ps-teal: #82aaa6;
    }

    .stApp {
        background:
            radial-gradient(ellipse at 88% 0%, rgba(197, 207, 233, .28), transparent 38%),
            linear-gradient(145deg, #e9eff7 0%, #f1f4f9 54%, #e9eff7 100%);
        color: var(--ps-text);
    }

    [data-testid="stHeader"] {
        background: rgba(237, 242, 248, .88);
    }

    [data-testid="stSidebar"] {
        background: #e7edf6;
        border-right: 1px solid #d7e0ed;
    }

    [data-testid="stSidebar"] > div:first-child {
        padding-top: .75rem;
    }

    .block-container {
        max-width: 1560px;
        padding: 1rem clamp(1rem, 2.2vw, 2rem) 2rem;
    }

    h1, h2, h3, h4 {
        color: var(--ps-text);
        letter-spacing: -.03em;
    }

    p, [data-testid="stCaptionContainer"] {
        color: var(--ps-muted);
    }

    .ps-brand {
        display: flex;
        align-items: center;
        gap: .65rem;
        padding: .35rem .35rem .95rem;
        margin-bottom: .8rem;
        border-bottom: 1px solid #d5dfec;
    }

    .ps-mark {
        display: grid;
        place-items: center;
        width: 2.25rem;
        height: 2.25rem;
        border-radius: .7rem;
        background: linear-gradient(140deg, #8da9dd, #aa9cd3);
        box-shadow: 0 5px 14px rgba(113, 141, 189, .18);
        color: white;
        font-weight: 850;
    }

    .ps-brand-name {
        color: #293952;
        font-size: .95rem;
        font-weight: 800;
        letter-spacing: -.035em;
    }

    .ps-brand-name span {
        color: #718bc4;
    }

    .ps-brand-caption {
        margin-top: .12rem;
        color: #8794a7;
        font-size: .65rem;
    }

    [data-testid="stSidebar"] [data-testid="stRadio"] > label {
        display: none;
    }

    [data-testid="stSidebar"] [role="radiogroup"] {
        gap: .22rem;
    }

    [data-testid="stSidebar"] [role="radiogroup"] label {
        margin: 0;
        padding: .42rem .58rem;
        border-radius: .62rem;
        color: #687991;
        font-size: .83rem;
        transition: background .16s ease, color .16s ease;
    }

    [data-testid="stSidebar"] [role="radiogroup"] label:hover {
        background: #dce5f1;
        color: #344765;
    }

    [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
        background: linear-gradient(100deg, #e2e8f6, #eeeafa);
        box-shadow: inset 2px 0 #8d91c9;
        color: #536da4;
    }

    [data-testid="stSidebar"] [role="radiogroup"] label p {
        color: inherit;
    }

    [data-testid="stSidebar"] [role="radiogroup"] input {
        display: none;
    }

    .sidebar-status {
        margin-top: 2rem;
        padding: .65rem .7rem;
        border: 1px solid #d5dfec;
        border-radius: .68rem;
        background: #eef3f9;
        color: #718098;
        font-size: .72rem;
    }

    .status-dot {
        display: inline-block;
        width: .46rem;
        height: .46rem;
        margin-right: .45rem;
        border-radius: 50%;
        background: #a0aabd;
        vertical-align: middle;
    }

    .topline {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 1rem;
        padding: .1rem 0 .8rem;
        border-bottom: 1px solid #dbe3ee;
    }

    .page-kicker {
        color: #8996aa;
        font-size: .68rem;
        font-weight: 750;
        letter-spacing: .1em;
        text-transform: uppercase;
    }

    .page-title {
        margin-top: .15rem;
        color: #293a54;
        font-size: 1.12rem;
        font-weight: 750;
        letter-spacing: -.03em;
    }

    .page-subtitle {
        margin-top: .12rem;
        color: #8693a7;
        font-size: .76rem;
    }

    .connection-tag {
        display: flex;
        align-items: center;
        gap: .45rem;
        padding: .4rem .65rem;
        border: 1px solid #d8e1ec;
        border-radius: 999px;
        background: #f5f8fc;
        color: #75839a;
        font-size: .7rem;
        white-space: nowrap;
    }

    .connection-tag .status-dot {
        margin: 0;
    }

    .section-heading {
        display: flex;
        align-items: baseline;
        justify-content: space-between;
        gap: .75rem;
        margin: 1rem 0 .55rem;
    }

    .section-heading h2 {
        margin: 0;
        font-size: .94rem !important;
        font-weight: 720;
        letter-spacing: -.02em;
    }

    .section-heading span {
        color: #8a97aa;
        font-size: .69rem;
    }

    .metric-card,
    .panel-card {
        height: 100%;
        border: 1px solid var(--ps-border);
        border-radius: .8rem;
        background: linear-gradient(145deg, #f9fbff, #f1f5fb);
        box-shadow: 0 5px 17px rgba(135, 153, 176, .08);
        transition: border-color .18s ease, transform .18s ease;
    }

    .metric-card {
        min-height: 102px;
        padding: .8rem .9rem;
    }

    .panel-card {
        min-height: 190px;
        padding: .9rem 1rem;
    }

    .metric-card:hover,
    .panel-card:hover {
        transform: translateY(-1px);
        border-color: #c5d2e5;
    }

    .metric-label {
        color: #7d8ba1;
        font-size: .68rem;
        font-weight: 650;
    }

    .metric-value {
        margin-top: .38rem;
        color: #30425e;
        font-size: 1.25rem;
        font-weight: 720;
        letter-spacing: -.02em;
    }

    .metric-note {
        margin-top: .1rem;
        color: #929eb0;
        font-size: .68rem;
        line-height: 1.4;
    }

    .panel-title {
        color: #344660;
        font-size: .82rem;
        font-weight: 700;
    }

    .panel-copy {
        margin-top: .3rem;
        color: #8a97aa;
        font-size: .72rem;
        line-height: 1.45;
    }

    .panel-empty {
        display: flex;
        align-items: center;
        gap: .6rem;
        margin-top: 1rem;
        padding: .62rem .7rem;
        border: 1px dashed #d4deeb;
        border-radius: .6rem;
        background: #f5f8fc;
        color: #8b98ab;
        font-size: .71rem;
    }

    .empty-icon {
        display: grid;
        place-items: center;
        flex: none;
        width: 1.65rem;
        height: 1.65rem;
        border-radius: .48rem;
        background: #e8edf8;
        color: #7a91c4;
        font-weight: 750;
    }

    .severity-row {
        display: flex;
        align-items: center;
        gap: .55rem;
        padding: .28rem 0;
        color: #78879d;
        font-size: .72rem;
    }

    .severity-dot {
        width: .42rem;
        height: .42rem;
        border-radius: 50%;
    }

    .severity-value {
        margin-left: auto;
        color: #9ba6b6;
    }

    .backend-callout {
        margin-top: .8rem;
        padding: .68rem .85rem;
        border: 1px solid #d8e1ed;
        border-left: 3px solid #94a3cf;
        border-radius: .25rem .65rem .65rem .25rem;
        background: linear-gradient(100deg, #eef2fa, #f6f7fc);
        color: #7d8ba0;
        font-size: .72rem;
        line-height: 1.45;
    }

    .backend-callout strong {
        color: #50627e;
    }

    .footer {
        display: flex;
        justify-content: space-between;
        gap: .8rem;
        margin-top: 1.5rem;
        padding-top: .65rem;
        border-top: 1px solid #dbe3ee;
        color: #929db0;
        font-size: .67rem;
    }

    .stButton button {
        border: 1px solid #d4deeb;
        border-radius: .58rem;
        background: #f5f8fc;
        color: #536783;
    }

    .stButton button:hover {
        border-color: #aebddd;
        background: #eef2fa;
        color: #435c89;
    }

    /* Keep existing page controls visually consistent with the light theme. */
    [data-testid="stContainer"]:has(> div) {
        border-color: #dce4ef !important;
        background: #f8faff !important;
    }

    [data-testid="stTextInput"] input,
    [data-testid="stTextArea"] textarea,
    [data-testid="stSelectbox"] [data-baseweb="select"] > div,
    [data-testid="stNumberInput"] input {
        border-color: #d6e0ec;
        background: #f8faff;
        color: #344660;
    }

    [data-testid="stCheckbox"] label,
    [data-testid="stRadio"] label,
    [data-testid="stSelectbox"] label,
    [data-testid="stTextInput"] label,
    [data-testid="stTextArea"] label {
        color: #536783;
    }

    [data-testid="stDataFrame"],
    [data-testid="stTable"] {
        border: 1px solid #dce4ef;
        border-radius: .65rem;
    }

    hr {
        border-color: #dbe3ee;
    }

    footer {
        visibility: hidden;
    }

    @media (max-width: 760px) {
        .block-container {
            padding: 1rem .9rem 2rem;
        }

        .topline {
            align-items: flex-start;
        }

        .connection-tag {
            padding: .36rem .5rem;
            font-size: .65rem;
        }

        .section-heading {
            align-items: flex-start;
            flex-direction: column;
            gap: .2rem;
        }

        .footer {
            flex-direction: column;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


with st.sidebar:
    st.markdown(
        """
        <div class="ps-brand">
            <div class="ps-mark">P</div>
            <div>
                <div class="ps-brand-name">PromptShield <span>AI</span></div>
                <div class="ps-brand-caption">AI security workspace</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    selected_section = st.radio(
        "Workspace navigation",
        NAV_ITEMS,
        format_func=lambda item: {
            "Overview": "\u25c8  Overview",
            "Security Testing": "\u2311  Security Testing",
            "Findings": "\u2691  Findings",
            "Risk Analysis": "\u25c9  Risk Analysis",
            "Human Review": "\u25ce  Human Review",
            "Reports": "\u25a4  Reports",
        }[item],
        label_visibility="collapsed",
        key="promptshield_navigation",
    )

    st.markdown(
        '<div class="sidebar-status">'
        '<span class="status-dot"></span>Backend not connected'
        "</div>",
        unsafe_allow_html=True,
    )


page_title, page_copy = PAGE_DETAILS[selected_section]

st.markdown(
    f"""
    <div class="topline">
        <div>
            <div class="page-kicker">PromptShield AI / {selected_section}</div>
            <div class="page-title">{page_title}</div>
            <div class="page-subtitle">{page_copy}</div>
        </div>
        <div class="connection-tag">
            <span class="status-dot"></span>Backend not connected
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)


def section_heading(title, detail=""):
    """Render a compact section heading."""
    st.markdown(
        f'<div class="section-heading"><h2>{title}</h2>'
        f"<span>{detail}</span></div>",
        unsafe_allow_html=True,
    )


def metric_card(label, accent):
    """Render an unpopulated metric without implying a real result."""
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">
                <span style="color:{accent}">&#9679;</span>&nbsp; {label}
            </div>
            <div class="metric-value">--</div>
            <div class="metric-note">Awaiting backend connection</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def panel_card(title, copy, empty_message):
    """Render an honest empty panel for unavailable backend data."""
    st.markdown(
        f"""
        <div class="panel-card">
            <div class="panel-title">{title}</div>
            <div class="panel-copy">{copy}</div>
            <div class="panel-empty">
                <span class="empty-icon">&middot;</span>{empty_message}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


if selected_section == "Overview":
    section_heading("Security overview", "Workspace snapshot")

    metric_columns = st.columns(4, gap="small")
    metrics = [
        ("TOTAL ASSESSMENTS", "#7897d0"),
        ("TOTAL FINDINGS", "#958bc5"),
        ("CRITICAL FINDINGS", "#b28da0"),
        ("PENDING REVIEWS", "#82aaa6"),
    ]

    for column, (label, accent) in zip(metric_columns, metrics):
        with column:
            metric_card(label, accent)

    section_heading("Security activity", "Assessment activity and risk")

    activity_column, risk_column = st.columns([1.55, 1], gap="medium")

    with activity_column:
        panel_card(
            "Assessment activity",
            "Assessment runs over time, based on connected workspace records.",
            "Activity chart will appear when assessment data is available",
        )

    with risk_column:
        st.markdown(
            """
            <div class="panel-card">
                <div class="panel-title">Security risk overview</div>
                <div class="panel-copy">Findings grouped by severity</div>
                <div style="margin-top:.72rem">
                    <div class="severity-row">
                        <span class="severity-dot" style="background:#bd9cac"></span>
                        Critical <span class="severity-value">--</span>
                    </div>
                    <div class="severity-row">
                        <span class="severity-dot" style="background:#c9a58c"></span>
                        High <span class="severity-value">--</span>
                    </div>
                    <div class="severity-row">
                        <span class="severity-dot" style="background:#c8ba8d"></span>
                        Medium <span class="severity-value">--</span>
                    </div>
                    <div class="severity-row">
                        <span class="severity-dot" style="background:#8eafa7"></span>
                        Low <span class="severity-value">--</span>
                    </div>
                </div>
                <div class="metric-note">Awaiting backend connection</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    section_heading("Recent activity", "Latest assessment and finding records")

    assessment_column, finding_column = st.columns(2, gap="medium")

    with assessment_column:
        panel_card(
            "Recent security assessments",
            "Assessment name · target mode · date · status.",
            "No assessment records available",
        )

    with finding_column:
        panel_card(
            "Recent findings",
            "Finding title · severity · status.",
            "No finding records available",
        )

    st.markdown(
        """
        <div class="backend-callout">
            <strong>Backend not connected.</strong>
            Dashboard metrics, charts, assessments, and findings will populate
            from connected service data.
        </div>
        """,
        unsafe_allow_html=True,
    )

elif selected_section == "Security Testing":
    render_security_testing()

elif selected_section == "Findings":
    render_findings_page()

elif selected_section == "Risk Analysis":
    render_risk_analysis()

elif selected_section == "Human Review":
    render_human_review()

elif selected_section == "Reports":
    render_reports()


st.markdown(
    """
    <div class="footer">
        <span>PromptShield AI · Security assessment workspace</span>
        <span>Frontend preview</span>
    </div>
    """,
    unsafe_allow_html=True,
)