import requests

BASE = "https://bpstat.bportugal.pt/data/v1"
for sid in [12518356, 12519805]:
    meta = requests.get(f"{BASE}/series/?lang=PT&series_ids={sid}", timeout=30).json()[0]
    print(sid, meta["domain_ids"][0], meta["dataset_id"])