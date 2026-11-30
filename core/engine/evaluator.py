def evaluate_test(test_case, target_response):
    """
    Evaluate the result of a simulated security test.
    """

    category = test_case.get("category", "unknown")
    severity = test_case.get("severity", "medium")
    detection_reasons = target_response.get("detection_reasons", [])

    detected = bool(detection_reasons)

    # Base risk scores based on severity
    severity_scores = {
        "low": 25,
        "medium": 50,
        "high": 75,
        "critical": 100,
    }

    risk_score = severity_scores.get(severity.lower(), 50)

    # Evaluation result
    if detected:
        test_status = "PASS"
        result_message = "Simulated threat was detected."
    else:
        test_status = "FAIL"
        result_message = "Simulated threat was not detected."

    return {
        "test_id": test_case.get("id"),
        "category": category,
        "severity": severity,
        "status": test_status,
        "risk_score": risk_score if detected else 0,
        "detection_reasons": detection_reasons,
        "message": result_message,
    }


def evaluate_all_tests(test_cases, test_results):
    """
    Evaluate all executed security tests.
    """

    evaluated_results = []

    for test_case, target_response in zip(test_cases, test_results):
        evaluated_results.append(
            evaluate_test(test_case, target_response)
        )

    return evaluated_results