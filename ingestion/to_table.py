import glob
from pathlib import Path

import pandas as pd
from pyjstat import pyjstat

frames = []
for f in glob.glob("data/bronze/bpstat/*/*/raw.json"):
    ds = pyjstat.Dataset.read(Path(f).read_text(encoding="utf-8"))
    frames.append(ds.write("dataframe"))

df = pd.concat(frames, ignore_index=True)
print(df.columns.tolist())
print(df.head())

Path("data/silver_tmp").mkdir(parents=True, exist_ok=True)
df.to_parquet("data/silver_tmp/observacoes.parquet", index=False)