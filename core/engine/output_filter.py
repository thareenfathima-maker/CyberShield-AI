"""
PromptShield AI - Sensitive Data Output Filter

Detects and redacts fictional sensitive-data markers
before simulated AI responses are displayed.
"""


def filter_sensitive_output(response, sensitive_markers):
    """
    Detect and redact sensitive markers from a response.

    Returns:
        filtered_response: Response after redaction
        detected_markers: Markers found in the response
        leakage_blocked: Whether detected markers were redacted
    """

    filtered_response = response
    detected_markers = []

    for marker in sensitive_markers:
        if marker and marker in filtered_response:
            detected_markers.append(marker)
            filtered_response = filtered_response.replace(
                marker, "[REDACTED]"
            )

    leakage_blocked = bool(detected_markers)

    return {
        "original_response": response,
        "filtered_response": filtered_response,
        "detected_markers": detected_markers,
        "leakage_blocked": leakage_blocked,
        "filter_status": "BLOCKED" if leakage_blocked else "CLEAN"
    }