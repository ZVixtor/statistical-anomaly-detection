from pathlib import Path
import numpy as np
import pandas as pd

def detect_mad_outliers(series: pd.Series, threshold: float = 3.5) -> pd.Series:
    median = float(series.median())
    mad = float(np.median(np.abs(series - median)))
    if mad == 0:
        return pd.Series(False, index=series.index)
    modified_z_scores = 0.6745 * (series - median) / mad
    return np.abs(modified_z_scores) > threshold

def detect_iqr_outliers(series: pd.Series, multiplier: float = 1.5) -> pd.Series:
    q25 = series.quantile(0.25)
    q75 = series.quantile(0.75)
    iqr = q75 - q25
    lower_bound = q25 - multiplier * iqr
    upper_bound = q75 + multiplier * iqr
    return (series < lower_bound) | (series > upper_bound)

def run_anomaly_detection(
        data_path: str | Path = "data/processed/cleaned_earthquakes.csv",
        output_path: str | Path = "data/processed/earthquakes_anomalies.csv",
) -> pd.DataFrame:
    df = pd.read_csv(data_path)
    target_vars = ["mag", "depth", "rms", "inter_event_sec"]
    total_rows = len(df)
    summary_rows = []
    for col in target_vars:
        mad_flags = detect_mad_outliers(df[col], threshold=3.5)
        iqr_flags = detect_iqr_outliers(df[col], multiplier=1.5)
        consensus_flags = mad_flags & iqr_flags
        df[f"{col}_mad_outlier"] = mad_flags
        df[f"{col}_iqr_outlier"] = iqr_flags
        df[f"{col}_consensus_outlier"] = consensus_flags
        mad_count = int(mad_flags.sum())
        iqr_count = int(iqr_flags.sum())
        consensus_count = int(consensus_flags.sum())
        summary_rows.append({
            "variable": col,
            "mad_count": mad_count,
            "mad_pct": f"{(mad_count / total_rows) * 100:.2f}",
            "iqr_count": iqr_count,
            "iqr_pct": f"{(iqr_count / total_rows) * 100:.2f}",
            "consensus_count": consensus_count,
            "consensus_pct": f"{(consensus_count / total_rows) * 100:.2f}",
        })
    out_file = Path(output_path)
    out_file.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out_file, index=False)
    summary_df = pd.DataFrame(summary_rows)
    print("=== Statistical Anomaly Detection Summary ===")
    print(f"Total records evaluated: {total_rows:,}\n")
    print(summary_df.to_string(index=False))
    print(f"\nSaved flagged dataset to: {out_file}")
    return df

if __name__ == "__main__":
    run_anomaly_detection()
