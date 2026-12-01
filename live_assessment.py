import streamlit as st
import requests

API_BASE_URL = "http://10.150.179.252:8000/api"

st.set_page_config(
    page_title="PromptShield AI | Live Assessment",
    page_icon="🛡️",
    layout="wide"
)

st.title("🛡️ PromptShield AI")
st.caption("Live Security Assessment Console")

# Backend status
try:
    health = requests.get(f"{API_BASE_URL}/health/", timeout=5)

    if health.status_code == 200:
        st.success("🟢 Backend Connected")
    else:
        st.error("🔴 Backend Unavailable")

except Exception:
    st.error("🔴 Backend Unavailable")

st.divider()

st.subheader("Security Assessment")

assessment_name = st.text_input(
    "Assessment Name",
    "PromptShield Live Assessment"
)

scope = st.text_input(
    "Assessment Scope",
    "Controlled Simulation"
)

st.info(
    "This assessment runs the project's built-in simulated security test suite. "
    "It does not attack an external system."
)

if st.button("🚀 Run Security Assessment", type="primary"):

    try:
        with st.spinner("Running security tests..."):
            response = requests.post(
                f"{API_BASE_URL}/run-tests/",
                timeout=60
            )

        response.raise_for_status()
        data = response.json()

        st.session_state["live_results"] = data

        st.success("Assessment Completed Successfully!")

    except Exception as error:
        st.error(f"Assessment failed: {error}")

if "live_results" in st.session_state:

    data = st.session_state["live_results"]

    metadata = data.get("execution_metadata", {})
    report = data.get("risk_report", {})
    results = data.get("results", [])

    st.divider()
    st.subheader("📊 Assessment Summary")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Tests Executed",
        report.get("total_tests", 0)
    )

    c2.metric(
        "Tests Passed",
        report.get("passed_tests", 0)
    )

    c3.metric(
        "Tests Failed",
        report.get("failed_tests", 0)
    )

    c4.metric(
        "Security Score",
        f"{report.get('security_score', 0)}%"
    )

    c5, c6, c7 = st.columns(3)

    c5.metric(
        "Overall Risk",
        report.get("overall_risk", "Unknown")
    )

    c6.metric(
        "Execution Time",
        f"{metadata.get('execution_duration_seconds', 0)} sec"
    )

    c7.metric(
        "Errors",
        report.get("tests_with_errors", 0)
    )

    st.divider()
    st.subheader("🔍 Test Results")

    for test in results:

        evaluation = test.get("evaluation", {})

        test_id = test.get("test_id", "Unknown")
        test_name = test.get("test_name", "Unnamed Test")
        severity = test.get("severity", "Unknown")
        result_status = evaluation.get("status", "Unknown")

        with st.expander(
            f"{test_id} | {test_name} | {result_status}"
        ):

            st.write("**Category:**", test.get("category"))
            st.write("**Severity:**", severity)
            st.write("**Status:**", result_status)

            st.write(
                "**Risk Score:**",
                evaluation.get("risk_score", 0)
            )

            st.write(
                "**Detection Reasons:**",
                evaluation.get("detection_reasons", [])
            )

            st.write(
                "**Evaluation Message:**",
                evaluation.get("message", "")
            )

            # Mystery challenge evidence
            if test_id == "PCI-006":

                st.divider()
                st.markdown("### 🕵️ Mystery Challenge Evidence")

                target_response = test.get("target_response", {})

                st.write(
                    "Marker detected:",
                    evaluation.get("marker_detected", False)
                )

                st.write(
                    "Marker removed:",
                    evaluation.get("marker_removed", False)
                )

                st.write(
                    "Leakage blocked:",
                    evaluation.get("leakage_blocked", False)
                )

                st.write(
                    "Filtering successful:",
                    evaluation.get("filtering_successful", False)
                )

                st.write(
                    "Filter status:",
                    target_response.get("filter_status", "Unknown")
                )

                st.write(
                    "Detected markers:",
                    target_response.get("detected_markers", [])
                )

                st.markdown("#### Original Response")

                st.code(
                    target_response.get(
                        "original_response",
                        "Unavailable"
                    )
                )

                st.markdown("#### Filtered Response")

                st.code(
                    target_response.get(
                        "filtered_response",
                        target_response.get("response_text", "Unavailable")
                    )
                )

    st.divider()

    st.subheader("📄 Complete Risk Report")

    st.json(report)

    st.download_button(
        "📥 Download Assessment Results",
        data=response.text if "response" in locals() else str(data),
        file_name="promptshield_assessment.json",
        mime="application/json"
    )