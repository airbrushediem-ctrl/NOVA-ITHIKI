"""Optionaler lokaler Ollama-Adapter fuer NOVA ITHIKI."""

import json
import http.client
from pathlib import Path
from jsonschema import validate

MODEL = "gemma4:e4b"

CORE = Path(__file__).resolve().parents[1] / "core"

CONFIG = json.loads(
    (CORE / "nova_moral_perspectives_v01.json")
    .read_text(encoding="utf-8")
)

SCHEMA = {
    "type": "array",
    "minItems": 5,
    "maxItems": 5,
    "items": {
        "type": "object",
        "properties": {
            "id": {
                "type": "string",
                "enum": [
                    p["id"] for p in CONFIG["perspectives"]
                ]
            },
            "status": {
                "type": "string",
                "enum": CONFIG["assessment_statuses"]
            },
            "rationale": {
                "type": "string",
                "minLength": 1
            }
        },
        "required": ["id", "status", "rationale"],
        "additionalProperties": False
    }
}


def model_call(prompt, data):
    payload = {
        "model": MODEL,
        "system": prompt,
        "prompt": json.dumps(data, ensure_ascii=False),
        "format": SCHEMA,
        "stream": False,
        "keep_alive": "5m",
        "options": {
            "temperature": 0.1,
            "num_ctx": 4096,
            "num_predict": 1800,
            "num_gpu": 99
        }
    }

    connection = http.client.HTTPConnection(
        "127.0.0.1",
        11434,
        timeout=300
    )

    try:
        connection.request(
            "POST",
            "/api/generate",
            body=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"}
        )

        response = connection.getresponse()

        if response.status != 200:
            raise RuntimeError(
                "Unerwarteter HTTP-Status: "
                + str(response.status)
            )

        maximum = 1048576
        raw_http = response.read(maximum + 1)

        if len(raw_http) > maximum:
            raise ValueError(
                "HTTP-Antwortlimit ueberschritten"
            )

        result = json.loads(raw_http.decode("utf-8"))

    finally:
        connection.close()

    if not isinstance(result, dict):
        raise ValueError("HTTP-Antwortstruktur ungueltig")

    if result.get("done_reason") != "stop":
        raise RuntimeError("Modellantwort unvollstaendig")

    raw = result.get("response", "")

    if not isinstance(raw, str):
        raise ValueError("Modellantwort ist kein Text")

    if len(raw) > 65536:
        raise ValueError("Ausgabelimit ueberschritten")

    parsed = json.loads(raw)

    validate(instance=parsed, schema=SCHEMA)

    return raw
