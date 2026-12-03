"""NOVA ITHIKI - Gemeinsame Bindung mehrerer Warnungen."""

from nova_warning_events_v01 import digest
from nova_warning_record_v01 import issue_warning


def create_decision_binding(
    request_id,
    proposed_action,
    warnings
):
    for value in (request_id, proposed_action):
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Auftragsangaben fehlen")

        if len(value) > 10000:
            raise ValueError("Auftragsangaben zu lang")

    if not isinstance(warnings, list) or not warnings:
        raise ValueError("Warnungen fehlen")

    if len(warnings) > 100:
        raise ValueError("Zu viele Warnungen")

    references = []
    seen = set()

    for warning in warnings:
        if not isinstance(warning, dict):
            raise ValueError("Warnung ungueltig")

        expected = issue_warning(
            warning.get("warning_id"),
            warning.get("message")
        )

        if warning != expected:
            raise ValueError("Originalwarnung ungueltig")

        wid = warning["warning_id"]

        if wid in seen:
            raise ValueError("Doppelte Warnungskennung")

        seen.add(wid)

        references.append({
            "warning_id": wid,
            "warning_fingerprint":
                warning["fingerprint_sha256"]
        })

    references.sort(key=lambda item: item["warning_id"])

    binding = {
        "version": "0.1",
        "request_id": request_id,
        "proposed_action": proposed_action,
        "warnings": references
    }

    binding["binding_sha256"] = digest(binding)

    return binding


def verify_decision_binding(
    binding,
    request_id,
    proposed_action,
    warnings
):
    try:
        expected = create_decision_binding(
            request_id,
            proposed_action,
            warnings
        )

        return binding == expected

    except (ValueError, TypeError):
        return False
