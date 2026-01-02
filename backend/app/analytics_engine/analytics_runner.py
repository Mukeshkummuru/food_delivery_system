import pandas as pd
from sqlalchemy import create_engine
from app.database import engine
from app.analytics_engine.charts import (
    plot_peak_hours,
    plot_top_restaurants,
    plot_avg_delivery_trend
)



def run_analytics():
    orders_df = pd.read_sql("SELECT * FROM orders", engine)
    deliveries_df = pd.read_sql("SELECT * FROM deliveries", engine)
    ratings_df = pd.read_sql("SELECT * FROM ratings", engine)
    print("RATINGS COLUMNS:", ratings_df.columns)

    restaurants_df = pd.read_sql("SELECT * FROM restaurants", engine)

    # Avg delivery time
    deliveries_df["delivery_minutes"] = (
        pd.to_datetime(deliveries_df["delivered_at"]) -
        pd.to_datetime(deliveries_df["picked_at"])
    ).dt.total_seconds() / 60

    avg_time = deliveries_df["delivery_minutes"].mean()

    pd.DataFrame([{
        "metric_name": "avg_delivery_time",
        "metric_value": avg_time
    }]).to_sql(
        "analytics_summary",
        engine,
        if_exists="append",
        index=False
    )

    # Charts + DB storage
    peak_df = plot_peak_hours(orders_df)
    peak_df.to_sql("peak_hours", engine, if_exists="replace", index=False)

    top_df = plot_top_restaurants(ratings_df, restaurants_df)

    if not top_df.empty:
        top_df.to_sql(
        "top_restaurants",
        engine,
        if_exists="replace",
        index=False
    )
    else:
        print("⚠ Skipping DB insert: top_restaurants is empty")

if __name__ == "__main__":
    run_analytics()
