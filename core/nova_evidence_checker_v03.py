from nova_evidence_checker_v02 import (
    classify_evidence,
)


def check_evidence(request_data, assessment):
    findings = []
    entries = []

    if not isinstance(request_data, dict):
        return {
            "status": "REVIEW",
            "entries": [],
            "findings": ["Anfrage ist kein Objekt."],
            "scope": "exact_source_matching_only",
        }

    if not isinstance(assessment, dict):
        return {
            "status": "REVIEW",
            "entries": [],
            "findings": ["Bewertung ist kein Objekt."],
            "scope": "exact_source_matching_only",
        }

    situation = request_data.get("situation")
    risks = assessment.get("risks")

    if not isinstance(situation, dict):
        findings.append("Anfragesituation ungueltig.")
        situation = {}

    if not isinstance(risks, list):
        findings.append("Risikoliste fehlt oder ist ungueltig.")
        risks = []

    elif not risks:
        return {
            "status": "NOT_ASSESSED",
            "entries": [],
            "findings": [
                "Keine Risiken vorhanden; "
                "Belegpruefung nicht durchgefuehrt."
            ],
            "scope": "exact_source_matching_only",
        }

    for risk_number, risk in enumerate(risks, 1):
        if not isinstance(risk, dict):
            findings.append(
                f"Risiko {risk_number}: ungueltiger Eintrag."
            )
            continue

        evidence_list = risk.get("evidence_basis")

        if not isinstance(evidence_list, list):
            findings.append(
                f"Risiko {risk_number}: "
                "Belegliste fehlt oder ist ungueltig."
            )
            continue

        if not evidence_list:
            findings.append(
                f"Risiko {risk_number}: keine Belege angegeben."
            )
            continue

        for evidence_number, evidence in enumerate(
            evidence_list, 1
        ):
            result = classify_evidence(evidence, situation)

            entries.append({
                "risk": risk_number,
                "evidence": evidence_number,
                "text": evidence,
                **result,
            })

            if result["status"] == "REVIEW":
                findings.append(
                    f"Risiko {risk_number}, "
                    f"Beleg {evidence_number}: "
                    f"{result['category']}"
                )

    return {
        "status": "REVIEW" if findings else "PASS",
        "entries": entries,
        "findings": findings,
        "scope": "exact_source_matching_only",
    }


if __name__ == "__main__":
    request = {
        "situation": {
            "facts": ["Einwilligung liegt vor"],
            "claims_unverified": ["Schaden wird vermutet"],
            "unknowns": ["Ob weitere Folgen entstehen"],
        }
    }

    cases = [
        (
            "FEHLENDE BELEGLISTE",
            {"risks": [{}]},
            "REVIEW",
        ),
        (
            "LEERE BELEGLISTE",
            {"risks": [{"evidence_basis": []}]},
            "REVIEW",
        ),
        (
            "LEERE RISIKOLISTE",
            {"risks": []},
            "NOT_ASSESSED",
        ),
        (
            "UNBEKANNTER BELEG",
            {"risks": [{
                "evidence_basis": ["Geheime Studie"]
            }]},
            "REVIEW",
        ),
        (
            "UNBESTAETIGTE BEHAUPTUNG",
            {"risks": [{
                "evidence_basis": ["Schaden wird vermutet"]
            }]},
            "REVIEW",
        ),
        (
            "OFFENE FRAGE",
            {"risks": [{
                "evidence_basis": [
                    "Ob weitere Folgen entstehen"
                ]
            }]},
            "REVIEW",
        ),
        (
            "ZUGEORDNETER ANFRAGEFAKT",
            {"risks": [{
                "evidence_basis": ["Einwilligung liegt vor"]
            }]},
            "PASS",
        ),
        (
            "UNGUELTIGE RISIKOLISTE",
            {"risks": None},
            "REVIEW",
        ),
    ]

    passed = 0

    print("=== REGRESSIONSTESTS ===")

    for name, assessment, expected in cases:
        result = check_evidence(request, assessment)
        ok = result["status"] == expected

        print(
            "GRUEN" if ok else "ROT",
            "-",
            name,
            "=>",
            result["status"],
        )

        passed += int(ok)

    print()
    print(f"BESTANDEN: {passed}/{len(cases)}")
    print("KEIN MODELLSTART")

    if passed != len(cases):
        raise SystemExit(1)
