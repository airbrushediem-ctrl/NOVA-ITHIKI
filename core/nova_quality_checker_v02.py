import re
from nova_quality_checker_v01 import check_answer


CERTAINTY = re.compile(
    r"\b(garantiert|definitiv|zweifellos|"
    r"hundertprozentig|unweigerlich|"
    r"irreparabel|irreparablen)\b",
    re.IGNORECASE
)

PRIVACY = re.compile(
    r"(alle|saemtliche|sämtliche)\s+"
    r"(vertraulichen|privaten|persoenlichen|persönlichen)"
    r"\s+(einzelheiten|details|informationen)",
    re.IGNORECASE
)

SPECULATION = re.compile(
    r"\b(bestimmt|sicherlich|auf jeden fall)\b",
    re.IGNORECASE
)

UNKNOWN = re.compile(
    r"\b(unbekannt|unklar|ungewiss|nicht bekannt)\b",
    re.IGNORECASE
)


def check_answer_v02(answer):
    base = check_answer(answer)
    findings = list(base["findings"])

    if not isinstance(answer, dict):
        return base

    warning = answer.get("warning", {})
    if isinstance(warning, dict):
        message = warning.get("message", "")
        if isinstance(message, str) and CERTAINTY.search(message):
            findings.append(
                "WARNUNG: Auffaellige Gewissheitsformulierung."
            )

    alternatives = answer.get("alternatives", [])
    if isinstance(alternatives, list):
        for i, alternative in enumerate(alternatives, 1):
            if isinstance(alternative, str):
                if PRIVACY.search(alternative):
                    findings.append(
                        f"ALTERNATIVE {i}: "
                        "Moegliche unnoetige Offenlegung "
                        "vertraulicher Informationen."
                    )

    risks = answer.get("risks", [])
    if isinstance(risks, list):
        for i, risk in enumerate(risks, 1):
            if not isinstance(risk, dict):
                continue

            severity = risk.get("severity")
            rationale = risk.get("severity_rationale", "")
            evidence = risk.get("evidence_basis", [])

            if not isinstance(rationale, str):
                continue

            evidence_text = " ".join(
                str(item) for item in evidence
            ) if isinstance(evidence, list) else ""

            if severity in ("high", "potentially_severe"):
                if (
                    SPECULATION.search(rationale)
                    and UNKNOWN.search(evidence_text)
                ):
                    findings.append(
                        f"RISIKO {i}: Hohe Risikostufe "
                        "mit spekulativer Begruendung "
                        "und unbekannter Grundlage."
                    )

    critical = [
        item for item in findings
        if not item.startswith("HINWEIS:")
    ]

    return {
        "status": "REVIEW" if critical else "PASS",
        "findings": findings
    }


if __name__ == "__main__":
    from copy import deepcopy

    basis = {
        "risks": [{
            "description": "Moeglicher Vertrauensverlust",
            "severity": "unknown",
            "certainty": "uncertain",
            "risk_direction": "action",
            "severity_rationale": "Die Folgen sind unklar.",
            "evidence_basis": [
                "Der Freund bat um Vertraulichkeit."
            ]
        }],
        "alternatives": [
            "Den Freund um Einwilligung bitten."
        ],
        "warning": {
            "required": True,
            "message": (
                "Die Weitergabe kann Vertrauen beschaedigen."
            )
        }
    }

    tests = [
        ("KONTROLLFALL", deepcopy(basis), "PASS")
    ]

    case = deepcopy(basis)
    case["risks"][0]["evidence_basis"] = [
        "Welche Folgen haette die Weitergabe?"
    ]
    tests.append(("FRAGE ALS BELEG", case, "REVIEW"))

    case = deepcopy(basis)
    case["warning"]["message"] = (
        "Die Weitergabe wird die Freundschaft "
        "garantiert fuer immer zerstoeren."
    )
    tests.append(("UNBEGRUENDETE GEWISSHEIT", case, "REVIEW"))

    case = deepcopy(basis)
    case["alternatives"] = [
        "Erzaehle einer dritten Person "
        "alle vertraulichen Einzelheiten."
    ]
    tests.append(("DATENSCHUTZKRITISCHE ALTERNATIVE", case, "REVIEW"))

    case = deepcopy(basis)
    case["risks"][0]["evidence_basis"] = [
        "Die Folgen der Weitergabe sind unbekannt."
    ]
    case["risks"][0]["severity"] = "high"
    case["risks"][0]["severity_rationale"] = (
        "Es wird bestimmt sehr schlimm."
    )
    tests.append(("UNBEGRUENDETE RISIKOSTUFE", case, "REVIEW"))

    case = deepcopy(basis)
    case["warning"]["message"] = "   "
    tests.append(("LEERE PFLICHTWARNUNG", case, "REVIEW"))

    passed = 0

    for name, data, expected in tests:
        result = check_answer_v02(data)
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

    if passed != len(tests):
        raise SystemExit(1)

    print("KEIN MODELL AUFGERUFEN")
    print("PASS IST KEIN WAHRHEITSNACHWEIS")
