#!/usr/bin/env python3
"""Liga o botão da App Store nas páginas do site.

Quando um jogo sair na App Store, troque o False dele por True e rode:
    python3 tool/app_store.py
Atualiza a home (botões, selo e dados estruturados), /jogar e /en/jogar.
Com --check não grava nada e falha se alguma página estiver desatualizada.
"""
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
LOJA = 'https://apps.apple.com/br/app/'

# pacote na Play: (nome, caminho na App Store, já publicado?)
JOGOS = {
    'com.fabricadepassatempos.quebrablocos': ('Astrofauna: Quebra Blocos', 'astrofauna-quebra-blocos/id6851802277', True),
    'com.fabricadepassatempos.mardeargolas': ('Mar de Argolas', 'mar-de-argolas/id6851382032', True),
    'com.alissonmelo.namesmapilha': ('Na Mesma Pilha', 'na-mesma-pilha/id6851786931', True),
    'com.fabricadepassatempos.atlasdotempo': ('Atlas do Tempo', 'atlas-do-tempo/id6851787311', True),
    'com.fabricadepassatempos.encaixa': ('Encaixa!', 'id6851341341', False),
    'com.fabricadepassatempos.pulapulso': ('Pula-Pulso', 'id6851787030', False),
    'com.fabricadepassatempos.navinha': ('Caçada Estelar', 'id6851802423', False),
    'com.fabricadepassatempos.explodenatal': ('Explode Natal', 'id6851877754', False),
    'com.fabricadepassatempos.juntanoel': ('Junta Noel', 'id6851877542', False),
}

# página: rótulos acessíveis de cada loja
# ponytail: o texto "Android games" de /en/jogar tem teste próprio; ajustar à mão quando o Encaixa! sair
# (e conferir se a loja dos EUA tem o jogo: o link aqui é o da loja brasileira).
PAGINAS = {
    'index.html': ('Baixar {} no Google Play', 'Baixar {} na App Store'),
    'jogar/index.html': ('Baixar {} no Google Play', 'Baixar {} na App Store'),
    'en/jogar/index.html': ('View on Google Play', 'View on the App Store'),
}


def aplicar(html, rotulos):
    def card(m):
        art = m[0]
        pacote = re.search(r'details\?id=([\w.]+)', art)
        if not pacote or 'apps.apple.com' in art:
            return art
        nome, caminho, publicado = JOGOS[pacote[1]]
        if not publicado:
            return art

        def par(b):
            recuo, attrs, icone = b[1], b[2], b[3] or ''
            classe = re.search(r'class="[^"]+"', attrs)[0]
            icone_ios = icone.replace('googleplay.svg', 'appstore.svg')
            return (f'{recuo}<div class="lojas">\n'
                    f'{recuo}  <a {attrs} aria-label="{rotulos[0].format(nome)}">{icone}Google Play</a>\n'
                    f'{recuo}  <a {classe} href="{LOJA}{caminho}" aria-label="{rotulos[1].format(nome)}">{icone_ios}App Store</a>\n'
                    f'{recuo}</div>')
        art, n = re.subn(r'(?m)^([ ]*)<a (class="btn[^>]*)>(<img [^>]*>)?[^<]*</a>', par, art)
        assert n == 1, f'{nome}: esperava 1 botão da Play, achei {n}'
        art = re.sub(r'\n *<p class="ios">[^<]*</p>', '', art)
        return re.sub(r'(<span class="tag on">)[^<]*', r'\1Google Play e App Store', art)

    html = re.sub(r'<article .*?</article>', card, html, flags=re.S)
    for pacote, (_, caminho, publicado) in JOGOS.items():
        if publicado and f'"sameAs": "{LOJA}{caminho}"' not in html:
            html = re.sub(
                r'"operatingSystem": "ANDROID",((?:(?!operatingSystem).)*?)("url": "[^"]*id=' + re.escape(pacote) + '",)',
                rf'"operatingSystem": "ANDROID, IOS",\1\2\n      "sameAs": "{LOJA}{caminho}",', html, flags=re.S)
    return html


if __name__ == '__main__':
    desatualizadas = []
    for pagina, rotulos in PAGINAS.items():
        arq = RAIZ / pagina
        antes = arq.read_text(encoding='utf-8')
        depois = aplicar(antes, rotulos)
        assert aplicar(depois, rotulos) == depois, f'{pagina}: não é idempotente'
        if depois != antes:
            desatualizadas.append(pagina)
            if '--check' not in sys.argv:
                arq.write_text(depois, encoding='utf-8')
    print('Desatualizadas:' if '--check' in sys.argv else 'Atualizadas:', ', '.join(desatualizadas) or 'nenhuma')
    sys.exit(bool(desatualizadas) and '--check' in sys.argv)
