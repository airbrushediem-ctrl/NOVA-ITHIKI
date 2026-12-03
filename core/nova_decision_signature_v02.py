"""NOVA ITHIKI - Gemeinsame Entscheidungssignatur V0.2."""

import json

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PublicKey
)

from nova_warning_events_v02 import verify_v02
from nova_decision_binding_v01 import verify_decision_binding


def canonical_bound_decision(events, binding, warnings):

    if not verify_v02(events) or len(events) != 4:
        raise ValueError("Entscheidungskette ungueltig")

    event = events[-1]
    details = event["details"]

    if not verify_decision_binding(
        binding,
        details["request_id"],
        details["proposed_action"],
        warnings
    ):
        raise ValueError("Warnungsbindung ungueltig")

    reference = {
        "warning_id": event["warning_id"],
        "warning_fingerprint": event["warning_fingerprint"]
    }

    if reference not in binding["warnings"]:
        raise ValueError("Zugehoerige Warnung fehlt")

    payload = {
        "domain": "NOVA-ITHIKI-BOUND-DECISION-V02",
        "decision_event": event,
        "warning_binding": binding
    }

    return json.dumps(
        payload,
        sort_keys=True,
        ensure_ascii=False,
        separators=(",", ":"),
        allow_nan=False
    ).encode("utf-8")


def verify_bound_signature(
    events, binding, warnings, signature, public_key
):
    if not isinstance(public_key, Ed25519PublicKey):
        return False

    if type(signature) is not bytes or len(signature) != 64:
        return False

    try:
        public_key.verify(
            signature,
            canonical_bound_decision(
                events, binding, warnings
            )
        )
        return True

    except (InvalidSignature, ValueError, TypeError, KeyError):
        return False
