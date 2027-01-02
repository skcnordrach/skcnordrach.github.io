// Menü am Handy, Filter auf der Spieleseite und Seitenwechsel in der Vorschau.
(function () {
  // Nur in der Vorschau werden Seiten ohne Neuladen gewechselt. Die echte Seite nutzt normale Links.
  var VORSCHAU = document.documentElement.hasAttribute('data-vorschau');
  var SEITEN = ['index', 'aktuelles', 'spiele', 'mannschaften', 'training', 'kegelstueble', 'kontakt', 'impressum', 'datenschutz'];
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
  // Formulare „Schreib uns“ und „Bahn mieten“: schicken die Angaben an die Vereins-App. Klappt das nicht, bleiben E-Mail und Telefon.
  function sende(f, rpc, d, meldung, danke, ersatz) {
    var k = f.querySelector('button[type=submit]'); meldung.hidden = true; k.disabled = true;
    fetch(f.dataset.app).then(function (r) { return r.text(); }).then(function (c) {
      var u = /SUPABASE_URL = '(https:\/\/[a-z0-9]+\.supabase\.co)'/.exec(c), s = /SUPABASE_ANON_KEY = '([\w.-]+)'/.exec(c);
      if (!u || !s) throw new Error('');
      return fetch(u[1] + '/rest/v1/rpc/' + rpc, { method: 'POST',
        headers: { 'Content-Type': 'application/json', apikey: s[1], Authorization: 'Bearer ' + s[1] }, body: JSON.stringify(d) }); })
      .then(function (r) { return r.ok ? null : r.json().then(function (x) { throw new Error(r.status === 400 && x && x.code === 'P0001' && x.message ? x.message : ''); }, function () { throw new Error(''); }); })
      .then(function () { f.reset(); f.hidden = true; danke.hidden = false; danke.focus(); danke.scrollIntoView({ block: 'center' }); })
      .catch(function (x) { k.disabled = false; meldung.textContent = x && x.message && !/fetch|network|load/i.test(x.message) ? x.message : 'Das Senden hat gerade nicht geklappt. Bitte versuch es noch einmal oder ' + ersatz; meldung.hidden = false; });
  }
  var MAIL = /^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$/;
  function el(id) { return document.getElementById(id); }
  document.addEventListener('submit', function (e) {
    var f = e.target.closest('#kontaktform, #bahnform'); if (!f) return;
    e.preventDefault();
    var bahn = f.id === 'bahnform', m = el(bahn ? 'b-meldung' : 'k-meldung'), w = function (n) { return f.elements[n].value.trim(); };
    function sag(t, n) { m.textContent = t; m.hidden = false; f.elements[n].focus(); }
    if (!bahn) {
      if (w('name').length < 2) return sag('Bitte gib deinen Namen an.', 'name');
      if (!MAIL.test(w('email'))) return sag('Die E-Mail-Adresse stimmt nicht.', 'email');
      if (w('nachricht').length < 10) return sag('Bitte schreib ein paar Worte mehr.', 'nachricht');
      return sende(f, 'kontakt_senden', { name: w('name'), email: w('email'), nachricht: w('nachricht'), web: w('web') }, m, el('kontaktdanke'), 'schreib uns eine E-Mail.');
    }
    if (!w('datum') || w('datum') < heute()) return sag('Bitte wähle einen Tag, der noch kommt.', 'datum');
    if (!w('von')) return sag('Bitte gib an, ab wann ihr kommen wollt.', 'von');
    if (!w('bis')) return sag('Bitte gib an, bis wann ihr bleiben wollt.', 'bis');
    if (w('bis') <= w('von')) return sag('Das Ende muss nach dem Beginn liegen.', 'bis');
    var p = Number(w('personen'));
    if (!(p >= 1 && p <= 200 && p % 1 === 0)) return sag('Bitte gib an, wie viele Personen ihr seid.', 'personen');
    if (!w('bahnen')) return sag('Bitte wähle, wie viele Bahnen ihr braucht.', 'bahnen');
    if (!w('anlass')) return sag('Bitte gib einen kurzen Anlass an.', 'anlass');
    if (w('name').length < 2) return sag('Bitte gib deinen Namen an.', 'name');
    var k = w('kontakt'), z = k.replace(/\D/g, '').length;
    if (!MAIL.test(k) && !(/^[+0-9 ()\/.-]+$/.test(k) && z >= 5 && z <= 16)) return sag('Die Telefonnummer oder E-Mail-Adresse stimmt nicht.', 'kontakt');
    sende(f, 'bahn_anfrage_senden', { p_datum: w('datum'), p_von: w('von'), p_bis: w('bis'), p_personen: p, p_bahnen: Number(w('bahnen')), p_anlass: w('anlass'),
      p_name: w('name'), p_kontakt: k, p_nachricht: w('nachricht'), p_web: w('web') }, m, el('bahndanke'), 'ruf im Kegelstüble an.');
  });
  // Heute in Nordrach, unabhängig von der Zeitzone des Geräts: „2027-01-09“
  function heute() { return new Date().toLocaleDateString('sv-SE', { timeZone: 'Europe/Berlin' }); }
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') zu(); });
  // „Heute live“: An Tagen mit Heimspiel steht oben auf der Startseite ein Band mit Link zum Stream, bis das letzte Spiel vorbei ist
  function heuteLive() {
    var b = el('heute'); if (!b) return;
    var s = JSON.parse(b.dataset.spiele).filter(function (x) { return x[0] === heute(); });
    var l = s.length && s[s.length - 1][1].split(':'), jetzt = new Date().toLocaleTimeString('de-DE', { timeZone: 'Europe/Berlin', hour: '2-digit', minute: '2-digit' }).split(':');
    b.hidden = !s.length || jetzt[0] * 60 + +jetzt[1] > l[0] * 60 + +l[1] + 195;
    if (b.hidden) return;
    b.querySelector('b').textContent = 'Heute live: ' + (s.length === 1 ? 'Heimspiel' : ['zwei', 'drei'][s.length - 2] + ' Heimspiele');
    b.querySelector('small').textContent = s.length === 1 ? s[0][1] + ' Uhr, ' + s[0][2] : s.map(function (x) { return x[1]; }).join(', ').replace(/, ([^,]*)$/, ' und $1') + ' Uhr';
  }
  function start() {
    kuerze(); heuteLive();
    if (el('b-tag')) el('b-tag').min = heute();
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
