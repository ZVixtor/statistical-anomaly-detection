# Statistical Anomaly Detection Pipeline on Global Seismic Data

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![SciPy](https://img.shields.io/badge/SciPy-Stats%20%26%20MLE-orange)
![License](https://img.shields.io/badge/License-MIT-green)

**Live Interactive Report (GitHub Pages):** [View Full Statistical Report](https://ZVixtor.github.io/statistical-anomaly-detection/)

## Executive Summary
This project implements an end-to-end statistical inference and non-parametric anomaly detection pipeline applied to **39,844 global earthquake records** ($M_w \ge 4.5$) sourced from the **USGS Earthquake Catalog** (December 2020 – December 2025).

Because geophysical observables exhibit severe right-skewness ($\gamma_1 > 2.2$) and heavy tails, classical parametric thresholds ($\mu \pm 3\sigma$) fail due to variance inflation. This pipeline benchmarks Maximum Likelihood Estimation (MLE) theoretical distribution fits via **Kolmogorov-Smirnov (K-S)** tests and compares two order-statistic anomaly detectors—**Modified Z-Score (MAD)** and **Tukey's Interquartile Range (IQR)**—to isolate high-confidence physical anomalies.

## Mathematical Formulation

### 1. Goodness-of-Fit (Kolmogorov-Smirnov Statistic)
Theoretical distributions (`Normal`, `Log-Normal`, `Exponential`, `Weibull`) are fitted via MLE and evaluated against the empirical cumulative distribution function $F_n(x)$:

$$D_n = \sup_x \left\vert{} F_n(x) - F(x) \right\vert{}$$

### 2. Non-Parametric Outlier Detectors
* **Modified Z-Score (Iglewicz & Hoaglin):**
  $$\text{MAD} = \text{median}\left(\vert{}x_i - \tilde{x}\vert{}\right), \qquad M_i = \frac{0.6745 \cdot (x_i - \tilde{x})}{\text{MAD}}, \qquad \vert{}M_i\vert{} > 3.5$$

* **Tukey's IQR Fences:**
  $$\text{IQR} = Q_3 - Q_1, \qquad x_i \notin \left[Q_1 - 1.5 \cdot \text{IQR},\; Q_3 + 1.5 \cdot \text{IQR}\right]$$

## Key Quantitative Findings

| Physical Observable | Best MLE Fit ($D_n$) | Skewness ($\gamma_1$) | MAD Outliers ($\vert{}M_i\vert{} > 3.5$) | Tukey IQR Outliers ($1.5\times$) | Consensus Outliers |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **Magnitude (`mag`)** | Normal ($0.205$) | $2.29$ | $2.83\%$ ($1,127$) | $4.74\%$ ($1,888$) | **$2.83\%$ ($1,127$)** |
| **Hypocentral Depth (`depth`)** | Weibull ($0.245$) | $3.58$ | $46.93\%$ ($18,699$) | $11.53\%$ ($4,594$) | **$11.53\%$ ($4,594$)** |
| **Travel-Time Residual (`rms`)** | Log-Normal ($0.020$) | $0.45$ | $0.06\%$ ($22$) | $1.05\%$ ($420$) | **$0.06\%$ ($22$)** |
| **Inter-Event Time ($\Delta t$)** | Weibull ($0.016$) | $2.40$ | $6.79\%$ ($2,705$) | $6.01\%$ ($2,395$) | **$6.01\%$ ($2,395$)** |

* **Detector Sensitivity Insight:** For `depth`, median clustering at the default crustal catalog depth ($10.0\text{ km}$) compresses $\text{MAD}$, causing Modified Z-Score to over-flag $46.93\%$ of records. Intersecting MAD with Tukey IQR resolves this artifact, isolating **$11.53\%$ ($4,594$ events)** corresponding to genuine deep-focus subduction earthquakes ($>113\text{ km}$).
* **Stochastic Recurrence:** Inter-event waiting times $\Delta t$ closely follow a **Weibull** distribution ($D_n = 0.016$), with **$6.01\%$ ($2,395$ events)** flagged as temporal anomalies (seismic swarms and mainshock-aftershock bursts).

## Visualizations

### Empirical vs. Theoretical MLE Distributions
![Theoretical Distribution Fits](reports/figures/distributions_fit.png)

### Detector Benchmarking & Seismic Time-Series Anomalies
![Detector Rate Comparison](reports/figures/detector_comparison.png)
![Seismic Anomalies Timeline](reports/figures/seismic_anomalies_timeline.png)

## Repository Architecture
```text
statistical-anomaly-detection/
├── data/
│   ├── raw/                  # Partitioned USGS CSV batches (gitignored)
│   └── processed/            # Cleaned & anomaly-flagged datasets (gitignored)
├── docs/
│   └── index.html            # Live HTML report deployed via GitHub Pages
├── src/
│   ├── __init__.py
│   ├── data_loader.py        # Batch ingestion, deduplication & delta-t engineering
│   ├── distributions.py      # MLE fitting & K-S goodness-of-fit tests
│   └── detector.py           # Modified Z-Score (MAD) & Tukey IQR engines
├── notebooks/
│   └── anomaly_report.ipynb  # Reproducible analytical report
├── reports/
│   └── figures/              # High-resolution (300 DPI) output figures
├── .gitignore
├── LICENSE
├── README.md
└── requirements.txt