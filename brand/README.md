# Logo Luke Photo Art

Pliki logo jako grafika wektorowa (litery zamienione na kształty, więc nie potrzeba żadnej czcionki).

- `*.svg` – gotowe pliki z czerwoną kropką (#A62C34)
- `*.tpl.svg` – szablony: kropka ma `fill="DOT"`, reszta `currentColor` (kolor ustawia strona)

Warianty:
- `kropka-*` – „Luke.” (Instrument Serif Italic) z kropką i PHOTO ART (Schibsted Grotesk)
- `kadr-*` – imię w narożnikach wizjera, kropka jak lampka nagrywania
- `thirds-*` – narożniki wizjera i kropka w punkcie trójpodziału, napis Schibsted Grotesk

Na stronie używany jest wariant ustawiony w `tools/build.py` (`LOGO = "kropka"`).

`src/` – generator (fontTools + HarfBuzz). Kroje są na licencji SIL Open Font License.
