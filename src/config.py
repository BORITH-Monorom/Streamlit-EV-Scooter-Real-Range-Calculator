"""Configuration, presets, and Cambodia-specific constants."""

APP_TITLE = "EV Scooter Real Range Calculator"
APP_SUBTITLE = (
    "Estimate real-world electric scooter range, daily battery usage, "
    "and Cambodia electricity vs fuel savings."
)

REFERENCE_RIDER_WEIGHT_KG = 65.0
WEIGHT_SENSITIVITY_PER_KG = 0.004
DEFAULT_SPEED_KMH = 40
DEFAULT_DAILY_COMMUTE_KM = 20.0

# Usable capacity ratio before BMS cutoff & voltage sag
BATTERY_TYPES: dict[str, float] = {
    "Lithium (LFP / NMC)": 0.85,
    "Graphene / Lead-Acid": 0.68,
}

PASSENGER_PRESETS_KG: dict[str, float] = {
    "Solo (1 person ~65 kg)": 65.0,
    "With Passenger (2 people ~125 kg)": 125.0,
}

# Scooter size class by motor power (W).
# - max_kmh / default_kmh: cruising speed slider limits
# - consumption_factor: smaller, lighter scooters use less energy per km
#   (1.00 = full-size 72V 2000W scooter)
MOTOR_CLASSES: list[dict] = [
    {"max_w": 600, "max_kmh": 35, "default_kmh": 25, "consumption_factor": 0.55},
    {"max_w": 1000, "max_kmh": 45, "default_kmh": 32, "consumption_factor": 0.65},
    {"max_w": 1500, "max_kmh": 55, "default_kmh": 40, "consumption_factor": 0.82},
    {"max_w": 2000, "max_kmh": 70, "default_kmh": 45, "consumption_factor": 1.00},
    {"max_w": float("inf"), "max_kmh": 80, "default_kmh": 50, "consumption_factor": 1.05},
]
MIN_CRUISING_SPEED_KMH = 15

TERRAIN_FACTORS: dict[str, float] = {
    "Flat / Provincial Road": 1.00,
    "Phnom Penh Stop-and-Go Traffic": 1.18,
    "Bridges / Rough Roads / Heavy Load": 1.30,
}

# Cambodia energy, fuel, maintenance & battery replacement benchmarks
DEFAULT_EDC_RATE_KHR = 750.0
CHARGER_EFFICIENCY = 0.90
KHR_PER_USD = 4050.0
GAS_BIKE_L_PER_100KM = 2.2
DEFAULT_GAS_PRICE_KHR = 4000.0
DEFAULT_FUEL_BIKE_PRICE_USD = 2200.0

EV_MAINTENANCE_KHR_PER_100KM = 800.0
FUEL_MAINTENANCE_KHR_PER_100KM = 3200.0

BATTERY_REPLACEMENT_SPECS: dict[str, dict[str, float]] = {
    "Graphene / Lead-Acid": {
        "cost_khr_per_kwh": 280_000.0,
        "lifespan_km": 20_000.0,
        "charge_c_rate": 0.12,
        "charge_tail_hrs": 0.5,
    },
    "Lithium (LFP / NMC)": {
        "cost_khr_per_kwh": 650_000.0,
        "lifespan_km": 50_000.0,
        "charge_c_rate": 0.22,
        "charge_tail_hrs": 0.4,
    },
}

# Paste your published Google Sheets CSV URL here (or set GOOGLE_SHEET_CSV_URL in Streamlit Secrets / env)
# Leave empty ("") to use the local SCOOTER_MODELS_BY_BRAND fallback below.
GOOGLE_SHEET_CSV_URL = ""

# Official brand / Cambodia distributor reference websites
# Individual models can also override with their own "source_url" and "notes" keys.
BRAND_SOURCES: dict[str, dict[str, str]] = {
    "ONiON": {
        "distributor": "ONiON Mobility Cambodia",
        "url": "https://www.onionev.com/",
    },
    "Yadea": {
        "distributor": "Yadea Cambodia (P4V Co., Ltd.)",
        "url": "https://yadeacambodia.com/",
    },
    "Tailg": {
        "distributor": "TAILG Global / Mekong EV Cambodia",
        "url": "https://www.tailg.com/",
    },
    "Aima": {
        "distributor": "AIMA Cambodia (Phnom Penh Showroom)",
        "url": "https://aimacambodia.com/",
    },
    "Luyuan": {
        "distributor": "Luyuan Electric Vehicles",
        "url": "https://www.luyuangroup.com/",
    },
}

# Add or edit scooter models manually grouped by brand here (Cambodia market)
# price_usd values are approximate Cambodia retail guides and can be edited in the UI.
SCOOTER_MODELS_BY_BRAND: dict[str, list[dict]] = {
    "ONiON": [
        {
            "model": "X3",
            "voltage": 72.0,
            "ah": 45.0,
            "motor_w": 2000,
            "battery_type": "Graphene / Lead-Acid",
            "price_usd": 849.0,
        },
        {
            "model": "X3 Pro (2 Battery)",
            "voltage": 72.0,
            "ah": 54.0,
            "motor_w": 2000,
            "battery_type": "Lithium (LFP / NMC)",
            "price_usd": 1649.0,
        },
        {
            "model": "X1",
            "voltage": 72.0,
            "ah": 20.0,
            "motor_w": 1200,
            "battery_type": "Graphene / Lead-Acid",
            "price_usd": 699.0,
        },
    ],
    "Yadea": [
        {
            "model": "GS 70",
            "voltage": 72.0,
            "ah": 50.0,
            "motor_w": 2000,
            "battery_type": "Graphene / Lead-Acid",
            "price_usd": 1599.0,
        },
        {
            "model": "E8S Pro",
            "voltage": 72.0,
            "ah": 38.0,
            "motor_w": 2000,
            "battery_type": "Graphene / Lead-Acid",
            "price_usd": 1739.0,
        },
        {
            "model": "Voltguard 2",
            "voltage": 72.0,
            "ah": 38.0,
            "motor_w": 1500,
            "battery_type": "Graphene / Lead-Acid",
            "price_usd": 1450.0,
        },
        {
            "model": "T9",
            "voltage": 72.0,
            "ah": 38.0,
            "motor_w": 2300,
            "battery_type": "Graphene / Lead-Acid",
            "price_usd": 1400.0,
        },
        {
            "model": "Y1S",
            "voltage": 72.0,
            "ah": 30.0,
            "motor_w": 2000,
            "battery_type": "Lithium (LFP / NMC)",
            "price_usd": 1550.0,
        },
        {
            "model": "G5",
            "voltage": 60.0,
            "ah": 32.0,
            "motor_w": 2300,
            "battery_type": "Lithium (LFP / NMC)",
            "price_usd": 1309.0,
        },
        {
            "model": "DE3",
            "voltage": 48.0,
            "ah": 13.0,
            "motor_w": 500,
            "battery_type": "Graphene / Lead-Acid",
            "price_usd": 550.0,
        },
    ],
    "Tailg": [
        {
            "model": "T72L / F55",
            "voltage": 72.0,
            "ah": 48.0,
            "motor_w": 2500,
            "battery_type": "Lithium (LFP / NMC)",
            "price_usd": 1450.0,
        },
        {
            "model": "GF51",
            "voltage": 60.0,
            "ah": 20.0,
            "motor_w": 800,
            "battery_type": "Graphene / Lead-Acid",
            "price_usd": 750.0,
        },
        {
            "model": "TL-1500",
            "voltage": 60.0,
            "ah": 20.0,
            "motor_w": 1500,
            "battery_type": "Graphene / Lead-Acid",
            "price_usd": 890.0,
        },
    ],
    "Aima": [
        {
            "model": "Falcon S3",
            "voltage": 72.0,
            "ah": 26.0,
            "motor_w": 1200,
            "battery_type": "Graphene / Lead-Acid",
            "price_usd": 950.0,
        },
        {
            "model": "Liberty",
            "voltage": 72.0,
            "ah": 26.0,
            "motor_w": 1200,
            "battery_type": "Graphene / Lead-Acid",
            "price_usd": 950.0,
        },
        {
            "model": "Q5 Hepburn",
            "voltage": 72.0,
            "ah": 30.0,
            "motor_w": 1200,
            "battery_type": "Lithium (LFP / NMC)",
            "price_usd": 1150.0,
        },
        {
            "model": "Luna",
            "voltage": 60.0,
            "ah": 20.0,
            "motor_w": 800,
            "battery_type": "Graphene / Lead-Acid",
            "price_usd": 650.0,
        },
    ],
    "Luyuan": [
        {
            "model": "MOK / MYY",
            "voltage": 72.0,
            "ah": 23.0,
            "motor_w": 1500,
            "battery_type": "Graphene / Lead-Acid",
            "price_usd": 850.0,
        },
    ],
}
