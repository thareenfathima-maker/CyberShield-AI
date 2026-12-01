"""Risk analysis dashboard components for PromptShield AI."""

import plotly.express as px
import streamlit as st
import json
from pathlib import Path
ASSESSMENT_FILE = Path(__file__).resolve().parent.parent.parent / "assessment_data.json"


def load_shared_assessment():
    try:
        if ASSESSMENT_FILE.exists():
            with open(ASSESSMENT_FILE, "r", encoding="utf-8") as file:
                return json.load(file)
    except Exception as error:
        st.error(f"Could not load assessment data: {error}")
    return {}

SEVERITIES = ("Critical", "High", "Medium", "Low")
SEVERITY_COLORS = {
    "Critical": "#BE123C",
    "High": "#EA580C",
    "Medium": "#CA8A04",
    "Low": "#0D9488",
}
SEVERITY_ORDER = {severity: position for position, severity in enumerate(SEVERITIES)}


def _render_styles():
    st.markdown("""
    <style>
    .risk-section-title { margin:1.55rem 0 .25rem; color:#142B4A; font-size:1.26rem; font-weight:780; letter-spacing:-.03em; }
    .risk-section-copy { margin:0 0 .95rem; color:#64748B; font-size:.85rem; }
    .risk-empty { min-height:8.5rem; padding:1.5rem; border:1px dashed #C5D2E1; border-radius:1rem; background:rgba(255,255,255,.82); }
    .risk-empty-title { color:#142B4A; font-size:.97rem; font-weight:750; }
    .risk-empty-copy { margin-top:.38rem; color:#64748B; font-size:.82rem; line-height:1.55; }
    .risk-severity-card { min-height:6.5rem; padding:1rem 1.05rem; border:1px solid #E2E8F0; border-radius:.95rem; background:#FFFFFF; box-shadow:0 6px 18px rgba(20,43,74,.035); }
    .risk-severity-label { display:flex; align-items:center; gap:.5rem; color:#52657B; font-size:.78rem; font-weight:750; }
    .risk-severity-dot { width:.52rem; height:.52rem; border-radius:50%; }
    .risk-severity-value { margin-top:.85rem; color:#142B4A; font-size:1.15rem; font-weight:800; letter-spacing:-.02em; }
    .risk-data-note { padding:.82rem 1rem; border:1px solid #D8E5F3; border-radius:.8rem; background:#F0F6FF; color:#49627E; font-size:.81rem; line-height:1.5; }
    </style>
    """, unsafe_allow_html=True)


def _section_heading(title, description):
    st.markdown(f'<div class="risk-section-title">{title}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="risk-section-copy">{description}</div>', unsafe_allow_html=True)


def _empty_state(title, message):
    st.markdown(f'<div class="risk-empty"><div class="risk-empty-title">{title}</div><div class="risk-empty-copy">{message}</div></div>', unsafe_allow_html=True)


def _normalized_severity(finding):
    severity = str(finding.get("severity", "")).strip().title()
    return severity if severity in SEVERITY_ORDER else None


def _render_score_overview(risk_score, risk_label=None):
    _section_heading("Risk score overview", "Score and risk classification reported by the connected assessment service.")
    with st.container(border=True):
        if risk_score is None:
            st.markdown("**Assessment risk score**")
            st.caption("No score was supplied by the latest backend assessment.")
        elif isinstance(risk_score, dict):
            score_value = risk_score.get("value", risk_score.get("score"))
            score_label = risk_score.get("label") or "Security score"
            score_unit = risk_score.get("unit") or ""
            description = risk_score.get("description")
            if score_value is None:
                st.markdown("**Assessment risk score**")
                st.caption("The backend report did not include a score value.")
            else:
                st.metric(score_label, f"{score_value}{(' ' + score_unit) if score_unit else ''}")
                if description:
                    st.caption(str(description))
        else:
            st.metric("Security score", str(risk_score))
        if risk_label:
            st.markdown(f"**Overall risk: {risk_label}**")


def _render_severity_distribution(findings):
    _section_heading("Risk severity distribution", "Finding counts grouped by their reported severity.")
    severity_counts = {severity: 0 for severity in SEVERITIES}
    for finding in findings or []:
        severity = _normalized_severity(finding)
        if severity:
            severity_counts[severity] += 1
    columns = st.columns(4, gap="medium")
    for column, severity in zip(columns, SEVERITIES):
        with column:
            st.markdown(f'<div class="risk-severity-card"><div class="risk-severity-label"><span class="risk-severity-dot" style="background:{SEVERITY_COLORS[severity]}"></span>{severity}</div><div class="risk-severity-value">{severity_counts[severity]}</div></div>', unsafe_allow_html=True)
    if not findings:
        _empty_state("No active findings", "The latest assessment reported no failed or error tests. Severity counts are zero based on the available assessment results.")
        return
    chart_data = [{"Severity": severity, "Findings": severity_counts[severity]} for severity in SEVERITIES]
    figure = px.bar(chart_data, x="Severity", y="Findings", color="Severity", category_orders={"Severity": list(SEVERITIES)}, color_discrete_map=SEVERITY_COLORS, text="Findings")
    figure.update_traces(textposition="outside", cliponaxis=False)
    figure.update_layout(template="plotly_white", showlegend=False, margin={"l":12,"r":12,"t":18,"b":8}, height=300, xaxis_title=None, yaxis_title="Finding count", font={"color":"#52657B","family":"sans-serif"}, plot_bgcolor="rgba(255,255,255,0)", paper_bgcolor="rgba(255,255,255,0)")
    figure.update_yaxes(rangemode="tozero", gridcolor="#E8EEF5", zeroline=False)
    st.plotly_chart(figure, use_container_width=True, config={"displayModeBar":False})


def _render_category_breakdown(findings):
    _section_heading("Vulnerability category breakdown", "Counts derived from assessment finding records.")
    if not findings:
        _empty_state("No category exposure reported", "The latest assessment produced no failed or error tests to group by vulnerability category.")
        return
    category_counts = {}
    for finding in findings:
        category = finding.get("vulnerability_category") or finding.get("category") or "Uncategorized"
        category = str(category).strip()
        category_counts[category] = category_counts.get(category, 0) + 1
    chart_data = [{"Category": category, "Findings": count} for category, count in sorted(category_counts.items(), key=lambda item: (-item[1], item[0].casefold()))]
    figure = px.bar(chart_data, x="Findings", y="Category", orientation="h", text="Findings", color_discrete_sequence=["#2563EB"])
    figure.update_traces(textposition="outside", cliponaxis=False)
    figure.update_layout(template="plotly_white", showlegend=False, margin={"l":12,"r":28,"t":18,"b":8}, height=max(260,48*len(chart_data)), xaxis_title="Finding count", yaxis_title=None, font={"color":"#52657B","family":"sans-serif"}, plot_bgcolor="rgba(255,255,255,0)", paper_bgcolor="rgba(255,255,255,0)")
    figure.update_xaxes(rangemode="tozero", gridcolor="#E8EEF5", zeroline=False)
    figure.update_yaxes(autorange="reversed")
    st.plotly_chart(figure, use_container_width=True, config={"displayModeBar":False})


def _render_prioritization(findings):
    _section_heading("Risk prioritization", "Ordered by reported severity; this list contains detected failed/error tests only.")
    if not findings:
        _empty_state("No findings to prioritize", "No failed or error tests were reported in the latest assessment.")
        return
    indexed_findings = list(enumerate(findings))
    indexed_findings.sort(key=lambda indexed: (SEVERITY_ORDER.get(_normalized_severity(indexed[1]), len(SEVERITY_ORDER)), indexed[0]))
    table_rows = []
    for _, finding in indexed_findings:
        row = {"Finding title": finding.get("title") or "Untitled finding", "Severity": _normalized_severity(finding) or "Not provided", "Category": finding.get("vulnerability_category") or finding.get("category") or "Not provided", "Status": finding.get("status") or "Open", "Target": finding.get("target") or "Not provided"}
        if any("risk_score" in item for item in findings):
            row["Risk score"] = finding.get("risk_score")
        table_rows.append(row)
    st.dataframe(table_rows, hide_index=True, use_container_width=True)


def _render_trend(trend_data):
    _section_heading("Risk trend", "Historical values are displayed only when available from a data source.")
    usable_points = [point for point in (trend_data or []) if isinstance(point, dict) and point.get("date") is not None and point.get("score") is not None]
    if not usable_points:
        _empty_state("Historical trend unavailable", "This hackathon backend currently provides the latest assessment, not historical time-series data. No trend is fabricated.")
        return
    figure = px.line(usable_points, x="date", y="score", markers=True, color_discrete_sequence=["#0D9488"])
    figure.update_traces(line={"width":3}, marker={"size":8})
    figure.update_layout(template="plotly_white", showlegend=False, margin={"l":12,"r":12,"t":18,"b":8}, height=300, xaxis_title=None, yaxis_title="Reported risk score", font={"color":"#52657B","family":"sans-serif"}, plot_bgcolor="rgba(255,255,255,0)", paper_bgcolor="rgba(255,255,255,0)")
    figure.update_yaxes(gridcolor="#E8EEF5", zeroline=False)
    st.plotly_chart(figure, use_container_width=True, config={"displayModeBar":False})


def _make_findings_from_results(results):
    findings = []
    for result in results or []:
        if not isinstance(result, dict):
            continue
        status_value = str(result.get("status", result.get("result", result.get("outcome", "")))).strip().upper()
        if status_value not in ("FAIL", "FAILED", "ERROR"):
            continue
        title = result.get("title") or result.get("test_name") or result.get("name") or result.get("test_id") or "Security test finding"
        text = " ".join(str(result.get(key, "")) for key in ("category", "test_name", "name", "test_id", "title")).lower()
        if "prompt" in text or "injection" in text:
            category = "Prompt Injection"
        elif "sensitive" in text or "leak" in text or "data" in text:
            category = "Sensitive Data Leakage"
        elif "rag" in text or "retrieval" in text:
            category = "RAG Security"
        elif "tool" in text:
            category = "Tool Safety"
        else:
            category = "Output Security"
        severity = str(result.get("severity", result.get("risk_level", result.get("priority", "Medium")))).title()
        if severity not in SEVERITIES:
            severity = "Medium"
        findings.append({"title":str(title), "severity":severity, "vulnerability_category":category, "status":"Open", "target":result.get("target", result.get("application", "PromptShield assessment")), "risk_score":result.get("risk_score"), "evidence":result.get("evidence", result.get("details", result.get("description", "Failure reported by the assessment")))})
    return findings


def render_risk_analysis(findings=None, risk_score=None, trend_data=None):
    """Render analysis using the current dashboard session assessment data."""
    _render_styles()

    if "assessment_results" not in st.session_state or not st.session_state["assessment_results"]:
        st.session_state["assessment_results"] = load_shared_assessment()

    assessment_data = st.session_state.get("assessment_results", {})
    risk_report = assessment_data.get("risk_report", {}) if isinstance(assessment_data, dict) else {}
    results = assessment_data.get("results", []) if isinstance(assessment_data, dict) else []

    if findings is None:
        findings = _make_findings_from_results(results)
    if risk_score is None:
        risk_score = risk_report.get("security_score", risk_report.get("score"))
        if risk_score is None and risk_report:
            risk_score = {"value": risk_report.get("security_score", risk_report.get("score")), "label":"Security score", "description":"Reported by the latest backend risk report."}
            if risk_score.get("value") is None:
                risk_score = None
    risk_label = risk_report.get("overall_risk", risk_report.get("risk_level", risk_report.get("risk"))) if isinstance(risk_report, dict) else None

    _section_heading("Risk Analysis", "Explore severity, category exposure, prioritization, and risk movement from connected assessment data.")
    if assessment_data:
        data_status = "<strong>Latest assessment connected.</strong> Risk score and test findings below are based on the latest assessment response. Historical trend data is not inferred."
    else:
        data_status = "<strong>No assessment data loaded.</strong> Return to Overview and refresh the security assessment to populate this view."
    st.markdown(f'<div class="risk-data-note">{data_status}</div>', unsafe_allow_html=True)

    score_column, distribution_column = st.columns([0.85,1.5], gap="large")
    with score_column:
        _render_score_overview(risk_score, risk_label)
    with distribution_column:
        _render_severity_distribution(findings)
    _render_category_breakdown(findings)
    _render_prioritization(findings)
    _render_trend(trend_data)


if __name__ == "__main__":
    st.set_page_config(page_title="PromptShield AI | Risk Analysis", page_icon="P", layout="wide", initial_sidebar_state="collapsed")
    render_risk_analysis()
