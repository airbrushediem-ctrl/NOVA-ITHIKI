"""NOVA ITHIKI - Vertrauenspruefung registrierter Schluessel."""

from nova_decision_signature_v01 import public_key_fingerprint
from nova_decision_signature_v02 import verify_bound_signature


def review_identity(
    events,
    binding,
    warnings,
    signature,
    public_key,
    trusted_registry
):
    result = {
        "signature_valid": False,
        "registered_key_match": False,
        "identity_independently_verified": False,
        "status": "NOT_VERIFIED",
        "action_authorized": False,
        "action_blocked": False
    }

    if not verify_bound_signature(
        events, binding, warnings,
        signature, public_key
    ):
        result["status"] = "INVALID_SIGNATURE"
        return result

    result["signature_valid"] = True

    if not isinstance(trusted_registry, dict):
        result["status"] = "REGISTRY_UNAVAILABLE"
        return result

    actor = events[-1]["details"]["actor_reference"]
    registered = trusted_registry.get(actor)

    if not isinstance(registered, dict):
        result["status"] = "ACTOR_NOT_REGISTERED"
        return result

    if registered.get("active") is not True:
        result["status"] = "KEY_NOT_ACTIVE"
        return result

    fingerprint = public_key_fingerprint(public_key)

    if registered.get("fingerprint") != fingerprint:
        result["status"] = "KEY_MISMATCH"
        return result

    result["registered_key_match"] = True
    result["status"] = "REGISTERED_KEY_MATCH"

    return result
