'use strict';
const format = new Intl.NumberFormat('pt-BR');
const decimal = new Intl.NumberFormat('pt-BR', {minimumFractionDigits: 2, maximumFractionDigits: 2});
const number = value => value === null ? '—' : format.format(value);
const fixed = value => value === null ? '—' : decimal.format(value);
const collectionDate = value => new Date(value).toLocaleDateString('pt-BR', {timeZone: 'America/Sao_Paulo'});

function tableRows(id, rows) {
  const body = document.getElementById(id);
  body.replaceChildren();
  rows.forEach(values => {
    const row = document.createElement('tr');
    values.forEach((value, index) => {
      const cell = document.createElement(index === 0 ? 'th' : 'td');
      if (index === 0) cell.setAttribute('scope', 'row');
      cell.textContent = value;
      row.append(cell);
    });
    body.append(row);
  });
}

function networkTables(data) {
  tableRows('redes', data.redes.map(row => [row.rede, number(row.views),
    row.percentual === null ? '—' : fixed(row.percentual) + '%', number(row.posts), fixed(row.media)]));
  const history = data.historico_redes;
  tableRows('historico', [...history].reverse().map(snapshot => {
    const byNetwork = new Map(snapshot.redes.map(row => [row.rede, row.views]));
    return [collectionDate(snapshot.coletado_em), ...data.redes.map(row => number(byNetwork.get(row.rede)))];
  }));
  document.getElementById('historico-nota').textContent = history.length
    ? `Coletas disponíveis de ${collectionDate(history[0].coletado_em)} a ${collectionDate(history.at(-1).coletado_em)}. Contadores acumulados; dias sem nova coleta não são preenchidos.`
    : 'Histórico por rede ainda sem coleta disponível.';
}

function moneyBand(value, currency) {
  if (value === null) return '—';
  const money = new Intl.NumberFormat('pt-BR', {style: 'currency', currency});
  return value.minimo === 0 ? '< ' + money.format(value.maximo)
    : money.format(value.minimo) + ' a < ' + money.format(value.maximo);
}

function unityTables(data) {
  const content = document.getElementById('unity-dados');
  content.hidden = !data;
  if (!data) {
    document.getElementById('unity-coleta').textContent = 'Coleta Unity pendente; ausência de dados não significa zero.';
    return;
  }
  const day = value => value.split('-').reverse().join('/');
  const updated = new Date(data.atualizado_em).toLocaleString('pt-BR', {timeZone: 'UTC'});
  document.getElementById('unity-coleta').textContent = `Retrato de ${day(data.coletado_em)}. Painel atualizado em ${updated} UTC.`;
  document.getElementById('unity-receita-nota').textContent = data.receita_metodo === 'estimada_ecpm_arredondado'
    ? 'Receitas em faixas estimadas a partir dos eCPMs arredondados e impressões. Não são valores exatos nem pagamentos recebidos.'
    : 'Receitas e eCPMs em faixas para preservar os valores financeiros internos. Receita estimada não equivale a pagamento recebido.';
  document.getElementById('unity-cambio').textContent = data.cambio
    ? `${data.cambio.fonte} de ${day(data.cambio.data)}: US$ 1 = R$ ${new Intl.NumberFormat('pt-BR', {minimumFractionDigits: 4, maximumFractionDigits: 4}).format(data.cambio.usd_brl)}. Conversão referencial das faixas, não câmbio de recebimento.`
    : 'Cotação não informada: conversão em BRL indisponível.';
  const formats = {total: 'Total', rewarded: 'Rewarded', banner: 'Banner'};
  data.periodos.forEach(period => {
    const id = 'unity-' + period.tipo;
    document.getElementById(id + '-titulo').textContent = (period.tipo === 'dia'
      ? 'Dia ' + day(period.fim)
      : `Acumulado de ${day(period.inicio)} a ${day(period.fim)}`) + ` · ${period.fuso}${period.parcial ? ' · parcial' : ''}`;
    tableRows(id, period.linhas.map(row => [`${row.jogo} · ${formats[row.formato]}`,
      number(row.pedidos), number(row.impressoes), row.videos_completos === 'na' ? 'N/A' : number(row.videos_completos),
      moneyBand(row.receita_usd_faixa, 'USD'), moneyBand(row.receita_brl_faixa, 'BRL'), moneyBand(row.ecpm_usd_faixa, 'USD')]));
  });
}
function ranking(id, rows, field, empty) {
  const list = document.getElementById(id);
  list.replaceChildren();
  if (!rows.length) {
    const item = document.createElement('li');
    item.className = 'empty';
    item.textContent = empty;
    list.append(item);
    return;
  }
  const max = Math.max(1, ...rows.map(row => row[field]));
  rows.forEach((row, index) => {
    const item = document.createElement('li');
    const heading = document.createElement('div');
    heading.className = 'row';
    const label = document.createElement('div');
    const title = document.createElement('strong');
    title.textContent = `${index + 1}. ${row.titulo || row.nome}`;
    label.append(title);
    if (row.jogo) {
      const game = document.createElement('small');
      game.textContent = row.jogo;
      label.append(game);
    }
    const value = document.createElement('span');
    value.className = 'count';
    value.textContent = format.format(row[field]);
    heading.append(label, value);
    const track = document.createElement('div');
    track.className = 'track';
    track.setAttribute('aria-hidden', 'true');
    const bar = document.createElement('div');
    bar.style.width = `${100 * row[field] / max}%`;
    track.append(bar);
    item.append(heading, track);
    list.append(item);
  });
}
function organicTables(data) {
  if (!data) return;
  document.getElementById('organico-resumo').textContent = data.jogos.map(g => `${g.jogo}: ${g.tendencia}${g.variacao_percentual === null ? '' : ` (${g.variacao_percentual > 0 ? '+' : ''}${g.variacao_percentual}%)`}`).join(' · ');
  const avg = x => `${x.media === null ? 'ND' : x.media.toLocaleString('pt-BR', {maximumFractionDigits: 2})} (${x.dias_observados}/${x.dias_janela})`;
  tableRows('organico-medias', data.jogos.flatMap(g => ['antes', 'durante', 'pos'].map(p => [`${g.jogo} · ${p === 'pos' ? 'pós' : p}`, ...['organico','novos_total','ativos_dau','instalacoes_retidas'].map(f => avg(g.periodos[p][f]))])));
  tableRows('organico-dias', data.dias.map(r => [`${r.data.split('-').reverse().join('/')} · ${r.jogo}`, ...['busca','explorar','pagas_diretas','nao_atribuido','novos_total','ativos_dau','instalacoes_retidas'].map(f => r[f] === null ? 'ND' : format.format(r[f]))]));
  document.getElementById('organico-nota').textContent = data.escopo + ' ' + data.nota;
}
function retentionTables(data) {
  if (!data) return;
  const dated = (m, percent = false) => m.valor === null ? 'ND' :
    `${percent ? fixed(m.valor) + '%' : number(m.valor)} · ${m.data.split('-').reverse().join('/')}${m.provisorio ? ' · preliminar' : ''}`;
  tableRows('retencao-jogos', data.jogos.map(r => [r.jogo,
    r.d1_percentual === null ? 'ND' : fixed(r.d1_percentual) + '%', dated(r.d7, true),
    r.d30_percentual === null ? 'ND' : fixed(r.d30_percentual) + '%', dated(r.dau),
    `${r.desinstalacoes.eventos_observados === null ? 'ND' : number(r.desinstalacoes.eventos_observados)} (${r.desinstalacoes.dias_com_linha}/${r.desinstalacoes.dias_janela})`,
    'ND']));
  document.getElementById('retencao-nota').textContent = data.nota;
  document.getElementById('retencao-coleta').textContent = 'Leitura: ' + collectionDate(data.coletado_em) + ' · ' + data.fonte;
}
async function load() {
  try {
    const response = await fetch('dados.json', {cache: 'no-store'});
    if (!response.ok) throw new Error('Falha ao carregar dados');
    const data = await response.json();
    // Jogo publicado ainda sem dado no Play não esconde o que já é conhecido: mostra o parcial com "+".
    const conhecidos = data.jogos.reduce((soma, jogo) => soma + jogo.downloads, 0);
    const parcial = data.downloads_totais === null && conhecidos > 0;
    document.getElementById('downloads').textContent = parcial ? `${format.format(conhecidos)}+` : data.downloads_totais === null ? '—' : format.format(data.downloads_totais);
    const notaDownloads = document.getElementById('downloads-nota');
    if (notaDownloads) notaDownloads.textContent = parcial ? 'Parcial: o Google Play ainda não liberou os dados do jogo mais recente.' : '';
    document.getElementById('views').textContent = data.visualizacoes_totais === null ? '—' : format.format(data.visualizacoes_totais);
    ranking('apps', data.jogos, 'downloads', 'Coleta de downloads pendente.');
    ranking('posts', data.posts, 'views', 'Nenhum post com contagem confirmada.');
    networkTables(data);
    unityTables(data.unity_ads);
    organicTables(data.organico_pos_campanha);
    retentionTables(data.retencao_receita);
    const date = new Date(data.coletado_em);
    document.getElementById('coleta').textContent = 'Coleta: ' + date.toLocaleDateString('pt-BR', {timeZone: 'America/Sao_Paulo'});
  } catch (error) {
    const alert = document.getElementById('erro');
    alert.hidden = false;
    alert.textContent = 'Não foi possível carregar os números. Tente novamente mais tarde.';
    document.getElementById('coleta').textContent = 'Coleta indisponível';
  }
}
load();
