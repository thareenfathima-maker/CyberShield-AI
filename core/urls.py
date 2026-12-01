from django.urls import path
from core.api_views import (
    health_check,
    run_tests_api,
    mystery_challenge_api,
)

urlpatterns = [
    path("health/", health_check, name="health_check"),
    path("run-tests/", run_tests_api, name="run_tests_api"),
    path(
        "mystery-challenge/",
        mystery_challenge_api,
        name="mystery_challenge_api",
    ),
]