# Customer Purchase & Retention Analysis

This analysis looks at repeat purchasing behaviour in a small order-level dataset. It is designed to practise the questions a business analyst would ask before presenting results: how much revenue is recorded, how many customers return, which categories contribute most, and how customer activity changes month to month.

The sample data is generated locally and is synthetic. It should not be interpreted as actual company performance.

## Run

```bash
pip install -r requirements.txt
python -m analysis.customer_retention.run_analysis
```

The script writes CSV summaries to `analysis/customer_retention/output/`.

## Measures

- Revenue and order count by month
- Revenue by product category
- Customer repeat-purchase rate
- Customer-level recency, frequency, and monetary value (RFM)
- A simple RFM segment label for exploratory analysis

## Notes

- Revenue is calculated from completed sample orders only.
- Repeat purchase means a customer has at least two completed orders in the observation window.
- RFM scores are relative to the generated dataset; they are not a universal customer-value standard.
