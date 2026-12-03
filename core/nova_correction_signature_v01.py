"""NOVA ITHIKI - Signierte Entscheidungskorrektur."""

import json

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PublicKey
)

from nova_decision_correction_v01 import verify_correction
from nova_decision_signature_v01 import public_key_fingerprint
from nova_signed_decision_v01 import verify_signed_decision


def canonical_correction(original, correction):

    if not verify_correction(original, correction):
        raise ValueError("Korrektur ungueltig")

    payload = {
        "domain": "NOVA-ITHIKI-CORRECTION-V01",
        "correction": correction
    }

    return json.dumps(
        payload,
        sort_keys=True,
        ensure_ascii=False,
        separators=(",", ":"),
        allow_nan=False
    ).encode("utf-8")


def review_correction_signature(
    original,
    correction,
    signature,
    trusted_registry=None
):
    result = {
        "signature_valid": False,
        "registered_key_match": False,
        "identity_independently_verified": False,
        "status": "INVALID_SIGNATURE",
        "action_authorized": False,
        "action_blocked": False
    }

    try:
        if not verify_signed_decision(original)["signature_valid"]:
            return result

        if type(signature) is not bytes or len(signature) != 64:
            return result

        public_key = Ed25519PublicKey.from_public_bytes(
            bytes.fromhex(original["public_key_hex"])
        )

        public_key.verify(
            signature,
            canonical_correction(original, correction)
        )

        result["signature_valid"] = True

        if not isinstance(trusted_registry, dict):
            result["status"] = "REGISTRY_UNAVAILABLE"
            return result

        actor = correction["actor_reference"]
        registered = trusted_registry.get(actor)

        if not isinstance(registered, dict):
            result["status"] = "ACTOR_NOT_REGISTERED"
            return result

        if registered.get("active") is not True:
            result["status"] = "KEY_NOT_ACTIVE"
            return result

        if registered.get("fingerprint") != public_key_fingerprint(
            public_key
        ):
            result["status"] = "KEY_MISMATCH"
            return result

        result["registered_key_match"] = True
        result["status"] = "REGISTERED_KEY_MATCH"

        return result

    except (
        InvalidSignature,
        ValueError,
        TypeError,
        KeyError,
        AttributeError
    ):
        return result
