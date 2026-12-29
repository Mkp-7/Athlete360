from pathlib import Path
import pandas as pd
import json
import streamlit as st
import streamlit.components.v1 as components


@st.cache_data
def payload():
    tracks = {}
    for path in sorted(Path("tables").glob("track*.parquet")):
        t = pd.read_parquet(path)
        t.index = pd.to_timedelta(t.index).total_seconds().astype(int)
        tracks[path.stem[5:]] = t
    start = max(t.index.min() for t in tracks.values())
    end = min(t.index.max() for t in tracks.values())


    return json.dumps(
        dict(
            start=int(start),
            tracks={
                k: json.loads(
                    t.reindex(range(start, end + 1)).to_json(
                        orient="values", double_precision=2
                    )
                )
                for k, t in tracks.items()
            },
        ),
        separators=(",", ":"),
    )


def render():
    components.html(
        Path(__file__).with_name("studio.html").read_text(encoding="utf8").replace("/*DATA*/", payload()),
        height=935,
        scrolling=True,
    )
