import copy
import json
import unittest
from pathlib import Path
from retencao import report


class RetentionTests(unittest.TestCase):
    def setUp(self):
        self.source = json.loads((Path(__file__).parent/'fontes/retencao-receita.json').read_text())
        self.games = [r['jogo'] for r in self.source['jogos']]

    def test_observed_zero_rate_is_preserved_but_absence_remains_null(self):
        source = copy.deepcopy(self.source)
        source['jogos'][1]['d7']['valor'] = 0
        result = report(source, self.games)
        self.assertIsNone(result['jogos'][0]['d7']['valor'])
        self.assertEqual(result['jogos'][1]['d7']['valor'], 0)
        self.assertIsNone(result['jogos'][0]['d1_percentual'])

    def test_duplicate_game_is_rejected(self):
        self.source['jogos'].append(copy.deepcopy(self.source['jogos'][0]))
        with self.assertRaises(ValueError): report(self.source, self.games)

    def test_no_uninstall_rows_does_not_become_zero(self):
        row = next(r for r in self.source['jogos'] if r['desinstalacoes']['dias_com_linha'] == 0)
        row['desinstalacoes']['eventos_observados'] = 0
        with self.assertRaises(ValueError): report(self.source, self.games)

    def test_invalid_rates_are_rejected(self):
        for value in [-1, 101, True, float('nan')]:
            with self.subTest(value=value):
                source = copy.deepcopy(self.source)
                source['jogos'][1]['d7']['valor'] = value
                with self.assertRaises(ValueError): report(source, self.games)

    def test_dated_value_and_public_financial_guard(self):
        source = copy.deepcopy(self.source)
        source['jogos'][0]['d7']['valor'] = 3
        with self.assertRaises(ValueError): report(source, self.games)
        self.source['jogos'][0]['receita_por_jogador'] = .15
        with self.assertRaises(ValueError): report(self.source, self.games)
