"""Ikony strony i obrazek do udostępniania (og-image) z plików logo w brand/.

Użycie: python3 -I tools/make_icons.py .   (wymaga Playwright + Chrome)
"""
import asyncio
import os
import re
import sys

from PIL import Image
from playwright.async_api import async_playwright

repo = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else ".")
site = os.path.join(repo, "site")
NAVY, LIGHT, STONE, MUTED = "#1e2b3c", "#fbfaf8", "#eceae5", "#586473"
DOT_LIGHT_BG, DOT_DARK_BG = "#a62c34", "#cc4a52"


def inner(name, color, dot):
    raw = open(os.path.join(repo, "brand", name + ".tpl.svg"), encoding="utf-8").read()
    raw = re.sub(r"<title>.*?</title>", "", raw)
    vb = re.search(r'viewBox="([^"]+)"', raw).group(1)
    body = re.search(r"<svg[^>]*>(.*)</svg>", raw, re.S).group(1)
    body = body.replace("currentColor", color).replace('"DOT"', f'"{dot}"')
    return vb, body


def tile_svg(mono, radius_ratio, inset_ratio=0.17):
    vb, body = inner(mono, LIGHT, DOT_DARK_BG)
    s = 512
    i = s * inset_ratio
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {s} {s}">'
            f'<rect width="{s}" height="{s}" rx="{s * radius_ratio:.0f}" fill="{NAVY}"/>'
            f'<svg x="{i:.0f}" y="{i:.0f}" width="{s - 2 * i:.0f}" height="{s - 2 * i:.0f}" viewBox="{vb}">{body}</svg></svg>')


async def main():
    sys.path.insert(0, os.path.join(repo, "tools"))
    import build  # noqa: E402  (LOGO i LOGO_FILES z build.py)
    files = build.LOGO_FILES[build.LOGO]
    rounded = tile_svg(files["favicon"], 0.22, 0.13 if files["favicon"] != files["icon"] else 0.17)
    square = tile_svg(files["icon"], 0.0)
    open(os.path.join(site, "favicon.svg"), "w").write(rounded)

    vb, stacked = inner(files["stacked"], NAVY, DOT_LIGHT_BG)
    fonts = os.path.join(site, "assets", "fonts")
    og = f'''<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:S;src:url("file://{fonts}/schibsted-grotesk-latin-ext-wght-normal.woff2");font-weight:400 900;unicode-range:U+0100-02BA}}
@font-face{{font-family:S;src:url("file://{fonts}/schibsted-grotesk-latin-wght-normal.woff2");font-weight:400 900;unicode-range:U+0000-00FF}}
body{{margin:0;width:1200px;height:630px;display:flex;font-family:S,sans-serif;background:{STONE};color:{NAVY}}}
.l{{width:560px;display:flex;flex-direction:column;justify-content:center;align-items:center;gap:44px}}
.l svg{{height:178px;width:auto;display:block}}
.t{{font-size:25px;line-height:1.45;text-align:center;color:{MUTED}}}
.r{{flex:1;background:url("file://{site}/img/{build_hero()}-1600.jpg") 50% 35%/cover}}
</style></head><body><div class="l"><svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}">{stacked}</svg>
<div class="t">Fotograf ślubny i rodzinny<br>Grodzisk Mazowiecki i okolice</div></div><div class="r"></div></body></html>'''
    tmp = os.path.join(repo, ".og-tmp.html")
    open(tmp, "w").write(og)

    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        for name, svg, size in [("favicon.png", rounded, 64), ("apple-touch-icon.png", square, 180), ("icon-512.png", square, 512)]:
            pg = await b.new_page(viewport={"width": size, "height": size})
            await pg.set_content(f'<html><body style="margin:0">{svg.replace("<svg ", f"<svg width={size} height={size} ", 1)}</body></html>')
            await pg.screenshot(path=os.path.join(site, name), omit_background=True)
            await pg.close()
        pg = await b.new_page(viewport={"width": 1200, "height": 630})
        await pg.goto("file://" + tmp)
        await pg.wait_for_timeout(300)
        await pg.screenshot(path=os.path.join(repo, ".og-tmp.png"))
        await b.close()
    Image.open(os.path.join(repo, ".og-tmp.png")).convert("RGB").save(
        os.path.join(site, "og-image.jpg"), "JPEG", quality=86, optimize=True, progressive=True)
    os.remove(tmp)
    os.remove(os.path.join(repo, ".og-tmp.png"))
    print("ikony i og-image zapisane")


def build_hero():
    import json
    return json.load(open(os.path.join(repo, "content.json"), encoding="utf-8"))["hero"]["slug"]


asyncio.run(main())
