import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# -------------------------------------------------
# Global config
# -------------------------------------------------
OUTPUT_DIR = "analytics_output"
os.makedirs(OUTPUT_DIR, exist_ok=True)

sns.set_theme(style="whitegrid")


# -------------------------------------------------
# 1️⃣ Peak Order Hours
# -------------------------------------------------
def plot_peak_hours(orders_df: pd.DataFrame) -> pd.DataFrame:
    if orders_df.empty:
        print("⚠ No order data available — skipping peak hours plot")
        return pd.DataFrame()

    orders_df = orders_df.copy()
    orders_df["created_at"] = pd.to_datetime(orders_df["created_at"])
    orders_df["order_hour"] = orders_df["created_at"].dt.hour

    peak_df = (
        orders_df
        .groupby("order_hour")
        .size()
        .reset_index(name="total_orders")
        .sort_values("order_hour")
    )

    plt.figure(figsize=(8, 5))
    sns.barplot(data=peak_df, x="order_hour", y="total_orders")
    plt.title("Peak Order Hours")
    plt.xlabel("Hour of Day")
    plt.ylabel("Total Orders")

    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/peak_hours.png")
    plt.close()

    return peak_df


# -------------------------------------------------
# 2️⃣ Top Rated Restaurants
# -------------------------------------------------
def plot_top_restaurants(ratings_df, restaurants_df):
    if ratings_df.empty:
        print("⚠ No ratings data available — skipping top restaurants plot")
        return pd.DataFrame(columns=["restaurant_id", "name", "avg_rating"])

    merged = ratings_df.merge(
        restaurants_df,
        left_on="restaurant_id",
        right_on="id",
        how="inner"
    )

    top_df = (
        merged
        .groupby(["restaurant_id", "name"])["rating_x"]
        .mean()
        .reset_index(name="avg_rating")
        .sort_values("avg_rating", ascending=False)
    )

    if top_df.empty:
        print("⚠ No ratings after merge — skipping top restaurants plot")
        return pd.DataFrame(columns=["restaurant_id", "name", "avg_rating"])

    plt.figure(figsize=(8, 5))
    sns.barplot(data=top_df, x="avg_rating", y="name")
    plt.title("Top Rated Restaurants")
    plt.xlabel("Average Rating")
    plt.ylabel("Restaurant")
    plt.tight_layout()

    plt.savefig("analytics_output/top_restaurants.png")
    plt.close()

    return top_df



# -------------------------------------------------
# 3️⃣ Avg Delivery Time Trend
# -------------------------------------------------
def plot_avg_delivery_trend(deliveries_df: pd.DataFrame) -> pd.DataFrame:
    if deliveries_df.empty:
        print("⚠ No deliveries data for avg delivery trend")
        return pd.DataFrame()

    deliveries_df = deliveries_df.copy()

    deliveries_df["picked_at"] = pd.to_datetime(deliveries_df["picked_at"])
    deliveries_df["delivered_at"] = pd.to_datetime(deliveries_df["delivered_at"])

    deliveries_df["delivery_minutes"] = (
        deliveries_df["delivered_at"] - deliveries_df["picked_at"]
    ).dt.total_seconds() / 60

    deliveries_df["order_date"] = deliveries_df["picked_at"].dt.date

    trend_df = (
        deliveries_df
        .groupby("order_date")["delivery_minutes"]
        .mean()
        .reset_index(name="avg_delivery_minutes")
    )

    if trend_df.empty:
        print("⚠ No trend data available")
        return trend_df

    plt.figure(figsize=(9, 5))
    sns.lineplot(
        data=trend_df,
        x="order_date",
        y="avg_delivery_minutes",
        marker="o"
    )
    plt.title("Average Delivery Time Trend (Minutes)")
    plt.xlabel("Date")
    plt.ylabel("Avg Delivery Time (minutes)")
    plt.xticks(rotation=45)

    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/avg_delivery_trend.png")
    plt.close()

    return trend_df
