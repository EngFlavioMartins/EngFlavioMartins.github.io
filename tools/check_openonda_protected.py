"""Verify the reviewed public media set and optionally write a public-only ZIP."""
import argparse
import hashlib
import json
from pathlib import Path
import re
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
PAGES = ("index.html", "cv/index.html", "publications/index.html")
REVIEWED = Path(__file__).with_name("public-media.json")
STUDIES = "rotor wing scan plate viv csc voronoi truss orbit cavity".split()
DOI = "https://doi.org/10.51560/ofj.v6.151"


def check():
    reviewed = json.loads(REVIEWED.read_text())
    figures = {f"assets/figures/{name}.{ext}" for name in STUDIES for ext in ("mp4", "webm", "png")}
    actual = {p.relative_to(ROOT).as_posix() for p in (ROOT / "assets/figures").rglob("*") if p.is_file()}
    if actual != figures or figures != {p for p in reviewed if p.startswith("assets/figures/")}:
        raise ValueError(f"Check approved figures and manifest. Differences on disk: {actual ^ figures}")
    for path, digest in reviewed.items():
        file = ROOT / path
        if file.is_symlink() or hashlib.sha256(file.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Review changed media before release: {path}")
    for old in ("openonda-hybrid.png", "thumbs/openonda.webp", "hybrid-particle-grid.png", "thumbs/hybrid-grid.webp"):
        if (ROOT / "assets/work" / old).exists():
            raise ValueError(f"Retired image in public directory: {old}")
    for page in PAGES:
        html = (ROOT / page).read_text()
        if DOI not in html or "/assets/work/" in html:
            raise ValueError(f"Check the journal link and artwork in {page}")
        for path in re.findall(r'/(?:assets|downloads)/[^"\'()?\s]+', html):
            if path[1:] not in reviewed and path[1:] not in CODE:
                raise ValueError(f"Unreviewed asset in {page}: {path}")
    home = (ROOT / "index.html").read_text()
    software = re.search(r'<article id="work-openonda".*?</article>', home, re.S)
    if not software or DOI not in software[0] or re.search(r'<(img|video|picture|source|object|svg|iframe)\b', software[0]):
        raise ValueError("Check text-only software entry")
    return sorted([*PAGES, *CODE, *reviewed])


CODE = ("assets/site.js", "assets/cv-tabs.js", "assets/styles.css")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--zip", type=Path, help="New zip file to create outside the repository")
    args = parser.parse_args()
    files = check()
    if args.zip:
        if ROOT in args.zip.resolve().parents:
            parser.error("Choose a destination outside the repository")
        with ZipFile(args.zip, "x", ZIP_DEFLATED) as archive:
            archive.writestr(".nojekyll", "")
            for name in files:
                archive.write(ROOT / name, name)
    print(f"Checked {len(files)} public files including {len(STUDIES)} studies.")
