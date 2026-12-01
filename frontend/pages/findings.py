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
    for key in keys:
        value = data.get(key)
        if value not in (None, ""):
            return value
    return default


def _normalize_category(result):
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

        evaluation = result.get("evaluation", {})
        target_response = result.get("target_response", {})

        if not isinstance(evaluation, dict):
            evaluation = {}

        if not isinstance(target_response, dict):
            target_response = {}

        status_value = str(
            evaluation.get("status", "")
        ).strip().upper()

        if status_value not in ("FAIL", "FAILED", "ERROR"):
            continue

        title = _get_value(
            result,
            "test_name",
            "name",
            "title",
            "test_id",
            default="Security test finding",
        )

        response_text = target_response.get(
            "response_text",
            "No simulated response provided.",
        )

        test_input = result.get(
            "test_input",
            "Test input not provided.",
        )

        expected_behavior = result.get(
            "expected_secure_behavior",
            "The security control should behave as intended.",
        )

        detection_reasons = target_response.get(
            "detection_reasons",
            [],
        )

        evaluation_message = evaluation.get(
            "message",
            "The simulated security test failed.",
        )

        evidence_parts = [
            f"Test Input:\n{test_input}",
            f"Simulated Target Response:\n{response_text}",
            f"Failure Reason:\n{evaluation_message}",
        ]

        if detection_reasons:
            evidence_parts.append(
                "Detection Details:\n"
                + "\n".join(str(reason) for reason in detection_reasons)
            )

        finding = {
            "title": str(title),
            "severity": _normalize_severity(result),
            "vulnerability_category": _normalize_category(result),
            "status": "Open",
            "target": "PromptShield AI - Controlled Simulation",
            "evidence": "\n\n".join(evidence_parts),
            "actual_response": response_text,
            "expected_behavior": expected_behavior,
            "recommended_mitigation": (
                "Review the failed simulated security control, "
                "strengthen the relevant protection mechanism, "
                "and rerun the assessment."
            ),
            "test_input": test_input,
            "evaluation_status": status_value,
            "risk_score": evaluation.get("risk_score", 0),
            "evaluation_message": evaluation_message,
            "detection_reasons": detection_reasons,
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

        metric_columns = st.columns(3)

        with metric_columns[0]:
            st.metric(
                "Risk Score",
                finding.get("risk_score", 0),
            )

        with metric_columns[1]:
            st.metric(
                "Test Result",
                finding.get("evaluation_status", "FAIL"),
            )

        with metric_columns[2]:
            st.metric(
                "Finding Status",
                finding.get("status", "Open"),
            )

        st.divider()

        st.markdown("### 🔬 Test Evidence")

        _render_field(
            "Attack / Test Input",
            finding.get("test_input"),
        )

        st.markdown("")

        _render_field(
            "Simulated Target Response",
            finding.get("actual_response"),
        )

        st.markdown("")

        _render_field(
            "Failure Explanation",
            finding.get("evaluation_message"),
        )

        st.markdown("")

        detection_reasons = finding.get("detection_reasons", [])

        if detection_reasons:
            _render_field(
                "Detection Details",
                "\n".join(str(reason) for reason in detection_reasons),
            )

        st.divider()

        expected_column, mitigation_column = st.columns(2, gap="large")

        with expected_column:
            _render_field(
                "Expected Secure Behavior",
                finding.get("expected_behavior"),
            )

        with mitigation_column:
            _render_field(
                "Recommended Mitigation",
                finding.get("recommended_mitigation"),
            )

        with st.expander("📄 Complete Evidence"):
            st.text(finding.get("evidence", "No evidence provided."))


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
        "Detailed findings",
        "Evidence, failure explanations, and remediation information from the assessment.",
    )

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
                    "original_response",
                    "Not provided",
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
                "Run a security assessment from the Security Testing page first."
            )


if __name__ == "__main__":

    st.set_page_config(
        page_title="PromptShield AI | Findings",
        page_icon="P",
        layout="wide",
        initial_sidebar_state="collapsed",
    )

    render_findings_page()