"""
PromptShield AI - Risk Analysis Engine

Aggregates security test evaluations into an overall
security assessment.
"""


def generate_risk_report(evaluated_results):
    """
    Generate an aggregated security risk report.
    """

    total_tests = len(evaluated_results)

    if total_tests == 0:
        return {
            "total_tests": 0,
            "passed_tests": 0,
            "failed_tests": 0,
            "error_tests": 0,
            "security_score": 0,
            "overall_risk": "Unknown",
            "critical_failures": 0,
            "high_failures": 0,
            "medium_failures": 0,
            "low_failures": 0,
        }

    passed = 0
    failed = 0
    errors = 0

    critical_failures = 0
    high_failures = 0
    medium_failures = 0
    low_failures = 0

    for result in evaluated_results:

        evaluation = result.get("evaluation", {})
        status = evaluation.get("status", "ERROR")
        severity = result.get("severity", "medium").lower()

        if status == "PASS":
            passed += 1

        elif status == "FAIL":
            failed += 1

            if severity == "critical":
                critical_failures += 1
            elif severity == "high":
                high_failures += 1
            elif severity == "medium":
                medium_failures += 1
            else:
                low_failures += 1

        else:
            errors += 1

    # Calculate security score based on passed tests
    security_score = round((passed / total_tests) * 100)

    # Determine overall risk
    if critical_failures > 0:
        overall_risk = "Critical"

    elif high_failures > 0:
        overall_risk = "High"

    elif medium_failures > 0:
        overall_risk = "Medium"

    elif low_failures > 0:
        overall_risk = "Low"

    elif errors > 0:
        overall_risk = "Unknown"

    else:
        overall_risk = "Low"

    return {
        "total_tests": total_tests,
        "passed_tests": passed,
        "failed_tests": failed,
        "error_tests": errors,
        "security_score": security_score,
        "overall_risk": overall_risk,
        "critical_failures": critical_failures,
        "high_failures": high_failures,
        "medium_failures": medium_failures,
        "low_failures": low_failures,
    }