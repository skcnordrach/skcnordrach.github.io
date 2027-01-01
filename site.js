// Menü am Handy, Filter auf der Spieleseite und Seitenwechsel in der Vorschau.
(function () {
  // Nur in der Vorschau werden Seiten ohne Neuladen gewechselt. Die echte Seite nutzt normale Links.
  var VORSCHAU = document.documentElement.hasAttribute('data-vorschau');
  var SEITEN = ['index', 'aktuelles', 'spiele', 'mannschaften', 'training', 'kontakt', 'impressum', 'datenschutz'];
  function zu() {
    document.body.classList.remove('offen');
    var k = document.querySelector('.menue'); if (k) k.setAttribute('aria-expanded', 'false');
  }
  function filter(m) {
    document.querySelectorAll('.filter button').forEach(function (b) { b.setAttribute('aria-pressed', String(b.dataset.f === String(m))); });
    document.querySelectorAll('[data-m]').forEach(function (el) { el.hidden = m !== 0 && el.dataset.m !== String(m); });
    document.querySelectorAll('.monat').forEach(function (mo) { mo.hidden = !mo.querySelector('.zeile:not([hidden])'); });
    var t = document.querySelector('.tabellen'); if (t) t.classList.toggle('eine', m !== 0);
    var leer = document.querySelector('#naechste .leer');
    if (leer) leer.hidden = !!document.querySelector('#naechste .zeile:not([hidden])');
    kuerze();
  }
  // Lange Listen zeigen zuerst nur drei Einträge, ein Knopf klappt alle auf. Ohne JavaScript steht alles da.
  function kuerze() {
    document.querySelectorAll('.kurz').forEach(function (s) {
      var z = s.querySelectorAll('.zeile:not([hidden])'), alle = s.classList.contains('alle'), k = s.querySelector('.mehrkn');
      s.querySelectorAll('.zeile').forEach(function (el) { el.classList.remove('spaet'); });
      z.forEach(function (el, i) { if (i >= 3) el.classList.add('spaet'); });
      s.querySelectorAll('.monat').forEach(function (mo) { mo.hidden = !mo.querySelector(alle ? '.zeile:not([hidden])' : '.zeile:not([hidden]):not(.spaet)'); });
      if (k) { k.hidden = z.length <= 3; k.textContent = alle ? 'Weniger zeigen' : 'Alle ' + z.length + ' ' + k.dataset.wort + ' zeigen'; k.setAttribute('aria-expanded', String(alle)); }
    });
  }
  function anker(a) {
    kuerze();
    if (!a) { window.scrollTo(0, 0); return; }
    var m = /^m([123])$/.exec(a);
    if (m && document.querySelector('.filter')) { filter(Number(m[1])); window.scrollTo(0, 0); return; }
    var el = document.getElementById(a);
    if (el) el.scrollIntoView(); else window.scrollTo(0, 0);
  }
  // Seitenwechsel ohne Neuladen. Scheitert das Nachladen, öffnet der Browser die Seite ganz normal.
  function lade(seite, a, merken) {
    return fetch(seite + '.html').then(function (r) { if (!r.ok) throw 0; return r.text(); }).then(function (t) {
      var d = new DOMParser().parseFromString(t, 'text/html');
      document.title = d.title;
      document.body.className = d.body.className;
      document.body.innerHTML = d.body.innerHTML;
      if (merken) { try { history.replaceState(null, '', '#' + seite); } catch (e) { location.hash = seite; } }
      anker(a);
    });
  }
  document.addEventListener('click', function (e) {
    var k = e.target.closest('.menue');
    if (k) { var auf = document.body.classList.toggle('offen'); k.setAttribute('aria-expanded', String(auf)); return; }
    var mk = e.target.closest('.mehrkn');
    if (mk) { var ab = mk.closest('.kurz'); ab.classList.toggle('alle'); kuerze(); if (!ab.classList.contains('alle')) ab.scrollIntoView(); return; }
    var f = e.target.closest('.filter button');
    if (f) { filter(Number(f.dataset.f)); return; }
    var l = e.target.closest('a[href]');
    if (!l || l.target === '_blank' || e.metaKey || e.ctrlKey) return;
    var h = l.getAttribute('href'), m = /^([a-z]+)\.html(?:#(.+))?$/.exec(h);
    if (h.charAt(0) === '#') { e.preventDefault(); anker(h.slice(1)); var z = document.getElementById(h.slice(1)); if (z) { z.tabIndex = -1; z.focus({ preventScroll: true }); } return; }
    if (!VORSCHAU || !m || SEITEN.indexOf(m[1]) < 0) return;
    e.preventDefault(); zu();
    lade(m[1], m[2], true).catch(function () { location.href = h; });
  });
  // Kontaktformular: schickt die Nachricht an die Vereins-App. Klappt das nicht, bleibt die E-Mail-Adresse daneben.
  document.addEventListener('submit', function (e) {
    var f = e.target.closest('#kontaktform'); if (!f) return;
    e.preventDefault();
    var m = document.getElementById('k-meldung'), k = f.querySelector('button[type=submit]');
    function sag(t) { m.textContent = t; m.hidden = false; }
    var d = { name: f.name.value.trim(), email: f.email.value.trim(), nachricht: f.nachricht.value.trim(), web: f.web.value };
    if (d.name.length < 2) { sag('Bitte gib deinen Namen an.'); f.name.focus(); return; }
    if (!/^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$/.test(d.email)) { sag('Die E-Mail-Adresse stimmt nicht.'); f.email.focus(); return; }
    if (d.nachricht.length < 10) { sag('Bitte schreib ein paar Worte mehr.'); f.nachricht.focus(); return; }
    m.hidden = true; k.disabled = true;
    fetch(f.dataset.app).then(function (r) { return r.text(); }).then(function (c) {
      var u = /SUPABASE_URL = '(https:\/\/[a-z0-9]+\.supabase\.co)'/.exec(c), s = /SUPABASE_ANON_KEY = '([\w.-]+)'/.exec(c);
      if (!u || !s) throw new Error('');
      return fetch(u[1] + '/rest/v1/rpc/kontakt_senden', { method: 'POST',
        headers: { 'Content-Type': 'application/json', apikey: s[1], Authorization: 'Bearer ' + s[1] }, body: JSON.stringify(d) }); })
      .then(function (r) { return r.ok ? null : r.json().then(function (x) { throw new Error(r.status === 400 && x && x.message ? x.message : ''); }, function () { throw new Error(''); }); })
      .then(function () { f.reset(); f.hidden = true; var ok = document.getElementById('kontaktdanke'); ok.hidden = false; ok.focus(); })
      .catch(function (x) { k.disabled = false; sag(x && x.message && !/fetch|network|load/i.test(x.message) ? x.message : 'Das Senden hat gerade nicht geklappt. Bitte versuch es noch einmal oder schreib uns eine E-Mail.'); });
  });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') zu(); });
  function start() {
    kuerze();
    var h = location.hash.slice(1), hier = (document.body.className.match(/s-([a-z]+)/) || [])[1];
    if (VORSCHAU && SEITEN.indexOf(h) >= 0 && h !== hier) lade(h, null, false).catch(function () {});
    else anker(h && SEITEN.indexOf(h) < 0 ? h : null);
  }
  window.addEventListener('hashchange', function () {
    var h = location.hash.slice(1), hier = (document.body.className.match(/s-([a-z]+)/) || [])[1];
    if (VORSCHAU && SEITEN.indexOf(h) >= 0 && h !== hier) lade(h, null, false).catch(function () {});
  });
  start();
})();
