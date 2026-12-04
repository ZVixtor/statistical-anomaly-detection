from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats

CANDIDATE_DISTRIBUTIONS = {
        "norm": stats.norm, 
        "lognorm": stats.lognorm, 
        "expon": stats.expon, 
        "weibull": stats.weibull_min
    }

def compute_distribution_stats(series: pd.Series) -> dict[str, float]:
    clean_s = series.dropna()
    q25 = clean_s.quantile(0.25)
    q75 = clean_s.quantile(0.75)
    return {
        "mean": clean_s.mean(),
        "std": clean_s.std(),
        "median": clean_s.median(),
        "iqr": q75 - q25,
        "skewness": clean_s.skew(),
        "kurtosis": clean_s.kurtosis(),
    }

def fit_and_evaluate_distributions(series: pd.Series) -> pd.DataFrame:
    data = series.dropna().to_numpy()
    positive_data = data[data > 0]
    results = []
    for name, dist in CANDIDATE_DISTRIBUTIONS.items():
        sample = positive_data if name in ["lognormal", "weibull"] else data
        params = dist.fit(sample)
        ks_stat, p_value = stats.kstest(sample, dist.cdf, args=params)
        results.append({
            "distribution": name,
            "ks_stat": float(ks_stat),
            "p_value": float(p_value),
            "params": params
        })
    results_df = pd.DataFrame(results).sort_values("ks_stat").reset_index(drop=True)
    return results_df

def run_distribution_analysis(data_path: str | Path = "data/processed/cleaned_earthquakes.csv",) -> None:
    df = pd.read_csv(data_path)
    target_vars = ["mag", "depth", "rms", "inter_event_sec"]
    for var in target_vars:
        print(f"\n=== Variable: {var} ===")
        desc = compute_distribution_stats(df[var])
        print(
            f"Mean: {desc['mean']:.4f} | Median: {desc['median']:.4f} | "
            f"IQR: {desc['iqr']:.4f} | Skewness: {desc['skewness']:.4f} | "
            f"Kurtosis: {desc['kurtosis']:.4f}"
        )
        fit_df = fit_and_evaluate_distributions(df[var])
        print(fit_df[["distribution", "ks_stat", "p_value"]].to_string(index=False))

if __name__ == "__main__":
    run_distribution_analysis()
