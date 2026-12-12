import unittest

from navigator.retrieval import load_sources
from review_sources import compare


class SourceReviewTests(unittest.TestCase):
    def test_changed_evidence_requires_review_date_only_does_not(self):
        source = load_sources()[0]
        self.assertEqual(compare([source], [dict(source, checked='2026-12-08')]), [])
        changes = compare([source], [dict(source, excerpt='Revised official wording')])
        self.assertEqual(changes[0][0:2], ('kpm-bap', 'changed'))
        self.assertNotEqual(changes[0][2], changes[0][3])
