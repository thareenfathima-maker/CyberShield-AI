"""Human review queue for PromptShield AI findings."""

import streamlit as st


SEVERITIES = ("Critical", "High", "Medium", "Low", "Not provided")
REVIEW_DECISIONS = (
    "Confirmed",
    "Rejected",
    "Needs Further Investigation",
)
REVIEW_FILTER_STATUSES = ("Not reviewed", *REVIEW_DECISIONS)
SEVERITY_CLASSES = {
    "Critical": "critical",
    "High": "high",
    "Medium": "medium",
    "Low": "low",
}
DECISION_CLASSES = {
    "Confirmed": "confirmed",
    "Rejected": "rejected",
    "Needs Further Investigation": "investigate",
}
LOCAL_REVIEW_STATE_KEY = "promptshield_human_review_drafts"


def _render_styles():
    st.markdown(
        """
        <style>
        .review-heading {
            margin: 1.5rem 0 0.25rem;
            color: #142B4A;
            font-size: 1.27rem;
            font-weight: 780;
            letter-spacing: -0.03em;
        }
        .review-copy {
            margin: 0 0 1rem;
            color: #64748B;
            font-size: 0.85rem;
        }
        .review-connection {
            margin: 0 0 1rem;
            padding: 0.82rem 1rem;
            border: 1px solid #D8E5F3;
            border-radius: 0.8rem;
            background: #F0F6FF;
            color: #49627E;
            font-size: 0.82rem;
            line-height: 1.55;
        }
        .review-status-pill, .review-severity-pill {
            display: inline-block;
            padding: 0.3rem 0.68rem;
            border: 1px solid transparent;
            border-radius: 999px;
            font-size: 0.72rem;
            font-weight: 800;
            line-height: 1.3;
            white-space: nowrap;
        }
        .review-severity-critical { color: #9F1239; background: #FFF1F2; border-color: #FECDD3; }
        .review-severity-high { color: #B45309; background: #FFF7ED; border-color: #FED7AA; }
        .review-severity-medium { color: #854D0E; background: #FEFCE8; border-color: #FDE68A; }
        .review-severity-low { color: #0F766E; background: #F0FDFA; border-color: #99F6E4; }
        .review-severity-pending { color: #475569; background: #F1F5F9; border-color: #CBD5E1; }
        .review-state-pending { color: #475569; background: #F1F5F9; border-color: #CBD5E1; }
        .review-state-confirmed { color: #0F766E; background: #ECFDF5; border-color: #A7F3D0; }
        .review-state-rejected { color: #475569; background: #F1F5F9; border-color: #CBD5E1; }
        .review-state-investigate { color: #1D4ED8; background: #EFF6FF; border-color: #BFDBFE; }
        .review-field-label {
            margin: 0.6rem 0 0.18rem;
            color: #708198;
            font-size: 0.68rem;
            font-weight: 800;
            letter-spacing: 0.08em;
            text-transform: uppercase;
        }
        .review-empty {
            padding: 2.3rem 1.4rem;
            border: 1px dashed #C5D2E1;
            border-radius: 1.05rem;
            background: rgba(255,255,255,0.82);
            text-align: center;
        }
        .review-empty-title {
            color: #142B4A;
            font-size: 1.02rem;
            font-weight: 760;
        }
        .review-empty-copy {
            max-width: 650px;
            margin: 0.45rem auto 0;
            color: #64748B;
            font-size: 0.85rem;
            line-height: 1.6;
        }
        div[data-testid="stButton"] > button[kind="primary"] {
            border-radius: 0.72rem;
            background: #2563EB;
            border-color: #2563EB;
            font-weight: 720;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def _field(label, value):
    """Render backend-provided field values as text, not HTML."""
    st.markdown(f'<div class="review-field-label">{label}</div>', unsafe_allow_html=True)
    st.text(str(value) if value not in (None, "") else "Not provided")


def _canonical_review_status(value):
    if not value:
        return "Not reviewed"
    text = str(value).strip().replace("_", " ").casefold()
    for status in REVIEW_DECISIONS:
        if text == status.casefold():
            return status
    if text in {"pending", "pending review", "not reviewed", "awaiting review"}:
        return "Not reviewed"
    return "Not reviewed"


def _finding_review_status(finding, local_review):
    saved_status = local_review.get("review_status")
    backend_status = (
        finding.get("review_status")
        or finding.get("human_review_status")
        or finding.get("status")
    )
    return _canonical_review_status(saved_status or backend_status)


def _finding_severity(finding):
    severity = str(finding.get("severity", "")).strip().title()
    return severity if severity in SEVERITY_CLASSES else "Not provided"


def _render_badge(label, pill_class, variant_class):
    st.markdown(
        f'<span class="{pill_class} {variant_class}">{label}</span>',
        unsafe_allow_html=True,
    )


def _record_key(finding, index):
    identifier = finding.get("finding_id")
    if identifier is None:
        identifier = finding.get("id")
    return str(identifier) if identifier is not None else f"queue-row-{index}"


def _store_local_review(record_key, decision, notes):
    drafts = dict(st.session_state.get(LOCAL_REVIEW_STATE_KEY, {}))
    drafts[record_key] = {
        "review_status": decision,
        "investigator_notes": notes,
    }
    st.session_state[LOCAL_REVIEW_STATE_KEY] = drafts


def _render_finding(finding, index, backend_connected, submit_review):
    drafts = st.session_state.get(LOCAL_REVIEW_STATE_KEY, {})
    record_key = _record_key(finding, index)
    local_review = drafts.get(record_key, {})
    current_status = _finding_review_status(finding, local_review)
    severity = _finding_severity(finding)
    severity_class = SEVERITY_CLASSES.get(severity, "pending")
    status_class = DECISION_CLASSES.get(current_status, "pending")

    with st.container(border=True):
        title_column, status_column = st.columns([3.2, 1.2], vertical_alignment="center")
        with title_column:
            _field("Finding", finding.get("title") or finding.get("finding_title"))
        with status_column:
            st.markdown('<div class="review-field-label">Review status</div>', unsafe_allow_html=True)
            _render_badge(current_status, "review-status-pill", f"review-state-{status_class}")

        severity_column, category_column, component_column, date_column = st.columns(4, gap="medium")
        with severity_column:
            st.markdown('<div class="review-field-label">Severity</div>', unsafe_allow_html=True)
            _render_badge(severity, "review-severity-pill", f"review-severity-{severity_class}")
        with category_column:
            _field("Category", finding.get("vulnerability_category") or finding.get("category"))
        with component_column:
            _field("Affected component", finding.get("affected_component") or finding.get("component"))
        with date_column:
            _field("Detected date", finding.get("detected_date") or finding.get("detected_at"))

        _field("Evidence", finding.get("evidence"))

        st.divider()
        decision_key = f"human_review_decision_{record_key}"
        note_key = f"human_review_notes_{record_key}"
        decision_options = ["Select a review outcome", *REVIEW_DECISIONS]
        existing_decision = local_review.get("review_status") or _finding_review_status(finding, {})
        canonical_decision = _canonical_review_status(existing_decision)
        initial_decision = canonical_decision if canonical_decision in REVIEW_DECISIONS else decision_options[0]
        st.session_state.setdefault(decision_key, initial_decision)
        st.session_state.setdefault(
            note_key,
            local_review.get("investigator_notes") or finding.get("investigator_notes") or "",
        )
        decision_column, notes_column = st.columns([1, 2], gap="large")
        with decision_column:
            decision = st.selectbox(
                "Investigator decision",
                decision_options,
                key=decision_key,
            )
        with notes_column:
            notes = st.text_area(
                "Investigator notes",
                placeholder="Add context for this review decision",
                height=92,
                key=note_key,
            )

        if st.button(
            "Save review",
            type="primary",
            key=f"save_human_review_{record_key}",
        ):
            if decision == decision_options[0]:
                st.warning("Choose a review outcome before saving.")
            elif backend_connected and callable(submit_review):
                finding_id = finding.get("finding_id")
                if finding_id is None:
                    finding_id = finding.get("id")
                if finding_id is None:
                    _store_local_review(record_key, decision, notes)
                    st.warning(
                        "This record has no finding ID, so the review could not be sent to the backend. "
                        "A session-only draft was kept."
                    )
                else:
                    try:
                        result = submit_review(
                            finding_id,
                            {
                                "review_status": decision,
                                "investigator_notes": notes,
                            },
                        )
                        if result is False:
                            _store_local_review(record_key, decision, notes)
                            st.error("The review service did not save this decision. A session-only draft was kept.")
                        else:
                            _store_local_review(record_key, decision, notes)
                            st.success("Review decision submitted.")
                    except Exception as error:  # Keep an unsuccessful request visible and recoverable.
                        _store_local_review(record_key, decision, notes)
                        st.error(f"Could not submit the review: {error}. A session-only draft was kept.")
            else:
                _store_local_review(record_key, decision, notes)
                if backend_connected:
                    st.info(
                        "Saved for this session only. The review submission API is not configured, "
                        "so this decision and its notes have not been submitted or persisted."
                    )
                else:
                    st.info(
                        "Saved for this session only. The review backend is not connected, "
                        "so this decision and its notes have not been submitted or persisted."
                    )


def render_human_review(findings=None, submit_review=None, backend_connected=False):
    """Render a review queue using backend records when supplied.

    ``findings`` is expected to be the backend's review queue as a list of mappings.
    ``submit_review`` is an optional adapter accepting ``(finding_id, payload)``;
    the payload contains ``review_status`` and ``investigator_notes``. This keeps
    the page compatible with a future API client without assuming one exists today.
    """
    _render_styles()
    st.markdown('<div class="review-heading">Human review queue</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="review-copy">Review evidence, record an outcome, and leave investigator context.</div>',
        unsafe_allow_html=True,
    )

    if backend_connected and callable(submit_review):
        connection_message = "<strong>Backend connected.</strong> Review records and decisions use the connected service."
    elif backend_connected:
        connection_message = (
            "<strong>Findings source connected.</strong> Review records are available, but no review submission adapter is configured. "
            "Decisions will remain session-only drafts."
        )
    else:
        connection_message = (
            "<strong>Backend not connected.</strong> The queue cannot load or submit decisions. "
            "Any saved review below is a session-only draft."
        )
    st.markdown(
        f'<div class="review-connection">{connection_message}</div>',
        unsafe_allow_html=True,
    )

    filters = st.columns(2, gap="medium")
    with filters[0]:
        selected_severity = st.selectbox(
            "Filter by severity",
            ["All severities", *SEVERITIES],
            key="human_review_severity_filter",
        )
    with filters[1]:
        selected_status = st.selectbox(
            "Filter by review status",
            ["All statuses", *REVIEW_FILTER_STATUSES],
            key="human_review_status_filter",
        )

    if findings is None:
        _render_empty_state(
            "Review queue is unavailable",
            "Connect the findings and review services to load records that need investigator attention. No sample findings are shown.",
        )
        return

    if not findings:
        title = "No findings need review" if backend_connected else "No review records available"
        message = (
            "The connected review queue currently has no records."
            if backend_connected
            else "No backend records are loaded, so the queue is empty."
        )
        _render_empty_state(title, message)
        return

    visible_findings = []
    for index, finding in enumerate(findings):
        record_key = _record_key(finding, index)
        local_review = st.session_state.get(LOCAL_REVIEW_STATE_KEY, {}).get(record_key, {})
        severity = _finding_severity(finding)
        status = _finding_review_status(finding, local_review)
        if selected_severity != "All severities" and severity != selected_severity:
            continue
        if selected_status != "All statuses" and status != selected_status:
            continue
        visible_findings.append((index, finding))

    if not visible_findings:
        _render_empty_state("No findings match these filters", "Adjust the severity or review status filters to see other records.")
        return

    st.caption(f"{len(visible_findings)} review record(s) match the selected filters.")
    for index, finding in visible_findings:
        _render_finding(finding, index, backend_connected, submit_review)


def _render_empty_state(title, message):
    st.markdown(
        f'<div class="review-empty"><div class="review-empty-title">{title}</div>'
        f'<div class="review-empty-copy">{message}</div></div>',
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    st.set_page_config(
        page_title="PromptShield AI | Human Review",
        page_icon="P",
        layout="wide",
        initial_sidebar_state="collapsed",
    )
    render_human_review()
