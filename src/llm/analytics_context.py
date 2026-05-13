from src.analytics.kpi_engine import calculate_kpis, load_data
from src.analytics.category_channel_analysis import category_analysis, channel_analysis
from src.analytics.geographical_analysis import state_analysis, city_analysis
from src.analytics.time_analysis import preprocess_date, revenue_trend, order_trend


def safe_series_to_dict(series):
    if series is None or series.empty:
        return {}

    return {
        str(k): float(v)
        for k, v in series.to_dict().items()
    }


def safe_idxmax(series):
    if series is None or series.empty:
        return None

    return str(series.idxmax())


def build_analytics_context(df):
    context = {
        "kpis": {},
        "top_summary": {},
        "rankings": {},
        "trends": {},
        "known_entities": {},
        "missing_sections": [],
        "available_fields": list(df.columns)
    }

    # KPI summary
    kpis = calculate_kpis(df)
    context["kpis"] = {
        str(k): float(v) if isinstance(v, (int, float)) else v
        for k, v in kpis.items()
    }

    # Category analysis
    cat_rev, cat_qty = category_analysis(df)

    if cat_rev is not None and not cat_rev.empty:
        context["top_summary"]["top_category"] = safe_idxmax(cat_rev)
        context["rankings"]["category_revenue"] = safe_series_to_dict(cat_rev)
        context["known_entities"]["categories"] = [
            str(x) for x in cat_rev.index.tolist()
        ]

        if cat_qty is not None and not cat_qty.empty:
            context["rankings"]["category_quantity"] = safe_series_to_dict(cat_qty)
    else:
        context["missing_sections"].append(
            "Category analysis could not be generated because category or amount data is missing."
        )

    # Channel analysis
    chan_rev, chan_qty = channel_analysis(df)

    if chan_rev is not None and not chan_rev.empty:
        context["top_summary"]["top_channel"] = safe_idxmax(chan_rev)
        context["rankings"]["channel_revenue"] = safe_series_to_dict(chan_rev)
        context["known_entities"]["channels"] = [
            str(x) for x in chan_rev.index.tolist()
        ]

        if chan_qty is not None and not chan_qty.empty:
            context["rankings"]["channel_quantity"] = safe_series_to_dict(chan_qty)
    else:
        context["missing_sections"].append(
            "Channel analysis could not be generated because channel or amount data is missing."
        )

    # State analysis
    state_rev = state_analysis(df)

    if state_rev is not None and not state_rev.empty:
        context["top_summary"]["top_state"] = safe_idxmax(state_rev)
        context["rankings"]["state_revenue"] = safe_series_to_dict(state_rev)
        context["known_entities"]["states"] = [
            str(x) for x in state_rev.index.tolist()
        ]
    else:
        context["missing_sections"].append(
            "State-level geography analysis could not be generated because state or amount data is missing."
        )

    # City analysis
    city_rev = city_analysis(df)

    if city_rev is not None and not city_rev.empty:
        context["top_summary"]["top_city"] = safe_idxmax(city_rev)
        context["rankings"]["city_revenue_top_10"] = safe_series_to_dict(city_rev.head(10))
        context["known_entities"]["top_cities"] = [
            str(x) for x in city_rev.head(10).index.tolist()
        ]
    else:
        context["missing_sections"].append(
            "City-level analysis could not be generated because city or amount data is missing."
        )

    # Time analysis
    if "date" in df.columns:
        df_time = preprocess_date(df)

        revenue_time = revenue_trend(df_time)

        if revenue_time is not None and not revenue_time.empty:
            context["top_summary"]["best_revenue_month"] = safe_idxmax(revenue_time)
            context["trends"]["monthly_revenue"] = safe_series_to_dict(revenue_time)
        else:
            context["missing_sections"].append(
                "Monthly revenue trend could not be generated because amount data is missing."
            )

        order_time = order_trend(df_time)

        if order_time is not None and not order_time.empty:
            context["top_summary"]["best_orders_month"] = safe_idxmax(order_time)
            context["trends"]["monthly_orders"] = safe_series_to_dict(order_time)
    else:
        context["missing_sections"].append(
            "Time trend analysis could not be generated because date data is missing."
        )

    return context


if __name__ == "__main__":
    file_path = "data/processed/cleaned_dataset.csv"
    df = load_data(file_path)

    context = build_analytics_context(df)

    print("\nADAPTIVE ANALYTICS CONTEXT\n")
    for key, value in context.items():
        print(f"{key}: {value}\n")