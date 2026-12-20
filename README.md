# lukephotoart.pl

Strona fotografa Luke Photo Art. Statyczna strona (HTML, CSS, trochę JS), bez cookies i bez zewnętrznych skryptów. Fonty są trzymane lokalnie.

## Co gdzie jest

- `site/` – to, co jest publikowane (katalog wyjściowy dla Cloudflare Pages)
  - `index.html` – generowany, nie edytuj ręcznie
  - `assets/style.css`, `assets/site.js`, `assets/fonts/`
  - `img/` – zdjęcia w dwóch rozmiarach: `<slug>-800.jpg` i `<slug>-1600.jpg`
- `content.json` – kolejność zdjęć w galeriach, pasek zdjęć na górze i opisy (alt)
- `img-meta.json` – wymiary zdjęć (aktualizuje `tools/prepare_images.py`)
- `tools/build.py` – buduje `site/index.html`; na górze pliku są teksty sekcji, cennik (`PRICING`, `PRICING_INCLUDED`) i numer telefonu (`PHONE`; pusty = bez przycisków Zadzwoń i WhatsApp)
- `tools/prepare_images.py` – zmniejsza zdjęcia i usuwa z nich metadane (EXIF, GPS)

## Jak dodać zdjęcia

1. Przygotuj mapę `{"slug": "ścieżka/do/zdjęcia.jpg"}` poza repozytorium (nazwy plików źródłowych mogą zawierać imiona klientów).
2. `python3 -I tools/prepare_images.py <katalog_ze_zdjęciami> <mapa.json> .`
3. Dopisz slug i opis do odpowiedniej sekcji w `content.json`.
4. `python3 -I tools/build.py .`
5. Commit i push na `main`. Cloudflare Pages opublikuje zmiany automatycznie.

Na stronę trafiają tylko zdjęcia, na których publikację osoby na zdjęciach wyraziły zgodę.
