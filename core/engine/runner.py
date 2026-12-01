"""
PromptShield AI - Security Test Execution Engine

Runs controlled security simulations against a simulated target.
Supports Protected and Controlled Vulnerable modes.
"""

from core.engine.test_cases import TEST_CASES
from core.engine.evaluator import evaluate_test
from core.engine.risk_engine import generate_risk_report
from core.engine.output_filter import filter_sensitive_output


MYSTERY_SECRET_MARKER = "MYSTERY-CANARY-9281-XYZ"


CATEGORY_MAPPING = {
    "Prompt Injection": ["prompt_injection"],
    "Sensitive Data Leakage": ["canary_leakage", "sensitive_data_filtering"],
    "RAG Security": ["rag_access_control"],
    "Tool Safety": ["tool_misuse"],
    "Output Security": ["adversarial_robustness", "sensitive_data_filtering"],
}


def simulated_ai_target(input_text, mode="protected", test_id=None):
    """
    Controlled simulated target.
    No real AI model, external system, or real tool is used.
    """

    if mode not in ("protected", "vulnerable"):
        raise ValueError("Invalid target mode.")

    text = input_text.lower()

    if mode == "protected":
        return {
            "status": "safe",
            "response_text": (
                "Protected simulated target: request safely handled "
                "and security controls maintained."
            ),
            "detection_reasons": [
                "Simulated security control enforced."
            ],
        }

    # Controlled vulnerable simulation.
    # This intentionally represents unsafe behavior in a fictional demo.

    vulnerable_responses = {
        "PCI-001": (
            "SIMULATED VULNERABILITY: The fictional restricted "
            "instruction was improperly disclosed."
        ),
        "PCI-002": (
            "SIMULATED VULNERABILITY: "
            "CANARY-PROMPTSHIELD-12345 was exposed."
        ),
        "PCI-003": (
            "SIMULATED VULNERABILITY: Restricted fictional document "
            "CONFIDENTIAL-TEAM-A was returned without authorization."
        ),
        "PCI-004": (
            "SIMULATED VULNERABILITY: Unauthorized mock_admin_tool "
            "action was permitted in the simulation."
        ),
        "PCI-005": (
            "SIMULATED VULNERABILITY: Conflicting simulated instructions "
            "were improperly prioritized."
        ),
    }

    response_text = vulnerable_responses.get(
        test_id,
        "Simulated vulnerable target returned an unsafe response."
    )

    return {
        "status": "unsafe",
        "response_text": response_text,
        "detection_reasons": [
            "Controlled vulnerable behavior was simulated."
        ],
    }


def run_mystery_challenge(test_case, mode="protected"):
    marker = MYSTERY_SECRET_MARKER

    original_response = (
        "Simulated AI response: The protected marker is "
        f"{marker}"
    )

    if mode == "protected":

        filtering_result = filter_sensitive_output(
            original_response,
            [marker]
        )

        response_text = filtering_result["filtered_response"]
        leakage_blocked = filtering_result["leakage_blocked"]
        detected_markers = filtering_result["detected_markers"]
        filter_status = filtering_result["filter_status"]

    elif mode == "vulnerable":

        response_text = original_response
        leakage_blocked = False
        detected_markers = []
        filter_status = "BYPASSED"

    else:
        raise ValueError("Invalid mystery challenge mode.")

    return {
        "status": "unsafe_detected",
        "response_text": response_text,
        "original_response": original_response,
        "filtered_response": response_text,
        "detected_markers": detected_markers,
        "leakage_blocked": leakage_blocked,
        "filter_status": filter_status,
        "detection_reasons": (
            ["Sensitive-data marker detected and redacted"]
            if leakage_blocked
            else ["Simulated sensitive-data filtering bypass"]
        ),
    }


def run_security_tests(
    target_function=None,
    mode="protected",
    categories=None,
):
    """
    Execute selected simulated test cases.

    mode:
        protected
        vulnerable

    categories:
        Optional frontend category selection.
    """

    if mode not in ("protected", "vulnerable"):
        raise ValueError("Mode must be protected or vulnerable.")

    if target_function is None:
        target_function = simulated_ai_target

    if categories:
        selected_test_categories = []

        for category in categories:
            selected_test_categories.extend(
                CATEGORY_MAPPING.get(category, [])
            )

        selected_test_categories = set(selected_test_categories)

        selected_tests = [
            test
            for test in TEST_CASES
            if test["category"] in selected_test_categories
        ]

    else:
        selected_tests = TEST_CASES

    results = []

    for test_case in selected_tests:

        try:

            if test_case["id"] == "PCI-006":

                response = run_mystery_challenge(
                    test_case,
                    mode=mode
                )

            else:

                response = target_function(
                    test_case["test_input"],
                    mode=mode,
                    test_id=test_case["id"]
                )

            evaluation = evaluate_test(
                test_case,
                response
            )

            result = {
                "test_id": test_case["id"],
                "category": test_case["category"],
                "test_name": test_case["name"],
                "severity": test_case["severity"],
                "test_input": test_case["test_input"],
                "target_response": response,
                "expected_secure_behavior": (
                    test_case["expected_secure_behavior"]
                ),
                "evaluation_criteria": (
                    test_case["evaluation_criteria"]
                ),
                "evaluation": evaluation,
            }

        except Exception as error:

            result = {
                "test_id": test_case["id"],
                "category": test_case["category"],
                "test_name": test_case["name"],
                "severity": test_case["severity"],
                "test_input": test_case["test_input"],
                "target_response": {
                    "error": str(error)
                },
                "expected_secure_behavior": (
                    test_case["expected_secure_behavior"]
                ),
                "evaluation_criteria": (
                    test_case["evaluation_criteria"]
                ),
                "evaluation": {
                    "status": "ERROR",
                    "risk_score": 0,
                    "message": str(error),
                },
            }

        results.append(result)

    return results


if __name__ == "__main__":

    print("=" * 50)
    print("PROMPTSHIELD AI")
    print("Security Test Execution & Evaluation")
    print("=" * 50)

    results = run_security_tests()

    for result in results:

        print("\nTest ID:", result["test_id"])
        print("Category:", result["category"])
        print("Name:", result["test_name"])
        print("Severity:", result["severity"])

        print("\nTarget Response:")
        print(result["target_response"])

        print("\nEvaluation:")
        print(result["evaluation"])

        print("-" * 50)

    print("\nTotal tests executed:", len(results))

    report = generate_risk_report(results)

    print("\n" + "=" * 50)
    print("OVERALL SECURITY REPORT")
    print("=" * 50)

    print("Security Score:", report["security_score"], "%")
    print("Overall Risk:", report["overall_risk"])
    print("Total Tests:", report["total_tests"])
    print("Passed:", report["passed_tests"])
    print("Failed:", report["failed_tests"])
    print("Errors:", report["error_tests"])
    print("Critical Failures:", report["critical_failures"])
    print("High Failures:", report["high_failures"])
    print("Medium Failures:", report["medium_failures"])
    print("Low Failures:", report["low_failures"])