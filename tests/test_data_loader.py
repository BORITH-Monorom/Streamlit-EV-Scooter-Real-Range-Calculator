"""Unit tests for the Google Sheets CSV data loader."""

from pathlib import Path

import pandas as pd
import pytest

from src.data_loader import load_scooter_models, normalize_battery_type, parse_scooters_dataframe


def test_normalize_battery_type_handles_shorthand():
    assert normalize_battery_type("Lithium") == "Lithium (LFP / NMC)"
    assert normalize_battery_type("LFP") == "Lithium (LFP / NMC)"
    assert normalize_battery_type("Graphene") == "Graphene / Lead-Acid"
    assert normalize_battery_type("Lead-Acid") == "Graphene / Lead-Acid"


def test_parse_scooters_dataframe_valid_and_skips_invalid_rows():
    df = pd.DataFrame(
        [
            {
                "Brand": "ONiON",
                "Model": "X3",
                "Voltage": 72,
                "Ah": 45,
                "Motor_W": 2000,
                "Battery_Type": "Graphene",
                "Price_USD": 849,
                "Source_URL": "https://www.onionev.com/",
                "Notes": "Popular in Phnom Penh",
            },
            {
                "Brand": "",
                "Model": "MissingBrand",
                "Voltage": 60,
                "Ah": 20,
                "Motor_W": 1000,
                "Battery_Type": "Lithium",
                "Price_USD": 500,
                "Source_URL": "",
                "Notes": "",
            },
            {
                "Brand": "BadRow",
                "Model": "ZeroVolt",
                "Voltage": 0,
                "Ah": 20,
                "Motor_W": 1000,
                "Battery_Type": "Lithium",
                "Price_USD": 500,
                "Source_URL": "",
                "Notes": "",
            },
        ]
    )

    result = parse_scooters_dataframe(df)
    assert list(result.keys()) == ["ONiON"]
    assert len(result["ONiON"]) == 1
    item = result["ONiON"][0]
    assert item["model"] == "X3"
    assert item["battery_type"] == "Graphene / Lead-Acid"
    assert item["price_usd"] == 849.0
    assert item["source_url"] == "https://www.onionev.com/"
    assert item["notes"] == "Popular in Phnom Penh"


def test_parse_scooters_dataframe_raises_on_missing_columns():
    with pytest.raises(ValueError, match="missing required columns"):
        parse_scooters_dataframe(pd.DataFrame([{"brand": "ONiON"}]))


def test_load_scooter_models_from_local_csv_file():
    csv_path = Path("data/scooters_template.csv")
    models, source = load_scooter_models(csv_url=str(csv_path))
    assert source == "google_sheet"
    assert "ONiON" in models
    assert "Yadea" in models


def test_load_scooter_models_falls_back_when_empty_or_invalid():
    models, source = load_scooter_models(csv_url="")
    assert source == "local_fallback"
    assert "ONiON" in models

    models2, source2 = load_scooter_models(csv_url="nonexistent_file_12345.csv")
    assert source2 == "local_fallback"
    assert "ONiON" in models2
