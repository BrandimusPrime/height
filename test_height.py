#!/usr/bin/env python3
"""The note and the move check do not need the network."""

import unittest

import height


class DraftTests(unittest.TestCase):
    def test_note_names_the_height_and_the_draft(self):
        note = height.draft_note(840000)
        self.assertIn("840000", note)
        self.assertIn("BIP-360", note)
        self.assertIn("no activation height", note)
        self.assertNotIn("quantum resistant", note.lower())

    def test_a_new_height_is_a_move(self):
        payload = height.report(100, 99, True)
        self.assertTrue(payload["moved"])
        self.assertIsNone(payload["activation_height"])
        self.assertEqual(payload["bip360"], "draft")
        self.assertIn("100", payload["note"])

    def test_the_same_height_writes_no_note(self):
        payload = height.report(100, 100, False)
        self.assertFalse(payload["moved"])
        self.assertEqual(payload["note"], "")


if __name__ == "__main__":
    unittest.main()
