"""Risk analysis dashboard components for PromptShield AI."""

import plotly.express as px
import streamlit as st


SEVERITIES = ("Critical", "High", "Medium", "Low")
SEVERITY_COLORS = {
    "Critical": "#BE123C",
    "High": "#EA580C",
    "Medium": "#CA8A04",
    "Low": "#0D9488",
}
SEVERITY_ORDER = {severity: position for position, severity in enumerate(SEVERITIES)}


def _render_styles():
    st.markdown(
        """
        <style>
        .risk-section-title {
            margin: 1.55rem 0 0.25rem;
            color: #142B4A;
            font-size: 1.26rem;
            font-weight: 780;
            letter-spacing: -0.03em;
        }
        .risk-section-copy {
            margin: 0 0 0.95rem;
            color: #64748B;
            font-size: 0.85rem;
        }
        .risk-empty {
            min-height: 8.5rem;
            padding: 1.5rem;
            border: 1px dashed #C5D2E1;
            border-radius: 1rem;
            background: rgba(255,255,255,0.82);
        }
        .risk-empty-title {
            color: #142B4A;
            font-size: 0.97rem;
            font-weight: 750;
        }
        .risk-empty-copy {
            margin-top: 0.38rem;
            color: #64748B;
            font-size: 0.82rem;
            line-height: 1.55;
        }
        .risk-severity-card {
            min-height: 6.5rem;
            padding: 1rem 1.05rem;
            border: 1px solid #E2E8F0;
            border-radius: 0.95rem;
            background: #FFFFFF;
            box-shadow: 0 6px 18px rgba(20,43,74,0.035);
        }
        .risk-severity-label {
            display: flex;
            align-items: center;
            gap: 0.5rem;
            color: #52657B;
            font-size: 0.78rem;
            font-weight: 750;
        }
        .risk-severity-dot {
            width: 0.52rem;
            height: 0.52rem;
            border-radius: 50%;
        }
        .risk-severity-value {
            margin-top: 0.85rem;
            color: #142B4A;
            font-size: 1.15rem;
            font-weight: 800;
            letter-spacing: -0.02em;
        }
        .risk-data-note {
            padding: 0.82rem 1rem;
            border: 1px solid #D8E5F3;
            border-radius: 0.8rem;
            background: #F0F6FF;
            color: #49627E;
            font-size: 0.81rem;
            line-height: 1.5;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def _section_heading(title, description):
    st.markdown(f'<div class="risk-section-title">{title}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="risk-section-copy">{description}</div>', unsafe_allow_html=True)


def _empty_state(title, message):
    st.markdown(
        f'<div class="risk-empty"><div class="risk-empty-title">{title}</div>'
        f'<div class="risk-empty-copy">{message}</div></div>',
        unsafe_allow_html=True,
    )


def _normalized_severity(finding):
    severity = str(finding.get("severity", "")).strip().title()
    return severity if severity in SEVERITY_ORDER else None


def _render_score_overview(risk_score):
    _section_heading("Risk score overview", "A score is shown only when supplied by the connected risk service.")
    with st.container(border=True):
        if risk_score is None:
            st.markdown("**Assessment risk score**")
            st.caption("Awaiting backend data. No score has been calculated in this frontend.")
        elif isinstance(risk_score, dict):
            score_value = risk_score.get("value")
            score_label = risk_score.get("label") or "Assessment risk score"
            score_unit = risk_score.get("unit") or ""
            score_description = risk_score.get("description")
            if score_value is None:
                st.markdown("**Assessment risk score**")
                st.caption("The connected service has not supplied a score value.")
            else:
                suffix = f" {score_unit}" if score_unit else ""
                st.metric(score_label, f"{score_value}{suffix}")
                if score_description:
                    st.caption(str(score_description))
        else:
            st.metric("Assessment risk score", str(risk_score))


def _render_severity_distribution(findings):
    _section_heading("Risk severity distribution", "Finding counts grouped by their reported severity.")
    columns = st.columns(4, gap="medium")
    severity_counts = {severity: 0 for severity in SEVERITIES}
    for finding in findings or []:
        severity = _normalized_severity(finding)
        if severity:
            severity_counts[severity] += 1

    for column, severity in zip(columns, SEVERITIES):
        with column:
            value = str(severity_counts[severity]) if findings else "Awaiting data"
            st.markdown(
                f'<div class="risk-severity-card">'
                f'<div class="risk-severity-label"><span class="risk-severity-dot" '
                f'style="background:{SEVERITY_COLORS[severity]}"></span>{severity}</div>'
                f'<div class="risk-severity-value">{value}</div></div>',
                unsafe_allow_html=True,
            )

    if not findings:
        _empty_state(
            "Severity distribution is unavailable",
            "Connect findings data to show the distribution. No severity counts or chart have been generated.",
        )
        return

    chart_data = [
        {"Severity": severity, "Findings": severity_counts[severity]}
        for severity in SEVERITIES
    ]
    figure = px.bar(
        chart_data,
        x="Severity",
        y="Findings",
        color="Severity",
        category_orders={"Severity": list(SEVERITIES)},
        color_discrete_map=SEVERITY_COLORS,
        text="Findings",
    )
    figure.update_traces(textposition="outside", cliponaxis=False)
    figure.update_layout(
        template="plotly_white",
        showlegend=False,
        margin={"l": 12, "r": 12, "t": 18, "b": 8},
        height=300,
        xaxis_title=None,
        yaxis_title="Finding count",
        font={"color": "#52657B", "family": "sans-serif"},
        plot_bgcolor="rgba(255,255,255,0)",
        paper_bgcolor="rgba(255,255,255,0)",
    )
    figure.update_yaxes(rangemode="tozero", gridcolor="#E8EEF5", zeroline=False)
    st.plotly_chart(figure, use_container_width=True, config={"displayModeBar": False})


def _render_category_breakdown(findings):
    _section_heading("Vulnerability category breakdown", "Counts are derived from connected finding records.")
    if not findings:
        _empty_state(
            "Category breakdown is unavailable",
            "A category chart will appear after real vulnerability categories are received from the backend.",
        )
        return

    category_counts = {}
    for finding in findings:
        category = finding.get("vulnerability_category") or finding.get("category")
        category = str(category).strip() if category else "Uncategorized"
        category_counts[category] = category_counts.get(category, 0) + 1

    chart_data = [
        {"Category": category, "Findings": count}
        for category, count in sorted(category_counts.items(), key=lambda item: (-item[1], item[0].casefold()))
    ]
    figure = px.bar(
        chart_data,
        x="Findings",
        y="Category",
        orientation="h",
        text="Findings",
        color_discrete_sequence=["#2563EB"],
    )
    figure.update_traces(textposition="outside", cliponaxis=False)
    figure.update_layout(
        template="plotly_white",
        showlegend=False,
        margin={"l": 12, "r": 28, "t": 18, "b": 8},
        height=max(260, 48 * len(chart_data)),
        xaxis_title="Finding count",
        yaxis_title=None,
        font={"color": "#52657B", "family": "sans-serif"},
        plot_bgcolor="rgba(255,255,255,0)",
        paper_bgcolor="rgba(255,255,255,0)",
    )
    figure.update_xaxes(rangemode="tozero", gridcolor="#E8EEF5", zeroline=False)
    figure.update_yaxes(autorange="reversed")
    st.plotly_chart(figure, use_container_width=True, config={"displayModeBar": False})


def _render_prioritization(findings):
    _section_heading("Risk prioritization", "Ordered by reported severity. Scores are included only when supplied by the backend.")
    if not findings:
        _empty_state(
            "No prioritization data available",
            "Connect findings data to create a severity-based review queue. No records are being prioritized yet.",
        )
        return

    indexed_findings = list(enumerate(findings))
    indexed_findings.sort(
        key=lambda indexed: (
            SEVERITY_ORDER.get(_normalized_severity(indexed[1]), len(SEVERITY_ORDER)),
            indexed[0],
        )
    )

    table_rows = []
    for _, finding in indexed_findings:
        row = {
            "Finding title": finding.get("title") or "Untitled finding",
            "Severity": _normalized_severity(finding) or "Not provided",
            "Vulnerability category": finding.get("vulnerability_category") or finding.get("category") or "Not provided",
            "Status": finding.get("status") or "Not provided",
            "Target": finding.get("target") or "Not provided",
        }
        if any("risk_score" in item for item in findings):
            row["Risk score"] = finding.get("risk_score")
        table_rows.append(row)

    st.dataframe(table_rows, hide_index=True, use_container_width=True)


def _render_trend(trend_data):
    _section_heading("Risk trend", "Historical values from the connected risk service.")
    usable_points = [
        point
        for point in (trend_data or [])
        if isinstance(point, dict) and point.get("date") is not None and point.get("score") is not None
    ]
    if not usable_points:
        _empty_state(
            "No trend data available",
            "The trend visualization will appear when historical risk values are returned by the backend. No trend has been inferred.",
        )
        return

    figure = px.line(
        usable_points,
        x="date",
        y="score",
        markers=True,
        color_discrete_sequence=["#0D9488"],
    )
    figure.update_traces(line={"width": 3}, marker={"size": 8})
    figure.update_layout(
        template="plotly_white",
        showlegend=False,
        margin={"l": 12, "r": 12, "t": 18, "b": 8},
        height=300,
        xaxis_title=None,
        yaxis_title="Reported risk score",
        font={"color": "#52657B", "family": "sans-serif"},
        plot_bgcolor="rgba(255,255,255,0)",
        paper_bgcolor="rgba(255,255,255,0)",
    )
    figure.update_yaxes(gridcolor="#E8EEF5", zeroline=False)
    st.plotly_chart(figure, use_container_width=True, config={"displayModeBar": False})


def render_risk_analysis(findings=None, risk_score=None, trend_data=None):
    """Render risk analysis from backend records, or empty states while disconnected.

    ``findings`` is a list of real backend finding mappings. ``risk_score`` may be
    a backend score value or mapping with ``value``, ``unit``, ``label`` and
    ``description`` keys. ``trend_data`` is a list of backend ``date``/``score``
    points. Missing data stays visibly unavailable instead of being estimated.
    """
    _render_styles()

    _section_heading(
        "Risk Analysis",
        "Explore severity, category exposure, prioritization, and risk movement from connected assessment data.",
    )
    if findings is None and risk_score is None and trend_data is None:
        data_status = (
            "<strong>Backend not connected.</strong> Risk summaries, scores, and trends are unavailable. "
            "This view does not generate estimates or sample charts."
        )
    else:
        data_status = (
            "<strong>Backend data supplied.</strong> Only values passed to this module are displayed; "
            "sections with missing data remain empty."
        )
    st.markdown(
        f'<div class="risk-data-note">{data_status}</div>',
        unsafe_allow_html=True,
    )

    score_column, distribution_column = st.columns([0.85, 1.5], gap="large")
    with score_column:
        _render_score_overview(risk_score)
    with distribution_column:
        _render_severity_distribution(findings)

    _render_category_breakdown(findings)
    _render_prioritization(findings)
    _render_trend(trend_data)


if __name__ == "__main__":
    st.set_page_config(
        page_title="PromptShield AI | Risk Analysis",
        page_icon="P",
        layout="wide",
        initial_sidebar_state="collapsed",
    )
    render_risk_analysis()
