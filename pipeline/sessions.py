from pathlib import Path
import json
import pandas as pd


def prepare(src, ids, out):
    source = json.loads((src / "training-load/session.json").read_text())
    sessions = pd.DataFrame(
        [dict(row, id=ids[key]) for key, rows in source.items() for row in rows]
    )
    sessions["date"] = pd.to_datetime(sessions.date, format="%d.%m.%Y")
    bad = (
        ~sessions.rpe.between(0, 10)
        | ~sessions.duration.between(1, 1440)
        | (sessions.srpe != sessions.rpe * sessions.duration)
    )
    sessions[bad].to_csv(Path("data/quarantine.csv"), index=False)
    sessions[~bad].to_parquet(out / "sessions.parquet", index=False)
    print("Sessions:", len(sessions), "quarantined:", bad.sum())
