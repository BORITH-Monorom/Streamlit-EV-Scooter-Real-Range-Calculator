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

EV_MAINTENANCE_KHR_PER_100KM = 800.0
FUEL_MAINTENANCE_KHR_PER_100KM = 3200.0

BATTERY_REPLACEMENT_SPECS: dict[str, dict[str, float]] = {
    "Graphene / Lead-Acid": {
        "cost_khr_per_kwh": 280_000.0,
        "lifespan_km": 20_000.0,
    },
    "Lithium (LFP / NMC)": {
        "cost_khr_per_kwh": 650_000.0,
        "lifespan_km": 50_000.0,
    },
}

# Add or edit scooter models manually grouped by brand here (Cambodia market)
SCOOTER_MODELS_BY_BRAND: dict[str, list[dict]] = {
    "ONiON": [
        {
            "model": "X3",
            "voltage": 72.0,
            "ah": 45.0,
            "motor_w": 2000,
            "battery_type": "Graphene / Lead-Acid",
        },
        {
            "model": "X3 Pro (2 Battery)",
            "voltage": 72.0,
            "ah": 54.0,
            "motor_w": 2000,
            "battery_type": "Lithium (LFP / NMC)",
        },
        {
            "model": "X1",
            "voltage": 72.0,
            "ah": 20.0,
            "motor_w": 1200,
            "battery_type": "Graphene / Lead-Acid",
        },
    ],
    "Yadea": [
        {
            "model": "E8S Pro",
            "voltage": 72.0,
            "ah": 38.0,
            "motor_w": 2000,
            "battery_type": "Graphene / Lead-Acid",
        },
        {
            "model": "Voltguard 2",
            "voltage": 72.0,
            "ah": 38.0,
            "motor_w": 1500,
            "battery_type": "Graphene / Lead-Acid",
        },
        {
            "model": "T9",
            "voltage": 72.0,
            "ah": 38.0,
            "motor_w": 2300,
            "battery_type": "Graphene / Lead-Acid",
        },
        {
            "model": "Y1S",
            "voltage": 72.0,
            "ah": 30.0,
            "motor_w": 2000,
            "battery_type": "Lithium (LFP / NMC)",
        },
        {
            "model": "G5",
            "voltage": 60.0,
            "ah": 32.0,
            "motor_w": 2300,
            "battery_type": "Lithium (LFP / NMC)",
        },
        {
            "model": "DE3",
            "voltage": 48.0,
            "ah": 13.0,
            "motor_w": 500,
            "battery_type": "Graphene / Lead-Acid",
        },
    ],
    "Tailg": [
        {
            "model": "T72L / F55",
            "voltage": 72.0,
            "ah": 48.0,
            "motor_w": 2500,
            "battery_type": "Lithium (LFP / NMC)",
        },
        {
            "model": "GF51",
            "voltage": 60.0,
            "ah": 20.0,
            "motor_w": 800,
            "battery_type": "Graphene / Lead-Acid",
        },
        {
            "model": "TL-1500",
            "voltage": 60.0,
            "ah": 20.0,
            "motor_w": 1500,
            "battery_type": "Graphene / Lead-Acid",
        },
    ],
    "Aima": [
        {
            "model": "Liberty",
            "voltage": 72.0,
            "ah": 26.0,
            "motor_w": 1200,
            "battery_type": "Graphene / Lead-Acid",
        },
        {
            "model": "Q5 Hepburn",
            "voltage": 72.0,
            "ah": 30.0,
            "motor_w": 1200,
            "battery_type": "Lithium (LFP / NMC)",
        },
        {
            "model": "Luna",
            "voltage": 60.0,
            "ah": 20.0,
            "motor_w": 800,
            "battery_type": "Graphene / Lead-Acid",
        },
    ],
    "Luyuan": [
        {
            "model": "MOK / MYY",
            "voltage": 72.0,
            "ah": 23.0,
            "motor_w": 1500,
            "battery_type": "Graphene / Lead-Acid",
        },
    ],
}
