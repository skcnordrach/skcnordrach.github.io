#!/usr/bin/env python3
# Baut die Homepage aus daten.py nach aus/. Aufruf: python3 bau.py
import re, json, datetime, html, os, glob, zoneinfo
from daten import *
import sys
# python3 bau.py            baut die Vorschau nach aus/ (Seitenwechsel ohne Neuladen)
# python3 bau.py <ordner>   baut die echte Seite in den Ordner
VORSCHAU = len(sys.argv) < 2
AUS = 'aus/' if VORSCHAU else sys.argv[1].rstrip('/') + '/'
BASIS = 'https://skcnordrach.github.io/'
# Solange Impressum und Freigabe des Vorstands fehlen, sollen Suchmaschinen die Seite nicht aufnehmen.
SUCHMASCHINEN = True   # seit 01.01.2027, der Vorstand hat der Veröffentlichung zugestimmt
MAIL = 'skcnordrach@gmail.com'
YT = 'https://www.youtube.com/@SKCNordrach'
# Instagram ist auf dem YouTube-Kanal des Vereins verlinkt, die Facebook-Adresse kam am 01.01.2027 vom Verein
INSTA = 'https://www.instagram.com/skc_nordrach/'
FB = 'https://www.facebook.com/share/1AY3TccDSZ/'
APP = 'https://skc-nordrach.github.io/'
# Führt direkt zum Eintrag „Kegelstüble/Bundeskegelbahn“ in Google Maps, den es schon gibt
KARTE = 'https://www.google.com/maps/search/?api=1&amp;query=Kegelst%C3%BCble+Im+Dorf+29%2C+77787+Nordrach&amp;query_place_id=ChIJPxHL3HTVkEcRaOwfaWCGBnE'
MON = ['Januar','Februar','März','April','Mai','Juni','Juli','August','September','Oktober','November','Dezember']
HEUTE = datetime.date.fromisoformat(STAND)
# Gibt es stand.json (von hole.py, stündlich aus der App), ersetzt sie die festen Daten aus daten.py.
# Kegelstüble: Angaben pflegt die Pächterin in der App (Tabelle kegelstueble). Solange stand.json sie nicht enthält, gilt das hier
# (Öffnungszeiten laut Instagram-Profil des Kegelstüble, Telefon laut nordrach.de, Stand 2. Januar 2027).
KS = dict(zeiten=[None, None, {'von': '17:30', 'bis': '23:00'}, {'von': '17:30', 'bis': '23:00'}, {'von': '17:30', 'bis': '23:30'}, {'von': '17:30', 'bis': '23:30'}, None],
          zusatz='Sonntage und Feiertage nach Absprache.', hinweis='', telefon='07838 511',
          bahn='Geburtstag, Firmenabend oder Stammtisch: Die Bahnen kannst du für deine Gruppe mieten. Kugeln sind da, saubere Sportschuhe bringst du mit.',
          essen='Getränke und etwas zu essen gibt es direkt an der Bahn.', karte=[], fotos=[], karte_pdf=None)
KS_INSTA = 'https://www.instagram.com/kegelstueblenordrach'
KS_FB = 'https://www.facebook.com/KegelstuebleNordrach'
NEWSBILD = ['d_schrift.jpg', 'd_kugeln.jpg', 'd_logo.jpg', 'd_anlauf.jpg']
if os.path.exists('stand.json'):
    import zoneinfo
    _d = json.load(open('stand.json'))
    _z = lambda x: '' if x is None else str(int(x)) if float(x) == int(x) else str(x)
    SPIELE = '\n'.join('|'.join([str(x['m']), str(x['tag']), x['anpfiff'], 'H' if x['heim'] else 'A', x['gegner'].replace('|', '/'), (x['ort'] or '').replace('|', '/'), '',
        _z(x['mp'][0]) if x['mp'] else '', _z(x['mp'][1]) if x['mp'] else '', _z(x['kegel'][0]) if x['kegel'] else '', _z(x['kegel'][1]) if x['kegel'] else '']) for x in _d['spiele'])
    TABELLEN = '\n'.join('|'.join([str(t['m'])] + [str(r[k]).replace('|', '/') for k in ('pl', 'team', 'sp', 'tp', 'mp', 'kegel')]) for t in _d['tabellen'] for r in t['zeilen'])
    _s = re.search(r'(\d{1,2})\.(\d{1,2})\.(\d{4})', _d['tabellen'][0].get('stand') or '')
    if _s: TABELLE_STAND = f'{int(_s.group(1))}. {MON[int(_s.group(2))-1]} {_s.group(3)}'
    NEWS = [(x['datum'], html.escape(x['titel']), 'news/' + x['foto'] if x.get('foto') else NEWSBILD[x['id'] % len(NEWSBILD)],
             [html.escape(p.strip()).replace('\n', '<br>') for p in re.split(r'\n\s*\n', x['text']) if p.strip()] or ['']) for x in _d['news']]
    HEUTE = datetime.datetime.now(zoneinfo.ZoneInfo('Europe/Berlin')).date()
    if isinstance(_d.get('kegelstueble'), dict): KS.update(_d['kegelstueble'])
MON = ['Januar','Februar','März','April','Mai','Juni','Juli','August','September','Oktober','November','Dezember']
MK = ['Jan','Feb','Mär','Apr','Mai','Jun','Jul','Aug','Sep','Okt','Nov','Dez']
WT = ['Mo.','Di.','Mi.','Do.','Fr.','Sa.','So.']
I = dict(
 pfeil='<svg class="i" viewBox="0 0 24 24" aria-hidden="true"><path d="M9 5l7 7-7 7"/></svg>',
 play='<svg class="i" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 4.5v15l12-7.5z" fill="currentColor"/></svg>',
 ort='<svg class="i" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 21s7-6.2 7-11.5A7 7 0 0 0 5 9.5C5 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/></svg>',
 brief='<svg class="i" viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2.5"/><path d="M4 7l8 6 8-6"/></svg>')
e = html.escape
LOGOS = json.load(open('logos.json'))
LANG = {'SG ESV FR/Buggingen': 'SG ESV Freiburg/Buggingen', 'SG RW Unterk./Post Furtw.': 'SG Unterkirnach/Furtwangen', 'SKC Scherzh./Helmlingen': 'SKC Scherzheim/Helmlingen'}

def name(g):
    """Verbandsname ohne Zusatz der ersten Mannschaft: „X1“/„M1“/„1“ fällt weg, „X2“ wird „2“."""
    m = re.match(r'^(.*?)\s+[XM]?(\d)$', g)
    basis, nr = (m.group(1), m.group(2)) if m else (g, '1')
    basis = LANG.get(basis, basis)
    return basis if nr == '1' else f'{basis} {nr}'
def nm(g): return e(name(g)).replace('/', '/<wbr>')
def logo(g):
    for l in LOGOS:
        if re.search(l['match'], g) and os.path.exists(f"{AUS}logos/{l['key']}.webp"):
            return f"logos/{l['key']}.webp"
def bild(g, klasse=''):
    l = logo(g)
    if l: return f'<img src="{l}" alt="" loading="lazy" width="64" height="64"{klasse}>'
    k = ''.join(w[0] for w in re.sub(r'[^A-Za-zÄÖÜäöü ]', ' ', name(g)).split()[:2]).upper()
    return f'<span class="ohne" aria-hidden="true">{k}</span>'
def tsd(n): return f'{int(n):,}'.replace(',', '.')

def pkt(x): return str(int(x)) if x == int(x) else str(x).replace('.', ',')
class Spiel:
    def __init__(s, z):
        f = z.split('|')
        s.m, s.tag = int(f[0]), int(f[1])
        s.zeit = datetime.datetime.strptime(f[2], '%Y-%m-%d %H:%M')
        s.heim, s.gegner, s.ort = f[3] == 'H', f[4], f[5]
        s.a = float(f[7]) if f[7] else None; s.b = float(f[8]) if f[8] else None   # halbe Punkte sind möglich
        s.at, s.bt = (pkt(s.a), pkt(s.b)) if s.a is not None else ('', '')
        s.ka = int(f[9]) if f[9] else None; s.kb = int(f[10]) if f[10] else None
    @property
    def datum(s): return f'{WT[s.zeit.weekday()]} {s.zeit.day}. {MON[s.zeit.month-1]}'
    @property
    def uhr(s): return s.zeit.strftime('%H:%M')
    @property
    def wo(s): return 'Kegelstüble Nordrach' if s.heim else s.ort
SP = [Spiel(z) for z in SPIELE.split('\n')]
KOMMT = [s for s in SP if s.a is None and s.zeit.date() >= HEUTE]
WAR = sorted([s for s in SP if s.a is not None], key=lambda s: (s.zeit.date(), -s.m), reverse=True)
TAB = {1: [], 2: [], 3: []}
for z in TABELLEN.split('\n'):
    f = z.split('|'); TAB[int(f[0])].append(f[1:])
def platz(m): return next(int(r[0]) for r in TAB[m] if r[1].startswith('SKC Nordrach'))
def bilanz(m):
    x = [s for s in WAR if s.m == m]
    return sum(s.a > s.b for s in x), sum(s.a == s.b for s in x), sum(s.a < s.b for s in x)

NAV = [('aktuelles', 'Aktuelles'), ('spiele', 'Spiele'), ('mannschaften', 'Mannschaften'), ('training', 'Training'), ('kegelstueble', 'Kegelstüble'), ('kontakt', 'Kontakt')]
def kopf(akt, fest):
    a = lambda k, t: f'<a href="{k}.html"{" class=aktiv aria-current=page" if k == akt else ""}>{t}</a>'
    links = ''.join(a(k, t) for k, t in NAV)
    app = f'<a class="app" href="{APP}" target="_blank" rel="noopener">Mitglieder-App</a>'
    return f'''<a class="sprung" href="#inhalt">Zum Inhalt</a>
<header class="kopf{' fest' if fest else ''}"><div class="w"><a class="marke" href="index.html" aria-label="SKC Nordrach, Startseite"><img src="logo.png" alt="" width="54" height="54"><b>SKC Nordrach</b></a>
<nav aria-label="Hauptmenü">{links}{app}</nav>
<button class="menue" type="button" aria-expanded="false" aria-controls="klapp"><i></i>Menü</button></div></header>
<nav class="klapp" id="klapp" aria-label="Menü"><a href="index.html"{" class=aktiv" if akt == 'index' else ""}>Start</a>{links}{app}</nav>'''
FUSS = f'''<footer class="fuss"><div class="w"><div><div class="oben"><img src="logo.png" alt="" width="52" height="52" loading="lazy"><b>SKC Nordrach</b></div><p style="margin-top:14px">Sport-Kegel-Club Nordrach e. V.<br>Hans-Jakob Kegelstüble<br>Im Dorf 29, 77787 Nordrach</p></div>
<ul><li><a href="aktuelles.html">Aktuelles</a></li><li><a href="spiele.html">Spiele und Tabellen</a></li><li><a href="mannschaften.html">Mannschaften</a></li><li><a href="training.html">Training</a></li><li><a href="kegelstueble.html">Kegelstüble</a></li><li><a href="kontakt.html">Kontakt und Anfahrt</a></li></ul>
<ul><li><a href="{YT}" target="_blank" rel="noopener">YouTube</a></li><li><a href="{INSTA}" target="_blank" rel="noopener">Instagram</a></li><li><a href="{FB}" target="_blank" rel="noopener">Facebook</a></li><li><a class="mail" href="mailto:{MAIL}">{MAIL}</a></li><li><a href="{APP}" target="_blank" rel="noopener">App für Mitglieder</a></li></ul>
<div class="recht"><a href="impressum.html">Impressum</a><a href="datenschutz.html">Datenschutz</a></div></div></footer>'''
SUCHE = '<meta name="claude:search" content="Vorschau der Homepage des Sport-Kegel-Club Nordrach. Startseite mit Foto der Kegelbahn, nächsten Heimspielen und Einladung zum Training, dazu Unterseiten für Nachrichten, Spiele und Tabellen, Mannschaften, Training und Kontakt. Dunkelblau mit großen Überschriften, Vereinswebsite, Sportverein.">'
VORAB = '<link rel="preload" as="image" href="bild/hero_hoch.webp" media="(max-width:899px)" fetchpriority="high"><link rel="preload" as="image" href="bild/hero_quer.webp" media="(min-width:900px)" fetchpriority="high">'
OG = ('' if SUCHMASCHINEN else '<meta name="robots" content="noindex">') + '<link rel="canonical" href="{u}"><meta property="og:type" content="website"><meta property="og:locale" content="de_DE"><meta property="og:site_name" content="SKC Nordrach"><meta property="og:title" content="{t}"><meta property="og:description" content="{b}"><meta property="og:url" content="{u}"><meta property="og:image" content="' + BASIS + 'bild/teilen.jpg">'
def seite(datei, titel, beschr, inhalt, fest=True, daten=None):
    akt = datei.split('.')[0]
    t = 'SKC Nordrach, Sportkegeln in Nordrach' if akt == 'index' else f'{titel} | SKC Nordrach'
    open(AUS + datei, 'w').write(f'''<!DOCTYPE html>
<html lang="de"{' data-vorschau' if VORSCHAU else ''}><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{t}</title>
{(SUCHE if VORSCHAU else '') + VORAB if akt == 'index' else ''}{'' if VORSCHAU else OG.format(t=e(t), b=e(beschr), u=BASIS + ('' if akt == 'index' else datei))}
<meta name="description" content="{e(beschr)}">
<link rel="icon" href="logo.png"><link rel="apple-touch-icon" href="bild/page2-touch-180.png"><link rel="manifest" href="seite.webmanifest"><link rel="preload" href="anton.woff2" as="font" type="font/woff2" crossorigin><link rel="preload" href="inter.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="site.css">{f'<script type="application/ld+json">{json.dumps(daten, ensure_ascii=False).replace("<", chr(92) + "u003c")}</script>' if daten else ""}</head>
<body class="s-{akt}">{BAND if akt == 'index' else ''}{kopf(akt, fest)}<main id="inhalt">{inhalt}</main>{FUSS}<script src="site.js" defer></script></body></html>''')
def titel(h, p, bild=False):
    return f'<section class="titel{" bild" if bild else ""}"><div class="w"><h1>{h}</h1><p>{p}</p></div></section>'

# ---------- Bausteine ----------
# Eine Seite je Heimspieltag, damit Google die Tage als Termine zeigen kann. Die Hinrunde 2026/27 bekommt keine mehr.
TAG_AB = datetime.date(2027, 1, 1)
def tagseite(s): return f'heimspiel-{s.zeit:%Y-%m-%d}' if s.heim and s.zeit.date() >= TAG_AB else None
def karte(s, link=True):
    wir = '<div class="t"><img src="logo.png" alt="" width="84" height="84"><b>SKC Nordrach</b></div>'
    g = f'<div class="t">{bild(s.gegner, " class=rund")}<b>{nm(s.gegner)}</b></div>'
    return f'''<article class="karte"><div class="band"><b>Mannschaft {s.m}</b><span>{LIGA[s.m][0]}</span></div><div class="paar">{wir}<div class="kasten"><b>{s.uhr}</b><small>{s.datum}</small></div>{g}</div>
<div class="unter">{f'<a href="{tagseite(s)}.html">Zum Heimspieltag</a>' if link and tagseite(s) else "<span>Kegelstüble Nordrach</span>"}<a href="{YT}/live" target="_blank" rel="noopener">{I["play"]}Live auf YouTube</a></div></article>'''
def zeile(s):
    d = f'<div class="tag">{s.zeit.day}<small>{MK[s.zeit.month-1]}</small></div>'
    wer = f'<span class="m{" heim" if s.heim else ""}">Mannschaft {s.m}</span>'
    if s.a is None:
        txt = f'<b>{"gegen" if s.heim else "bei"} {nm(s.gegner)}</b><small>{WT[s.zeit.weekday()]} {s.uhr} Uhr, {f'<a href="{tagseite(s)}.html">Heimspiel im Kegelstüble</a>' if tagseite(s) else "Heimspiel im Kegelstüble" if s.heim else e(s.ort)}</small>'
        return f'<div class="zeile" data-m="{s.m}">{d}<div class="mitte">{wer}{txt}</div>{bild(s.gegner)}</div>'
    art = 'Sieg' if s.a > s.b else 'Niederlage' if s.a < s.b else 'Unentschieden'
    keg = f', {tsd(s.ka)} zu {tsd(s.kb)} Kegel' if s.ka else ''
    txt = f'<b>{"gegen" if s.heim else "bei"} {nm(s.gegner)}</b><small>{art}{keg}</small>'
    erg = f'<div class="zeit{" n" if s.a < s.b else ""}" aria-label="{s.at} zu {s.bt}">{s.at}:{s.bt}<small>{"Heim" if s.heim else "Auswärts"}</small></div>'
    return f'<div class="zeile erg" data-m="{s.m}">{d}<div class="mitte">{wer}{txt}</div>{erg}</div>'
def monate(liste):
    aus, akt = '', None
    for s in liste:
        k = (s.zeit.year, s.zeit.month)
        if k != akt:
            if akt: aus += '</div></div>'
            aus += f'<div class="monat"><h3>{MON[k[1]-1]} {k[0]}</h3><div class="zeilen">'; akt = k
        aus += zeile(s)
    return aus + '</div></div>' if akt else ''
def tabelle(m, breit=False):
    z = ''
    for pl, team, sp, tp, mp, keg in TAB[m]:
        wir = team.startswith('SKC Nordrach')
        z += f'<tr{" class=eigen" if wir else ""}><td>{pl}</td><td>{nm(team)}</td><td>{sp}</td><td class="p">{tp}</td><td class="breit">{mp}</td><td class="breit">{tsd(keg)}</td></tr>'
    return f'''<article class="karte" data-m="{m}" id="tabelle-{m}"><div class="band"><b>Mannschaft {m}</b><span>{LIGA[m][0]}</span></div>
<table class="tab"><thead><tr><th scope="col"><abbr title="Platz">Pl.</abbr></th><th scope="col">Mannschaft</th><th scope="col"><abbr title="Spiele">Sp.</abbr></th><th scope="col">Punkte</th><th scope="col" class="breit">Einzelpunkte</th><th scope="col" class="breit">Kegel im Schnitt</th></tr></thead><tbody>{z}</tbody></table>
<div class="fussz">Stand {TABELLE_STAND}</div></article>'''
def dat(d):
    x = datetime.date.fromisoformat(d); return f'{x.day}. {MON[x.month-1]} {x.year}'
SCHRITTE = '''<ol><li><div><h3>Komm einfach vorbei</h3><p>Dienstags ab 17 Uhr ist jemand da. Anmelden musst du dich nicht. Bring saubere Sportschuhe mit, mehr brauchst du nicht.</p></div></li><li><div><h3>Ins Kegelstüble</h3><p>Du findest uns Im Dorf 29, mitten in Nordrach.</p></div></li><li><div><h3>Wirf mit</h3><p>Jemand aus dem Verein zeigt dir Anlauf und Wurf.</p></div></li></ol>'''
MAILKNOPF = f'<a class="kn" href="mailto:{MAIL}?subject=Probetraining">{I["brief"]}E-Mail schreiben</a><p class="adr">{MAIL}</p>'

# ---------- „Heute live“ und Kalender ----------
# Ob heute ein Heimspiel ist, prüft site.js im Browser. So stimmt das Band auch, wenn die stündliche Kopie ausfällt.
HEIM_ALLE = sorted([s for s in SP if s.heim and s.zeit.date() >= HEUTE - datetime.timedelta(days=1)], key=lambda s: s.zeit)
BAND = f'''<a class="heuteband" id="heute" href="{YT}/live" target="_blank" rel="noopener" data-spiele="{e(json.dumps([[s.zeit.strftime("%Y-%m-%d"), s.uhr, f"Mannschaft {s.m} gegen {name(s.gegner)}"] for s in HEIM_ALLE], ensure_ascii=False))}" hidden><span><b></b><small></small></span><span class="k">{I["play"]}Zum Stream</span></a>''' if HEIM_ALLE else ''
def kalender(spiele):
    # Heimspiele als Kalenderdatei. DTSTAMP ist fest, sonst wäre die Datei bei jedem Lauf geändert
    t = lambda x: x.replace('\\', '\\\\').replace(',', '\\,').replace(';', '\\;')
    z = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//SKC Nordrach//Homepage//DE', 'CALSCALE:GREGORIAN', 'METHOD:PUBLISH', 'X-WR-CALNAME:Heimspiele SKC Nordrach',
         'BEGIN:VTIMEZONE', 'TZID:Europe/Berlin', 'BEGIN:DAYLIGHT', 'TZOFFSETFROM:+0100', 'TZOFFSETTO:+0200', 'TZNAME:CEST', 'DTSTART:19700329T020000', 'RRULE:FREQ=YEARLY;BYMONTH=3;BYDAY=-1SU', 'END:DAYLIGHT',
         'BEGIN:STANDARD', 'TZOFFSETFROM:+0200', 'TZOFFSETTO:+0100', 'TZNAME:CET', 'DTSTART:19701025T030000', 'RRULE:FREQ=YEARLY;BYMONTH=10;BYDAY=-1SU', 'END:STANDARD', 'END:VTIMEZONE']
    for s in spiele:
        saison = s.zeit.year if s.zeit.month >= 7 else s.zeit.year - 1
        z += ['BEGIN:VEVENT', f'UID:{saison}-m{s.m}-tag{s.tag}@skcnordrach.github.io', f'DTSTAMP:{saison}0701T000000Z', f'DTSTART;TZID=Europe/Berlin:{s.zeit:%Y%m%dT%H%M%S}', f'DTEND;TZID=Europe/Berlin:{s.zeit + datetime.timedelta(minutes=195):%Y%m%dT%H%M%S}',
              'SUMMARY:' + t(f'SKC Nordrach, Mannschaft {s.m} gegen {name(s.gegner)}'), 'LOCATION:' + t('Kegelstüble, Im Dorf 29, 77787 Nordrach'), 'DESCRIPTION:' + t(f'Mannschaft {s.m}, {LIGA[s.m][0]}. Live auf YouTube: {YT}/live'), 'END:VEVENT']
    def falte(x):   # höchstens 75 Byte je Zeile
        aus, akt = [], ''
        for c in x:
            if len((akt + c).encode()) > 74: aus.append(akt); akt = ' '
            akt += c
        return '\r\n'.join(aus + [akt])
    return '\r\n'.join(falte(x) for x in z + ['END:VCALENDAR']) + '\r\n'
open(AUS + 'heimspiele.ics', 'w', encoding='utf-8', newline='').write(kalender([s for s in KOMMT if s.heim]))

# ---------- Start ----------
heim = [s for s in KOMMT if s.heim][:2]
mliste = ''.join(f'<li><a href="mannschaften.html#m{m}"><span><b>Mannschaft {m}</b><small>{LIGA[m][0]}{"" if m == 1 else ", gemischt"}</small></span>{I["pfeil"]}</a></li>' for m in (1, 2, 3))
STAND = '<section class="stand"><div class="w"><h2>So stehen wir</h2><div class="plaetze">' + ''.join(f'<a href="spiele.html#tabelle-{m}"><b>{platz(m)}.</b><span>Mannschaft {m}<small>{LIGA[m][0]}</small></span></a>' for m in (1, 2, 3)) + f'</div><a class="mehr" href="spiele.html#tabellen">Alle Tabellen{I["pfeil"]}</a></div></section>'
def aktuelles_start():
    n = NEWS
    if not n: return ''
    kl = ''.join(f'<a class="karte kl" href="aktuelles.html#n{i}"><img src="bild/{x[2]}" alt="" loading="lazy"><div><h3>{x[1]}</h3><p class="dat">{dat(x[0])}</p></div></a>' for i, x in enumerate(n) if i in (1, 2))
    return f'''<section class="neu"><div class="w"><h2>Aktuelles</h2><div class="raster"><a class="karte gross" href="aktuelles.html#n0"><img src="bild/{n[0][2]}" alt="" loading="lazy"><div class="t"><h3>{n[0][1]}</h3><p>{n[0][3][0]}</p><p class="dat">{dat(n[0][0])}</p></div></a>
<div>{kl}<a class="mehr" href="aktuelles.html">Alle Nachrichten{I['pfeil']}</a></div></div></div></section>'''
AKT = aktuelles_start()

# ---------- Kegelstüble ----------
TAGE = ['Montag', 'Dienstag', 'Mittwoch', 'Donnerstag', 'Freitag', 'Samstag', 'Sonntag']
def ks_zeiten():
    # gleiche Zeiten an aufeinanderfolgenden Tagen zusammenfassen: [(erster Tag, letzter Tag, von, bis)]
    uhr = re.compile(r'([01]\d|2[0-3]):[0-5]\d'); z = KS.get('zeiten') or []; gr = []
    for i in range(7):
        x = z[i] if i < len(z) else None
        if not (isinstance(x, dict) and uhr.fullmatch(str(x.get('von', ''))) and uhr.fullmatch(str(x.get('bis', '')))): continue
        if gr and gr[-1][1] == i - 1 and gr[-1][2:] == [x['von'], x['bis']]: gr[-1][1] = i
        else: gr.append([i, i, x['von'], x['bis']])
    return gr
def ks_uhr(t): return t[:2].lstrip('0') + (':' + t[3:] if t[3:] != '00' else '') if t[:2] != '00' else '0' + (':' + t[3:] if t[3:] != '00' else '')
def ks_tage(a, b, kurz=False):
    n = [t[:2] for t in TAGE] if kurz else TAGE
    return n[a] if a == b else f'{n[a]} und {n[b]}' if b == a + 1 and not kurz else f'{n[a]}, {n[b]}' if b == a + 1 else f'{n[a]} bis {n[b]}'
def ks_text(t): return '</p><p>'.join(e(p.strip()).replace('\n', '<br>') for p in re.split(r'\n\s*\n', str(t or '')) if p.strip())
KS_Z = ks_zeiten()
KS_TEL = e(str(KS.get('telefon') or '').strip()); KS_TELNR = re.sub(r'[^0-9+]', '', KS_TEL)
KS_ANRUF = f'<a class="kn" href="tel:{KS_TELNR}">Anrufen: {KS_TEL}</a>' if KS_TELNR else f'<a class="kn" href="{KS_INSTA}" target="_blank" rel="noopener">Über Instagram anfragen</a>'
KS_KURZ = ', '.join(f'{ks_tage(a, b, True)} ab {ks_uhr(v)} Uhr' for a, b, v, _ in KS_Z)
KS_START = f'<section class="abschnitt" style="padding-bottom:0"><div class="w"><div class="kachel foto"><img src="bild/d_kugeln.jpg" alt="" loading="lazy"><div><h2>Kegeln mit Freunden</h2><p>Im Kegelstüble kannst du die Bahnen auch für deine Gruppe mieten.{" Geöffnet " + KS_KURZ + "." if KS_KURZ else ""}</p><a class="mehr" href="kegelstueble.html">Zum Kegelstüble{I["pfeil"]}</a></div></div></div></section>'
# Anfrage geht wie das Kontaktformular an die Vereins-App (Funktion bahn_anfrage_senden), dort sieht sie nur die Pächterin
KS_RUF = f'<p class="ruf">Lieber telefonisch? <a href="tel:{KS_TELNR}">{KS_TEL}</a></p>' if KS_TELNR else ''
KS_MIETEN = f'''<form class="kachel formular" id="bahnform" data-app="{APP}js/config.js" novalidate>
<h2>Bahn mieten</h2><p>{ks_text(KS.get("bahn"))}</p><p>Schreib, wann ihr kommen wollt. Das Kegelstüble meldet sich bei dir. Fest gebucht ist erst nach der Zusage.</p>
<label for="b-tag">Tag</label><input id="b-tag" name="datum" type="date" required>
<div class="zwei"><div><label for="b-von">Von</label><input id="b-von" name="von" type="time" required></div><div><label for="b-bis">Bis</label><input id="b-bis" name="bis" type="time" required></div></div>
<div class="zwei"><div><label for="b-pers">Personen</label><input id="b-pers" name="personen" type="number" inputmode="numeric" min="1" max="200" required></div><div><label for="b-bahnen">Bahnen</label><select id="b-bahnen" name="bahnen" required><option value="">Bitte wählen</option><option value="1">1 Bahn</option><option value="2">2 Bahnen</option><option value="3">3 Bahnen</option><option value="4">Alle 4 Bahnen</option></select></div></div>
<label for="b-anlass">Anlass</label><input id="b-anlass" name="anlass" maxlength="60" placeholder="z. B. Geburtstag, Stammtisch" required>
<label for="b-name">Dein Name</label><input id="b-name" name="name" autocomplete="name" maxlength="80" required>
<label for="b-kontakt">Telefon oder E-Mail</label><input id="b-kontakt" name="kontakt" maxlength="120" required>
<label for="b-text">Noch etwas? (freiwillig)</label><textarea id="b-text" name="nachricht" rows="3" maxlength="500"></textarea>
<div class="falle" aria-hidden="true"><label for="b-web">Bitte leer lassen</label><input id="b-web" name="web" tabindex="-1" autocomplete="off"></div>
<p class="meldung" id="b-meldung" role="alert" hidden></p>
<button class="kn" type="submit">Anfrage senden</button>{KS_RUF}
<p class="adr">Wir speichern deine Angaben, um die Anfrage zu beantworten. Mehr dazu unter <a href="datenschutz.html">Datenschutz</a>.</p></form>
<div class="kachel danke" id="bahndanke" hidden tabindex="-1"><h2>Danke</h2><p>Deine Anfrage ist im Kegelstüble angekommen. Gebucht ist die Bahn erst, wenn du eine Zusage bekommst.</p></div>'''
KS_KARTENLINK = f'<a class="mehr" href="#speisekarte">Speisekarte ansehen{I["pfeil"]}</a>'
def ks_seite():
    zeilen = ''.join(f'<li><span>{ks_tage(a, b)}</span><b>{ks_uhr(v)} bis {ks_uhr(bis)} Uhr</b></li>' for a, b, v, bis in KS_Z)
    zusatz = e(str(KS.get('zusatz') or '').strip())
    hinweis = ks_text(KS.get('hinweis'))
    karte = [f for f in KS.get('karte') or [] if re.fullmatch(r'[0-9a-f-]{36}\.jpg', str(f))]
    pdf = KS.get('karte_pdf') if re.fullmatch(r'[0-9a-f-]{36}\.pdf', str(KS.get('karte_pdf'))) else None
    pdfknopf = f'<a class="kn" href="bild/kegelstueble/{pdf}" target="_blank" rel="noopener">Speisekarte als PDF</a>' if pdf else ''
    fotos = [f for f in KS.get('fotos') or [] if re.fullmatch(r'[0-9a-f-]{36}\.jpg', str(f))]
    kasten = f'<div class="kasten"><b>{ks_uhr(KS_Z[0][2])}–{ks_uhr(KS_Z[0][3])}</b><small>{ks_tage(KS_Z[0][0], KS_Z[0][1], True)}</small></div>' if len(KS_Z) == 1 else ''
    return (titel('Kegelstüble', 'Die Gaststätte an unseren vier Bahnen in der Hansjakob-Halle.', True)
      + f'<section><div class="w"><div class="gross-zeit{"" if kasten else " ohne"}">{kasten}<div>'
      + (f'<p class="kshinweis">{hinweis}</p>' if hinweis else '')
      + f'<h2>Öffnungszeiten</h2>{f"<ul class=kszeiten>{zeilen}</ul>" if zeilen else "<p>Die Öffnungszeiten erfährst du am Telefon oder auf Instagram.</p>"}{f"<p>{zusatz}</p>" if zusatz else ""}{KS_ANRUF}</div></div></div></section>'
      + f'<section class="abschnitt"><div class="w"><div class="kacheln">'
      + KS_MIETEN
      + f'<div class="kachel foto"><img src="bild/d_anlauf.jpg" alt="" loading="lazy"><div><h2>Essen und Trinken</h2><p>{ks_text(KS.get("essen"))}</p>{KS_KARTENLINK if karte else pdfknopf}</div></div>'
      + f'<div class="kachel"><h2>Neues aus dem Kegelstüble</h2><p>Aktionen und kurzfristige Änderungen stehen zuerst auf Instagram und Facebook.</p><div class="knoepfe"><a class="kn" href="{KS_INSTA}" target="_blank" rel="noopener">Instagram</a><a class="kn" href="{KS_FB}" target="_blank" rel="noopener">Facebook</a></div></div>'
      + f'<div class="kachel ort"><h2>So findest du uns</h2><p>Unten in der Hansjakob-Halle, mitten in Nordrach.</p><p class="gr">Im Dorf 29<br>77787 Nordrach</p><a class="kn" href="{KARTE}" target="_blank" rel="noopener">{I["ort"]}In Google Maps öffnen</a></div>'
      + f'<div class="kachel dunkel"><h2>Heimspiele im Kegelstüble</h2><p>An Spieltagen kannst du unseren Mannschaften zuschauen. Zuschauer sind willkommen.</p><a class="kn weiss" href="spiele.html">Nächste Heimspiele</a></div>'
      + '</div></div></section>'
      + (f'<section class="abschnitt" id="speisekarte"><div class="w"><h2>Speisekarte</h2><div class="ksbilder karte-{min(len(karte), 2)}">' + ''.join(f'<a href="bild/kegelstueble/{f}" target="_blank" rel="noopener"><img src="bild/kegelstueble/{f}" alt="Speisekarte des Kegelstüble, Seite {i + 1}" loading="lazy"></a>' for i, f in enumerate(karte)) + f'</div><p class="leise">Zum Vergrößern antippen.</p>{pdfknopf}</div></section>' if karte else '')
      + (f'<section class="abschnitt"><div class="w"><h2>Einblicke</h2><div class="ksbilder fotos">' + ''.join(f'<img src="bild/kegelstueble/{f}" alt="Foto aus dem Kegelstüble" loading="lazy">' for f in fotos) + '</div></div></section>' if fotos else ''))
seite('kegelstueble.html', 'Kegelstüble', 'Das Kegelstüble in Nordrach: Gaststätte an den vier Kegelbahnen in der Hansjakob-Halle. Öffnungszeiten, Bahn mieten, Anfahrt.', ks_seite())
seite('index.html', 'Start', 'Sport-Kegel-Club Nordrach: Training dienstags ab 17 Uhr, drei Mannschaften, Heimspiele im Hans-Jakob Kegelstüble und live auf YouTube.', f'''
<section class="held"><div class="w"><h1>Dienstag ist Kegelabend</h1><p class="l">Training ab 17 Uhr auf unseren vier Bahnen. Schau zu oder wirf gleich selbst mit.</p><a class="kn weiss" href="training.html">So läuft dein erster Abend</a></div></section>
<section class="spiele"><div class="w"><h2>Nächste Heimspiele</h2><div class="reihe">{''.join(karte(s) for s in heim)}</div>{'<a class="kn kalkn" href="heimspiele.ics">Alle Heimspiele in den Kalender</a>' if heim else ''}</div></section>
{STAND}
{AKT}
{KS_START}
<section class="abend"><div class="w"><h2>Dein erster Abend</h2><p class="ein">Vorkenntnisse brauchst du keine. So läuft es ab:</p>{SCHRITTE}</div></section>
<section class="wir"><figure><img src="bild/gruppe.jpg" alt="Mitglieder des SKC Nordrach in Vereinskleidung vor dem Schriftzug der Bahn" loading="lazy" width="1920" height="1200"></figure><div class="w"><h2>Drei Mannschaften, ein Verein</h2><p class="l">Von der Landesliga bis zur Bezirksklasse: Bei uns findet jede und jeder einen Platz.</p><ul>{mliste}</ul></div></section>
<section class="live"><div class="w"><h2>Heimspiele live</h2><p>Du kannst nicht nach Nordrach kommen? Wir übertragen unsere Heimspiele auf YouTube.</p><a class="kn weiss" href="{YT}" target="_blank" rel="noopener">{I['play']}Zum Kanal auf YouTube</a></div></section>''', fest=False)

# ---------- Aktuelles ----------
art = ''.join(f'<article class="karte" id="n{i}"><img src="bild/{b}" alt="" loading="lazy"><div class="t"><p class="dat">{dat(d)}</p><h2>{t}</h2>{"".join(f"<p>{p}</p>" for p in ab)}</div></article>' for i, (d, t, b, ab) in enumerate(NEWS))
seite('aktuelles.html', 'Aktuelles', 'Nachrichten aus dem Sport-Kegel-Club Nordrach.', titel('Aktuelles', 'Was im Verein gerade passiert.') + f'<section class="abschnitt"><div class="w"><div class="artikel">{art}</div>{"" if NEWS else "<p class=leer>Im Moment gibt es keine Nachrichten.</p>"}</div></section>')

# ---------- Spiele ----------
filt = '<div class="filter"><div class="w" role="group" aria-label="Mannschaft wählen"><button type="button" data-f="0" aria-pressed="true">Alle</button>' + ''.join(f'<button type="button" data-f="{m}" aria-pressed="false">Mannschaft {m}</button>' for m in (1, 2, 3)) + '</div></div>'
seite('spiele.html', 'Spiele und Tabellen', 'Spielplan, Ergebnisse und Tabellen der drei Mannschaften des SKC Nordrach in der Saison 2026/27.',
 titel('Spiele und Tabellen', 'Saison 2026/27. Heimspiele finden im Hans-Jakob Kegelstüble statt, Zuschauer sind willkommen.', True) + filt + f'''
<section class="abschnitt kurz" id="naechste"><div class="w"><h2>Nächste Spiele</h2>{monate(KOMMT)}<button type="button" class="mehrkn" hidden data-wort="kommenden Spiele"></button><p class="leer" hidden>Für diese Mannschaft steht kein Spiel mehr an.</p></div></section>
<section class="abschnitt" id="tabellen"><div class="w"><h2>Tabellen</h2><p class="ein">Unsere Mannschaften sind grau hinterlegt.</p><div class="tabellen">{''.join(tabelle(m) for m in (1, 2, 3))}</div></div></section>
<section class="abschnitt kurz" id="ergebnisse"><div class="w"><h2>Ergebnisse</h2>{monate(WAR)}<button type="button" class="mehrkn" hidden data-wort="Ergebnisse"></button></div></section>''')

# ---------- Heimspieltage ----------
ZAHL = ['', 'ein Spiel', 'zwei Spiele', 'drei Spiele']
WOCHE = ['Montag', 'Dienstag', 'Mittwoch', 'Donnerstag', 'Freitag', 'Samstag', 'Sonntag']
TAGE_HEIM = {}
for s in sorted(SP, key=lambda s: (s.zeit, s.m)):
    if tagseite(s): TAGE_HEIM.setdefault(tagseite(s), []).append(s)
def heimtag(datei, sp):
    d, offen = sp[0].zeit, [s for s in sp if s.a is None]
    tag, ort, wann = f'{d.day}. {MON[d.month-1]}', 'Kegelstüble Nordrach', lambda z: z.replace(tzinfo=zoneinfo.ZoneInfo('Europe/Berlin')).isoformat()
    satz = ', '.join(f'{s.uhr} Uhr Mannschaft {s.m} gegen {name(s.gegner)}' for s in sp)
    beschr = f'Heimspieltag des SKC Nordrach am {tag} {d.year} im Kegelstüble Nordrach: {satz}.'
    daten = {'@context': 'https://schema.org', '@type': 'SportsEvent', 'name': 'Heimspieltag SKC Nordrach', 'sport': 'Sportkegeln', 'description': f'Sportkegeln im Kegelstüble Nordrach: {satz}. Zuschauer sind willkommen.',
             'startDate': wann(d), 'endDate': wann(sp[-1].zeit + datetime.timedelta(minutes=195)), 'eventStatus': 'https://schema.org/EventScheduled', 'eventAttendanceMode': 'https://schema.org/OfflineEventAttendanceMode',
             'url': f'{BASIS}{datei}.html', 'image': [BASIS + 'bild/teilen.jpg'],
             'location': {'@type': 'Place', 'name': ort, 'address': {'@type': 'PostalAddress', 'streetAddress': 'Im Dorf 29', 'postalCode': '77787', 'addressLocality': 'Nordrach', 'addressRegion': 'BW', 'addressCountry': 'DE'}},
             'organizer': {'@type': 'SportsClub', 'name': 'Sport-Kegel-Club Nordrach e. V.', 'url': BASIS}}
    fertig = [s for s in sp if s.a is not None]
    if offen: open(AUS + datei + '.ics', 'w', encoding='utf-8', newline='').write(kalender(offen))
    seite(datei + '.html', f'Heimspieltag {tag} {d.year}', beschr, titel(f'Heimspieltag {d.day}.&nbsp;{MON[d.month-1]}', f'{WOCHE[d.weekday()]}, {ZAHL[len(sp)] if len(sp) < 4 else f"{len(sp)} Spiele"} im Kegelstüble.{" Zuschauer sind willkommen." if offen else ""}') + f'''
<section class="abschnitt heimtag"><div class="w">{f'<div class="reihe">{"".join(karte(s, False) for s in offen)}</div><a class="kn kalkn" href="{datei}.ics">Termin in den Kalender</a>' if offen else ''}
{f'<h2>So ging es aus</h2><div class="zeilen">{"".join(zeile(s) for s in fertig)}</div>' if fertig else ''}
<div class="kacheln"><div class="kachel ort"><h2>So findest du uns</h2><p>Unten in der Hansjakob-Halle, mitten in Nordrach.</p><p class="gr">Im Dorf 29<br>77787 Nordrach</p><a class="kn" href="{KARTE}" target="_blank" rel="noopener">{I["ort"]}In Google Maps öffnen</a></div>
<div class="kachel dunkel"><h2>Weitere Spiele</h2><p>Alle Termine, Ergebnisse und Tabellen der drei Mannschaften.</p><a class="kn weiss" href="spiele.html">Spiele und Tabellen</a></div></div></div></section>''', daten=daten)
# Verlegte Spieltage und die Seiten der letzten Saison wieder entfernen
for f in glob.glob(AUS + 'heimspiel-*.*'):
    b, endung = os.path.splitext(os.path.basename(f))
    if b not in TAGE_HEIM or (endung == '.ics' and all(s.a is not None for s in TAGE_HEIM[b])): os.remove(f)
for d, sp in TAGE_HEIM.items(): heimtag(d, sp)

# ---------- Mannschaften ----------
def team(m):
    s, u, n_ = bilanz(m); nx = next((x for x in KOMMT if x.m == m), None); le = next(x for x in WAR if x.m == m)
    nxt = f'<div class="naechst"><small>Nächstes Spiel</small><b>{nx.datum}, {nx.uhr} Uhr</b>{"gegen" if nx.heim else "bei"} {nm(nx.gegner)}</div>' if nx else ''
    return f'''<article class="karte team" id="m{m}"><div class="band"><b>Mannschaft {m}</b><span>{LIGA[m][0]}</span></div><div class="innen">
<div class="platz"><div class="zahl">{platz(m)}.<small>Platz</small></div><p><b>{LIGA[m][0]}</b>{LIGA[m][1]}</p></div>
<dl><div><dt>Siege</dt><dd>{s}</dd></div><div><dt>Unentschieden</dt><dd>{u}</dd></div><div><dt>Niederlagen</dt><dd>{n_}</dd></div></dl>{nxt}
<div class="naechst"><small>Letztes Spiel, {le.zeit.day}. {MON[le.zeit.month-1]}</small><b>{le.at}:{le.bt} {"gegen" if le.heim else "bei"} {nm(le.gegner)}</b></div>
<a class="mehr" href="spiele.html#m{m}">Alle Spiele und Tabelle{I["pfeil"]}</a></div></article>'''
seite('mannschaften.html', 'Mannschaften', 'Die drei Mannschaften des SKC Nordrach: Landesliga Männer, Bezirksklasse B und Bezirksklasse 4er.',
 titel('Mannschaften', 'Drei Mannschaften spielen in dieser Saison für Nordrach. In Mannschaft 2 und 3 kegeln Frauen und Männer gemeinsam.') + f'''
<section class="abschnitt"><div class="w"><div class="teams">{''.join(team(m) for m in (1, 2, 3))}</div></div></section>
<section class="band2"><img src="bild/gruppe.jpg" alt="Mitglieder des SKC Nordrach in Vereinskleidung" loading="lazy" width="1920" height="1200"><div class="w"><h2>Du willst mitspielen?</h2><p>Komm dienstags zum Training. Wer regelmäßig dabei ist, findet auch einen Platz in einer Mannschaft.</p><a class="kn weiss" href="training.html">So läuft dein erster Abend</a></div></section>''')

# ---------- Training ----------
seite('training.html', 'Training', 'Training beim SKC Nordrach: dienstags ab 17 Uhr im Hans-Jakob Kegelstüble. So läuft dein erster Abend.',
 titel('Training', 'Einmal die Woche stehen wir auf der Bahn. Komm vorbei und probier es aus.', True) + f'''
<section><div class="w"><div class="gross-zeit"><div class="kasten"><b>17:00</b><small>jeden Dienstag</small></div><div><h2>Einfach mitwerfen</h2><p>Gäste sind jeden Dienstag willkommen, ohne Anmeldung. Wenn du vorher etwas wissen willst, schreib uns.</p>{MAILKNOPF}</div></div></div></section>
<section class="abend eng"><div class="w"><h2>Dein erster Abend</h2><p class="ein">Vorkenntnisse brauchst du keine. So läuft es ab:</p>{SCHRITTE}</div></section>
<section class="abschnitt"><div class="w"><div class="kacheln"><div class="kachel foto"><img src="bild/d_anlauf.jpg" alt="Anlauf der Kegelbahn im Hans-Jakob Kegelstüble" loading="lazy"><div><h2>Vier Bahnen</h2><p>Wir trainieren und spielen im Hans-Jakob Kegelstüble mitten in Nordrach.</p><a class="mehr" href="kontakt.html">Anfahrt{I["pfeil"]}</a></div></div>
<div class="kachel dunkel"><h2>Erst einmal zuschauen?</h2><p>Bei Heimspielen sind Zuschauer willkommen. So siehst du, wie ein Wettkampf abläuft.</p><a class="kn weiss" href="spiele.html">Nächste Heimspiele</a></div></div></div></section>''')

# Adresse und öffentlichen Schlüssel der Datenbank holt sich das Formular beim Absenden aus der App (js/config.js), hier steht keiner.
VERB = True
FORMULAR = f'''<form class="kachel formular" id="kontaktform" data-app="{APP}js/config.js" novalidate>
<h2>Schreib uns</h2><p>Deine Nachricht geht direkt an den Vorstand. Wir antworten per E-Mail.</p>
<label for="k-name">Dein Name</label><input id="k-name" name="name" autocomplete="name" required minlength="2" maxlength="80">
<label for="k-email">Deine E-Mail-Adresse</label><input id="k-email" name="email" type="email" autocomplete="email" inputmode="email" required maxlength="120">
<label for="k-text">Deine Nachricht</label><textarea id="k-text" name="nachricht" rows="6" required minlength="10" maxlength="2000"></textarea>
<div class="falle" aria-hidden="true"><label for="k-web">Bitte leer lassen</label><input id="k-web" name="web" tabindex="-1" autocomplete="off"></div>
<p class="meldung" id="k-meldung" role="alert" hidden></p>
<button class="kn" type="submit">{I["brief"]}Nachricht senden</button>
<p class="adr">Wir speichern Name, E-Mail-Adresse und Nachricht, um dir zu antworten. Mehr dazu unter <a href="datenschutz.html">Datenschutz</a>.</p></form>
<div class="kachel danke" id="kontaktdanke" hidden tabindex="-1"><h2>Danke</h2><p>Deine Nachricht ist beim Vorstand angekommen. Wir melden uns per E-Mail bei dir.</p></div>''' if VERB else ''
# ---------- Kontakt ----------
seite('kontakt.html', 'Kontakt und Anfahrt', 'Kontakt zum SKC Nordrach und Anfahrt zum Hans-Jakob Kegelstüble, Im Dorf 29, 77787 Nordrach.',
 titel('Kontakt', 'Fragen zum Training, zu einem Spiel oder zum Verein? Schreib uns.') + f'''
<section class="abschnitt"><div class="w"><div class="kacheln">
{FORMULAR}
<div class="kachel"><h2>{"Lieber per E-Mail?" if VERB else "Schreib uns"}</h2><p>Wir antworten so bald wie möglich.</p><p class="gr">{MAIL}</p><a class="kn" href="mailto:{MAIL}">{I["brief"]}E-Mail schreiben</a></div>
<div class="kachel ort"><h2>So findest du uns</h2><p>Training und Heimspiele sind im Hans-Jakob Kegelstüble.</p><p class="gr">Im Dorf 29<br>77787 Nordrach</p><a class="kn" href="{KARTE}" target="_blank" rel="noopener">{I["ort"]}In Google Maps öffnen</a></div>
<div class="kachel dunkel"><h2>Heimspiele live</h2><p>Wir übertragen unsere Heimspiele auf YouTube.</p><a class="kn weiss" href="{YT}" target="_blank" rel="noopener">{I["play"]}Zum Kanal auf YouTube</a></div>
<div class="kachel"><h2>Folge uns</h2><p>Ergebnisse und Bilder von den Spieltagen gibt es auch hier.</p><div class="knoepfe"><a class="kn" href="{INSTA}" target="_blank" rel="noopener">Instagram</a><a class="kn" href="{FB}" target="_blank" rel="noopener">Facebook</a></div></div>
<div class="kachel"><h2>Für Mitglieder</h2><p>Termine, Aufstellung und Ergebnisse stehen in der Vereins-App.</p><a class="kn" href="{APP}" target="_blank" rel="noopener">Mitglieder-App öffnen</a></div>
</div></div></section>''')

# ---------- Impressum und Datenschutz (Entwürfe) ----------
seite('impressum.html', 'Impressum', 'Impressum des Sport-Kegel-Club Nordrach e. V.', titel('Impressum', 'Angaben nach § 5 Digitale-Dienste-Gesetz.') + f'''
<section class="abschnitt"><div class="w prosa">
<h2>Anbieter</h2><p>Sport-Kegel-Club Nordrach e. V.<br>Im Dorf 29<br>77787 Nordrach</p>
<h2>Vertreten durch</h2><p>1. Vorstand: Benjamin Lehmann</p>
<h2>Kontakt</h2><p>E-Mail: <a href="mailto:{MAIL}">{MAIL}</a></p><p>Kontaktformular: <a href="kontakt.html">Nachricht an den Vorstand schreiben</a></p>
<h2>Vereinsregister</h2><p>Amtsgericht Freiburg, VR 480189</p>
<h2>Verantwortlich für den Inhalt</h2><p>Daniel Fritsch<br>c/o Sport-Kegel-Club Nordrach e. V.<br>Im Dorf 29, 77787 Nordrach</p>
</div></section>''')
seite('datenschutz.html', 'Datenschutz', 'Datenschutzerklärung der Homepage des Sport-Kegel-Club Nordrach e. V.', titel('Datenschutz', 'Welche Daten beim Besuch dieser Seite anfallen.') + f'''
<section class="abschnitt"><div class="w prosa">
<h2>Verantwortlich</h2><p>Sport-Kegel-Club Nordrach e. V., vertreten durch den 1. Vorstand Benjamin Lehmann, Im Dorf 29, 77787 Nordrach, E-Mail <a href="mailto:{MAIL}">{MAIL}</a>.</p>
<h2>Kurz gesagt</h2><ul><li>Diese Seite setzt keine Cookies und zählt keine Besucher.</li><li>Schriften, Bilder und Logos liegen auf derselben Adresse wie die Seite. Es wird nichts von anderen Anbietern nachgeladen.</li><li>Es gibt keine Anmeldung. Die Formulare speichern nur, was du selbst einträgst.</li></ul>
<h2>Abruf der Seite</h2><p>Die Seite liegt bei GitHub Pages, einem Dienst der GitHub, Inc. (USA). Beim Abruf verarbeitet GitHub technisch nötige Daten wie die IP-Adresse, den Zeitpunkt und die abgerufene Datei, um die Seite auszuliefern und den Dienst zu schützen. Rechtsgrundlage ist unser berechtigtes Interesse an einer sicheren und zuverlässigen Bereitstellung (Art. 6 Abs. 1 Buchstabe f DSGVO). Wir selbst haben keinen Zugriff auf diese Protokolle.</p>
<h2>Links zu anderen Seiten</h2><p>Zu YouTube, Instagram, Facebook und Google Maps führen nur Links. Es wird nichts von dort eingebunden. Erst wenn du einen Link antippst, erhält der jeweilige Anbieter Daten von dir.</p>
<h2>Kontaktformular</h2><p>Wenn du das Kontaktformular abschickst, speichern wir deinen Namen, deine E-Mail-Adresse und deine Nachricht, um dir zu antworten (Art. 6 Abs. 1 Buchstabe b und f DSGVO). Deine IP-Adresse speichern wir dabei nicht. Lesen können die Anfrage nur die Amtsträger des Vereins. Wir löschen sie, sobald sie erledigt ist, spätestens nach sechs Monaten.</p><p>Die Angaben liegen in der Datenbank der Vereins-App bei Supabase, Inc. auf Servern in der Europäischen Union (Stockholm). Beim Absenden verarbeitet Supabase technisch nötige Verbindungsdaten wie die IP-Adresse.</p>
<h2>Bahn mieten</h2><p>Wenn du im Kegelstüble eine Bahn anfragst, speichern wir Tag, Uhrzeit, Personenzahl, Zahl der Bahnen, Anlass, deinen Namen, deine Telefonnummer oder E-Mail-Adresse und deine Nachricht, um die Anfrage zu beantworten (Art. 6 Abs. 1 Buchstabe b DSGVO). Deine IP-Adresse speichern wir dabei nicht. In der App sieht die Anfrage nur die Pächterin des Kegelstüble. Wird daraus eine Buchung, übernimmt sie die Angaben in ihre Bahnbelegung. Wir löschen alles spätestens 30 Tage nach dem Termin, die Uhrzeit und den Anlass der Buchung nach einem Jahr. Die Angaben liegen wie beim Kontaktformular bei Supabase.</p>
<h2>E-Mail</h2><p>Wenn du uns eine E-Mail schreibst, verwenden wir deine Angaben nur, um deine Anfrage zu beantworten.</p>
<h2>Links zu anderen Seiten</h2><p>Links zu YouTube, Google Maps und zur Mitglieder-App öffnen die jeweilige Seite erst, wenn du darauf tippst. Ab dann gelten die Regeln des jeweiligen Anbieters.</p>
<h2>Fotos und Ergebnisse</h2><p>Wir zeigen Spieltermine, Mannschaftsergebnisse und Tabellen. Fotos von Personen veröffentlichen wir nur mit deren Einwilligung. Wer ein Foto entfernt haben möchte, schreibt an die Adresse oben.</p>
<h2>Deine Rechte</h2><p>Du kannst Auskunft, Berichtigung, Löschung und Einschränkung der Verarbeitung verlangen und der Verarbeitung widersprechen. Außerdem kannst du dich bei einer Datenschutz-Aufsichtsbehörde beschweren, in Baden-Württemberg beim Landesbeauftragten für den Datenschutz und die Informationsfreiheit.</p>
</div></section>''')
seite('404.html', 'Seite nicht gefunden', 'Diese Seite gibt es nicht.', titel('Nicht gefunden', 'Diese Seite gibt es nicht oder nicht mehr.') + '<section class="abschnitt"><div class="w"><a class="kn" href="/">Zur Startseite</a></div></section>')
print('gebaut:', sorted(f for f in os.listdir(AUS) if f.endswith('.html')))
# Für Suchmaschinen: Liste der Seiten und Erlaubnis; die Fehlerseite bleibt draußen
if not VORSCHAU and SUCHMASCHINEN:
    p404 = os.path.join(AUS, '404.html'); t = open(p404, encoding='utf-8').read()
    if 'name="robots"' not in t: open(p404, 'w', encoding='utf-8').write(t.replace('<link rel="canonical"', '<meta name="robots" content="noindex"><link rel="canonical"', 1))
    seiten = ['', 'aktuelles.html', 'spiele.html', 'mannschaften.html', 'training.html', 'kegelstueble.html', 'kontakt.html', 'impressum.html', 'datenschutz.html'] + [d + '.html' for d in TAGE_HEIM]
    open(os.path.join(AUS, 'sitemap.xml'), 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'<url><loc>{BASIS}{s}</loc></url>\n' for s in seiten) + '</urlset>\n')
    open(os.path.join(AUS, 'robots.txt'), 'w').write(f'User-agent: *\nAllow: /\nSitemap: {BASIS}sitemap.xml\n')
