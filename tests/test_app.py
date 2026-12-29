from streamlit.testing.v1 import AppTest
import pandas as pd


def test_views():
    app = AppTest.from_file("app.py", default_timeout=50).run()
    assert not app.exception
    for page in app.radio[0].options:
        app.radio[0].set_value(page).run()
        assert not app.exception, page


def test_dates():
    d = pd.read_parquet("tables/daily.parquet")
    assert not d.duplicated(["id", "date"]).any()
    assert d.loc[d.date < "2021", "pred_readiness"].isna().all()
    assert (
        d.groupby("id").readiness.shift(-1).fillna(-1) == d.actual_readiness.fillna(-1)
    ).all()
    assert d.injury.sum() == 162


def test_filters():
    from datetime import date

    a = AppTest.from_file("app.py", default_timeout=50).run()
    a.radio[0].set_value("Daily overview").run()
    a.selectbox[0].set_value("Both").run()
    for page in ["Training load", "Forecast lab", "Data quality", "Daily overview"]:
        a.radio[0].set_value(page).run()
        assert not a.exception
        if page == "Forecast lab":
            for target in ["fatigue", "injury"]:
                next(x for x in a.selectbox if x.label == "Outcome").set_value(
                    target
                ).run()
                assert not a.exception
    a.date_input[0].set_value(date(2020, 1, 1)).run()
    assert not a.exception
    a.radio[0].set_value("Training load").run()
    assert not a.exception
