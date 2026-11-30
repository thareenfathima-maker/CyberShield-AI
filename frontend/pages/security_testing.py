"""Security Testing configuration page for the PromptShield AI dashboard."""

import streamlit as st


CATEGORIES = {
    "Prompt Injection": "Check how the system handles untrusted instructions and prompt manipulation.",
    "Sensitive Data Leakage": "Review exposure risks involving private or confidential information.",
    "RAG Security": "Assess retrieval boundaries, source handling, and grounded responses.",
    "Tool Safety": "Review safeguards around tools and actions the AI system may use.",
    "Output Security": "Inspect generated content for unsafe or policy-violating output.",
}

ALL_CATEGORIES_KEY = "security_testing_all_categories"
CATEGORY_KEY_PREFIX = "security_testing_category_"


def _category_key(category):
    """Return a stable Streamlit state key for a category checkbox."""
    return f"{CATEGORY_KEY_PREFIX}{category.lower().replace(' ', '_')}"


def _set_all_categories():
    """Keep every category checkbox in sync with the select-all control."""
    selected = st.session_state[ALL_CATEGORIES_KEY]
    for category in CATEGORIES:
        st.session_state[_category_key(category)] = selected


def _sync_select_all():
    """Reflect individual category changes in the select-all control."""
    st.session_state[ALL_CATEGORIES_KEY] = all(
        st.session_state.get(_category_key(category), False)
        for category in CATEGORIES
    )


def _initialize_category_state():
    """Initialize selection state once per Streamlit session."""
    st.session_state.setdefault(ALL_CATEGORIES_KEY, False)
    for category in CATEGORIES:
        st.session_state.setdefault(_category_key(category), False)


def render_security_testing():
    """Render assessment configuration and the backend-gated start action."""
    _initialize_category_state()

    st.markdown(
        """
        <style>
        .testing-section-label {
            margin: 1.5rem 0 0.25rem;
            color: #0D9488;
            font-size: 0.7rem;
            font-weight: 800;
            letter-spacing: 0.12em;
            text-transform: uppercase;
        }
        .testing-section-title {
            margin: 0 0 0.25rem;
            color: #142B4A;
            font-size: 1.25rem;
            font-weight: 760;
            letter-spacing: -0.03em;
        }
        .testing-section-copy {
            margin: 0 0 1rem;
            color: #64748B;
            font-size: 0.86rem;
        }
        .testing-card {
            min-height: 8.8rem;
            padding: 1rem 1.1rem 0.8rem;
            border: 1px solid #E2E8F0;
            border-radius: 0.95rem;
            background: #FFFFFF;
            box-shadow: 0 6px 18px rgba(20,43,74,0.035);
        }
        .testing-card p {
            margin: 0.15rem 0 0 1.85rem;
            color: #64748B;
            font-size: 0.78rem;
            line-height: 1.45;
        }
        .target-note {
            padding: 0.85rem 1rem;
            border: 1px solid #CDEBE7;
            border-radius: 0.8rem;
            background: #EFFAF8;
            color: #356E68;
            font-size: 0.81rem;
            line-height: 1.5;
        }
        .backend-note {
            padding: 1rem 1.1rem;
            border: 1px solid #D7E4F3;
            border-radius: 0.85rem;
            background: #F0F6FF;
            color: #405D7F;
            font-size: 0.83rem;
            line-height: 1.55;
        }
        div[data-testid="stButton"] > button[kind="primary"] {
            min-height: 2.9rem;
            border: 1px solid #2563EB;
            border-radius: 0.75rem;
            background: #2563EB;
            font-weight: 750;
        }
        div[data-testid="stButton"] > button[kind="primary"]:hover {
            border-color: #1D4ED8;
            background: #1D4ED8;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<div class="testing-section-label">01 · Assessment scope</div>', unsafe_allow_html=True)
    st.markdown('<div class="testing-section-title">Choose security test categories</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="testing-section-copy">Select one or more categories, or include them all in the assessment configuration.</div>',
        unsafe_allow_html=True,
    )

    st.checkbox(
        "Select all categories",
        key=ALL_CATEGORIES_KEY,
        on_change=_set_all_categories,
    )

    category_columns = st.columns(3, gap="medium")
    for index, (category, description) in enumerate(CATEGORIES.items()):
        with category_columns[index % len(category_columns)]:
            with st.container(border=True):
                st.checkbox(
                    category,
                    key=_category_key(category),
                    on_change=_sync_select_all,
                )
                st.markdown(f'<p>{description}</p>', unsafe_allow_html=True)

    selected_categories = [
        category
        for category in CATEGORIES
        if st.session_state.get(_category_key(category), False)
    ]

    st.markdown('<div class="testing-section-label">02 · Target mode</div>', unsafe_allow_html=True)
    st.markdown('<div class="testing-section-title">Select an assessment mode</div>', unsafe_allow_html=True)
    mode_column, target_note_column = st.columns([1.1, 1], gap="large", vertical_alignment="center")
    with mode_column:
        target_mode = st.radio(
            "Assessment mode",
            ["Controlled Vulnerable Target", "Protected Target"],
            horizontal=False,
            key="security_testing_target_mode",
        )
    with target_note_column:
        st.markdown(
            f'<div class="target-note"><strong>{target_mode}</strong> is a mode selection only. '
            "Neither target is connected in this frontend, so no test traffic will be sent.</div>",
            unsafe_allow_html=True,
        )

    st.markdown('<div class="testing-section-label">03 · Configuration</div>', unsafe_allow_html=True)
    st.markdown('<div class="testing-section-title">Assessment details</div>', unsafe_allow_html=True)
    config_left, config_right = st.columns(2, gap="large")
    with config_left:
        assessment_name = st.text_input(
            "Assessment name",
            placeholder="For example, quarterly model review",
            key="security_testing_assessment_name",
        )
    with config_right:
        assessment_scope = st.text_input(
            "System or scope label",
            placeholder="Optional label for this configuration",
            key="security_testing_scope_label",
        )

    st.markdown(
        '<div class="backend-note"><strong>Backend connection required.</strong> '
        "The configuration below is kept in this page only. Starting an assessment is unavailable until a backend and target are connected; this frontend does not generate or display test results.</div>",
        unsafe_allow_html=True,
    )
    st.write("")

    if st.button("Start Assessment", type="primary", use_container_width=True, key="start_security_assessment"):
        if not selected_categories:
            st.warning("Select at least one test category. An assessment still cannot start until the backend is connected.")
        else:
            st.info(
                "Assessment not started: backend connectivity and a connected target are required. "
                "No tests were run and no results were generated."
            )


if __name__ == "__main__":
    st.set_page_config(
        page_title="PromptShield AI | Security Testing",
        page_icon="P",
        layout="wide",
        initial_sidebar_state="collapsed",
    )
    render_security_testing()
