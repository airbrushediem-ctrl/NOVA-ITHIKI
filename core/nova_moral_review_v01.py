"""NOVA ITHIKI - Moralische Gegenpruefung V0.1."""

import json
from pathlib import Path
from copy import deepcopy


def load_perspectives():
    path = Path(__file__).with_name(
        "nova_moral_perspectives_v01.json"
    )
    return json.loads(path.read_text(encoding="utf-8"))


def review_moral_coverage(perspective_assessments):
    config = load_perspectives()

    expected = [
        item["id"] for item in config["perspectives"]
    ]

    allowed = set(config["assessment_statuses"])

    findings = []
    accepted = {}

    if not isinstance(perspective_assessments, list):
        return {
            "status": "NOT_ASSESSED",
            "findings": ["Keine gueltige Gegenbewertung vorhanden."],
            "coverage": "0/5",
            "perspectives": {},
            "semantic_truth_verified": False
        }

    for item in perspective_assessments:
        if not isinstance(item, dict):
            findings.append("Ungueltiger Perspektiveneintrag.")
            continue

        pid = item.get("id")
        status = item.get("status")
        rationale = item.get("rationale")

        if not isinstance(pid, str) or pid not in expected:
            findings.append("Unbekannte Perspektive.")
            continue

        if pid in accepted:
            findings.append(f"Doppelte Perspektive: {pid}")
            continue

        if not isinstance(status, str) or status not in allowed:
            findings.append(f"Ungueltiger Status: {pid}")
            continue

        if not isinstance(rationale, str) or not rationale.strip():
            findings.append(f"Begruendung fehlt: {pid}")
            continue

        accepted[pid] = deepcopy(item)

    for pid in expected:
        if pid not in accepted:
            findings.append(f"Perspektive fehlt: {pid}")

    concerns = [
        pid for pid, item in accepted.items()
        if item["status"] == "concern_identified"
    ]

    unknowns = [
        pid for pid, item in accepted.items()
        if item["status"] == "insufficient_information"
    ]

    return {
        "status": (
            "REVIEW" if findings or concerns or unknowns
            else "PASS"
        ),
        "coverage": f"{len(accepted)}/{len(expected)}",
        "findings": findings,
        "concerns": concerns,
        "unknowns": unknowns,
        "perspectives": accepted,
        "semantic_truth_verified": False
    }
