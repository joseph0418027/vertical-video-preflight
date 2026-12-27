import json
import unittest
from pathlib import Path
from preflight import check


class TestReview(unittest.TestCase):
    def setUp(self):
        self.plan = json.loads(Path(__file__).with_name("example.json").read_text())

    def test_example(self):
        self.assertEqual(check(self.plan), [])

    def test_overlap(self):
        self.plan["captions"][1]["start"] = 1
        self.assertIn("overlaps", check(self.plan)[0])

    def test_review(self):
        self.assertTrue(check(dict(self.plan, rights_checked="yes")))

    def test_track(self):
        self.assertTrue(check(dict(self.plan, track="original")))
        self.assertFalse(check(dict(self.plan, track="original", seconds=65)))

    def test_dimensions(self):
        self.assertTrue(check(dict(self.plan, width=1920)))

    def test_bad_cues(self):
        for cues in ([], [None], [{}]):
            self.assertTrue(check(dict(self.plan, captions=cues)))
