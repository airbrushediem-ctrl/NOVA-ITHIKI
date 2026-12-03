"""NOVA ITHIKI - Signierter Entscheidungsnachweis."""

import json
from copy import deepcopy

from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PublicKey
)
from cryptography.hazmat.primitives.serialization import (
    Encoding, PublicFormat
)

from nova_decision_signature_v02 import verify_bound_signature
from nova_identity_review_v01 import review_identity


def create_signed_decision(
    events, binding, warnings, signature, public_key
):
    if not verify_bound_signature(
        events, binding, warnings, signature, public_key
    ):
        raise ValueError("Entscheidungssignatur ungueltig")

    return {
        "format_version": "0.1",
        "events": deepcopy(events),
        "binding": deepcopy(binding),
        "warnings": deepcopy(warnings),
        "signature_algorithm": "Ed25519",
        "signature_hex": signature.hex(),
        "public_key_hex": public_key.public_bytes(
            Encoding.Raw, PublicFormat.Raw
        ).hex()
    }


def verify_signed_decision(bundle, trusted_registry=None):

    invalid = {
        "signature_valid": False,
        "registered_key_match": False,
        "identity_independently_verified": False,
        "status": "INVALID_BUNDLE",
        "action_authorized": False,
        "action_blocked": False
    }

    try:
        if not isinstance(bundle, dict):
            return invalid

        if set(bundle) != {
            "format_version",
            "events",
            "binding",
            "warnings",
            "signature_algorithm",
            "signature_hex",
            "public_key_hex"
        }:
            return invalid

        if bundle["format_version"] != "0.1":
            return invalid

        if bundle["signature_algorithm"] != "Ed25519":
            return invalid

        signature = bytes.fromhex(bundle["signature_hex"])
        public_key = Ed25519PublicKey.from_public_bytes(
            bytes.fromhex(bundle["public_key_hex"])
        )

        return review_identity(
            bundle["events"],
            bundle["binding"],
            bundle["warnings"],
            signature,
            public_key,
            trusted_registry
        )

    except (ValueError, TypeError, KeyError, AttributeError):
        return invalid
