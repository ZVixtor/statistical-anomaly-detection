from pathlib import Path
import pandas as pd

def load_raw_data (raw_dir : str | Path) -> pd.DataFrame:
    raw_path = Path(raw_dir)
    csv_files = sorted(raw_path.glob("*.csv"))
    if not csv_files:
        raise FileNotFoundError(f"No CSV files found in {raw_path}")
    dataframes = [pd.read_csv(file) for file in csv_files]
    combined_df = pd.concat(dataframes, ignore_index=True)
    return combined_df

def clean_seismic_data (df : pd.DataFrame) -> pd.DataFrame:
    df_clean = df.copy()  
    df_clean["time"] = pd.to_datetime(df_clean["time"], utc=True)
    df_clean = df_clean.sort_values("time")
    numeric_cols = ["latitude", "longitude", "depth", "mag", "rms"]
    for col in numeric_cols:
        df_clean[col] = pd.to_numeric(df_clean[col], errors="coerce")
    df_clean = df_clean[df_clean["depth"] >= 0]
    df_clean["inter_event_sec"] = df_clean["time"].diff().dt.total_seconds()
    selected_cols = ["id", "time", "latitude", "longitude", "depth", "mag", "rms", "inter_event_sec", "place",]
    df_clean = df_clean[selected_cols].dropna(subset=["time", "depth", "mag", "rms", "inter_event_sec"])
    df_clean = df_clean.reset_index(drop=True)
    return df_clean

def run_pipeline(raw_dir : str | Path = "data/raw", output_path : str | Path = "data/processed/cleaned_earthquakes.csv") -> pd.DataFrame:
    raw_df = load_raw_data(raw_dir)
    cleaned_df = clean_seismic_data(raw_df)
    out_file = Path(output_path)
    out_file.parent.mkdir(parents=True, exist_ok=True)
    cleaned_df.to_csv(out_file, index=False)
    print("=== Data Wrangling Audit Summary ===")
    print(f"Raw records ingested: {len(raw_df)}")
    print(f"Cleaned records saved: {len(cleaned_df)}")
    print(f"Records dropped: {len(raw_df) - len(cleaned_df)}")
    print(f"Saved processed dataset to: {out_file}")
    return cleaned_df

if __name__ == "__main__":
    run_pipeline()