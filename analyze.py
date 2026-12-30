# analyze.py
# SUMMARY: Distance since the last service matters most (breakdown cars average 11,678 km vs 7,261 km), then
# how hard the car is driven (daily km, load factor). Odometer and age do NOT matter: both groups average ~5.9 years.
#
# fleet_history.csv has one row per car (120) and a "broke_down" column (1 = it later broke down).
# Run:  python analyze.py   (needs pandas)

import pandas as pd

CSV_FILE = "fleet_history.csv"
FEATURES = ["odometer_km", "km_since_service", "avg_daily_km", "load_factor", "age_years"]
MIN_SIGNAL = 0.10        # a column must be at least this far from AUC 0.5 ("no signal") to count


def separation(df: pd.DataFrame, column: str) -> float:
    """AUC: chance a random broken-down car ranks higher on `column` than a random healthy one.

    0.5 = no separation, 1.0 = perfect, below 0.5 = the opposite direction.
    """
    ranks = df[column].rank()
    broke = df["broke_down"] == 1
    n1, n0 = broke.sum(), (~broke).sum()
    return (ranks[broke].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)


def main() -> None:
    df = pd.read_csv(CSV_FILE)

    # Step 1: compare the two groups, column by column.
    print(f"{len(df)} cars, {df['broke_down'].sum()} broke down\n")
    table = df.groupby("broke_down")[FEATURES].mean().T
    table.columns = ["healthy_mean", "broke_down_mean"]
    table["auc"] = [separation(df, c) for c in FEATURES]
    table["verdict"] = ["SEPARATES" if abs(a - 0.5) >= MIN_SIGNAL else "no signal" for a in table["auc"]]
    print(table.round(3), "\n")

    # Step 2: risk score 0-100 from the columns that separate, weighted by how strongly they do.
    # Each car's percentile (0-1) in a column, times that column's weight, summed and scaled to 100.
    used = table[table["verdict"] == "SEPARATES"]
    weights = (used["auc"] - 0.5).abs() / (used["auc"] - 0.5).abs().sum()
    print("Risk score weights:", {c: round(w, 2) for c, w in weights.items()}, "\n")
    percentiles = df[list(used.index)].rank(pct=True)
    df["risk_score"] = 100 * sum(percentiles[c] * w for c, w in weights.items())

    # Step 3: rank, highest risk first.
    ranked = df.sort_values("risk_score", ascending=False)
    print("Top 10 cars by breakdown risk:")
    print(ranked[["car_id", "risk_score", "km_since_service", "avg_daily_km", "load_factor", "broke_down"]]
          .head(10).round(1).to_string(index=False))

    # Sanity checks: does the score actually line up with real breakdowns?
    print(f"\nScore separation (AUC): {separation(df, 'risk_score'):.3f}")
    bad = (df["km_since_service"] > df["odometer_km"]).sum()
    print(f"Data note: {bad} rows have km_since_service > odometer_km (impossible); kept as-is.")


if __name__ == "__main__":
    main()
