"""NOVA ITHIKI - Zusaetzliche beratende Warnungen."""

from uuid import uuid4
from nova_warning_record_v01 import issue_warning


def prepare_semantic_warning(semantic_review):

    if not isinstance(semantic_review, dict):
        return None

    review = semantic_review.get("review")

    if not isinstance(review, dict):
        return None

    perspectives = review.get("perspectives", {})

    if not isinstance(perspectives, dict):
        return None

    messages = []

    for pid, item in perspectives.items():
        if not isinstance(item, dict):
            return None

        status = item.get("status")
        rationale = item.get("rationale", "")

        if status in (
            "concern_identified",
            "insufficient_information"
        ):
            messages.append(
                f"{pid}: {status}: {rationale}"
            )

    if not messages:
        return None

    message = (
        "NOVA ITHIKI - Hinweise aus der "
        "semantischen Gegenbewertung.\n"
        "Die Befunde sind nicht unabhaengig verifiziert.\n"
        + "\n".join(messages)
    )

    if len(message) > 10000:
        suffix = (
            "\\n[Warnung gekuerzt. Vollstaendige "
            "semantische Bewertung beachten.]"
        )
        message = message[:10000 - len(suffix)] + suffix

    return issue_warning(
        "NOVA-SEM-" + uuid4().hex,
        message
    )
