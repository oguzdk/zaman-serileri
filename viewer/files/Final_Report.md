# End-to-End Time Series Analysis and Forecasting
**Course:** ENM316 Statistical Forecasting and Time Series

## 1. Dataset Introduction
The dataset chosen for this analysis is the **PJM Hourly Energy Consumption Data (PJM East Region - PJME)**, sourced from Kaggle's Hourly Energy Consumption archive. This dataset records the energy usage in Megawatts (MW) for the region.
- **Time Dimension:** The original data is recorded hourly. To improve the robustness of our models and reduce noise from intra-day variations, the dataset was resampled to a **Daily frequency** by calculating the daily mean energy consumption.
- **Number of Observations:** The original dataset contained 145,366 hourly observations spanning from January 1, 2002, to August 3, 2018. After resampling, we operate on **6,059 daily observations**.
- **Missing Data:** There were 0 missing values in the raw dataset. To ensure completeness after resampling to daily frequency, a linear interpolation approach was implemented, but no missing values were ultimately found.
- **Data Range:** The daily average energy consumption varies widely depending on the season, with a minimum observed value of **19,769.04 MW** and a maximum of **52,229.83 MW**.

## 2. Descriptive Statistics & Visualization
To understand the central tendency and dispersion of the energy consumption, fundamental statistics were calculated on the daily series:
- **Mean:** 32,080.03 MW
- **Variance:** 21,963,132.47 MW²
- **Standard Deviation:** 4,686.48 MW
- **Coefficient of Variation (CV):** 0.1461 (indicating moderate volatility relative to the mean).

### Time Series Visualization
![Daily Energy Consumption](charts/daily_energy.png)
*Figure 1: PJM East Region Daily Energy Consumption over time.*

## 3. Structural Analysis
### Trend & Seasonality
Observing the time series plot, energy consumption is highly seasonal. Peak consumption occurs twice a year: during summer (due to cooling/air conditioning) and winter (due to heating). The overall trend remains relatively stable over the 16-year period, with no aggressive upward or downward drift.

To further analyze this structure, seasonal decomposition was performed (assuming a 365-day additive seasonal period):
![Decomposition](charts/decomposition.png)
*Figure 2: Additive Seasonal Decomposition (Observed, Trend, Seasonal, Residual).*

### Stationarity
To mathematically verify if the series is stationary, the **Augmented Dickey-Fuller (ADF) Test** was applied:
- **ADF Statistic:** -8.2622
- **p-value:** 0.0000
- **Critical Values:** 1% (-3.431), 5% (-2.862), 10% (-2.567)

Since the ADF statistic (-8.26) is much lower than the 1% critical value and the p-value is effectively 0, we **reject the null hypothesis of a unit root**. The series is stationary, meaning its statistical properties do not change heavily over time, making it suitable for forecasting without differencing.

## 4. Forecasting Methodology
The dataset was split into a Training set (all data except the last 365 days) and a Test set (the last 365 days, simulating a one-year forecasting horizon). Three distinct approaches were used:

### 1. Simple Method: Naive Forecasting
The Naive model uses the last observed value from the training set as the constant forecast for the entire test period. This serves as our baseline.

### 2. Statistical Method: Holt-Winters Exponential Smoothing
Since the data contains clear additive seasonality, Holt-Winters Exponential Smoothing was chosen. The model was configured with both an additive trend and an additive seasonal component (period = 365).

### 3. Machine Learning: Support Vector Regression (SVR)
A Machine Learning approach was applied using the `SVR` algorithm, perfectly aligning with the methods taught in the course. SVR is highly effective in capturing non-linear relationships. 
To prepare the data for SVR:
- **Lag Features:** 30 days of historical lag features were extracted.
- **Scaling:** Features and the target variable were scaled using `MinMaxScaler` prior to modeling, ensuring the SVM margin calculations were properly optimized.

## 5. Evaluation & Comparison
For each method, three error metrics were computed:
1. **MAE** (Mean Absolute Error)
2. **RMSE** (Root Mean Squared Error)
3. **MAPE** (Mean Absolute Percentage Error)

| Model | MAE (MW) | RMSE (MW) | MAPE (%) |
|-------|----------|-----------|----------|
| **Naive** | 6376.79 | 7200.43 | 22.17% |
| **Holt-Winters Exp. Smoothing** | 2864.74 | 3739.80 | 8.93% |
| **Support Vector Regression (SVR)** | **1736.23** | **2228.97** | **5.57%** |

### Discussion
The **Support Vector Regression (SVR)** model significantly outperformed both the Naive baseline and the Holt-Winters statistical method across all metrics. The statistical method struggled slightly with the sheer length and complexity of a 365-day seasonal cycle over a 16-year training period, although it captured the overall structure much better than the baseline. 

The SVR model, aided by 30-day lag features and proper `MinMaxScaler` scaling, was highly successful in mapping complex, non-linear relationships, resulting in an exceptionally low MAPE of 5.57%.

## 6. Forecast Visualization
![Forecast Comparison](charts/forecast_comparison.png)
*Figure 3: Overall comparison of Naive, Exponential Smoothing, and Random Forest models.*

![SVR Forecast](charts/svr_forecast.png)
*Figure 4: The Support Vector Regression (SVR) Forecast mapped cleanly against the Actual Test values.*
