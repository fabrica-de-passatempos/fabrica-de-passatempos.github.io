#!/usr/bin/env python3
"""Gera totais, rankings e evolução por rede de contadores agregados com fonte."""
import argparse
import json
import re
from datetime import datetime
from pathlib import Path
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent
NETWORKS = ('YouTube', 'Instagram', 'Facebook', 'TikTok', 'Meta (IG+FB)')


def privacy(obj):
    """O repositório é público, mesmo que a página não tenha link no menu."""
    if isinstance(obj, dict):
        for key, value in obj.items():
            if key.lower() in {'email', 'token', 'senha', 'cookie', 'api_key', 'jogador_id', 'conta', 'pagamento'}:
                raise ValueError('Campo privado recusado: ' + key)
            privacy(value)
    elif isinstance(obj, list):
        for value in obj:
            privacy(value)
    elif isinstance(obj, str):
        if re.search(r'[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}|sk_[a-z0-9]{16,}|gh[pousr]_[a-zA-Z0-9]{20,}|AIza[\w-]{20,}|Bearer\s+\S+', obj):
            raise ValueError('Dado privado recusado')
        if obj.startswith(('http://', 'https://')):
            u = urlsplit(obj)
            if u.scheme != 'https' or u.username or u.password or u.hostname not in {
                'github.com', 'youtu.be', 'www.youtube.com', 'www.instagram.com',
                'www.facebook.com', 'www.tiktok.com', 'play.google.com',
            } or '/console/' in u.path:
                raise ValueError('Somente links públicos aprovados')


def counter(value):
    # Contadores são inteiros; 1.213 numérico não pode virar 1 view silenciosamente.
    if value is None:
        return None
    if isinstance(value, str) and re.fullmatch(r'(?:\d+|\d{1,3}(?:\.\d{3})+)', value):
        value = int(value.replace('.', ''))
    if type(value) is not int or value < 0:
        raise ValueError('Contador deve ser inteiro não negativo ou null')
    return value


def observed(row):
    if not row.get('fonte') or not row.get('coletado_em'):
        return False
    datetime.fromisoformat(row['coletado_em'])
    return True


def daily_history(history, current):
    """Uma coleta real por dia BRT; não preenche dias sem leitura."""
    privacy(history)
    days = {}
    for snapshot in [*history, current]:
        instant = datetime.fromisoformat(snapshot['coletado_em'])
        if instant.tzinfo is None:
            raise ValueError('Coleta histórica exige fuso horário')
        rows = snapshot['redes']
        if len(rows) != len(NETWORKS) or {r['rede'] for r in rows} != set(NETWORKS):
            raise ValueError('Histórico exige uma linha por rede')
        by_network = {r['rede']: r for r in rows}
        clean = []
        for network in NETWORKS:
            row = by_network[network]
            views, posts = counter(row['views']), counter(row['posts'])
            if posts is None or (views is None) != (posts == 0):
                raise ValueError('Histórico sem contador exige zero posts observados')
            clean.append(dict(rede=network, views=views, posts=posts))
        day = instant.astimezone(ZoneInfo('America/Sao_Paulo')).date()
        previous = days.get(day)
        if previous:
            before = datetime.fromisoformat(previous['coletado_em'])
            if before == instant and previous['redes'] != clean:
                raise ValueError('Contadores históricos conflitantes na mesma coleta')
            if before >= instant:
                continue
        days[day] = dict(coletado_em=snapshot['coletado_em'], redes=clean)
    return [days[day] for day in sorted(days)]


def build(source, history=None):
    privacy(source)
    datetime.fromisoformat(source['coletado_em'])
    games = []
    published = [g for g in source['jogos'] if g['publicado'] is True]
    if len({g['nome'] for g in source['jogos']}) != len(source['jogos']):
        raise ValueError('Jogo duplicado')
    for game in published:
        value = counter(game['downloads'])
        if value is not None and observed(game):
            games.append(dict(nome=game['nome'], downloads=value))
    pieces = {p['id']: p for p in source['pecas']}
    if len(pieces) != len(source['pecas']):
        raise ValueError('Peça duplicada')
    latest = {}
    for post in source['posts']:
        value = counter(post['views'])
        if post['rede'] not in NETWORKS or not post.get('id') or post.get('peca') not in pieces:
            raise ValueError('Publicação sem rede, ID ou peça válida')
        if value is None or not observed(post):
            continue
        key = (post['rede'], post['id'])
        previous = latest.get(key)
        if previous and previous['peca'] != post['peca']:
            raise ValueError('Mesmo post associado a duas peças')
        if previous and previous['coletado_em'] == post['coletado_em'] and counter(previous['views']) != value:
            raise ValueError('Contadores conflitantes na mesma coleta')
        if not previous or datetime.fromisoformat(post['coletado_em']) > datetime.fromisoformat(previous['coletado_em']):
            latest[key] = post
    combined = {p['peca'] for p in latest.values() if p['rede'] == 'Meta (IG+FB)'}
    if any(p['peca'] in combined and p['rede'] in {'Instagram', 'Facebook'} for p in latest.values()):
        raise ValueError('Meta combinado sobrepõe contador individual da mesma peça')
    totals = {}
    for post in latest.values():
        totals[post['peca']] = totals.get(post['peca'], 0) + counter(post['views'])
    posts = [dict(id=key, titulo=pieces[key]['titulo'], jogo=pieces[key]['jogo'], views=value)
             for key, value in totals.items() if pieces[key].get('fonte')]
    total_views = sum(counter(p['views']) for p in latest.values()) if latest else None
    networks = []
    for network in NETWORKS:
        values = [counter(p['views']) for p in latest.values() if p['rede'] == network]
        views = sum(values) if values else None
        networks.append(dict(rede=network, views=views, posts=len(values),
                             percentual=round(100 * views / total_views, 2) if values and total_views else (0.0 if values else None),
                             media=round(views / len(values), 2) if values else None))
    snapshots = daily_history(history or [], dict(coletado_em=source['coletado_em'], redes=networks))
    return dict(schema=3, coletado_em=source['coletado_em'],
                downloads_totais=sum(g['downloads'] for g in games) if published and len(games) == len(published) else None,
                visualizacoes_totais=total_views,
                jogos=sorted(games, key=lambda g: (-g['downloads'], g['nome']))[:10],
                posts=sorted(posts, key=lambda p: (-p['views'], p['id']))[:10],
                redes=networks, historico_redes=snapshots)


def write_json(target, data):
    pending = target.with_suffix('.tmp')
    pending.write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False)+'\n', encoding='utf-8')
    pending.replace(target)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fonte', type=Path, default=ROOT/'fontes/observacoes.json')
    parser.add_argument('--historico', type=Path, default=ROOT/'fontes/historico-redes.json')
    parser.add_argument('--unity-privado', type=Path, help='Retrato Unity interno fora do repositório; publica somente faixas')
    args = parser.parse_args()
    history = json.loads(args.historico.read_text(encoding='utf-8')) if args.historico.exists() else dict(schema=1, coletas=[])
    if history['schema'] != 1:
        raise ValueError('Schema de histórico desconhecido')
    args_source = json.loads(args.fonte.read_text(encoding='utf-8'))
    data = build(args_source, history['coletas'])
    from unity_ads import public_report, validate_public
    unity_path = ROOT/'fontes/unity-publico.json'
    if args.unity_privado:
        private_path = args.unity_privado.resolve()
        if ROOT.parent in private_path.parents or 'numeros-4577cd' in private_path.parts:
            raise ValueError('Retrato financeiro interno deve ficar fora do repositório')
        raw = json.loads(private_path.read_text(encoding='utf-8'))
        data['unity_ads'] = public_report(raw, [g['nome'] for g in args_source['jogos'] if g['publicado'] is True])
    else:
        data['unity_ads'] = validate_public(json.loads(unity_path.read_text(encoding='utf-8'))) if unity_path.exists() else None
    organic_path = ROOT/'fontes/organico-pos-campanha.json'
    data['organico_pos_campanha'] = None
    if organic_path.exists():
        from organico import report as organic_report
        data['organico_pos_campanha'] = organic_report(json.loads(organic_path.read_text(encoding='utf-8')))
    retention_path = ROOT/'fontes/retencao-receita.json'
    data['retencao_receita'] = None
    if retention_path.exists():
        from retencao import report as retention_report
        data['retencao_receita'] = retention_report(json.loads(retention_path.read_text(encoding='utf-8')),
                                                   [g['nome'] for g in args_source['jogos'] if g['publicado'] is True])
    privacy(data)
    write_json(args.historico, dict(schema=1, coletas=data['historico_redes']))
    if args.unity_privado:
        write_json(unity_path, data['unity_ads'])
    write_json(ROOT/'dados.json', data)
    print('dados.json: %d apps e %d peças no ranking' % (len(data['jogos']), len(data['posts'])))


if __name__ == '__main__':
    main()
