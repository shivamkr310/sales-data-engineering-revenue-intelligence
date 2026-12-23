from __future__ import annotations

from pathlib import Path

import pandas as pd

REQUIRED_COLUMNS = {"order_id", "customer_id", "order_date", "category", "quantity", "unit_price", "status"}


def prepare_orders(frame: pd.DataFrame) -> pd.DataFrame:
    missing = REQUIRED_COLUMNS - set(frame.columns)
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(sorted(missing))}")

    data = frame.copy()
    data["order_date"] = pd.to_datetime(data["order_date"], errors="coerce")
    data["quantity"] = pd.to_numeric(data["quantity"], errors="coerce")
    data["unit_price"] = pd.to_numeric(data["unit_price"], errors="coerce")
    data["status"] = data["status"].astype("string").str.strip().str.lower()
    data["category"] = data["category"].astype("string").str.strip().str.title()

    data = data.dropna(subset=["order_id", "customer_id", "order_date", "quantity", "unit_price"])
    data = data.drop_duplicates(subset=["order_id"], keep="last")
    data = data[(data["quantity"] > 0) & (data["unit_price"] >= 0)]
    data = data[data["status"] == "completed"].copy()
    data["revenue"] = data["quantity"] * data["unit_price"]
    data["order_month"] = data["order_date"].dt.to_period("M").astype(str)
    return data.sort_values("order_date").reset_index(drop=True)


def build_monthly_summary(orders: pd.DataFrame) -> pd.DataFrame:
    if orders.empty:
        return pd.DataFrame(columns=["order_month", "orders", "customers", "revenue"])
    return (
        orders.groupby("order_month")
        .agg(orders=("order_id", "nunique"), customers=("customer_id", "nunique"), revenue=("revenue", "sum"))
        .reset_index()
        .sort_values("order_month")
    )


def build_category_summary(orders: pd.DataFrame) -> pd.DataFrame:
    if orders.empty:
        return pd.DataFrame(columns=["category", "orders", "units_sold", "revenue"])
    return (
        orders.groupby("category")
        .agg(orders=("order_id", "nunique"), units_sold=("quantity", "sum"), revenue=("revenue", "sum"))
        .reset_index()
        .sort_values("revenue", ascending=False)
    )


def build_customer_rfm(orders: pd.DataFrame) -> pd.DataFrame:
    columns = ["customer_id", "recency_days", "frequency", "monetary", "segment"]
    if orders.empty:
        return pd.DataFrame(columns=columns)

    reference_date = orders["order_date"].max().normalize() + pd.Timedelta(days=1)
    rfm = (
        orders.groupby("customer_id")
        .agg(
            last_order=("order_date", "max"),
            frequency=("order_id", "nunique"),
            monetary=("revenue", "sum"),
        )
        .reset_index()
    )
    rfm["recency_days"] = (reference_date - rfm["last_order"].dt.normalize()).dt.days
    rfm = rfm.drop(columns="last_order")
    rfm["segment"] = "Occasional"
    rfm.loc[(rfm["frequency"] >= 3) & (rfm["monetary"] >= rfm["monetary"].median()), "segment"] = "Loyal"
    rfm.loc[(rfm["frequency"] == 1), "segment"] = "One-time"
    return rfm[columns].sort_values(["monetary", "frequency"], ascending=False)


def build_kpis(orders: pd.DataFrame) -> dict[str, float | int]:
    if orders.empty:
        return {"orders": 0, "customers": 0, "revenue": 0.0, "repeat_customer_rate_pct": 0.0, "average_order_value": 0.0}

    counts = orders.groupby("customer_id")["order_id"].nunique()
    repeat_rate = float((counts >= 2).mean() * 100)
    return {
        "orders": int(orders["order_id"].nunique()),
        "customers": int(orders["customer_id"].nunique()),
        "revenue": round(float(orders["revenue"].sum()), 2),
        "repeat_customer_rate_pct": round(repeat_rate, 2),
        "average_order_value": round(float(orders.groupby("order_id")["revenue"].sum().mean()), 2),
    }


def save_analysis(orders: pd.DataFrame, output_dir: str | Path) -> dict:
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    monthly = build_monthly_summary(orders)
    categories = build_category_summary(orders)
    rfm = build_customer_rfm(orders)
    kpis = build_kpis(orders)

    monthly.to_csv(output / "monthly_summary.csv", index=False)
    categories.to_csv(output / "category_summary.csv", index=False)
    rfm.to_csv(output / "customer_rfm.csv", index=False)
    pd.Series(kpis, name="value").to_csv(output / "kpis.csv", header=True)
    return kpis
