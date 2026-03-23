"""Download and extract UCI Online Retail II & IBM Telco Customer Churn datasets."""

from __future__ import annotations

from pathlib import Path
import urllib.request
import zipfile

OUT = Path(__file__).resolve().parent / "raw"
OUT.mkdir(parents=True, exist_ok=True)
URLS = {
    "online_retail_ii.zip": "https://archive.ics.uci.edu/static/public/502/online+retail+ii.zip",
    "telco_churn.csv": "https://raw.githubusercontent.com/IBM/telco-customer-churn-on-icp4d/master/data/Telco-Customer-Churn.csv",
}


def download_all() -> None:
    for fname, url in URLS.items():
        dest = OUT / fname
        if not dest.exists():
            print(f"Downloading {fname}...")
            urllib.request.urlretrieve(url, dest)
        if fname.endswith(".zip"):
            with zipfile.ZipFile(dest, "r") as zf:
                zf.extractall(OUT)
    print("Datasets ready in", OUT)


if __name__ == "__main__":
    download_all()
