"""Optional local aggregate endpoints."""

from datetime import date
from fastapi import FastAPI
import duckdb

app = FastAPI(title="Athlete360")


@app.get("/daily")
def daily(day: date):
    with duckdb.connect() as db:
        row = db.execute(
            """SELECT count(readiness) AS reports, avg(readiness) AS readiness,
        avg(sleep) AS sleep_hours, sum(load) AS workload
        FROM 'tables/daily.parquet' WHERE date=?""",
            [day],
        )
        return dict(zip([x[0] for x in row.description], row.fetchone()))
