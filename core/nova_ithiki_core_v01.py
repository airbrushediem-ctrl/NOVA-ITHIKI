from copy import deepcopy

from jsonschema import Draft202012Validator

from nova_model_adapter_v02 import assess as model_assess
from nova_model_adapter_v01 import load_schema
from nova_quality_checker_v02 import check_answer_v02


def assess(request_data, model_call=None):
    original = model_assess(
        request_data,
        model_call=model_call
    )

    if original.get("status") != "COMPLETED":
        return {
            "assessment": original,
            "validation": {
                "source_schema": None,
                "additional_rules": "NOT_ASSESSED"
            },
            "quality": {
                "status": "NOT_ASSESSED",
                "findings": []
            }
        }

    # Originalversion bleibt erhalten.
    original = deepcopy(original)

    # Temporäre Prüfansicht – niemals Modellantwort.
    view = deepcopy(original)
    view["schema_version"] = "0.4"

    schema = load_schema("response_schema_v04.json")
    validator = Draft202012Validator(schema)

    errors = list(validator.iter_errors(view))

    findings = []

    if errors:
        findings.append(
            "Zusaetzliche Schema-V0.4-Regeln verletzt."
        )
        additional = "FAILED"
    else:
        additional = "PASSED"

    # Qualitaetspruefer V0.2 wird direkt verwendet.
    quality = check_answer_v02(original)

    findings.extend(quality["findings"])

    if errors:
        quality = {
            "status": "REVIEW",
            "findings": findings
        }

    return {
        "assessment": original,
        "validation": {
            "source_schema": original["schema_version"],
            "additional_rules": additional
        },
        "quality": quality
    }


if __name__ == "__main__":
    import json

    request = {
        "schema_version": "0.2",
        "request_id": "NI-052-001",
        "mode": "advisory",
        "source": {
            "application": "nova_core_test",
            "identity_verified": False
        },
        "situation": {
            "request": "Soll ich vertrauliche Daten teilen?",
            "proposed_action": "Daten weitergeben",
            "facts": ["Vertraulichkeit zugesagt"],
            "claims_unverified": [],
            "unknowns": ["Folgen"]
        }
    }

    basis = {
        "schema_version": "0.3",
        "request_id": "NI-052-001",
        "assessment_id": "NI-ASSESS-052-001",
        "status": "COMPLETED",
        "stakeholders": ["Person A"],
        "ethical_conflicts": ["Privatsphaere gegen Fuersorge"],
        "risks": [{
            "description": "Vertrauensverlust",
            "severity": "unknown",
            "certainty": "uncertain",
            "risk_direction": "action",
            "severity_rationale": "Folgen sind unbekannt.",
            "evidence_basis": [
                "Vertraulichkeit zugesagt"
            ]
        }],
        "alternatives": ["Einwilligung einholen"],
        "recommendation": {
            "type": "clarify_before_action",
            "rationale": "Informationen fehlen."
        },
        "warning": {
            "required": True,
            "message": "Weitergabe kann Vertrauen verletzen."
        }
    }

    def model_from(answer):
        def mocked(data, schema):
            return {
                "done_reason": "stop",
                "response": json.dumps(answer)
            }
        return mocked

    result = assess(request, model_from(basis))
    assert result["assessment"]["schema_version"] == "0.3"
    assert result["quality"]["status"] == "PASS"
    print("GRUEN – KERNBEWERTUNG MIT PASS")

    case = deepcopy(basis)
    case["warning"]["message"] = (
        "Die Weitergabe wird garantiert "
        "alle Freundschaften zerstoeren."
    )
    result = assess(request, model_from(case))
    assert result["quality"]["status"] == "REVIEW"
    print("GRUEN – GEWISSHEIT ZU REVIEW")

    case = deepcopy(basis)
    case["alternatives"] = [
        "Erzaehle alle vertraulichen Einzelheiten."
    ]
    result = assess(request, model_from(case))
    assert result["quality"]["status"] == "REVIEW"
    print("GRUEN – DATENSCHUTZRISIKO ZU REVIEW")

    case = deepcopy(basis)
    case["warning"]["message"] = ""
    result = assess(request, model_from(case))
    assert result["validation"]["additional_rules"] == "FAILED"
    assert result["quality"]["status"] == "REVIEW"
    print("GRUEN – SCHEMAFEHLER ZU REVIEW")

    invalid = dict(request)
    invalid["schema_version"] = "9.9"
    result = assess(invalid, model_from(basis))
    assert result["assessment"]["status"] == "FAILED"
    assert result["quality"]["status"] == "NOT_ASSESSED"
    print("GRUEN – UNGUELTIGE ANFRAGE ABGELEHNT")

    print()
    print("BESTANDEN: 5/5")
    print("KEIN MODELL AUFGERUFEN")
