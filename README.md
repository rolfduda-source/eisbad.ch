# eisbad.ch

Website für Eisbaden mit Rolf Duda (PEAKWOLF): Cold & Breath Retreat, Eisbaden als Teamevent, Wissensartikel.

## Aufbau

- `src/pages/*.html`: Inhalte der Seiten. Oben steht ein JSON-Kopf mit Pfad, Titel und Beschreibung.
- `src/layout.html`: Kopf, Navigation und Fusszeile für alle Seiten.
- `src/partials/`: wiederverwendete Blöcke (Anfrageformular, Autorbox, Call-to-Action).
- `src/site.css`: Gestaltung (Hallmark-Theme «Piste» in Peakwolf-Petrol). Farben, Schriften und Abstände stehen in `src/tokens.css`, Grundregeln in `src/base.css`, Schriften in `src/fonts.css`.
- `src/static/`: Bilder, Schriften, Icons. Fotos zusätzlich als WebP in `src/static/assets/img/webp/` (siehe «Fotos»).
- `docs/`: fertige Website, wird von GitHub Pages ausgeliefert. Nicht von Hand bearbeiten.

## Ändern und veröffentlichen

```sh
python build.py --domain   # baut docs/ neu (mit CNAME eisbad.ch), immer mit --domain
git add -A && git commit -m "Text angepasst" && git push
```

Ohne `--domain` entsteht keine CNAME-Datei; das ist nur für die Vorschau unter github.io gedacht.

## Fotos

Neue oder geänderte Fotos nach `src/static/assets/img/` legen und danach WebP-Varianten erzeugen
(braucht Pillow, z. B. die Python-Umgebung von claude-seo):

```sh
python tools/webp.py   # erzeugt fehlende Varianten mit 640, 1280 und 1920 px
```

`build.py` verpackt jedes `<img>` auf ein Foto mit Varianten automatisch in `<picture>` mit WebP-Quellen.
Fotos ohne Varianten bleiben JPEG; der Build nennt sie mit einem Hinweis.

## SEO

- Titel unter 60 Zeichen, Beschreibung unter 160. Beides steht im JSON-Kopf der Seite.
- Eigenes Vorschaubild für Social Media: `"ogimage": {"src": "team-schnee.jpg", "w": 1920, "h": 1173}` im JSON-Kopf.
  Ohne Angabe gilt `og-eisbad.jpg`.
- Strukturierte Daten verwenden die IDs von peakwolf.ch: `https://www.peakwolf.ch/#organization` (PEAKWOLF)
  und `https://www.peakwolf.ch/#rolf-duda` (Rolf). Das Retreat-Event steht nur auf `/retreat/`.
- Rolf ist kein Wim Hof Instructor und bietet keine Wim-Hof-Kurse an. Das nirgends so schreiben.

## Formular

Das Anfrageformular schickt über Web3Forms an info@peakwolf.ch (Formular «eisbad.ch Teamevent-Anfragen» im Web3Forms-Konto von info@peakwolf.ch). Der Access Key steht in `src/partials/form.html`; er ist öffentlich und kein Geheimnis. Nach dem Absenden leitet Web3Forms auf /danke/ weiter (im Gratis-Plan nur auf dieselbe Domain).

## Saisonales

Der Gutschein-Hinweis oben (in `src/layout.html`, Kommentar «Weihnachts-Hinweis») im Januar 2027 entfernen. Nach dem Retreat am 14.02.2027 Termin und Event-Daten in `src/pages/retreat.html` (JSON-Kopf) und die Termine auf der Startseite aktualisieren.
