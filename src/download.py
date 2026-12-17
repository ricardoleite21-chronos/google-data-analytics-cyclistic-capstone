"""Download monthly Divvy archives, without redistributing source data."""
import argparse
import hashlib
import json
import shutil
import urllib.request
import zipfile
from pathlib import Path

BASE = "https://divvy-tripdata.s3.amazonaws.com"
MONTHS = [f"2023{month:02}" for month in range(1, 13)]


def download(dest: Path) -> None:
    dest.mkdir(parents=True, exist_ok=True)
    manifest = []
    for month in MONTHS:
        name = f"{month}-divvy-tripdata.zip"
        archive = dest / name
        url = f"{BASE}/{name}"
        if not archive.exists():
            temp = archive.with_suffix(".part")
            try:
                with urllib.request.urlopen(url, timeout=120) as response, temp.open("wb") as f:
                    shutil.copyfileobj(response, f)
                with zipfile.ZipFile(temp) as z:
                    if z.testzip() is not None:
                        raise ValueError(f"Invalid archive: {name}")
                temp.replace(archive)
            finally:
                temp.unlink(missing_ok=True)
        with archive.open("rb") as f:
            digest = hashlib.file_digest(f, "sha256").hexdigest()
        manifest.append({"month": month, "file": name, "url": url,
                         "bytes": archive.stat().st_size, "sha256": digest})
        print(f"OK {name}: {archive.stat().st_size:,} bytes")
    (dest / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dest", type=Path, default=Path("data/raw"))
    download(parser.parse_args().dest)
