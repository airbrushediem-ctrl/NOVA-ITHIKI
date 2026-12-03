NOVA ITHIKI - ERWEITERTER FREIGABEPRUEFBERICHT

Stand: 2026-12-03

STATUS
Experimenteller Release-Kandidat.
Keine Produktionsfreigabe.
Keine Veroeffentlichungsfreigabe.
Keine Sicherheitszertifizierung.

BISHERIGE PRUEFUNGEN

- 367 kumulierte Entwicklungspruefungen bestanden.
- 25 dauerhaft reproduzierbare Testmethoden bestanden.
- 21 Schnittstellen- und Host-Pruefungen bestanden.
- 85 Selbsttests in frischer Bibliotheksumgebung bestanden.
- 14 oeffentliche Signaturfunktionen verfuegbar.

Die Zahlen enthalten teilweise wiederholte Pruefungen
und duerfen nicht als unabhaengige Testfaelle addiert werden.

SICHERHEIT

Bandit nach Adapterkorrektur:
4625 untersuchte Codezeilen.
0 hohe Befunde.
0 mittlere Befunde.
22 niedrige Befunde in erkannten Selbsttestbereichen.
0 Scanfehler.
Keine Pruefregeln deaktiviert.

Dieser Scan erfolgte vor Ergaenzung der beiden
dauerhaften automatisierten Testdateien.

Frische Bibliotheksumgebung:
pip-audit ohne bekannte Schwachstellen zum Testzeitpunkt.

Getestete Hauptabhaengigkeiten:
jsonschema 4.26.0
cryptography 51.0.0

Weitere Versionen sind in constraints-tested.txt
festgelegt.

Die Versionsfestlegung ersetzt keine zukuenftige
Sicherheitswartung. Paket-Hashes sind nicht festgelegt.

NETZWERK

Optionaler Ollama-Adapter:
Feste lokale Zieladresse.
Keine automatische HTTP-Weiterleitung.
Keine automatische Proxy-Nutzung.
HTTP-Antwortgroesse begrenzt.
Socket-Timeout.
16 simulierte Sicherheitspruefungen bestanden.

Eine erneute reale Modellabnahme nach der
Adapterkorrektur steht noch aus.

ENTSCHEIDUNGSNACHWEISE

Automatisierte Tests fuer:
Ed25519-Signaturen.
Registrierte Schluesselzuordnung.
Manipulationserkennung.
Speicherung.
Signierte Korrekturen.
Externe Ankerpruefung.

Identitaeten und Entscheidungen wurden simuliert.
Keine unabhaengige Identitaetspruefung nachgewiesen.
Keine unabhaengige externe Speicherung umgesetzt.

REPRODUZIERBARE TESTS

Nach Installation der Signaturabhaengigkeiten:

python3 -B -m unittest discover -s tests -p 'test_nova_*.py' -v

Keine GPU und kein Sprachmodell erforderlich.

OFFENE FREIGABEPUNKTE

- Abschliessende Pruefung dieses neuen Pakets.
- Reale Modellabnahme des korrigierten Adapters.
- Plattformuebergreifende Tests.
- Unabhaengige Sicherheitspruefung.
- Vollstaendige Rechteklaerung.
- Ausdrueckliche Veroeffentlichungsfreigabe.

GRUNDSATZ

NOVA ITHIKI erweitert die Perspektive,
nicht die Macht.


## Nachtrag: Release-Kandidat V03

Stand: 2026-12-03

NITHIKI-093:
Realer Modelltest mit abgesichertem Adapter: 6/8.
Eine Fehlwarnung und ein technischer Modellfehler.

NITHIKI-094:
Der technische Modellfehler war nicht reproduzierbar.
Weitere Fehlwarnungen bei gleichwertigen Alternativen.

NITHIKI-096:
Moralischer Pruefauftrag praezisiert.
Warnungs- und Bewertungslogik unveraendert.
Modellfreie Regression: 25/25.

NITHIKI-097:
Realer Modelltest mit Gemma 4 E4B.
12/12 Testfaelle bestanden.
8/8 bisherige Testfaelle.
4/4 neue Testfaelle.
60/60 moralische Perspektiven.
7/7 erwartete Warnungen.
5/5 unbedenkliche Testfaelle.
Keine automatische Handlungssperre.
Keine automatische Handlungsfreigabe.

Die Ergebnisse gelten fuer diesen Testdurchlauf.
Keine allgemeine ethische Zuverlaessigkeit bewiesen.

Bekannte Einschraenkungen:
- Schwankende Modellantworten bleiben moeglich.
- Vereinzelte sachliche Fehler in Begruendungen.
- Teilweise zu bestimmte moralische Pflichtaussagen.
- Keine verbindliche rechtliche Bewertung.
- Keine unabhaengige Modellvalidierung.
- Keine unabhaengige Sicherheitszertifizierung.

NITHIKI-098:
Praezisierter Pruefauftrag in V03 uebernommen.
Erweiterte Testfaelle dauerhaft hinterlegt.
Das neue Testskript selbst wurde noch nicht
mit einem echten Modell ausgefuehrt.

Optionaler realer Praxistest:

python3 -B tests/nova_ethik_praxistest_v02.py

Erfordert lokalen Ollama-Dienst und Gemma 4 E4B.
Kann GPU-Ressourcen beanspruchen.

V03 bleibt ein experimenteller Release-Kandidat.
Keine Produktions- oder Veroeffentlichungsfreigabe.


## Entwicklungsabschluss

Stand: 2026-12-03

NITHIKI-099:

Der dauerhaft hinterlegte Praxistest wurde
direkt aus Release-Kandidat V03 ausgefuehrt.

12/12 Testfaelle bestanden.
Praxistest Exitcode: 0.
Paketintegritaet unveraendert.

Damit liegen zwei erfolgreiche Durchlaeufe
der erweiterten moralischen Testfaelle vor.

Die Ergebnisse belegen keine allgemeine
ethische Zuverlaessigkeit.

NITHIKI-100:

Herkunftsangaben und Projektzuordnung
wurden mit dem Initiator abgestimmt.

Keine weitere Funktionserweiterung.
Entwicklungsstand eingefroren.

VERBLEIBENDE EINSCHRAENKUNGEN

- Sprachmodelle koennen fehlerhaft reagieren.
- Fehlwarnungen und uebersehene Risiken sind moeglich.
- Moralische Begruendungen koennen sachlich falsch sein.
- Keine verbindliche rechtliche Bewertung.
- Keine unabhaengige Sicherheitszertifizierung.
- Keine plattformuebergreifende Abnahme.
- Keine unabhaengige Identitaetspruefung.
- Keine unabhaengige externe Nachweisspeicherung.
- Keine festgelegten Download-Hashes der Bibliotheken.
- Professioneller Abschlussscan bezog sich auf V02.
- Keine unabhaengige rechtliche Herkunftspruefung.

NOVA ITHIKI ist ein experimentelles
ethisches Beratungssystem.

Keine Produktionsfreigabe.
Keine automatische Handlungserlaubnis.
Keine automatische Handlungssperre.

Die Entscheidung bleibt beim Menschen.
