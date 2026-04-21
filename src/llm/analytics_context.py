from src.analytics.kpi_engine import calculate_kpis, load_data
from src.analytics.category_channel_analysis import category_analysis, channel_analysis
from src.analytics.geographical_analysis import state_analysis, city_analysis
from src.analytics.time_analysis import preprocess_date, revenue_trend, order_trend


def build_analytics_context(df):
    # Ensure date-derived fields exist for trend analysis
    df = preprocess_date(df)

    # KPI summary
    kpis = calculate_kpis(df)

    # Category and channel analysis
    cat_rev, cat_qty = category_analysis(df)
    chan_rev, chan_qty = channel_analysis(df)

    # Geography analysis
    state_rev = state_analysis(df)
    city_rev = city_analysis(df)

    # Time analysis
    revenue_time = revenue_trend(df)
    order_time = order_trend(df)

    context = {
        "kpis": {
            "total_orders": int(kpis["Total Orders"]),
            "total_revenue": float(kpis["Total Revenue"]),
            "total_quantity_sold": float(kpis["Total Quantity Sold"]),
            "average_order_value": float(kpis["Average Order Value"]),
            "average_customer_age": float(kpis["Average Customer Age"]),
            "b2b_orders": int(kpis["B2B Orders"]),
            "non_b2b_orders": int(kpis["Non-B2B Orders"]),
        },

        "top_summary": {
            "top_category": str(cat_rev.idxmax()),
            "top_channel": str(chan_rev.idxmax()),
            "top_state": str(state_rev.idxmax()),
            "top_city": str(city_rev.idxmax()),
            "best_revenue_month": str(revenue_time.idxmax()),
            "best_orders_month": str(order_time.idxmax()),
        },

        "rankings": {
            "category_revenue": {str(k): float(v) for k, v in cat_rev.to_dict().items()},
            "category_quantity": {str(k): float(v) for k, v in cat_qty.to_dict().items()},
            "channel_revenue": {str(k): float(v) for k, v in chan_rev.to_dict().items()},
            "channel_quantity": {str(k): float(v) for k, v in chan_qty.to_dict().items()},
            "state_revenue": {str(k): float(v) for k, v in state_rev.to_dict().items()},
            "city_revenue_top_10": {str(k): float(v) for k, v in city_rev.head(10).to_dict().items()},
        },

        "trends": {
            "monthly_revenue": {str(k): float(v) for k, v in revenue_time.to_dict().items()},
            "monthly_orders": {str(k): float(v) for k, v in order_time.to_dict().items()},
        },

        "known_entities": {
            "categories": [str(x) for x in cat_rev.index.tolist()],
            "channels": [str(x) for x in chan_rev.index.tolist()],
            "states": [str(x) for x in state_rev.index.tolist()],
            "top_cities": [str(x) for x in city_rev.head(10).index.tolist()],
        }
    }

    return context


if __name__ == "__main__":
    file_path = "data/processed/cleaned_dataset.csv"
    df = load_data(file_path)

    context = build_analytics_context(df)

    print("\nUPGRADED ANALYTICS CONTEXT\n")
    for key, value in context.items():
        print(f"{key}: {value}\n")