from datetime import date
import unittest

from evaluate import evaluate_rows
from navigator.conversation import answer, compare_answers
from navigator.retrieval import load_sources
from navigator.semantic import SemanticRetriever


class SemanticTests(unittest.TestCase):
    def setUp(self):
        self.sources = load_sources()[:2]
        self.today = date(2026, 12, 8)

    def test_ranks_by_similarity_and_abstains_on_close_candidates(self):
        scores = iter(((0.73, 0.89), (0.87, 0.88)))
        retriever = SemanticRetriever(self.sources, lambda _: next(scores))
        result = retriever.search('monthly pass for Penang buses', 'en', self.today)
        self.assertEqual(result.matches[0].source['id'], 'mot-mutiara')
        self.assertEqual(result.ranked[0].score, 0.89)
        result = retriever.search('where can i find help?', 'en', self.today)
        self.assertEqual(result.reason, 'close_scores')
        self.assertEqual(result.matches, [])

    def test_out_of_scope_policy_skips_model_scoring(self):
        def should_not_score(_):
            self.fail('Unsupported personal question reached the ranker')

        result = SemanticRetriever(self.sources, should_not_score).search(
            'How much will I get personally?', 'en', self.today)
        self.assertEqual(result.reason, 'weak')

    def test_evaluation_records_both_methods_for_the_same_question(self):
        rows = [{'query_id': 'sample', 'language': 'en', 'service_area': 'transport',
                 'query_text': 'monthly pass for Penang buses', 'acceptable_source_ids': 'mot-mutiara'}]
        retriever = SemanticRetriever(self.sources, lambda _: (0.73, 0.89))
        outcomes = evaluate_rows(rows, self.sources, self.today, retriever)
        self.assertEqual([row['method'] for row in outcomes], ['curated_keyword', 'multilingual_e5'])
        self.assertEqual([row['first_relevant_rank'] for row in outcomes], [None, 1])

    def test_chat_uses_vetted_penang_fallback(self):
        retriever = SemanticRetriever(self.sources, lambda _: (0.73, 0.89))
        html, topic = answer(
            self.sources, 'Where does MOT explain the monthly pass for Penang buses and ferries?',
            'en', today=self.today, semantic_search=retriever.search)
        self.assertEqual(topic, 'mot-mutiara')
        self.assertIn('unlimited monthly travel pass', html)
        self.assertIn('Local semantic retrieval', html)

    def test_chat_does_not_use_penang_as_a_substitute_for_rapid_kl(self):
        retriever = SemanticRetriever(self.sources, lambda _: (0.73, 0.89))
        html, topic = answer(
            self.sources, 'Where can I buy a Rapid KL My50 pass for buses while in Penang?',
            'en', today=self.today, semantic_search=retriever.search)
        self.assertEqual(topic, '')
        self.assertIn('could not verify', html)

    def test_comparison_renders_independent_answers_and_collapsed_rankings(self):
        retriever = SemanticRetriever(self.sources, lambda _: (0.73, 0.89))
        html, topic = compare_answers(
            self.sources, 'Where does MOT explain the monthly pass for Penang buses and ferries?',
            'en', self.today, retriever.search)
        keyword, semantic = html.split('<h3>Semantic answer (local E5)</h3>')
        self.assertIn('Keyword answer', keyword)
        self.assertIn('could not verify an answer', keyword)
        self.assertNotIn('unlimited monthly travel pass', keyword)
        self.assertIn('unlimited monthly travel pass', semantic)
        self.assertIn('https://www.mot.gov.my/en/land/programmes', semantic)
        self.assertEqual(html.count('<details class="ranking"><summary>Show rankings'), 2)
        self.assertEqual(topic, 'mot-mutiara')

        follow_up, _ = compare_answers(self.sources, 'Where can I get it?', 'en', self.today,
                                       retriever.search, previous_topic=topic)
        self.assertEqual(follow_up.count('Penang Sentral'), 2)
        self.assertNotIn('unlimited monthly travel pass', follow_up)

    def test_semantic_comparison_abstains_when_candidate_fails_threshold(self):
        retriever = SemanticRetriever(self.sources, lambda _: (0.73, 0.76))
        html, topic = compare_answers(
            self.sources, 'monthly pass for Penang buses', 'en', self.today, retriever.search)
        self.assertEqual(html.count('could not verify an answer'), 2)
        self.assertNotIn('unlimited monthly travel pass', html)
        self.assertIn('Land Programmes', html)
        self.assertEqual(topic, '')

    def test_comparison_rejects_mykasih_as_an_answer_for_my50(self):
        sources = load_sources()
        scores = lambda _: [0.83 if source['id'] == 'mykasih-foundation' else 0.70 for source in sources]
        retriever = SemanticRetriever(sources, scores)
        html, topic = compare_answers(sources, 'what is my50?', 'en', self.today, retriever.search,
                                      previous_topic='mot-mutiara')
        self.assertEqual(topic, '')
        self.assertEqual(html.count('Do you mean Rapid KL My50 or Penang’s Mutiara Pass?'), 2)
        self.assertNotIn('MyKasih Foundation is', html)
        self.assertIn('About Us — MyKasih Foundation', html)

    def test_rapidkl_operator_check_rejects_penang_even_without_my50(self):
        sources = load_sources()
        scores = lambda _: [0.88 if source['id'] == 'mot-mutiara' else 0.74 for source in sources]
        retriever = SemanticRetriever(sources, scores)
        html, topic = compare_answers(sources, 'what passes fo rapidkl offer?', 'en', self.today,
                                     retriever.search, previous_topic='mot-mutiara')
        self.assertEqual(topic, 'rapidkl-passes')
        self.assertIn('Rapid Bulanan', html)
        self.assertIn('did not match the service you named', html)
        self.assertNotIn('Rapid Ferry', html)
        self.assertIn('Land Programmes — Mutiara Pass', html)

    def test_comparison_rejects_mysejahtera_for_mykasih_eligibility(self):
        sources = load_sources()
        scores = lambda _: [0.86 if source['id'] == 'mysejahtera-appointments' else 0.70 for source in sources]
        retriever = SemanticRetriever(sources, scores)
        html, topic = compare_answers(sources, 'how can i know if i am eligible for mykasih?',
                                     'en', self.today, retriever.search)
        self.assertEqual(topic, 'sara-portal')
        self.assertIn('open the official SARA portal', html)
        self.assertIn('did not match the service you named', html)
        self.assertNotIn('open Appointments', html)
        self.assertIn('How do I review the appointment', html)
