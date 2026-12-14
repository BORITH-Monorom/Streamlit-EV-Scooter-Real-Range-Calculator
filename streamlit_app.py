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
    BRAND_SOURCES,
    DEFAULT_DAILY_COMMUTE_KM,
    DEFAULT_EDC_RATE_KHR,
    DEFAULT_FUEL_BIKE_PRICE_USD,
    DEFAULT_GAS_PRICE_KHR,
    KHR_PER_USD,
    PASSENGER_PRESETS_KG,
    TERRAIN_FACTORS,
)
from src.data_loader import load_scooter_models
from src.i18n import t, t_option
from src.models import ScooterSpec

st.set_page_config(page_title=APP_TITLE, page_icon="⚡", layout="wide")


def _get_sheet_url_from_secrets() -> str:
    """Safely read GOOGLE_SHEET_CSV_URL from st.secrets if configured."""
    try:
        return str(st.secrets.get("GOOGLE_SHEET_CSV_URL", "")).strip()
    except Exception:
        return ""


@st.cache_data(ttl=300, show_spinner=False)
def _load_models_cached(sheet_url: str) -> tuple[dict[str, list[dict]], str]:
    return load_scooter_models(csv_url=sheet_url or None)


scooter_models, _data_source = _load_models_cached(_get_sheet_url_from_secrets())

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

tab_calc, tab_compare, tab_details = st.tabs(
    [t("tab_calculator", lang), t("tab_compare", lang), t("tab_details", lang)]
)

with tab_calc:
    # Top quick controls (mobile-friendly: Brand -> Model -> Battery -> Load)
    brand_options = list(scooter_models.keys()) + ["Custom Specs"]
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
        brand_models = scooter_models[selected_brand]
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
        price_val = float(preset.get("price_usd", 1000.0))
    else:
        with top_c2:
            st.selectbox(t("model", lang), options=[t("custom", lang)], disabled=True)
        brand_val = t("custom", lang)
        model_val = "Scooter"
        volt_val = _parse_float(url_params.get("v"), 72.0, 12.0, 200.0)
        ah_val = _parse_float(url_params.get("ah"), 45.0, 5.0, 300.0)
        motor_val = int(_parse_float(url_params.get("w"), 2000.0, 250.0, 20000.0))
        battery_default = "Graphene / Lead-Acid"
        price_val = _parse_float(url_params.get("price"), 1000.0, 100.0, 15000.0)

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

    # Sync editable battery/motor session values whenever the chosen preset changes
    preset_key = f"{selected_brand}::{model_val}"
    if st.session_state.get("_last_preset_key") != preset_key:
        st.session_state["_last_preset_key"] = preset_key
        st.session_state["input_v"] = volt_val
        st.session_state["input_ah"] = ah_val
        st.session_state["input_w"] = motor_val
        st.session_state["input_price"] = price_val

    # Full-width hero slot right below the quick dropdowns so mobile users see results immediately
    hero_slot = st.empty()

    # Detailed controls on the left (Riding Conditions first, Advanced expander below), Cost & Chart on the right
    left_col, right_col = st.columns([1, 1.4], gap="large")

    with left_col:
        current_motor_w = int(st.session_state.get("input_w", motor_val))
        min_speed, max_speed, default_speed = get_speed_limits_for_motor(current_motor_w)
        init_speed = int(_parse_float(url_params.get("speed"), float(default_speed), float(min_speed), float(max_speed)))

        terrain_options = list(TERRAIN_FACTORS.keys())
        url_terrain = url_params.get("terrain")
        init_terrain_idx = terrain_options.index(url_terrain) if url_terrain in terrain_options else 0
        init_commute = _parse_float(url_params.get("commute"), DEFAULT_DAILY_COMMUTE_KM, 1.0, 200.0)
        init_bs = url_params.get("bs", "1") != "0"

        with st.container(border=True):
            st.subheader(t("riding_conditions", lang))
            speed_kmh = st.slider(
                t("cruising_speed", lang, max_speed=max_speed, motor_w=current_motor_w),
                min_value=min_speed,
                max_value=max_speed,
                value=init_speed,
                step=1,
                key=f"speed_slider_{current_motor_w}",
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

        with st.expander(t("edit_specs_expander", lang), expanded=(selected_brand == "Custom Specs")):
            c_b1, c_b2 = st.columns(2)
            with c_b1:
                voltage = st.number_input(t("voltage", lang), min_value=12.0, max_value=200.0, step=12.0, key="input_v")
                motor_w = st.number_input(t("motor", lang), min_value=250, max_value=20000, step=250, key="input_w")
                ev_price_usd = st.number_input(
                    t("ev_price_usd", lang), min_value=100.0, max_value=15000.0, step=50.0, key="input_price"
                )
                edc_rate_khr = st.number_input(
                    t("edc_rate", lang), min_value=100.0, max_value=3000.0, value=DEFAULT_EDC_RATE_KHR, step=50.0
                )
            with c_b2:
                ah = st.number_input(t("capacity", lang), min_value=5.0, max_value=300.0, step=5.0, key="input_ah")
                fuel_bike_price_usd = st.number_input(
                    t("fuel_bike_price_usd", lang),
                    min_value=300.0,
                    max_value=15000.0,
                    value=DEFAULT_FUEL_BIKE_PRICE_USD,
                    step=100.0,
                )
                gas_price_khr = st.number_input(
                    t("fuel_price", lang), min_value=1000.0, max_value=10000.0, value=DEFAULT_GAS_PRICE_KHR, step=100.0
                )

    active_spec = ScooterSpec(
        brand=brand_val,
        model=model_val,
        voltage=voltage,
        ah=ah,
        motor_w=int(motor_w),
        battery_type=battery_type,
        price_usd=ev_price_usd,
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

    if estimate.days_per_charge >= 1:
        charge_title = t("charge_every", lang)
        charge_value = t("days_value", lang, days=estimate.days_per_charge)
    else:
        charges_per_day = math.ceil(daily_commute_km / estimate.estimated_range_km)
        charge_title = t("charges_needed", lang)
        charge_value = t("charges_per_day_value", lang, count=charges_per_day)

    hero_slot.markdown(
        f"""
        <div class="hero-card">
            <div class="hero-label">{active_spec.brand} {active_spec.model} · {t_option(battery_type, lang)} ({estimate.usable_pct}% {t("usable", lang)})</div>
            <div class="hero-grid">
                <div>
                    <div class="hero-stat-title">{t("real_range", lang)}</div>
                    <div class="hero-value">{estimate.estimated_range_km:.1f} km</div>
                </div>
                <div>
                    <div class="hero-stat-title">{t("est_price", lang)}</div>
                    <div class="hero-value-secondary">~${ev_price_usd:,.0f}</div>
                </div>
                <div>
                    <div class="hero-stat-title">{t("one_full_charge", lang)}</div>
                    <div class="hero-value-secondary">{estimate.charge_cost_khr:,.0f} ៛ <span style="font-size:0.95rem;color:#94a3b8;">(${estimate.charge_cost_usd:.2f})</span></div>
                </div>
                <div>
                    <div class="hero-stat-title">{t("charge_time", lang)}</div>
                    <div class="hero-value-secondary">{t("hours_value", lang, hrs=estimate.charge_time_hours)}</div>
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

    with right_col:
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

            st.line_chart(
                cost_df,
                color=["#22c55e", "#ef4444"],
                x_label=month_col,
                y_label=t("y_axis_khr", lang),
                height=250,
            )
            ev_3yr_total = ev_price_usd + ((monthly_km * 36 / 100.0) * estimate.ev_cost_per_100km_khr / KHR_PER_USD)
            fuel_3yr_total = fuel_bike_price_usd + (
                (monthly_km * 36 / 100.0) * estimate.gas_cost_per_100km_khr / KHR_PER_USD
            )
            st.markdown(t("three_year_total", lang, ev_total=ev_3yr_total, fuel_total=fuel_3yr_total))
            st.caption(f"🔗 {t('share_hint', lang)}")

with tab_compare:
    compare_brands = list(scooter_models.keys())

    def _pick_scooter(col_title: str, default_brand_idx: int, prefix: str) -> ScooterSpec:
        with st.container(border=True):
            st.subheader(col_title)
            c_b, c_m = st.columns(2)
            with c_b:
                b = st.selectbox(t("brand", lang), options=compare_brands, index=default_brand_idx, key=f"{prefix}_b")
            models = scooter_models[b]
            labels = [f"{m['model']} ({m['voltage']:g}V {m['ah']:g}Ah · {m['motor_w']}W)" for m in models]
            with c_m:
                m_lbl = st.selectbox(t("model", lang), options=labels, key=f"{prefix}_m")
            picked = models[labels.index(m_lbl)]
            btype = st.selectbox(
                t("battery_type", lang),
                options=battery_options,
                index=battery_options.index(picked["battery_type"]),
                format_func=lambda x: t_option(x, lang),
                key=f"{prefix}_bt_{b}_{picked['model']}",
            )
            return ScooterSpec(
                brand=b,
                model=picked["model"],
                voltage=float(picked["voltage"]),
                ah=float(picked["ah"]),
                motor_w=int(picked["motor_w"]),
                battery_type=btype,
                price_usd=float(picked.get("price_usd", 0.0)),
            )

    cmp_c1, cmp_c2 = st.columns(2, gap="large")
    with cmp_c1:
        spec_a = _pick_scooter(t("compare_scooter_a", lang), 0, "cmp_a")
    with cmp_c2:
        spec_b = _pick_scooter(t("compare_scooter_b", lang), min(1, len(compare_brands) - 1), "cmp_b")

    _, _, speed_a = get_speed_limits_for_motor(spec_a.motor_w)
    _, _, speed_b = get_speed_limits_for_motor(spec_b.motor_w)
    est_a = calculate_scooter_range(
        spec_a,
        speed_kmh=float(speed_a),
        rider_weight_kg=rider_weight_kg,
        terrain=terrain,
        daily_commute_km=daily_commute_km,
        edc_rate_khr=edc_rate_khr,
        gas_price_khr=gas_price_khr,
        include_battery_and_service=include_battery_and_service,
    )
    est_b = calculate_scooter_range(
        spec_b,
        speed_kmh=float(speed_b),
        rider_weight_kg=rider_weight_kg,
        terrain=terrain,
        daily_commute_km=daily_commute_km,
        edc_rate_khr=edc_rate_khr,
        gas_price_khr=gas_price_khr,
        include_battery_and_service=include_battery_and_service,
    )

    name_a = f"{spec_a.brand} {spec_a.model}"
    name_b = f"{spec_b.brand} {spec_b.model}"
    if name_a == name_b:
        name_a = f"{name_a} (A)"
        name_b = f"{name_b} (B)"

    range_diff = abs(est_a.estimated_range_km - est_b.estimated_range_km)
    if range_diff >= 0.5:
        winner = name_a if est_a.estimated_range_km > est_b.estimated_range_km else name_b
        st.success(t("compare_winner_range", lang, name=winner, diff=range_diff))
    else:
        st.info(t("compare_tie_range", lang))

    save_a_yr = ((daily_commute_km * 360.0) / 100.0) * est_a.savings_per_100km_khr / KHR_PER_USD
    save_b_yr = ((daily_commute_km * 360.0) / 100.0) * est_b.savings_per_100km_khr / KHR_PER_USD
    total_3yr_a = spec_a.price_usd + ((daily_commute_km * 30.0 * 36 / 100.0) * est_a.ev_cost_per_100km_khr / KHR_PER_USD)
    total_3yr_b = spec_b.price_usd + ((daily_commute_km * 30.0 * 36 / 100.0) * est_b.ev_cost_per_100km_khr / KHR_PER_USD)

    cmp_df = pd.DataFrame(
        [
            {
                t("compare_metric", lang): t("compare_price", lang),
                name_a: f"~${spec_a.price_usd:,.0f}",
                name_b: f"~${spec_b.price_usd:,.0f}",
            },
            {
                t("compare_metric", lang): t("compare_battery", lang),
                name_a: f"{est_a.total_wh / 1000:.2f} kWh ({t_option(spec_a.battery_type, lang)})",
                name_b: f"{est_b.total_wh / 1000:.2f} kWh ({t_option(spec_b.battery_type, lang)})",
            },
            {
                t("compare_metric", lang): t("compare_range", lang),
                name_a: f"{est_a.estimated_range_km:.1f} km (@ {speed_a} km/h)",
                name_b: f"{est_b.estimated_range_km:.1f} km (@ {speed_b} km/h)",
            },
            {
                t("compare_metric", lang): t("compare_charge_time", lang),
                name_a: t("hours_value", lang, hrs=est_a.charge_time_hours),
                name_b: t("hours_value", lang, hrs=est_b.charge_time_hours),
            },
            {
                t("compare_metric", lang): t("compare_charge_cost", lang),
                name_a: f"{est_a.charge_cost_khr:,.0f} ៛ (${est_a.charge_cost_usd:.2f})",
                name_b: f"{est_b.charge_cost_khr:,.0f} ៛ (${est_b.charge_cost_usd:.2f})",
            },
            {
                t("compare_metric", lang): t("compare_cost_100km", lang),
                name_a: f"{est_a.ev_cost_per_100km_khr:,.0f} ៛",
                name_b: f"{est_b.ev_cost_per_100km_khr:,.0f} ៛",
            },
            {
                t("compare_metric", lang): t("compare_yearly_save", lang),
                name_a: f"${save_a_yr:,.0f} {t('per_year', lang)}",
                name_b: f"${save_b_yr:,.0f} {t('per_year', lang)}",
            },
            {
                t("compare_metric", lang): t("compare_3yr_total", lang),
                name_a: f"~${total_3yr_a:,.0f}",
                name_b: f"~${total_3yr_b:,.0f}",
            },
        ]
    )
    st.dataframe(cmp_df, use_container_width=True, hide_index=True)

    range_chart_df = pd.DataFrame(
        {
            t("model", lang): [name_a, name_b],
            f"{t('compare_range', lang)} (km)": [est_a.estimated_range_km, est_b.estimated_range_km],
        }
    ).set_index(t("model", lang))
    st.bar_chart(range_chart_df, height=220)

with tab_details:
    detail_brands = list(scooter_models.keys())
    default_det_brand_idx = detail_brands.index(selected_brand) if selected_brand in detail_brands else 0

    d_c1, d_c2 = st.columns([1, 1.4])
    with d_c1:
        det_brand = st.selectbox(t("brand", lang), options=detail_brands, index=default_det_brand_idx, key="det_brand")
    det_models = scooter_models[det_brand]
    det_model_names = [m["model"] for m in det_models]
    default_det_model_idx = det_model_names.index(model_val) if (det_brand == selected_brand and model_val in det_model_names) else 0
    with d_c2:
        det_model_name = st.selectbox(t("model", lang), options=det_model_names, index=default_det_model_idx, key="det_model")

    det_item = det_models[det_model_names.index(det_model_name)]
    det_spec = ScooterSpec(
        brand=det_brand,
        model=det_item["model"],
        voltage=float(det_item["voltage"]),
        ah=float(det_item["ah"]),
        motor_w=int(det_item["motor_w"]),
        battery_type=det_item["battery_type"],
        price_usd=float(det_item.get("price_usd", 0.0)),
    )
    _, det_max_speed, det_def_speed = get_speed_limits_for_motor(det_spec.motor_w)
    det_est = calculate_scooter_range(det_spec, speed_kmh=float(det_def_speed))
    brand_info = BRAND_SOURCES.get(det_brand, {"distributor": det_brand, "url": ""})
    source_url = det_item.get("source_url") or brand_info["url"]

    with st.container(border=True):
        st.subheader(f"{det_spec.brand} {det_spec.model} — {t('detail_specs_title', lang)}")
        s1, s2, s3, s4 = st.columns(4)
        s1.metric(t("est_price", lang), f"~${det_spec.price_usd:,.0f}")
        s2.metric(t("compare_battery", lang), f"{det_spec.voltage:g}V {det_spec.ah:g}Ah", f"{det_est.total_wh / 1000:.2f} kWh")
        s3.metric(t("motor", lang), f"{det_spec.motor_w:,} W")
        s4.metric(t("detail_est_top_speed", lang), f"~{det_max_speed} km/h")

        st.markdown(
            f"- **{t('battery_type', lang)}:** {t_option(det_spec.battery_type, lang)} ({det_est.usable_pct}% {t('usable', lang)})\n"
            f"- **{t('compare_range', lang)}:** ~{det_est.estimated_range_km:.1f} km (@ {det_def_speed} km/h)\n"
            f"- **{t('compare_charge_time', lang)}:** {t('hours_value', lang, hrs=det_est.charge_time_hours)}\n"
            f"- **{t('detail_distributor', lang)}:** {brand_info['distributor']}"
        )
        if det_item.get("notes"):
            st.info(det_item["notes"])
        if source_url:
            st.link_button(f"🌐 {t('detail_visit_source', lang)}", source_url)

    st.subheader(t("detail_all_models", lang))
    directory_rows = []
    for b_name, b_models in scooter_models.items():
        b_url = BRAND_SOURCES.get(b_name, {}).get("url", "")
        for item in b_models:
            kwh = (float(item["voltage"]) * float(item["ah"])) / 1000.0
            directory_rows.append(
                {
                    t("brand", lang): b_name,
                    t("model", lang): item["model"],
                    t("compare_battery", lang): f"{item['voltage']:g}V {item['ah']:g}Ah ({kwh:.2f} kWh)",
                    t("battery_type", lang): t_option(item["battery_type"], lang),
                    t("motor", lang): f"{item['motor_w']} W",
                    t("est_price", lang): f"~${float(item.get('price_usd', 0.0)):,.0f}",
                    t("detail_source_col", lang): item.get("source_url") or b_url,
                }
            )
    dir_df = pd.DataFrame(directory_rows)
    st.dataframe(
        dir_df,
        use_container_width=True,
        hide_index=True,
        column_config={
            t("detail_source_col", lang): st.column_config.LinkColumn(
                t("detail_source_col", lang), display_text="Open ↗"
            )
        },
    )
    st.caption(t("detail_price_note", lang))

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
    share_params["price"] = f"{ev_price_usd:g}"

if dict(st.query_params) != share_params:
    st.query_params.from_dict(share_params)
