"""Rebuild the portable analytics tables."""

from pathlib import Path
import json, hashlib
import sessions
import pandas as pd
import numpy as np
import requests, zipfile
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LogisticRegression
import statsmodels.formula.api as sm

raw = Path("data")
raw.mkdir(exist_ok=True)
out = Path("tables")
out.mkdir(exist_ok=True)
archive = raw / "s.zip"
if not archive.exists():
    response = requests.get(
        "https://zenodo.org/records/10033832/files/subjective.zip", timeout=120
    )
    response.raise_for_status()
    archive.write_bytes(response.content)
assert (
    hashlib.md5(archive.read_bytes()).hexdigest() == "a3e86aeca611f77c9331a535eae00bf7"
)
zipfile.ZipFile(archive).extractall(raw)
src = raw / "subjective"
frames = {}
for f in sorted((src / "wellness").glob("*.csv")) + [
    src / "training-load/daily_load.csv"
]:
    t = pd.read_csv(f, index_col=0)
    t.index = pd.to_datetime(t.index, format="%d.%m.%Y")
    frames[f.stem] = (
        t.rename_axis("date").rename_axis("key", axis=1).stack(future_stack=True)
    )
d = (
    pd.DataFrame(frames)
    .reset_index()
    .rename(columns={"daily_load": "load", "sleep_duration": "sleep"})
)
ids = {k: k[4] + f"{i:02}" for i, k in enumerate(sorted(d.key.unique()), 1)}
sessions.prepare(src, ids, out)
d["id"] = d.pop("key").map(ids)
d = d.sort_values(["id", "date"]).reset_index(drop=True)
assert not d.duplicated(["date", "id"]).any()
assert (
    d.readiness.dropna().between(1, 10).all() and d.sleep.dropna().between(0, 24).all()
)
for name in ["injury", "illness", "game-performance"]:
    e = pd.read_csv(next(src.rglob(name + ".csv")))
    e["date"] = pd.to_datetime(e.timestamp, format="%d.%m.%Y")
    e["id"] = e.player_name.map(ids)
    if name == "injury":
        parts = e.assign(region=e.type.map(lambda x: list(json.loads(x)))).explode(
            "region"
        )
        parts[["date", "region"]].to_parquet(out / "regions.parquet", index=False)
    v = e.groupby(["id", "date"])
    m = v.team_performance.mean() if name == "game-performance" else v.size()
    d = d.join(m.rename(name), on=["id", "date"])
    if name != "game-performance":
        d[name] = d[name].fillna(0)
g = d.groupby("id")
for c in ["sleep", "readiness"]:
    d[c + "_base"] = g[c].transform(lambda s: s.shift().rolling(28, 7).mean())
d["week"] = g.load.transform(lambda s: s.rolling(7).sum())
d["prior"] = g.week.shift(7)
d["active"] = g.readiness.transform(lambda s: s.rolling(28, 1).count())
d["review"] = (d.readiness <= d.readiness_base - 2) | (d.sleep <= d.sleep_base - 1.5)
features = [
    "readiness",
    "sleep",
    "fatigue",
    "stress",
    "soreness",
    "mood",
    "sleep_quality",
    "week",
    "load",
    "readiness_base",
]
imp = {}
for target in ["readiness", "fatigue", "injury"]:
    y = (
        g[target].shift(-1)
        if target != "injury"
        else g.injury.transform(lambda s: s.rolling(7).sum().shift(-7).clip(upper=1))
    )
    complete = d[features].notna().all(axis=1)
    train = complete & y.notna() & (d.date < "2020-12-25")
    test = complete & (d.date >= "2021-01-01")
    x = d.loc[train, features]
    model = (
        LogisticRegression(max_iter=3000)
        if target == "injury"
        else RandomForestRegressor(
            n_estimators=70, min_samples_leaf=18, random_state=42
        )
    )
    model.fit(x, y[train])
    d.loc[test, "pred_" + target] = (
        model.predict_proba(d.loc[test, features])[:, 1]
        if target == "injury"
        else model.predict(d.loc[test, features])
    )
    if target != "injury":
        imp[target] = dict(zip(features, model.feature_importances_))
    else:
        imp["prevalence"] = y[train].mean()
    d["actual_" + target] = y
(out / "models.json").write_text(json.dumps(imp))
a = d.dropna(subset=["actual_readiness", "sleep", "readiness", "load"]).copy()
a["hours"] = a.sleep - a.groupby("id").sleep.transform("mean")
fit = sm.ols("actual_readiness ~ hours + readiness + load + C(id)", a).fit(
    cov_type="cluster", cov_kwds={"groups": a.id}
)
(out / "study.json").write_text(
    json.dumps([len(a), a.id.nunique(), fit.params.hours, *fit.conf_int().loc["hours"]])
)
d.to_parquet(out / "daily.parquet", index=False)
print(d.groupby(d.id.str[0]).readiness.count(), imp["prevalence"])
for f in raw.glob("*.parquet"):
    t = pd.read_parquet(f, columns=["time", "speed", "lat", "lon"])
    p = t.groupby(t.time.str[:8])[["speed", "lat", "lon"]].median()
    p = p[p.speed.between(0, 12)].copy()
    # Shared session origin in meters. Rotate into an illustrative pitch frame.
    east = (p.lon - 10.45193) * 111320 * np.cos(np.radians(63.445))
    north = (p.lat - 63.44501) * 111320
    angle = np.radians(12)
    p["x"] = east*np.cos(angle)-north*np.sin(angle)
    p["y"] = east*np.sin(angle)+north*np.cos(angle)
    p[["x", "y", "speed"]].round(3).to_parquet(
        out / ("track" + ids.get(f.stem[11:], "X01") + ".parquet")
    )
