"""Download the pinned MIT-licensed IPL dataset used by this project."""
from __future__ import annotations

import argparse
import gzip
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "Dataset" / "raw"
COMMIT = "5c638d9225efe8c37ef84eea147ac2e54d123c92"
BASE = f"https://raw.githubusercontent.com/ritesh-ojha/IPL-DATASET/{COMMIT}/csv/"
FILES = ("Match_Info.csv", "Ball_By_Ball_Match_Data.csv")


def download_file(name: str, force: bool = False) -> Path:
    destination = RAW / f"{name}.gz"
    if destination.exists() and destination.stat().st_size and not force:
        print(f"already present: {destination.relative_to(ROOT)}")
        return destination

    url = BASE + name
    print(f"downloading: {url}")
    request = urllib.request.Request(url, headers={"User-Agent": "IPL-Performance-Analytics/1.0"})
    with urllib.request.urlopen(request, timeout=60) as response:
        csv_bytes = response.read()

    if not csv_bytes or b"," not in csv_bytes[:4096]:
        raise RuntimeError(f"The downloaded file does not look like a CSV: {name}")

    RAW.mkdir(parents=True, exist_ok=True)
    temporary = destination.with_suffix(destination.suffix + ".tmp")
    temporary.write_bytes(gzip.compress(csv_bytes, mtime=0))
    temporary.replace(destination)
    print(f"saved: {destination.relative_to(ROOT)} ({destination.stat().st_size:,} bytes)")
    return destination


def ensure_data(force: bool = False) -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    for name in FILES:
        download_file(name, force=force)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--force", action="store_true", help="download the pinned files again")
    args = parser.parse_args()
    ensure_data(force=args.force)
    print("Dataset source: ritesh-ojha/IPL-DATASET")
    print(f"Pinned commit: {COMMIT}")
    print("Dataset licence: MIT (see Dataset/raw/LICENSE-ritesh-ojha.txt)")


if __name__ == "__main__":
    main()
