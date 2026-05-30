import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from statsmodels.tsa.seasonal import seasonal_decompose
from statsmodels.tsa.stattools import adfuller
from statsmodels.tsa.holtwinters import Holt, ExponentialSmoothing
from sklearn.metrics import mean_absolute_error, mean_squared_error, mean_absolute_percentage_error
from sklearn.svm import SVR
from sklearn.preprocessing import MinMaxScaler
import warnings
import os

warnings.filterwarnings('ignore')

# Set plot style
plt.style.use('ggplot')
sns.set_palette('husl')

# Create charts directory
os.makedirs('charts', exist_ok=True)

# 1. Load Data
df = pd.read_csv('archive/PJME_hourly.csv')
df['Datetime'] = pd.to_datetime(df['Datetime'])
df.set_index('Datetime', inplace=True)
df.sort_index(inplace=True)

# Find observation count and date range before resampling
obs_count_hourly = len(df)
date_range_start = df.index.min()
date_range_end = df.index.max()
missing_values = df.isnull().sum().values[0]

# Resample to Daily frequency to make it manageable
df_daily = df.resample('D').mean()
obs_count_daily = len(df_daily)
missing_values_daily = df_daily.isnull().sum().values[0]

# Handle any missing values using Linear Interpolation (time-based)
if missing_values_daily > 0:
    df_daily['PJME_MW'] = df_daily['PJME_MW'].interpolate(method='time')

# Calculate basic statistics
mean_val = df_daily['PJME_MW'].mean()
var_val = df_daily['PJME_MW'].var()
std_val = df_daily['PJME_MW'].std()
cv_val = std_val / mean_val
min_val = df_daily['PJME_MW'].min()
max_val = df_daily['PJME_MW'].max()

with open('stats_summary.txt', 'w') as f:
    f.write(f"Hourly Obs: {obs_count_hourly}\n")
    f.write(f"Date Range: {date_range_start} to {date_range_end}\n")
    f.write(f"Missing Hourly: {missing_values}\n")
    f.write(f"Daily Obs: {obs_count_daily}\n")
    f.write(f"Missing Daily (Handled by interpolation): {missing_values_daily}\n")
    f.write(f"Min: {min_val:.2f}, Max: {max_val:.2f}\n")
    f.write(f"Mean: {mean_val:.2f}\n")
    f.write(f"Variance: {var_val:.2f}\n")
    f.write(f"Std Dev: {std_val:.2f}\n")
    f.write(f"CV: {cv_val:.4f}\n")

# Visualization 1: Time Series Plot
plt.figure(figsize=(12, 5))
plt.plot(df_daily.index, df_daily['PJME_MW'], color='blue', alpha=0.7)
plt.title('PJM East Region Daily Energy Consumption (MW)')
plt.xlabel('Date')
plt.ylabel('Energy Consumption (MW)')
plt.tight_layout()
plt.savefig('charts/daily_energy.png')
plt.close()

# Structural Analysis: Decomposition
decomposition = seasonal_decompose(df_daily['PJME_MW'].dropna(), model='additive', period=365)
fig = decomposition.plot()
fig.set_size_inches(12, 8)
plt.tight_layout()
plt.savefig('charts/decomposition.png')
plt.close()

# Stationarity Test: ADF
adf_result = adfuller(df_daily['PJME_MW'].dropna())
with open('stats_summary.txt', 'a') as f:
    f.write(f"ADF Statistic: {adf_result[0]:.4f}\n")
    f.write(f"p-value: {adf_result[1]:.4f}\n")
    f.write(f"Critical Values: {adf_result[4]}\n")

# --- FORECASTING ---
# Train-Test Split (Last 365 days for testing)
test_size = 365
train = df_daily.iloc[:-test_size]
test = df_daily.iloc[-test_size:]

def evaluate_forecast(y_true, y_pred):
    mae = mean_absolute_error(y_true, y_pred)
    rmse = np.sqrt(mean_squared_error(y_true, y_pred))
    mape = mean_absolute_percentage_error(y_true, y_pred) * 100 # Converting to percentage
    return mae, rmse, mape

results = {}

# 1. Simple Method: Naive Forecasting
naive_pred = np.repeat(train['PJME_MW'].iloc[-1], len(test))
results['Naive'] = evaluate_forecast(test['PJME_MW'], naive_pred)

# 2. Statistical Method: Holt-Winters Exponential Smoothing
# (Using the same method taught in class for handling trend & seasonality)
hw_model = ExponentialSmoothing(train['PJME_MW'], trend='add', seasonal='add', seasonal_periods=365).fit()
hw_pred = hw_model.forecast(len(test))
results['Exponential_Smoothing'] = evaluate_forecast(test['PJME_MW'], hw_pred)

# 3. Machine Learning: SVR (Support Vector Regression)
# Creating lag features similarly to the class material
def create_lag_features(data, lag=30):
    df_lag = data.copy()
    for i in range(1, lag+1):
        df_lag[f'lag_{i}'] = df_lag['PJME_MW'].shift(i)
    df_lag.dropna(inplace=True)
    return df_lag

# Use 30 days of lags
lag_value = 30
df_lag = create_lag_features(df_daily[['PJME_MW']], lag=lag_value)

train_ml = df_lag.loc[df_lag.index < test.index.min()]
test_ml = df_lag.loc[df_lag.index >= test.index.min()]

X_train = train_ml.drop('PJME_MW', axis=1)
y_train = train_ml['PJME_MW']
X_test = test_ml.drop('PJME_MW', axis=1)
y_test = test_ml['PJME_MW']

# Scaling features and target using MinMaxScaler as taught in class
scaler_X = MinMaxScaler()
scaler_y = MinMaxScaler()

X_train_scaled = scaler_X.fit_transform(X_train)
X_test_scaled = scaler_X.transform(X_test)
y_train_scaled = scaler_y.fit_transform(y_train.values.reshape(-1, 1))

# Fit SVR Model
svr = SVR(kernel='rbf', C=100, epsilon=0.1, gamma=0.1)
svr.fit(X_train_scaled, y_train_scaled.ravel())

# Predict
y_pred_svr_scaled = svr.predict(X_test_scaled)
svr_pred = scaler_y.inverse_transform(y_pred_svr_scaled.reshape(-1, 1)).flatten()
svr_pred_series = pd.Series(svr_pred, index=y_test.index)

results['SVR'] = evaluate_forecast(y_test, svr_pred_series)

# Save metrics
with open('stats_summary.txt', 'a') as f:
    f.write("\nEvaluation Metrics:\n")
    for model, metrics in results.items():
        f.write(f"{model} -> MAE: {metrics[0]:.2f}, RMSE: {metrics[1]:.2f}, MAPE: {metrics[2]:.2f}%\n")

# Visualization: Actual vs Predicted (Comparison)
plt.figure(figsize=(15, 6))
plt.plot(train.index[-365:], train['PJME_MW'][-365:], label='Train (Last 365 Days)')
plt.plot(test.index, test['PJME_MW'], label='Actual Test', color='black')
plt.plot(test.index, naive_pred, label='Naive Predict')
plt.plot(test.index, hw_pred, label='Exp Smoothing Predict')
plt.plot(test.index, svr_pred_series, label='SVR Predict')
plt.title('Forecasting Models Comparison vs Actuals')
plt.xlabel('Date')
plt.ylabel('Energy Consumption (MW)')
plt.legend()
plt.tight_layout()
plt.savefig('charts/forecast_comparison.png')
plt.close()

# Visualization: Actual vs Predicted (SVR Only for clarity)
plt.figure(figsize=(15, 6))
plt.plot(test.index, test['PJME_MW'], label='Actual Test', color='black')
plt.plot(test.index, svr_pred_series, label='SVR Predict', color='red')
plt.title('Support Vector Regression (SVR) Forecast vs Actuals')
plt.xlabel('Date')
plt.ylabel('Energy Consumption (MW)')
plt.legend()
plt.tight_layout()
plt.savefig('charts/svr_forecast.png')
plt.close()

print("Script completed successfully. Stats saved to stats_summary.txt and charts saved in /charts.")
