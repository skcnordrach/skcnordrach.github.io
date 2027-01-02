#!/usr/bin/env python3
# Holt den Stand für die Homepage aus der Vereins-App und schreibt ihn nach stand.json.
# Adresse und öffentlicher Schlüssel der Datenbank stehen nicht hier, sondern werden aus der App gelesen
# (js/config.js, dort ohnehin öffentlich). Abgefragt wird nur homepage_daten(): freigegebene Nachrichten,
# Spieltermine, Mannschaftsergebnisse und Tabellen.
import json, re, sys, urllib.request
APP = 'https://skc-nordrach.github.io/js/config.js'
def hole(url, daten=None, kopf={}):
    r = urllib.request.Request(url, data=daten, headers={'User-Agent': 'homepage-kopie', **kopf})
    with urllib.request.urlopen(r, timeout=30) as a: return a.read().decode('utf-8')
cfg = hole(APP)
url = re.search(r"SUPABASE_URL = '(https://[a-z0-9]+\.supabase\.co)'", cfg)
key = re.search(r"SUPABASE_ANON_KEY = '([\w.-]+)'", cfg)
if not url or not key: sys.exit('Adresse oder Schlüssel nicht in der App gefunden, nichts geändert.')
d = json.loads(hole(url.group(1) + '/rest/v1/rpc/homepage_daten', b'{}',
                    {'apikey': key.group(1), 'Authorization': 'Bearer ' + key.group(1), 'Content-Type': 'application/json'}))
# Nur übernehmen, wenn die Antwort vollständig aussieht. Sonst bleibt der letzte Stand stehen.
if not isinstance(d, dict) or len(d.get('spiele') or []) < 10 or len(d.get('tabellen') or []) < 1 or not isinstance(d.get('news'), list):
    sys.exit('Antwort unvollständig, nichts geändert.')
# Fotos zu freigegebenen Nachrichten: einmal holen und bei der Seite ablegen, Besucher laden sie dann von hier.
# Anonym ist nur das Foto einer Nachricht abrufbar, die für die Homepage freigegeben ist.
import os
ORDNER = os.path.join('..', 'bild', 'news'); os.makedirs(ORDNER, exist_ok=True)
gebraucht = set()
for n in d['news']:
    f = n.get('foto')
    if not f or not re.fullmatch(r'[0-9a-f-]{36}\.jpg', f): n['foto'] = None; continue
    ziel = os.path.join(ORDNER, f)
    if not os.path.exists(ziel):
        try:
            r = urllib.request.Request(url.group(1) + '/storage/v1/object/news-fotos/' + f, headers={'User-Agent': 'homepage-kopie', 'apikey': key.group(1), 'Authorization': 'Bearer ' + key.group(1)})
            with urllib.request.urlopen(r, timeout=30) as a: bild = a.read(700_001)
            if len(bild) > 700_000 or bild[:3] != b'\xff\xd8\xff': raise ValueError('kein JPEG oder zu groß')
            open(ziel, 'wb').write(bild)
        except Exception as x:
            print('Foto nicht geholt:', f, x); n['foto'] = None; continue
    gebraucht.add(f)
for f in os.listdir(ORDNER):
    if f not in gebraucht: os.remove(os.path.join(ORDNER, f))
# Kegelstüble: Speisekarte und Fotos genauso einmal holen (anonym abrufbar ist nur, was dort eingetragen ist)
ks = d.get('kegelstueble')
if isinstance(ks, dict):
    ORDNER = os.path.join('..', 'bild', 'kegelstueble'); os.makedirs(ORDNER, exist_ok=True)
    gebraucht = set()
    for art in ('karte', 'fotos'):
        da = []
        for f in (ks.get(art) or [])[:6]:
            if not isinstance(f, str) or not re.fullmatch(r'[0-9a-f-]{36}\.jpg', f): continue
            ziel = os.path.join(ORDNER, f)
            if not os.path.exists(ziel):
                try:
                    r = urllib.request.Request(url.group(1) + '/storage/v1/object/kegelstueble/' + f, headers={'User-Agent': 'homepage-kopie', 'apikey': key.group(1), 'Authorization': 'Bearer ' + key.group(1)})
                    with urllib.request.urlopen(r, timeout=30) as a: bild = a.read(700_001)
                    if len(bild) > 700_000 or bild[:3] != b'\xff\xd8\xff': raise ValueError('kein JPEG oder zu groß')
                    open(ziel, 'wb').write(bild)
                except Exception as x:
                    print('Bild nicht geholt:', f, x); continue
            da.append(f); gebraucht.add(f)
        ks[art] = da
    # Speisekarte als PDF (höchstens eine Datei bis 2 MB)
    f = ks.get('karte_pdf'); ks['karte_pdf'] = None
    if isinstance(f, str) and re.fullmatch(r'[0-9a-f-]{36}\.pdf', f):
        ziel = os.path.join(ORDNER, f)
        try:
            if not os.path.exists(ziel):
                r = urllib.request.Request(url.group(1) + '/storage/v1/object/kegelstueble/' + f, headers={'User-Agent': 'homepage-kopie', 'apikey': key.group(1), 'Authorization': 'Bearer ' + key.group(1)})
                with urllib.request.urlopen(r, timeout=30) as a: datei = a.read(2_200_001)
                if len(datei) > 2_200_000 or datei[:5] != b'%PDF-': raise ValueError('kein PDF oder zu groß')
                open(ziel, 'wb').write(datei)
            ks['karte_pdf'] = f; gebraucht.add(f)
        except Exception as x: print('PDF nicht geholt:', f, x)
    for f in os.listdir(ORDNER):
        if f not in gebraucht: os.remove(os.path.join(ORDNER, f))
else: d.pop('kegelstueble', None)
d.pop('stand', None)   # sonst würde jede Stunde eine Änderung gespeichert
open('stand.json', 'w').write(json.dumps(d, ensure_ascii=False, indent=1, sort_keys=True) + '\n')
print(f"{len(d['spiele'])} Spiele, {len(d['tabellen'])} Tabellen, {len(d['news'])} Nachrichten")
