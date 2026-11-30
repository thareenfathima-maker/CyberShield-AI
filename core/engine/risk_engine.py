"""
PromptShield AI - Risk Analysis Engine

Aggregates security test evaluations into a severity-weighted
security assessment.
"""


def generate_risk_report(evaluated_results):

    total_tests = len(evaluated_results)

    severity_weights = {
        "critical": 4,
        "high": 3,
        "medium": 2,
        "low": 1
    }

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

    total_weight = 0
    failed_weight = 0

    for result in evaluated_results:

        evaluation = result.get("evaluation", {})

        status = evaluation.get("status", "ERROR")

        severity = result.get("severity", "medium").lower()

        weight = severity_weights.get(severity, 2)

        total_weight += weight

        if status == "PASS":
            passed += 1

        elif status == "FAIL":
            failed += 1
            failed_weight += weight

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
            failed_weight += weight

    # Severity-weighted security score
    if total_weight > 0:
        security_score = round(
            ((total_weight - failed_weight) / total_weight) * 100
        )
    else:
        security_score = 0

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