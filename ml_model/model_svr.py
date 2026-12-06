import pandas as pd
from sklearn.svm import SVR
from sklearn.preprocessing import StandardScaler

# LOAD DATA
df = pd.read_csv(r"c:\Users\MyBook Hype AMD\OneDrive\Documents\Project portofolio\data-aksmal\jakarta\jakarta_2014_filtered.txt", sep=r"\s+")
df['date'] = pd.to_datetime(df['date'], format='%Y%m%d')
df = df.sort_values(['latitude','longitude','date'])

# LAG FEATURES
for lag in [1, 2, 3]:
    df[f'PM25_lag{lag}'] = (
df.groupby(['latitude','longitude'])['PM25'].shift(lag)\
    )
    
df.dropna(inplace=True)

X = df[['latitude','longitude','PM25_lag1','PM25_lag2','PM25_lag3']]
y = df['PM25']

# SCALING
scaler_X = StandardScaler()
scaler_y = StandardScaler()
X_scaled = scaler_X.fit_transform(X)
y_scaled = scaler_y.fit_transform(y.values.reshape(-1,1)).flatten()

# TRAIN-TEST SPLIT
split = int(0.8 * len(df))
X_train, X_test = X_scaled[:split], X_scaled[split:]
y_train, y_test = y_scaled[:split], y_scaled[split:]

# MODEL SVR
model = SVR(kernel='rbf', C=100, gamma=0.1, epsilon=0.1)
model.fit(X_train, y_train)

# PREDIKSI
y_pred_scaled = model.predict(X_test)
y_pred = scaler_y.inverse_transform(y_pred_scaled.reshape(-1,1)).flatten()
y_actual = scaler_y.inverse_transform(y_test.reshape(-1,1)).flatten()

# AMBIL INFO DATE, LAT, LON (TEST SET)
meta = (
df.iloc[split:][['date','latitude','longitude']].reset_index(drop=True)
)
# OUTPUT
out = pd.concat(
    [meta,
        pd.DataFrame({
        'PM25_actual': y_actual,
        'PM25_pred': y_pred
    })],
    axis=1
)

out.to_csv(
    "PM25_SVR_actual_pred.txt",
    sep=" ",
    index=False,
    float_format="%.3f"
)

print("SVR selesai & output lengkap")