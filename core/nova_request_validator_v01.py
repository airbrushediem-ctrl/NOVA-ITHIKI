import json
from pathlib import Path

from jsonschema import Draft202012Validator


BASE = Path(__file__).resolve().parent


def load_validator(filename):
    path = BASE / filename
    schema = json.loads(path.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema)


def validate_request(data):
    request_validator = load_validator(
        "request_schema_v02.json"
    )

    error_validator = load_validator(
        "error_schema_v02.json"
    )

    errors = sorted(
        request_validator.iter_errors(data),
        key=lambda e: (str(list(e.absolute_path)), e.message)
    )

    if not errors:
        return {
            "valid": True,
            "request": data
        }

    request_id = "UNKNOWN"

    if isinstance(data, dict):
        candidate = data.get("request_id")
        if isinstance(candidate, str) and candidate:
            request_id = candidate

    result = {
        "schema_version": "0.2",
        "request_id": request_id,
        "status": "FAILED",
        "error_code": "INVALID_REQUEST",
        "message": "Anfrage entspricht nicht dem Schema V0.2",
        "retryable": False
    }

    error_validator.validate(result)

    return {
        "valid": False,
        "error": result,
        "details": [
            {
                "path": list(error.absolute_path),
                "message": error.message
            }
            for error in errors
        ]
    }


if __name__ == "__main__":
    valid_example = {
        "schema_version": "0.2",
        "request_id": "NI-020-001",
        "mode": "advisory",
        "source": {
            "application": "nova_ithiki_test",
            "identity_verified": False
        },
        "situation": {
            "request": "Soll ich diese Information weitergeben?",
            "proposed_action": "Information weitergeben",
            "facts": ["Vertraulichkeit wurde gewuenscht"],
            "claims_unverified": [],
            "unknowns": ["Ob eine unmittelbare Gefahr besteht"]
        }
    }

    invalid_example = dict(valid_example)
    invalid_example["schema_version"] = "9.9"

    print("=== TEST: GUELTIGE ANFRAGE ===")
    result = validate_request(valid_example)
    assert result["valid"] is True
    print("GRUEN – Anfrage akzeptiert")

    print()
    print("=== TEST: UNGUELTIGE ANFRAGE ===")
    result = validate_request(invalid_example)
    assert result["valid"] is False
    assert result["error"]["error_code"] == "INVALID_REQUEST"
    print("GRUEN – Anfrage abgelehnt")
    print(json.dumps(
        result["error"],
        ensure_ascii=False,
        indent=2
    ))

    print()
    print("=== GESAMTERGEBNIS ===")
    print("BESTANDEN: 2/2")
    print("GRUEN – EINGANGSPRUEFUNG FUNKTIONIERT")
