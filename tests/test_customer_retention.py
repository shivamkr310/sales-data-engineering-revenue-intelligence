import pandas as pd
import pytest

from analysis.customer_retention.analyze import (
    build_customer_rfm, build_kpis, prepare_orders,
)


def sample_orders():
    return pd.DataFrame([
        {"order_id": "A1", "customer_id": "C1", "order_date": "2025-01-01", "category": "books", "quantity": 2, "unit_price": 100, "status": "completed"},
        {"order_id": "A2", "customer_id": "C1", "order_date": "2025-02-01", "category": "books", "quantity": 1, "unit_price": 100, "status": "completed"},
        {"order_id": "A3", "customer_id": "C2", "order_date": "2025-02-02", "category": "home", "quantity": 1, "unit_price": 50, "status": "cancelled"},
    ])


def test_prepare_filters_cancelled_and_calculates_revenue():
    orders = prepare_orders(sample_orders())
    assert len(orders) == 2
    assert orders["revenue"].sum() == 300


def test_repeat_rate_and_rfm():
    orders = prepare_orders(sample_orders())
    kpis = build_kpis(orders)
    assert kpis["customers"] == 1
    assert kpis["repeat_customer_rate_pct"] == 100.0
    assert build_customer_rfm(orders).iloc[0]["frequency"] == 2


def test_missing_columns_raise_clear_error():
    with pytest.raises(ValueError, match="Missing required columns"):
        prepare_orders(pd.DataFrame({"order_id": ["A1"]}))
