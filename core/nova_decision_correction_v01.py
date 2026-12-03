"""NOVA ITHIKI - Nachvollziehbare Entscheidungskorrektur."""

from copy import deepcopy
from datetime import datetime, timezone
from uuid import uuid4

from nova_warning_events_v01 import digest
from nova_signed_decision_v01 import verify_signed_decision

DECISIONS = {
    "proceed_despite_warning",
    "reconsider",
    "abandon",
    "request_clarification"
}


def create_correction(
    original,
    new_decision,
    actor_reference,
    reason
):
    report = verify_signed_decision(original)

    if not report["signature_valid"]:
        raise ValueError("Originalnachweis ungueltig")

    if new_decision not in DECISIONS:
        raise ValueError("Entscheidung ungueltig")

    for value in (actor_reference, reason):
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Korrekturangaben fehlen")

        if len(value) > 10000:
            raise ValueError("Korrekturangaben zu lang")

    details = original["events"][-1]["details"]

    if actor_reference != details["actor_reference"]:
        raise ValueError("Abweichende Personenreferenz")

    if new_decision == details["decision"]:
        raise ValueError("Keine Entscheidungsaenderung")

    correction = {
        "format_version": "0.1",
        "event_type": "DECISION_CORRECTION",
        "correction_id": uuid4().hex,
        "original_sha256": digest(original),
        "original_decision_id": details["decision_id"],
        "binding_sha256":
            original["binding"]["binding_sha256"],
        "previous_decision": details["decision"],
        "new_decision": new_decision,
        "actor_reference": actor_reference,
        "reason": reason,
        "recorded_at":
            datetime.now(timezone.utc).isoformat(),
        "authentication": "NOT_VERIFIED",
        "action_authorized": False,
        "action_blocked": False,
        "execution_verified": False
    }

    correction["correction_sha256"] = digest(correction)

    return correction


def verify_correction(original, correction):

    try:
        if not isinstance(correction, dict):
            return False

        report = verify_signed_decision(original)

        if not report["signature_valid"]:
            return False

        payload = deepcopy(correction)
        fingerprint = payload.pop("correction_sha256")

        if digest(payload) != fingerprint:
            return False

        expected = create_correction(
            original,
            correction["new_decision"],
            correction["actor_reference"],
            correction["reason"]
        )

        timestamp = datetime.fromisoformat(
            correction["recorded_at"]
        )

        if timestamp.utcoffset() is None:
            return False

        cid = correction["correction_id"]

        if uuid4 is None or not isinstance(cid, str):
            return False

        if len(cid) != 32:
            return False

        if any(c not in "0123456789abcdef" for c in cid):
            return False

        expected["recorded_at"] = correction["recorded_at"]
        expected["correction_id"] = cid
        expected.pop("correction_sha256")

        return expected == payload

    except (ValueError, TypeError, KeyError, AttributeError):
        return False
