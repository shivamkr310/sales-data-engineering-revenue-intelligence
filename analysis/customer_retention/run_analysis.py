from pathlib import Path

from analysis.customer_retention.analyze import prepare_orders, save_analysis
from analysis.customer_retention.generate_data import generate_orders

ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = Path(__file__).resolve().parent / "output"


def main() -> None:
    raw = generate_orders()
    prepared = prepare_orders(raw)
    kpis = save_analysis(prepared, OUTPUT_DIR)
    print("Analysis complete. Summary:")
    for key, value in kpis.items():
        print(f"  {key.replace('_', ' ').title()}: {value}")
    print(f"Files saved to: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
