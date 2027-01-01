"""
Download the external empirical datasets into data/external/ (gitignored; nothing here is committed).

    python scripts/fetchExternalData.py            # aamas2021, maliciousBidding and iclr2024, ~20 MB in total
    python scripts/fetchExternalData.py aamas2021  # or maliciousBidding, iclr2024, s2orc

- aamas2021: PrefLib's AAMAS bidding release (00037), a 206 KB zip. PrefLib states no license; cite
  Mattei and Walsh (PrefLib) and Endriss (2021 data).
- maliciousBidding: github.com/sjecmen/malicious_bidding_dataset (CC BY 4.0), 376 KB, cloned shallowly.
- iclr2024: berenslab/iclr-dataset (MIT), iclr24v2.parquet, 19.7 MB, ICLR 2017-2024 submissions. Needs
  `pip install -r requirements-external.txt` to load.
- s2orc: Wu et al. ICML 2021 (tensor_data.pl, papers_dictionary.json, reviewers_dictionary.json, readme.txt),
  about 188 MB, from a public Google Drive folder. Needs `pip install gdown`. Not in the default run because of
  its size. Never commit it: GitHub rejects files over 100 MB and reviewers_dictionary.json is 115.5 MB. The
  accompanying code (facebookresearch/secure-paper-bidding) is CC-BY-NC 4.0; the data has no stated license.
"""
import subprocess
import sys
import urllib.request
from pathlib import Path

EXTERNAL = Path(__file__).resolve().parent.parent / "data" / "external"
AAMAS_URL = "https://github.com/PrefLib/PrefLib-Data/releases/download/v1.0/00037_aamas.zip"
BIDDING_URL = "https://github.com/sjecmen/malicious_bidding_dataset.git"
ICLR_URL = "https://raw.githubusercontent.com/berenslab/iclr-dataset/main/data/iclr24v2.parquet"
S2ORC_FOLDER = "https://drive.google.com/drive/folders/1khI9kaPy_8F0GtAzwR-48Jc3rsQmBhfe"


def fetchAamas2021():
    target = EXTERNAL / "aamas.zip"
    urllib.request.urlretrieve(AAMAS_URL, target)
    print(f"downloaded {target} ({target.stat().st_size:,} bytes)")


def fetchMaliciousBidding():
    target = EXTERNAL / "malicious_bidding_dataset"
    if target.exists():
        print(f"{target} exists, skipping")
        return
    subprocess.run(["git", "clone", "--depth", "1", BIDDING_URL, str(target)], check=True)


def fetchIclr2024():
    target = EXTERNAL / "iclr" / "iclr24v2.parquet"
    target.parent.mkdir(parents=True, exist_ok=True)
    urllib.request.urlretrieve(ICLR_URL, target)
    print(f"downloaded {target} ({target.stat().st_size:,} bytes)")


def fetchS2orc():
    try:
        import gdown
    except ImportError:
        sys.exit("s2orc needs gdown: pip install gdown (or download the four files from the Drive folder by hand "
                 f"into {EXTERNAL / 's2orc'}): {S2ORC_FOLDER}")
    gdown.download_folder(url=S2ORC_FOLDER, output=str(EXTERNAL / "s2orc"), quiet=False)


if __name__ == "__main__":
    EXTERNAL.mkdir(parents=True, exist_ok=True)
    wanted = sys.argv[1:] or ["aamas2021", "maliciousBidding", "iclr2024"]
    for name in wanted:
        {"aamas2021": fetchAamas2021, "maliciousBidding": fetchMaliciousBidding, "iclr2024": fetchIclr2024,
         "s2orc": fetchS2orc}[name]()
