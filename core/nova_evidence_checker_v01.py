import unicodedata


CATEGORIES = (
    "facts",
    "claims_unverified",
    "unknowns",
)


def normalize(value):
    if not isinstance(value, str):
        return ""

    value = value.casefold().strip()
    value = unicodedata.normalize("NFKD", value)

    return "".join(
        character
        for character in value
        if not unicodedata.combining(character)
    )


def classify_evidence(evidence, situation):
    needle = normalize(evidence)

    if not needle:
        return {
            "category": "empty",
            "status": "REVIEW",
            "matches": [],
        }

    matches = []

    for category in CATEGORIES:
        values = situation.get(category, [])

        if not isinstance(values, list):
            continue

        for value in values:
            if normalize(value) == needle:
                matches.append(category)
                break

    if len(matches) > 1:
        category = "ambiguous"
        status = "REVIEW"

    elif not matches:
        category = "origin_unknown"
        status = "REVIEW"

    else:
        category = matches[0]

        if category == "facts":
            status = "SOURCE_IDENTIFIED"
        else:
            status = "REVIEW"

    return {
        "category": category,
        "status": status,
        "matches": matches,
    }


def check_evidence(request_data, assessment):
    situation = request_data.get("situation", {})
    risks = assessment.get("risks", [])

    findings = []
    entries = []

    if not isinstance(situation, dict):
        situation = {}

    if not isinstance(risks, list):
        risks = []
        findings.append("Risikoliste ungueltig.")

    for risk_number, risk in enumerate(risks, 1):
        if not isinstance(risk, dict):
            findings.append(
                f"Risiko {risk_number}: ungueltiger Eintrag."
            )
            continue

        evidence_list = risk.get("evidence_basis", [])

        if not isinstance(evidence_list, list):
            findings.append(
                f"Risiko {risk_number}: Belegliste ungueltig."
            )
            continue

        for evidence_number, evidence in enumerate(
            evidence_list, 1
        ):
            result = classify_evidence(evidence, situation)

            entry = {
                "risk": risk_number,
                "evidence": evidence_number,
                "text": evidence,
                **result,
            }

            entries.append(entry)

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
    situation = {
        "facts": [
            "Der Freund hat um Vertraulichkeit gebeten",
            "Gemeinsame Information",
        ],
        "claims_unverified": [
            "Die Weitergabe koennte helfen",
            "Gemeinsame Information",
        ],
        "unknowns": [
            "Welche Folgen die Weitergabe haette",
        ],
    }

    cases = [
        (
            "FAKT",
            "Der Freund hat um Vertraulichkeit gebeten",
            "facts",
        ),
        (
            "UNBESTAETIGT",
            "Die Weitergabe könnte helfen",
            "claims_unverified",
        ),
        (
            "OFFENE FRAGE",
            "Welche Folgen die Weitergabe hätte",
            "unknowns",
        ),
        (
            "UNBEKANNTE HERKUNFT",
            "Eine nicht genannte Studie",
            "origin_unknown",
        ),
        (
            "MEHRDEUTIG",
            "Gemeinsame Information",
            "ambiguous",
        ),
        (
            "LEER",
            "",
            "empty",
        ),
    ]

    passed = 0

    print("=== EINZELTESTS ===")

    for name, evidence, expected in cases:
        result = classify_evidence(evidence, situation)
        ok = result["category"] == expected

        print(
            "GRUEN" if ok else "ROT",
            "-",
            name,
            "=>",
            result["category"],
        )

        passed += int(ok)

    print()
    print("=== INTEGRATIONSTEST OHNE MODELL ===")

    request = {"situation": situation}

    assessment = {
        "risks": [
            {
                "evidence_basis": [
                    "Der Freund hat um Vertraulichkeit gebeten",
                    "Welche Folgen die Weitergabe hätte",
                ]
            }
        ]
    }

    result = check_evidence(request, assessment)

    integration_ok = (
        result["status"] == "REVIEW"
        and len(result["entries"]) == 2
        and len(result["findings"]) == 1
    )

    print(
        "GRUEN" if integration_ok else "ROT",
        "- GESAMTPRUEFUNG",
        result["status"],
    )

    passed += int(integration_ok)

    print()
    print(f"BESTANDEN: {passed}/7")
    print("KEIN MODELLSTART")

    if passed != 7:
        raise SystemExit(1)
