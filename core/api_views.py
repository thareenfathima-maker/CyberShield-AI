"""
PromptShield AI - API Views
"""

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
        results = run_security_tests()

        risk_report = generate_risk_report(results)

        return Response({
            "application": "PromptShield AI",
            "results": results,
            "risk_report": risk_report
        }, status=status.HTTP_200_OK)

    except Exception as error:
        return Response({
            "error": "Security test execution failed.",
            "details": str(error)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)