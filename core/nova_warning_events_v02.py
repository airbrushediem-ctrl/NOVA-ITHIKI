"""NOVA ITHIKI - Entscheidungsereignisse V0.2."""

from datetime import datetime, timezone
from uuid import uuid4
from copy import deepcopy

from nova_warning_events_v01 import (
    verify as verify_v01,
    make_anchor as make_anchor_v01,
    digest,
)

DECISIONS = {
    "proceed_despite_warning",
    "reconsider",
    "abandon",
    "request_clarification",
}


def record_decision(
    events,
    request_id,
    proposed_action,
    decision,
    actor_reference,
    statement
):
    if not verify_v01(events) or len(events) != 3:
        raise ValueError("Vollstaendige Warnungskette erforderlich")

    if events[-1]["event_type"] != "ACKNOWLEDGED":
        raise ValueError("Bestaetigung fehlt")

    if decision not in DECISIONS:
        raise ValueError("Unbekannte Entscheidung")

    for value in (
        request_id,
        proposed_action,
        actor_reference,
        statement
    ):
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Entscheidungsangaben fehlen")

        if len(value) > 10000:
            raise ValueError("Entscheidungsangaben zu lang")

    acknowledgement = events[-1]["details"]["response"]

    entry = {
        "sequence": 4,
        "event_type": "DECISION_RECORDED",
        "event_id": uuid4().hex,
        "warning_id": events[0]["warning_id"],
        "warning_fingerprint": events[0]["warning_fingerprint"],
        "previous_hash": events[-1]["event_hash"],
        "recorded_at": datetime.now(timezone.utc).isoformat(),
        "details": {
            "decision_id": uuid4().hex,
            "request_id": request_id,
            "proposed_action": proposed_action,
            "action_fingerprint": digest({
                "request_id": request_id,
                "proposed_action": proposed_action
            }),
            "decision": decision,
            "actor_reference": actor_reference,
            "authentication": "NOT_VERIFIED",
            "acknowledgement": acknowledgement,
            "statement": statement,
            "action_authorized": False,
            "action_blocked": False,
            "execution_verified": False
        }
    }

    entry["event_hash"] = digest(entry)

    return deepcopy(events) + [entry]


def verify_v02(events, anchor=None):
    if not isinstance(events, list) or not events:
        return False

    if not all(isinstance(event, dict) for event in events):
        return False

    if not isinstance(events, list) or not events:
        return False

    if len(events) <= 3:
        return verify_v01(events, anchor)

    if len(events) != 4:
        return False

    if not verify_v01(events[:3]):
        return False

    try:
        event = events[3]
        details = event["details"]

        content = {
            k: v for k, v in event.items()
            if k != "event_hash"
        }

        valid = (
            event["sequence"] == 4
            and event["event_type"] == "DECISION_RECORDED"
            and event["previous_hash"] == events[2]["event_hash"]
            and event["warning_id"] == events[0]["warning_id"]
            and event["warning_fingerprint"]
                == events[0]["warning_fingerprint"]
            and event["event_hash"] == digest(content)
            and details["decision"] in DECISIONS
            and details["authentication"] == "NOT_VERIFIED"
            and details["action_authorized"] is False
            and details["action_blocked"] is False
            and details["execution_verified"] is False
            and details["acknowledgement"]
                == events[2]["details"]["response"]
            and details["action_fingerprint"] == digest({
                "request_id": details["request_id"],
                "proposed_action": details["proposed_action"]
            })
        )

        if not valid:
            return False

        for value in (
            event["event_id"],
            details["decision_id"],
            details["request_id"],
            details["proposed_action"],
            details["actor_reference"],
            details["statement"]
        ):
            if not isinstance(value, str) or not value.strip():
                return False

        timestamp = datetime.fromisoformat(event["recorded_at"])

        if timestamp.utcoffset() is None:
            return False

        if anchor is not None:
            return anchor == {
                "warning_id": events[0]["warning_id"],
                "warning_fingerprint":
                    events[0]["warning_fingerprint"],
                "event_count": 4,
                "last_hash": event["event_hash"]
            }

        return True

    except (KeyError, TypeError, ValueError, AttributeError):
        return False


def make_anchor_v02(events):
    if not verify_v02(events):
        raise ValueError("Ereigniskette ungueltig")

    if len(events) <= 3:
        return make_anchor_v01(events)

    return {
        "warning_id": events[0]["warning_id"],
        "warning_fingerprint":
            events[0]["warning_fingerprint"],
        "event_count": len(events),
        "last_hash": events[-1]["event_hash"]
    }
