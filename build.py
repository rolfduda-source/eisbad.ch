"""Baut eisbad.ch nach docs/ (GitHub Pages: Branch main, Ordner /docs).

Jede Seite in src/pages/*.html beginnt mit einem Kommentar mit JSON-Daten:
<!--{"path": "/firmenevents/", "title": "...", "description": "..."}-->
Optional: "robots": "noindex,follow", "ogtype": "article", "jsonld": [...],
          "ogimage": {"src": "team-schnee.jpg", "w": 1920, "h": 1173}  (Bild aus assets/img/ fürs Teilen)

Fotos: Liegen in src/static/assets/img/webp/ Varianten (tools/webp.py), wird jedes
<img> auf ein solches Foto automatisch in <picture> mit WebP-Quellen verpackt.

Aufruf: python build.py            (Vorschau unter github.io, ohne eigene Domain)
        python build.py --domain   (mit CNAME eisbad.ch, erst nach der DNS-Umstellung)
"""
import hashlib, json, re, shutil, subprocess, sys
from pathlib import Path

BASE = "https://eisbad.ch"
ROOT = Path(__file__).parent
SRC, OUT = ROOT / "src", ROOT / "docs"

FAVICON = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 40 40"><rect width="40" height="40" rx="8" fill="#0D4559"/>'
           '<circle cx="20" cy="20" r="15" fill="none" stroke="#F7FAFB" stroke-width="2.5"/>'
           '<path d="M7 22c3.5-2.6 7-2.6 10.5 0s7 2.6 10.5 0 5-2 6-1.2" fill="none" stroke="#F7FAFB" stroke-width="2.5" stroke-linecap="round"/>'
           '<circle cx="20" cy="14" r="3.4" fill="#F7FAFB"/></svg>')

OG_DEFAULT = {"src": "og-eisbad.jpg", "w": 1200, "h": 630}
WEBP = SRC / "static" / "assets" / "img" / "webp"
IMG_RE = re.compile(r'<img\b[^>]*\bsrc="([^"]*?)assets/img/([^"/]+)\.(?:jpe?g|png)"[^>]*>')


def webp_widths(stem):
    return sorted(int(p.stem.rsplit("-", 1)[1]) for p in WEBP.glob(f"{stem}-*.webp")
                  if p.stem.rsplit("-", 1)[1].isdigit() and p.stem.rsplit("-", 1)[0] == stem)


def picture(html, missing):
    """<img> auf ein Foto mit WebP-Varianten -> <picture> mit WebP-Quelle, JPEG bleibt Rückfall."""
    def wrap(m):
        tag, root, stem = m.group(0), m.group(1), m.group(2)
        widths = webp_widths(stem)
        if not widths:
            missing.add(stem)
            return tag
        sizes = re.search(r'\bsizes="([^"]*)"', tag)
        srcset = ", ".join(f"{root}assets/img/webp/{stem}-{w}.webp {w}w" for w in widths)
        return (f'<picture><source type="image/webp" srcset="{srcset}" sizes="{sizes.group(1) if sizes else "100vw"}">'
                f"{tag}</picture>")
    return IMG_RE.sub(wrap, html)


def lastmod(page):
    """Letzte Änderung der Quelldatei: heute, wenn sie ungespeicherte Änderungen hat, sonst laut git."""
    try:
        git = lambda *a: subprocess.run(["git", *a, "--", str(page)], cwd=ROOT, capture_output=True,
                                        text=True, timeout=10).stdout.strip()
        if git("status", "--porcelain"):
            import datetime
            return datetime.date.today().isoformat()
        return git("log", "-1", "--format=%cs") or None
    except Exception:
        return None


def main():
    if OUT.exists():
        shutil.rmtree(OUT, ignore_errors=True)  # Windows: ein offener Ordner darf stehen bleiben
    shutil.copytree(SRC / "static", OUT, dirs_exist_ok=True)

    # Stylesheets: In src/ importiert site.css fonts.css, tokens.css und base.css (Hallmark-Aufbau).
    # Ausgeliefert wird eine einzige Datei, damit der Browser nicht zweimal nachladen muss.
    css = "\n".join((SRC / n).read_text("utf-8") for n in ["fonts.css", "tokens.css", "base.css"])
    css += "\n" + re.sub(r'^@import url\("\./(?:fonts|tokens|base)\.css"\);\s*$', "", (SRC / "site.css").read_text("utf-8"), flags=re.M)
    if "@import" in css:
        raise SystemExit("site.css: unerwarteter @import, bitte build.py anpassen")
    (OUT / "assets" / "site.css").write_text(css, "utf-8")
    cssv = hashlib.sha1(css.encode()).hexdigest()[:8]
    (OUT / "assets/favicon.svg").write_text(FAVICON, "utf-8")

    layout = (SRC / "layout.html").read_text("utf-8")
    partials = {p.stem: p.read_text("utf-8") for p in (SRC / "partials").glob("*.html")}
    sitemap, missing = [], set()

    for page in sorted((SRC / "pages").glob("*.html")):
        raw = page.read_text("utf-8")
        m = re.match(r"\s*<!--(\{.*?\})-->\s*", raw, re.S)
        if not m:
            raise SystemExit(f"{page.name}: JSON-Kopf fehlt")
        meta, content = json.loads(m.group(1)), raw[m.end():]
        path = meta["path"]
        if path.endswith(".html"):  # 404.html: liegt im Wurzelordner, wird auf jeder Tiefe ausgeliefert
            target, root = OUT / path.lstrip("/"), ("/" if "--domain" in sys.argv else "/eisbad.ch/")
        else:
            target = OUT / path.strip("/") / "index.html"
            root = "../" * len([p for p in path.strip("/").split("/") if p]) or "./"
        for name, html in partials.items():
            content = content.replace("{{%s}}" % name, html)
        # «Mehr Wissen» verlinkt nicht auf den Artikel, in dem es steht
        content = re.sub(r'\s*<li><a href="\{\{root\}\}%s">.*?</li>' % re.escape(path.lstrip("/")), "", content)
        jsonld = "\n".join('<script type="application/ld+json">%s</script>' % json.dumps(j, ensure_ascii=False)
                           for j in meta.get("jsonld", []))
        robots = meta.get("robots", "index,follow")
        og = meta.get("ogimage", OG_DEFAULT)
        if not (SRC / "static" / "assets" / "img" / og["src"]).exists():
            raise SystemExit(f"{page.name}: ogimage {og['src']} fehlt")
        html = layout
        for k, v in {"content": content, "jsonld": jsonld, "title": meta["title"],
                     "description": meta["description"], "canonical": BASE + path,
                     "robots": robots, "ogtype": meta.get("ogtype", "website"), "cssv": cssv,
                     "ogimage": f"{BASE}/assets/img/{og['src']}", "ogw": str(og["w"]), "ogh": str(og["h"])}.items():
            html = html.replace("{{%s}}" % k, v)
        html = html.replace("{{root}}", root)
        if "{{" in html:
            raise SystemExit(f"{page.name}: offener Platzhalter {re.search(r'{{\w+}}', html).group(0)}")
        html = picture(html, missing)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(html, "utf-8")
        if robots.startswith("index"):
            mod = lastmod(page)
            sitemap.append(f"<url><loc>{BASE + path}</loc>" + (f"<lastmod>{mod}</lastmod>" if mod else "") + "</url>")
        print("ok", path)
    if missing:
        print("Hinweis: ohne WebP-Varianten (python tools/webp.py ausführen):", ", ".join(sorted(missing)))

    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                     + "\n".join(sitemap) + "\n</urlset>\n", "utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n", "utf-8")
    (OUT / ".nojekyll").write_text("", "utf-8")
    if "--domain" in sys.argv:
        (OUT / "CNAME").write_text("eisbad.ch\n", "utf-8")


if __name__ == "__main__":
    main()
