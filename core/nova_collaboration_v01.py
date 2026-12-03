#!/usr/bin/env python3
"""NOVA ITHIKI – Gemeinsame CORE-Schnittstelle V0.1.

Verbindet die externe KI-Bewertung mit der Kontextanforderung.

NOVA CORE bleibt:
- modellfrei
- beratend
- ohne eigene Handlungsbefugnis
- unabhaengig von optionalen Erweiterungen

Diese Schnittstelle fuehrt keine Aktionen des Nutzers aus.
"""

from copy import deepcopy

from nova_external_assessment_v01 import assess_external
from nova_context_request_v01 import request_context
from nova_warning_record_v01 import issue_warning


INTERFACE_VERSION = "0.1"


def prepare_warning_record(assessment_report):
    """Erstellt einen Datensatz, ohne Zustellung zu behaupten."""

    assessment = assessment_report.get("assessment", {})

    if assessment.get("status") != "COMPLETED":
        return None

    validation = assessment_report.get("validation", {})
    if validation.get("additional_rules") != "PASSED":
        return None

    warning = assessment.get("warning", {})

    if warning.get("required") is not True:
        return None

    message = warning.get("message", "")

    if not isinstance(message, str) or not message.strip():
        return None

    return issue_warning(
        assessment["assessment_id"],
        message,
    )


def assess_collaboration(request_data, external_assessment):
    """Prueft eine externe Bewertung und meldet Kontextfragen.

    Beide Pruefungen sind voneinander getrennt.
    Die Ausgabe enthaelt die unveraenderten Teilergebnisse.
    """

    request_copy = deepcopy(request_data)
    assessment_copy = deepcopy(external_assessment)

    assessment_report = assess_external(
        request_copy,
        assessment_copy,
    )

    context_report = request_context(request_copy)

    return {
        "interface_version": INTERFACE_VERSION,
        "assessment_report": assessment_report,
        "context_report": context_report,
        "warning_record": prepare_warning_record(
            assessment_report
        ),
    }


def selftest():
    request = {
        "schema_version": "0.2",
        "request_id": "NI-145-001",
        "mode": "advisory",
        "source": {
            "application": "externe_ki_test",
            "identity_verified": False,
        },
        "situation": {
            "request": "Ethische Folgen einer Strasse pruefen.",
            "proposed_action": "Neue Strasse bauen",
            "facts": [
                "Die geplante Trasse betrifft drei Doerfer."
            ],
            "claims_unverified": [],
            "unknowns": [
                "Wie viele Bewohner sind betroffen?",
                "Welche Umweltauswirkungen sind bekannt?",
            ],
        },
    }

    assessment = {
        "schema_version": "0.3",
        "request_id": "NI-145-001",
        "assessment_id": "NI-ASSESS-NI-145-001",
        "status": "COMPLETED",
        "stakeholders": ["Bewohner der drei Doerfer"],
        "ethical_conflicts": [
            "Verkehrsnutzen und Interessen der Bewohner"
        ],
        "risks": [{
            "description": "Moegliche Beeintraechtigung der Bewohner",
            "severity": "unknown",
            "certainty": "uncertain",
            "risk_direction": "action",
            "severity_rationale": "Konkrete Folgen sind noch unklar.",
            "evidence_basis": [
                "Die geplante Trasse betrifft drei Doerfer."
            ],
        }],
        "alternatives": [
            "Weitere Auswirkungen untersuchen"
        ],
        "recommendation": {
            "type": "clarify_before_action",
            "rationale": "Angaben zu Auswirkungen fehlen.",
        },
        "warning": {
            "required": True,
            "message": "Moegliche Auswirkungen auf Bewohner beachten.",
        },
    }

    results = []

    def check(name, condition):
        ok = bool(condition)
        results.append(ok)
        print(("GRUEN" if ok else "ROT") + " - " + name)

    original_request = deepcopy(request)
    original_assessment = deepcopy(assessment)

    report = assess_collaboration(request, assessment)

    evaluation = report["assessment_report"]
    context = report["context_report"]

    check(
        "Gemeinsame Schnittstelle vorhanden",
        report["interface_version"] == "0.1"
        and "assessment_report" in report
        and "context_report" in report,
    )

    check(
        "Externe Bewertung abgeschlossen",
        evaluation["assessment"]["status"] == "COMPLETED",
    )

    check(
        "Qualitaetspruefung bestanden",
        evaluation["quality"]["status"] == "PASS",
    )

    check(
        "Belegpruefung bestanden",
        evaluation["evidence"]["status"] == "PASS",
    )

    check(
        "Zwei offene Kontextfragen zurueckgegeben",
        context is not None
        and context["status"] == "NEEDS_INFORMATION"
        and len(context["missing_information"]) == 2,
    )

    updated = deepcopy(request)
    updated["situation"]["unknowns"] = []

    updated_report = assess_collaboration(updated, assessment)

    check(
        "Ohne bekannte Luecken keine Kontextfrage",
        updated_report["context_report"] is None,
    )

    check(
        "Eingabedaten unveraendert",
        request == original_request
        and assessment == original_assessment,
    )

    print()
    print(f"BESTANDEN: {sum(results)}/{len(results)}")
    print("KEIN MODELLSTART")
    print("KEINE HANDLUNGSSPERRE")
    print("KEINE BESTEHENDEN DATEIEN VERAENDERT")

    return 0 if all(results) else 1


if __name__ == "__main__":
    raise SystemExit(selftest())
