"""NOVA ITHIKI - HMAC-Absicherung V0.2."""

import hashlib
import hmac
import json

from nova_warning_hmac_v01 import (
    validate_anchor as validate_anchor_v01,
    validate_key,
)

from nova_warning_events_v02 import verify_v02


def validate_anchor_v02(anchor):

    if not isinstance(anchor, dict):
        raise ValueError("Anker ungueltig")

    count = anchor.get("event_count")

    if type(count) is not int or not 1 <= count <= 4:
        raise ValueError("Ereignisanzahl ungueltig")

    # Bestehende Feld- und Hashpruefung wiederverwenden.
    validation_copy = dict(anchor)

    if count == 4:
        validation_copy["event_count"] = 3

    return validate_anchor_v01(validation_copy)


def canonical_v02(anchor):
    validate_anchor_v02(anchor)

    return json.dumps(
        anchor,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False
    ).encode("utf-8")


def sign_anchor_v02(anchor, key):
    validate_key(key)

    return hmac.new(
        key,
        canonical_v02(anchor),
        hashlib.sha256
    ).hexdigest()


def verify_anchor_v02(anchor, signature, key):

    if not isinstance(signature, str) or len(signature) != 64:
        return False

    try:
        expected = sign_anchor_v02(anchor, key)
        return hmac.compare_digest(expected, signature)

    except (ValueError, TypeError):
        return False


def verify_signed_events_v02(events, anchor, signature, key):

    return (
        verify_anchor_v02(anchor, signature, key)
        and verify_v02(events, anchor)
    )
