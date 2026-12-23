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

test('retention keeps missing rates ND and displays metric dates, preliminary state and coverage', async () => {
  const data = sample();
  data.retencao_receita = {coletado_em: '2026-12-22T09:00:00-03:00', fonte: 'Play', nota: 'D2 não substitui D1.', jogos: [
    {jogo: 'Exemplo', d1_percentual: null, d7: {valor: 0, data: '2026-12-18', provisorio: true},
     d30_percentual: null, dau: {valor: 6, data: '2026-12-19', provisorio: true},
     desinstalacoes: {eventos_observados: null, dias_com_linha: 0, dias_janela: 34}, receita_por_jogador: null},
  ]};
  const p = await page(data);
  assert.deepEqual(p.text('retencao-jogos'), [['Exemplo', 'ND', '0,00% · 18/12/2026 · preliminar', 'ND', '6 · 19/12/2026 · preliminar', 'ND (0/34)', 'ND']]);
  assert.match(p.get('retencao-nota').textContent, /D2 não substitui D1/);
});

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

test('Unity renders game and format totals with financial ranges, unknown and not applicable', async () => {
  const data = sample();
  data.unity_ads = {
    schema: 1, coletado_em: '2026-12-03', atualizado_em: '2026-12-03T23:00:00Z', receita_metodo: 'estimada_ecpm_arredondado',
    cambio: { usd_brl: 5.6065, data: '2026-12-03', fonte: 'BCB PTAX venda' },
    periodos: ['dia', 'acumulado'].map(tipo => ({ tipo, inicio: tipo === 'dia' ? '2026-12-03' : '2026-11-20', fim: '2026-12-03', fuso: 'UTC', parcial: true,
      linhas: [
        { jogo: 'Todos os jogos', formato: 'total', pedidos: 48, impressoes: 19, videos_completos: null, receita_usd_faixa: { minimo: 0, maximo: 1 }, receita_brl_faixa: { minimo: 0, maximo: 5.61 }, ecpm_usd_faixa: { minimo: 0, maximo: 1 } },
        { jogo: 'Junta Noel', formato: 'rewarded', pedidos: null, impressoes: 3, videos_completos: null, receita_usd_faixa: null, receita_brl_faixa: null, ecpm_usd_faixa: null },
        { jogo: 'Junta Noel', formato: 'banner', pedidos: null, impressoes: 3, videos_completos: 'na', receita_usd_faixa: null, receita_brl_faixa: null, ecpm_usd_faixa: null },
      ],
    })),
  };
  const p = await page(data);
  const rows = p.text('unity-dia').map(row => row.map(value => value.replace(/\s/g, ' ')));
  assert.deepEqual(rows[0], ['Todos os jogos · Total', '48', '19', '—', '< US$ 1,00', '< R$ 5,61', '< US$ 1,00']);
  assert.deepEqual(rows[1], ['Junta Noel · Rewarded', '—', '3', '—', '—', '—', '—']);
  assert.deepEqual(rows[2], ['Junta Noel · Banner', '—', '3', 'N/A', '—', '—', '—']);
  assert.match(p.get('unity-dia-titulo').textContent, /03\/12\/2026.*UTC.*parcial/);
  assert.match(p.get('unity-acumulado-titulo').textContent, /20\/11\/2026.*03\/12\/2026/);
  assert.match(p.get('unity-receita-nota').textContent, /eCPMs arredondados/);
  assert.match(p.get('unity-cambio').textContent, /5,6065/);
});

test('absent Unity collection does not appear as zero revenue or erase network tables', async () => {
  const p = await page(sample());
  assert.equal(p.get('unity-dados').hidden, true);
  assert.match(p.get('unity-coleta').textContent, /pendente/);
  assert.equal(p.get('redes').children.length, 5);
});

 test('organic pending line preserves ND, period coverage and other totals', async () => {
 const data=sample();const metric={media:null,dias_observados:0,dias_janela:16};
 const period={organico:metric,novos_total:metric,ativos_dau:metric,instalacoes_retidas:metric};
 data.organico_pos_campanha={jogos:[{jogo:'Encaixa!',tendencia:'aguardando dados comparáveis',variacao_percentual:null,periodos:{antes:period,durante:period,pos:period}}],dias:[{jogo:'Encaixa!',data:'2026-12-16',busca:null,explorar:0,pagas_diretas:null,nao_atribuido:null,novos_total:null,ativos_dau:null,instalacoes_retidas:null}],nota:'Atraso de 1–2 dias.',escopo:'Mesmo escopo.'};
 const p=await page(data);assert.match(p.get('organico-resumo').textContent,/aguardando dados/);
 assert.equal(p.text('organico-dias')[0][1],'ND');assert.equal(p.text('organico-dias')[0][2],'0');
 assert.equal(p.text('organico-medias')[0][1],'ND (0/16)');assert.equal(p.get('downloads').textContent,'101');
 });

test('a published game without Play data shows the known partial total, not a dash', async () => {
  const data = sample();
  data.downloads_totais = null;
  data.jogos = [{ nome: 'A', downloads: 1010 }, { nome: 'B', downloads: 437 }];
  const p = await page(data);
  assert.equal(p.get('downloads').textContent, '1.447+');
  assert.match(p.get('downloads-nota').textContent, /Parcial/);
});
