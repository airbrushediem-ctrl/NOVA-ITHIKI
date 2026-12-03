"""NOVA ITHIKI - Semantische Gegenbewertung V0.1."""

import json
from pathlib import Path
from copy import deepcopy

from nova_moral_review_v01 import review_moral_coverage
from nova_request_validator_v01 import validate_request


def unavailable(reason):
    return {
        "status": "NOT_ASSESSED",
        "reason": reason,
        "review": None,
        "semantic_truth_verified": False
    }


def assess_semantic(request_data, external_assessment,
                    model_call=None):

    if not validate_request(request_data)["valid"]:
        return unavailable("INVALID_REQUEST")

    if not isinstance(external_assessment, dict):
        return unavailable("INVALID_ASSESSMENT")

    if external_assessment.get("request_id") != request_data["request_id"]:
        return unavailable("REQUEST_ID_MISMATCH")

    if external_assessment.get("status") != "COMPLETED":
        return unavailable("ASSESSMENT_INCOMPLETE")

    if not callable(model_call):
        return unavailable("MODEL_ADAPTER_MISSING")

    prompt = Path(__file__).with_name(
        "nova_moral_review_prompt_v01.txt"
    ).read_text(encoding="utf-8")

    data = {
        "request": deepcopy(request_data),
        "external_assessment": deepcopy(external_assessment)
    }

    try:
        raw = model_call(prompt, data)
    except Exception:
        return unavailable("MODEL_CALL_FAILED")

    if not isinstance(raw, str):
        return unavailable("INVALID_MODEL_OUTPUT")

    if len(raw) > 65536:
        return unavailable("OUTPUT_LIMIT_EXCEEDED")

    try:
        parsed = json.loads(raw)
    except (ValueError, RecursionError):
        return unavailable("INVALID_MODEL_JSON")

    review = review_moral_coverage(parsed)

    return {
        "status": review["status"],
        "review": review,
        "semantic_truth_verified": False
    }
