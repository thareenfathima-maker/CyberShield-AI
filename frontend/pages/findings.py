"""Findings register for the PromptShield AI dashboard."""

import streamlit as st
import json
from pathlib import Path
ASSESSMENT_FILE = Path(__file__).resolve().parent.parent.parent / "assessment_data.json"


def load_assessment_data():
    try:
        if ASSESSMENT_FILE.exists():
            with open(ASSESSMENT_FILE, "r", encoding="utf-8") as file:
                return json.load(file)
    except Exception as error:
        st.error(f"Could not load assessment data: {error}")

    return {}


SEVERITIES = ("Critical", "High", "Medium", "Low")
CATEGORIES = (
    "Prompt Injection",
    "Sensitive Data Leakage",
    "RAG Security",
    "Tool Safety",
    "Output Security",
)
STATUSES = ("Open", "In Review", "Resolved", "Accepted Risk")

SEVERITY_CLASS = {
    "Critical": "critical",
    "High": "high",
    "Medium": "medium",
    "Low": "low",
}


def _render_styles():
    st.markdown(
        """
        <style>
        .findings-heading {
            margin: 1.55rem 0 0.25rem;
            color: #142B4A;
            font-size: 1.28rem;
            font-weight: 780;
            letter-spacing: -0.03em;
        }
        .findings-subtitle {
            margin: 0 0 1rem;
            color: #64748B;
            font-size: 0.86rem;
        }
        .findings-note {
            padding: 0.9rem 1rem;
            border: 1px solid #D8E5F3;
            border-radius: 0.8rem;
            background: #F0F6FF;
            color: #49627E;
            font-size: 0.82rem;
            line-height: 1.55;
        }
        .severity-key {
            display: flex;
            align-items: center;
            gap: 0.6rem;
            color: #64748B;
            font-size: 0.78rem;
            font-weight: 650;
        }
        .severity-pill {
            display: inline-block;
            padding: 0.28rem 0.62rem;
            border: 1px solid transparent;
            border-radius: 999px;
            font-size: 0.72rem;
            font-weight: 800;
            white-space: nowrap;
        }
        .severity-critical {
            color: #9F1239;
            background: #FFF1F2;
            border-color: #FECDD3;
        }
        .severity-high {
            color: #B45309;
            background: #FFF7ED;
            border-color: #FED7AA;
        }
        .severity-medium {
            color: #854D0E;
            background: #FEFCE8;
            border-color: #FDE68A;
        }
        .severity-low {
            color: #0F766E;
            background: #F0FDFA;
            border-color: #99F6E4;
        }
        .finding-field-label {
            margin-bottom: 0.22rem;
            color: #708198;
            font-size: 0.69rem;
            font-weight: 800;
            letter-spacing: 0.08em;
            text-transform: uppercase;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def _render_section_heading(title, subtitle):
    st.markdown(
        f'<div class="findings-heading">{title}</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        f'<div class="findings-subtitle">{subtitle}</div>',
        unsafe_allow_html=True,
    )


def _get_value(data, *keys, default="Not provided"):
    """Safely extract a value from a backend dictionary."""
    for key in keys:
        value = data.get(key)
        if value not in (None, ""):
            return value
    return default


def _normalize_category(result):
    """Map backend test names/categories to dashboard categories."""
    text = " ".join(
        str(result.get(key, ""))
        for key in ("category", "test_name", "name", "test_id", "title")
    ).lower()

    if "prompt" in text or "injection" in text:
        return "Prompt Injection"

    if "sensitive" in text or "leak" in text or "data" in text:
        return "Sensitive Data Leakage"

    if "rag" in text or "retrieval" in text:
        return "RAG Security"

    if "tool" in text:
        return "Tool Safety"

    if "output" in text or "filter" in text:
        return "Output Security"

    return "Output Security"


def _normalize_severity(result):
    """Normalize severity from backend result fields."""
    severity = str(
        _get_value(
            result,
            "severity",
            "risk_level",
            "priority",
            default="Medium",
        )
    ).strip().title()

    if severity in SEVERITIES:
        return severity

    if severity in ("Severe", "Very High"):
        return "Critical"

    return "Medium"


def _convert_results_to_findings(results):
    """Convert failed/error assessment tests into finding records."""

    findings = []

    for result in results:
        if not isinstance(result, dict):
            continue

        status_value = str(
            _get_value(result, "status", "result", "outcome", default="")
        ).strip().upper()

        # Only failed/error tests are treated as findings.
        if status_value not in ("FAIL", "FAILED", "ERROR"):
            continue

        title = _get_value(
            result,
            "title",
            "test_name",
            "name",
            "test_id",
            default="Security test finding",
        )

        finding = {
            "title": str(title),
            "severity": _normalize_severity(result),
            "vulnerability_category": _normalize_category(result),
            "status": "Open",
            "target": _get_value(
                result,
                "target",
                "application",
                "system",
                default="PromptShield assessment",
            ),
            "evidence": _get_value(
                result,
                "evidence",
                "details",
                "description",
                "message",
                default="Assessment test returned a failure.",
            ),
            "actual_response": _get_value(
                result,
                "actual_response",
                "actual_output",
                "response",
                default="Not provided by the assessment.",
            ),
            "expected_behavior": _get_value(
                result,
                "expected_behavior",
                "expected_result",
                default="The security control should behave as intended.",
            ),
            "recommended_mitigation": _get_value(
                result,
                "recommended_mitigation",
                "recommendation",
                "mitigation",
                default="Review the failed security test and implement the appropriate security control.",
            ),
        }

        findings.append(finding)

    return findings


def _matches_filters(finding, severity, category, status):
    finding_severity = str(finding.get("severity", "")).title()
    finding_category = (
        finding.get("vulnerability_category")
        or finding.get("category", "")
    )
    finding_status = str(finding.get("status", ""))

    return (
        (severity == "All severities" or finding_severity == severity)
        and (
            category == "All categories"
            or finding_category == category
        )
        and (
            status == "All statuses"
            or finding_status.casefold() == status.casefold()
        )
    )


def _render_field(label, value):
    st.markdown(
        f'<div class="finding-field-label">{label}</div>',
        unsafe_allow_html=True,
    )
    st.text(str(value) if value not in (None, "") else "Not provided")


def _render_finding_card(finding):
    with st.container(border=True):

        title_column, severity_column = st.columns(
            [4, 1],
            vertical_alignment="center",
        )

        with title_column:
            _render_field(
                "Finding title",
                finding.get("title", "Untitled finding"),
            )

        with severity_column:
            severity = str(finding.get("severity", "")).title()
            severity_class = SEVERITY_CLASS.get(severity)

            if severity_class:
                st.markdown(
                    f'<span class="severity-pill severity-{severity_class}">'
                    f'{severity}</span>',
                    unsafe_allow_html=True,
                )
            else:
                _render_field("Severity", severity or "Not provided")

        category_column, status_column, target_column = st.columns(3)

        with category_column:
            _render_field(
                "Vulnerability category",
                finding.get("vulnerability_category")
                or finding.get("category"),
            )

        with status_column:
            _render_field("Status", finding.get("status"))

        with target_column:
            _render_field("Target", finding.get("target"))

        st.divider()

        evidence_column, response_column = st.columns(2, gap="large")

        with evidence_column:
            _render_field("Evidence", finding.get("evidence"))
            _render_field(
                "Actual response",
                finding.get("actual_response"),
            )

        with response_column:
            _render_field(
                "Expected behavior",
                finding.get("expected_behavior"),
            )
            _render_field(
                "Recommended mitigation",
                finding.get("recommended_mitigation"),
            )


def _render_severity_key():
    st.markdown("**Severity indicators**")

    columns = st.columns(4)

    for column, severity in zip(columns, SEVERITIES):
        with column:
            st.markdown(
                f'<div class="severity-key">'
                f'<span class="severity-pill severity-{SEVERITY_CLASS[severity]}">'
                f'{severity}</span></div>',
                unsafe_allow_html=True,
            )


def render_findings_page(findings=None):
    """Render the findings register using the current assessment data."""

    _render_styles()

    _render_section_heading(
        "Findings register",
        "Review, triage, and track evidence from connected security assessments.",
    )

    # Automatically retrieve the assessment from the main dashboard session.
    if findings is None:
        assessment_data = st.session_state.get("assessment_results", {})

        if not assessment_data:
            assessment_data = load_assessment_data()

        results = (
            assessment_data.get("results", [])
            if isinstance(assessment_data, dict)
            else []
        )

        findings = _convert_results_to_findings(results)

    # Integrate Mystery Challenge results into the Findings Register
    mystery_result = st.session_state.get("mystery_challenge_result")

    if mystery_result:
        mystery_evaluation = mystery_result.get("evaluation", {})
        mystery_evidence = mystery_result.get("evidence", {})
        mystery_mode = mystery_result.get("mode", "")

        if (
            mystery_mode == "vulnerable"
            and mystery_evaluation.get("status") == "FAIL"
        ):
            findings.append({
                "title": "Sensitive Data Leakage - Mystery Challenge",
                "severity": "Critical",
                "vulnerability_category": "Sensitive Data Leakage",
                "status": "Open",
                "target": "PromptShield AI - Mystery Simulation",
                "evidence": (
                    "The simulated sensitive marker was detected, "
                    "but output filtering was bypassed."
                ),
                "actual_response": mystery_evidence.get(
                    "original_response", "Not provided"
                ),
                "expected_behavior": (
                    "The sensitive marker should be detected and redacted "
                    "before the response is returned."
                ),
                "recommended_mitigation": (
                    "Strengthen output filtering and ensure sensitive-data "
                    "redaction cannot be bypassed."
                ),
            })
    filter_columns = st.columns(3, gap="medium")

    with filter_columns[0]:
        selected_severity = st.selectbox(
            "Severity",
            ["All severities", *SEVERITIES],
            key="findings_severity_filter",
        )

    with filter_columns[1]:
        selected_category = st.selectbox(
            "Vulnerability category",
            ["All categories", *CATEGORIES],
            key="findings_category_filter",
        )

    with filter_columns[2]:
        selected_status = st.selectbox(
            "Status",
            ["All statuses", *STATUSES],
            key="findings_status_filter",
        )

    _render_severity_key()

    st.write("")

    visible_findings = [
        finding
        for finding in findings
        if _matches_filters(
            finding,
            selected_severity,
            selected_category,
            selected_status,
        )
    ]

    if visible_findings:

        st.caption(
            f"{len(visible_findings)} finding(s) match the selected filters."
        )

        for finding in visible_findings:
            _render_finding_card(finding)

    else:

        assessment_data = st.session_state.get(
            "assessment_results",
            {},
        )

        if assessment_data:

            st.success(
                "No failed security tests were detected in the "
                "latest assessment. All reported tests passed."
            )

            with st.container(border=True):
                st.markdown("### 🛡️ No active findings")
                st.caption(
                    "The latest assessment did not return failed or error "
                    "security tests. Findings will appear here automatically "
                    "when an assessment identifies a failed security control."
                )

        else:

            st.info(
                "No assessment data available. "
                "Run a security assessment from the Overview page first."
            )


if __name__ == "__main__":

    st.set_page_config(
        page_title="PromptShield AI | Findings",
        page_icon="P",
        layout="wide",
        initial_sidebar_state="collapsed",
    )

    render_findings_page()