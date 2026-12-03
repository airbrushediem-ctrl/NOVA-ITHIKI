"""NOVA ITHIKI - Speicherung signierter Entscheidungen."""

import json
import os
import stat
from pathlib import Path

from nova_signed_decision_v01 import verify_signed_decision

MAX_BYTES = 8388608


def save_signed_decision(path, bundle, trusted_registry):

    report = verify_signed_decision(
        bundle, trusted_registry
    )

    if not report["signature_valid"]:
        raise ValueError("Signatur ungueltig")

    if not report["registered_key_match"]:
        raise ValueError("Schluessel nicht vertrauenswuerdig zugeordnet")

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


def load_signed_decision(path, trusted_registry=None):

    flags = os.O_RDONLY | os.O_NONBLOCK
    flags |= getattr(os, "O_NOFOLLOW", 0)
    flags |= getattr(os, "O_CLOEXEC", 0)

    fd = os.open(path, flags)

    with os.fdopen(fd, "rb") as source:
        info = os.fstat(source.fileno())

        if not stat.S_ISREG(info.st_mode):
            raise ValueError("Keine regulaere Datei")

        if info.st_size > MAX_BYTES:
            raise ValueError("Nachweis zu gross")

        raw = source.read(MAX_BYTES + 1)

    if len(raw) > MAX_BYTES:
        raise ValueError("Nachweis zu gross")

    bundle = json.loads(raw.decode("utf-8"))

    report = verify_signed_decision(
        bundle, trusted_registry
    )

    if not report["signature_valid"]:
        raise ValueError("Signaturpruefung fehlgeschlagen")

    return {
        "bundle": bundle,
        "verification": report
    }
