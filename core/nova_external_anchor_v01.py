"""NOVA ITHIKI - Optionaler externer Referenznachweis."""

import hmac
from copy import deepcopy

from nova_warning_events_v01 import digest
from nova_signed_decision_v01 import verify_signed_decision
from nova_correction_storage_v01 import verify_signed_correction


def create_external_anchor(original, corrections=None):

    if corrections is None:
        corrections = []

    if not isinstance(corrections, list):
        raise ValueError("Korrekturliste ungueltig")

    if len(corrections) > 1000:
        raise ValueError("Zu viele Korrekturen")

    if not verify_signed_decision(original)["signature_valid"]:
        raise ValueError("Originalnachweis ungueltig")

    fingerprints = []
    seen = set()

    for correction in corrections:

        report = verify_signed_correction(
            original, correction
        )

        if not report["signature_valid"]:
            raise ValueError("Korrektur ungueltig")

        cid = correction["correction"]["correction_id"]

        if cid in seen:
            raise ValueError("Doppelte Korrektur")

        seen.add(cid)
        fingerprints.append(digest(correction))

    anchor = {
        "format_version": "0.1",
        "domain": "NOVA-ITHIKI-EXTERNAL-ANCHOR",
        "original_sha256": digest(original),
        "correction_count": len(fingerprints),
        "correction_sha256": sorted(fingerprints)
    }

    anchor["anchor_sha256"] = digest(anchor)

    return anchor


def verify_external_anchor(
    original, corrections, trusted_anchor
):
    try:
        if not isinstance(trusted_anchor, dict):
            return False

        expected = create_external_anchor(
            original, corrections
        )

        if expected != trusted_anchor:
            return False

        return hmac.compare_digest(
            expected["anchor_sha256"],
            trusted_anchor["anchor_sha256"]
        )

    except (ValueError, TypeError, KeyError, AttributeError):
        return False
