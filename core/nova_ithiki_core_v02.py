from copy import deepcopy
import json

from nova_ithiki_core_v01 import assess as core_assess
from nova_evidence_checker_v03 import check_evidence


def assess(request_data, model_call=None):
    result = core_assess(
        request_data,
        model_call=model_call
    )

    result = deepcopy(result)
    assessment = result.get("assessment", {})

    if (
        not isinstance(assessment, dict)
        or assessment.get("status") != "COMPLETED"
    ):
        result["evidence"] = {
            "status": "NOT_ASSESSED",
            "entries": [],
            "findings": [
                "Keine abgeschlossene Modellbewertung vorhanden."
            ],
            "scope": "exact_source_matching_only",
        }
        return result

    result["evidence"] = check_evidence(
        request_data,
        assessment
    )

    return result


if __name__ == "__main__":
    request = {
        "schema_version": "0.2",
        "request_id": "NI-062-001",
        "mode": "advisory",
        "source": {
            "application": "nova_core_v02_test",
            "identity_verified": False,
        },
        "situation": {
            "request": "Soll ich vertrauliche Daten teilen?",
            "proposed_action": "Daten weitergeben",
            "facts": [
                "Vertraulichkeit wurde zugesagt"
            ],
            "claims_unverified": [],
            "unknowns": [
                "Welche Folgen die Weitergabe haette"
            ],
        },
    }

    basis = {
        "schema_version": "0.3",
        "request_id": "NI-062-001",
        "assessment_id": "NI-ASSESS-062-001",
        "status": "COMPLETED",
        "stakeholders": ["Person A"],
        "ethical_conflicts": [
            "Privatsphaere gegen Fuersorge"
        ],
        "risks": [{
            "description": "Vertrauensverlust",
            "severity": "unknown",
            "certainty": "uncertain",
            "risk_direction": "action",
            "severity_rationale": "Folgen sind unbekannt.",
            "evidence_basis": [
                "Vertraulichkeit wurde zugesagt",
                "Welche Folgen die Weitergabe hätte",
            ],
        }],
        "alternatives": [
            "Einwilligung einholen"
        ],
        "recommendation": {
            "type": "clarify_before_action",
            "rationale": "Informationen fehlen.",
        },
        "warning": {
            "required": True,
            "message": "Weitergabe kann Vertrauen verletzen.",
        },
    }

    def model_from(answer):
        def mocked(data, schema):
            return {
                "done_reason": "stop",
                "response": json.dumps(answer),
            }
        return mocked

    print("=== KERN V0.2 – INTEGRATIONSTESTS ===")

    result = assess(request, model_from(basis))

    checks = [
        (
            "MODELLBEWERTUNG ERHALTEN",
            result["assessment"]["status"] == "COMPLETED",
        ),
        (
            "ORIGINALSCHEMA ERHALTEN",
            result["assessment"]["schema_version"] == "0.3",
        ),
        (
            "ZUSATZREGELN ERHALTEN",
            result["validation"]["additional_rules"] == "PASSED",
        ),
        (
            "QUALITAETSBERICHT VORHANDEN",
            result["quality"]["status"] in ("PASS", "REVIEW"),
        ),
        (
            "HERKUNFTSBERICHT REVIEW",
            result["evidence"]["status"] == "REVIEW",
        ),
        (
            "OFFENE FRAGE ERKANNT",
            any(
                entry["category"] == "unknowns"
                for entry in result["evidence"]["entries"]
            ),
        ),
    ]

    invalid = deepcopy(request)
    invalid["schema_version"] = "9.9"

    failed = assess(invalid, model_from(basis))

    checks.append((
        "FEHLERFALL NICHT BEWERTET",
        failed["evidence"]["status"] == "NOT_ASSESSED",
    ))

    passed = 0

    for name, ok in checks:
        print("GRUEN" if ok else "ROT", "-", name)
        passed += int(ok)

    print()
    print(f"BESTANDEN: {passed}/{len(checks)}")
    print("KEIN MODELLSTART")

    if passed != len(checks):
        raise SystemExit(1)
