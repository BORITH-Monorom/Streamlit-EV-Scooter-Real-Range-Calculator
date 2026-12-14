"""Mobile-friendly Streamlit UI for Cambodia EV Scooter Real Range & Cost."""

import math

import pandas as pd
import streamlit as st

from src.calculator import (
    calculate_scooter_range,
    get_speed_limits_for_motor,
    get_speed_zone_info,
)
from src.config import (
    APP_TITLE,
    BATTERY_TYPES,
    DEFAULT_DAILY_COMMUTE_KM,
    DEFAULT_EDC_RATE_KHR,
    DEFAULT_GAS_PRICE_KHR,
    KHR_PER_USD,
    PASSENGER_PRESETS_KG,
    SCOOTER_MODELS_BY_BRAND,
    TERRAIN_FACTORS,
)
from src.i18n import t, t_option
from src.models import ScooterSpec

st.set_page_config(page_title=APP_TITLE, page_icon="⚡", layout="wide")

st.markdown(
    """
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Kantumruy+Pro:wght@400;500;600;700&display=swap" rel="stylesheet">
    <style>
    html, body, .stApp,
    .stApp h1, .stApp h2, .stApp h3, .stApp h4,
    .stApp p, .stApp label, .stApp input, .stApp button,
    .stApp [data-testid="stMarkdownContainer"],
    .stApp [data-testid="stMetricLabel"],
    .stApp [data-testid="stMetricValue"],
    .stApp [data-testid="stMetricDelta"],
    .stApp [data-baseweb="select"],
    .stApp [data-baseweb="select"] * {
        font-family: 'Kantumruy Pro', 'Noto Sans Khmer', sans-serif !important;
    }
    .stApp [data-testid="stIconMaterial"],
    .stApp .material-symbols-rounded {
        font-family: 'Material Symbols Rounded' !important;
    }
    .hero-card {
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
        color: #f8fafc;
        padding: 1.25rem 1.5rem;
        border-radius: 14px;
        margin: 0.5rem 0 1rem 0;
        border: 1px solid #334155;
        font-family: 'Kantumruy Pro', 'Noto Sans Khmer', sans-serif !important;
    }
    .hero-label {
        font-size: 0.85rem;
        color: #94a3b8;
        letter-spacing: 0.03em;
        margin-bottom: 0.65rem;
        line-height: 1.4;
    }
    .hero-grid {
        display: flex;
        flex-wrap: wrap;
        gap: 1.5rem;
        align-items: baseline;
    }
    .hero-stat-title {
        font-size: 0.85rem;
        color: #94a3b8;
        margin-bottom: 0.2rem;
    }
    .hero-value {
        font-size: 2.35rem;
        font-weight: 700;
        line-height: 1.15;
        color: #38bdf8;
    }
    .hero-value-secondary {
        font-size: 1.65rem;
        font-weight: 600;
        line-height: 1.15;
        color: #f8fafc;
    }
    .hero-sub {
        font-size: 0.9rem;
        color: #cbd5e1;
        margin-top: 0.75rem;
        line-height: 1.5;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

header_col, lang_col = st.columns([4, 1])

# Read URL query parameters once on initial page load so shared links restore exact state
url_params = dict(st.query_params) if not st.session_state.get("_url_loaded") else {}
st.session_state["_url_loaded"] = True


def _parse_float(value: str | None, fallback: float, min_val: float, max_val: float) -> float:
    if value is None:
        return fallback
    try:
        parsed = float(value)
    except ValueError:
        return fallback
    return max(min_val, min(max_val, parsed))


init_lang_label = "ខ្មែរ" if url_params.get("lang") == "km" else "EN"

with lang_col:
    selected_lang = st.segmented_control(
        "Language",
        options=["EN", "ខ្មែរ"],
        default=init_lang_label,
        label_visibility="collapsed",
        key="lang_switcher",
    )
lang = "km" if selected_lang == "ខ្មែរ" else "en"

with header_col:
    st.title(f"⚡ {t('app_title', lang)}")
    st.caption(t("app_subtitle", lang))

# Top quick controls (mobile-friendly: Brand -> Model -> Battery -> Load)
brand_options = list(SCOOTER_MODELS_BY_BRAND.keys()) + ["Custom Specs"]
init_brand = url_params.get("brand")
init_brand_idx = brand_options.index(init_brand) if init_brand in brand_options else 0

top_c1, top_c2, top_c3, top_c4 = st.columns([1, 1.2, 1, 1])
with top_c1:
    selected_brand = st.selectbox(
        t("brand", lang),
        options=brand_options,
        index=init_brand_idx,
        format_func=lambda x: t_option(x, lang),
    )

if selected_brand != "Custom Specs":
    brand_models = SCOOTER_MODELS_BY_BRAND[selected_brand]
    model_labels = [
        f"{m['model']} ({m['voltage']:g}V {m['ah']:g}Ah · {m['motor_w']}W)"
        for m in brand_models
    ]
    model_names = [m["model"] for m in brand_models]
    init_model = url_params.get("model")
    init_model_idx = model_names.index(init_model) if init_model in model_names else 0
    with top_c2:
        selected_model_label = st.selectbox(t("model", lang), options=model_labels, index=init_model_idx)
    preset = brand_models[model_labels.index(selected_model_label)]
    brand_val = selected_brand
    model_val = preset["model"]
    volt_val = float(preset["voltage"])
    ah_val = float(preset["ah"])
    motor_val = int(preset["motor_w"])
    battery_default = preset["battery_type"]
else:
    with top_c2:
        st.selectbox(t("model", lang), options=[t("custom", lang)], disabled=True)
    brand_val = t("custom", lang)
    model_val = "Scooter"
    volt_val = _parse_float(url_params.get("v"), 72.0, 12.0, 200.0)
    ah_val = _parse_float(url_params.get("ah"), 45.0, 5.0, 300.0)
    motor_val = int(_parse_float(url_params.get("w"), 2000.0, 250.0, 20000.0))
    battery_default = "Graphene / Lead-Acid"

battery_options = list(BATTERY_TYPES.keys())
url_battery = url_params.get("battery")
init_battery = url_battery if url_battery in battery_options else battery_default

load_options = list(PASSENGER_PRESETS_KG.keys())
url_load = url_params.get("load")
init_load_idx = load_options.index(url_load) if url_load in load_options else 0

with top_c3:
    battery_type = st.selectbox(
        t("battery_type", lang),
        options=battery_options,
        index=battery_options.index(init_battery),
        format_func=lambda x: t_option(x, lang),
    )
with top_c4:
    passenger_mode = st.selectbox(
        t("riding_load", lang),
        options=load_options,
        index=init_load_idx,
        format_func=lambda x: t_option(x, lang),
    )

rider_weight_kg = PASSENGER_PRESETS_KG[passenger_mode]

# Detailed controls in a clean 2-column section below, or defaults ready for instant calculation
left_col, right_col = st.columns([1, 1.4], gap="large")

with left_col:
    with st.expander(t("edit_specs_expander", lang), expanded=(selected_brand == "Custom Specs")):
        c_b1, c_b2 = st.columns(2)
        with c_b1:
            voltage = st.number_input(t("voltage", lang), min_value=12.0, max_value=200.0, value=volt_val, step=12.0)
            motor_w = st.number_input(t("motor", lang), min_value=250, max_value=20000, value=motor_val, step=250)
            edc_rate_khr = st.number_input(
                t("edc_rate", lang), min_value=100.0, max_value=3000.0, value=DEFAULT_EDC_RATE_KHR, step=50.0
            )
        with c_b2:
            ah = st.number_input(t("capacity", lang), min_value=5.0, max_value=300.0, value=ah_val, step=5.0)
            gas_price_khr = st.number_input(
                t("fuel_price", lang), min_value=1000.0, max_value=10000.0, value=DEFAULT_GAS_PRICE_KHR, step=100.0
            )

    min_speed, max_speed, default_speed = get_speed_limits_for_motor(int(motor_w))
    init_speed = int(_parse_float(url_params.get("speed"), float(default_speed), float(min_speed), float(max_speed)))

    terrain_options = list(TERRAIN_FACTORS.keys())
    url_terrain = url_params.get("terrain")
    init_terrain_idx = terrain_options.index(url_terrain) if url_terrain in terrain_options else 0
    init_commute = _parse_float(url_params.get("commute"), DEFAULT_DAILY_COMMUTE_KM, 1.0, 200.0)
    init_bs = url_params.get("bs", "1") != "0"

    with st.container(border=True):
        st.subheader(t("riding_conditions", lang))
        speed_kmh = st.slider(
            t("cruising_speed", lang, max_speed=max_speed, motor_w=int(motor_w)),
            min_value=min_speed,
            max_value=max_speed,
            value=init_speed,
            step=1,
            key=f"speed_slider_{int(motor_w)}",
        )
        active_mode, eco_max, normal_max = get_speed_zone_info(speed_kmh, min_speed, max_speed)
        st.caption(
            t(
                "speed_zones",
                lang,
                mode=t_option(active_mode, lang),
                min_s=min_speed,
                eco_max=eco_max,
                norm_min=eco_max + 1,
                norm_max=normal_max,
                top_min=normal_max + 1,
                max_s=max_speed,
            )
        )
        terrain = st.selectbox(
            t("road_traffic", lang),
            options=terrain_options,
            index=init_terrain_idx,
            format_func=lambda x: t_option(x, lang),
        )
        daily_commute_km = st.number_input(
            t("daily_commute", lang), min_value=1.0, max_value=200.0, value=init_commute, step=5.0
        )
        include_battery_and_service = st.toggle(
            t("include_batt_service", lang),
            value=init_bs,
            help=t("include_batt_service_help", lang),
        )

active_spec = ScooterSpec(
    brand=brand_val,
    model=model_val,
    voltage=voltage,
    ah=ah,
    motor_w=int(motor_w),
    battery_type=battery_type,
)

estimate = calculate_scooter_range(
    active_spec,
    speed_kmh=float(speed_kmh),
    rider_weight_kg=rider_weight_kg,
    terrain=terrain,
    daily_commute_km=daily_commute_km,
    edc_rate_khr=edc_rate_khr,
    gas_price_khr=gas_price_khr,
    include_battery_and_service=include_battery_and_service,
)

with right_col:
    if estimate.days_per_charge >= 1:
        charge_title = t("charge_every", lang)
        charge_value = t("days_value", lang, days=estimate.days_per_charge)
    else:
        charges_per_day = math.ceil(daily_commute_km / estimate.estimated_range_km)
        charge_title = t("charges_needed", lang)
        charge_value = t("charges_per_day_value", lang, count=charges_per_day)

    st.markdown(
        f"""
        <div class="hero-card">
            <div class="hero-label">{active_spec.brand} {active_spec.model} · {t_option(battery_type, lang)} ({estimate.usable_pct}% {t("usable", lang)})</div>
            <div class="hero-grid">
                <div>
                    <div class="hero-stat-title">{t("real_range", lang)}</div>
                    <div class="hero-value">{estimate.estimated_range_km:.1f} km</div>
                </div>
                <div>
                    <div class="hero-stat-title">{t("one_full_charge", lang)}</div>
                    <div class="hero-value-secondary">{estimate.charge_cost_khr:,.0f} ៛ <span style="font-size:0.95rem;color:#94a3b8;">(${estimate.charge_cost_usd:.2f})</span></div>
                </div>
                <div>
                    <div class="hero-stat-title">{charge_title}</div>
                    <div class="hero-value-secondary">{charge_value}</div>
                </div>
            </div>
            <div class="hero-sub">
                {speed_kmh} km/h ({t_option(active_mode, lang)}) · {t_option(terrain, lang)} · {t("battery_label", lang, kwh=estimate.total_wh / 1000)}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    monthly_km = daily_commute_km * 30.0
    yearly_savings_khr = (monthly_km * 12 / 100.0) * estimate.savings_per_100km_khr
    yearly_savings_usd = yearly_savings_khr / KHR_PER_USD

    with st.container(border=True):
        st.subheader(t("cost_section_title", lang))
        c_cost1, c_cost2, c_cost3 = st.columns(3)
        c_cost1.metric(t("ev_per_100km", lang), f"{estimate.ev_cost_per_100km_khr:,.0f} ៛")
        c_cost2.metric(t("fuel_per_100km", lang), f"{estimate.gas_cost_per_100km_khr:,.0f} ៛")
        if yearly_savings_khr >= 0:
            c_cost3.metric(
                t("one_year_savings", lang),
                f"${yearly_savings_usd:,.0f}",
                f"{yearly_savings_khr:,.0f} ៛ {t('per_year', lang)}",
            )
        else:
            c_cost3.metric(
                t("one_year_diff", lang),
                f"-${abs(yearly_savings_usd):,.0f}",
                f"{yearly_savings_khr:,.0f} ៛ {t('per_year', lang)}",
            )

        if include_battery_and_service:
            st.caption(
                t(
                    "caption_incl_batt",
                    lang,
                    batt=estimate.ev_battery_reserve_per_100km_khr,
                    ev_svc=estimate.ev_service_per_100km_khr,
                    fuel_svc=estimate.fuel_service_per_100km_khr,
                )
            )
        else:
            st.caption(t("caption_energy_only", lang))

        months = list(range(1, 13))
        month_col = t("month_axis", lang)
        ev_col = t("chart_ev", lang)
        fuel_col = t("chart_fuel", lang)
        cost_df = pd.DataFrame(
            {
                month_col: months,
                ev_col: [round((monthly_km * m / 100.0) * estimate.ev_cost_per_100km_khr) for m in months],
                fuel_col: [round((monthly_km * m / 100.0) * estimate.gas_cost_per_100km_khr) for m in months],
            }
        ).set_index(month_col)

        st.line_chart(cost_df, color=["#22c55e", "#ef4444"], height=250)

# Sync current selections to URL query params so the page link is directly shareable
share_params: dict[str, str] = {
    "lang": lang,
    "brand": selected_brand,
    "battery": battery_type,
    "load": passenger_mode,
    "speed": str(speed_kmh),
    "terrain": terrain,
    "commute": f"{daily_commute_km:g}",
    "bs": "1" if include_battery_and_service else "0",
}
if selected_brand != "Custom Specs":
    share_params["model"] = model_val
else:
    share_params["v"] = f"{voltage:g}"
    share_params["ah"] = f"{ah:g}"
    share_params["w"] = str(int(motor_w))

if dict(st.query_params) != share_params:
    st.query_params.from_dict(share_params)
