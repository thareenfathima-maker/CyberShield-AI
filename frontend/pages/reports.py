"""Security assessment report builder for PromptShield AI."""

from html import escape
import re

import streamlit as st


SEVERITIES = ("Critical", "High", "Medium", "Low")
SEVERITY_CLASSES = {
    "Critical": "critical",
    "High": "high",
    "Medium": "medium",
    "Low": "low",
}
METADATA_FIELDS = (
    ("Scan date", ("scan_date", "date")),
    ("Target", ("target",)),
    ("Scan identifier", ("scan_id", "scan_identifier")),
    ("Assessment", ("assessment_name",)),
)


def _render_styles():
    st.markdown(
        """
        <style>
        .reports-section-title {
            margin: 1.55rem 0 0.25rem;
            color: #142B4A;
            font-size: 1.27rem;
            font-weight: 780;
            letter-spacing: -0.03em;
        }
        .reports-section-copy {
            margin: 0 0 1rem;
            color: #64748B;
            font-size: 0.85rem;
        }
        .reports-connection, .reports-download-note {
            padding: 0.88rem 1rem;
            border: 1px solid #D8E5F3;
            border-radius: 0.82rem;
            background: #F0F6FF;
            color: #49627E;
            font-size: 0.82rem;
            line-height: 1.55;
        }
        .reports-empty {
            padding: 2.35rem 1.4rem;
            border: 1px dashed #C5D2E1;
            border-radius: 1.05rem;
            background: rgba(255,255,255,0.82);
            text-align: center;
        }
        .reports-empty-title {
            color: #142B4A;
            font-size: 1.03rem;
            font-weight: 760;
        }
        .reports-empty-copy {
            max-width: 650px;
            margin: 0.45rem auto 0;
            color: #64748B;
            font-size: 0.85rem;
            line-height: 1.6;
        }
        .reports-metric-card {
            min-height: 7.4rem;
            padding: 1.05rem 1.15rem;
            border: 1px solid #E2E8F0;
            border-radius: 0.95rem;
            background: #FFFFFF;
            box-shadow: 0 6px 18px rgba(20,43,74,0.035);
        }
        .reports-metric-label {
            color: #64748B;
            font-size: 0.76rem;
            font-weight: 700;
        }
        .reports-metric-value {
            margin-top: 0.85rem;
            color: #142B4A;
            font-size: 1.45rem;
            font-weight: 820;
            letter-spacing: -0.03em;
        }
        .reports-severity-pill {
            display: inline-block;
            padding: 0.28rem 0.65rem;
            border: 1px solid transparent;
            border-radius: 999px;
            font-size: 0.72rem;
            font-weight: 800;
        }
        .reports-severity-critical {
            color: #9F1239;
            background: #FFF1F2;
            border-color: #FECDD3;
        }
        .reports-severity-high {
            color: #B45309;
            background: #FFF7ED;
            border-color: #FED7AA;
        }
        .reports-severity-medium {
            color: #854D0E;
            background: #FEFCE8;
            border-color: #FDE68A;
        }
        .reports-severity-low {
            color: #0F766E;
            background: #F0FDFA;
            border-color: #99F6E4;
        }
        .reports-finding-card {
            margin: 0 0 0.9rem;
            padding: 1.1rem 1.2rem;
            border: 1px solid #E2E8F0;
            border-radius: 0.95rem;
            background: #FFFFFF;
            box-shadow: 0 6px 18px rgba(20,43,74,0.035);
            break-inside: avoid;
        }
        .reports-finding-title {
            margin: 0.25rem 0 0.55rem;
            color: #142B4A;
            font-size: 1rem;
            font-weight: 760;
        }
        .reports-field-label {
            margin: 0.68rem 0 0.2rem;
            color: #708198;
            font-size: 0.67rem;
            font-weight: 800;
            letter-spacing: 0.08em;
            text-transform: uppercase;
        }
        .reports-field-value {
            color: #40536B;
            font-size: 0.84rem;
            line-height: 1.55;
            white-space: pre-wrap;
            overflow-wrap: anywhere;
        }
        .reports-executive-summary {
            padding: 1.15rem 1.25rem;
            border-left: 3px solid #0D9488;
            border-radius: 0 0.82rem 0.82rem 0;
            background: #EFFAF8;
            color: #315F5B;
            font-size: 0.9rem;
            line-height: 1.65;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def _section_heading(title, description=""):
    st.markdown(
        f'<div class="reports-section-title">{escape(str(title))}</div>',
        unsafe_allow_html=True,
    )

    if description:
        st.markdown(
            f'<div class="reports-section-copy">{escape(str(description))}</div>',
            unsafe_allow_html=True,
        )


def _display(value):
    if value is None or value == "":
        return None

    if isinstance(value, (dict, list, tuple)):
        return str(value)

    return str(value)


def _finding_value(finding, *keys):
    for key in keys:
        value = _display(finding.get(key))

        if value is not None:
            return value

    return None


def _findings_from(report_data):
    findings = report_data.get("findings")

    return findings if isinstance(findings, list) else None


def _report_value(report_data, key):
    """Read a flat value or the same value from a summary/metrics mapping."""

    if report_data.get(key) is not None:
        return report_data[key]

    for container_name in ("summary", "metrics", "scan_metadata"):

        container = report_data.get(container_name)

        if isinstance(container, dict) and container.get(key) is not None:
            return container[key]

    return None


def _severity_breakdown(report_data, findings):

    supplied = _report_value(report_data, "severity_breakdown")

    if isinstance(supplied, dict):

        normalized = {
            str(key).strip().title(): value
            for key, value in supplied.items()
        }

        return {
            severity: normalized[severity]
            for severity in SEVERITIES
            if normalized.get(severity) is not None
        }

    if findings is None:
        return None

    counts = {
        severity: 0
        for severity in SEVERITIES
    }

    for finding in findings:

        severity = str(
            finding.get("severity", "")
        ).strip().title()

        if severity in counts:
            counts[severity] += 1

    return counts


def _vulnerability_count(report_data, findings):

    value = _report_value(
        report_data,
        "vulnerabilities_detected",
    )

    if value is not None:
        return value

    if findings is not None:
        return len(findings)

    return None


def _render_metric(label, value):

    shown_value = (
        _display(value)
        if value is not None
        else "Not provided"
    )

    st.markdown(
        f'<div class="reports-metric-card">'
        f'<div class="reports-metric-label">{escape(label)}</div>'
        f'<div class="reports-metric-value">{escape(shown_value)}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )


def _executive_summary(
    report_data,
    findings,
    severity_breakdown,
    vulnerability_count,
):

    supplied_summary = _display(
        _report_value(report_data, "executive_summary")
    )

    if supplied_summary:
        return supplied_summary

    statements = []

    assessment_name = _display(
        _report_value(report_data, "assessment_name")
    )

    target = _display(
        _report_value(report_data, "target")
    )

    scan_date = _display(
        _report_value(report_data, "scan_date")
    )

    total_tests = _display(
        _report_value(report_data, "total_tests_performed")
    )

    passed_tests = _display(
        _report_value(report_data, "passed_tests")
    )

    failed_tests = _display(
        _report_value(report_data, "failed_tests")
    )

    if assessment_name:
        statements.append(
            f"Assessment: {assessment_name}."
        )

    if target:
        statements.append(
            f"Target: {target}."
        )

    if scan_date:
        statements.append(
            f"Scan date: {scan_date}."
        )

    if total_tests is not None:
        statements.append(
            f"Tests performed: {total_tests}."
        )

    if passed_tests is not None:
        statements.append(
            f"Passed tests: {passed_tests}."
        )

    if failed_tests is not None:
        statements.append(
            f"Failed tests: {failed_tests}."
        )

    if vulnerability_count is not None:
        statements.append(
            f"Vulnerabilities detected: {vulnerability_count}."
        )

    if severity_breakdown:

        severity_summary = ", ".join(
            f"{severity}: {severity_breakdown[severity]}"
            for severity in SEVERITIES
            if severity in severity_breakdown
        )

        if severity_summary:
            statements.append(
                f"Reported severity breakdown: {severity_summary}."
            )

    if not statements and findings:
        statements.append(
            f"The scan returned {len(findings)} finding record(s)."
        )

    return (
        " ".join(statements)
        if statements
        else None
    )


def _metadata_rows(report_data):

    nested = report_data.get("scan_metadata")

    rows = []

    for label, keys in METADATA_FIELDS:

        value = None

        for source in (
            report_data,
            nested if isinstance(nested, dict) else {},
        ):

            for key in keys:

                if source.get(key) is not None:

                    value = _display(source[key])
                    break

            if value is not None:
                break

        if value is not None:
            rows.append((label, value))

    return rows


def _html_field(label, value):

    if value is None:
        return ""

    return (
        f'<div class="field">'
        f'<div class="label">{escape(label)}</div>'
        f'<div class="value">{escape(value)}</div>'
        f'</div>'
    )


def _build_html_report(
    report_data,
    findings,
    severity_breakdown,
    vulnerability_count,
    summary,
):

    title = (
        _display(
            _report_value(report_data, "assessment_name")
        )
        or "Security Assessment Report"
    )

    metadata = _metadata_rows(report_data)

    total_tests = _display(
        _report_value(report_data, "total_tests_performed")
    )

    passed_tests = _display(
        _report_value(report_data, "passed_tests")
    )

    failed_tests = _display(
        _report_value(report_data, "failed_tests")
    )

    error_tests = _display(
        _report_value(report_data, "error_tests")
    )

    security_score = _display(
        _report_value(report_data, "security_score")
    )

    overall_risk = _display(
        _report_value(report_data, "overall_risk")
    )

    metric_rows = []

    for label, value in (
        ("Total tests performed", total_tests),
        ("Passed tests", passed_tests),
        ("Failed tests", failed_tests),
        ("Tests with errors", error_tests),
        ("Security score", security_score),
        ("Overall risk", overall_risk),
        ("Vulnerabilities detected", _display(vulnerability_count)),
    ):

        if value is not None:

            metric_rows.append(
                f"<tr><th>{escape(label)}</th>"
                f"<td>{escape(value)}</td></tr>"
            )

    if severity_breakdown:

        for severity in SEVERITIES:

            if severity in severity_breakdown:

                metric_rows.append(
                    f"<tr><th>{escape(severity)} findings</th>"
                    f"<td>{escape(_display(severity_breakdown[severity]) or '')}</td></tr>"
                )

    metadata_html = "".join(
        f"<tr><th>{escape(label)}</th><td>{escape(value)}</td></tr>"
        for label, value in metadata
    ) or '<tr><td colspan="2">No scan metadata was supplied.</td></tr>'

    finding_sections = []

    for index, finding in enumerate(findings or [], start=1):

        severity = _finding_value(
            finding,
            "severity",
        )

        category = _finding_value(
            finding,
            "vulnerability_category",
            "category",
        )

        fields = (
            ("Category", category),
            (
                "Expected behavior",
                _finding_value(
                    finding,
                    "expected_behavior",
                ),
            ),
            (
                "Mitigation recommendations",
                _finding_value(
                    finding,
                    "recommended_mitigation",
                    "mitigation",
                ),
            ),
        )

        details = "".join(
            _html_field(label, value)
            for label, value in fields
            if value is not None
        )

        title_text = (
            _finding_value(
                finding,
                "title",
                "finding_title",
            )
            or f"Finding {index}"
        )

        severity_class = SEVERITY_CLASSES.get(
            str(severity).title(),
            "",
        )

        badge = (
            f'<span class="severity {severity_class}">'
            f'{escape(severity)}</span>'
            if severity and severity_class
            else (
                f'<span class="severity neutral">'
                f'{escape(severity)}</span>'
                if severity
                else ""
            )
        )

        finding_sections.append(
            f'<article class="finding">'
            f'<div class="finding-top">'
            f'<h2>{escape(title_text)}</h2>{badge}'
            f'</div>'
            f'{details or "<p>No additional finding detail was supplied.</p>"}'
            f'</article>'
        )

    findings_html = (
        "".join(finding_sections)
        or "<p>No finding records were supplied.</p>"
    )

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)} | PromptShield AI</title>
<style>
* {{ box-sizing: border-box; }}
body {{ margin: 0; padding: 2.5rem 1rem; background: #F4F7FB; color: #142B4A; font: 15px/1.6 Segoe UI, Arial, sans-serif; }}
main {{ max-width: 980px; margin: auto; }}
header, section, article {{ background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 14px; box-shadow: 0 8px 24px rgba(20,43,74,.04); }}
header {{ padding: 2rem; border-top: 4px solid #2563EB; }}
.brand {{ color: #2563EB; font-size: 12px; font-weight: 800; letter-spacing: .12em; text-transform: uppercase; }}
h1 {{ margin: .45rem 0; font-size: 30px; letter-spacing: -.04em; }}
.subtitle, .muted {{ color: #64748B; }}
section {{ margin-top: 1rem; padding: 1.35rem 1.5rem; }}
h2 {{ margin: 0 0 .75rem; font-size: 18px; }}
.summary {{ border-left: 3px solid #0D9488; padding: .2rem 0 .2rem 1rem; color: #315F5B; }}
table {{ width: 100%; border-collapse: collapse; }}
th, td {{ padding: .65rem .7rem; border-bottom: 1px solid #E8EEF5; text-align: left; vertical-align: top; }}
th {{ width: 34%; color: #52657B; font-size: 13px; }}
.finding {{ margin-top: .8rem; padding: 1.1rem 1.2rem; }}
.finding-top {{ display: flex; align-items: flex-start; justify-content: space-between; gap: 1rem; }}
.finding-top h2 {{ margin: 0; }}
.field {{ margin-top: .8rem; }}
.label {{ color: #708198; font-size: 11px; font-weight: 800; letter-spacing: .08em; text-transform: uppercase; }}
.value {{ margin-top: .16rem; color: #40536B; white-space: pre-wrap; overflow-wrap: anywhere; }}
.severity {{ display: inline-block; padding: .22rem .6rem; border-radius: 99px; font-size: 11px; font-weight: 800; white-space: nowrap; }}
.critical {{ color: #9F1239; background: #FFF1F2; }}
.high {{ color: #B45309; background: #FFF7ED; }}
.medium {{ color: #854D0E; background: #FEFCE8; }}
.low {{ color: #0F766E; background: #F0FDFA; }}
.neutral {{ color: #475569; background: #F1F5F9; }}
footer {{ margin: 1.5rem 0; color: #8190A2; font-size: 12px; }}
@media print {{ body {{ padding: 0; background: #fff; }} header, section, article {{ box-shadow: none; break-inside: avoid; }} }}
</style>
</head>
<body><main>
<header>
<div class="brand">PromptShield AI · Security Assessment</div>
<h1>{escape(title)}</h1>
<div class="subtitle">Assessment report</div>
</header>

<section>
<h2>Executive summary</h2>
<div class="summary">{escape(summary or 'No executive summary was supplied.')}</div>
</section>

<section>
<h2>Scan metadata</h2>
<table>{metadata_html}</table>
</section>

<section>
<h2>Scan summary</h2>
<table>
{''.join(metric_rows) or '<tr><td colspan="2">No scan metrics were supplied.</td></tr>'}
</table>
</section>

<section>
<h2>Findings summary</h2>
<p class="muted">
Concise findings and remediation recommendations.
Detailed evidence is available in the Findings section of PromptShield AI.
</p>
{findings_html}
</section>

<footer>
Generated from supplied PromptShield AI assessment data.
</footer>
</main></body></html>"""


def _render_metadata(report_data):

    metadata = _metadata_rows(report_data)

    if not metadata:

        st.caption(
            "Scan date, target, and scan identifier have not been supplied."
        )

        return

    columns = st.columns(
        min(4, len(metadata)),
        gap="medium",
    )

    for index, (label, value) in enumerate(metadata):

        with columns[index]:

            st.caption(label)

            st.markdown(f"**{value}**")


def _render_findings(findings):

    if not findings:

        st.caption(
            "No finding records were supplied for this scan."
        )

        return

    for index, finding in enumerate(findings, start=1):

        title = (
            _finding_value(
                finding,
                "title",
                "finding_title",
            )
            or f"Finding {index}"
        )

        severity = _finding_value(
            finding,
            "severity",
        )

        severity_class = SEVERITY_CLASSES.get(
            str(severity).title(),
            "",
        )

        with st.container(border=True):

            title_column, severity_column = st.columns(
                [4, 1],
                vertical_alignment="center",
            )

            with title_column:
                st.markdown(f"**{title}**")

            with severity_column:

                if severity and severity_class:

                    st.markdown(
                        f'<span class="reports-severity-pill '
                        f'reports-severity-{severity_class}">'
                        f'{escape(severity)}</span>',
                        unsafe_allow_html=True,
                    )

                elif severity:

                    st.caption(f"Severity: {severity}")

            top_fields = [
                (
                    "Category",
                    _finding_value(
                        finding,
                        "vulnerability_category",
                        "category",
                    ),
                ),
            ]

            response_fields = [
                (
                    "Expected behavior",
                    _finding_value(
                        finding,
                        "expected_behavior",
                    ),
                ),
                (
                    "Mitigation recommendations",
                    _finding_value(
                        finding,
                        "recommended_mitigation",
                        "mitigation",
                    ),
                ),
            ]

            for label, value in top_fields + response_fields:

                if value is not None:

                    st.markdown(
                        f'<div class="reports-field-label">'
                        f'{escape(label)}</div>',
                        unsafe_allow_html=True,
                    )

                    st.text(value)


def _slugify(value):

    slug = re.sub(
        r"[^a-zA-Z0-9]+",
        "-",
        str(value).strip(),
    ).strip("-").lower()

    return slug or "security-assessment-report"


def render_reports(report_data=None):
    """Render a report from one backend scan record, or an empty state."""

    _render_styles()

    _section_heading(
        "Security assessment reports",
        "Review scan outcomes and export a shareable assessment record.",
    )

    if report_data is None:

        st.markdown(
            '<div class="reports-connection">'
            '<strong>Backend not connected.</strong> '
            "No scan records are available to build or download a report."
            '</div>',
            unsafe_allow_html=True,
        )

        st.write("")

        _render_empty_state(
            "No reports available",
            "Connect the assessment backend to display real scan metadata, metrics, and findings. No sample report or results are shown.",
        )

        return

    if not isinstance(report_data, dict) or not report_data:

        st.markdown(
            '<div class="reports-connection">'
            '<strong>Report data unavailable.</strong> '
            "The connected service did not provide a scan record for this view."
            '</div>',
            unsafe_allow_html=True,
        )

        _render_empty_state(
            "No scan report to display",
            "Select or load a scan record to view its report.",
        )

        return

    findings = _findings_from(report_data)

    severity_breakdown = _severity_breakdown(
        report_data,
        findings,
    )

    vulnerability_count = _vulnerability_count(
        report_data,
        findings,
    )

    summary = _executive_summary(
        report_data,
        findings,
        severity_breakdown,
        vulnerability_count,
    )

    st.markdown(
        '<div class="reports-connection">'
        '<strong>Assessment data loaded.</strong> '
        "The values below are taken from the supplied scan record. "
        "Unavailable fields are left blank."
        '</div>',
        unsafe_allow_html=True,
    )

    report_title = (
        _display(
            _report_value(
                report_data,
                "assessment_name",
            )
        )
        or "Security assessment report"
    )

    _section_heading(
        report_title,
        "Scan overview",
    )

    _render_metadata(report_data)

    _section_heading(
        "Scan summary",
        "Metrics shown only when included in the scan record.",
    )

    metric_columns = st.columns(
        3,
        gap="medium",
    )

    metrics = [
        (
            "Total tests performed",
            _report_value(
                report_data,
                "total_tests_performed",
            ),
        ),
        (
            "Vulnerabilities detected",
            vulnerability_count,
        ),
        (
            "Passed tests",
            _report_value(
                report_data,
                "passed_tests",
            ),
        ),
    ]

    for column, (label, value) in zip(
        metric_columns,
        metrics,
    ):

        with column:
            _render_metric(label, value)

    _section_heading(
        "Severity breakdown",
        "Recorded severity totals from the scan or its finding records.",
    )

    if severity_breakdown is None:

        _render_empty_state(
            "Severity data unavailable",
            "The scan record did not include a severity breakdown or findings.",
        )

    else:

        severity_columns = st.columns(
            4,
            gap="medium",
        )

        for column, severity in zip(
            severity_columns,
            SEVERITIES,
        ):

            with column:

                _render_metric(
                    f"{severity} findings",
                    severity_breakdown.get(severity),
                )

    _section_heading(
        "Executive summary",
        "A supplied summary or a factual summary of available scan fields.",
    )

    if summary:

        st.markdown(
            f'<div class="reports-executive-summary">'
            f'{escape(summary)}</div>',
            unsafe_allow_html=True,
        )

    else:

        _render_empty_state(
            "Executive summary unavailable",
            "The scan record does not contain enough metadata or results to form a factual summary.",
        )

    _section_heading(
        "Findings summary",
        "A concise overview of detected security issues and recommended remediation. Detailed evidence is available in the Findings section.",
    )

    if findings is None:

        _render_empty_state(
            "Finding details unavailable",
            "The scan record did not include finding records.",
        )

    elif not findings:

        _render_empty_state(
            "No findings recorded",
            "The supplied scan record contains no finding records.",
        )

    else:

        _render_findings(findings)

    st.write("")

    st.markdown(
        '<div class="reports-download-note">'
        'PDF export libraries are not installed in the frontend environment. '
        'Download the standalone HTML report; it can be opened in a browser '
        'and printed to PDF.'
        '</div>',
        unsafe_allow_html=True,
    )

    report_html = _build_html_report(
        report_data,
        findings,
        severity_breakdown,
        vulnerability_count,
        summary,
    )

    scan_id = (
        _display(
            _report_value(
                report_data,
                "scan_id",
            )
        )
        or report_title
    )

    st.download_button(
        "Download HTML report",
        data=report_html,
        file_name=f"{_slugify(scan_id)}-report.html",
        mime="text/html",
        type="primary",
        use_container_width=True,
        key="download_security_assessment_report",
    )


def _render_empty_state(title, message):

    st.markdown(
        f'<div class="reports-empty">'
        f'<div class="reports-empty-title">{escape(title)}</div>'
        f'<div class="reports-empty-copy">{escape(message)}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )


if __name__ == "__main__":

    st.set_page_config(
        page_title="PromptShield AI | Reports",
        page_icon="P",
        layout="wide",
        initial_sidebar_state="collapsed",
    )

    render_reports()