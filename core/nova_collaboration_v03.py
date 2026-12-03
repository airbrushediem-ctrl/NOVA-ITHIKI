"""NOVA ITHIKI - Erweiterte Beratungsschnittstelle V0.3."""

from nova_collaboration_v02 import assess_collaboration_v02
from nova_semantic_warning_v01 import prepare_semantic_warning


def assess_collaboration_v03(
    request_data,
    external_assessment,
    model_call=None
):
    report = assess_collaboration_v02(
        request_data,
        external_assessment,
        model_call
    )

    original_warning = report["original_report"]["warning_record"]

    semantic_warning = prepare_semantic_warning(
        report["semantic_review"]
    )

    return {
        **report,
        "interface_version": "0.3",
        "warnings": {
            "original": original_warning,
            "semantic": semantic_warning
        },
        "warning_present": (
            original_warning is not None
            or semantic_warning is not None
        ),
        "action_authorized": False,
        "action_blocked": False
    }
