"""
PromptShield AI - API Views
"""

import time
from datetime import datetime, timezone

from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from core.engine.runner import run_security_tests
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

        results = run_security_tests()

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