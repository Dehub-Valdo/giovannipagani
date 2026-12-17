#!/usr/bin/env python3
"""Build web-sized images and _src/data.json from the original photo folders,
then regenerate the site pages (tools/build_site.py).

Originals are never modified. Output goes to assets/img/web/<section>/<slug>/NN.jpg
(longest side <= MAX_PX, JPEG). Re-run after adding/removing photos:

    python3 tools/build_images.py            # convert only new/changed files
    python3 tools/build_images.py --force    # rebuild everything

To add a project: append an entry to ARCHITECTURE or DESIGN below and re-run.
The first image (in natural filename order) is used as the cover.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets/img/web"
MAX_PX = 2200
QUALITY = "80"
EXTS = {".jpg", ".jpeg", ".png", ".webp", ".tif", ".tiff"}
SKIP = re.compile(r"^(screenshot|thumbs)", re.I)

A = "assets/img/homepage/arch/"
D = "DESIGN PER GIO/"

ARCHITECTURE = [
    ("private-villa", "PRIVATE VILLA", "assets/img/homepage/villa"),
    ("10-london-concept", "10 LONDON CONCEPT", A + "10londonconcept"),
    ("harrods-porto-cervo", "HARRODS PORTO CERVO", A + "2-1harrodsportocervo"),
    ("tuscany-hotel", "TUSCANY HOTEL", A + "2tuscanyhotel"),
    ("desenzano-penthouse", "DESENZANO PENTHOUSE", A + "3desenzanopenthouse"),
    ("desert-villa", "DESERT VILLA", A + "4desertvilla"),
    ("barcelona-hotel", "BARCELONA HOTEL", A + "5 barcellona HOTEL"),
    ("bosco-verticale-penthouse", "BOSCO VERTICALE PENTHOUSE", A + "6boscoverticalepenthouse"),
    ("budapest-hotel", "BUDAPEST HOTEL", A + "7budapesthotel"),
    ("middle-east-villa", "MIDDLE EAST VILLA", A + "8_middle_east_villa"),
    ("yacht-design-ab100", "YACHT DESIGN AB100", A + "9_Yacht_Design_AB100"),
    ("osservanza", "OSSERVANZA", A + "osservanza"),
    ("st-regis-san-francisco", "ST REGIS SAN FRANCISCO", A + "St_Regis_San_Francisco"),
    ("w-barcelona", "W BARCELONA", A + "W_Barcellona"),
]

# Order and names follow the website plan (deck slides 5-9).
DESIGN = [
    ("vicious-sofa", "VICIOUS sofa", D + "A vicious - Sofa"),
    ("saint-germain-sofa", "SAINT GERMAIN sofa", D + "B saint germain sofa"),
    ("vittorio-dining", "VITTORIO dining table", D + "C Vittorio - Dining table"),
    ("virginia-outdoor-sofa", "VIRGINIA outdoor sofa", D + "D Virginia sofa Giovanni pagani"),
    ("armando-dining", "L'ARMANDO dining table", D + "E l'armando - Dining table"),
    ("jean-michel-bench", "JEAN MICHEL bench", D + "F jean michel - Bench"),
    ("habiba-floor-lamp", "HABIBA floor lamp", D + "G habiba - lamp"),
    ("saint-germain-bed", "SAINT GERMAIN bed", D + "H saint germain - bed"),
    ("living-in-the-past-lamp", "LIVING IN THE PAST floor lamp", D + "I living in the past - lamp"),
]


def natural_key(p: Path):
    # villa1.jpeg is the hero/cover of the private villa, keep it first
    if p.stem.lower() == "villa1":
        return (-1, "")
    nums = re.findall(r"\d+", p.stem)
    return (int(nums[0]) if nums else 10**6, p.name.lower())


def convert(src: Path, dst: Path, force: bool):
    if not force and dst.exists() and dst.stat().st_mtime >= src.stat().st_mtime:
        return
    dst.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        ["sips", "-s", "format", "jpeg", "-s", "formatOptions", QUALITY,
         "-Z", str(MAX_PX), str(src), "--out", str(dst)],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )


def build(section, items, force):
    result = []
    for slug, name, folder in items:
        src_dir = ROOT / folder
        files = sorted(
            (f for f in src_dir.iterdir()
             if f.suffix.lower() in EXTS and not SKIP.match(f.name)),
            key=natural_key,
        )
        images = []
        for i, f in enumerate(files, 1):
            dst = OUT / section / slug / f"{i:02d}.jpg"
            convert(f, dst, force)
            images.append("/" + dst.relative_to(ROOT).as_posix())
        # drop stale outputs left from a previous run with more files
        for old in (OUT / section / slug).glob("*.jpg"):
            if int(old.stem) > len(files):
                old.unlink()
        print(f"{section}/{slug}: {len(images)} images")
        result.append({"slug": slug, "name": name, "images": images})
    return result


def main():
    force = "--force" in sys.argv
    data = {
        "architecture": build("architecture", ARCHITECTURE, force),
        "design": build("design", DESIGN, force),
    }
    convert(ROOT / "assets/img/about/giovanni.jpeg", OUT / "about/giovanni.jpg", force)
    (ROOT / "_src/data.json").write_text(
        json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("wrote _src/data.json")
    # regenerate all pages, sitemap.xml and robots.txt from the new data
    subprocess.run([sys.executable, str(ROOT / "tools/build_site.py")], check=True)


if __name__ == "__main__":
    main()
