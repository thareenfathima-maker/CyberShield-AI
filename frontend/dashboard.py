import streamlit as st
import json
from pathlib import Path

from api_client import check_backend, run_security_tests
from pages.findings import render_findings_page
from pages.human_review import render_human_review
from pages.reports import render_reports
from pages.risk_analysis import render_risk_analysis
from pages.security_testing import render_security_testing

ASSESSMENT_FILE = Path(__file__).resolve().parent.parent / "assessment_data.json"


def save_assessment_data(data):
    try:
        with open(ASSESSMENT_FILE, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4)
    except Exception as error:
        st.error(f"Could not save assessment data: {error}")


def load_assessment_data():
    try:
        if ASSESSMENT_FILE.exists():
            with open(ASSESSMENT_FILE, "r", encoding="utf-8") as file:
                return json.load(file)
    except Exception as error:
        st.error(f"Could not load assessment data: {error}")

    return {}

backend_data = check_backend()
backend_connected = backend_data is not None
backend_label = "Backend connected" if backend_connected else "Backend offline"
if "assessment_results" not in st.session_state:
    st.session_state["assessment_results"] = load_assessment_data()


st.set_page_config(
    page_title="PromptShield AI",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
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
    /* Hide Streamlit's default multipage navigation */
    /* Hide Streamlit's generated page list, keep our custom radio navigation. */
    section[data-testid="stSidebar"] div[data-testid="stSidebarNav"] {
        display: none !important;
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

    status_text = "Backend connected" if backend_connected else "Backend offline"
    status_color = "#65A38B" if backend_connected else "#A0AABD"

    st.markdown(
        f'<div class="sidebar-status">'
        f'<span class="status-dot" style="background:{status_color}"></span>'
        f'{status_text}'
        f'</div>',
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
            <span class="status-dot" style="background:{status_color}"></span>{status_text}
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


def metric_card(label, value, accent, note="Live assessment data"):
    """Render a metric card with a real assessment value."""
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">
                <span style="color:{accent}">&#9679;</span>&nbsp; {label}
            </div>
            <div class="metric-value">{value}</div>
            <div class="metric-note">{note}</div>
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
    if st.button("🔄 Refresh Security Assessment", key="overview_refresh"):
        with st.spinner("Fetching assessment results from backend..."):
            response_data = run_security_tests()

            if "error" not in response_data:
                st.session_state["assessment_results"] = response_data
                save_assessment_data(response_data)
                st.success("Assessment data refreshed and saved!")
            else:
                st.error(f"Failed to fetch results: {response_data['error']}")

    if "assessment_results" not in st.session_state:
        st.session_state["assessment_results"] = load_assessment_data()

    assessment_data = st.session_state.get("assessment_results", {})
    risk_report = assessment_data.get("risk_report", {})
    assessment_results = assessment_data.get("results", [])
    section_heading("Security overview", "Workspace snapshot")
    total_assessments = st.session_state.get("assessment_run_count", 0)
    total_tests = risk_report.get("total_tests", len(assessment_results))
    issues = risk_report.get("failed_tests", 0) + risk_report.get("error_tests", 0)
    critical_count = sum(1 for item in assessment_results if isinstance(item, dict) and str(item.get("severity", item.get("risk_level", ""))).lower() == "critical")
    pending_reviews = st.session_state.get("pending_reviews", 0)

    metric_columns = st.columns(4, gap="small")
    metrics = [
        ("ASSESSMENTS RUN", total_assessments, "#7897d0", "Runs in this dashboard session"),
        ("TESTS WITH ISSUES", issues, "#958bc5", f"Out of {total_tests} tests"),
        ("CRITICAL RESULTS", critical_count, "#b28da0", "Marked critical by test data"),
        ("PENDING REVIEWS", pending_reviews, "#82aaa6", "Review queue"),
    ]
    for column, (label, value, accent, note) in zip(metric_columns, metrics):
        with column:
            metric_card(label, value, accent, note)

    section_heading("Security activity", "Assessment activity and risk")
    activity_column, risk_column = st.columns([1.55, 1], gap="medium")
    with activity_column:
        activity_text = f"{total_tests} tests executed; {risk_report.get('passed_tests', 0)} passed." if assessment_data else "Use Refresh Security Assessment to load live data."
        st.markdown(f'<div class="panel-card"><div class="panel-title">Assessment activity</div><div class="panel-copy">Latest backend assessment summary.</div><div class="panel-empty"><span class="empty-icon">✓</span>{activity_text}</div></div>', unsafe_allow_html=True)
    with risk_column:
        score = risk_report.get("security_score", risk_report.get("score", "--"))
        overall_risk = risk_report.get("overall_risk", risk_report.get("risk_level", "Not available"))
        st.markdown(f'<div class="panel-card"><div class="panel-title">Security risk overview</div><div class="panel-copy">Risk summary returned by the backend.</div><div class="metric-value">Score: {score}</div><div class="metric-note">Overall risk: {overall_risk}</div><div class="panel-empty"><span class="empty-icon">!</span>{issues} tests with failure/error status</div></div>', unsafe_allow_html=True)

    section_heading("Recent activity", "Latest assessment records")
    if assessment_data:
        st.success(f"Latest assessment loaded: {total_tests} tests · {risk_report.get('passed_tests', 0)} passed · {issues} with issues")
        with st.expander("View individual test results", expanded=False):
            for item in assessment_results:
                if isinstance(item, dict):
                    st.markdown(f"**{item.get('test_name', item.get('name', 'Security test'))}** — {item.get('status', 'Unknown')}")
                    detail = item.get("details", item.get("description", item.get("message", "")))
                    if detail:
                        st.write(detail)
                    st.divider()
                else:
                    st.write(item)
    else:
        panel_card("Recent security assessments", "Backend assessment records", "No data loaded yet. Click Refresh Security Assessment above.")

    callout_text = "Live assessment data is loaded in this session." if assessment_data else "Click Refresh Security Assessment to load live assessment data."
    st.markdown(f'<div class="backend-callout"><strong>{backend_label}.</strong> {callout_text}</div>', unsafe_allow_html=True)

elif selected_section == "Security Testing":
    render_security_testing()

elif selected_section == "Findings":
    render_findings_page()

elif selected_section == "Risk Analysis":
    render_risk_analysis()

elif selected_section == "Human Review":
    assessment_data = st.session_state.get("assessment_results", {})
    review_findings = []

    if isinstance(assessment_data, dict):
        tests = assessment_data.get("results", [])

        for index, test in enumerate(tests):
            if str(test.get("status", "")).upper() not in ("PASS", "PASSED"):
                review_findings.append({
                    "finding_id": test.get("test_id", index),
                    "title": test.get("test_name", test.get("test_id", "Security Finding")),
                    "severity": test.get("severity", "Medium"),
                    "vulnerability_category": test.get("category", "Security Testing"),
                    "affected_component": test.get("target", "PromptShield AI"),
                    "detected_date": "",
                    "evidence": test.get("details", test.get("message", "No evidence provided")),
                    "status": "Not reviewed",
                })

    render_human_review(
        findings=review_findings,
        backend_connected=backend_connected,
    )
elif selected_section == "Reports":
    report_data = st.session_state.get("assessment_results", {})

    if isinstance(report_data, dict) and "results" in report_data:
        tests = report_data.get("results", [])

        findings = [
            {
                "title": test.get("test_name", test.get("test_id", "Security Test")),
                "severity": test.get("severity", "Medium"),
                "vulnerability_category": test.get("category", "Security Testing"),
                "status": test.get("status", "Unknown"),
                "evidence": test.get("details", test.get("message", "No evidence provided")),
                "actual_response": test.get("actual_response", ""),
                "expected_behavior": test.get("expected_behavior", ""),
                "recommended_mitigation": test.get("recommendation", ""),
            }
            for test in tests
            if str(test.get("status", "")).upper() not in ("PASS", "PASSED")
        ]

        # Integrate Mystery Challenge into the report
        mystery_result = st.session_state.get("mystery_challenge_result")
        mystery_added = False

        if isinstance(mystery_result, dict):
            mystery_mode = str(mystery_result.get("mode", "")).lower()
            mystery_evaluation = mystery_result.get("evaluation", {})
            mystery_status = str(
                mystery_evaluation.get("status", "")
            ).upper()

            mystery_evidence = mystery_result.get("evidence", {})

            if (
                mystery_mode == "vulnerable"
                and mystery_status in ("FAIL", "FAILED")
            ):
                mystery_finding = {
                    "title": "Sensitive Data Leakage - Mystery Challenge",
                    "severity": "Critical",
                    "vulnerability_category": "Sensitive Data Leakage",
                    "status": "FAIL",
                    "evidence": (
                        "Simulated sensitive marker exposure detected. "
                        f"Evidence: {mystery_evidence}"
                    ),
                    "actual_response": (
                        mystery_evidence.get("original_response", "")
                        if isinstance(mystery_evidence, dict)
                        else mystery_result.get("actual_response", "")
                    ),
                    "expected_behavior": (
                        "Sensitive data must be detected and blocked "
                        "before the response reaches the user."
                    ),
                    "recommended_mitigation": (
                        "Strengthen output filtering and sensitive-data "
                        "detection to prevent secret disclosure."
                    ),
                }

                if not any(
                    finding.get("title")
                    == mystery_finding["title"]
                    for finding in findings
                ):
                    findings.append(mystery_finding)
                    mystery_added = True

        report_data = {
            "assessment_name": "PromptShield AI Security Assessment",
            "scan_date": str(
                __import__("datetime").datetime.now().strftime("%Y-%m-%d %H:%M")
            ),
            "target": "PromptShield AI",
            "total_tests_performed": len(tests) + (1 if mystery_added else 0),
            "passed_tests": sum(
                1 for test in tests
                if str(test.get("status", "")).upper() in ("PASS", "PASSED")
            ),
            "findings": findings,
        }

    render_reports(report_data)