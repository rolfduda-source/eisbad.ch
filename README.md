# eisbad.ch

Website für Eisbaden mit Rolf Duda (PEAKWOLF): Cold & Breath Retreat, Eisbaden als Teamevent, Wissensartikel.

## Aufbau

- `src/pages/*.html`: Inhalte der Seiten. Oben steht ein JSON-Kopf mit Pfad, Titel und Beschreibung.
- `src/layout.html`: Kopf, Navigation und Fusszeile für alle Seiten.
- `src/partials/`: wiederverwendete Blöcke (Anfrageformular, Autorbox, Call-to-Action).
- `src/site.css`: Gestaltung (Hallmark-Theme «Piste» in Peakwolf-Petrol). Farben, Schriften und Abstände stehen in `src/tokens.css`, Grundregeln in `src/base.css`, Schriften in `src/fonts.css`.
- `src/static/`: Bilder, Schriften, Icons.
- `docs/`: fertige Website, wird von GitHub Pages ausgeliefert. Nicht von Hand bearbeiten.

## Ändern und veröffentlichen

```sh
python build.py --domain   # baut docs/ neu (mit CNAME eisbad.ch), immer mit --domain
git add -A && git commit -m "Text angepasst" && git push
```

Ohne `--domain` entsteht keine CNAME-Datei; das ist nur für die Vorschau unter github.io gedacht.

## Formular

Das Anfrageformular schickt über Web3Forms an info@peakwolf.ch (Formular «eisbad.ch Teamevent-Anfragen» im Web3Forms-Konto von info@peakwolf.ch). Der Access Key steht in `src/partials/form.html`; er ist öffentlich und kein Geheimnis. Nach dem Absenden leitet Web3Forms auf /danke/ weiter (im Gratis-Plan nur auf dieselbe Domain).

## Saisonales

Der Gutschein-Hinweis oben (in `src/layout.html`, Kommentar «Weihnachts-Hinweis») im Januar 2027 entfernen. Nach dem Retreat am 14.02.2027 Termin und Event-Daten in `src/pages/index.html` aktualisieren.
