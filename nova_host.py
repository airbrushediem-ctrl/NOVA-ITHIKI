#!/usr/bin/env python3
"""NOVA ITHIKI – JSON-Host V0.1.

Zwei JSON-Dateien einlesen, NOVA aufrufen,
Beratungsbericht als JSON ausgeben.

Keine eigenstaendigen Modell- oder Netzwerkaufrufe.
Keine Speicherung von Nutzer- oder Ergebnisdaten.
"""

import argparse
import importlib
import json
import os
import stat
import socket
import sys
from pathlib import Path

# CORE-Pfad wird von der Host-Anwendung uebergeben.


def block_network(*args, **kwargs):
    raise RuntimeError("Netzwerkzugriff nicht erlaubt")


def read_json(filename):
    """Oeffnet und prueft dieselbe Datei ohne Symlink-Following."""
    maximum = 131072

    flags = (
        os.O_RDONLY
        | os.O_NOFOLLOW
        | os.O_CLOEXEC
        | os.O_NONBLOCK
    )

    fd = os.open(filename, flags)

    try:
        info = os.fstat(fd)

        if not stat.S_ISREG(info.st_mode):
            raise ValueError("Keine regulaere Datei")

        if info.st_size > maximum:
            raise ValueError("JSON-Eingabe ist zu gross")

        with os.fdopen(fd, "rb", closefd=False) as stream:
            raw = stream.read(maximum + 1)

        if len(raw) > maximum:
            raise ValueError("JSON-Eingabe ist zu gross")

        return json.loads(raw.decode("utf-8"))

    finally:
        os.close(fd)


def main():
    parser = argparse.ArgumentParser(
        description="NOVA ITHIKI – modellfreier JSON-Host"
    )

    parser.add_argument(
        "--core", required=True,
        help="Verzeichnis des vertrauenswuerdigen NOVA CORE"
    )
    parser.add_argument("--request", required=True)
    parser.add_argument("--assessment", required=True)

    args = parser.parse_args()

    core_path = Path(args.core).resolve()

    if not core_path.is_dir():
        raise RuntimeError("NOVA CORE fehlt")

    # Zusaetzliche Test-/Prozessbarriere.
    # Keine vollstaendige Betriebssystem-Isolation.
    socket.socket.connect = block_network
    socket.socket.connect_ex = block_network
    socket.create_connection = block_network

    request = read_json(args.request)
    assessment = read_json(args.assessment)

    sys.path.insert(0, str(core_path))

    module = importlib.import_module(
        "nova_collaboration_v01"
    )

    loaded_from = Path(module.__file__).resolve().parent

    if loaded_from != core_path:
        raise RuntimeError("Falscher NOVA CORE geladen")

    result = module.assess_collaboration(
        request,
        assessment,
    )

    json.dump(
        result,
        sys.stdout,
        ensure_ascii=False,
        indent=2,
        allow_nan=False,
    )
    sys.stdout.write("\n")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(
            "NOVA HOST FEHLER: "
            + type(exc).__name__
            + ": "
            + str(exc),
            file=sys.stderr,
        )
        raise SystemExit(1)
