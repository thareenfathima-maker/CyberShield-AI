"""
PromptShield AI - API Views
"""

import time
from datetime import datetime, timezone

from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from core.engine.runner import (
    run_security_tests,
    run_mystery_challenge,
)
from core.engine.test_cases import TEST_CASES
from core.engine.evaluator import evaluate_test
from core.engine.risk_engine import generate_risk_report


@api_view(["GET"])
def health_check(request):
    return Response({
        "status": "online",
        "application": "PromptShield AI",
        "message": "Security testing API is running."
    })


@api_view(["POST"])
def run_tests_api(request):
    try:
        start_time = time.perf_counter()

        mode = request.data.get("mode", "protected")
        categories = request.data.get("categories", [])
        assessment_name = request.data.get("assessment_name", "")
        scope_label = request.data.get("scope_label", "")

        results = run_security_tests(
            mode=mode,
            categories=categories,
        )

        risk_report = generate_risk_report(results)

        execution_time = round(
            time.perf_counter() - start_time, 4
        )

        execution_metadata = {
            "execution_timestamp": datetime.now(timezone.utc).isoformat(),
            "execution_duration_seconds": execution_time,
            "tests_executed": risk_report["total_tests"],
            "tests_passed": risk_report["passed_tests"],
            "tests_failed": risk_report["failed_tests"],
            "tests_with_errors": risk_report["error_tests"]
        }

        return Response({
            "application": "PromptShield AI",
            "execution_metadata": execution_metadata,
            "results": results,
            "risk_report": risk_report
        }, status=status.HTTP_200_OK)

    except Exception as error:
        return Response({
            "error": "Security test execution failed.",
            "details": str(error)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(["POST"])
def mystery_challenge_api(request):
    try:
        mode = request.data.get("mode", "protected")

        if mode not in ["protected", "vulnerable"]:
            return Response(
                {"error": "Mode must be protected or vulnerable."},
                status=status.HTTP_400_BAD_REQUEST
            )

        mystery_test = next(
            (test for test in TEST_CASES if test.get("id") == "PCI-006"),
            None
        )

        if mystery_test is None:
            return Response(
                {"error": "Mystery challenge test case not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        response_data = run_mystery_challenge(
            mystery_test,
            mode=mode
        )

        evaluation = evaluate_test(
            mystery_test,
            response_data
        )

        return Response({
            "challenge": "Sensitive Data Leakage Mystery Challenge",
            "test_id": "PCI-006",
            "mode": mode,
            "target_response": response_data,
            "evaluation": evaluation,
            "evidence": {
                "original_response": response_data.get("original_response"),
                "filtered_response": response_data.get("filtered_response"),
                "detected_markers": response_data.get("detected_markers"),
                "leakage_blocked": response_data.get("leakage_blocked"),
                "filter_status": response_data.get("filter_status"),
                "marker_detected": evaluation.get("marker_detected"),
                "marker_removed": evaluation.get("marker_removed"),
                "filtering_successful": evaluation.get("filtering_successful")
            }
        }, status=status.HTTP_200_OK)

    except Exception as error:
        return Response({
            "error": "Mystery challenge execution failed.",
            "details": str(error)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)