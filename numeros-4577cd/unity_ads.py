"""Converte o retrato interno Unity em contadores e faixas financeiras públicas."""
from datetime import date, datetime
from decimal import Decimal, InvalidOperation, ROUND_CEILING, ROUND_FLOOR

FORMATS = ('rewarded', 'banner')
COUNTERS = ('pedidos', 'impressoes', 'videos_completos')
RANGES = ('receita_usd_faixa', 'receita_brl_faixa', 'ecpm_usd_faixa')


def amount(value):
    if value is None:
        return None
    try:
        result = Decimal(str(value))
    except InvalidOperation as error:
        raise ValueError('Valor financeiro inválido') from error
    if isinstance(value, bool) or not result.is_finite() or result < 0:
        raise ValueError('Valor financeiro deve ser não negativo e finito')
    return result


def count(value):
    if value is not None and (type(value) is not int or value < 0):
        raise ValueError('Contador Unity deve ser inteiro não negativo ou null')
    return value


def band(value):
    value = amount(value)
    if value is None:
        return None
    lower = Decimal(0) if value < 1 else Decimal(10) ** value.adjusted()
    upper = Decimal(1) if value < 1 else lower * 10
    return dict(minimo=float(lower), maximo=float(upper))


def public_report(source, game_names):
    if source['schema'] != 1:
        raise ValueError('Schema interno Unity desconhecido')
    collected = date.fromisoformat(source['coletado_em'])
    updated = datetime.fromisoformat(source['atualizado_em'].replace('Z', '+00:00'))
    if updated.tzinfo is None:
        raise ValueError('Atualização Unity exige fuso')
    quote = source.get('cambio')
    rate = amount(quote['usd_brl']) if quote else None
    if quote and (not rate or date.fromisoformat(quote['data']) > collected):
        raise ValueError('Cotação deve ser positiva e não futura')

    def metrics(raw, game, form):
        usd = band(raw.get('receita_usd'))
        brl = None
        if usd is not None and rate is not None:
            brl = {key: float((Decimal(str(value)) * rate).quantize(Decimal('.01'), rounding=rounding))
                   for key, value, rounding in [('minimo', usd['minimo'], ROUND_FLOOR),
                                                ('maximo', usd['maximo'], ROUND_CEILING)]}
        return dict(jogo=game, formato=form, pedidos=count(raw.get('pedidos')),
                    impressoes=count(raw.get('impressoes')),
                    videos_completos='na' if form == 'banner' else count(raw.get('videos_completos')),
                    receita_usd_faixa=usd, receita_brl_faixa=brl,
                    ecpm_usd_faixa=band(raw.get('ecpm_usd')) if raw.get('impressoes') else None)

    def reconcile(total, parts):
        for key in COUNTERS:
            values = [r.get(key) for r in parts]
            if total.get(key) is not None and values and all(v is not None for v in values):
                if count(total[key]) != sum(count(v) for v in values):
                    raise ValueError('Total Unity não confere: ' + key)

    periods = source['periodos']
    if len(periods) != 2 or {p['tipo'] for p in periods} != {'dia', 'acumulado'}:
        raise ValueError('Unity exige um período do dia e um acumulado')
    output = []
    for period in periods:
        start, end = date.fromisoformat(period['inicio']), date.fromisoformat(period['fim'])
        if start > end or end > collected or (period['tipo'] == 'dia' and start != end):
            raise ValueError('Período Unity inválido')
        if period['fuso'] not in {'UTC', 'America/Sao_Paulo'} or type(period['parcial']) is not bool:
            raise ValueError('Fuso ou estado parcial inválido')
        games = {g['nome']: g for g in period['jogos']}
        if len(games) != len(period['jogos']) or not set(games) <= set(game_names):
            raise ValueError('Jogo Unity duplicado ou desconhecido')
        reconcile(period['total'], [games.get(name, {}) for name in game_names])
        rows = [metrics(period['total'], 'Todos os jogos', 'total')]
        for name in sorted(game_names):
            game = games.get(name, {})
            formats = {f['formato']: f for f in game.get('formatos', [])}
            if len(formats) != len(game.get('formatos', [])) or not set(formats) <= set(FORMATS):
                raise ValueError('Formato Unity duplicado ou desconhecido')
            reconcile(game, [formats.get(form, {}) for form in FORMATS])
            rows.append(metrics(game, name, 'total'))
            rows.extend(metrics(formats.get(form, {}), name, form) for form in FORMATS)
        output.append(dict(tipo=period['tipo'], inicio=period['inicio'], fim=period['fim'],
                           fuso=period['fuso'], parcial=period['parcial'], linhas=rows))
    return validate_public(dict(schema=1, coletado_em=source['coletado_em'], atualizado_em=source['atualizado_em'],
                                receita_metodo=source.get('receita_metodo', 'reportada'),
                                cambio=dict(usd_brl=float(rate), data=quote['data'], fonte='BCB PTAX venda') if quote else None,
                                periodos=output))


def validate_public(data):
    """Não permite que o cache público seja substituído pelo retrato financeiro interno."""
    if set(data) != {'schema', 'coletado_em', 'atualizado_em', 'receita_metodo', 'cambio', 'periodos'} or data['schema'] != 1:
        raise ValueError('Cache Unity público inválido')
    if data['receita_metodo'] not in {'reportada', 'estimada_ecpm_arredondado'}:
        raise ValueError('Método de receita desconhecido')
    collected = date.fromisoformat(data['coletado_em'])
    if datetime.fromisoformat(data['atualizado_em'].replace('Z', '+00:00')).tzinfo is None:
        raise ValueError('Atualização Unity exige fuso')
    quote = data['cambio']
    if quote is not None:
        if set(quote) != {'usd_brl', 'data', 'fonte'} or quote['fonte'] != 'BCB PTAX venda':
            raise ValueError('Cotação pública inválida')
        if not amount(quote['usd_brl']) or date.fromisoformat(quote['data']) > collected:
            raise ValueError('Cotação deve ser positiva e não futura')
    if len(data['periodos']) != 2 or {p['tipo'] for p in data['periodos']} != {'dia', 'acumulado'}:
        raise ValueError('Períodos Unity inválidos')
    for period in data['periodos']:
        if set(period) != {'tipo', 'inicio', 'fim', 'fuso', 'parcial', 'linhas'}:
            raise ValueError('Campos de período Unity não públicos')
        start, end = date.fromisoformat(period['inicio']), date.fromisoformat(period['fim'])
        if start > end or end > collected or (period['tipo'] == 'dia' and start != end):
            raise ValueError('Período Unity inválido')
        if period['fuso'] not in {'UTC', 'America/Sao_Paulo'} or type(period['parcial']) is not bool:
            raise ValueError('Fuso ou estado parcial inválido')
        for row in period['linhas']:
            if set(row) != {'jogo', 'formato', *COUNTERS, *RANGES}:
                raise ValueError('Campos financeiros exatos ou desconhecidos recusados no cache público')
            if row['formato'] not in {'total', *FORMATS}:
                raise ValueError('Formato Unity inválido')
            for key in COUNTERS:
                if not (key == 'videos_completos' and row['formato'] == 'banner' and row[key] == 'na'):
                    count(row[key])
            for key in RANGES:
                value = row[key]
                if value is not None:
                    if set(value) != {'minimo', 'maximo'} or value['minimo'] is None or value['maximo'] is None or amount(value['minimo']) >= amount(value['maximo']):
                        raise ValueError('Faixa financeira inválida')
                    if key != 'receita_brl_faixa' and value != band(value['minimo']):
                        raise ValueError('Faixa USD deve preservar a granularidade pública')
            usd, brl = row['receita_usd_faixa'], row['receita_brl_faixa']
            expected = None
            if usd is not None and quote is not None:
                rate = amount(quote['usd_brl'])
                expected = {key: float((Decimal(str(usd[key])) * rate).quantize(Decimal('.01'), rounding=rounding))
                            for key, rounding in [('minimo', ROUND_FLOOR), ('maximo', ROUND_CEILING)]}
            if brl != expected:
                raise ValueError('Faixa BRL deve derivar da faixa USD, nunca do valor interno')
    return data
