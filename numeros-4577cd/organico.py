"""Comparação descritiva por origem; ND não vira zero nem efeito causal."""
from datetime import date, timedelta

GAMES = ('Encaixa!', 'Mar de Argolas')
FIELDS = ('busca', 'explorar', 'pagas_diretas', 'nao_atribuido', 'novos_total', 'ativos_dau', 'instalacoes_retidas')


def report(source):
    if source['schema'] != 1:
        raise ValueError('Schema orgânico inválido')
    collected = date.fromisoformat(source['coletado_em'][:10])
    seen = set()
    clean = []
    for row in source['dias']:
        day = date.fromisoformat(row['data'])
        key = row['jogo'], row['data']
        if row['jogo'] not in GAMES or key in seen or day > collected:
            raise ValueError('Dia/jogo orgânico inválido ou duplicado')
        seen.add(key)
        if not row.get('fonte') or not row.get('coletado_em'):
            raise ValueError('Fonte obrigatória')
        for field in FIELDS:
            value = row[field]
            if value is not None and (type(value) is not int or value < 0):
                raise ValueError('Contagem inválida')
        r = {k: row[k] for k in ('jogo', 'data', *FIELDS)}
        r['organico'] = row['busca'] + row['explorar'] if row['busca'] is not None and row['explorar'] is not None else None
        r['periodo'] = 'antes' if day <= date(2026,12,3) else ('durante' if day <= date(2026,12,15) else 'pos')
        clean.append(r)
    result = []
    for game in GAMES:
        days = [r for r in clean if r['jogo'] == game]
        periods = {}
        for period in ('antes', 'durante', 'pos'):
            bounds = {'antes': (date(2026,11,18), date(2026,12,3)), 'durante': (date(2026,12,4),date(2026,12,15)), 'pos': (date(2026,12,16), collected-timedelta(days=2))}
            begin, end = bounds[period]
            end = min(end, collected-timedelta(days=2))
            expected = max(0, (end-begin).days+1)
            window = [r for r in days if begin <= date.fromisoformat(r['data']) <= end]
            metrics = {}
            for field in (*FIELDS, 'organico'):
                values = [r[field] for r in window if r[field] is not None]
                metrics[field] = dict(media=round(sum(values)/len(values), 2) if values else None,
                                      dias_observados=len(values), dias_janela=expected)
            periods[period] = metrics
        baseline, post = periods['antes']['organico'], periods['pos']['organico']
        # No trend from partial windows, fewer than 3 observed post days, or zero baseline.
        ready = (baseline['dias_observados'] == baseline['dias_janela'] > 0
                 and post['dias_observados'] == post['dias_janela'] >= 3 and baseline['media'] > 0)
        delta = round((post['media']/baseline['media']-1)*100, 1) if ready else None
        trend = ('alta' if delta > 0 else 'queda' if delta < 0 else 'estável') if ready else 'aguardando dados comparáveis'
        result.append(dict(jogo=game, periodos=periods, tendencia=trend, variacao_percentual=delta))
    return dict(coletado_em=source['coletado_em'], nota=source['nota'], escopo=source['escopo'],
                inicio_acompanhamento=source['inicio_acompanhamento'], jogos=result,
                dias=sorted(clean,key=lambda r:(r['data'],r['jogo']),reverse=True))
