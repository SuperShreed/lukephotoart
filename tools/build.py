"""Buduje site/index.html z content.json i img-meta.json.

Użycie (z katalogu repozytorium): python3 -I tools/build.py .
"""
import hashlib
import re
import html
import json
import os
import sys
from urllib.parse import quote

SITE_URL = "https://www.lukephotoart.pl/"
EMAIL = "kontakt@lukephotoart.pl"
INSTAGRAM = "https://www.instagram.com/lukephotoart/"
MAILTO = "mailto:" + EMAIL + "?subject=Zapytanie%20o%20termin"

# Numer telefonu w formacie do wyświetlania, np. "600 123 456".
# Pusty = na stronie nie ma przycisków Zadzwoń i WhatsApp.
PHONE = "509 840 648"
WHATSAPP_TEXT = "Dzień dobry, chcę zapytać o wolny termin."

# Proste ikony (własne, ogólne – nie logo żadnej firmy)
ICON_PHONE = ('<svg class="ico" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" '
              'stroke-width="2" stroke-linejoin="round"><path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a1 1 0 0 1-1 1A16 16 0 0 1 4 5a1 1 0 0 1 1-1z"/></svg>')
ICON_CHAT = ('<svg class="ico" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" '
             'stroke-width="2" stroke-linejoin="round" stroke-linecap="round"><path d="M4 5h16v11H9l-5 4z"/><path d="M8 9h8M8 12h5"/></svg>')

# Cennik: (grupa, [(pakiet, opis, min. liczba zdjęć, cena w zł)])
PRICING = [
    ("Śluby", [
        ("Ceremonia", "Ślub, życzenia, zdjęcia z rodziną i krótka sesja na miejscu. Do 3 godzin.", 60, 1200),
        ("Ślub i wesele", "Ceremonia i wesele do około 23:00, krótka sesja w dniu ślubu. Do 8 godzin.", 175, 2900),
        ("Cały dzień", "Przygotowania, ceremonia i wesele (do 12 godzin) oraz plener w innym dniu.", 250, 3900),
    ]),
    ("Chrzty", [
        ("Kościół", "Ceremonia i zdjęcia rodzinne po mszy. Około 1,5 godziny.", 30, 450),
        ("Kościół i przyjęcie", "Ceremonia, zdjęcia rodzinne i przyjęcie. Około 3 godzin.", 60, 750),
        ("Cały dzień", "Przygotowania w domu, kościół i przyjęcie. Około 4 godzin.", 80, 950),
    ]),
    ("Komunie", [
        ("Sesja komunijna", "W plenerze albo przy kościele. Około godziny.", 20, 400),
        ("Kościół i przyjęcie", "Około 3 godzin. Zdjęcia w kościele, jeśli pozwala na to parafia.", 60, 1000),
    ]),
    ("Sesje", [
        ("Sesja mini", "Para, rodzina, dziecko albo portret. Do godziny, w jednym miejscu.", 10, 300),
        ("Sesja plenerowa", "Do 2 godzin, jedno lub dwa miejsca. Także sesja narzeczeńska i wieczór panieński.", 20, 450),
    ]),
]
PRICING_INCLUDED = [
    "Prywatna galeria online z hasłem. Zdjęcia pobieracie w pełnej rozdzielczości.",
    "Dojazd do 30 km od Grodziska Mazowieckiego w cenie. Dalej ustalamy indywidualnie.",
    "Dodatkowa godzina: 200 zł.",
    "Gotowe zdjęcia w ciągu 3 tygodni, ze ślubów w ciągu 6 tygodni. Kilka zdjęć z wesela dostajecie już po tygodniu.",
]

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


def zl(amount):
    """1200 -> '1 200 zł' z twardymi spacjami."""
    return f"{amount:,}".replace(",", "\u00a0") + "\u00a0zł"


def zdjec(n):
    """Odmiana: 1 zdjęcie, 2–4 zdjęcia, 5+ zdjęć (12–14 też zdjęć)."""
    if n == 1:
        return "zdjęcie"
    if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14):
        return "zdjęcia"
    return "zdjęć"


def pricing_html():
    groups = []
    for group, items in PRICING:
        rows = "\n".join(
            f'          <li class="price"><div class="price__what"><h4>{esc(name)}</h4><p>{esc(desc)}</p></div>'
            f'<span class="price__photos">min.\u00a0{n}\u00a0{zdjec(n)}</span>'
            f'<span class="price__amount">{zl(amount)}</span></li>'
            for name, desc, n, amount in items
        )
        groups.append(f"""      <div class="prices__group">
        <h3>{esc(group)}</h3>
        <ul>
{rows}
        </ul>
      </div>""")
    included = "\n".join(f"          <li>{esc(t)}</li>" for t in PRICING_INCLUDED)
    groups.append(f"""      <div class="prices__group prices__group--incl">
        <h3>W każdym pakiecie</h3>
        <ul>
{included}
        </ul>
      </div>""")
    return "\n".join(groups)


def phone_links():
    digits = "".join(c for c in PHONE if c.isdigit())
    if len(digits) == 9:
        digits = "48" + digits
    tel = "tel:+" + digits
    wa = "https://wa.me/" + digits + "?text=" + quote(WHATSAPP_TEXT)
    return tel, wa


def ver(site_dir, rel):
    """Krótki skrót zawartości pliku – po zmianie CSS/JS przeglądarki pobiorą nową wersję."""
    with open(os.path.join(site_dir, rel), "rb") as f:
        return rel + "?v=" + hashlib.sha256(f.read()).hexdigest()[:8]


# Logo: wybrany wariant z folderu brand/ (kropka | kadr | thirds)
LOGO = "kadr"
# header – nagłówek i stopka, stacked – obrazek do udostępniania,
# icon – duże ikony (telefon), favicon – ikonka w karcie przeglądarki
LOGO_FILES = {
    "kropka": {"header": "kropka-horizontal", "stacked": "kropka-stacked",
               "icon": "kropka-mono-noring", "favicon": "kropka-mono-noring"},
    "kadr": {"header": "kadr-small", "stacked": "kadr-stacked",
             "icon": "kadr-mono", "favicon": "kadr-icon"},
    "thirds": {"header": "thirds-horizontal", "stacked": "thirds-stacked",
               "icon": "thirds-mono", "favicon": "thirds-mono"},
}


def logo_svg(site_dir, role="header"):
    """Logo jako grafika wektorowa wstawiona w stronę; kolor z CSS (currentColor + .dot)."""
    name = LOGO_FILES[LOGO][role]
    path = os.path.join(os.path.dirname(os.path.abspath(site_dir)), "brand", name + ".tpl.svg")
    raw = open(path, encoding="utf-8").read()
    raw = re.sub(r"<title>.*?</title>", "", raw)
    raw = raw.replace('<svg xmlns="http://www.w3.org/2000/svg" ', '<svg class="logo" aria-hidden="true" focusable="false" ')
    return raw.replace('fill="DOT"', 'class="dot"')


NAV = [("Śluby", "#sluby"), ("Chrzty", "#chrzty"), ("Sesje", "#sesje"), ("Cennik", None),
       ("O mnie", "#o-mnie"), ("Kontakt", "#kontakt")]


# Polska typografia: jednoliterowe słowa (a, i, o, u, w, z) nie zostają na końcu linii,
# tylko przechodzą do następnej razem z kolejnym słowem (twarda spacja).
_SIEROTKA = re.compile(r"(?<!\w)([aiouwzAIOUWZ])\s+(?=\S)")
_NIE_RUSZAC = re.compile(r"(<script\b.*?</script>|<style\b.*?</style>|<[^>]*>)", re.S | re.I)


def sierotki(html):
    """Wstawia twarde spacje po jednoliterowych słowach, tylko w tekście (nie w tagach i skryptach)."""
    parts = _NIE_RUSZAC.split(html)
    for i in range(0, len(parts), 2):
        parts[i] = _SIEROTKA.sub("\\1\u00a0", parts[i])
    return "".join(parts)


def write_page(name, *, site_dir, title, desc, url, og_title, og_desc, ld, home, current,
               main, extra, contact_text, contact_links):
    """Wspólny szablon: nagłówek, menu, treść, stopka z kontaktem."""
    nav = []
    for label, anchor in NAV:
        if anchor is None:
            attr = ' aria-current="page"' if current == "cennik" else ""
            nav.append(f'    <a href="cennik"{attr}>{label}</a>')
        elif anchor == "#kontakt":
            nav.append(f'    <a href="#kontakt">{label}</a>')
        else:
            nav.append(f'    <a href="{home}{anchor}">{label}</a>')
    if PHONE:
        tel, wa = phone_links()
        nav.append(
            '    <div class="nav__cta">\n'
            f'      <a class="btn" href="{tel}">{ICON_PHONE}Zadzwoń: {esc(PHONE)}</a>\n'
            f'      <a class="btn btn--line" href="{esc(wa)}" target="_blank" rel="noopener">{ICON_CHAT}WhatsApp</a>\n'
            '    </div>'
        )
    ld_tag = f'\n<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>' if ld else ""
    page = f"""<!DOCTYPE html>
<html lang="pl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:locale" content="pl_PL">
<meta property="og:title" content="{esc(og_title)}">
<meta property="og:description" content="{esc(og_desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE_URL}og-image.jpg">
<meta name="theme-color" content="#1e2b3c">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="icon" href="favicon.png" type="image/png" sizes="64x64">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<link rel="preload" href="assets/fonts/schibsted-grotesk-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{ver(site_dir, 'assets/style.css')}">{ld_tag}
</head>
<body>
<a class="skip" href="#tresc">Przejdź do treści</a>
<header class="top">
 <div class="top__in wrap">
  <a class="brand" href="./" aria-label="Luke Photo Art, strona główna">{logo_svg(site_dir)}</a>
  <nav class="nav" id="menu" aria-label="Menu">
{chr(10).join(nav)}
  </nav>
  <a class="btn btn--small top__cta" href="#kontakt">Sprawdź termin</a>
  <button class="menu-btn" type="button" aria-expanded="false" aria-controls="menu">
    <span class="menu-btn__bars" aria-hidden="true"><span></span><span></span><span></span></span>
    <span class="menu-btn__label">Menu</span>
  </button>
 </div>
</header>

<main id="tresc">{main}</main>

<footer class="contact" id="kontakt">
  <div class="wrap">
    <h2>Sprawdźmy, czy mam wolny termin</h2>
    <p>{esc(contact_text)}</p>
    <div class="contact__links">
      {contact_links}
    </div>
    <div class="foot">
      <a class="foot__logo" href="./" aria-label="Luke Photo Art, strona główna">{logo_svg(site_dir)}</a>
      <div class="foot__info">
        <span>© 2026 Luke Photo Art, Grodzisk Mazowiecki</span>
        <span>Strona nie używa plików cookies.</span>
      </div>
    </div>
  </div>
</footer>
{extra}
<script src="{ver(site_dir, 'assets/site.js')}" defer></script>
</body>
</html>
"""
    with open(os.path.join(site_dir, name), "w", encoding="utf-8") as f:
        f.write(sierotki(page))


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

    hero = content["hero"]
    hs = hero["slug"]
    w16, h16 = meta[hs]
    w8, h8 = round(w16 * 800 / max(w16, h16)), round(h16 * 800 / max(w16, h16))
    wb, hb_ = hero["big"]
    hero_img = (
        f'<img src="img/{hs}-1600.jpg" srcset="img/{hs}-800.jpg {w8}w, img/{hs}-1600.jpg {w16}w, img/{hs}-2048.jpg {wb}w" '
        f'sizes="(max-width: 900px) 100vw, 50vw" width="{wb}" height="{hb_}" alt="{esc(hero["alt"])}" '
        f'fetchpriority="high" decoding="async">'
    )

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

    steps_data = list(STEPS)
    if PHONE:
        steps_data[0] = ("Piszecie lub dzwonicie", steps_data[0][1].replace("Odpiszę", "Powiem"))
    steps = "\n".join(
        f'      <li><span class="n">{i}</span><h3>{esc(t)}</h3><p>{esc(d)}</p></li>'
        for i, (t, d) in enumerate(steps_data, 1)
    )

    prices_lo = min(a for _, items in PRICING for *_, a in items)
    prices_hi = max(a for _, items in PRICING for *_, a in items)

    if PHONE:
        tel, wa = phone_links()
        hero_cta = (
            f'<div class="cta">\n'
            f'        <a class="btn" href="{tel}">{ICON_PHONE}Zadzwoń: {esc(PHONE)}</a>\n'
            f'        <a class="btn btn--line" href="{esc(wa)}" target="_blank" rel="noopener">{ICON_CHAT}WhatsApp</a>\n'
            f'        <span class="cta__mail">albo napisz: <a href="{MAILTO}">{EMAIL}</a></span>\n'
            f'      </div>'
        )
        contact_text = "Zadzwońcie albo napiszcie. Podajcie datę, miejsce i rodzaj uroczystości, a powiem, czy termin jest wolny, i przygotuję wycenę."
        contact_links = (
            f'<a class="contact__big" href="{tel}">{esc(PHONE)}</a>\n'
            f'      <a class="contact__big" href="{MAILTO}">{EMAIL}</a>\n'
            f'    </div>\n'
            f'    <div class="contact__more">\n'
            f'      <a class="btn" href="{esc(wa)}" target="_blank" rel="noopener">{ICON_CHAT}Napisz na WhatsAppie</a>\n'
            f'      <a class="contact__ig" href="{INSTAGRAM}" rel="me">Instagram: @lukephotoart</a>'
        )
    else:
        hero_cta = f'<a class="btn" href="{MAILTO}">Napisz i sprawdź termin</a>'
        contact_text = "Napiszcie datę, miejsce i rodzaj uroczystości. Odpiszę z informacją o dostępności i wyceną."
        contact_links = (
            f'<a class="contact__big" href="{MAILTO}">{EMAIL}</a>\n'
            f'      <a class="contact__ig" href="{INSTAGRAM}" rel="me">Instagram: @lukephotoart</a>'
        )

    ld = {
        "@context": "https://schema.org",
        "@type": "LocalBusiness",
        "name": "Luke Photo Art",
        "description": "Fotograf ślubny i rodzinny. Reportaże ze ślubów i chrztów, sesje par, portrety i sesje dziecięce.",
        "url": SITE_URL,
        "email": EMAIL,
        "image": SITE_URL + "og-image.jpg",
        "logo": SITE_URL + "icon-512.png",
        "areaServed": "Grodzisk Mazowiecki i okolice",
        "address": {"@type": "PostalAddress", "addressLocality": "Grodzisk Mazowiecki", "addressCountry": "PL"},
        "sameAs": [INSTAGRAM],
        "priceRange": f"{prices_lo}–{prices_hi} zł",
    }
    if PHONE:
        ld["telephone"] = phone_links()[0][4:]

    common = dict(site_dir=site_dir, contact_text=contact_text, contact_links=contact_links)

    # Krótka zapowiedź cennika na stronie głównej (pełny cennik: /cennik)
    from_prices = ", ".join(
        f"{group.lower()} od {zl(min(a for *_, a in items))}" for group, items in PRICING
    )
    from_prices = from_prices[0].upper() + from_prices[1:] + "."

    main = f"""
  <section class="hero" aria-labelledby="h-hero">
    <div class="hero__text">
      <p class="hero__kicker">Fotograf ślubny i rodzinny</p>
      <h1 id="h-hero">Zdjęcia, na&nbsp;których jesteście sobą.</h1>
      <p class="hero__lead">Jestem Łukasz. Fotografuję śluby, chrzty i sesje w Grodzisku Mazowieckim i okolicach. Mniej pozowania, więcej prawdziwych chwil.</p>
      {hero_cta}
    </div>
    <div class="hero__photo">
      {hero_img}
    </div>
  </section>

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

  <section class="section wrap" id="cennik" aria-labelledby="h-cennik">
    <div class="teaser">
      <h2 id="h-cennik">Cennik</h2>
      <p>{esc(from_prices)} W każdym pakiecie galeria online i dojazd do 30&nbsp;km.</p>
      <a class="btn btn--line" href="cennik">Zobacz cały cennik</a>
    </div>
  </section>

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
"""
    lightbox = """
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
"""
    write_page(
        "index.html",
        title="Luke Photo Art – fotograf ślubny i rodzinny, Grodzisk Mazowiecki",
        desc="Fotograf ślubny i rodzinny z okolic Grodziska Mazowieckiego. Reportaże ze ślubów i chrztów, sesje par, portrety i sesje dziecięce w plenerze. Sprawdź wolny termin.",
        url=SITE_URL,
        og_title="Luke Photo Art – fotograf ślubny i rodzinny",
        og_desc="Śluby, chrzty i sesje w plenerze. Grodzisk Mazowiecki i okolice.",
        ld=ld, home="", current=None, main=main, extra=lightbox, **common,
    )

    cennik_main = f"""
  <section class="section section--first wrap" aria-labelledby="h-cennik">
    <div class="section__head">
      <h1 id="h-cennik">Cennik</h1>
      <p>Dostajecie wszystkie udane zdjęcia po obróbce. Liczba przy pakiecie to gwarantowane minimum, zwykle jest ich więcej. Ceny na start, dla terminów w 2027 roku.</p>
    </div>
    <div class="prices">
{pricing_html()}
    </div>
    <p class="prices__more">Potrzebujecie czegoś innego? <a href="#kontakt">Napiszcie</a>, przygotuję wycenę. Zdjęcia z reportaży i sesji zobaczycie na <a href="./">stronie głównej</a>.</p>
  </section>
"""
    write_page(
        "cennik.html",
        title="Cennik – Luke Photo Art, fotograf w Grodzisku Mazowieckim",
        desc="Ceny reportaży ze ślubów, chrztów i komunii oraz sesji plenerowych. Liczba zdjęć w pakietach, dojazd i czas oddania zdjęć.",
        url=SITE_URL + "cennik",
        og_title="Cennik – Luke Photo Art",
        og_desc=from_prices,
        ld=None, home="./", current="cennik", main=cennik_main, extra="", **common,
    )
    print("index.html i cennik.html zapisane,", sum(len(s["photos"]) for s in content["sections"]), "zdjęć")


if __name__ == "__main__":
    build(sys.argv[1])
