import json
from datetime import date
from pathlib import Path

import requests

BASE_URL = "https://bpstat.bportugal.pt/data/v1"
SERIES_IDS = [12518356, 12519805]


def extract(series_id: int) -> Path:
    meta = requests.get(
        f"{BASE_URL}/series/?lang=PT&series_ids={series_id}", timeout=30
    ).json()[0]
    domain_id = meta["domain_ids"][0]
    dataset_id = meta["dataset_id"]

    url = (
        f"{BASE_URL}/domains/{domain_id}/datasets/{dataset_id}"
        f"?lang=PT&series_ids={series_id}"
    )
    raw = requests.get(url, timeout=30).json()

    out = Path(f"data/bronze/bpstat/series_id={series_id}/data={date.today()}")
    out.mkdir(parents=True, exist_ok=True)
    file = out / "raw.json"
    file.write_text(json.dumps(raw, ensure_ascii=False))
    return file


if __name__ == "__main__":
    for sid in SERIES_IDS:
        print("salvo:", extract(sid))