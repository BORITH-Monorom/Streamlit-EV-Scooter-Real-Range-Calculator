"""Simple English / Khmer (EN / ខ្មែរ) translations for the UI."""

TRANSLATIONS: dict[str, dict[str, str]] = {
    "en": {
        "app_title": "EV Scooter Real Range Calculator",
        "app_subtitle": (
            "Estimate real-world electric scooter range, daily battery usage, "
            "and Cambodia electricity vs fuel savings."
        ),
        "brand": "Brand",
        "model": "Model",
        "custom_specs": "Custom Specs",
        "custom": "Custom",
        "battery_type": "Battery Type",
        "riding_load": "Riding Load",
        "edit_specs_expander": "Edit Battery, Motor & Energy Prices (KHR)",
        "voltage": "Voltage (V)",
        "motor": "Motor (W)",
        "edc_rate": "EDC Rate (KHR/kWh)",
        "capacity": "Capacity (Ah)",
        "fuel_price": "Fuel Price (KHR/Liter)",
        "ev_price_usd": "EV Scooter Price (USD)",
        "fuel_bike_price_usd": "Fuel Bike Price (USD)",
        "est_price": "Est. Price",
        "three_year_total": "3-Year Total (Bike + Running): **EV ~${ev_total:,.0f}** vs **Fuel Bike ~${fuel_total:,.0f}**",
        "riding_conditions": "Riding Conditions",
        "cruising_speed": "Cruising Speed (km/h · max {max_speed} for {motor_w}W)",
        "speed_zones": (
            "Active: **{mode}** · Eco: {min_s}–{eco_max} | "
            "Normal: {norm_min}–{norm_max} | Top Speed: {top_min}–{max_s} km/h"
        ),
        "road_traffic": "Road & Traffic",
        "daily_commute": "Daily Commute (km/day)",
        "include_batt_service": "Include Battery Replacement & Service",
        "include_batt_service_help": (
            "Adds EV battery replacement reserve + brake/tire service vs Fuel bike oil/service."
        ),
        "usable": "usable",
        "real_range": "Real Range",
        "one_full_charge": "1 Full Charge",
        "charge_time": "Charge Time",
        "hours_value": "~{hrs:.1f} hrs",
        "charge_every": "Charge Every",
        "charges_needed": "Charges Needed",
        "days_value": "{days:.1f} days",
        "charges_per_day_value": "{count}× per day",
        "battery_label": "{kwh:.2f} kWh battery",
        "cost_section_title": "EV vs Fuel Running Cost",
        "ev_per_100km": "EV (per 100 km)",
        "fuel_per_100km": "Fuel Bike (per 100 km)",
        "one_year_savings": "1-Year Savings",
        "one_year_diff": "1-Year Difference",
        "per_year": "/ yr",
        "caption_incl_batt": (
            "Includes battery replacement reserve ({batt:,.0f} ៛/100km) "
            "+ service ({ev_svc:,.0f} ៛ EV vs {fuel_svc:,.0f} ៛ Fuel)."
        ),
        "caption_energy_only": "Energy cost only (electricity vs fuel, excluding battery replacement and service).",
        "month_axis": "Month",
        "y_axis_khr": "Cumulative Cost (KHR)",
        "chart_ev": "EV Bike (KHR)",
        "chart_fuel": "Fuel Bike (KHR)",
        "share_hint": "Tip: Copy the browser URL above to share this exact model & setup.",
        "tab_calculator": "⚡ Range Calculator",
        "tab_compare": "⚖️ Compare 2 Scooters",
        "tab_details": "📋 Model Specs & Sources",
        "detail_specs_title": "Technical Specifications",
        "detail_est_top_speed": "Est. Top Speed",
        "detail_distributor": "Distributor / Brand Reference",
        "detail_visit_source": "Visit Official / Dealer Website",
        "detail_all_models": "All Cambodia Models Directory",
        "detail_source_col": "Source Website",
        "detail_price_note": "Prices are approximate Cambodia market guides and vary by showroom & promotion.",
        "compare_scooter_a": "Scooter A",
        "compare_scooter_b": "Scooter B",
        "compare_metric": "Metric",
        "compare_battery": "Battery",
        "compare_price": "Est. Price (Cambodia)",
        "compare_range": "Real Range",
        "compare_charge_time": "Est. Charge Time",
        "compare_charge_cost": "1 Full Charge",
        "compare_cost_100km": "Total Cost / 100 km",
        "compare_yearly_save": "1-Year Savings vs Fuel",
        "compare_3yr_total": "3-Year Total (Bike + Running)",
        "compare_winner_range": "{name} goes **+{diff:.1f} km** farther per charge.",
        "compare_tie_range": "Both scooters have almost the same real-world range.",
    },
    "km": {
        "app_title": "កម្មវិធីគណនាចម្ងាយម៉ូតូអគ្គិសនី",
        "app_subtitle": (
            "ប៉ាន់ស្មានចម្ងាយបើកបរជាក់ស្តែង ការប្រើប្រាស់អាគុយប្រចាំថ្ងៃ "
            "និងការសន្សំថ្លៃភ្លើងធៀបនឹងសាំងនៅកម្ពុជា។"
        ),
        "brand": "ម៉ាក",
        "model": "ម៉ូដែល",
        "custom_specs": "បញ្ចូលលក្ខណៈខ្លួនឯង",
        "custom": "ផ្ទាល់ខ្លួន",
        "battery_type": "ប្រភេទអាគុយ",
        "riding_load": "ទម្ងន់អ្នកជិះ",
        "edit_specs_expander": "កែសម្រួលអាគុយ ម៉ូទ័រ និងតម្លៃភ្លើង/សាំង (រៀល)",
        "voltage": "វ៉ុល (V)",
        "motor": "កម្លាំងម៉ូទ័រ (W)",
        "edc_rate": "តម្លៃភ្លើង EDC (រៀល/kWh)",
        "capacity": "ទំហំអាគុយ (Ah)",
        "fuel_price": "តម្លៃសាំង (រៀល/លីត្រ)",
        "ev_price_usd": "តម្លៃម៉ូតូអគ្គិសនី (USD)",
        "fuel_bike_price_usd": "តម្លៃម៉ូតូសាំង (USD)",
        "est_price": "តម្លៃប៉ាន់ស្មាន",
        "three_year_total": "ចំណាយសរុប ៣ ឆ្នាំ (តម្លៃម៉ូតូ + ប្រើប្រាស់)៖ **អគ្គិសនី ~${ev_total:,.0f}** vs **ម៉ូតូសាំង ~${fuel_total:,.0f}**",
        "riding_conditions": "ស្ថានភាពបើកបរ",
        "cruising_speed": "ល្បឿនបើកបរ (km/h · អតិបរមា {max_speed} សម្រាប់ {motor_w}W)",
        "speed_zones": (
            "កំពុងជ្រើស៖ **{mode}** · សន្សំសំចៃ: {min_s}–{eco_max} | "
            "ធម្មតា: {norm_min}–{norm_max} | ល្បឿនខ្ពស់: {top_min}–{max_s} km/h"
        ),
        "road_traffic": "ស្ថានភាពផ្លូវ និងចរាចរណ៍",
        "daily_commute": "ចម្ងាយជិះប្រចាំថ្ងៃ (km/ថ្ងៃ)",
        "include_batt_service": "គិតបញ្ចូលថ្លៃដូរអាគុយ និងសេវាថែទាំ",
        "include_batt_service_help": (
            "បូកបញ្ចូលថ្លៃបម្រុងដូរអាគុយ + ហ្វ្រាំង/សំបកកង់ ធៀបនឹងថ្លៃដូរប្រេងម៉ាស៊ីន/សេវាម៉ូតូសាំង។"
        ),
        "usable": "ប្រើបានជាក់ស្តែង",
        "real_range": "ចម្ងាយជាក់ស្តែង",
        "one_full_charge": "សាកពេញ ១ ដង",
        "charge_time": "រយៈពេលសាក",
        "hours_value": "~{hrs:.1f} ម៉ោង",
        "charge_every": "សាកម្តងរៀងរាល់",
        "charges_needed": "ត្រូវសាកក្នុង ១ ថ្ងៃ",
        "days_value": "{days:.1f} ថ្ងៃ",
        "charges_per_day_value": "{count} ដង/ថ្ងៃ",
        "battery_label": "អាគុយ {kwh:.2f} kWh",
        "cost_section_title": "ប្រៀបធៀបការចំណាយ៖ ម៉ូតូអគ្គិសនី vs ម៉ូតូសាំង",
        "ev_per_100km": "ម៉ូតូអគ្គិសនី (ក្នុង 100 km)",
        "fuel_per_100km": "ម៉ូតូសាំង (ក្នុង 100 km)",
        "one_year_savings": "សន្សំបានក្នុង ១ ឆ្នាំ",
        "one_year_diff": "ខុសគ្នាក្នុង ១ ឆ្នាំ",
        "per_year": "/ ឆ្នាំ",
        "caption_incl_batt": (
            "គិតបញ្ចូលថ្លៃបម្រុងដូរអាគុយ ({batt:,.0f} ៛/100km) "
            "+ សេវាថែទាំ ({ev_svc:,.0f} ៛ អគ្គិសនី vs {fuel_svc:,.0f} ៛ សាំង)។"
        ),
        "caption_energy_only": "គិតតែថ្លៃថាមពលប៉ុណ្ណោះ (ភ្លើង vs សាំង មិនគិតថ្លៃដូរអាគុយ និងសេវាថែទាំ)។",
        "month_axis": "ខែ",
        "y_axis_khr": "ចំណាយសរុប (រៀល)",
        "chart_ev": "ម៉ូតូអគ្គិសនី (រៀល)",
        "chart_fuel": "ម៉ូតូសាំង (រៀល)",
        "share_hint": "គន្លឹះ៖ ចម្លងតំណ URL ខាងលើ ដើម្បីចែករំលែកម៉ូដែល និងការកំណត់នេះទៅអ្នកដទៃ។",
        "tab_calculator": "⚡ គណនាចម្ងាយ",
        "tab_compare": "⚖️ ប្រៀបធៀបម៉ូតូ ២ គ្រឿង",
        "tab_details": "📋 លក្ខណៈម៉ូដែល និងប្រភព",
        "detail_specs_title": "លក្ខណៈបច្ចេកទេសលម្អិត",
        "detail_est_top_speed": "ល្បឿនអតិបរមាប៉ាន់ស្មាន",
        "detail_distributor": "ក្រុមហ៊ុនចែកចាយ / ប្រភពផ្លូវការ",
        "detail_visit_source": "ចូលមើលគេហទំព័រផ្លូវការ",
        "detail_all_models": "តារាងម៉ូដែលទាំងអស់នៅកម្ពុជា",
        "detail_source_col": "គេហទំព័រប្រភព",
        "detail_price_note": "តម្លៃគឺជាការប៉ាន់ស្មានតាមទីផ្សារកម្ពុជា និងអាចប្រែប្រួលតាមហាង ឬប្រូម៉ូសិន។",
        "compare_scooter_a": "ម៉ូតូទី ១ (A)",
        "compare_scooter_b": "ម៉ូតូទី ២ (B)",
        "compare_metric": "លក្ខណៈប្រៀបធៀប",
        "compare_battery": "អាគុយ",
        "compare_price": "តម្លៃប៉ាន់ស្មាន (កម្ពុជា)",
        "compare_range": "ចម្ងាយជាក់ស្តែង",
        "compare_charge_time": "រយៈពេលសាកប៉ាន់ស្មាន",
        "compare_charge_cost": "សាកពេញ ១ ដង",
        "compare_cost_100km": "ចំណាយសរុប / 100 km",
        "compare_yearly_save": "សន្សំ ១ ឆ្នាំធៀបនឹងសាំង",
        "compare_3yr_total": "ចំណាយសរុប ៣ ឆ្នាំ (ម៉ូតូ + ប្រើប្រាស់)",
        "compare_winner_range": "{name} ជិះបានឆ្ងាយជាង **+{diff:.1f} km** ក្នុងការសាក ១ ដង។",
        "compare_tie_range": "ម៉ូតូទាំងពីរមានចម្ងាយបើកបរជាក់ស្តែងប្រហាក់ប្រហែលគ្នា។",
    },
}

OPTION_TRANSLATIONS: dict[str, dict[str, str]] = {
    "en": {},
    "km": {
        "Custom Specs": "បញ្ចូលលក្ខណៈខ្លួនឯង",
        "Lithium (LFP / NMC)": "លីចូម (Lithium)",
        "Graphene / Lead-Acid": "ក្រាហ្វីន / អាស៊ីត (Graphene / Lead-Acid)",
        "Solo (1 person ~65 kg)": "ជិះម្នាក់ឯង (~65 kg)",
        "With Passenger (2 people ~125 kg)": "ជិះឌុបគ្នា ២ នាក់ (~125 kg)",
        "Flat / Provincial Road": "ផ្លូវរាបស្មើ / ផ្លូវជាតិ",
        "Phnom Penh Stop-and-Go Traffic": "ចរាចរណ៍ភ្នំពេញ (ឈប់-ទៅញឹកញាប់)",
        "Bridges / Rough Roads / Heavy Load": "ឡើងស្ពាន / ផ្លូវលំបាក / ដឹកធ្ងន់",
        "Eco": "សន្សំសំចៃ (Eco)",
        "Normal": "ធម្មតា (Normal)",
        "Top Speed": "ល្បឿនខ្ពស់ (Top Speed)",
    },
}


def t(key: str, lang: str = "en", **kwargs) -> str:
    """Return translated UI string for the given key and language."""
    table = TRANSLATIONS.get(lang, TRANSLATIONS["en"])
    template = table.get(key, TRANSLATIONS["en"][key])
    return template.format(**kwargs) if kwargs else template


def t_option(value: str, lang: str = "en") -> str:
    """Translate internal option keys (terrain, battery type, speed mode) for display."""
    return OPTION_TRANSLATIONS.get(lang, {}).get(value, value)
