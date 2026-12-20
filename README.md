# lukephotoart.pl

Strona fotografa Luke Photo Art. Statyczna strona (HTML, CSS, trochę JS), bez cookies i bez zewnętrznych skryptów. Fonty są trzymane lokalnie.

## Co gdzie jest

- `site/` – to, co jest publikowane (katalog wyjściowy dla Cloudflare Pages)
  - `index.html` – generowany, nie edytuj ręcznie
  - `assets/style.css`, `assets/site.js`, `assets/fonts/`
  - `img/` – zdjęcia w dwóch rozmiarach: `<slug>-800.jpg` i `<slug>-1600.jpg`
- `content.json` – duże zdjęcie u góry strony (`hero`, z dodatkową wersją `<slug>-2048.jpg`), kolejność zdjęć w galeriach, pasek zdjęć i opisy (alt)
- `img-meta.json` – wymiary zdjęć (aktualizuje `tools/prepare_images.py`)
- `tools/build.py` – buduje `site/index.html`; na górze pliku są teksty sekcji, cennik (`PRICING`, `PRICING_INCLUDED`) i numer telefonu (`PHONE`; pusty = bez przycisków Zadzwoń i WhatsApp)
- `tools/prepare_images.py` – zmniejsza zdjęcia i usuwa z nich metadane (EXIF, GPS)
- `brand/` – logo jako pliki SVG (trzy warianty, opis w `brand/README.md`); wariant na stronie ustawia `LOGO` w `tools/build.py`
- `tools/make_icons.py` – ikony strony (`favicon.svg`, `favicon.png`, `apple-touch-icon.png`, `icon-512.png`) i obrazek do udostępniania `og-image.jpg` z wybranego logo

Kolory: kamień `#eceae5`, granat `#1e2b3c`, mglisty błękit `#8ea3b5`, czerwona kropka z logo `#a62c34`. Krój: Schibsted Grotesk.

## Jak dodać zdjęcia

1. Przygotuj mapę `{"slug": "ścieżka/do/zdjęcia.jpg"}` poza repozytorium (nazwy plików źródłowych mogą zawierać imiona klientów).
2. `python3 -I tools/prepare_images.py <katalog_ze_zdjęciami> <mapa.json> .`
3. Dopisz slug i opis do odpowiedniej sekcji w `content.json`.
4. `python3 -I tools/build.py .`
5. Commit i push na `main`. Cloudflare Pages opublikuje zmiany automatycznie.

Na stronę trafiają tylko zdjęcia, na których publikację osoby na zdjęciach wyraziły zgodę.
