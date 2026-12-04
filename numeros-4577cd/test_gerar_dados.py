import copy
import unittest
from gerar_dados import build, counter


def sample():
    date = '2026-11-10T16:00:00-03:00'
    return dict(coletado_em=date,
        jogos=[dict(nome='Lançado', publicado=True, downloads=10, fonte='Play: instalações totais', coletado_em=date),
               dict(nome='Em revisão', publicado=False, downloads=90, fonte='Play', coletado_em=date)],
        pecas=[dict(id='a', titulo='Mesmo título', jogo='Lançado', fonte='Master A'),
               dict(id='b', titulo='Mesmo título', jogo='Lançado', fonte='Master B')],
        posts=[dict(rede='YouTube', id='1', peca='a', views=100, fonte='Studio', coletado_em=date),
               dict(rede='Instagram', id='2', peca='a', views=30, fonte='Meta', coletado_em=date),
               dict(rede='TikTok', id='3', peca='b', views=0, fonte='Studio', coletado_em=date)])


class Tests(unittest.TestCase):
    def test_group_by_piece_not_title_and_only_published_apps(self):
        result = build(sample())
        self.assertEqual(result['downloads_totais'], 10)
        self.assertEqual(result['jogos'], [dict(nome='Lançado', downloads=10)])
        self.assertEqual([p['views'] for p in result['posts']], [130, 0])
        self.assertEqual(result['visualizacoes_totais'], 130)

    def test_latest_snapshot_once_including_decreasing_count(self):
        source = sample()
        previous = copy.deepcopy(source['posts'][0])
        previous.update(coletado_em='2026-11-09T16:00:00-03:00', views=120)
        source['posts'].extend([previous, copy.deepcopy(source['posts'][0])])
        self.assertEqual(build(source)['visualizacoes_totais'], 130)

    def test_unknown_and_unsourced_are_not_zero(self):
        source = sample()
        source['jogos'][0]['downloads'] = None
        source['posts'][0]['fonte'] = ''
        result = build(source)
        self.assertIsNone(result['downloads_totais'])
        self.assertEqual(result['jogos'], [])
        self.assertEqual(result['visualizacoes_totais'], 30)
        source['posts'] = []
        self.assertIsNone(build(source)['visualizacoes_totais'])

    def test_total_is_not_only_top_ten(self):
        source = sample()
        for i in range(11):
            source['pecas'].append(dict(id=str(i), titulo=str(i), jogo='Lançado', fonte='Master'))
            source['posts'].append(dict(rede='Facebook', id=str(i), peca=str(i), views=1,
                                        fonte='Meta', coletado_em=source['coletado_em']))
        result = build(source)
        self.assertEqual(len(result['posts']), 10)
        self.assertEqual(result['visualizacoes_totais'], 141)

    def test_counter_locale_and_invalid_values(self):
        self.assertEqual(counter('1.213'), 1213)
        for value in [1.213, True, -1, '1,2 mil', '1,213', float('nan')]:
            with self.subTest(value=value), self.assertRaises(ValueError):
                counter(value)

    def test_conflicting_identity_and_snapshot_rejected(self):
        for field, value in [('peca', 'b'), ('views', 101)]:
            source = sample()
            duplicate = dict(source['posts'][0], **{field: value})
            source['posts'].append(duplicate)
            with self.assertRaises(ValueError):
                build(source)

    def test_combined_meta_not_counted_twice(self):
        source = sample()
        source['posts'][0]['rede'] = 'Meta (IG+FB)'
        with self.assertRaises(ValueError):
            build(source)
        source['posts'].pop(1)
        self.assertEqual(build(source)['visualizacoes_totais'], 100)

    def test_privacy(self):
        for field, value in [('email', 'pessoa@example.com'), ('nota', 'https://play.google.com/console/apps/123')]:
            source = sample()
            source[field] = value
            with self.assertRaises(ValueError):
                build(source)

    def test_network_totals_count_unique_posts_not_pieces_or_snapshots(self):
        source = sample()
        source['posts'].extend([
            dict(source['posts'][0]),
            dict(source['posts'][0], id='4', views=50),
            dict(source['posts'][0], views=200, coletado_em='2026-11-09T16:00:00-03:00'),
        ])
        rows = {r['rede']: r for r in build(source)['redes']}
        self.assertEqual(rows['YouTube'], dict(rede='YouTube', views=150, percentual=83.33, posts=2, media=75.0))
        self.assertEqual(rows['Instagram']['percentual'], 16.67)
        self.assertEqual(rows['TikTok'], dict(rede='TikTok', views=0, percentual=0.0, posts=1, media=0.0))
        self.assertEqual(rows['Facebook'], dict(rede='Facebook', views=None, percentual=None, posts=0, media=None))

    def test_networks_ignore_unknown_unsourced_and_top_ten_limit(self):
        source = sample()
        source['posts'].extend([
            dict(source['posts'][0], id='unknown', views=None),
            dict(source['posts'][0], id='unsourced', fonte=''),
        ])
        for i in range(11):
            source['posts'].append(dict(source['posts'][0], id=str(i + 10), views=10))
        result = build(source)
        row = result['redes'][0]
        self.assertEqual((row['rede'], row['views'], row['posts'], row['media']), ('YouTube', 210, 12, 17.5))
        self.assertEqual(sum(r['views'] or 0 for r in result['redes']), result['visualizacoes_totais'])

    def test_network_combined_meta_is_not_allocated_to_individual_networks(self):
        source = sample()
        source['posts'][0]['rede'] = 'Meta (IG+FB)'
        source['posts'].pop(1)
        rows = {r['rede']: r for r in build(source)['redes']}
        self.assertEqual(rows['Meta (IG+FB)']['views'], 100)
        self.assertIsNone(rows['Facebook']['views'])
        self.assertIsNone(rows['Instagram']['views'])

    def test_network_zero_total_and_no_observations_are_distinct(self):
        source = sample()
        for post in source['posts']:
            post['views'] = 0
        rows = build(source)['redes']
        self.assertEqual(rows[0]['percentual'], 0.0)
        self.assertEqual(rows[0]['media'], 0.0)
        source['posts'] = []
        self.assertTrue(all(r['views'] is None and r['media'] is None for r in build(source)['redes']))

    def test_daily_history_keeps_real_dates_and_latest_collection_in_brazil(self):
        first = sample()
        first['coletado_em'] = '2026-11-10T22:00:00-03:00'
        history = build(first)['historico_redes']
        source = sample()
        source['coletado_em'] = '2026-11-11T02:00:00+00:00'  # Ainda dia 10 no Brasil.
        source['posts'][0]['views'] = 80  # Revisão para baixo é válida.
        result = build(source, history)
        self.assertEqual(len(result['historico_redes']), 1)
        self.assertEqual(result['historico_redes'][0]['redes'][0]['views'], 80)
        source['coletado_em'] = '2026-11-13T08:00:00-03:00'
        result = build(source, result['historico_redes'])
        self.assertEqual([r['coletado_em'] for r in result['historico_redes']],
                         ['2026-11-11T02:00:00+00:00', '2026-11-13T08:00:00-03:00'])
        self.assertEqual(build(source, result['historico_redes']), result)  # Reexecução idempotente.

    def test_history_rejects_duplicate_network_missing_network_and_conflicting_collection(self):
        source = sample()
        history = build(source)['historico_redes']
        for broken in [history[0]['redes'][:-1], history[0]['redes'][:-1] + [history[0]['redes'][0]]]:
            with self.subTest(broken=broken), self.assertRaises(ValueError):
                build(source, [dict(history[0], redes=broken)])
        source['posts'][0]['views'] = 80
        with self.assertRaises(ValueError):
            build(source, history)

    def test_five_network_totals_use_the_entire_denominator(self):
        source = sample()
        source['posts'] = [dict(source['posts'][0], rede=network, id=str(i), views=value)
                           for i, (network, value) in enumerate([
                               ('YouTube', 22346), ('Instagram', 15362), ('Facebook', 12648),
                               ('TikTok', 2633), ('Meta (IG+FB)', 665)])]
        # Meta agregado precisa ser uma peça distinta das observações individuais.
        source['posts'][-1]['peca'] = 'b'
        result = build(source)
        self.assertEqual(result['visualizacoes_totais'], 53654)
        self.assertEqual([r['percentual'] for r in result['redes']], [41.65, 28.63, 23.57, 4.91, 1.24])

    def test_cli_persists_history_and_is_idempotent_without_changing_source(self):
        import json
        import subprocess
        import sys
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            script = root / 'gerar_dados.py'
            script.write_text((Path(__file__).parent / 'gerar_dados.py').read_text())
            (root / 'unity_ads.py').write_text((Path(__file__).parent / 'unity_ads.py').read_text())
            source_path, history_path = root / 'source.json', root / 'history.json'
            source = sample()
            source_path.write_text(json.dumps(source))
            command = [sys.executable, str(script), '--fonte', str(source_path), '--historico', str(history_path)]
            subprocess.run(command, check=True, capture_output=True)
            source['coletado_em'] = '2026-11-12T08:00:00-03:00'
            source['posts'][0]['views'] = 110
            source_path.write_text(json.dumps(source))
            before = source_path.read_bytes()
            subprocess.run(command, check=True, capture_output=True)
            data = json.loads((root / 'dados.json').read_text())
            history = json.loads(history_path.read_text())
            self.assertEqual(len(history['coletas']), 2)
            self.assertEqual([r['redes'][0]['views'] for r in history['coletas']], [100, 110])
            self.assertEqual(data['historico_redes'], history['coletas'])
            frozen = ((root / 'dados.json').read_bytes(), history_path.read_bytes())
            subprocess.run(command, check=True, capture_output=True)
            self.assertEqual(((root / 'dados.json').read_bytes(), history_path.read_bytes()), frozen)
            self.assertEqual(source_path.read_bytes(), before)
            source['email'] = 'private@example.com'
            source_path.write_text(json.dumps(source))
            self.assertNotEqual(subprocess.run(command, capture_output=True).returncode, 0)
            self.assertEqual(((root / 'dados.json').read_bytes(), history_path.read_bytes()), frozen)

    def test_public_output_is_minimal(self):
        result = build(sample())
        self.assertEqual(set(result), {'schema', 'coletado_em', 'downloads_totais', 'visualizacoes_totais', 'jogos', 'posts', 'redes', 'historico_redes'})
        self.assertNotIn('rede', result['posts'][0])
        self.assertNotIn('fonte', result['posts'][0])


if __name__ == '__main__':
    unittest.main()
