import numpy as np
import pandas as pd
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.svm import SVR
from sklearn.model_selection import GridSearchCV
from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error

# ==========================================================
# 1. KONFIGURASI (SESUAIKAN DENGAN FILE DATASET MENTAHMU)
# ==========================================================
DATA_PATH = r'c:\Users\MyBook Hype AMD\OneDrive\Documents\Project portofolio\data-aksmal\jakarta\jakarta_2014_filtered.txt'  # ganti ke nama file mentahmu (.csv / .txt)
SEP = r'\s+'                               # ganti ke r'\s+' jika dipisah spasi

DATE_COL   = 'date'
LAT_COL    = 'latitude'
LON_COL    = 'longitude'
TARGET_COL = 'PM25'                # sesuaikan jika nama kolomnya 'PM25'
ATM_COLS   = ['blh', 'co_ugm3', 'no2_ugm3', 'so2_ugm3']

# Pilih skenario pemodelan:
# - 'forecast' : prediksi H+1 (semua fitur atmosfer juga digeser t-1 agar murni peramalan)
# - 'nowcast'  : estimasi PM2.5 hari yang sama dari variabel atmosfer hari t + lag PM2.5
MODE = 'nowcast'

# ==========================================================
# 2. LOAD & FEATURE ENGINEERING PER GRID (BEBAS BOCOR ANTAR-TITIK)
# ==========================================================
df = pd.read_csv(DATA_PATH, sep=SEP)
# Deteksi otomatis jika kolom tanggal berupa integer YYYYMMDD (mis. 20140101)
if pd.api.types.is_numeric_dtype(df[DATE_COL]):
    df[DATE_COL] = pd.to_datetime(df[DATE_COL].astype(int).astype(str), format='%Y%m%d')
else:
    df[DATE_COL] = pd.to_datetime(df[DATE_COL])
df = df.sort_values([LAT_COL, LON_COL, DATE_COL]).reset_index(drop=True)

grp = df.groupby([LAT_COL, LON_COL], group_keys=False)

# Fitur lag & rolling rata-rata PM2.5 (dihitung terpisah per koordinat)
df['pm25_lag1'] = grp[TARGET_COL].shift(1)
df['pm25_lag2'] = grp[TARGET_COL].shift(2)
df['pm25_lag3'] = grp[TARGET_COL].shift(3)
df['pm25_roll3_mean'] = grp[TARGET_COL].transform(lambda s: s.shift(1).rolling(3).mean())
df['pm25_roll7_mean'] = grp[TARGET_COL].transform(lambda s: s.shift(1).rolling(7).mean())

# Fitur fisika atmosfer: 1 / BLH (tinggi lapisan batas berbanding terbalik dengan akumulasi polutan)
if 'blh' in df.columns:
    df['inv_blh'] = 1.0 / df['blh'].clip(lower=1.0)
    atm_base = ATM_COLS + ['inv_blh']
else:
    atm_base = [c for c in ATM_COLS if c in df.columns]

atm_features = []
if MODE == 'forecast':
    for col in atm_base:
        lag_col = f'{col}_lag1'
        df[lag_col] = grp[col].shift(1)
        atm_features.append(lag_col)
else:
    atm_features = atm_base

# Fitur musiman siklikal (menangkap pola kemarau vs penghujan)
doy = df[DATE_COL].dt.dayofyear
df['doy_sin'] = np.sin(2 * np.pi * doy / 365.25)
df['doy_cos'] = np.cos(2 * np.pi * doy / 365.25)

feature_cols = [
    LAT_COL, LON_COL,
    'pm25_lag1', 'pm25_lag2', 'pm25_lag3',
    'pm25_roll3_mean', 'pm25_roll7_mean',
    'doy_sin', 'doy_cos'
] + atm_features

df_model = df.dropna(subset=feature_cols + [TARGET_COL]).copy()

# ==========================================================
# 3. SPLIT KRONOLOGIS BERBASIS TANGGAL UNIK (80% TRAIN / 20% TEST)
# ==========================================================
df_model = df_model.sort_values([DATE_COL, LAT_COL, LON_COL]).reset_index(drop=True)
unique_dates = np.sort(df_model[DATE_COL].unique())
cutoff_date = unique_dates[int(len(unique_dates) * 0.8)]

train_df = df_model[df_model[DATE_COL] < cutoff_date].reset_index(drop=True)
test_df  = df_model[df_model[DATE_COL] >= cutoff_date].reset_index(drop=True)

X_train, y_train = train_df[feature_cols], train_df[TARGET_COL].values
X_test,  y_test  = test_df[feature_cols],  test_df[TARGET_COL].values

print(f"Mode           : {MODE}")
print(f"Train period   : {train_df[DATE_COL].min().date()} s/d {train_df[DATE_COL].max().date()} (n={len(train_df)})")
print(f"Test period    : {test_df[DATE_COL].min().date()} s/d {test_df[DATE_COL].max().date()} (n={len(test_df)})")
print(f"Jumlah grid uji: {test_df[[LAT_COL, LON_COL]].drop_duplicates().shape[0]} titik koordinat\n")

# Custom expanding-window CV berbasis tanggal unik (1 tanggal tidak terpecah antar-fold)
def make_date_cv_splits(date_series, n_splits=5):
    u_dates = np.sort(date_series.unique())
    folds = np.array_split(u_dates, n_splits + 1)
    splits = []
    for i in range(n_splits):
        tr_dates = np.concatenate(folds[:i + 1])
        va_dates = folds[i + 1]
        tr_idx = np.where(date_series.isin(tr_dates))[0]
        va_idx = np.where(date_series.isin(va_dates))[0]
        splits.append((tr_idx, va_idx))
    return splits

date_cv = make_date_cv_splits(train_df[DATE_COL], n_splits=5)

# ==========================================================
# 4. TRAINING & TUNING TANPA DATA LEAKAGE (SCALER DI DALAM PIPELINE)
# ==========================================================
models = {
    'Linear Regression': {
        'estimator': Pipeline([
            ('scaler', StandardScaler()),
            ('model', LinearRegression())
        ]),
        'param_grid': None,
        'outfile': 'PM25_LinearRegression.txt'
    },
    'Random Forest': {
        'estimator': RandomForestRegressor(random_state=42, n_jobs=-1),
        'param_grid': {
            'n_estimators': [200, 400],
            'max_depth': [6, 10, 15, None],
            'min_samples_leaf': [2, 5, 10]
        },
        'outfile': 'PM25_RandomForest.txt'
    },
    'SVR': {
        'estimator': Pipeline([
            ('scaler', StandardScaler()),
            ('model', SVR(kernel='rbf'))
        ]),
        'param_grid': {
            'model__C': [1.0, 10.0, 50.0, 100.0],
            'model__gamma': ['scale', 0.05, 0.1],
            'model__epsilon': [0.5, 1.0, 2.0]
        },
        'outfile': 'PM25_SVR_actual_pred.txt'
    }
}

summary_rows = []

for name, cfg in models.items():
    if cfg['param_grid'] is not None:
        search = GridSearchCV(
            cfg['estimator'],
            cfg['param_grid'],
            cv=date_cv,
            scoring='neg_root_mean_squared_error',
            n_jobs=-1
        )
        search.fit(X_train, y_train)
        best_model = search.best_estimator_
        best_params = search.best_params_
    else:
        best_model = cfg['estimator']
        best_model.fit(X_train, y_train)
        best_params = 'default'

    y_pred = best_model.predict(X_test)

    # Evaluasi metrik
    r2   = r2_score(y_test, y_pred)
    r    = np.corrcoef(y_test, y_pred)[0, 1]
    rmse = np.sqrt(mean_squared_error(y_test, y_pred))
    mae  = mean_absolute_error(y_test, y_pred)
    bias = np.mean(y_pred - y_test)
    slope, _ = np.polyfit(y_test, y_pred, 1)

    summary_rows.append({
        'Model': name, 'R2': round(r2, 3), 'r': round(r, 3),
        'RMSE': round(rmse, 2), 'MAE': round(mae, 2),
        'Bias': round(bias, 2), 'Slope': round(slope, 2)
    })
    print(f"[{name}] Best Params: {best_params}")

    # Simpan hasil dalam format yang sama persis dengan skrip scatter plot
    out_df = pd.DataFrame({
        'date': test_df[DATE_COL].dt.strftime('%Y-%m-%d'),
        'latitude': test_df[LAT_COL],
        'longitude': test_df[LON_COL],
        'PM25_actual': np.round(y_test, 2),
        'PM25_pred': np.round(y_pred, 3)
    })
    out_df.to_csv(cfg['outfile'], sep=' ', index=False)

print("\n=== RINGKASAN EVALUASI DATA UJI ===")
print(pd.DataFrame(summary_rows).to_string(index=False))