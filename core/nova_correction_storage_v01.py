"""NOVA ITHIKI - Speicherung signierter Korrekturen."""

import json
import os
import stat
from pathlib import Path
from copy import deepcopy

from nova_correction_signature_v01 import (
    review_correction_signature
)

MAX_BYTES = 131072


def create_signed_correction(
    original, correction, signature, trusted_registry
):
    report = review_correction_signature(
        original, correction, signature, trusted_registry
    )

    if not report["signature_valid"]:
        raise ValueError("Korrektursignatur ungueltig")

    if not report["registered_key_match"]:
        raise ValueError("Schluessel nicht registriert")

    return {
        "format_version": "0.1",
        "signature_algorithm": "Ed25519",
        "correction": deepcopy(correction),
        "signature_hex": signature.hex()
    }


def verify_signed_correction(
    original, bundle, trusted_registry=None
):
    try:
        if not isinstance(bundle, dict):
            raise ValueError("Nachweis ungueltig")

        if set(bundle) != {
            "format_version",
            "signature_algorithm",
            "correction",
            "signature_hex"
        }:
            raise ValueError("Nachweisfelder ungueltig")

        if bundle["format_version"] != "0.1":
            raise ValueError("Formatversion ungueltig")

        if bundle["signature_algorithm"] != "Ed25519":
            raise ValueError("Signaturalgorithmus ungueltig")

        return review_correction_signature(
            original,
            bundle["correction"],
            bytes.fromhex(bundle["signature_hex"]),
            trusted_registry
        )

    except (ValueError, TypeError, KeyError, AttributeError):
        return {
            "signature_valid": False,
            "registered_key_match": False,
            "identity_independently_verified": False,
            "status": "INVALID_BUNDLE",
            "action_authorized": False,
            "action_blocked": False
        }


def save_signed_correction(
    path, original, bundle, trusted_registry
):
    report = verify_signed_correction(
        original, bundle, trusted_registry
    )

    if not (
        report["signature_valid"]
        and report["registered_key_match"]
    ):
        raise ValueError("Korrektur nicht verifiziert")

    raw = json.dumps(
        bundle,
        ensure_ascii=False,
        sort_keys=True,
        indent=2,
        allow_nan=False
    ).encode("utf-8")

    if len(raw) > MAX_BYTES:
        raise ValueError("Nachweis zu gross")

    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
    flags |= getattr(os, "O_NOFOLLOW", 0)
    flags |= getattr(os, "O_CLOEXEC", 0)

    fd = os.open(path, flags, 0o600)

    with os.fdopen(fd, "wb") as output:
        output.write(raw)
        output.flush()
        os.fsync(output.fileno())

    return Path(path)


def load_signed_correction(
    path, original, trusted_registry=None
):
    flags = os.O_RDONLY | os.O_NONBLOCK
    flags |= getattr(os, "O_NOFOLLOW", 0)
    flags |= getattr(os, "O_CLOEXEC", 0)

    fd = os.open(path, flags)

    with os.fdopen(fd, "rb") as source:
        info = os.fstat(source.fileno())

        if not stat.S_ISREG(info.st_mode):
            raise ValueError("Keine regulaere Datei")

        if info.st_size > MAX_BYTES:
            raise ValueError("Datei zu gross")

        raw = source.read(MAX_BYTES + 1)

    if len(raw) > MAX_BYTES:
        raise ValueError("Datei zu gross")

    bundle = json.loads(raw.decode("utf-8"))

    report = verify_signed_correction(
        original, bundle, trusted_registry
    )

    if not report["signature_valid"]:
        raise ValueError("Korrektursignatur ungueltig")

    return {
        "bundle": bundle,
        "verification": report
    }
