"""NOVA ITHIKI - Erweiterte Beratungsschnittstelle V0.2."""

from copy import deepcopy

from nova_collaboration_v01 import assess_collaboration
from nova_semantic_review_v01 import assess_semantic


def assess_collaboration_v02(
    request_data,
    external_assessment,
    model_call=None
):
    original = assess_collaboration(
        deepcopy(request_data),
        deepcopy(external_assessment)
    )

    evaluation = original["assessment_report"]
    assessment = evaluation.get("assessment", {})
    validation = evaluation.get("validation", {})

    if (
        assessment.get("status") == "COMPLETED"
        and validation.get("additional_rules") == "PASSED"
    ):
        semantic = assess_semantic(
            deepcopy(request_data),
            deepcopy(assessment),
            model_call
        )
    else:
        semantic = {
            "status": "NOT_ASSESSED",
            "reason": "BASE_ASSESSMENT_INVALID",
            "review": None,
            "semantic_truth_verified": False
        }

    return {
        "interface_version": "0.2",
        "original_report": original,
        "semantic_review": semantic,
        "additional_review_required": (
            semantic["status"] != "PASS"
        ),
        "advisory_only": True,
        "action_authorized": False,
        "action_blocked": False
    }
