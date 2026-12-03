# Oeffentliche Python-Schnittstelle

Modul: nova_api_v01

## Beratung

    assess(request_data, external_assessment, model_call=None)

Verwendet die erweiterte Zusammenarbeitsschnittstelle V0.3.

Die Eingabedaten muessen den vorhandenen JSON-Schemas
entsprechen.

Der optionale Modellaufruf hat folgende Form:

    model_call(prompt, data)

Er liefert die strukturierte semantische Gegenbewertung
als JSON-Text.

## Warnungen

    collect_warnings(report)

Uebernimmt die urspruenglichen und semantischen Warnungen.

    prepare_decision(report, request_id, proposed_action)

Erstellt eine gemeinsame Warnungsbindung, sofern
Warnungen vorhanden sind.

Der Bewertungszustand wird getrennt ausgewiesen.

Die Host-Anwendung muss sicherstellen, dass Auftrag,
Handlung und Beratungsbericht tatsaechlich zusammengehoeren.

## Ereignisprotokoll

    append_event(events, event_type, warning, details=None)

    record_decision(
        events,
        request_id,
        proposed_action,
        decision,
        actor_reference,
        statement
    )

Vorgesehene Ereignisse:

- CREATED
- DELIVERY_REPORTED
- ACKNOWLEDGED
- DECISION_RECORDED

Zulaessige Entscheidungswerte:

- proceed_despite_warning
- reconsider
- abandon
- request_clarification

Empfang, Verstaendnis und Entscheidung sind getrennte
Sachverhalte.

## HMAC-Nachweise

    create_bundle_v02(warning, events, key)

    save_bundle_v02(path, bundle, key)

    load_bundle_v02(path, key)

Der geheime HMAC-Schluessel wird nicht im Nachweis
gespeichert.

Ein HMAC ist keine persoenliche digitale Unterschrift.

## Optionale Signaturfunktionen

    signed_functions()

Liefert folgende 14 Funktionen:

- canonical_bound_decision
- verify_bound_signature
- create_signed_decision
- verify_signed_decision
- save_signed_decision
- load_signed_decision
- create_correction
- canonical_correction
- create_signed_correction
- verify_signed_correction
- save_signed_correction
- load_signed_correction
- create_external_anchor
- verify_external_anchor

Die Signaturerzeugung erfolgt ausserhalb von NOVA.

NOVA prueft Signaturen anhand der oeffentlichen Schluessel.

Ein registrierter Schluessel beweist nicht automatisch
die tatsaechliche Identitaet des unterzeichnenden Menschen.

Externe Referenznachweise werden lokal erzeugt.
NOVA uebertraegt diese nicht eigenstaendig.
