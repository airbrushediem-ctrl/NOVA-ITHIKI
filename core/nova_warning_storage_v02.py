"""NOVA ITHIKI - Entscheidungsspeicher V0.2."""

import json
import os
import stat
from pathlib import Path

from nova_warning_record_v01 import issue_warning
from nova_warning_storage_v01 import MAX_BYTES
from nova_warning_events_v02 import make_anchor_v02
from nova_warning_hmac_v02 import (
    sign_anchor_v02,
    verify_signed_events_v02
)

FORMAT_VERSION = "0.2"


def validate_bundle_v02(bundle, key):

    if not isinstance(bundle, dict):
        raise ValueError("Protokoll ungueltig")

    if set(bundle) != {
        "format_version",
        "warning",
        "events",
        "anchor",
        "hmac_sha256"
    }:
        raise ValueError("Protokollfelder ungueltig")

    if bundle["format_version"] != FORMAT_VERSION:
        raise ValueError("Unbekannte Formatversion")

    warning = bundle["warning"]

    if not isinstance(warning, dict):
        raise ValueError("Warnung ungueltig")

    expected = issue_warning(
        warning.get("warning_id"),
        warning.get("message")
    )

    if warning != expected:
        raise ValueError("Originalwarnung ungueltig")

    events = bundle["events"]
    anchor = bundle["anchor"]

    if not verify_signed_events_v02(
        events,
        anchor,
        bundle["hmac_sha256"],
        key
    ):
        raise ValueError("Integritaetspruefung fehlgeschlagen")

    if (
        anchor["warning_id"] != warning["warning_id"]
        or anchor["warning_fingerprint"]
        != warning["fingerprint_sha256"]
    ):
        raise ValueError("Warnung und Nachweis passen nicht")

    return True


def create_bundle_v02(warning, events, key):

    from copy import deepcopy

    anchor = make_anchor_v02(events)

    bundle = {
        "format_version": FORMAT_VERSION,
        "warning": deepcopy(warning),
        "events": deepcopy(events),
        "anchor": anchor,
        "hmac_sha256": sign_anchor_v02(anchor, key)
    }

    validate_bundle_v02(bundle, key)
    return bundle


def save_bundle_v02(path, bundle, key):

    validate_bundle_v02(bundle, key)

    raw = json.dumps(
        bundle,
        ensure_ascii=False,
        sort_keys=True,
        indent=2,
        allow_nan=False
    ).encode("utf-8")

    if len(raw) > MAX_BYTES:
        raise ValueError("Protokoll zu gross")

    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
    flags |= getattr(os, "O_NOFOLLOW", 0)
    flags |= getattr(os, "O_CLOEXEC", 0)

    fd = os.open(path, flags, 0o600)

    with os.fdopen(fd, "wb") as output:
        output.write(raw)
        output.flush()
        os.fsync(output.fileno())

    return Path(path)


def load_bundle_v02(path, key):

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

    validate_bundle_v02(bundle, key)

    return bundle
