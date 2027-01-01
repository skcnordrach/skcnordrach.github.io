# Homepage des SKC Nordrach

Öffentliche Homepage des Sport-Kegel-Club Nordrach e. V. Die Seite besteht nur aus fertigen Dateien, es gibt keine Datenbank und keine Anmeldung.

## Ändern

Die HTML-Seiten werden erzeugt, bitte nicht von Hand bearbeiten:

```
cd werkzeug
python3 bau.py ..
```

- `werkzeug/hole.py`: holt den aktuellen Stand aus der Vereins-App nach `werkzeug/stand.json`. Das erledigt einmal je Stunde `.github/workflows/kopie.yml`.
- `werkzeug/daten.py`: fester Stand als Ersatz, falls `stand.json` fehlt. Beides enthält nur, was öffentlich sein darf, keine Namen einzelner Spieler.
- `werkzeug/bau.py`: Aufbau und Texte aller Seiten.
- `site.css`: Gestaltung (`werkzeug/a_basis.css` und `werkzeug/neu.css` zusammen).
- `werkzeug/shot.js` und `werkzeug/klick.js`: Prüfungen mit Playwright.

Solange `SUCHMASCHINEN = False` in `bau.py` steht, bitten die Seiten Suchmaschinen, sie nicht aufzunehmen.
