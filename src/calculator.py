"""Pure Python calculation logic for EV scooter real-world range and costs."""

from src.config import (
    BATTERY_REPLACEMENT_SPECS,
    BATTERY_TYPES,
    CHARGER_EFFICIENCY,
    DEFAULT_DAILY_COMMUTE_KM,
    DEFAULT_EDC_RATE_KHR,
    DEFAULT_GAS_PRICE_KHR,
    DEFAULT_SPEED_KMH,
    EV_MAINTENANCE_KHR_PER_100KM,
    FUEL_MAINTENANCE_KHR_PER_100KM,
    GAS_BIKE_L_PER_100KM,
    KHR_PER_USD,
    MIN_CRUISING_SPEED_KMH,
    MOTOR_CLASSES,
    REFERENCE_RIDER_WEIGHT_KG,
    TERRAIN_FACTORS,
    WEIGHT_SENSITIVITY_PER_KG,
)

FUEL_REFERENCE_SPEED_KMH = 40.0
from src.models import RangeEstimate, ScooterSpec


def validate_scooter_spec(spec: ScooterSpec) -> None:
    """Validate scooter specification inputs."""
    if spec.voltage <= 0:
        raise ValueError("Battery voltage must be greater than zero.")
    if spec.ah <= 0:
        raise ValueError("Battery capacity (Ah) must be greater than zero.")
    if spec.motor_w <= 0:
        raise ValueError("Motor power (W) must be greater than zero.")
    if spec.battery_type not in BATTERY_TYPES:
        raise ValueError(f"Unsupported battery type: {spec.battery_type}")


def calculate_battery_wh(voltage: float, ah: float) -> float:
    """Calculate total battery energy in Watt-hours (Wh)."""
    return voltage * ah


def get_motor_class(motor_w: int) -> dict:
    """Return the scooter size class (speed limits + consumption factor) for a motor."""
    if motor_w <= 0:
        raise ValueError("Motor power (W) must be greater than zero.")
    for motor_class in MOTOR_CLASSES:
        if motor_w <= motor_class["max_w"]:
            return motor_class
    return MOTOR_CLASSES[-1]


def get_speed_limits_for_motor(motor_w: int) -> tuple[int, int, int]:
    """Return (min_kmh, max_kmh, default_kmh) realistic for a motor's wattage."""
    motor_class = get_motor_class(motor_w)
    return (MIN_CRUISING_SPEED_KMH, motor_class["max_kmh"], motor_class["default_kmh"])


def get_speed_zone_info(speed_kmh: int, min_speed: int, max_speed: int) -> tuple[str, int, int]:
    """Return (active_mode_label, eco_max_kmh, normal_max_kmh) for a speed slider."""
    span = max_speed - min_speed
    eco_max = min_speed + round(span * 0.32)
    normal_max = min_speed + round(span * 0.70)

    if speed_kmh <= eco_max:
        mode = "Eco"
    elif speed_kmh <= normal_max:
        mode = "Normal"
    else:
        mode = "Top Speed"

    return (mode, eco_max, normal_max)


def calculate_weight_factor(rider_weight_kg: float) -> float:
    """Compute consumption multiplier based on rider weight relative to 65 kg."""
    if rider_weight_kg <= 0:
        raise ValueError("Rider weight must be greater than zero.")
    factor = 1.0 + (rider_weight_kg - REFERENCE_RIDER_WEIGHT_KG) * WEIGHT_SENSITIVITY_PER_KG
    return max(0.75, factor)


def base_wh_per_km_for_speed(speed_kmh: float) -> float:
    """Estimate baseline Wh/km for a full-size (72V 2000W) scooter at a cruising speed."""
    if speed_kmh <= 0:
        raise ValueError("Speed must be greater than zero.")
    return 14.0 + 0.35 * speed_kmh + 0.0065 * (speed_kmh**2)


def fuel_speed_factor(speed_kmh: float) -> float:
    """Fuel bike consumption multiplier vs 40 km/h.

    Small petrol engines are least efficient when crawling (low gears, idling)
    and rise gently at high speed: ~1.9 L at 25 km/h, 2.2 L at 40, ~3.3 L at 80.
    """
    if speed_kmh <= 0:
        raise ValueError("Speed must be greater than zero.")
    if speed_kmh <= FUEL_REFERENCE_SPEED_KMH:
        return max(0.85, 1.0 - 0.006 * (FUEL_REFERENCE_SPEED_KMH - speed_kmh))
    return 1.0 + 0.0003 * (speed_kmh - FUEL_REFERENCE_SPEED_KMH) ** 2


def estimate_range_from_consumption(
    usable_wh: float,
    base_wh_per_km: float,
    rider_weight_kg: float = REFERENCE_RIDER_WEIGHT_KG,
    terrain: str = "Flat / Provincial Road",
) -> tuple[float, float]:
    """Return (estimated_range_km, effective_wh_per_km) for given conditions."""
    if terrain not in TERRAIN_FACTORS:
        raise ValueError(f"Unsupported terrain: {terrain}")

    weight_factor = calculate_weight_factor(rider_weight_kg)
    terrain_factor = TERRAIN_FACTORS[terrain]

    effective_wh_per_km = base_wh_per_km * weight_factor * terrain_factor
    return usable_wh / effective_wh_per_km, effective_wh_per_km


def calculate_scooter_range(
    spec: ScooterSpec,
    speed_kmh: float = DEFAULT_SPEED_KMH,
    rider_weight_kg: float = REFERENCE_RIDER_WEIGHT_KG,
    terrain: str = "Flat / Provincial Road",
    daily_commute_km: float = DEFAULT_DAILY_COMMUTE_KM,
    edc_rate_khr: float = DEFAULT_EDC_RATE_KHR,
    gas_price_khr: float = DEFAULT_GAS_PRICE_KHR,
    include_battery_and_service: bool = True,
) -> RangeEstimate:
    """Calculate battery Wh, real-world range, and Cambodia charging vs gas costs."""
    validate_scooter_spec(spec)
    if daily_commute_km <= 0:
        raise ValueError("Daily commute must be greater than zero.")

    usable_ratio = BATTERY_TYPES[spec.battery_type]
    total_wh = calculate_battery_wh(spec.voltage, spec.ah)
    usable_wh = total_wh * usable_ratio

    size_factor = get_motor_class(spec.motor_w)["consumption_factor"]
    scooter_base = base_wh_per_km_for_speed(speed_kmh) * size_factor
    estimated_km, estimated_wh_km = estimate_range_from_consumption(
        usable_wh,
        scooter_base,
        rider_weight_kg=rider_weight_kg,
        terrain=terrain,
    )

    total_kwh = total_wh / 1000.0
    recharged_kwh = (usable_wh / 1000.0) / CHARGER_EFFICIENCY
    charge_cost_khr = recharged_kwh * edc_rate_khr
    charge_cost_usd = charge_cost_khr / KHR_PER_USD

    battery_spec = BATTERY_REPLACEMENT_SPECS[spec.battery_type]
    charge_time_hours = (usable_ratio / battery_spec["charge_c_rate"]) + battery_spec["charge_tail_hrs"]
    battery_replacement_khr = total_kwh * battery_spec["cost_khr_per_kwh"]
    ev_battery_reserve_per_100km_khr = battery_replacement_khr / (battery_spec["lifespan_km"] / 100.0)

    ev_energy_per_100km_khr = (100.0 / estimated_km) * charge_cost_khr
    fuel_load_factor = (
        calculate_weight_factor(rider_weight_kg) * TERRAIN_FACTORS[terrain] * fuel_speed_factor(speed_kmh)
    )
    fuel_energy_per_100km_khr = GAS_BIKE_L_PER_100KM * fuel_load_factor * gas_price_khr

    if include_battery_and_service:
        ev_cost_per_100km_khr = (
            ev_energy_per_100km_khr + ev_battery_reserve_per_100km_khr + EV_MAINTENANCE_KHR_PER_100KM
        )
        gas_cost_per_100km_khr = fuel_energy_per_100km_khr + FUEL_MAINTENANCE_KHR_PER_100KM
    else:
        ev_cost_per_100km_khr = ev_energy_per_100km_khr
        gas_cost_per_100km_khr = fuel_energy_per_100km_khr

    savings_per_100km_khr = gas_cost_per_100km_khr - ev_cost_per_100km_khr
    days_per_charge = estimated_km / daily_commute_km

    return RangeEstimate(
        total_wh=round(total_wh, 1),
        usable_wh=round(usable_wh, 1),
        usable_pct=int(round(usable_ratio * 100)),
        estimated_range_km=round(estimated_km, 1),
        estimated_wh_per_km=round(estimated_wh_km, 1),
        charge_cost_khr=round(charge_cost_khr, 0),
        charge_cost_usd=round(charge_cost_usd, 2),
        charge_time_hours=round(charge_time_hours, 1),
        ev_cost_per_100km_khr=round(ev_cost_per_100km_khr, 0),
        gas_cost_per_100km_khr=round(gas_cost_per_100km_khr, 0),
        savings_per_100km_khr=round(savings_per_100km_khr, 0),
        ev_battery_reserve_per_100km_khr=round(ev_battery_reserve_per_100km_khr, 0),
        ev_service_per_100km_khr=EV_MAINTENANCE_KHR_PER_100KM,
        fuel_service_per_100km_khr=FUEL_MAINTENANCE_KHR_PER_100KM,
        days_per_charge=round(days_per_charge, 1),
    )
