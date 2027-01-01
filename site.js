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
  }
  function anker(a) {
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
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') zu(); });
  function start() {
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
