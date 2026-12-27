import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'study'))
from analyze import money, profile


class PilotTests(unittest.TestCase):
    def test_signed_and_positive(self):
        rows = [dict(amount_usd=v, child_award=False) for v in (None, -3, 0, 9)]
        rows.append(dict(amount_usd=500, child_award=True))
        result = money(rows)
        self.assertEqual((result['sum'], result['median'], result['analyzed']), (6, 0, 3))
        self.assertEqual(money(rows, True)['median'], 9)
        self.assertIsNone(money(rows[:1])['sum'])

    def test_known_false_and_multiple(self):
        row = dict(country='Multiple', country_basis='Multiple institution countries',
                   scope=False, year=2018, topic='A', amount_usd=0, linked_outputs=0)
        result = profile([row, dict(row, country=None, country_basis=None, scope=None)])
        self.assertEqual((result['complete_five'], result['proxy'], result['direct']), (1, 1, 0))
        self.assertEqual(result['scope_missing_pct'], 50)
        self.assertEqual(result['zero_links'], 2)
