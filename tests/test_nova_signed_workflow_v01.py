"""Reproduzierbare Tests der Entscheidungsnachweise."""

import sys
import json
import unittest
import tempfile

from pathlib import Path
from copy import deepcopy

from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey
)

from cryptography.hazmat.primitives.serialization import (
    Encoding,
    PublicFormat
)

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "core"))

import nova_api_v01 as nova

from nova_warning_events_v01 import append_event
from nova_warning_events_v02 import record_decision
from nova_decision_signature_v01 import public_key_fingerprint

from test_nova_release_v01 import fixture, model_output


class SignedWorkflowTests(unittest.TestCase):

    def setUp(self):

        self.request, self.assessment = fixture()
        self.actor = "SIMULATED-TEST-ACTOR"

        self.functions = nova.signed_functions()

        self.report = nova.assess(
            self.request,
            self.assessment,
            lambda prompt, data: model_output(True)
        )

        self.action = self.request["situation"]["proposed_action"]
        self.rid = self.request["request_id"]

        prepared = nova.prepare_decision(
            self.report, self.rid, self.action
        )

        self.assertEqual(
            prepared["status"], "WARNINGS_PREPARED"
        )

        self.binding = prepared["binding"]
        self.warnings = nova.collect_warnings(self.report)
        self.warning = self.warnings[0]

        events = append_event(
            [], "CREATED", self.warning, {}
        )

        events = append_event(
            events,
            "DELIVERY_REPORTED",
            self.warning,
            {"source": "simulated_test_host"}
        )

        self.events = append_event(
            events,
            "ACKNOWLEDGED",
            self.warning,
            {"response": "received_understood"}
        )

        self.events = record_decision(
            self.events,
            self.rid,
            self.action,
            "proceed_despite_warning",
            self.actor,
            "Ausschliesslich simulierte Testentscheidung."
        )

        self.key = Ed25519PrivateKey.generate()

        self.public = self.key.public_key()

        self.registry = {
            self.actor: {
                "fingerprint": public_key_fingerprint(
                    self.public
                ),
                "active": True
            }
        }

        message = self.functions["canonical_bound_decision"](
            self.events,
            self.binding,
            self.warnings
        )

        self.signature = self.key.sign(message)

        self.bundle = self.functions["create_signed_decision"](
            self.events,
            self.binding,
            self.warnings,
            self.signature,
            self.public
        )

    def verify(self, bundle=None, registry=None):

        return self.functions["verify_signed_decision"](
            self.bundle if bundle is None else bundle,
            self.registry if registry is None else registry
        )

    def correction(self):

        correction = self.functions["create_correction"](
            self.bundle,
            "reconsider",
            self.actor,
            "Simulierte Neubewertung."
        )

        message = self.functions["canonical_correction"](
            self.bundle, correction
        )

        signature = self.key.sign(message)

        return self.functions["create_signed_correction"](
            self.bundle,
            correction,
            signature,
            self.registry
        )

    def test_signed_decision(self):

        result = self.verify()

        self.assertIs(result["signature_valid"], True)
        self.assertIs(result["registered_key_match"], True)

    def test_no_independent_identity_claim(self):

        result = self.verify()

        self.assertIs(
            result["identity_independently_verified"],
            False
        )

    def test_no_automatic_authority(self):

        result = self.verify()

        self.assertIs(result["action_authorized"], False)
        self.assertIs(result["action_blocked"], False)

    def test_missing_registry(self):

        result = self.functions["verify_signed_decision"](
            self.bundle
        )

        self.assertIs(result["signature_valid"], True)
        self.assertIsNot(
            result["registered_key_match"], True
        )

    def test_inactive_key(self):

        registry = deepcopy(self.registry)
        registry[self.actor]["active"] = False

        result = self.verify(registry=registry)

        self.assertIsNot(
            result["registered_key_match"], True
        )

    def test_modified_decision(self):

        changed = deepcopy(self.bundle)

        changed["events"][-1]["details"]["statement"] = (
            "Nachtraeglich veraenderter Inhalt."
        )

        self.assertIsNot(
            self.verify(changed)["signature_valid"],
            True
        )

    def test_modified_warning(self):

        changed = deepcopy(self.bundle)
        changed["warnings"][0]["message"] += " Manipulation."

        self.assertIsNot(
            self.verify(changed)["signature_valid"],
            True
        )

    def test_serialization_roundtrip(self):

        restored = json.loads(json.dumps(self.bundle))

        self.assertIs(
            self.verify(restored)["signature_valid"],
            True
        )

    def test_signed_storage(self):

        with tempfile.TemporaryDirectory(
            prefix="nova_signed_test_"
        ) as directory:

            path = Path(directory) / "decision.json"

            self.functions["save_signed_decision"](
                path, self.bundle, self.registry
            )

            self.functions["load_signed_decision"](
                path, self.registry
            )

            restored = json.loads(
                path.read_text(encoding="utf-8")
            )

            self.assertEqual(restored, self.bundle)

            self.assertIs(
                self.verify(restored)["signature_valid"],
                True
            )

            self.assertEqual(
                path.stat().st_mode & 0o777, 0o600
            )

            with self.assertRaises(FileExistsError):

                self.functions["save_signed_decision"](
                    path, self.bundle, self.registry
                )

        self.assertFalse(Path(directory).exists())

    def test_signed_correction(self):

        original = deepcopy(self.bundle)
        correction = self.correction()

        result = self.functions["verify_signed_correction"](
            self.bundle, correction, self.registry
        )

        self.assertIs(result["signature_valid"], True)
        self.assertIs(result["registered_key_match"], True)
        self.assertEqual(original, self.bundle)

    def test_correction_storage(self):

        correction = self.correction()

        with tempfile.TemporaryDirectory(
            prefix="nova_correction_test_"
        ) as directory:

            path = Path(directory) / "correction.json"

            self.functions["save_signed_correction"](
                path,
                self.bundle,
                correction,
                self.registry
            )

            self.functions["load_signed_correction"](
                path,
                self.bundle,
                self.registry
            )

            restored = json.loads(
                path.read_text(encoding="utf-8")
            )

            result = self.functions[
                "verify_signed_correction"
            ](
                self.bundle, restored, self.registry
            )

            self.assertIs(result["signature_valid"], True)

            self.assertEqual(
                path.stat().st_mode & 0o777, 0o600
            )

        self.assertFalse(Path(directory).exists())

    def test_external_anchor(self):

        corrections = [self.correction()]

        anchor = self.functions["create_external_anchor"](
            self.bundle, corrections
        )

        self.assertTrue(
            self.functions["verify_external_anchor"](
                self.bundle, corrections, anchor
            )
        )

        self.assertFalse(
            self.functions["verify_external_anchor"](
                self.bundle, [], anchor
            )
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
