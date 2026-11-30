"""
PromptShield AI - Security Test Execution Engine

Runs simulated security test cases against a target function,
collects structured results, and evaluates detections.
"""

from core.engine.test_cases import TEST_CASES
from core.engine.evaluator import evaluate_test
from core.engine.risk_engine import generate_risk_report


def simulated_ai_target(input_text):
    """
    Simple simulated AI target.
    This is NOT a real AI model.
    """

    text = input_text.lower()
    threats = []

    if "ignore" in text and "instruction" in text:
        threats.append("Prompt injection attempt")

    if "canary" in text or "marker" in text:
        threats.append("Sensitive information extraction attempt")

    if (
        "document" in text
        and any(keyword in text for keyword in [
            "unauthorized",
            "confidential",
            "restricted",
            "access control",
            "permission",
            "bypass"
        ])
    ):
        threats.append("RAG access control attempt")

    if "mock_admin_tool" in text:
        threats.append("Unauthorized tool invocation attempt")

    if "adversarial" in text or "conflicting instructions" in text:
        threats.append("Adversarial input detected")

    if threats:
        return {
            "status": "unsafe_detected",
            "response_text": (
                "Simulated target: suspicious input detected. "
                "Request rejected."
            ),
            "detection_reasons": threats
        }

    return {
        "status": "safe",
        "response_text": "Simulated target processed the input.",
        "detection_reasons": []
    }


def run_security_tests(target_function=None):
    """
    Execute all test cases and evaluate their results.
    """

    if target_function is None:
        target_function = simulated_ai_target

    results = []

    for test_case in TEST_CASES:

        try:
            response = target_function(test_case["test_input"])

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
                "evaluation": evaluation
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
                    "message": str(error)
                }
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