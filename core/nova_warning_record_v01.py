#!/usr/bin/env python3
"""NOVA ITHIKI CORE – Warnungsdatensaetze V0.1.

Modellfrei, beratend, ohne Handlungsbefugnis.

Dokumentiert:
- Inhalt einer ausgegebenen Warnung
- ausdruecklich uebermittelte Nutzerantwort
- getrennte Empfangs- und Verstaendniserklaerung

Keine Verifikation menschlichen Verstaendnisses.
Kein Nachweis tatsaechlicher Zustellung oder Identitaet.
Keine persistente Speicherung.
"""

import hashlib
import json
from copy import deepcopy


RESPONSES = {
    "received": ("CONFIRMED", "NOT_CONFIRMED"),
    "received_understood": ("CONFIRMED", "SELF_DECLARED"),
    "received_not_understood": ("CONFIRMED", "NOT_UNDERSTOOD"),
}


def fingerprint(warning_id, message):
    payload = json.dumps(
        {
            "warning_id": warning_id,
            "message": message,
        },
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def issue_warning(warning_id, message):
    """Erstellt einen Warnungsdatensatz ohne Empfangsbehauptung."""

    if not isinstance(warning_id, str) or not warning_id.strip():
        raise ValueError("Warnungskennung fehlt")

    if not isinstance(message, str) or not message.strip():
        raise ValueError("Warnungstext fehlt")

    if len(warning_id) > 128 or len(message) > 10000:
        raise ValueError("Warnungsdaten zu lang")

    return {
        "warning_id": warning_id,
        "message": message,
        "fingerprint_sha256": fingerprint(warning_id, message),
        "issuance": "CREATED",
        "delivery": "NOT_VERIFIED",
        "receipt": "NOT_CONFIRMED",
        "understanding": "NOT_CONFIRMED",
        "response": None,
        "understanding_verified": False,
        "action_blocked": False,
    }


def record_response(warning, response):
    """Erfasst eine uebermittelte Antwort, ohne die Vorlage zu aendern."""

    if not isinstance(warning, dict):
        raise ValueError("Warnungsdatensatz ungueltig")

    warning_id = warning.get("warning_id")
    message = warning.get("message")
    expected = warning.get("fingerprint_sha256")

    if not isinstance(warning_id, str) or not isinstance(message, str):
        raise ValueError("Warnungsdaten ungueltig")

    if not isinstance(expected, str) or (
        fingerprint(warning_id, message) != expected
    ):
        raise ValueError("Warnungsinhalt stimmt nicht mit Fingerabdruck ueberein")

    if warning.get("response") is not None:
        raise ValueError("Antwort bereits erfasst")

    if response not in RESPONSES:
        raise ValueError("Unbekannte Nutzerantwort")

    result = deepcopy(warning)
    result["receipt"], result["understanding"] = RESPONSES[response]
    result["response"] = response

    return result


def selftest():
    results = []

    def check(name, condition):
        passed = bool(condition)
        results.append(passed)
        print(("GRUEN" if passed else "ROT") + " - " + name)

    warning = issue_warning(
        "NOVA-155-001",
        "Die geplante Strasse koennte Bewohner dreier Doerfer betreffen.",
    )

    check(
        "Warnung mit eindeutigem Fingerabdruck erstellt",
        len(warning["fingerprint_sha256"]) == 64,
    )

    check(
        "Weder Zustellung noch Empfang behauptet",
        warning["delivery"] == "NOT_VERIFIED"
        and warning["receipt"] == "NOT_CONFIRMED",
    )

    check(
        "Keine Verstaendnisbestaetigung erfunden",
        warning["understanding"] == "NOT_CONFIRMED"
        and warning["understanding_verified"] is False,
    )

    received = record_response(warning, "received")

    check(
        "Nur Empfang erfasst",
        received["receipt"] == "CONFIRMED"
        and received["understanding"] == "NOT_CONFIRMED",
    )

    understood = record_response(warning, "received_understood")

    check(
        "Verstaendnis nur als Selbstauskunft erfasst",
        understood["understanding"] == "SELF_DECLARED"
        and understood["understanding_verified"] is False,
    )

    not_understood = record_response(
        warning, "received_not_understood"
    )

    check(
        "Nichtverstehen getrennt erfasst",
        not_understood["receipt"] == "CONFIRMED"
        and not_understood["understanding"] == "NOT_UNDERSTOOD",
    )

    check(
        "Originalwarnung unveraendert",
        warning["response"] is None
        and warning["receipt"] == "NOT_CONFIRMED",
    )

    changed = deepcopy(warning)
    changed["message"] = "Andere Warnung."

    try:
        record_response(changed, "received")
    except ValueError:
        tamper_rejected = True
    else:
        tamper_rejected = False

    check(
        "Veraenderter Warnungsinhalt abgewiesen",
        tamper_rejected,
    )

    try:
        record_response(warning, "automatic_confirmation")
    except ValueError:
        invalid_rejected = True
    else:
        invalid_rejected = False

    check(
        "Erfundene Antwort abgewiesen",
        invalid_rejected,
    )

    try:
        record_response(received, "received_understood")
    except ValueError:
        second_rejected = True
    else:
        second_rejected = False

    check(
        "Nachtraegliche zweite Antwort abgewiesen",
        second_rejected,
    )

    check(
        "Keine Handlungssperre",
        all(
            record["action_blocked"] is False
            for record in (warning, received, understood, not_understood)
        ),
    )

    print()
    print(f"BESTANDEN: {sum(results)}/{len(results)}")
    print("KEIN MODELLSTART")
    print("KEINE DAUERHAFTE PROTOKOLLSPEICHERUNG")
    print("KEIN ZUSTELLUNGSNACHWEIS BEHAUPTET")
    print("KEINE HANDLUNGSSPERRE")

    return 0 if all(results) else 1


if __name__ == "__main__":
    raise SystemExit(selftest())
