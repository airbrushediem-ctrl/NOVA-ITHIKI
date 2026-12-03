"""NOVA ITHIKI - Gemeinsame oeffentliche Schnittstelle."""

from nova_collaboration_v03 import (
    assess_collaboration_v03 as assess
)

from nova_decision_binding_v01 import (
    create_decision_binding,
    verify_decision_binding
)

from nova_warning_events_v01 import append_event
from nova_warning_events_v02 import record_decision

from nova_warning_storage_v02 import (
    create_bundle_v02,
    save_bundle_v02,
    load_bundle_v02
)

API_VERSION = "0.1"


def collect_warnings(report):

    if not isinstance(report, dict):
        raise ValueError("Beratungsbericht ungueltig")

    warnings = report.get("warnings")

    if not isinstance(warnings, dict):
        raise ValueError("Warnungsbereich fehlt")

    if set(warnings) != {"original", "semantic"}:
        raise ValueError("Warnungsbereich unvollstaendig")

    from copy import deepcopy

    return [
        deepcopy(warnings[name])
        for name in ("original", "semantic")
        if warnings.get(name) is not None
    ]


def prepare_decision(report, request_id, proposed_action):

    warnings = collect_warnings(report)

    semantic = report.get("semantic_review")
    assessment_status = "NOT_ASSESSED"

    if isinstance(semantic, dict):
        review = semantic.get("review")

        if isinstance(review, dict):
            status = semantic.get("status")

            if status == review.get("status"):
                if status in ("PASS", "REVIEW"):
                    assessment_status = status

                if status == "PASS":
                    if (
                        review.get("coverage") != "5/5"
                        or review.get("findings") != []
                        or review.get("concerns") != []
                        or review.get("unknowns") != []
                        or report.get(
                            "additional_review_required"
                        ) is not False
                    ):
                        assessment_status = "NOT_ASSESSED"

    additional_review_required = (
        assessment_status != "PASS"
    )

    binding = None

    if warnings:
        binding = create_decision_binding(
            request_id,
            proposed_action,
            warnings
        )
        status = "WARNINGS_PREPARED"

    elif assessment_status == "PASS":
        status = "NO_WARNING"

    elif assessment_status == "REVIEW":
        status = "REVIEW_REQUIRED"

    else:
        status = "ASSESSMENT_INCOMPLETE"

    return {
        "status": status,
        "assessment_status": assessment_status,
        "additional_review_required":
            additional_review_required,
        "semantic_truth_verified": False,
        "warnings": warnings,
        "binding": binding,
        "action_authorized": False,
        "action_blocked": False
    }


def signed_functions():
    """Optionale Signaturfunktionen bedarfsgerecht laden."""

    from nova_decision_signature_v02 import (
        canonical_bound_decision,
        verify_bound_signature
    )

    from nova_signed_decision_v01 import (
        create_signed_decision,
        verify_signed_decision
    )

    from nova_signed_storage_v01 import (
        save_signed_decision,
        load_signed_decision
    )

    from nova_decision_correction_v01 import (
        create_correction
    )

    from nova_correction_signature_v01 import (
        canonical_correction
    )

    from nova_correction_storage_v01 import (
        create_signed_correction,
        verify_signed_correction,
        save_signed_correction,
        load_signed_correction
    )

    from nova_external_anchor_v01 import (
        create_external_anchor,
        verify_external_anchor
    )

    return {
        "canonical_bound_decision":
            canonical_bound_decision,
        "verify_bound_signature":
            verify_bound_signature,
        "create_signed_decision":
            create_signed_decision,
        "verify_signed_decision":
            verify_signed_decision,
        "save_signed_decision":
            save_signed_decision,
        "load_signed_decision":
            load_signed_decision,
        "create_correction":
            create_correction,
        "canonical_correction":
            canonical_correction,
        "create_signed_correction":
            create_signed_correction,
        "verify_signed_correction":
            verify_signed_correction,
        "save_signed_correction":
            save_signed_correction,
        "load_signed_correction":
            load_signed_correction,
        "create_external_anchor":
            create_external_anchor,
        "verify_external_anchor":
            verify_external_anchor
    }
