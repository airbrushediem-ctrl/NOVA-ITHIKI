#!/usr/bin/env python3
"""NOVA ITHIKI CORE – Warnungsereignisse V0.1.

Modellfrei. Keine Speicherung, Zustellung oder Nutzerueberwachung.
Ereignisse sind Meldungen, keine unabhaengigen Tatsachenbeweise.
"""

import hashlib
import json
from copy import deepcopy

from nova_warning_record_v01 import (
    issue_warning,
    record_response,
    fingerprint,
    RESPONSES,
)


EVENT_ORDER = (
    "CREATED",
    "DELIVERY_REPORTED",
    "ACKNOWLEDGED",
)


def digest(value):
    raw = json.dumps(
        value,
        sort_keys=True,
        ensure_ascii=False,
        separators=(",", ":"),
    ).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def verify(events, anchor=None):
    """Prueft Struktur, Reihenfolge und Hash-Verkettung.

    Ein externer Anchor kann Kuerzungen erkennbar machen.
    Seine Vertrauenswuerdigkeit wird hier nicht nachgewiesen.
    """
    if not isinstance(events, list) or not events:
        return False

    previous = None
    first = events[0]
    warning_id = first.get("warning_id")
    warning_hash = first.get("warning_fingerprint")
    types = []

    for number, event in enumerate(events, 1):
        if not isinstance(event, dict):
            return False

        event_type = event.get("event_type")
        if event_type not in EVENT_ORDER:
            return False

        types.append(event_type)

        if event.get("sequence") != number:
            return False
        if event.get("previous_hash") != previous:
            return False
        if event.get("warning_id") != warning_id:
            return False
        if event.get("warning_fingerprint") != warning_hash:
            return False

        content = {
            key: value
            for key, value in event.items()
            if key != "event_hash"
        }
        if digest(content) != event.get("event_hash"):
            return False

        previous = event["event_hash"]

    if types != list(EVENT_ORDER[:len(types)]):
        return False

    if anchor is not None:
        if not isinstance(anchor, dict):
            return False
        if anchor != {
            "warning_id": warning_id,
            "warning_fingerprint": warning_hash,
            "event_count": len(events),
            "last_hash": previous,
        }:
            return False

    return True


def append_event(events, event_type, warning, details=None):
    """Fuegt eine uebermittelte Ereignismeldung hinzu."""
    if not isinstance(warning, dict):
        raise ValueError("Warnung ungueltig")

    warning_id = warning.get("warning_id")
    message = warning.get("message")
    warning_hash = warning.get("fingerprint_sha256")

    if (
        not isinstance(warning_id, str)
        or not isinstance(message, str)
        or not isinstance(warning_hash, str)
        or fingerprint(warning_id, message) != warning_hash
    ):
        raise ValueError("Warnungsfingerabdruck ungueltig")

    if not isinstance(events, list):
        raise ValueError("Ereignisliste ungueltig")

    if events and not verify(events):
        raise ValueError("Bestehende Ereigniskette ungueltig")

    if len(events) >= len(EVENT_ORDER):
        raise ValueError("Vorgang bereits abgeschlossen")

    if event_type != EVENT_ORDER[len(events)]:
        raise ValueError("Ungueltige Ereignisreihenfolge")

    if events and (
        events[0]["warning_id"] != warning_id
        or events[0]["warning_fingerprint"] != warning_hash
    ):
        raise ValueError("Fremde Warnung")

    if details is None:
        details = {}

    if not isinstance(details, dict):
        raise ValueError("Ereignisdetails ungueltig")

    if event_type == "ACKNOWLEDGED":
        if details.get("response") not in RESPONSES:
            raise ValueError("Gueltige Antwort erforderlich")
        if set(details) != {"response"}:
            raise ValueError("Unzulaessige Antwortdetails")
    elif event_type == "DELIVERY_REPORTED":
        if (
            not isinstance(details.get("source"), str)
            or not details["source"].strip()
            or set(details) != {"source"}
        ):
            raise ValueError("Meldende Anwendung erforderlich")
    elif details:
        raise ValueError("Keine Details bei CREATED erlaubt")

    entry = {
        "sequence": len(events) + 1,
        "event_type": event_type,
        "warning_id": warning_id,
        "warning_fingerprint": warning_hash,
        "previous_hash": (
            events[-1]["event_hash"] if events else None
        ),
        "details": deepcopy(details),
    }

    entry["event_hash"] = digest(entry)
    return deepcopy(events) + [entry]


def make_anchor(events):
    if not verify(events):
        raise ValueError("Ereigniskette ungueltig")

    return {
        "warning_id": events[0]["warning_id"],
        "warning_fingerprint": events[0]["warning_fingerprint"],
        "event_count": len(events),
        "last_hash": events[-1]["event_hash"],
    }


def selftest():
    results = []

    def check(name, ok):
        results.append(bool(ok))
        print(("GRUEN" if ok else "ROT") + " - " + name)

    warning = issue_warning(
        "NOVA-163-001",
        "Die Strassenplanung koennte drei Doerfer betreffen.",
    )

    events = append_event([], "CREATED", warning)

    check("Erstellung protokolliert", verify(events))

    try:
        append_event(events, "ACKNOWLEDGED", warning,
                     {"response": "received"})
    except ValueError:
        check("Voreilige Bestaetigung abgewiesen", True)
    else:
        check("Voreilige Bestaetigung abgewiesen", False)

    events = append_event(
        events, "DELIVERY_REPORTED", warning,
        {"source": "simulierte_anwendung"},
    )

    check("Uebergabemeldung protokolliert", verify(events))

    response = record_response(
        warning, "received_understood"
    )

    events = append_event(
        events, "ACKNOWLEDGED", warning,
        {"response": response["response"]},
    )

    anchor = make_anchor(events)

    check("Vollstaendige Kette gueltig",
          verify(events, anchor))

    check("Protokollkuerzung erkannt",
          not verify(events[:-1], anchor))

    changed = deepcopy(events)
    changed[1]["details"]["source"] = "veraendert"

    check("Inhaltsaenderung erkannt",
          not verify(changed, anchor))

    try:
        append_event([], "UNKNOWN", warning)
    except ValueError:
        check("Unbekannter Ereignistyp abgewiesen", True)
    else:
        check("Unbekannter Ereignistyp abgewiesen", False)

    try:
        append_event(events, "ACKNOWLEDGED", warning,
                     {"response": "received"})
    except ValueError:
        check("Zweite Bestaetigung abgewiesen", True)
    else:
        check("Zweite Bestaetigung abgewiesen", False)

    check("Originalwarnung unveraendert",
          warning["receipt"] == "NOT_CONFIRMED")

    print()
    print(f"BESTANDEN: {sum(results)}/{len(results)}")
    print("NUR SIMULIERTE MELDUNGEN")
    print("KEINE DAUERHAFTE SPEICHERUNG")
    print("KEIN UNABHAENGIGER ZUSTELLUNGSNACHWEIS")
    print("KEIN MODELLSTART")
    print("KEINE HANDLUNGSSPERRE")

    return 0 if all(results) else 1


if __name__ == "__main__":
    raise SystemExit(selftest())
