# Athlete360

A personal research project exploring training and recovery in women's soccer. Two seasons, 50 athlete aliases and 16,997 readiness observations.

![Movement workspace](docs/preview.jpg)

## Local use

Use Python 3.13 in this folder.

    python -m pip install -r requirements.txt
    python -m streamlit run app.py --server.address 127.0.0.1

Open http://localhost:8501. Start with 23 August 2021. Compare daily check-ins with the prior four weeks and export a PDF. Movement replay aligns six GPS tracks over their common clock window. Drag to rotate or use the arrow keys on the pitch. Select a marker or row, scrub the speed chart, or jump to the next threshold crossing. The raised ribbon encodes speed above the selected path. Density shows the selected recording across the shared window. The pitch origin and orientation are estimates. Forecast lab compares three outcomes against simple baselines.

## Deployment

Use app.py as the Streamlit entry point with Python 3.13. Include tables/, .streamlit/config.toml, athlete360/ and requirements.txt. Keep data/ excluded. The app reads local tables without credentials or API dependencies. The optional deploy/Dockerfile serves port 8501. For an independent aggregate API, install development dependencies and run python -m uvicorn athlete360.api:app. Documentation is at /docs on port 8000.

## Rebuild from source

    python -m pip install -r tests/requirements-dev.txt
    python pipeline/gps.py
    python pipeline/build.py
    python pipeline/rest.py
    python -m pytest -q

The GPS downloader uses HTTP range requests for six files from the Team A 2020 archive. The build incorporates these recordings. REST is independent. CI tests the bundled snapshot.

## Data handling

Public archives → local validation → pseudonymous Parquet tables → read-only dashboard and PDF exports. Two of 16,265 sessions failed duration, exertion or product checks and were isolated in data/quarantine.csv. Original daily totals remain independent. The published tables exclude raw identifiers, questionnaire comments and absolute GPS coordinates. Pseudonyms may be linkable to public data. Never add confidential records.

[Research and forecast audit](docs/RESEARCH.md)

## Attribution

- Midoglu et al., [SoccerMon](https://doi.org/10.5281/zenodo.10033832). Reshaped observations, replaced identifiers, summarized reports, transformed movement coordinates and derived features.
- Boeker et al., [Exploring Sleep Patterns and Influencing Factors in Elite Female Football Athletes](https://doi.org/10.5281/zenodo.11218831). Selected and normalized sleep, caffeine, grip and readiness measurements.

Both datasets and their adapted tables are available under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Independent analysis.
