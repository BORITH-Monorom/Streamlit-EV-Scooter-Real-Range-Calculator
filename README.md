# EV Scooter Real Range Calculator (Cambodia)

A Streamlit app that estimates the **real-world range** of electric scooters sold in Cambodia and compares **EV vs fuel bike running costs** in Riel (៛) and USD.

## Features

- **Brand → Model picker** with presets for ONiON, Yadea, Tailg, Aima, and Luyuan.
- **Battery type**: Graphene / Lead-Acid (~68% usable) vs Lithium (~85% usable).
- **Riding conditions**: cruising speed (limited by motor power, with Eco / Normal / Top Speed zones), solo or with a passenger, and Phnom Penh traffic or rough roads.
- **Cost comparison**: EDC electricity vs fuel, with an optional battery replacement and service cost, plus a 12-month cost chart.

## Run

```powershell
uv sync
uv run streamlit run streamlit_app.py
```

## Test

```powershell
uv run pytest
```

## Project Structure

```text
streamlit_app.py      # Streamlit UI only
src/config.py         # Scooter presets, prices, and tuning constants (edit here)
src/models.py         # Dataclasses: ScooterSpec, RangeEstimate
src/calculator.py     # Pure calculation logic (no Streamlit)
tests/                # Unit tests for calculator.py
```

## Adding / Updating Models via Google Sheets (No Redeploy Needed)

1. Open Google Sheets and import `data/scooters_template.csv` (**File → Import → Upload**).
2. Publish it as CSV: **File → Share → Publish to web → select your sheet → Comma-separated values (.csv) → Publish**, then copy the URL.
3. Paste that URL into **either**:
   - `GOOGLE_SHEET_CSV_URL` in `src/config.py`, **or**
   - Streamlit Community Cloud **App Settings → Secrets**:
     ```toml
     GOOGLE_SHEET_CSV_URL = "https://docs.google.com/spreadsheets/d/e/.../pub?output=csv"
     ```

The app caches the sheet for 5 minutes (`ttl=300`) and automatically falls back to the local presets in `src/config.py` if offline or not configured.

## How the Estimate Works

1. Battery energy = Voltage × Ah, then multiplied by the usable % for the battery type.
2. Energy per km comes from cruising speed and is scaled by scooter size (motor class), rider weight, and road type.
3. Range = usable energy ÷ energy per km.

> These figures are estimates for comparison, not guaranteed values. Real range also depends on battery age, tire pressure, and riding style.
