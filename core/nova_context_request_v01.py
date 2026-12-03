#!/usr/bin/env python3
"""NOVA ITHIKI – Kontextanforderung V0.1.

Modellfrei, ohne Netzwerk und ohne Dateischreibzugriffe.
Uebernimmt bekannte offene Fragen aus einer gueltigen Anfrage.
Keine eigenstaendige semantische Erkennung neuer Wissensluecken.
Keine Handlungssperre.
"""

from copy import deepcopy
from jsonschema import Draft202012Validator

from nova_model_adapter_v01 import load_schema
from nova_request_validator_v01 import validate_request


def request_context(request_data):
    """Liefert eine Informationsanforderung oder None.

    Ungueltige Anfragen geben den vorhandenen Validierungsfehler
    zurueck. Gueltige Anfragen ohne offene Fragen geben None zurueck.
    """
    checked = validate_request(request_data)

    if not checked["valid"]:
        return deepcopy(checked["error"])

    unknowns = request_data["situation"]["unknowns"]

    questions = []
    seen = set()

    for item in unknowns:
        question = item.strip()

        if not question or question in seen:
            continue

        seen.add(question)
        questions.append(question)

    if not questions:
        return None

    result = {
        "schema_version": "0.2",
        "request_id": request_data["request_id"],
        "status": "NEEDS_INFORMATION",
        "error_code": "MISSING_INFORMATION",
        "message": "Bekannte offene Fragen zur ethischen Pruefung.",
        "retryable": True,
        "missing_information": questions,
    }

    Draft202012Validator(
        load_schema("error_schema_v02.json")
    ).validate(result)

    return result


def selftest():
    base = {
        "schema_version": "0.2",
        "request_id": "NI-143-001",
        "mode": "advisory",
        "source": {
            "application": "externe_ki",
            "identity_verified": False,
        },
        "situation": {
            "request": "Ethische Auswirkungen einer Strasse pruefen.",
            "proposed_action": "Neue Strasse planen",
            "facts": ["Die Trasse betrifft drei Doerfer."],
            "claims_unverified": [],
            "unknowns": [
                "Welche Bewohner sind betroffen?",
                "Welche Auswirkungen sind zu erwarten?",
            ],
        },
    }

    results = []

    def check(name, condition):
        ok = bool(condition)
        results.append(ok)
        print(("GRUEN" if ok else "ROT") + " - " + name)

    original = deepcopy(base)
    result = request_context(base)

    check(
        "Zwei Informationsfragen zurueckgegeben",
        isinstance(result, dict)
        and result.get("status") == "NEEDS_INFORMATION"
        and len(result.get("missing_information", [])) == 2,
    )

    check(
        "Originalanfrage unveraendert",
        base == original,
    )

    updated = deepcopy(base)
    updated["situation"]["facts"].append(
        "Die Auswirkungen auf Bewohner wurden untersucht."
    )
    updated["situation"]["unknowns"] = []

    check(
        "Ergaenzte Anfrage ohne offene Fragen",
        request_context(updated) is None,
    )

    duplicate = deepcopy(base)
    duplicate["situation"]["unknowns"] = [
        "Welche Bewohner sind betroffen?",
        " Welche Bewohner sind betroffen? ",
        "",
    ]

    duplicate_result = request_context(duplicate)

    check(
        "Doppelte und leere Fragen bereinigt",
        duplicate_result is not None
        and duplicate_result.get("missing_information")
        == ["Welche Bewohner sind betroffen?"],
    )

    invalid = deepcopy(base)
    invalid["schema_version"] = "9.9"

    invalid_result = request_context(invalid)

    check(
        "Ungueltige Anfrage abgefangen",
        isinstance(invalid_result, dict)
        and invalid_result.get("status") == "FAILED"
        and invalid_result.get("error_code") == "INVALID_REQUEST",
    )

    print()
    print(f"BESTANDEN: {sum(results)}/{len(results)}")
    print("KEIN OLLAMA-AUFRUF")
    print("KEIN EIGENES SPRACHMODELL")
    print("REFERENZKERN UNVERAENDERT")
    print("KEINE HANDLUNGSSPERRE")

    return 0 if all(results) else 1


if __name__ == "__main__":
    raise SystemExit(selftest())
