from datetime import date
from http.client import HTTPConnection
from threading import Thread
import unittest
from urllib.parse import urlencode

from app import make_server
from navigator.retrieval import load_sources, search


class NavigatorTests(unittest.TestCase):
    def setUp(self):
        self.sources = load_sources()
        self.today = date(2026, 12, 7)

    def test_simplified_chinese_routes_to_public_appointment_evidence(self):
        result = search(self.sources, '怎么查看已预约的门诊？', 'zh', self.today)
        self.assertEqual(result.matches[0].source['id'], 'mysejahtera-appointments')
        self.assertEqual(result.matches[0].source['language'], 'en')

    def test_related_but_unsupported_request_abstains(self):
        result = search(self.sources, 'How do I cancel a MySejahtera appointment?', 'en', self.today)
        self.assertEqual(result.reason, 'weak')
        self.assertEqual(result.matches, [])

    def test_personal_benefit_amount_abstains(self):
        for language, query in (
            ('en', 'Will MyKasih pay me this month?'),
            ('ms', 'Berapa saya dapat untuk bantuan SARA?'),
            ('zh', '我能领多少 SARA 援助金？'),
        ):
            with self.subTest(language=language):
                result = search(self.sources, query, language, self.today)
                self.assertEqual(result.reason, 'weak')
                self.assertEqual(result.matches, [])

    def test_two_covered_intents_require_disambiguation(self):
        result = search(self.sources, 'Mutiara Pass and JKM18', 'en', self.today)
        self.assertEqual(result.reason, 'ambiguous')
        self.assertEqual(result.matches, [])

    def test_stale_source_never_supplies_passages(self):
        result = search(self.sources, 'Where can I get JKM18?', 'en', date(2027, 4, 1))
        self.assertEqual(result.reason, 'stale')
        self.assertEqual(result.matches, [])
        self.assertEqual(result.referral['id'], 'jkm-assistance')

    def test_browser_form_shows_source_and_does_not_echo_query(self):
        with make_server(0, self.sources, self.today) as server:
            worker = Thread(target=server.serve_forever, daemon=True)
            worker.start()
            connection = HTTPConnection('127.0.0.1', server.server_port, timeout=5)
            try:
                connection.request('GET', '/')
                page = connection.getresponse()
                page.read()
                origin = 'null' if page.getheader('Referrer-Policy') == 'no-referrer' else (
                    f'http://127.0.0.1:{server.server_port}')
                form = urlencode({
                    'language': 'en',
                    'query': 'Where can I see my booked MySejahtera appointment <private>',
                })
                headers = {'Content-Type': 'application/x-www-form-urlencoded', 'Origin': origin}
                connection.request('POST', '/', form, headers)
                response = connection.getresponse()
                body = response.read().decode()
                self.assertEqual(response.status, 200)
                self.assertEqual(page.getheader('Referrer-Policy'), 'same-origin')
                self.assertIn('Matched official sources', body)
                self.assertIn('look under Upcoming Appointments', body)
                self.assertIn('2026-12-07', body)
                self.assertNotIn('private', body)
                self.assertEqual(response.getheader('Cache-Control'), 'no-store')
                for blocked_origin in ('null', 'https://example.com'):
                    connection.request('POST', '/', form, {**headers, 'Origin': blocked_origin})
                    blocked = connection.getresponse()
                    blocked.read()
                    self.assertEqual(blocked.status, 403)
                form = urlencode({'language': 'auto', 'query': 'How does it work?',
                                  'previous_topic': 'mykasih-foundation'})
                connection.request('POST', '/answer', form, headers)
                response = connection.getresponse()
                body = response.read().decode()
                self.assertEqual(response.status, 200)
                self.assertIn('data-topic="mykasih-foundation"', body)
                self.assertIn('buy groceries', body)
                self.assertNotIn('How does it work?', body)
            finally:
                connection.close()
                server.shutdown()
                worker.join()
