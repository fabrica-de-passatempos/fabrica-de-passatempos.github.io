const { test } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const code = fs.readFileSync(path.join(__dirname, 'painel.js'), 'utf8');

async function page(data, ok = true) {
  class Element {
    constructor(tag = 'div') { this.tagName = tag; this.children = []; this.textContent = ''; this.style = {}; this.hidden = true; this.attributes = {}; }
    append(...children) { this.children.push(...children); }
    replaceChildren() { this.children = []; }
    setAttribute(key, value) { this.attributes[key] = value; }
  }
  const elements = new Map();
  const document = {
    createElement: tag => new Element(tag),
    getElementById(id) { if (!elements.has(id)) elements.set(id, new Element()); return elements.get(id); },
  };
  const context = { document, Intl, Date, fetch: async () => ({ ok, json: async () => data }) };
  vm.runInNewContext(code, context);
  await new Promise(resolve => setImmediate(resolve));
  return { get: id => document.getElementById(id), text: id => document.getElementById(id).children.map(row => row.children.map(c => c.textContent)) };
}

const networks = [
  { rede: 'YouTube', views: 100, percentual: 80, posts: 2, media: 50 },
  { rede: 'Instagram', views: 25, percentual: 20, posts: 1, media: 25 },
  { rede: 'Facebook', views: 0, percentual: 0, posts: 1, media: 0 },
  { rede: 'TikTok', views: null, percentual: null, posts: 0, media: null },
  { rede: 'Meta (IG+FB)', views: null, percentual: null, posts: 0, media: null },
];
function sample() {
  return { coletado_em: '2026-12-03T10:00:00-03:00', downloads_totais: 101, visualizacoes_totais: 125, jogos: [], posts: [], redes: networks,
    historico_redes: [{ coletado_em: '2026-12-01T08:00:00-03:00', redes: networks }, { coletado_em: '2026-12-03T10:00:00-03:00', redes: networks }] };
}

test('network table renders known zero, unknown, unique post count and decimal metrics', async () => {
  const p = await page(sample());
  assert.equal(p.get('downloads').textContent, '101');
  assert.equal(p.get('views').textContent, '125');
  assert.deepEqual(p.text('redes'), [
    ['YouTube', '100', '80,00%', '2', '50,00'],
    ['Instagram', '25', '20,00%', '1', '25,00'],
    ['Facebook', '0', '0,00%', '1', '0,00'],
    ['TikTok', '—', '—', '0', '—'],
    ['Meta (IG+FB)', '—', '—', '0', '—'],
  ]);
});

test('daily history shows available accumulated collections without filling missing dates', async () => {
  const p = await page(sample());
  assert.deepEqual(p.text('historico'), [
    ['03/12/2026', '100', '25', '0', '—', '—'],
    ['01/12/2026', '100', '25', '0', '—', '—'],
  ]);
  assert.match(p.get('historico-nota').textContent, /01\/12\/2026/);
  assert.match(p.get('historico-nota').textContent, /03\/12\/2026/);
});

test('failed data load shows an error instead of successful table totals', async () => {
  const p = await page(null, false);
  assert.equal(p.get('erro').hidden, false);
  assert.equal(p.get('coleta').textContent, 'Coleta indisponível');
  assert.equal(p.get('redes').children.length, 0);
});
