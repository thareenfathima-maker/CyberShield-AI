import requests

API_BASE_URL = "http://10.150.179.252:8000/api"


def check_backend():
    try:
        response = requests.get(
            f"{API_BASE_URL}/health/",
            timeout=5,
        )
        response.raise_for_status()
        return response.json()
    except requests.RequestException:
        return None


def run_security_tests(
    mode="protected",
    categories=None,
    assessment_name="",
    scope_label="",
):
    try:
        payload = {
            "mode": mode,
            "categories": categories or [],
            "assessment_name": assessment_name,
            "scope_label": scope_label,
        }

        response = requests.post(
            f"{API_BASE_URL}/run-tests/",
            json=payload,
            timeout=60,
        )

        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        return {
            "error": str(error)
        }


def run_mystery_challenge(mode="protected"):
    try:
        response = requests.post(
            f"{API_BASE_URL}/mystery-challenge/",
            json={"mode": mode},
            timeout=30,
        )

        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        return {
            "error": str(error)
        }