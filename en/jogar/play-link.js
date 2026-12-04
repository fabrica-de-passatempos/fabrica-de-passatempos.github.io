// One fixed destination; accept only the campaign values approved for this pilot.
(() => {
  const query = new URLSearchParams(location.search);
  const allowed = {
    utm_source: ['instagram', 'facebook', 'youtube'],
    utm_medium: ['organic_social'],
    utm_campaign: ['piloto_en_6s'],
    utm_content: ['enw1-v01', 'enw1-v02', 'enw1-c01', 'enw1-v03', 'enw1-v04', 'bio'],
  };
  const valid = Object.entries(allowed).every(([key, values]) =>
    query.getAll(key).length === 1 && values.includes(query.get(key)));
  const campaign = valid
    ? Object.fromEntries(Object.keys(allowed).map(key => [key, query.get(key)]))
    : {utm_source: 'site', utm_medium: 'web', utm_campaign: 'jogar_en', utm_content: 'encaixa'};
  const url = new URL('https://play.google.com/store/apps/details');
  url.searchParams.set('id', 'com.fabricadepassatempos.encaixa');
  url.searchParams.set('hl', 'en_US');
  // Identical top-level UTMs aid compatibility; observed Console attribution is still unverified.
  for (const [key, value] of Object.entries(campaign)) url.searchParams.set(key, value);
  url.searchParams.set('referrer', new URLSearchParams(campaign).toString());
  for (const link of document.querySelectorAll('[data-encaixa-play]')) link.href = url.href;
})();
