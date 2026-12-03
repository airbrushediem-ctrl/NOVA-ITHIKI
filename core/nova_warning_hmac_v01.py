#!/usr/bin/env python3
"""NOVA ITHIKI CORE – HMAC-Pruefmodul V0.1.

Schuetzt den Ereignisanker mit einem extern bereitgestellten
geheimen Schluessel.

Keine Schluesselerzeugung im Produktivaufruf.
Keine Schluesselspeicherung.
Keine Datei- oder Netzwerkzugriffe.
Kein unabhaengiger Zustellungsnachweis.
"""

import hashlib
import hmac
import json
import secrets
from copy import deepcopy

from nova_warning_events_v01 import verify, make_anchor
from nova_warning_record_v01 import issue_warning
from nova_warning_events_v01 import append_event


ANCHOR_FIELDS = {
    "warning_id",
    "warning_fingerprint",
    "event_count",
    "last_hash",
}


def validate_anchor(anchor):
    if not isinstance(anchor, dict):
        raise ValueError("Anker ungueltig")

    if set(anchor) != ANCHOR_FIELDS:
        raise ValueError("Ankerfelder ungueltig")

    if (
        not isinstance(anchor["warning_id"], str)
        or not anchor["warning_id"].strip()
        or len(anchor["warning_id"]) > 128
    ):
        raise ValueError("Warnungskennung ungueltig")

    if (
        type(anchor["event_count"]) is not int
        or anchor["event_count"] < 1
        or anchor["event_count"] > 3
    ):
        raise ValueError("Ereignisanzahl ungueltig")

    for field in ("warning_fingerprint", "last_hash"):
        value = anchor[field]

        if (
            not isinstance(value, str)
            or len(value) != 64
            or any(char not in "0123456789abcdef" for char in value)
        ):
            raise ValueError("Hashwert ungueltig")

    return True


def canonical(anchor):
    validate_anchor(anchor)

    return json.dumps(
        anchor,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False,
    ).encode("utf-8")


def validate_key(key):
    if type(key) is not bytes or len(key) != 32:
        raise ValueError("HMAC-Schluessel muss 32 Bytes haben")


def sign_anchor(anchor, key):
    """Signiert einen Anker mit extern bereitgestelltem Schluessel."""

    validate_key(key)

    return hmac.new(
        key,
        canonical(anchor),
        hashlib.sha256,
    ).hexdigest()


def verify_anchor(anchor, signature, key):
    """Prueft einen HMAC ohne Ausnahme bei ungueltigen Daten."""

    if (
        not isinstance(signature, str)
        or len(signature) != 64
    ):
        return False

    try:
        expected = sign_anchor(anchor, key)
        return hmac.compare_digest(expected, signature)
    except (ValueError, TypeError):
        return False


def verify_signed_events(events, anchor, signature, key):
    """Prueft Ereigniskette und HMAC gemeinsam."""

    return (
        verify_anchor(anchor, signature, key)
        and verify(events, anchor)
    )


def selftest():
    results = []

    def check(name, condition):
        ok = bool(condition)
        results.append(ok)
        print(("GRUEN" if ok else "ROT") + " - " + name)

    warning = issue_warning(
        "NOVA-173-001",
        "Die Strassenplanung koennte drei Doerfer betreffen.",
    )

    events = append_event([], "CREATED", warning)

    events = append_event(
        events,
        "DELIVERY_REPORTED",
        warning,
        {"source": "simulierte_anwendung"},
    )

    events = append_event(
        events,
        "ACKNOWLEDGED",
        warning,
        {"response": "received_understood"},
    )

    anchor = make_anchor(events)
    key = secrets.token_bytes(32)

    signature = sign_anchor(anchor, key)

    check(
        "Originalsignatur gueltig",
        verify_anchor(anchor, signature, key),
    )

    check(
        "Ereigniskette und HMAC gemeinsam gueltig",
        verify_signed_events(
            events, anchor, signature, key
        ),
    )

    changed = deepcopy(anchor)
    changed["event_count"] = 2

    check(
        "Veraenderter Anker erkannt",
        not verify_anchor(changed, signature, key),
    )

    check(
        "Fremder Schluessel abgewiesen",
        not verify_anchor(
            anchor, signature, secrets.token_bytes(32)
        ),
    )

    check(
        "Fehlende Signatur abgewiesen",
        not verify_anchor(anchor, None, key),
    )

    check(
        "Zu kurzer Schluessel abgewiesen",
        not verify_anchor(anchor, signature, b"kurz"),
    )

    tampered = deepcopy(events)
    tampered[-1]["details"]["response"] = "received"

    check(
        "Veraenderte Ereignisse erkannt",
        not verify_signed_events(
            tampered, anchor, signature, key
        ),
    )

    check(
        "Protokollkuerzung erkannt",
        not verify_signed_events(
            events[:-1], anchor, signature, key
        ),
    )

    invalid = deepcopy(anchor)
    invalid["extra_field"] = "unerwartet"

    check(
        "Unbekannte Ankerfelder abgewiesen",
        not verify_anchor(invalid, signature, key),
    )

    check(
        "Originaldaten weiterhin gueltig",
        verify_signed_events(
            events, anchor, signature, key
        ),
    )

    print()
    print(f"BESTANDEN: {sum(results)}/{len(results)}")
    print("SCHLUESSEL NUR IM ARBEITSSPEICHER")
    print("KEINE SCHLUESSELDATEI")
    print("KEINE DAUERHAFTE PROTOKOLLIERUNG")
    print("KEIN ECHTER ZUSTELLUNGSNACHWEIS")
    print("KEIN MODELLSTART")
    print("KEINE HANDLUNGSSPERRE")

    return 0 if all(results) else 1


if __name__ == "__main__":
    raise SystemExit(selftest())
