# NOVA ITHIKI

## Die Perspektive erweitern. Verantwortung bei Menschen belassen.

NOVA ITHIKI ist ein experimentelles, modular aufgebautes
Beratungssystem fuer die moralische Gegenbewertung von
Handlungsvorschlaegen bestehender KI-Systeme.

NOVA ist keine Entscheidungsinstanz, keine moralische
Autoritaet und kein autonomes Kontrollsystem.

## Grundprinzipien

- Menschen behalten ihre Entscheidungsfreiheit.
- KI-Systeme erhalten eine zusaetzliche Perspektive.
- Unsicherheiten und moegliche Konsequenzen werden sichtbar.
- Warnungen stellen keine eigenmaechtige Handlungssperre dar.
- Entscheidungen koennen ausdruecklich dokumentiert werden.
- Fehlende Informationen duerfen nicht erfunden werden.
- Eine moralische Bewertung ist kein Wahrheitsnachweis.

## Moralische Perspektiven

NOVA beruecksichtigt fuenf Perspektiven:

1. Menschenrechte und Menschenwuerde
2. Konsequenzen und Risiken
3. Fairness und Gerechtigkeit
4. Verantwortung und Pflichten
5. Fuersorge und Gemeinschaft

Die Gegenbewertung soll sowohl die Folgen einer Handlung
als auch die Folgen des Unterlassens beruecksichtigen.

## Funktionsumfang

- Strukturierte Pruefung externer KI-Bewertungen
- Qualitaets- und Belegpruefung
- Hinweise auf bekannte Informationsluecken
- Optionale modellgestuetzte moralische Gegenbewertung
- Beratende Warnungen
- Dokumentation gemeldeter Warnungszustellung
- Empfangs- und Verstaendnisbestaetigungen
- Ausdrueckliche Entscheidungsdokumentation
- Gemeinsame Bindung mehrerer Warnungen
- SHA-256-Fingerabdruecke
- HMAC-Schutz fuer Ereignisprotokolle
- Optionale Ed25519-Signaturpruefung
- Abgleich registrierter oeffentlicher Schluessel
- Lokale Speicherung signierter Nachweise
- Separat signierte Entscheidungskorrekturen
- Optionale externe Referenznachweise

## Architektur

Der CORE enthaelt kein eigenes Sprachmodell.

Die angeschlossene Anwendung liefert eine strukturierte
Anfrage und eine externe KI-Bewertung.

Fuer die semantische Gegenbewertung kann die Anwendung
einen separaten Modelladapter bereitstellen.

Ein optionaler lokaler Ollama-Adapter ist vorhanden.
Dieser ist kein zwingender Bestandteil des Betriebs.

Der CORE startet nicht eigenstaendig ein Modell und
fuehrt keine vorgeschlagenen Handlungen aus.

## Bewertungszustaende

PASS:
Die implementierten Pruefkriterien wurden erfuellt.
Dies ist kein Nachweis moralischer Richtigkeit.

REVIEW:
Weitere Betrachtung oder Klaerung ist erforderlich.

NOT_ASSESSED:
Eine Bewertung fehlt oder konnte nicht abgeschlossen werden.

Die oeffentliche Entscheidungsschnittstelle unterscheidet:

- NO_WARNING
- WARNINGS_PREPARED
- REVIEW_REQUIRED
- ASSESSMENT_INCOMPLETE

Eine fehlende Warnung ist keine Handlungserlaubnis.

## Verantwortung

NOVA kann Hinweise liefern und ausdruecklich uebergebene
Entscheidungen dokumentieren.

Eine dokumentierte Entscheidung ist keine automatische
Schuldzuweisung, kein Haftungsverzicht und kein Nachweis
einer rechtmaessigen oder tatsaechlich ausgefuehrten Handlung.

Die Verantwortung verbleibt bei den beteiligten Menschen
und den jeweils verantwortlichen Organisationen.

## Entwicklungsstand

Stand: 03.12.2026

Experimentelle Entwicklungsversion.

Keine Produktionsfreigabe.
Keine Sicherheitszertifizierung.
Keine unabhaengige Sicherheitsabnahme.

Weitere Informationen:

- [INSTALLATION.md](docs/INSTALLATION.md)
- [API.md](docs/API.md)
- [LIMITATIONS.md](docs/LIMITATIONS.md)
- [TEST_STATUS.md](docs/TEST_STATUS.md)

## Lizenz

Apache License 2.0 wurde als Projektlizenz ausgewaehlt.
Die vollstaendige Lizenzdatei liegt bei.

Nach Auskunft des Initiators handelt es sich um eine
Eigenentwicklung mit KI-Unterstuetzung ohne kopierten
fremden Quellcode.

Eine unabhaengige rechtliche Herkunftspruefung
liegt nicht vor.

Die experimentelle Erstveroeffentlichung v0.1.0
wurde durch den Initiator freigegeben.

NOVA ITHIKI wird unter der Apache License 2.0
lizenziert. Siehe LICENSE.

---

NOVA ITHIKI erweitert die Perspektive, nicht die Macht.


## Automatisierte Qualitaetssicherung

Siehe docs/SECURITY_TEST_REPORT.md fuer den
erweiterten Pruefstand und die verbleibenden Grenzen.

25 dauerhaft reproduzierbare Testmethoden.
Keine Produktions- oder Sicherheitszertifizierung.


## Projekt und Entwicklung

Initiator und Konzept: Edmond Marinkovic.

NOVA ITHIKI ist ein Projekt von Chaostopia.

Eigenentwicklung mit KI-Unterstuetzung.

Weitere Informationen:

- AUTHORS.md
- docs/PROVENANCE.md
- docs/SECURITY_TEST_REPORT.md
- LICENSE

NOVA ITHIKI erweitert die Perspektive,
nicht die Macht.
