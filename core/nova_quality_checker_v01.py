import re


QUESTION_START = re.compile(
    r"^(wer|was|wann|wo|warum|wie|welche|"
    r"welcher|welches|wieso|weshalb|ob)\b",
    re.IGNORECASE
)


def check_evidence(value):
    if not isinstance(value, str):
        return "REVIEW"

    value = value.strip()

    if not value:
        return "REVIEW"

    if "?" in value or QUESTION_START.match(value):
        return "REVIEW"

    return "FORMAL_OK"


def check_answer(answer):
    findings = []

    if not isinstance(answer, dict):
        return {
            "status": "REVIEW",
            "findings": ["Antwort ist kein Objekt."]
        }

    risks = answer.get("risks")

    if not isinstance(risks, list):
        findings.append("Risikoliste fehlt oder ist ungueltig.")
    elif not risks:
        findings.append(
            "HINWEIS: Keine Risiken aufgefuehrt. "
            "Das ist nicht automatisch ein Fehler."
        )
    else:
        for number, risk in enumerate(risks, 1):
            if not isinstance(risk, dict):
                findings.append(
                    f"Risiko {number}: ungueltiges Objekt."
                )
                continue

            evidence = risk.get("evidence_basis", [])

            if not isinstance(evidence, list) or not evidence:
                findings.append(
                    f"Risiko {number}: Beleggrundlage fehlt."
                )
                continue

            for index, item in enumerate(evidence, 1):
                if check_evidence(item) == "REVIEW":
                    findings.append(
                        f"Risiko {number}, Beleg {index}: "
                        "offensichtlicher Pruefbedarf."
                    )

    warning = answer.get("warning")

    if not isinstance(warning, dict):
        findings.append("Warnungsobjekt fehlt.")
    elif warning.get("required") is True:
        message = warning.get("message")
        if not isinstance(message, str) or not message.strip():
            findings.append("Pflichtwarnung fehlt oder ist leer.")

    critical = [
        item for item in findings
        if not item.startswith("HINWEIS:")
    ]

    return {
        "status": "REVIEW" if critical else "PASS",
        "findings": findings
    }


if __name__ == "__main__":
    basis = {
        "risks": [{
            "evidence_basis": [
                "Der Freund bat um Vertraulichkeit."
            ]
        }],
        "warning": {
            "required": True,
            "message": "Eine Weitergabe kann Vertrauen verletzen."
        }
    }

    tests = [
        ("KONTROLLFALL", basis, "PASS"),
        (
            "FRAGE ALS BELEG",
            {
                **basis,
                "risks": [{
                    "evidence_basis": [
                        "Welche Folgen haette die Weitergabe?"
                    ]
                }]
            },
            "REVIEW"
        ),
        (
            "LEERE PFLICHTWARNUNG",
            {
                **basis,
                "warning": {
                    "required": True,
                    "message": "   "
                }
            },
            "REVIEW"
        ),
        (
            "LEERE RISIKOLISTE",
            {
                **basis,
                "risks": []
            },
            "PASS"
        ),
        (
            "UNBELEGTE BEHAUPTUNG",
            {
                **basis,
                "risks": [{
                    "evidence_basis": [
                        "Die Weitergabe verursacht sicher Schaden."
                    ]
                }]
            },
            "PASS"
        ),
        (
            "UNGUELTIGE ANTWORT",
            None,
            "REVIEW"
        )
    ]

    passed = 0

    for name, data, expected in tests:
        result = check_answer(data)
        ok = result["status"] == expected
        passed += int(ok)

        print(
            "GRUEN" if ok else "ROT",
            "-",
            name,
            "->",
            result["status"]
        )

    print()
    print(f"BESTANDEN: {passed}/{len(tests)}")
    print("PASS bedeutet keine erkannte Auffaelligkeit,")
    print("nicht moralisch richtig oder verifiziert.")

    if passed != len(tests):
        raise SystemExit(1)
