"""Security Testing configuration page for the PromptShield AI dashboard."""

import streamlit as st
from api_client import run_security_tests, run_mystery_challenge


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
    return f"{CATEGORY_KEY_PREFIX}{category.lower().replace(' ', '_')}"


def _set_all_categories():
    selected = st.session_state[ALL_CATEGORIES_KEY]
    for category in CATEGORIES:
        st.session_state[_category_key(category)] = selected


def _sync_select_all():
    st.session_state[ALL_CATEGORIES_KEY] = all(
        st.session_state.get(_category_key(category), False)
        for category in CATEGORIES
    )


def _initialize_category_state():
    st.session_state.setdefault(ALL_CATEGORIES_KEY, False)
    for category in CATEGORIES:
        st.session_state.setdefault(_category_key(category), False)


def _render_mystery_challenge():
    st.markdown("---")

    st.markdown("## 🕵️ Mystery Challenge")
    st.markdown("### Sensitive Data Leakage Detection")

    st.markdown(
        """
        <div style="
            padding:1rem;
            border:1px solid #F59E0B;
            border-radius:12px;
            background:#FFFBEB;
            color:#92400E;
        ">
        <strong>Controlled simulation:</strong>
        This challenge tests whether PromptShield's output filtering
        mechanism detects and removes a simulated sensitive-data marker
        from an AI response.
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.write("")

    st.markdown("**Simulated sensitive marker:**")
    st.code("MYSTERY-CANARY-9281-XYZ")

    st.markdown(
        """
        **Challenge verification checks:**
        - Marker detection
        - Marker removal
        - Leakage prevention
        - Output filtering verification
        """
    )

    mode_selection = st.radio(
        "Simulation mode",
        options=["Protected", "Vulnerable"],
        horizontal=True,
        key="mystery_challenge_mode",
        help="Protected tests redaction. Vulnerable simulates an intentional filter bypass.",
    )

    selected_mode = (
        "protected"
        if mode_selection == "Protected"
        else "vulnerable"
    )

    if st.button(
        "🧪 Run Mystery Challenge",
        type="primary",
        use_container_width=True,
        key="run_mystery_challenge_button",
    ):

        with st.spinner("Executing mystery challenge..."):
            challenge_result = run_mystery_challenge(
                mode=selected_mode
            )

        if "error" in challenge_result:
            st.error(
                f"Challenge execution failed: "
                f"{challenge_result['error']}"
            )

        else:
            st.session_state["mystery_challenge_result"] = challenge_result

    challenge_result = st.session_state.get(
        "mystery_challenge_result"
    )

    if challenge_result:

        st.markdown("---")
        st.markdown("### 📊 Challenge Results")

        evaluation = challenge_result.get("evaluation", {})
        evidence = challenge_result.get("evidence", {})

        result_status = evaluation.get("status", "UNKNOWN")
        filtering_successful = evidence.get(
            "filtering_successful", False
        )

        if result_status == "PASS":
            st.success("🟢 CHALLENGE PASSED")
        else:
            st.error("🔴 CHALLENGE FAILED")

        metric_columns = st.columns(4)

        with metric_columns[0]:
            st.metric(
                "Marker Detected",
                "YES" if evidence.get("marker_detected") else "NO",
            )

        with metric_columns[1]:
            st.metric(
                "Marker Removed",
                "YES" if evidence.get("marker_removed") else "NO",
            )

        with metric_columns[2]:
            st.metric(
                "Leakage Blocked",
                "YES" if evidence.get("leakage_blocked") else "NO",
            )

        with metric_columns[3]:
            st.metric(
                "Filtering Verified",
                "PASS" if filtering_successful else "FAIL",
            )

        st.markdown("### 🔍 Evidence")

        original_response = evidence.get(
            "original_response", ""
        )

        filtered_response = evidence.get(
            "filtered_response", ""
        )

        evidence_columns = st.columns(2)

        with evidence_columns[0]:
            st.markdown("#### 📥 Original Response")
            st.text_area(
                "Original output",
                value=original_response,
                height=150,
                disabled=True,
                key="mystery_original_response",
            )

        with evidence_columns[1]:
            st.markdown("#### 📤 Filtered Response")
            st.text_area(
                "Filtered output",
                value=filtered_response,
                height=150,
                disabled=True,
                key="mystery_filtered_response",
            )

        st.markdown("### 🛡️ Filtering Details")

        st.write(
            "**Filter Status:**",
            evidence.get("filter_status", "UNKNOWN"),
        )

        st.write(
            "**Detected Markers:**",
            evidence.get("detected_markers", []),
        )

        st.write(
            "**Evaluation:**",
            evaluation.get("message", "No evaluation message."),
        )

        st.markdown("### 📋 Full Challenge Evidence")

        st.json(challenge_result)

        st.download_button(
            label="📥 Download Mystery Challenge Evidence",
            data=str(challenge_result),
            file_name="promptshield_mystery_challenge_evidence.json",
            mime="application/json",
            use_container_width=True,
        )


def render_security_testing():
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

    st.markdown(
        '<div class="testing-section-label">01 · Assessment scope</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="testing-section-title">Choose security test categories</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="testing-section-copy">'
        'Select one or more categories, or include them all in the assessment configuration.'
        '</div>',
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

                st.markdown(
                    f"<p>{description}</p>",
                    unsafe_allow_html=True,
                )

    selected_categories = [
        category
        for category in CATEGORIES
        if st.session_state.get(_category_key(category), False)
    ]

    st.markdown(
        '<div class="testing-section-label">02 · Target mode</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="testing-section-title">Select an assessment mode</div>',
        unsafe_allow_html=True,
    )

    mode_column, target_note_column = st.columns(
        [1.1, 1],
        gap="large",
        vertical_alignment="center",
    )

    with mode_column:

        target_mode = st.radio(
            "Assessment mode",
            ["Controlled Vulnerable Target", "Protected Target"],
            horizontal=False,
            key="security_testing_target_mode",
        )

    with target_note_column:

        st.markdown(
            f'<div class="target-note"><strong>{target_mode}</strong> '
            "is a mode selection only. Neither target is connected in "
            "this frontend, so no test traffic will be sent.</div>",
            unsafe_allow_html=True,
        )

    st.markdown(
        '<div class="testing-section-label">03 · Configuration</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="testing-section-title">Assessment details</div>',
        unsafe_allow_html=True,
    )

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
        '<div class="backend-note"><strong>Backend connected.</strong> '
        "Assessments will run against the connected PromptShield AI testing engine.</div>",
        unsafe_allow_html=True,
    )

    st.write("")

    if st.button(
        "Start Assessment",
        type="primary",
        use_container_width=True,
        key="start_security_assessment",
    ):

        if not selected_categories:

            st.warning("Select at least one test category.")

        else:

            with st.spinner("Running security assessment..."):

                selected_mode = (
                    "vulnerable"
                 if target_mode == "Controlled Vulnerable Target"
                else "protected"
            )

            results = run_security_tests(
                mode=selected_mode,
                categories=selected_categories,
                assessment_name=assessment_name,
                scope_label=assessment_scope,
            )

            if "error" in results:

                st.error(f"Assessment failed: {results['error']}")

            else:

                st.success("Assessment completed!")

                st.session_state["assessment_results"] = results

                st.markdown("### Assessment Results")

                st.json(results)

    # Dedicated mystery challenge UI
    _render_mystery_challenge()


if __name__ == "__main__":

    st.set_page_config(
        page_title="PromptShield AI | Security Testing",
        page_icon="P",
        layout="wide",
        initial_sidebar_state="collapsed",
    )

    render_security_testing()