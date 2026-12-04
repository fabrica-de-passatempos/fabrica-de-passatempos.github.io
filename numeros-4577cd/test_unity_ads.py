import copy
import json
import tempfile
import unittest
from pathlib import Path

from unity_ads import public_report, validate_public


def sample():
    # Dados sintéticos; não são as métricas financeiras do estúdio.
    game = dict(nome='Jogo fictício', pedidos=8, impressoes=6, videos_completos=None,
                receita_usd='0.00', ecpm_usd='0.37', formatos=[
                    dict(formato='rewarded', pedidos=None, impressoes=3, videos_completos=None,
                         receita_usd='0.00', ecpm_usd='0.69'),
                    dict(formato='banner', pedidos=None, impressoes=3, videos_completos=None,
                         receita_usd='0.00', ecpm_usd='0.11')])
    return dict(schema=1, coletado_em='2026-12-03', atualizado_em='2026-12-03T23:00:00Z',
                cambio=dict(usd_brl='5.6065', data='2026-12-03'), periodos=[
                    dict(tipo=kind, inicio=start, fim='2026-12-03', fuso='UTC', parcial=True,
                         total=dict(pedidos=8, impressoes=6, videos_completos=None,
                                    receita_usd='0.00', ecpm_usd='0.37'), jogos=[copy.deepcopy(game)])
                    for kind, start in [('dia', '2026-12-03'), ('acumulado', '2026-11-20')]])


class UnityTests(unittest.TestCase):
    def test_public_report_keeps_unknown_requests_and_completions_not_impressions(self):
        data = public_report(sample(), ['Jogo fictício'])
        rows = data['periodos'][1]['linhas']
        self.assertEqual([(r['jogo'], r['formato']) for r in rows],
                         [('Todos os jogos', 'total'), ('Jogo fictício', 'total'),
                          ('Jogo fictício', 'rewarded'), ('Jogo fictício', 'banner')])
        self.assertEqual(rows[1]['pedidos'], 8)
        self.assertIsNone(rows[2]['pedidos'])
        self.assertIsNone(rows[2]['videos_completos'])
        self.assertEqual(rows[3]['videos_completos'], 'na')
        self.assertEqual(rows[2]['impressoes'], 3)

    def test_money_and_ecpm_are_ranges_even_for_displayed_zero_and_no_private_fields_leak(self):
        source = sample()
        source['console_url'] = 'https://cloud.unity.com/organizations/private'
        source['periodos'][0]['jogos'][0]['estimativa_reconstruida'] = '0.1234567'
        data = public_report(source, ['Jogo fictício'])
        row = data['periodos'][0]['linhas'][1]
        self.assertEqual(row['receita_usd_faixa'], {'minimo': 0.0, 'maximo': 1.0})
        self.assertEqual(row['receita_brl_faixa'], {'minimo': 0.0, 'maximo': 5.61})
        self.assertEqual(row['ecpm_usd_faixa'], {'minimo': 0.0, 'maximo': 1.0})
        self.assertNotIn('0.1234567', json.dumps(data))
        self.assertNotIn('console_url', data)
        self.assertNotIn('receita_usd', row)
        self.assertNotIn('ecpm_usd', row)
        self.assertEqual(validate_public(data), data)

    def test_large_money_stays_coarse_and_currency_is_not_converted_without_quote(self):
        source = sample()
        source['cambio'] = None
        for period in source['periodos']:
            period['total']['receita_usd'] = '12.34'
        data = public_report(source, ['Jogo fictício'])
        row = data['periodos'][0]['linhas'][0]
        self.assertEqual(row['receita_usd_faixa'], {'minimo': 10.0, 'maximo': 100.0})
        self.assertIsNone(row['receita_brl_faixa'])

    def test_missing_game_and_metric_remain_unknown_instead_of_zero(self):
        data = public_report(sample(), ['Jogo fictício', 'Atlas do Tempo'])
        row = next(r for r in data['periodos'][0]['linhas'] if r['jogo'] == 'Atlas do Tempo')
        self.assertIsNone(row['pedidos'])
        self.assertIsNone(row['impressoes'])
        self.assertIsNone(row['receita_usd_faixa'])
        self.assertIsNone(row['ecpm_usd_faixa'])

    def test_duplicate_identity_and_conflicting_game_format_totals_fail(self):
        source = sample()
        source['periodos'][0]['jogos'].append(copy.deepcopy(source['periodos'][0]['jogos'][0]))
        with self.assertRaises(ValueError):
            public_report(source, ['Jogo fictício'])
        source = sample()
        source['periodos'][0]['jogos'][0]['formatos'][0]['impressoes'] = 4
        with self.assertRaises(ValueError):
            public_report(source, ['Jogo fictício'])
        source = sample()
        source['periodos'][0]['total']['pedidos'] = 9
        with self.assertRaises(ValueError):
            public_report(source, ['Jogo fictício'])

    def test_invalid_financial_values_and_rates_are_rejected(self):
        for value in ['NaN', '-1', 'Infinity', True]:
            source = sample()
            source['periodos'][0]['total']['receita_usd'] = value
            with self.subTest(value=value), self.assertRaises(ValueError):
                public_report(source, ['Jogo fictício'])
        source = sample()
        source['cambio']['usd_brl'] = 0
        with self.assertRaises(ValueError):
            public_report(source, ['Jogo fictício'])

    def test_cli_only_writes_financial_ranges_and_rejects_internal_source_in_repo(self):
        import subprocess
        import sys
        from test_gerar_dados import sample as observation_sample
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            site = root / 'site' / 'numeros-4577cd'
            (site / 'fontes').mkdir(parents=True)
            for name in ['gerar_dados.py', 'unity_ads.py']:
                (site / name).write_text((Path(__file__).parent / name).read_text())
            observations = observation_sample()
            observations['jogos'][0]['nome'] = 'Jogo fictício'
            (site / 'fontes/observacoes.json').write_text(json.dumps(observations))
            internal = sample()
            internal['periodos'][0]['total']['receita_usd'] = '12.345678'
            private = root / 'interno.json'
            private.write_text(json.dumps(internal))
            subprocess.run([sys.executable, str(site / 'gerar_dados.py'), '--unity-privado', str(private)],
                           check=True, capture_output=True)
            cache = json.loads((site / 'fontes/unity-publico.json').read_text())
            data = json.loads((site / 'dados.json').read_text())
            self.assertEqual(data['unity_ads'], cache)
            for target in [site / 'dados.json', site / 'fontes/unity-publico.json']:
                self.assertNotIn('12.345678', target.read_text())
                self.assertNotIn('"receita_usd":', target.read_text())
                self.assertNotIn('cloud.unity.com', target.read_text())
            frozen = (site / 'dados.json').read_bytes()
            subprocess.run([sys.executable, str(site / 'gerar_dados.py')], check=True, capture_output=True)
            self.assertEqual((site / 'dados.json').read_bytes(), frozen)
            bad_path = site / 'privado.json'
            bad_path.write_text(private.read_text())
            result = subprocess.run([sys.executable, str(site / 'gerar_dados.py'), '--unity-privado', str(bad_path)], capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual((site / 'dados.json').read_bytes(), frozen)

    def test_public_cache_rejects_exact_financial_fields(self):
        data = public_report(sample(), ['Jogo fictício'])
        data['periodos'][0]['linhas'][0]['receita_usd'] = '0.1234567'
        with self.assertRaises(ValueError):
            validate_public(data)

    def test_public_cache_rejects_narrow_ranges_and_exact_reconstruction_through_brl(self):
        for key, value in [('ecpm_usd_faixa', dict(minimo=.1234, maximo=.1235)),
                           ('receita_brl_faixa', dict(minimo=.69, maximo=.70))]:
            data = public_report(sample(), ['Jogo fictício'])
            data['periodos'][0]['linhas'][0][key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                validate_public(data)

    def test_requests_below_impressions_are_preserved_without_inventing_fill_rate(self):
        source = sample()
        for period in source['periodos']:
            period['total']['pedidos'] = period['jogos'][0]['pedidos'] = 0
        data = public_report(source, ['Jogo fictício'])
        self.assertEqual(data['periodos'][0]['linhas'][0]['pedidos'], 0)
        self.assertEqual(data['periodos'][0]['linhas'][0]['impressoes'], 6)


if __name__ == '__main__':
    unittest.main()
