from datetime import date
from contextlib import redirect_stderr
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from benchmark_expansion import (
    CRITERIA_FIELDS, QUESTION_FIELDS, REVIEW_FIELDS, read_csv, require_reviewed, write_expansion,
    refresh_answer_review_summary, write_csv,
)
from evaluate import main


ROOT = Path(__file__).resolve().parents[1]


class ExpansionEvaluationTests(unittest.TestCase):
    def test_saved_drafts_have_eight_language_matched_intents_and_block_evaluation(self):
        questions = read_csv(ROOT / 'data' / 'benchmark_expansion.csv', QUESTION_FIELDS)
        criteria = read_csv(ROOT / 'data' / 'benchmark_expansion_answer_criteria.csv', CRITERIA_FIELDS)
        self.assertEqual({row['query_id'] for row in questions}, {
            f'D{number:02d}-{language}' for number in range(1, 9) for language in ('ms', 'en', 'zh')
        })
        self.assertTrue(all(row['criterion_review_status'] == 'pending_review' for row in criteria))
        with self.assertRaisesRegex(ValueError, 'pending review'):
            require_reviewed(questions, criteria)
        approved_questions = [dict(row, **dict.fromkeys(REVIEW_FIELDS, 'reviewed')) for row in questions]
        with self.assertRaisesRegex(ValueError, '0 questions and 13 facts'):
            require_reviewed(approved_questions, criteria)
        require_reviewed(approved_questions, [dict(row, criterion_review_status='reviewed') for row in criteria])

    def test_cli_rejects_pending_review_before_loading_or_running_either_retriever(self):
        argv = [
            'evaluate.py', '--semantic', '--as-of', '2099-01-01',
            '--benchmark', str(ROOT / 'data' / 'benchmark_expansion.csv'),
            '--answer-criteria', str(ROOT / 'data' / 'benchmark_expansion_answer_criteria.csv'),
        ]
        error = StringIO()
        with (patch('sys.argv', argv), patch('evaluate.load_semantic') as model,
              patch('evaluate.evaluate_rows') as evaluation, redirect_stderr(error)):
            with self.assertRaises(SystemExit) as result:
                main()
        self.assertEqual(result.exception.code, 2)
        self.assertIn('Expansion pending review: 24 questions and 13 facts.', error.getvalue())
        model.assert_not_called()
        evaluation.assert_not_called()

    def test_report_keeps_retrieval_acceptance_and_manual_review_separate(self):
        sample = {
            'query_id': 'D01-en', 'language': 'en', 'service_area': 'transport',
            'acceptable_source_ids': 'sample', 'ranked_source_ids': 'sample',
            'ranked_scores': '0.810000', 'first_relevant_rank': 1,
        }
        results = [
            dict(sample, method='curated_keyword', displayed_source_ids='sample',
                 abstention='', outcome='displayed_gold'),
            dict(sample, method='multilingual_e5', displayed_source_ids='',
                 abstention='close_scores', outcome='abstained_in_scope'),
        ]
        criteria = [{'intent_id': 'D01', 'fact_id': 'D01-F01'}]
        with TemporaryDirectory() as directory:
            output = Path(directory) / '2026-12-08'
            write_expansion(output, results, criteria, [], date(2026, 12, 8))
            rows = read_csv(output / 'per_query.csv')
            self.assertEqual(rows[1]['expected_source_outcome'], 'withheld')
            self.assertEqual(rows[1]['first_relevant_rank'], '1')
            self.assertEqual(rows[1]['abstention_reason'], 'close_scores')
            review = read_csv(output / 'answer_review.csv')
            self.assertEqual(len(review), 2)
            self.assertEqual(review[0]['fact_present'], '')
            self.assertEqual(review[0]['review_status'], 'pending_review')

            review[0].update(answer_outcome='answered', fact_present='yes',
                             supported_by_cited_passage='no', review_status='reviewed')
            write_csv(output / 'answer_review.csv', tuple(review[0]), review)
            refresh_answer_review_summary(output)
            summary = (output / 'SUMMARY.md').read_text()
            self.assertIn('| curated_keyword | 1 | 1 | 0 | 0 |', summary)
            self.assertIn('| multilingual_e5 | 1 | 0 | 1 | 0 |', summary)
            self.assertIn('2026-12-08', summary)
