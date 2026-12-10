import tempfile
import unittest
from pathlib import Path

from phenomenal_engine.consent import covenant_digest
from phenomenal_engine.plugin_pilot import LocalPilot, custom_mod

ACKS = dict(publication_understood=True, rules_and_compute_accepted=True,
            agreement_accepted=True, age_18_or_older=True)
ASSESS = dict(mode="automatic", task="observe_public_area", reason="Observe immediately visible surroundings")
SETTING = dict(title="Tree Kingdom", premise="An original city in a giant tree",
               location="Root Gate", role="Botanist")


class PluginPilotTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.pilot = LocalPilot(self.tmp.name)

    def create(self, adventure, **kwargs):
        args = dict(account_id="synthetic-test-player", intended_repository="fixture/private",
                    acknowledgements=ACKS, terms_sha256=covenant_digest(), seed="fixture")
        args.update(kwargs)
        return self.pilot.create(adventure, **args)

    def test_menu_and_consent_refusal(self):
        self.assertEqual([a["id"] for a in self.pilot.startup()["adventures"]],
                         ["great_labyrinth_of_egypt", "orbital_swarm_trail", "custom"])
        with self.assertRaises(ValueError):
            self.create("great_labyrinth_of_egypt", acknowledgements={})
        with self.assertRaises(ValueError):
            self.create("great_labyrinth_of_egypt", terms_sha256="stale")
        self.assertEqual(list(Path(self.tmp.name).iterdir()), [])

    def test_each_adventure_executes_persists_and_resumes(self):
        for adventure in ("great_labyrinth_of_egypt", "orbital_swarm_trail", "custom"):
            with self.subTest(adventure=adventure):
                state = self.create(adventure, **({"setting": SETTING} if adventure == "custom" else {}))
                cid = state["campaign_id"]
                self.assertEqual(state["state_version"], 0)
                self.assertFalse(state["remote_verified"])
                action = "I observe my surroundings."
                p = self.pilot.preview(cid, action, ASSESS)
                self.assertEqual(self.pilot.status(cid)["state_version"], 0)
                args = dict(expected_state_version=0, preview_sha256=p["preview_sha256"],
                            idempotency_key="opening")
                first = self.pilot.turn(cid, action, ASSESS, **args)
                self.assertTrue(first["persisted"])
                self.assertEqual(first["turn"], 1)
                self.assertEqual(first["scene_packet"]["turn"], 1)
                reopened = LocalPilot(self.tmp.name)
                self.assertEqual(reopened.status(cid), first)
                retry = reopened.turn(cid, action, ASSESS, **args)
                self.assertEqual(retry["status"], "duplicate")
                self.assertEqual(retry["turn"], 1)
                with self.assertRaises(ValueError):
                    reopened.turn(cid, "Different action", ASSESS, **args)
                with self.assertRaises(ValueError):
                    reopened.turn(cid, action, ASSESS, **{**args, "idempotency_key": "other"})
                self.assertEqual(reopened.status(cid)["turn"], 1)

    def test_preview_binding_and_missing_assessment(self):
        cid = self.create("custom", setting=SETTING)["campaign_id"]
        with self.assertRaises(ValueError):
            self.pilot.preview(cid, "I observe.", None)
        with self.assertRaises(ValueError):
            self.pilot.turn(cid, "I observe.", ASSESS, expected_state_version=0,
                            preview_sha256="wrong", idempotency_key="bad")
        self.assertEqual(self.pilot.status(cid)["turn"], 0)

    def test_custom_rejects_privileged_fields_and_traversal(self):
        with self.assertRaises(ValueError):
            custom_mod({**SETTING, "economy_profile": "../../secret"})
        with self.assertRaises(ValueError):
            self.pilot.status("../../secret")
