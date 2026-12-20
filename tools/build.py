"""Buduje site/index.html z content.json i img-meta.json.

Użycie (z katalogu repozytorium): python3 -I tools/build.py .
"""
import html
import json
import os
import sys

SITE_URL = "https://www.lukephotoart.pl/"
EMAIL = "kontakt@lukephotoart.pl"
INSTAGRAM = "https://www.instagram.com/lukephotoart/"
MAILTO = "mailto:" + EMAIL + "?subject=Zapytanie%20o%20termin"

TEXTS = {
    "sluby": "Reportaż od przygotowań, przez ceremonię, po wesele. Jeśli chcecie, robimy też krótki plener tylko we dwoje. Najbardziej lubię to, co dzieje się naprawdę: wzruszenie przy przysiędze, śmiech gości, płatki róż w powietrzu.",
    "chrzty": "Ceremonia w kościele, rodzina i drobne chwile pomiędzy. Zdjęcia, do których wrócicie, kiedy maluch będzie już duży.",
    "sesje": "Sesje dla par, portrety, sesje dziecięce i wieczory panieńskie. Spotykamy się w parku, w polu albo u Was w ogrodzie, chwilę rozmawiamy i łapiemy dobre światło.",
}

STEPS = [
    ("Piszecie do mnie", "Podajcie datę, miejsce i rodzaj uroczystości. Odpiszę, czy termin jest wolny."),
    ("Ustalamy szczegóły", "Rozmawiamy o planie dnia, miejscach na zdjęcia i o tym, na czym Wam zależy."),
    ("Dzień zdjęć", "Jestem z Wami przez cały ustalony czas i fotografuję bez pośpiechu."),
    ("Gotowe zdjęcia", "Dostajecie starannie obrobione zdjęcia w wysokiej rozdzielczości, w jednym spójnym stylu."),
]


def esc(s):
    return html.escape(s, quote=True)


def img_tag(slug, alt, meta, sizes, lazy=True):
    w, h = meta[slug]
    loading = ' loading="lazy"' if lazy else ""
    return (
        f'<img src="img/{slug}-800.jpg" srcset="img/{slug}-800.jpg 800w, img/{slug}-1600.jpg 1600w" '
        f'sizes="{sizes}" width="{w}" height="{h}" alt="{esc(alt)}" decoding="async"{loading}>'
    )


def build(repo_dir):
    content = json.load(open(os.path.join(repo_dir, "content.json"), encoding="utf-8"))
    meta = json.load(open(os.path.join(repo_dir, "img-meta.json")))
    site_dir = os.path.join(repo_dir, "site")
    alts = {slug: alt for s in content["sections"] for slug, alt in s["photos"]}

    strip = []
    for i, slug in enumerate(content["strip"]):
        w, h = meta[slug]
        vw = round(62 * w / h)
        strip.append(img_tag(slug, alts[slug], meta, f"(max-width: 560px) {round(58 * w / h)}vh, {vw}vh", lazy=i > 2))

    sections = []
    for s in content["sections"]:
        buttons = "\n".join(
            f'      <button type="button" data-full="img/{slug}-1600.jpg" aria-label="Powiększ: {esc(alt)}">'
            f'{img_tag(slug, alt, meta, "(max-width: 560px) 50vw, (max-width: 1100px) 50vw, 33vw")}</button>'
            for slug, alt in s["photos"]
        )
        sections.append(f"""
  <section class="section wrap" id="{s['id']}" aria-labelledby="h-{s['id']}">
    <div class="section__head">
      <h2 id="h-{s['id']}">{esc(s['title'])}</h2>
      <p>{esc(TEXTS[s['id']])}</p>
    </div>
    <div class="gallery">
{buttons}
    </div>
  </section>""")

    steps = "\n".join(
        f'      <li><span class="n">{i}</span><h3>{esc(t)}</h3><p>{esc(d)}</p></li>'
        for i, (t, d) in enumerate(STEPS, 1)
    )

    ld = {
        "@context": "https://schema.org",
        "@type": "LocalBusiness",
        "name": "Luke Photo Art",
        "description": "Fotograf ślubny i rodzinny. Reportaże ze ślubów i chrztów, sesje par, portrety i sesje dziecięce.",
        "url": SITE_URL,
        "email": EMAIL,
        "image": SITE_URL + "og-image.jpg",
        "areaServed": "Grodzisk Mazowiecki i okolice",
        "address": {"@type": "PostalAddress", "addressLocality": "Grodzisk Mazowiecki", "addressCountry": "PL"},
        "sameAs": [INSTAGRAM],
    }

    page = f"""<!DOCTYPE html>
<html lang="pl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Luke Photo Art – fotograf ślubny i rodzinny, Grodzisk Mazowiecki</title>
<meta name="description" content="Fotograf ślubny i rodzinny z okolic Grodziska Mazowieckiego. Reportaże ze ślubów i chrztów, sesje par, portrety i sesje dziecięce w plenerze. Sprawdź wolny termin.">
<link rel="canonical" href="{SITE_URL}">
<meta property="og:type" content="website">
<meta property="og:locale" content="pl_PL">
<meta property="og:title" content="Luke Photo Art – fotograf ślubny i rodzinny">
<meta property="og:description" content="Śluby, chrzty i sesje w plenerze. Grodzisk Mazowiecki i okolice.">
<meta property="og:url" content="{SITE_URL}">
<meta property="og:image" content="{SITE_URL}og-image.jpg">
<meta name="theme-color" content="#2e4234">
<link rel="icon" href="favicon.png" type="image/png">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<link rel="preload" href="assets/fonts/young-serif-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="assets/style.css">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body>
<a class="skip" href="#tresc">Przejdź do treści</a>
<header class="top wrap">
  <a class="brand" href="./">Luke Photo Art</a>
  <nav class="nav" aria-label="Menu">
    <a href="#sluby">Śluby</a>
    <a href="#chrzty">Chrzty</a>
    <a href="#sesje">Sesje</a>
    <a href="#o-mnie">O mnie</a>
    <a href="#kontakt">Kontakt</a>
  </nav>
  <a class="btn btn--small" href="#kontakt">Sprawdź termin</a>
</header>

<main id="tresc">
  <div class="hero wrap">
    <h1>Zdjęcia, na których jesteście sobą.</h1>
    <div class="hero__side">
      <p>Jestem Łukasz. Fotografuję śluby, chrzty i sesje w Grodzisku Mazowieckim i okolicach. Mniej pozowania, więcej prawdziwych chwil.</p>
      <a class="btn" href="{MAILTO}">Napisz i sprawdź termin</a>
    </div>
  </div>

  <div class="strip" aria-label="Wybrane zdjęcia">
    <div class="strip__track" tabindex="0">
      {chr(10).join('      ' + s for s in strip).strip()}
    </div>
    <div class="strip__nav">
      <button class="round" type="button" data-strip="prev" aria-label="Poprzednie zdjęcia">&#8249;</button>
      <button class="round" type="button" data-strip="next" aria-label="Następne zdjęcia">&#8250;</button>
    </div>
  </div>
{''.join(sections)}

  <section class="section wrap" id="jak" aria-labelledby="h-jak">
    <div class="section__head">
      <h2 id="h-jak">Jak to wygląda</h2>
    </div>
    <ol class="steps">
{steps}
    </ol>
  </section>

  <section class="section wrap" id="o-mnie" aria-labelledby="h-o-mnie">
    <div class="about">
      <h2 id="h-o-mnie">Cześć, jestem Łukasz</h2>
      <div class="about__text">
        <p>Mieszkam pod Grodziskiem Mazowieckim i najchętniej fotografuję ludzi w plenerze, przy naturalnym świetle.</p>
        <p>Zlecenia przyjmuję w weekendy, więc każde wydarzenie dostaje moją pełną uwagę. Każde zdjęcie obrabiam ręcznie, w jednym ciepłym stylu, który widzicie na tej stronie.</p>
        <p>Zdjęcia na tej stronie publikuję za zgodą osób, które na nich widać.</p>
      </div>
    </div>
  </section>
</main>

<footer class="contact" id="kontakt">
  <div class="wrap">
    <h2>Sprawdźmy, czy mam wolny termin</h2>
    <p>Napiszcie datę, miejsce i rodzaj uroczystości. Odpiszę z informacją o dostępności i wyceną.</p>
    <div class="contact__links">
      <a class="contact__mail" href="{MAILTO}">{EMAIL}</a>
      <a class="contact__ig" href="{INSTAGRAM}" rel="me">Instagram: @lukephotoart</a>
    </div>
    <div class="foot">
      <span>© 2026 Luke Photo Art, Grodzisk Mazowiecki</span>
      <span>Strona nie używa plików cookies.</span>
    </div>
  </div>
</footer>

<dialog class="lightbox" aria-label="Podgląd zdjęcia">
  <div class="lightbox__bar">
    <span class="lightbox__count"></span>
    <button class="round lightbox__close" type="button">Zamknij</button>
  </div>
  <div class="lightbox__stage">
    <img alt="">
    <button class="round lightbox__prev" type="button" aria-label="Poprzednie zdjęcie">&#8249;</button>
    <button class="round lightbox__next" type="button" aria-label="Następne zdjęcie">&#8250;</button>
  </div>
  <p class="lightbox__caption"></p>
</dialog>

<script src="assets/site.js" defer></script>
</body>
</html>
"""
    open(os.path.join(site_dir, "index.html"), "w", encoding="utf-8").write(page)
    print("index.html written,", sum(len(s["photos"]) for s in content["sections"]), "photos")


if __name__ == "__main__":
    build(sys.argv[1])
