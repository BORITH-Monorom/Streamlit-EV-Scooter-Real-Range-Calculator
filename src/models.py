"""Typed data models for EV scooter specs and range estimates."""

from dataclasses import dataclass


@dataclass(frozen=True)
class ScooterSpec:
    """Specifications for an electric scooter model."""

    brand: str
    model: str
    voltage: float
    ah: float
    motor_w: int
    battery_type: str = "Lithium (LFP / NMC)"
    price_usd: float = 0.0


@dataclass(frozen=True)
class RangeEstimate:
    """Calculated battery energy, realistic range, and cost comparison."""

    total_wh: float
    usable_wh: float
    usable_pct: int
    estimated_range_km: float
    estimated_wh_per_km: float
    charge_cost_khr: float
    charge_cost_usd: float
    charge_time_hours: float
    ev_cost_per_100km_khr: float
    gas_cost_per_100km_khr: float
    savings_per_100km_khr: float
    ev_battery_reserve_per_100km_khr: float
    ev_service_per_100km_khr: float
    fuel_service_per_100km_khr: float
    days_per_charge: float
