from datetime import date
import unittest

from navigator.conversation import answer
from navigator.retrieval import load_sources


class ConversationTests(unittest.TestCase):
    def setUp(self):
        self.sources = load_sources()
        self.today = date(2026, 12, 8)

    def test_mykasih_definition_leads_with_foundation_in_english(self):
        html, topic = answer(self.sources, 'what is mykasih?', 'auto', '', self.today)
        self.assertEqual(topic, 'mykasih-foundation')
        self.assertIn('MyKasih Foundation is', html)
        self.assertIn('https://mykasih.com.my/en/about-us/', html)

    def test_supported_followup_uses_previous_topic(self):
        html, topic = answer(self.sources, 'How does it work?', 'auto',
                             'mykasih-foundation', self.today)
        self.assertEqual(topic, 'mykasih-foundation')
        self.assertIn('groceries', html)
        without_context, topic = answer(self.sources, 'How does it work?', 'auto', '', self.today)
        self.assertEqual(topic, '')
        self.assertIn('could not verify', without_context)

    def test_language_detection_and_explicit_override(self):
        malay, _ = answer(self.sources, 'Apa itu MyKasih?', 'auto', '', self.today)
        self.assertIn('Yayasan MyKasih ialah', malay)
        chinese, _ = answer(self.sources, '什么是 MyKasih？', 'auto', '', self.today)
        self.assertIn('MyKasih 基金会', chinese)
        english, _ = answer(self.sources, 'Apa itu MyKasih?', 'en', '', self.today)
        self.assertIn('MyKasih Foundation is', english)

    def test_english_sara_answer_offers_labeled_translation(self):
        html, topic = answer(self.sources, 'Where is the official MyKasih eligibility-check link?',
                             'auto', '', self.today)
        self.assertEqual(topic, 'sara-portal')
        self.assertIn('Translated excerpt', html)
        self.assertIn('Check eligibility', html)
        self.assertIn('Semak Kelayakan', html)

    def test_mykasih_eligibility_question_gets_checking_steps(self):
        for query in (
            'how can i know if im eligible for mykasih?',
            "How do I know if I'm eligible for MyKasih?",
            'How can I check if I qualify?',
        ):
            with self.subTest(query=query):
                html, topic = answer(self.sources, query, 'auto', 'mykasih-foundation', self.today)
                self.assertEqual(topic, 'sara-portal')
                self.assertIn('open the official SARA portal', html)
                self.assertIn('Semak Kelayakan', html)
                self.assertNotIn('MyKasih Foundation is', html)

    def test_personal_eligibility_decision_still_abstains(self):
        html, topic = answer(self.sources, 'Am I eligible for MyKasih?', 'auto', '', self.today)
        self.assertEqual(topic, '')
        self.assertIn('could not verify', html)

    def test_sara_definition_leads_with_the_aid_programme(self):
        html, topic = answer(self.sources, 'What is SARA?', 'en', today=self.today)
        self.assertEqual(topic, 'sara-portal')
        self.assertIn('cashless assistance programme', html)
        self.assertIn('essential goods', html)

    def test_purchase_question_uses_kiosk_evidence_instead_of_pass_overview(self):
        for language, query, expected in (
            ('en', 'Where can I purchase the Mutiara Pass?', 'Rapid Penang kiosks'),
            ('ms', 'Di mana saya boleh beli Pas Mutiara?', 'kiosk Rapid Penang'),
            ('zh', 'Mutiara Pass 在哪里买？', 'Rapid Penang 服务柜台'),
        ):
            with self.subTest(language=language):
                html, topic = answer(self.sources, query, language, today=self.today)
                self.assertEqual(topic, 'mot-mutiara')
                self.assertIn(expected, html)
                self.assertIn('Laporan%20Tahunan%202022.pdf#page=15', html)
                self.assertNotIn('unlimited monthly travel pass', html)

    def test_purchase_followup_names_pass_from_previous_turn(self):
        _, topic = answer(self.sources, 'What is Mutiara Pass?', 'en', today=self.today)
        with_context, _ = answer(self.sources, 'Where can I get it?', 'en', topic, self.today)
        without_context, _ = answer(self.sources, 'Where can I get it?', 'en', '', self.today)
        self.assertIn('Penang Sentral', with_context)
        self.assertNotIn('Penang Sentral', without_context)

    def test_unknown_purchase_detail_abstains_instead_of_repeating_overview(self):
        html, topic = answer(self.sources, 'Can I buy Mutiara Pass online?', 'en', today=self.today)
        self.assertEqual(topic, 'mot-mutiara')
        self.assertIn('could not verify that specific detail', html)
        self.assertNotIn('unlimited monthly travel pass', html)

    def test_rapid_kl_pass_list_does_not_substitute_penang(self):
        html, topic = answer(self.sources, 'what passes fo rapidkl offer?', 'en', today=self.today)
        self.assertEqual(topic, 'rapidkl-passes')
        self.assertIn('Rapid Bulanan', html)
        self.assertIn('Rapid Kota', html)
        self.assertNotIn('Rapid Ferry', html)

    def test_rapid_kl_my50_purchase_answers_with_verified_channel(self):
        html, topic = answer(self.sources, 'Where do I buy a Rapid KL My50 pass?', 'en',
                             today=self.today)
        self.assertEqual(topic, 'rapidkl-my50')
        self.assertIn('Touch ’n Go eWallet', html)
        self.assertNotIn('Rapid Ferry', html)

    def test_rapid_kl_unverified_purchase_detail_abstains(self):
        html, topic = answer(self.sources, 'Can I pay cash for Rapid KL My50 at every station?', 'en',
                             today=self.today)
        self.assertEqual(topic, 'rapidkl-my50')
        self.assertIn('could not verify that specific detail', html)
        self.assertNotIn('Penang Sentral', html)

    def test_rapid_kl_fresh_phrasings_use_the_correct_evidence(self):
        for language, query, match, phrase in (
            ('en', 'For Klang Valley travel, where can I get My50?', 'rapidkl-my50', 'Touch ’n Go eWallet'),
            ('ms', 'Apakah pilihan pas perjalanan untuk Rapid KL?', 'rapidkl-passes', 'Rapid Bulanan'),
            ('zh', 'Rapid KL 的交通通票有哪些？', 'rapidkl-passes', 'Rapid Keluarga'),
            ('en', 'Where can I buy the Rapid Kota pass?', 'rapidkl-passes', 'selected bus hubs'),
        ):
            with self.subTest(query=query):
                html, topic = answer(self.sources, query, language, today=self.today)
                self.assertEqual(topic, match)
                self.assertIn(phrase, html)
                self.assertNotIn('Penang Sentral', html)
