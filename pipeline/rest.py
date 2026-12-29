import zipfile
import pandas as pd
from pathlib import Path
import requests

p = Path("data/rest.zip")
if not p.exists():
    r = requests.get("https://zenodo.org/records/11218831/files/REST.zip", timeout=240)
    r.raise_for_status()
    p.write_bytes(r.content)
with zipfile.ZipFile(p) as z:
    d = pd.read_csv(z.open("daily_responses.csv"), sep=";")
    d = d[["total_sleep_time", "caffeine_mg", "handgrip_kg", "readiness", "id"]]
    d["handgrip_kg"] = pd.to_numeric(
        d.handgrip_kg.str.replace(",", "."), errors="coerce"
    )
    d["id"] = pd.factorize(d.id)[0]
    d.to_parquet("tables/rest.parquet", index=False)
