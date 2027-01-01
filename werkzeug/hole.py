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
d.pop('stand', None)   # sonst würde jede Stunde eine Änderung gespeichert
open('stand.json', 'w').write(json.dumps(d, ensure_ascii=False, indent=1, sort_keys=True) + '\n')
print(f"{len(d['spiele'])} Spiele, {len(d['tabellen'])} Tabellen, {len(d['news'])} Nachrichten")
