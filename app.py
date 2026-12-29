from pathlib import Path
import json
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from athlete360.brief import pdf

st.set_page_config(
    page_title="Athlete360 • Performance lab", layout="wide", page_icon="◉"
)
st.markdown(
    """<style>
[data-testid="stAppDeployButton"]{display:none}
[data-testid="stHeader"]{background:transparent;height:2rem}
.block-container{padding:2.45rem 2.5vw 3rem;max-width:1740px}
[data-testid="stMetric"]{background:#111d27;border:1px solid #24333f;padding:15px 19px;border-radius:10px}
[data-testid="stMetricLabel"],[data-testid="stCaptionContainer"] p{color:#a6bacb}
h1,h2,h3{letter-spacing:-.035em;font-weight:600}
h1{font-size:1.95rem;padding:0 0 .4rem}
h3{font-size:1.16rem}
[data-testid="stSidebar"]{border-right:1px solid #23313b}
[data-testid="stSidebarUserContent"]{padding:.2rem 1.35rem}
[data-testid="stSidebar"] [role=radiogroup]{gap:4px}
[data-testid="stSidebar"] [role=radiogroup] label{padding:9px 12px;border-radius:8px;width:100%;margin:0;color:#afc0cc}
[data-testid="stSidebar"] [role=radiogroup] label:hover{background:#182835}
[data-testid="stSidebar"] [role=radiogroup] label:has(input:checked){background:#193737;color:#6ef0ca;box-shadow:inset 3px 0 #55ebbe}
[data-testid="stSidebar"] [role=radiogroup] label>div:first-child{display:none}
[data-testid="stSidebar"] [role=radiogroup] label:focus-within{outline:1px solid #63e6bf}
[data-testid="stPlotlyChart"]{border-radius:10px;overflow:hidden}
</style>""",
    unsafe_allow_html=True,
)
root = Path("tables")


@st.cache_data
def read(name):
    return pd.read_parquet(root / (name + ".parquet"))


def chart(fig, h=310):
    fig.update_layout(
        height=h,
        margin=dict(l=22, t=24, r=24, b=20),
        template="plotly_dark",
        font=dict(color="#b3c8d6"),
        plot_bgcolor="#111d27",
        paper_bgcolor="#111d27",
        legend=dict(orientation="h", y=1.15),
        hovermode="x unified",
    )
    fig.update_yaxes(gridcolor="#243744")
    st.plotly_chart(fig, use_container_width=True, theme=None)


def cards(**pairs):
    for col, (name, val) in zip(st.columns(len(pairs)), pairs.items()):
        col.metric(name.replace("_", " "), val)


def table(data):
    st.dataframe(data, use_container_width=True, hide_index=True)


def line(data, y):
    chart(
        px.line(
            data,
            x="date",
            y=y,
            color_discrete_sequence=["#56e5bb", "#E98534", "#75adff"],
            labels={"value": "Score", "date": "", "variable": ""},
        )
    )


def download(title, sub, lines):
    st.download_button(
        "Download PDF", pdf(title, sub, lines), title + ".pdf", "application/pdf"
    )


def reason(r):
    labels = []
    if pd.isna(r.readiness):
        labels.append("No readiness")
    elif r.readiness <= r.readiness_base - 2:
        labels.append("Readiness dip")
    if r.sleep <= r.sleep_base - 1.5:
        labels.append("Short sleep")
    elif pd.isna(r.sleep):
        labels.append("No sleep entry")
    if pd.isna(r.readiness_base) or pd.isna(r.sleep_base):
        labels.append("Limited history")
    return " / ".join(labels) or "Within thresholds"


d = read("daily")
pages = [
    "Movement replay",
    "Daily overview",
    "Athlete profile",
    "Training load",
    "Health reports",
    "Forecast lab",
    "Data quality",
    "Research",
]
with st.sidebar:
    st.markdown(
        '<div style="font:700 23px Arial;letter-spacing:-1px;padding:0 0 6px"><span style="color:#5ce7bd">◢</span> Athlete<span style="color:#5ce7bd">360</span></div>',
        unsafe_allow_html=True,
    )
    st.caption("WOMEN’S SOCCER   /   2020–21")
    page = st.radio("Workspace", pages, label_visibility="collapsed")
    st.divider()
    if page not in ["Movement replay", "Research"]:
        squad = st.selectbox("Squad", ["A", "B", "Both"])
        day = pd.Timestamp(
            st.date_input(
                "Through date",
                pd.Timestamp("2021-08-23"),
                min_value=d.date.min(),
                max_value=d.date.max(),
            )
        )
        history = d[
            (d.date <= day) & d.id.str.startswith("" if squad == "Both" else squad)
        ]
        today = history[(history.date == day) & (history.active > 0)].copy()
        today["note"] = today.apply(reason, axis=1) if len(today) else ""
        today = today.sort_values(["review", "readiness"], ascending=[False, True])
        recent = history[history.date > day - pd.Timedelta(days=28)]

    st.caption("Historical data • Research use only")
    st.markdown(
        "[SoccerMon](https://doi.org/10.5281/zenodo.10033832) · Midoglu et al.  \n[REST](https://doi.org/10.5281/zenodo.11218831) · Boeker et al.  \nAdapted under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)"
    )
if page != "Movement replay":
    st.title(page)
if page not in ["Movement replay", "Research"]:
    st.caption(
        f"{day:%A, %d %B %Y}    /    {('Squad ' + squad) if squad != 'Both' else 'Both squads'}    /    Historical replay"
    )
if page == "Daily overview":
    if today.empty:
        st.info("No readiness entries in the trailing 28 days. Try 23 August 2021.")
        st.stop()
    n = today.readiness.count()
    cards(
        Reporting=f"{n} / {len(today)}",
        Readiness=f"{today.readiness.mean():.1f} / 10" if n else "—",
        Sleep=f"{today.sleep.mean():.1f} h" if today.sleep.count() else "—",
        Review=int(today.review.sum()),
    )
    a, b = st.columns([1.7, 1])
    with a:
        st.subheader("Readiness · 28 days")
        q = recent.groupby("date", as_index=False).readiness.mean()
        fig = px.area(
            q,
            x="date",
            y="readiness",
            color_discrete_sequence=["#56e5bb"],
            labels={"date": "", "readiness": "Daily mean"},
        )
        fig.update_yaxes(range=[0, 10])
        chart(fig, 240)
    with b:
        st.subheader("Check-ins")
        for r in today[today.review].head(4).itertuples():
            st.warning(f"**{r.id}**   ·   {r.note}")
        if not today.review.any():
            st.info("No threshold crossings today.")
        st.caption(
            "Review when readiness falls ≥2 points or sleep ≥1.5 hours below the previous 28-day mean. Requires 7 prior entries per measure. Exploratory only."
        )
    st.subheader("Daily register")
    st.caption(
        "Includes athletes with at least one readiness entry in the last 28 days. Dashes indicate missing values."
    )
    view = today[
        ["id", "note", "readiness", "readiness_base", "sleep", "sleep_base", "week"]
    ].round(1)
    table(view)
    lines = ["ID     Ready /10     Sleep (h)    Review notes"] + [
        f"{r.id:<7}{r.readiness:<14.1f}{r.sleep:<13.1f}{r.note}".replace("nan", " --")
        for r in today.itertuples()
    ]
    for i in range(0, len(today), 26):
        download(
            f"Daily register {i // 26 + 1}",
            f"{day.date()}   /   {n} reporting   /   {today.review.sum()} for review",
            [lines[0]] + lines[i + 1 : i + 27],
        )
    st.download_button("Export register", view.to_csv(index=False), "register.csv")
elif page == "Athlete profile":
    who = st.selectbox(
        "Athlete", list(today.id) + sorted(set(history.id) - set(today.id))
    )
    t = history[history.id == who].tail(
        st.select_slider("Days", [28, 56, 90, 180, 365], 56)
    )
    cards(
        Reports=t.readiness.count(),
        Review_days=t.review.sum(),
        Training_load=int(t.load.sum()),
        Game_ratings=t["game-performance"].count(),
    )
    line(t, ["readiness", "readiness_base"])
    with st.expander("Session log"):
        sessions = read("sessions")
        log = sessions[(sessions.id == who) & sessions.date.isin(t.date)].sort_values(
            "date", ascending=False
        )
        table(log)
        st.download_button("Export sessions", log.to_csv(index=False), "sessions.csv")
    metric = st.selectbox(
        "Compare with squad",
        [
            "sleep",
            "fatigue",
            "stress",
            "mood",
            "soreness",
            "sleep_quality",
            "game-performance",
        ],
    )
    line(
        t.join(history.groupby("date")[metric].mean().rename("squad_mean"), on="date"),
        [metric, "squad_mean"],
    )
    table(
        t[
            [
                "date",
                "load",
                "sleep",
                "readiness",
                "fatigue",
                "soreness",
                "stress",
                "mood",
            ]
        ].iloc[::-1]
    )
elif page == "Training load":
    st.caption(
        "Session exertion × minutes, in arbitrary units. Source zeros may include unreported work."
    )
    t = history[history.date == day].copy()
    t["change %"] = 100 * (t.week / t.prior.replace(0, np.nan) - 1)
    t = t[(t.week > 0) | (t.prior > 0)].sort_values("week", ascending=False)
    chart(
        px.bar(
            t,
            x="id",
            y=["prior", "week"],
            barmode="group",
            color_discrete_sequence=["#A9C6CB", "#56e5bb"],
            labels={"value": "Load", "variable": "", "id": ""},
        )
    )
    st.caption(
        "Week includes the selected day and six preceding days. Prior covers the previous seven."
    )
    sd = recent[recent.date > day - pd.Timedelta(days=7)].groupby("id").load.std()
    t["monotony"] = t.week / 7 / t.id.map(sd.replace(0, np.nan))
    t["strain"] = t.week * t.monotony
    table(t[["id", "week", "prior", "change %", "monotony", "strain"]].round(2))
    for offset in range(0, len(t), 26):
        download(
            f"Weekly workload {offset // 26 + 1}",
            str(day.date()),
            ["Athlete     Current       Previous       Change (%)"]
            + [
                f"{r[0]:12}{r[1]:<14.0f}{r[2]:<15.0f}{r[3]:.1f}".replace("nan", "--")
                for r in t[["id", "week", "prior", "change %"]]
                .iloc[offset : offset + 26]
                .values
            ],
        )
elif page == "Movement replay":
    from athlete360 import studio

    studio.render()
elif page == "Health reports":
    st.caption(
        "Counts are reports, not distinct diagnoses. The region chart combines both squads to avoid individual breakdowns."
    )
    cards(
        Injury_reports=int(history.injury.sum()),
        Illness_reports=int(history.illness.sum()),
        Reporting_days=history.loc[history.injury > 0, "date"].nunique(),
    )
    m = (
        history.set_index("date")[["injury", "illness"]]
        .resample("MS")
        .sum()
        .reset_index()
    )
    chart(
        px.bar(
            m,
            x="date",
            y=["injury", "illness"],
            color_discrete_sequence=["#56e5bb", "#DF9035"],
        )
    )
    regions = read("regions")
    chart(
        px.bar(
            regions[regions.date <= day].region.value_counts().head(10),
            color_discrete_sequence=["#75adff"],
        )
    )
    events = history[history.injury > 0][["id", "date"]].copy()
    if not events.empty:
        eventdays = events.merge(
            pd.DataFrame({"days before report": range(1, 8)}), how="cross"
        )
        eventdays["date"] -= pd.to_timedelta(eventdays["days before report"], unit="D")
        prior = eventdays.merge(history, on=["date", "id"])
        st.subheader("Week before an injury report")
        st.caption(
            "Means across available athlete-days. Overlapping report windows may count a day twice."
        )
        table(
            prior.groupby("days before report")
            .agg(
                readiness=("readiness", "mean"),
                sleep=("sleep", "mean"),
                soreness=("soreness", "mean"),
                load=("load", "mean"),
                entries=("readiness", "count"),
            )
            .round(2)
            .reset_index()
            .iloc[::-1]
        )
    st.caption(
        "A report can mention several regions. No exposure-adjusted rate or clearance inference is made."
    )

elif page == "Forecast lab":
    meta = json.loads((root / "models.json").read_text())
    target = st.selectbox("Outcome", ["readiness", "fatigue", "injury"])
    lag = 7 if target == "injury" else 1
    st.caption(
        "v1 · Trained through 24 Dec 2020 with a seven-day embargo. Evaluation starts January 2021. Only outcomes observable by the selected date are scored."
    )
    t = (
        history[history.date <= day - pd.Timedelta(days=lag)]
        .dropna(subset=["pred_" + target, "actual_" + target])
        .copy()
    )
    if t.empty:
        st.info("Select a later date in 2021 to see forecasts.")
        st.stop()
    t["forecast"] = t["pred_" + target]
    t["observed"] = t["actual_" + target]
    if target == "injury":
        st.warning(
            "Experimental seven-day report probabilities. Missing reports count as zero. Overlapping windows and incomplete reporting limit interpretation."
        )
        t["baseline"] = meta["prevalence"]
        t["error"] = (t.forecast - t.observed) ** 2
        t["reference"] = (t.baseline - t.observed) ** 2
        label = "Brier"
        st.caption(
            f"{int(t.observed.sum())} positive windows · Logistic regression versus training prevalence"
        )
    else:
        t["error"] = (t.forecast - t.observed).abs()
        t["reference"] = (t[target] - t.observed).abs()
        label = "MAE"
        st.caption(
            "Next-day random forest versus carrying forward today’s observed score."
        )
    cards(
        Windows=len(t),
        **{
            label: round(t.error.mean(), 4),
            "Baseline": round(t.reference.mean(), 4),
            "Athletes": t.id.nunique(),
        },
    )
    with st.expander("Current estimates and input drift"):
        latest = today.dropna(subset=["pred_" + target])
        if target != "injury":
            table(latest[["id", target, "pred_" + target]].round(2))
        else:
            st.write("Mean seven-day report estimate", latest.pred_injury.mean())
        fields = ["sleep", "readiness", "fatigue", "load"]
        ref = history[history.date < "2020-12-25"][fields]
        shift = (recent[fields].mean() - ref.mean()) / ref.std().replace(0, np.nan)
        table(
            pd.DataFrame(
                {
                    "Input": fields,
                    "Recent mean": recent[fields].mean(),
                    "Training period": ref.mean(),
                    "Shift (SD)": shift,
                }
            ).round(3)
        )
    if t.error.mean() >= t.reference.mean():
        st.warning(
            "The baseline performs at least as well in this selection. Prefer the baseline for comparison."
        )
    else:
        st.info(
            "Forecast error is lower than the baseline for this selection. This is a retrospective comparison."
        )
    st.subheader("Monthly error · lower is better")
    line(
        t.set_index("date")[["error", "reference"]].resample("MS").mean().reset_index(),
        ["error", "reference"],
    )
    if target != "injury":
        st.subheader("Feature importance")
        chart(
            px.bar(
                pd.Series(meta[target]).sort_values(),
                orientation="h",
                color_discrete_sequence=["#56e5bb"],
            )
        )
        st.caption(
            "Relative reduction in training impurity. Correlated inputs can share importance."
        )
    else:
        table(
            t.groupby(pd.cut(t.forecast, [0, 0.025, 0.05, 0.1, 0.2, 1]), observed=True)
            .agg(
                estimated=("forecast", "mean"),
                observed=("observed", "mean"),
                windows=("forecast", "size"),
            )
            .reset_index(drop=True)
        )
    table(
        t.groupby(t.id.str[0])[["error", "reference"]]
        .mean()
        .rename_axis("Squad")
        .reset_index()
    )
elif page == "Data quality":
    metrics = [
        "readiness",
        "sleep",
        "mood",
        "stress",
        "soreness",
        "fatigue",
        "sleep_quality",
    ]
    a = recent[recent.active > 0]
    cards(
        Active_days=len(a),
        Missing_readiness=a.readiness.isna().sum(),
        Duplicate_keys=history.duplicated(["date", "id"]).sum(),
        Zero_load=(a.load == 0).sum(),
    )
    st.subheader("Reporting coverage · 28 days")
    if len(a):
        chart(
            px.imshow(
                a[metrics].notna().groupby(a.id).mean(),
                range_color=[0, 1],
                color_continuous_scale="Teal",
                aspect="auto",
                text_auto=".0%",
                height=530,
            ),
            max(340, a.id.nunique() * 23),
        )
        table(a[metrics].describe().T.reset_index().round(2))
    st.caption(
        "Active days require a readiness entry in the trailing 28 days. This proxy excludes long absences. A zero load can reflect rest or missing information."
    )
    st.code(
        "Source → checksum → unique athlete × date → range checks → Parquet → dashboard"
    )
elif page == "Research":
    n, k, b, lo, hi = json.loads((root / "study.json").read_text())
    st.subheader("Does more sleep precede higher readiness?")
    cards(Paired_days=f"{n:,}", Athletes=k, Points_per_hour=f"{b:+.3f}")
    st.write(
        f"The estimated change per extra hour relative to an athlete’s usual sleep was {b:+.3f} points on the 10-point readiness scale (95% interval {lo:.3f} to {hi:.3f}). The interval includes zero. These data do not establish a clear association."
    )
    st.caption(
        "Linear regression with athlete fixed effects, current readiness and same-day load. Standard errors clustered by athlete. Complete consecutive days only. Self-report, missing observations and unmeasured schedules limit inference."
    )
    download(
        "Sleep and next-day readiness",
        "2020–21   /   Longitudinal analysis",
        [
            f"{n} paired days across {k} athletes. Complete cases only.",
            "Outcome: next-day readiness. Exposure: within-athlete sleep deviation.",
            "Controls: athlete fixed effects, current readiness and training load.",
            f"Estimate {b:.3f} per hour. Clustered 95% interval [{lo:.3f}, {hi:.3f}].",
            "The interval includes zero. Self-reports and scheduling may confound results.",
        ],
    )
    st.divider()
    st.subheader("Independent sleep study")
    r = read("rest")
    y = st.selectbox("Compare sleep with", ["handgrip_kg", "readiness", "caffeine_mg"])
    q = r.dropna(subset=["total_sleep_time", y])
    st.caption(
        f"{len(q)} paired observations · {q.id.nunique()} participants · REST only. Repeated measurements, descriptive comparison."
    )
    chart(
        px.scatter(
            q,
            x="total_sleep_time",
            y=y,
            opacity=0.55,
            labels={"total_sleep_time": "Sleep (minutes)"},
            color_discrete_sequence=["#56e5bb"],
        )
    )
