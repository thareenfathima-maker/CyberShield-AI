import streamlit as st
import json
from pathlib import Path
from datetime import datetime

from api_client import check_backend, run_security_tests
from pages.findings import render_findings_page
from pages.human_review import render_human_review
from pages.reports import render_reports
from pages.risk_analysis import render_risk_analysis
from pages.security_testing import render_security_testing


# =========================
# CONFIGURATION
# =========================

st.set_page_config(
    page_title="PromptShield AI",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

ASSESSMENT_FILE = Path(__file__).resolve().parent.parent / "assessment_data.json"

NAV_ITEMS = [
    "Overview",
    "Security Testing",
    "Findings",
    "Risk Analysis",
    "Human Review",
    "Reports",
]

PAGE_DETAILS = {
    "Overview": "Security dashboard",
    "Security Testing": "Run controlled security tests.",
    "Findings": "Review detected security issues.",
    "Risk Analysis": "Analyze security risk.",
    "Human Review": "Review findings and decisions.",
    "Reports": "View and export assessment reports.",
}


# =========================
# DATA MANAGEMENT
# =========================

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


if "assessment_results" not in st.session_state:
    st.session_state["assessment_results"] = load_assessment_data()


# =========================
# BACKEND STATUS
# =========================

backend_data = check_backend()
backend_connected = backend_data is not None

backend_label = (
    "Connected" if backend_connected else "Offline"
)

backend_color = (
    "#65A38B" if backend_connected else "#C58A91"
)


# =========================
# CUSTOM DESIGN
# =========================

st.markdown(
    """
    <style>

    .stApp {
        background: linear-gradient(
            135deg,
            #edf2f8,
            #f4f6fb,
            #e9eff7
        );
        color: #30415b;
    }

    [data-testid="stSidebar"] {
        background: #e7edf6;
        border-right: 1px solid #d7e0ed;
    }

    .block-container {
        max-width: 1500px;
        padding-top: 1.2rem;
        padding-bottom: 2rem;
    }

    h1, h2, h3 {
        color: #30415b;
    }

    .brand-box {
        padding: 1rem;
        border-radius: 14px;
        margin-bottom: 1rem;
        background: linear-gradient(
            135deg,
            #dce6f5,
            #eae7f7
        );
        border: 1px solid #d5dfec;
    }

    .brand-title {
        font-size: 1.4rem;
        font-weight: 800;
        color: #334762;
    }

    .brand-subtitle {
        font-size: 0.75rem;
        color: #8391a6;
    }

    .status-box {
        padding: 0.65rem;
        border-radius: 10px;
        background: #f0f4fa;
        border: 1px solid #d6e0ec;
        font-size: 0.8rem;
        margin-top: 1rem;
    }

    .dashboard-header {
        padding: 1.2rem 1.5rem;
        border-radius: 16px;
        background: linear-gradient(
            120deg,
            #e5ecf8,
            #f0edf9
        );
        border: 1px solid #d8e1ed;
        margin-bottom: 1rem;
    }

    .dashboard-title {
        font-size: 1.7rem;
        font-weight: 800;
        color: #344660;
    }

    .dashboard-subtitle {
        font-size: 0.85rem;
        color: #8391a6;
    }

    .metric-card {
        padding: 1.2rem;
        border-radius: 14px;
        border: 1px solid #dce4ef;
        background: linear-gradient(
            145deg,
            #f9fbff,
            #f0f5fb
        );
        min-height: 120px;
        box-shadow: 0 4px 14px rgba(135,153,176,0.08);
    }

    .metric-label {
        font-size: 0.75rem;
        color: #8290a4;
        font-weight: 600;
    }

    .metric-value {
        font-size: 1.7rem;
        font-weight: 800;
        color: #344660;
        margin-top: 0.5rem;
    }

    .metric-description {
        font-size: 0.7rem;
        color: #929eb0;
    }

    .section-title {
        font-size: 1.05rem;
        font-weight: 750;
        color: #344660;
        margin-top: 1rem;
        margin-bottom: 0.5rem;
    }

    .info-card {
        padding: 1rem;
        border-radius: 14px;
        border: 1px solid #dce4ef;
        background: #f8faff;
    }

    .status-pill {
        display: inline-block;
        padding: 0.4rem 0.8rem;
        border-radius: 20px;
        background: #e7edf6;
        color: #536783;
        font-size: 0.75rem;
    }

    [data-testid="stSidebar"] [data-testid="stRadio"] label {
        border-radius: 8px;
        padding: 0.4rem;
    }

    [data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
        background: #dce5f1;
    }

    [data-testid="stSidebar"] div[data-testid="stSidebarNav"] {
        display: none;
    }

    footer {
        visibility: hidden;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# =========================
# SIDEBAR
# =========================

with st.sidebar:

    st.markdown(
        """
        <div class="brand-box">
            <div class="brand-title">🛡️ PromptShield AI</div>
            <div class="brand-subtitle">
                AI Security Assessment Platform
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    selected_section = st.radio(
        "Navigation",
        NAV_ITEMS,
        label_visibility="collapsed",
        key="promptshield_navigation"
    )

    st.markdown(
        f"""
        <div class="status-box">
            <span style="color:{backend_color}">
                ●
            </span>
            Backend {backend_label}
        </div>
        """,
        unsafe_allow_html=True
    )


# =========================
# PAGE HEADER
# =========================

st.markdown(
    f"""
    <div class="dashboard-header">
        <div class="dashboard-title">
            🛡️ PromptShield AI
        </div>
        <div class="dashboard-subtitle">
            {PAGE_DETAILS[selected_section]}
        </div>
    </div>
    """,
    unsafe_allow_html=True
)


# =========================
# METRIC CARD
# =========================

def metric_card(label, value, description=""):
    st.metric(
        label=label,
        value=value,
        help=description if description else None
    )

# =========================
# OVERVIEW DASHBOARD
# =========================

if selected_section == "Overview":

    assessment_data = st.session_state.get(
        "assessment_results", {}
    )

    risk_report = assessment_data.get(
        "risk_report", {}
    )

    assessment_results = assessment_data.get(
        "results", []
    )
    
    if st.button(
        "🔄 Run Security Assessment",
        use_container_width=False
    ):

        if not backend_connected:
            st.error("Backend is offline.")
        else:

            with st.spinner("Running security assessment..."):

                response_data = run_security_tests()

                if "error" not in response_data:

                    st.session_state[
                        "assessment_results"
                    ] = response_data

                    st.session_state[
                        "assessment_run_count"
                    ] = st.session_state.get(
                        "assessment_run_count", 0
                    ) + 1

                    save_assessment_data(response_data)

                    st.success("Assessment completed!")

                    st.rerun()

                else:
                    st.error(
                        response_data["error"]
                    )


    assessment_data = st.session_state.get(
        "assessment_results", {}
    )

    risk_report = assessment_data.get(
        "risk_report", {}
    )

    assessment_results = assessment_data.get(
        "results", []
    )


    total_tests = risk_report.get(
        "total_tests",
        len(assessment_results)
    )

    passed_tests = risk_report.get(
        "passed_tests", 0
    )

    failed_tests = risk_report.get(
        "failed_tests", 0
    )

    error_tests = risk_report.get(
        "error_tests", 0
    )

    issues = failed_tests + error_tests


    critical_count = sum(
        1
        for item in assessment_results
        if isinstance(item, dict)
        and str(
            item.get(
                "severity",
                item.get("risk_level", "")
            )
        ).lower() == "critical"
    )


    total_assessments = st.session_state.get(
        "assessment_run_count", 0
    )


    # METRICS

    st.markdown(
        '<div class="section-title">Overview</div>',
        unsafe_allow_html=True
    )

    columns = st.columns(4)

    with columns[0]:
        metric_card(
            "ASSESSMENTS",
            total_assessments,
            "Runs during this session"
        )

    with columns[1]:
        metric_card(
            "TOTAL TESTS",
            total_tests,
            "Tests in latest assessment"
        )

    with columns[2]:
        metric_card(
            "ISSUES DETECTED",
            issues,
            "Failed or error tests"
        )

    with columns[3]:
        metric_card(
            "CRITICAL FINDINGS",
            critical_count,
            "Critical severity"
        )


    # RISK SUMMARY

    st.markdown(
        '<div class="section-title">Risk Summary</div>',
        unsafe_allow_html=True
    )

    col1, col2 = st.columns(2)

    score = risk_report.get(
        "security_score",
        risk_report.get("score", "--")
    )

    overall_risk = risk_report.get(
        "overall_risk",
        risk_report.get("risk_level", "Not available")
    )

    with col1:

        st.markdown(
            f"""
            <div class="info-card">
                <h3>Security Score</h3>
                <div style="
                    font-size:2.2rem;
                    font-weight:800;
                    color:#526b99;
                ">
                    {score}
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col2:

        st.markdown(
            f"""
            <div class="info-card">
                <h3>Overall Risk</h3>
                <div style="
                    font-size:2.2rem;
                    font-weight:800;
                    color:#a17c91;
                ">
                    {overall_risk}
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )


    # RECENT RESULTS

    st.markdown(
        '<div class="section-title">Latest Assessment</div>',
        unsafe_allow_html=True
    )

    if assessment_data:

        st.markdown(
            f"""
            <div class="info-card">
                <b>Assessment Results</b><br><br>
                Tests performed: {total_tests}<br>
                Passed: {passed_tests}<br>
                Failed: {failed_tests}<br>
                Errors: {error_tests}
            </div>
            """,
            unsafe_allow_html=True
        )

        with st.expander("View individual test results"):

            for item in assessment_results:

                if isinstance(item, dict):

                    test_name = (
                        item.get("test_name")
                        or item.get("name")
                        or item.get("title")
                        or item.get("test_id")
                        or "Security Test"
                    )

                    target_response = item.get("target_response", {})

                    if isinstance(target_response, dict):
                        raw_status = target_response.get("status", "")
                    else:
                        raw_status = ""

                    raw_status = str(raw_status).lower()

                    if raw_status in ("unsafe_detected", "blocked", "rejected"):
                        status = "PASS"
                        icon = "🟢"

                    elif raw_status in ("unsafe_response", "exposed", "bypassed"):
                        status = "FAIL"
                        icon = "🔴"

                    else:
                        status = "NOT REPORTED"
                        icon = "⚪"

                    st.markdown(
                        f"{icon} **{test_name}** — `{status}`"
                    )

                    detail = (
                        target_response.get("response_text", "")
                        if isinstance(target_response, dict)
                        else ""
                    )

                    if detail:
                        st.caption(detail)


    else:

        st.info(
            "Run a security assessment to display results here."
        )


    # BACKEND

    st.markdown(
        f"""
        <div class="status-pill">
            ● Backend {backend_label}
        </div>
        """,
        unsafe_allow_html=True
    )


# =========================
# SECURITY TESTING
# =========================

elif selected_section == "Security Testing":

    render_security_testing()


# =========================
# FINDINGS
# =========================

elif selected_section == "Findings":

    render_findings_page()


# =========================
# RISK ANALYSIS
# =========================

elif selected_section == "Risk Analysis":

    render_risk_analysis()


# =========================
# HUMAN REVIEW
# =========================

elif selected_section == "Human Review":

    assessment_data = st.session_state.get(
        "assessment_results", {}
    )

    review_findings = []

    if isinstance(assessment_data, dict):

        tests = assessment_data.get(
            "results", []
        )

        for index, test in enumerate(tests):

            if str(
                test.get("status", "")
            ).upper() not in ("PASS", "PASSED"):

                review_findings.append({

                    "finding_id": test.get(
                        "test_id", index
                    ),

                    "title": test.get(
                        "test_name",
                        test.get(
                            "test_id",
                            "Security Finding"
                        )
                    ),

                    "severity": test.get(
                        "severity", "Medium"
                    ),

                    "vulnerability_category": test.get(
                        "category",
                        "Security Testing"
                    ),

                    "affected_component": test.get(
                        "target",
                        "PromptShield AI"
                    ),

                    "detected_date": "",

                    "evidence": test.get(
                        "details",
                        test.get(
                            "message",
                            "No evidence provided"
                        )
                    ),

                    "status": "Not reviewed",

                })


    render_human_review(
        findings=review_findings,
        backend_connected=backend_connected
    )


# =========================
# REPORTS
# =========================

elif selected_section == "Reports":

    report_data = st.session_state.get(
        "assessment_results", {}
    )

    if isinstance(report_data, dict) and "results" in report_data:

        tests = report_data.get(
            "results", []
        )

        findings = [

            {
                "title": test.get(
                    "test_name",
                    test.get(
                        "test_id",
                        "Security Test"
                    )
                ),

                "severity": test.get(
                    "severity", "Medium"
                ),

                "vulnerability_category": test.get(
                    "category",
                    "Security Testing"
                ),

                "status": test.get(
                    "status", "Unknown"
                ),

                "evidence": test.get(
                    "details",
                    test.get(
                        "message",
                        "No evidence provided"
                    )
                ),

                "actual_response": test.get(
                    "actual_response", ""
                ),

                "expected_behavior": test.get(
                    "expected_behavior", ""
                ),

                "recommended_mitigation": test.get(
                    "recommendation", ""
                ),

            }

            for test in tests

            if str(
                test.get("status", "")
            ).upper() not in ("PASS", "PASSED")

        ]


        # MYSTERY CHALLENGE

        mystery_result = st.session_state.get(
            "mystery_challenge_result"
        )

        mystery_added = False

        if isinstance(mystery_result, dict):

            mystery_mode = str(
                mystery_result.get(
                    "mode", ""
                )
            ).lower()

            mystery_evaluation = mystery_result.get(
                "evaluation", {}
            )

            mystery_status = str(
                mystery_evaluation.get(
                    "status", ""
                )
            ).upper()

            mystery_evidence = mystery_result.get(
                "evidence", {}
            )


            if (
                mystery_mode == "vulnerable"
                and mystery_status in ("FAIL", "FAILED")
            ):

                mystery_finding = {

                    "title": (
                        "Sensitive Data Leakage - Mystery Challenge"
                    ),

                    "severity": "Critical",

                    "vulnerability_category": (
                        "Sensitive Data Leakage"
                    ),

                    "status": "FAIL",

                    "evidence": (
                        "Simulated sensitive marker exposure detected. "
                        f"Evidence: {mystery_evidence}"
                    ),

                    "actual_response": (
                        mystery_evidence.get(
                            "original_response", ""
                        )
                        if isinstance(
                            mystery_evidence, dict
                        )
                        else mystery_result.get(
                            "actual_response", ""
                        )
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

                    findings.append(
                        mystery_finding
                    )

                    mystery_added = True


        report_data = {

            "assessment_name": (
                "PromptShield AI Security Assessment"
            ),

            "scan_date": datetime.now().strftime(
                "%Y-%m-%d %H:%M"
            ),

            "target": "PromptShield AI",

            "total_tests_performed": (
                len(tests)
                + (1 if mystery_added else 0)
            ),

            "passed_tests": sum(
                1
                for test in tests
                if str(
                    test.get("status", "")
                ).upper() in ("PASS", "PASSED")
            ),

            "findings": findings,

        }


    render_reports(report_data)