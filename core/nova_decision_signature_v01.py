"""NOVA ITHIKI - Optionale Ed25519-Entscheidungssignatur."""

import json
import hashlib

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey,
    Ed25519PublicKey
)
from cryptography.hazmat.primitives.serialization import (
    Encoding,
    PublicFormat
)

from nova_warning_events_v02 import verify_v02


def canonical_decision(events):

    if not verify_v02(events) or len(events) != 4:
        raise ValueError("Entscheidungskette ungueltig")

    payload = {
        "domain": "NOVA-ITHIKI-DECISION-V01",
        "decision_event": events[-1]
    }

    return json.dumps(
        payload,
        sort_keys=True,
        ensure_ascii=False,
        separators=(",", ":"),
        allow_nan=False
    ).encode("utf-8")


def public_key_fingerprint(public_key):

    raw = public_key.public_bytes(
        Encoding.Raw,
        PublicFormat.Raw
    )

    return hashlib.sha256(raw).hexdigest()


def verify_decision_signature(events, signature, public_key):

    if not isinstance(public_key, Ed25519PublicKey):
        return False

    if type(signature) is not bytes or len(signature) != 64:
        return False

    try:
        public_key.verify(
            signature,
            canonical_decision(events)
        )
        return True

    except (InvalidSignature, ValueError, TypeError):
        return False
