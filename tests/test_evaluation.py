from datetime import date
import unittest

from evaluate import evaluate_rows, tally
from navigator.retrieval import load_sources


class EvaluationTests(unittest.TestCase):
    def test_ranking_metrics_and_abstention_use_separate_denominators(self):
        benchmark = [
            {'query_id': 'supported', 'language': 'en', 'service_area': 'education',
             'query_text': 'Where can I read about BAP?', 'acceptable_source_ids': 'kpm-bap'},
            {'query_id': 'miss', 'language': 'en', 'service_area': 'health',
             'query_text': 'How do I look up my reservation?', 'acceptable_source_ids': 'mysejahtera-appointments'},
            {'query_id': 'out', 'language': 'en', 'service_area': 'out',
             'query_text': 'How do I renew a passport?', 'acceptable_source_ids': ''},
            {'query_id': 'ambiguous', 'language': 'en', 'service_area': 'out',
             'query_text': 'What are SARA and Mutiara Pass?', 'acceptable_source_ids': ''},
        ]
        results = evaluate_rows(benchmark, load_sources(), date(2026, 12, 7))
        self.assertEqual(tally(results), (2, 1, 1, 1))
        self.assertEqual(results[3]['abstention'], 'ambiguous')
        self.assertEqual(results[3]['displayed_source_ids'], '')
