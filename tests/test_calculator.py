"""Unit tests for Cambodia EV scooter range & cost calculation logic."""

import pytest

from src.calculator import (
    calculate_battery_wh,
    calculate_scooter_range,
    fuel_speed_factor,
    get_speed_limits_for_motor,
)
from src.models import ScooterSpec


def test_onion_x3_graphene_vs_lithium():
    graphene_spec = ScooterSpec(
        brand="Onion",
        model="X3",
        voltage=72.0,
        ah=45.0,
        motor_w=2000,
        battery_type="Graphene / Lead-Acid",
    )
    lithium_spec = ScooterSpec(
        brand="Onion",
        model="X3",
        voltage=72.0,
        ah=45.0,
        motor_w=2000,
        battery_type="Lithium (LFP / NMC)",
    )

    g_res = calculate_scooter_range(
        graphene_spec, speed_kmh=40.0, rider_weight_kg=65.0, include_battery_and_service=False
    )
    l_res = calculate_scooter_range(
        lithium_spec, speed_kmh=40.0, rider_weight_kg=65.0, include_battery_and_service=False
    )

    assert g_res.total_wh == 3240.0
    assert g_res.usable_pct == 68
    assert l_res.usable_pct == 85
    assert l_res.charge_time_hours < g_res.charge_time_hours
    assert g_res.estimated_range_km < l_res.estimated_range_km
    assert g_res.charge_cost_khr == pytest.approx(1836.0, abs=1.0)
    assert g_res.ev_cost_per_100km_khr == pytest.approx(l_res.ev_cost_per_100km_khr, abs=5.0)
    assert g_res.savings_per_100km_khr > 0

    g_total = calculate_scooter_range(
        graphene_spec, speed_kmh=40.0, rider_weight_kg=65.0, include_battery_and_service=True
    )
    l_total = calculate_scooter_range(
        lithium_spec, speed_kmh=40.0, rider_weight_kg=65.0, include_battery_and_service=True
    )
    assert g_total.ev_battery_reserve_per_100km_khr > l_total.ev_battery_reserve_per_100km_khr
    assert g_total.ev_cost_per_100km_khr > l_total.ev_cost_per_100km_khr


def test_passenger_and_phnom_penh_traffic_reduce_range():
    spec = ScooterSpec(
        brand="Onion",
        model="X3",
        voltage=72.0,
        ah=45.0,
        motor_w=2000,
        battery_type="Graphene / Lead-Acid",
    )
    solo_flat = calculate_scooter_range(
        spec,
        speed_kmh=40.0,
        rider_weight_kg=65.0,
        terrain="Flat / Provincial Road",
    )
    passenger_traffic = calculate_scooter_range(
        spec,
        speed_kmh=40.0,
        rider_weight_kg=125.0,
        terrain="Phnom Penh Stop-and-Go Traffic",
    )

    assert passenger_traffic.estimated_range_km < solo_flat.estimated_range_km


def test_calculate_battery_wh():
    assert calculate_battery_wh(72.0, 45.0) == 3240.0


def test_speed_limits_scale_with_motor():
    assert get_speed_limits_for_motor(500) == (15, 35, 25)
    assert get_speed_limits_for_motor(1500) == (15, 55, 40)
    assert get_speed_limits_for_motor(2000) == (15, 70, 45)
    assert get_speed_limits_for_motor(2500) == (15, 80, 50)


def test_small_scooter_range_is_realistic():
    # Yadea DE3 (48V 13Ah, 500W) riders report roughly 25-40 km
    small = ScooterSpec(
        brand="Yadea", model="DE3", voltage=48.0, ah=13.0, motor_w=500, battery_type="Graphene / Lead-Acid"
    )
    result = calculate_scooter_range(small, speed_kmh=25.0)
    assert 25.0 <= result.estimated_range_km <= 40.0


def test_smaller_motor_uses_less_energy_per_km():
    big = ScooterSpec(brand="A", model="Big", voltage=60.0, ah=20.0, motor_w=2000)
    small = ScooterSpec(brand="A", model="Small", voltage=60.0, ah=20.0, motor_w=800)
    big_res = calculate_scooter_range(big, speed_kmh=30.0)
    small_res = calculate_scooter_range(small, speed_kmh=30.0)
    assert small_res.estimated_wh_per_km < big_res.estimated_wh_per_km
    assert small_res.estimated_range_km > big_res.estimated_range_km


def test_fuel_bike_consumption_is_realistic_across_speeds():
    assert fuel_speed_factor(40.0) == 1.0
    assert 2.2 * fuel_speed_factor(25.0) == pytest.approx(2.0, abs=0.15)
    assert 3.0 <= 2.2 * fuel_speed_factor(80.0) <= 3.6


def test_invalid_inputs_raise_value_error():
    with pytest.raises(ValueError):
        calculate_scooter_range(
            ScooterSpec(
                brand="Test",
                model="Bad",
                voltage=0.0,
                ah=45.0,
                motor_w=2000,
            )
        )

    with pytest.raises(ValueError):
        calculate_scooter_range(
            ScooterSpec(
                brand="Test",
                model="BadBattery",
                voltage=72.0,
                ah=45.0,
                motor_w=2000,
                battery_type="Unknown",
            )
        )
