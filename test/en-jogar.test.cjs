const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const root = path.join(__dirname, '..');
const html = fs.readFileSync(path.join(root, 'en/jogar/index.html'), 'utf8');
const script = path.join(root, 'en/jogar/play-link.js');
const fallback = html.match(/data-encaixa-play[^>]*href="([^"]+)"/)[1].replaceAll('&amp;', '&');
const defaults = {utm_source:'site', utm_medium:'web', utm_campaign:'jogar_en', utm_content:'encaixa'};
function run(search, js = true) {
  const anchor = {href:fallback};
  const sandbox = {URL, URLSearchParams, location:{search}, document:{querySelectorAll(selector) {
    assert.equal(selector, '[data-encaixa-play]'); return [anchor];
  }}};
  // Before the helper exists, the real HTML fallback remains unchanged.
  if (js && fs.existsSync(script)) vm.runInNewContext(fs.readFileSync(script,'utf8'), sandbox);
  return new URL(anchor.href);
}
function check(url, expected) {
  assert.equal(url.origin + url.pathname, 'https://play.google.com/store/apps/details');
  assert.equal(url.searchParams.get('id'), 'com.fabricadepassatempos.encaixa');
  assert.equal(url.searchParams.get('hl'), 'en_US');
  assert.equal(url.searchParams.has('gl'), false);
  assert.equal(url.searchParams.getAll('referrer').length, 1);
  const ref = new URLSearchParams(url.searchParams.get('referrer'));
  assert.deepEqual(Object.fromEntries(ref), expected);
  assert.equal(ref.has('referrer'), false);
  assert.equal(ref.has('hl'), false);
  assert.deepEqual([...url.searchParams.keys()].sort(), ['id','hl','referrer',...Object.keys(expected)].sort());
  for (const [key,value] of Object.entries(expected)) {
    assert.equal(url.searchParams.getAll(key).length,1);
    assert.equal(url.searchParams.get(key),value);
  }
}
const journeys = [
  ['Instagram bio','instagram','bio'],
  ['Facebook piece','facebook','enw1-v02'],
  ['YouTube profile','youtube','bio'],
];
for (const [label,source,content] of journeys) test(label+' keeps the allowed UTMs in one referrer', () => {
  const utm = {utm_source:source,utm_medium:'organic_social',utm_campaign:'piloto_en_6s',utm_content:content};
  check(run('?'+new URLSearchParams(utm)),utm);
});
test('default and no-JS destinations work without inventing a campaign visit',()=>{
  check(run(''),defaults); check(run('?utm_source=facebook',false),defaults);
});
test('all approved content IDs work; unknown params never enter the Play link',()=>{
  for (const content of ['enw1-v01','enw1-v02','enw1-c01','enw1-v03','enw1-v04','bio']) {
    const utm={utm_source:'facebook',utm_medium:'organic_social',utm_campaign:'piloto_en_6s',utm_content:content};
    check(run('?'+new URLSearchParams({...utm,email:'person@example.com',id:'evil',hl:'pt_BR',gl:'US',referrer:'referrer=evil',gclid:'untrusted'})),utm);
  }
});
test('duplicates, incomplete and invalid values fall back together, without partial attribution',()=>{
  const valid='utm_source=instagram&utm_medium=organic_social&utm_campaign=piloto_en_6s&utm_content=bio';
  for (const query of [valid+'&utm_source=facebook',valid.replace('bio','person%40example.com'),valid.replace('instagram','other'),valid.replace('organic_social','paid'),valid.replace('piloto_en_6s','other'),valid.replace('bio','%3Cscript%3E'),'utm_source=instagram','referrer='+encodeURIComponent(valid)]) check(run('?'+query),defaults);
});
test('one English card, approved copy, privacy and accessible no-motion fallback',()=>{
  assert.match(html,/<html lang="en">/); assert.match(html,/<title>Find your next game \| Fábrica de Passatempos<\/title>/);
  assert.equal((html.match(/<article /g)||[]).length,1); assert.equal((html.match(/<h1>/g)||[]).length,1);
  assert.match(html,/<h1>Find your next game<\/h1>/); assert.match(html,/Encaixa! Block Puzzle/);
  assert.match(html,/Place blocks, clear rows and columns, and make room for your next move\./);
  assert.match(html,/View on Google Play/);assert.match(html,/Contains ads\./);
  assert.match(html,/href="\/en\/encaixa\/privacy\/"/); assert.match(html,/href="#games"/); assert.match(html,/<main[^>]*id="games"/);
  assert.match(html,/prefers-reduced-motion:reduce/); assert.match(html,/object-fit:contain/); assert.match(html,/min-height:56px/);
  assert.doesNotMatch(html,/consentimento\.js|googletagmanager|gtag\(|localStorage|<video|autoplay/);
  assert.equal((html.match(/<script /g)||[]).length,1);
});

test('review copy has no extra period and English footer labels target Portuguese', () => {
  assert.doesNotMatch(html, /Start with Encaixa!\./);
  assert.match(html, /content="Android games made in Brazil\. Start with Encaixa!"/);
  assert.match(html, /<p>Android games made in Brazil\. Start with Encaixa!<\/p>/);
  const footer = html.match(/<footer>([\s\S]*?)<\/footer>/)[1];
  assert.doesNotMatch(footer, /\slang="pt-BR"/);
  assert.match(footer, /hreflang="pt-BR">Fábrica de Passatempos · About the studio \(Portuguese\)<\/a>/);
  assert.match(footer, /hreflang="pt-BR">Website privacy policy \(Portuguese\)<\/a>/);
  assert.match(html, /Skip to game details/);
  assert.match(html, /property="og:image" content="https:\/\/fabricadepassatempos\.com\.br\/fabrica-logo\.png"/);
  assert.match(html, /alt="Encaixa! game board with a score of 26 and a purple L-shaped piece in the tray\."/);
});
