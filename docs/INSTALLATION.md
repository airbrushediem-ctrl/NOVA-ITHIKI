# Installation und Voraussetzungen

## Getestete Umgebung

- Linux
- Python 3.12.3
- jsonschema 4.26.0
- cryptography 41.0.7

Die genannten Bibliotheksversionen beschreiben den
bisherigen Teststand und keine Sicherheitsempfehlung.

jsonschema wird fuer die strukturierten Pruefungen benoetigt.

cryptography wird fuer die optionalen Ed25519-Funktionen
benoetigt und erst bei Bedarf geladen.

Andere Betriebssysteme und Bibliotheksversionen wurden
im aktuellen Entwicklungsstand nicht vollstaendig geprueft.

## Kompatibler JSON-Host

Aus dem Paket-Hauptverzeichnis:

    python3 -I -B nova_host.py \
      --core ./core \
      --request request.json \
      --assessment assessment.json

Dieser Host verwendet die urspruengliche
Zusammenarbeitsschnittstelle V0.1.

Er bietet nicht den gesamten erweiterten Funktionsumfang.

## Erweiterte Python-Schnittstelle

Das CORE-Verzeichnis muss ueber einen vertrauenswuerdigen
Python-Importpfad eingebunden werden.

Oeffentliches Einstiegsmodul:

    nova_api_v01

Die aktuelle erweiterte Schnittstelle ist in API.md
beschrieben.

## Modellbetrieb

NOVA benoetigt kein eigenes Sprachmodell.

Der optionale Ollama-Adapter wurde mit gemma4:e4b getestet.
Ollama ist fuer den modellfreien Betrieb nicht erforderlich.

Die Modellanbindung muss ausdruecklich durch die
angeschlossene Anwendung bereitgestellt werden.

## Datenspeicherung

Nachweise werden nur durch ausdrueckliche Speicheraufrufe
angelegt.

Private Signaturschluessel gehoeren nicht in den CORE.

Schluesselverwaltung, Zugriffsschutz, Datensicherung und
vertrauenswuerdige Benutzeridentifikation sind Aufgaben
der angeschlossenen Anwendung.


## Festgelegter Teststand

Die Requirements-Dateien verwenden festgelegte
Bibliotheksversionen aus der getesteten Linux-Umgebung.

Installation in einer eigenen Python-Umgebung:

    python3 -m venv .venv
    .venv/bin/python -m pip install -r requirements-signatures.txt

Automatisierte modellfreie Tests:

    .venv/bin/python -B -m unittest discover -s tests -p 'test_nova_*.py' -v

Die Signaturtests erfordern cryptography.
Fuer die Tests wird kein Sprachmodell gestartet.

Weitere Informationen:
docs/SECURITY_TEST_REPORT.md
