import pandas as pd
from sklearn.ensemble import RandomForestRegressor

df = pd.read_csv(r"c:\Users\MyBook Hype AMD\OneDrive\Documents\Project portofolio\data-aksmal\jakarta\jakarta_2014_filtered.txt", sep=r"\s+")
df['date'] = pd.to_datetime(df['date'], format='%Y%m%d')
df = df.sort_values(['latitude','longitude','date'])

for lag in [1,2,3]:
    df[f'PM25_lag{lag}'] = (
df.groupby(['latitude','longitude'])['PM25'].shift(lag)
)

df.dropna(inplace=True)

X = df[['latitude','longitude','PM25_lag1','PM25_lag2','PM25_lag3']]
y = df['PM25']

split = int(0.8*len(df))
X_train, X_test = X.iloc[:split], X.iloc[split:]
y_train, y_test = y.iloc[:split], y.iloc[split:]

model = RandomForestRegressor(
    n_estimators=300,
    max_depth=12,
    random_state=42,
    n_jobs=-1
)

model.fit(X_train, y_train)

df_out = df.iloc[split:].copy()
df_out['PM25_actual'] = df_out['PM25']
df_out['PM25_pred'] = model.predict(X_test)

df_out[['date','latitude','longitude','PM25_actual','PM25_pred']] \
    .to_csv("PM25_RandomForest.txt", sep=" ", index=False,

float_format="%.3f")
print(" Random Forest selesai")