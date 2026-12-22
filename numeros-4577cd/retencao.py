"""Valida métricas agregadas Play sem trocar ND por zero ou inventar coortes."""
from datetime import date, datetime
from math import isfinite


def report(source, games):
    if source['schema'] != 1:
        raise ValueError('Schema de retenção desconhecido')
    if datetime.fromisoformat(source['coletado_em']).tzinfo is None:
        raise ValueError('Coleta de retenção exige fuso')
    rows = source['jogos']
    names = [r['jogo'] for r in rows]
    if len(set(names)) != len(names) or set(names) != set(games):
        raise ValueError('Retenção exige uma linha por jogo publicado')
    for row in rows:
        # Não aceitar novas informações financeiras exatas ou IDs de jogadores.
        if set(row) != {'jogo', 'd1_percentual', 'd7', 'd30_percentual', 'dau', 'desinstalacoes', 'receita_por_jogador'}:
            raise ValueError('Campos desconhecidos na retenção')
        for key in ['d1_percentual', 'd30_percentual']:
            percentage(row[key])
        if row['receita_por_jogador'] is not None:
            raise ValueError('Receita por jogador exige método e faixas reconciliados')
        for key in ['d7', 'dau']:
            metric = row[key]
            if set(metric) != {'valor', 'data', 'provisorio', 'coletado_em'}:
                raise ValueError('Métrica sem proveniência explícita')
            if type(metric['provisorio']) is not bool:
                raise ValueError('Estado preliminar inválido')
            if datetime.fromisoformat(metric['coletado_em'].replace('Z', '+00:00')).tzinfo is None:
                raise ValueError('Métrica exige fuso de coleta')
            if (metric['valor'] is None) != (metric['data'] is None):
                raise ValueError('Valor exige sua data observada')
            if metric['data'] is not None:
                date.fromisoformat(metric['data'])
            (percentage if key == 'd7' else counter)(metric['valor'])
        loss = row['desinstalacoes']
        if set(loss) != {'eventos_observados', 'dias_com_linha', 'dias_janela', 'inicio', 'fim', 'coletado_em'}:
            raise ValueError('Desinstalações exigem período e cobertura')
        for key in ['eventos_observados', 'dias_com_linha', 'dias_janela']:
            counter(loss[key])
        if not loss['dias_janela'] or loss['dias_com_linha'] is None or loss['dias_com_linha'] > loss['dias_janela']:
            raise ValueError('Cobertura inválida')
        if loss['dias_com_linha'] == 0 and loss['eventos_observados'] is not None:
            raise ValueError('Ausência não comprova zero')
        if date.fromisoformat(loss['inicio']) > date.fromisoformat(loss['fim']):
            raise ValueError('Período invertido')
        if datetime.fromisoformat(loss['coletado_em'].replace('Z', '+00:00')).tzinfo is None:
            raise ValueError('Desinstalações exigem fuso de coleta')
    return source


def percentage(value):
    if value is not None and (type(value) not in (int, float) or not isfinite(value) or not 0 <= value <= 100):
        raise ValueError('Taxa deve estar entre0 e100 ou ser ND')


def counter(value):
    if value is not None and (type(value) is not int or value < 0):
        raise ValueError('Contador deve ser inteiro não negativo ou ND')
