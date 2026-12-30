// Offline por padrão; com REDE=1 também confere cada link na App Store.
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { execFileSync } = require('node:child_process');
const root = path.join(__dirname, '..');
const ler = f => fs.readFileSync(path.join(root, f), 'utf8');
// A lista de jogos publicados é a de tool/app_store.py.
const noAr = JSON.parse(execFileSync('python3', ['-B', '-c',
  'import json,app_store as a; print(json.dumps({k: a.LOJA+c for k,(n,c,p) in a.JOGOS.items() if p}))'],
  { cwd: path.join(root, 'tool'), encoding: 'utf8' }));
const paginas = ['index.html', 'jogar/index.html', 'en/jogar/index.html'];
const extra = a => [...a.matchAll(/\s(rel|target)="[^"]*"/g)].map(m => m[0]).join('');

test('páginas em dia com tool/app_store.py', () => {
  execFileSync('python3', [path.join(root, 'tool/app_store.py'), '--check']);
});
for (const p of paginas) test(p + ': App Store certa em cada card, só nos jogos publicados', () => {
  for (const [card] of ler(p).matchAll(/<article .*?<\/article>/gs)) {
    const pacote = card.match(/details\?id=([\w.]+)/)?.[1];
    const apple = [...card.matchAll(/<a [^>]*href="(https:\/\/apps\.apple\.com[^"]*)"[^>]*>/g)];
    const esperado = noAr[pacote];
    assert.deepEqual(apple.map(m => m[1]), esperado ? [esperado] : [], pacote);
    if (!esperado) continue;
    const play = card.match(/<a [^>]*play\.google\.com[^>]*>/)[0];
    assert.equal(extra(apple[0][0]), extra(play));
    assert.equal(apple[0][0].match(/class="[^"]*"/)[0], play.match(/class="[^"]*"/)[0]);
    assert.match(apple[0][0], /aria-label="(Baixar .+ na|View on the) App Store"/);
    assert.match(play, /aria-label="(Baixar .+ no|View on) Google Play"/);
    assert.doesNotMatch(card, /Em breve no iPhone/);
  }
});
test('dados estruturados: iOS só nos publicados', () => {
  const ld = JSON.parse(ler('index.html').match(/ld\+json">(.*?)<\/script>/s)[1]);
  const apps = ld['@graph'].filter(x => x['@type'] === 'MobileApplication');
  assert.equal(apps.length, 9);
  for (const a of apps) {
    const loja = noAr[new URL(a.url).searchParams.get('id')];
    assert.equal(a.operatingSystem, loja ? 'ANDROID, IOS' : 'ANDROID', a.name);
    assert.equal(a.sameAs, loja, a.name);
  }
});
test('links respondem na App Store', { skip: !process.env.REDE }, async () => {
  for (const u of new Set(paginas.flatMap(p => ler(p).match(/https:\/\/apps\.apple\.com[^"]*/g) || []))) {
    const r = await fetch(u, { redirect: 'manual' });
    console.log(r.status, u);
    assert.ok([200, 301].includes(r.status), `${r.status} ${u}`);
  }
});
