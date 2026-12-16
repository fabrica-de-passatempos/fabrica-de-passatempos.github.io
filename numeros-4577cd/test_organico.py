import unittest
from copy import deepcopy
from datetime import date,timedelta
from organico import report, FIELDS

class OrganicTests(unittest.TestCase):
    def sample(self):
        def row(day, **values):
            return dict(jogo='Encaixa!', data=day, fonte='Play Console', coletado_em='2026-12-20T08:00:00-03:00', **{f: values.get(f) for f in FIELDS})
        return dict(schema=1, coletado_em='2026-12-20T08:00:00-03:00', nota='Limites', escopo='Mesmo escopo', inicio_acompanhamento='2026-12-16', dias=[*[row((date(2026,11,18)+timedelta(days=d)).isoformat(),busca=1,explorar=1) for d in range(16)], *[row('2026-12-'+str(d),busca=2,explorar=2) for d in (16,17,18)]])
    def test_missing_is_not_zero_and_no_paid_residual(self):
        s=self.sample(); s['dias'][16]['busca']=None; s['dias'][16]['pagas_diretas']=10
        r=report(s); self.assertIsNone(r['dias'][2]['organico']); self.assertEqual(r['jogos'][0]['tendencia'],'aguardando dados comparáveis')
    def test_trend_after_three_complete_days(self):
        r=report(self.sample())['jogos'][0];self.assertEqual(r['variacao_percentual'],100);self.assertEqual(r['tendencia'],'alta')
    def test_zero_baseline_has_no_percentage(self):
        s=self.sample();[r.update(busca=0,explorar=0) for r in s['dias'][:16]]
        self.assertIsNone(report(s)['jogos'][0]['variacao_percentual'])
    def test_duplicate_and_invalid_counts_rejected(self):
        s=self.sample();s['dias'].append(deepcopy(s['dias'][0]))
        with self.assertRaises(ValueError):report(s)
        s=self.sample();s['dias'][0]['busca']=True
        with self.assertRaises(ValueError):report(s)
    def test_observed_denominator_excludes_unknown(self):
        s=self.sample();s['dias'][16]['busca']=None
        p=report(s)['jogos'][0]['periodos']['pos']['organico'];self.assertEqual(p['dias_observados'],2);self.assertEqual(p['dias_janela'],3)
if __name__ == '__main__':unittest.main()
