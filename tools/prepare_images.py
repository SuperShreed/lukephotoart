"""Przygotowuje zdjęcia na stronę (bez EXIF/GPS) w dwóch rozmiarach: 800 i 1600 px.

Użycie (z katalogu repozytorium):
  python3 -I tools/prepare_images.py <katalog_źródłowy> <mapa.json> .

mapa.json to {"slug": "ścieżka/względna/do/zdjęcia.jpg", ...}. Trzymaj ją poza repozytorium,
bo nazwy plików źródłowych mogą zawierać imiona klientów. Istniejące zdjęcia są pomijane.
"""
import json
import os
import sys

from PIL import Image, ImageOps

SIZES = {800: 76, 1600: 80}


def main(src_root, mapping_path, repo_dir):
    mapping = json.load(open(mapping_path, encoding="utf-8"))
    out_dir = os.path.join(repo_dir, "site", "img")
    meta_path = os.path.join(repo_dir, "img-meta.json")
    meta = json.load(open(meta_path)) if os.path.exists(meta_path) else {}
    done = 0
    for slug, rel in mapping.items():
        if slug in meta and os.path.exists(os.path.join(out_dir, f"{slug}-1600.jpg")):
            continue
        im = ImageOps.exif_transpose(Image.open(os.path.join(src_root, rel))).convert("RGB")
        icc = im.info.get("icc_profile")
        for long_edge, q in SIZES.items():
            copy = im.copy()
            copy.thumbnail((long_edge, long_edge), Image.LANCZOS)
            kwargs = {"quality": q, "progressive": True}
            if icc:
                kwargs["icc_profile"] = icc
            copy.save(os.path.join(out_dir, f"{slug}-{long_edge}.jpg"), **kwargs)
            if long_edge == 1600:
                meta[slug] = [copy.width, copy.height]
        done += 1
    json.dump(meta, open(meta_path, "w"), indent=0, sort_keys=True)
    print(f"{done} nowych zdjęć")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
