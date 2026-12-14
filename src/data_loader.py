"""Load scooter models from a published Google Sheets CSV with local fallback."""

import os

import pandas as pd

from src.config import BATTERY_TYPES, GOOGLE_SHEET_CSV_URL, SCOOTER_MODELS_BY_BRAND

REQUIRED_COLUMNS = {"brand", "model", "voltage", "ah", "motor_w", "battery_type"}


def normalize_battery_type(raw_value: str) -> str:
    """Normalize shorthand battery names typed in Google Sheets to valid keys."""
    text = str(raw_value).strip()
    if text in BATTERY_TYPES:
        return text
    lower = text.lower()
    if "lith" in lower or "lfp" in lower or "nmc" in lower:
        return "Lithium (LFP / NMC)"
    return "Graphene / Lead-Acid"


def parse_scooters_dataframe(df: pd.DataFrame) -> dict[str, list[dict]]:
    """Convert a DataFrame of scooter rows into the Brand -> Models dict structure."""
    if df.empty:
        return {}

    normalized_df = df.copy()
    normalized_df.columns = [str(col).strip().lower() for col in normalized_df.columns]

    if not REQUIRED_COLUMNS.issubset(set(normalized_df.columns)):
        missing = sorted(REQUIRED_COLUMNS - set(normalized_df.columns))
        raise ValueError(f"Google Sheet is missing required columns: {', '.join(missing)}")

    models_by_brand: dict[str, list[dict]] = {}

    for _, row in normalized_df.iterrows():
        brand = str(row.get("brand", "")).strip()
        model = str(row.get("model", "")).strip()
        if not brand or brand.lower() == "nan" or not model or model.lower() == "nan":
            continue

        try:
            voltage = float(row["voltage"])
            ah = float(row["ah"])
            motor_w = int(float(row["motor_w"]))
        except (TypeError, ValueError):
            continue

        if voltage <= 0 or ah <= 0 or motor_w <= 0:
            continue

        price_raw = row.get("price_usd", 0.0)
        try:
            price_usd = float(price_raw) if pd.notna(price_raw) and str(price_raw).strip() != "" else 0.0
        except (TypeError, ValueError):
            price_usd = 0.0

        entry: dict = {
            "model": model,
            "voltage": voltage,
            "ah": ah,
            "motor_w": motor_w,
            "battery_type": normalize_battery_type(row.get("battery_type", "")),
            "price_usd": max(0.0, price_usd),
        }

        source_url = row.get("source_url")
        if pd.notna(source_url) and str(source_url).strip():
            entry["source_url"] = str(source_url).strip()

        notes = row.get("notes")
        if pd.notna(notes) and str(notes).strip():
            entry["notes"] = str(notes).strip()

        models_by_brand.setdefault(brand, []).append(entry)

    return models_by_brand


def load_scooter_models(csv_url: str | None = None) -> tuple[dict[str, list[dict]], str]:
    """Load scooter models from a Google Sheets CSV URL, falling back to local config.

    Returns (models_by_brand, source) where source is "google_sheet" or "local_fallback".
    """
    resolved_url = (csv_url or os.getenv("GOOGLE_SHEET_CSV_URL") or GOOGLE_SHEET_CSV_URL).strip()
    if not resolved_url:
        return SCOOTER_MODELS_BY_BRAND, "local_fallback"

    try:
        df = pd.read_csv(resolved_url)
        parsed = parse_scooters_dataframe(df)
        if parsed:
            return parsed, "google_sheet"
    except Exception:
        pass

    return SCOOTER_MODELS_BY_BRAND, "local_fallback"
