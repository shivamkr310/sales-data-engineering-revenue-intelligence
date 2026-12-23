import numpy as np
import pandas as pd


def generate_orders(seed: int = 17, customers: int = 350, orders: int = 1800) -> pd.DataFrame:
    """Generate repeat-purchase sample orders; all records are fictional."""
    rng = np.random.default_rng(seed)
    customer_ids = [f"C{number:04d}" for number in range(1, customers + 1)]
    dates = pd.Timestamp("2025-01-01") + pd.to_timedelta(rng.integers(0, 365, orders), unit="D")
    categories = rng.choice(["Electronics", "Home", "Books", "Fitness", "Beauty"], orders)
    quantities = rng.integers(1, 5, orders)
    prices = np.round(rng.uniform(199, 8999, orders), 2)
    rows = pd.DataFrame({
        "order_id": [f"ORD-{number:06d}" for number in range(1, orders + 1)],
        "customer_id": rng.choice(customer_ids, orders),
        "order_date": dates,
        "category": categories,
        "quantity": quantities,
        "unit_price": prices,
        "status": rng.choice(["completed", "cancelled", "returned"], orders, p=[0.88, 0.08, 0.04]),
    })
    return rows
