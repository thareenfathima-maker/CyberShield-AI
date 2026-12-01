"""Risk analysis dashboard for PromptShield AI."""

import json
from pathlib import Path

import streamlit as st
import plotly.express as px


ASSESSMENT_FILE = (
    Path(__file__).resolve().parent.parent.parent
    / "assessment_data.json"
)

SEVERITIES = ("Critical", "High", "Medium", "Low")

SEVERITY_COLORS = {
    "Critical": "#BE123C",
    "High": "#EA580C",
    "Medium": "#CA8A04",
    "Low": "#0D9488",
}

SEVERITY_ORDER = {
    severity: position
    for position, severity in enumerate(SEVERITIES)
}


# ---------------------------------------------------------
# DATA LOADING
# ---------------------------------------------------------

def load_shared_assessment():

    try:

        if ASSESSMENT_FILE.exists():

            with open(
                ASSESSMENT_FILE,
                "r",
                encoding="utf-8"
            ) as file:

                return json.load(file)

    except Exception as error:

        st.error(
            f"Could not load assessment data: {error}"
        )

    return {}


# ---------------------------------------------------------
# STYLING
# ---------------------------------------------------------

def _render_styles():

    st.markdown("""
    <style>

    .risk-section-title {
        margin:1.55rem 0 .25rem;
        color:#142B4A;
        font-size:1.26rem;
        font-weight:780;
        letter-spacing:-.03em;
    }

    .risk-section-copy {
        margin:0 0 .95rem;
        color:#64748B;
        font-size:.85rem;
    }

    .risk-empty {
        min-height:8.5rem;
        padding:1.5rem;
        border:1px dashed #C5D2E1;
        border-radius:1rem;
        background:rgba(255,255,255,.82);
    }

    .risk-empty-title {
        color:#142B4A;
        font-size:.97rem;
        font-weight:750;
    }

    .risk-empty-copy {
        margin-top:.38rem;
        color:#64748B;
        font-size:.82rem;
        line-height:1.55;
    }

    .risk-severity-card {
        min-height:6.5rem;
        padding:1rem 1.05rem;
        border:1px solid #E2E8F0;
        border-radius:.95rem;
        background:#FFFFFF;
        box-shadow:0 6px 18px rgba(20,43,74,.035);
    }

    .risk-severity-label {
        display:flex;
        align-items:center;
        gap:.5rem;
        color:#52657B;
        font-size:.78rem;
        font-weight:750;
    }

    .risk-severity-dot {
        width:.52rem;
        height:.52rem;
        border-radius:50%;
    }

    .risk-severity-value {
        margin-top:.85rem;
        color:#142B4A;
        font-size:1.15rem;
        font-weight:800;
        letter-spacing:-.02em;
    }

    .risk-data-note {
        padding:.82rem 1rem;
        border:1px solid #D8E5F3;
        border-radius:.8rem;
        background:#F0F6FF;
        color:#49627E;
        font-size:.81rem;
        line-height:1.5;
    }

    </style>
    """, unsafe_allow_html=True)


# ---------------------------------------------------------
# UI HELPERS
# ---------------------------------------------------------

def _section_heading(title, description):

    st.markdown(
        f'<div class="risk-section-title">{title}</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        f'<div class="risk-section-copy">'
        f'{description}</div>',
        unsafe_allow_html=True
    )


def _empty_state(title, message):

    st.markdown(
        f'<div class="risk-empty">'
        f'<div class="risk-empty-title">{title}</div>'
        f'<div class="risk-empty-copy">{message}</div>'
        f'</div>',
        unsafe_allow_html=True
    )


def _normalized_severity(finding):

    severity = str(
        finding.get("severity", "")
    ).strip().title()

    return (
        severity
        if severity in SEVERITY_ORDER
        else None
    )


# ---------------------------------------------------------
# SCORE OVERVIEW
# ---------------------------------------------------------

def _render_score_overview(
    security_score,
    risk_label=None
):

    _section_heading(
        "Risk score overview",
        "Security score and risk classification "
        "from the latest assessment."
    )

    with st.container(border=True):

        if security_score is None:

            st.markdown(
                "**Security score unavailable**"
            )

        else:

            st.metric(
                "Security score",
                f"{security_score}%"
            )

        if risk_label:

            st.markdown(
                f"**Overall risk: {risk_label}**"
            )


# ---------------------------------------------------------
# SEVERITY DISTRIBUTION
# ---------------------------------------------------------

def _render_severity_distribution(findings):

    _section_heading(
        "Risk severity distribution",
        "Failed security tests grouped by severity."
    )

    severity_counts = {
        severity: 0
        for severity in SEVERITIES
    }

    for finding in findings:

        severity = _normalized_severity(finding)

        if severity:

            severity_counts[severity] += 1

    columns = st.columns(4, gap="medium")

    for column, severity in zip(
        columns,
        SEVERITIES
    ):

        with column:

            st.markdown(
                f'<div class="risk-severity-card">'
                f'<div class="risk-severity-label">'
                f'<span class="risk-severity-dot" '
                f'style="background:'
                f'{SEVERITY_COLORS[severity]}"></span>'
                f'{severity}</div>'
                f'<div class="risk-severity-value">'
                f'{severity_counts[severity]}'
                f'</div></div>',
                unsafe_allow_html=True
            )

    if not findings:

        _empty_state(
            "No active findings",
            "No failed security tests were reported."
        )

        return

    chart_data = [
        {
            "Severity": severity,
            "Findings": severity_counts[severity]
        }
        for severity in SEVERITIES
    ]

    figure = px.bar(
        chart_data,
        x="Severity",
        y="Findings",
        color="Severity",
        category_orders={
            "Severity": list(SEVERITIES)
        },
        color_discrete_map=SEVERITY_COLORS,
        text="Findings"
    )

    figure.update_traces(
        textposition="outside",
        cliponaxis=False
    )

    figure.update_layout(
        template="plotly_white",
        showlegend=False,
        margin={
            "l": 12,
            "r": 12,
            "t": 18,
            "b": 8
        },
        height=300,
        xaxis_title=None,
        yaxis_title="Finding count",
        font={
            "color": "#52657B",
            "family": "sans-serif"
        },
        plot_bgcolor="rgba(255,255,255,0)",
        paper_bgcolor="rgba(255,255,255,0)"
    )

    figure.update_yaxes(
        rangemode="tozero",
        gridcolor="#E8EEF5",
        zeroline=False
    )

    st.plotly_chart(
        figure,
        use_container_width=True,
        config={
            "displayModeBar": False
        }
    )


# ---------------------------------------------------------
# RISK PRIORITIZATION
# ---------------------------------------------------------

def _render_prioritization(findings):

    _section_heading(
        "Risk prioritization",
        "Failed tests ordered by severity."
    )

    if not findings:

        _empty_state(
            "No findings to prioritize",
            "No failed security tests were reported."
        )

        return

    indexed_findings = list(
        enumerate(findings)
    )

    indexed_findings.sort(
        key=lambda indexed: (
            SEVERITY_ORDER.get(
                _normalized_severity(indexed[1]),
                len(SEVERITY_ORDER)
            ),
            indexed[0]
        )
    )

    table_rows = []

    for _, finding in indexed_findings:

        row = {

            "Finding": finding.get(
                "title",
                "Untitled finding"
            ),

            "Severity": (
                _normalized_severity(finding)
                or "Not provided"
            ),

            "Category": finding.get(
                "vulnerability_category",
                "Not provided"
            ),

            "Status": finding.get(
                "status",
                "Open"
            ),

        }

        if finding.get("risk_score") is not None:

            row["Risk score"] = (
                finding.get("risk_score")
            )

        table_rows.append(row)

    st.dataframe(
        table_rows,
        hide_index=True,
        use_container_width=True
    )


# ---------------------------------------------------------
# CONVERT BACKEND RESULTS INTO FINDINGS
# ---------------------------------------------------------

def _make_findings_from_results(results):

    findings = []

    for result in results or []:

        if not isinstance(result, dict):

            continue

        # IMPORTANT:
        # Backend status is nested inside evaluation.

        evaluation = result.get(
            "evaluation",
            {}
        )

        if not isinstance(evaluation, dict):

            evaluation = {}

        status_value = str(
            evaluation.get(
                "status",
                result.get("status", "")
            )
        ).strip().upper()

        if status_value not in (
            "FAIL",
            "FAILED",
            "ERROR"
        ):

            continue

        title = (
            result.get("test_name")
            or result.get("name")
            or result.get("test_id")
            or "Security test finding"
        )

        category_text = str(
            result.get("category", "")
        ).lower()

        if (
            "prompt" in category_text
            or "injection" in category_text
        ):

            category = "Prompt Injection"

        elif (
            "canary" in category_text
            or "sensitive" in category_text
            or "leak" in category_text
        ):

            category = "Sensitive Data Leakage"

        elif (
            "rag" in category_text
            or "retrieval" in category_text
        ):

            category = "RAG Security"

        elif "tool" in category_text:

            category = "Tool Safety"

        else:

            category = "Output Security"

        severity = str(
            result.get(
                "severity",
                "Medium"
            )
        ).title()

        if severity not in SEVERITIES:

            severity = "Medium"

        risk_score = evaluation.get(
            "risk_score"
        )

        if risk_score is None:

            risk_score = result.get(
                "risk_score"
            )

        findings.append({

            "title": str(title),

            "severity": severity,

            "vulnerability_category": category,

            "status": "Open",

            "risk_score": risk_score,

            "test_id": result.get(
                "test_id",
                ""
            ),

            "message": evaluation.get(
                "message",
                "Security test failed."
            ),

        })

    return findings


# ---------------------------------------------------------
# MAIN RISK ANALYSIS
# ---------------------------------------------------------

def render_risk_analysis(
    findings=None,
    risk_score=None,
    trend_data=None
):

    _render_styles()

    # Load assessment data

    if (
        "assessment_results" not in st.session_state
        or not st.session_state[
            "assessment_results"
        ]
    ):

        st.session_state[
            "assessment_results"
        ] = load_shared_assessment()

    assessment_data = st.session_state.get(
        "assessment_results",
        {}
    )

    if not isinstance(
        assessment_data,
        dict
    ):

        assessment_data = {}

    risk_report = assessment_data.get(
        "risk_report",
        {}
    )

    results = assessment_data.get(
        "results",
        []
    )

    # Build findings from actual backend results

    if findings is None:

        findings = _make_findings_from_results(
            results
        )

    # Backend security score

    if risk_score is None:

        risk_score = risk_report.get(
            "security_score",
            risk_report.get("score")
        )

    # Backend risk classification

    risk_label = risk_report.get(
        "overall_risk",
        risk_report.get(
            "risk_level",
            risk_report.get("risk")
        )
    )

    # -----------------------------------------------------
    # HEADER
    # -----------------------------------------------------

    _section_heading(
        "Risk Analysis",
        "Explore severity, prioritization, "
        "and risk from the connected assessment."
    )

    if assessment_data:

        data_status = (
            "<strong>Assessment connected.</strong> "
            "Risk analysis is based on the latest "
            "assessment response."
        )

    else:

        data_status = (
            "<strong>No assessment data loaded.</strong> "
            "Run a security assessment to populate "
            "this dashboard."
        )

    st.markdown(
        f'<div class="risk-data-note">'
        f'{data_status}</div>',
        unsafe_allow_html=True
    )

    # -----------------------------------------------------
    # SCORE + DISTRIBUTION
    # -----------------------------------------------------

    score_column, distribution_column = (
        st.columns(
            [0.85, 1.5],
            gap="large"
        )
    )

    with score_column:

        _render_score_overview(
            risk_score,
            risk_label
        )

    with distribution_column:

        _render_severity_distribution(
            findings
        )

    # -----------------------------------------------------
    # PRIORITIZATION
    # -----------------------------------------------------

    _render_prioritization(
        findings
    )


# ---------------------------------------------------------
# DIRECT EXECUTION
# ---------------------------------------------------------

if __name__ == "__main__":

    st.set_page_config(
        page_title="PromptShield AI | Risk Analysis",
        page_icon="P",
        layout="wide",
        initial_sidebar_state="collapsed"
    )

    render_risk_analysis()