#!/usr/bin/env python3
"""NOVA ITHIKI CORE – Warnungsspeicher V0.1.

Schreibt ausschliesslich nach ausdruecklichem Funktionsaufruf.
Keine Hintergrundprozesse, keine Netzwerkverbindung.
Keine automatische Ueberwachung.

Der gespeicherte Pruefwert ist KEIN unabhaengiger
Manipulationsnachweis.
"""

import json
import os
import stat
import tempfile
from pathlib import Path

from nova_warning_record_v01 import (
    fingerprint,
    issue_warning,
)
from nova_warning_events_v01 import (
    append_event,
    make_anchor,
    verify,
)

FORMAT_VERSION = "0.1"
MAX_BYTES = 131072


def validate_bundle(bundle):
    """Prueft die bekannte Struktur und ihre Verknuepfung."""

    if not isinstance(bundle, dict):
        raise ValueError("Protokoll ungueltig")

    if set(bundle) != {
        "format_version", "warning", "events", "anchor"
    }:
        raise ValueError("Protokollfelder ungueltig")

    if bundle["format_version"] != FORMAT_VERSION:
        raise ValueError("Unbekannte Formatversion")

    warning = bundle["warning"]
    events = bundle["events"]
    anchor = bundle["anchor"]

    if not isinstance(warning, dict):
        raise ValueError("Warnungsdaten ungueltig")

    warning_id = warning.get("warning_id")
    message = warning.get("message")
    stored_hash = warning.get("fingerprint_sha256")

    if (
        not isinstance(warning_id, str)
        or not warning_id.strip()
        or len(warning_id) > 128
        or not isinstance(message, str)
        or not message.strip()
        or len(message) > 10000
        or not isinstance(stored_hash, str)
    ):
        raise ValueError("Warnungsinhalt ungueltig")

    if fingerprint(warning_id, message) != stored_hash:
        raise ValueError("Warnungsfingerabdruck ungueltig")

    if not verify(events, anchor):
        raise ValueError("Ereigniskette ungueltig")

    if (
        events[0]["warning_id"] != warning_id
        or events[0]["warning_fingerprint"] != stored_hash
    ):
        raise ValueError("Warnung und Ereignisse passen nicht")

    return True


def save_bundle(path, bundle):
    """Erstellt eine neue Protokolldatei, niemals ueberschreiben."""

    validate_bundle(bundle)

    raw = json.dumps(
        bundle,
        ensure_ascii=False,
        sort_keys=True,
        indent=2,
        allow_nan=False,
    ).encode("utf-8")

    if len(raw) > MAX_BYTES:
        raise ValueError("Protokoll zu gross")

    target = Path(path)

    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
    flags |= getattr(os, "O_NOFOLLOW", 0)
    flags |= getattr(os, "O_CLOEXEC", 0)

    fd = os.open(target, flags, 0o600)

    with os.fdopen(fd, "wb") as output:
        output.write(raw)
        output.flush()
        os.fsync(output.fileno())

    return target


def load_bundle(path):
    """Liest eine bestehende Protokolldatei kontrolliert ein."""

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
    validate_bundle(bundle)

    return bundle


def selftest():
    results = []

    def check(name, condition):
        ok = bool(condition)
        results.append(ok)
        print(("GRUEN" if ok else "ROT") + " - " + name)

    warning = issue_warning(
        "NOVA-167-001",
        "Die Strassenplanung koennte drei Doerfer betreffen.",
    )

    events = append_event([], "CREATED", warning)

    events = append_event(
        events,
        "DELIVERY_REPORTED",
        warning,
        {"source": "simulierte_testanwendung"},
    )

    events = append_event(
        events,
        "ACKNOWLEDGED",
        warning,
        {"response": "received_understood"},
    )

    bundle = {
        "format_version": FORMAT_VERSION,
        "warning": warning,
        "events": events,
        "anchor": make_anchor(events),
    }

    with tempfile.TemporaryDirectory(
        prefix="nova_167_"
    ) as directory:
        target = Path(directory) / "testprotokoll.json"

        save_bundle(target, bundle)

        check(
            "Protokoll ausschliesslich auf Aufruf gespeichert",
            target.is_file(),
        )

        check(
            "Dateirechte 0600",
            stat.S_IMODE(target.stat().st_mode) == 0o600,
        )

        restored = load_bundle(target)

        check(
            "Warnung und Ereignisse wieder eingelesen",
            restored == bundle,
        )

        check(
            "Gespeicherte Kette gueltig",
            verify(restored["events"], restored["anchor"]),
        )

        try:
            save_bundle(target, bundle)
        except FileExistsError:
            overwrite_blocked = True
        else:
            overwrite_blocked = False

        check(
            "Vorhandene Datei nicht ueberschrieben",
            overwrite_blocked,
        )

        changed = json.loads(json.dumps(bundle))
        changed["warning"]["message"] = "Andere Warnung"

        try:
            validate_bundle(changed)
        except ValueError:
            changed_rejected = True
        else:
            changed_rejected = False

        check(
            "Veraenderter Warnungstext erkannt",
            changed_rejected,
        )

        shortened = json.loads(json.dumps(bundle))
        shortened["events"].pop()

        try:
            validate_bundle(shortened)
        except ValueError:
            shortened_rejected = True
        else:
            shortened_rejected = False

        check(
            "Gekuerzte Ereigniskette erkannt",
            shortened_rejected,
        )

        check(
            "Keine zusaetzliche Nutzeridentitaet gespeichert",
            all(
                key not in restored
                for key in (
                    "username", "user_id", "ip_address"
                )
            ),
        )

        print("TESTDATEI BYTES:", target.stat().st_size)

    check(
        "Testverzeichnis automatisch entfernt",
        not Path(directory).exists(),
    )

    print()
    print(f"BESTANDEN: {sum(results)}/{len(results)}")
    print("KEINE PRODUKTIVEN PROTOKOLLE GESPEICHERT")
    print("KEIN UNABHAENGIGER MANIPULATIONSSCHUTZ")
    print("KEIN ECHTER ZUSTELLUNGSNACHWEIS")
    print("KEIN MODELLSTART")
    print("KEINE HANDLUNGSSPERRE")

    return 0 if all(results) else 1


if __name__ == "__main__":
    raise SystemExit(selftest())
