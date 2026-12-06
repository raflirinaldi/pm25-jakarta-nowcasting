import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import gaussian_kde
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

# ==========================================================
# 1. KONFIGURASI & LOAD DATA HASIL TRAINING TERBARU
# ==========================================================
files = {
    '(a) Linear Regression': 'PM25_LinearRegression.txt',
    '(b) Random Forest': 'PM25_RandomForest.txt',
    '(c) SVR': 'PM25_SVR_actual_pred.txt'
}

# Ubah ke False jika ingin warna solid berbeda per model (tanpa skala densitas)
USE_DENSITY_COLOR = True

model_colors = {
    '(a) Linear Regression': '#1f77b4',
    '(b) Random Forest': '#2ca02c',
    '(c) SVR': '#d62728'
}

dfs = {label: pd.read_csv(fp, sep=r'\s+') for label, fp in files.items()}

# Batas sumbu seragam & jarak tick adaptif mengikuti rentang data multi-grid
global_max = max(
    max(df['PM25_actual'].max(), df['PM25_pred'].max()) for df in dfs.values()
)
padded_max = global_max * 1.03

if padded_max <= 100:
    tick_step = 20
elif padded_max <= 160:
    tick_step = 25
elif padded_max <= 250:
    tick_step = 50
else:
    tick_step = 100

axis_limit = np.ceil(padded_max / tick_step) * tick_step

# Hitung kepadatan titik (KDE) sekaligus agar skala colorbar identik di ketiga panel
kde_values = {}
if USE_DENSITY_COLOR:
    for label, df in dfs.items():
        xy = np.vstack([df['PM25_actual'].values, df['PM25_pred'].values])
        kde_values[label] = gaussian_kde(xy)(xy)
    vmin = min(z.min() for z in kde_values.values())
    vmax = max(z.max() for z in kde_values.values())

# ==========================================================
# 2. PENGATURAN GAYA PUBLIKASI
# ==========================================================
plt.rcParams.update({
    'font.family': 'sans-serif',
    'font.size': 10,
    'axes.titlesize': 11,
    'axes.labelsize': 10.5,
    'xtick.labelsize': 9.5,
    'ytick.labelsize': 9.5,
    'legend.fontsize': 8.5,
    'figure.dpi': 150
})

fig, axes = plt.subplots(1, 3, figsize=(14.5, 4.8), sharex=True, sharey=True)

sc_ref = None
for ax, (label, df) in zip(axes, dfs.items()):
    y_true = df['PM25_actual'].values
    y_pred = df['PM25_pred'].values

    # Metrik evaluasi & regresi linier
    r2 = r2_score(y_true, y_pred)
    r = np.corrcoef(y_true, y_pred)[0, 1]
    rmse = np.sqrt(mean_squared_error(y_true, y_pred))
    mae = mean_absolute_error(y_true, y_pred)
    bias = np.mean(y_pred - y_true)
    slope, intercept = np.polyfit(y_true, y_pred, 1)

    # Plot sebaran titik
    if USE_DENSITY_COLOR:
        z = kde_values[label]
        idx = z.argsort()  # titik paling padat digambar di lapisan paling atas
        sc = ax.scatter(
            y_true[idx], y_pred[idx], c=z[idx], cmap='viridis',
            vmin=vmin, vmax=vmax, s=32, alpha=0.85, edgecolors='none', zorder=3
        )
        sc_ref = sc
        trend_color = '#d62728'
    else:
        ax.scatter(
            y_true, y_pred, color=model_colors[label],
            s=36, alpha=0.65, edgecolors='white', linewidths=0.5, zorder=3
        )
        trend_color = model_colors[label]

    # Garis identitas 1:1 & garis tren
    x_line = np.linspace(0, axis_limit, 200)
    sign = '+' if intercept >= 0 else '-'
    ax.plot(x_line, x_line, color='#333333', linestyle='--', lw=1.2, label='Garis 1:1', zorder=2)
    ax.plot(
        x_line, slope * x_line + intercept, color=trend_color, lw=1.8,
        label=f'Fit: y = {slope:.2f}x {sign} {abs(intercept):.2f}', zorder=4
    )

    # Kotak statistik (satuan µg/m³ mengikuti label sumbu)
    stats_text = (
        f"R² = {r2:.3f}\n"
        f"r = {r:.3f}\n"
        f"RMSE = {rmse:.2f}\n"
        f"MAE = {mae:.2f}\n"
        f"Bias = {bias:+.2f}\n"
        f"n = {len(y_true)}"
    )
    ax.text(
        0.04, 0.96, stats_text, transform=ax.transAxes,
        verticalalignment='top', fontsize=8.3,
        bbox=dict(boxstyle='round,pad=0.3', facecolor='white', edgecolor='#cccccc', alpha=0.9),
        zorder=5
    )

    # Format sumbu, aspek rasio persegi (1:1), dan grid halus
    ax.set_title(label, fontweight='bold', loc='left', pad=8)
    ax.set_xlabel('PM2.5 Aktual (µg/m³)')
    ax.set_xlim(0, axis_limit)
    ax.set_ylim(0, axis_limit)
    ax.set_xticks(np.arange(0, axis_limit + 1, tick_step))
    ax.set_yticks(np.arange(0, axis_limit + 1, tick_step))
    ax.set_aspect('equal', adjustable='box')
    ax.grid(True, linestyle=':', alpha=0.45, zorder=1)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.legend(loc='lower right', frameon=True, facecolor='white', framealpha=0.92)

axes[0].set_ylabel('PM2.5 Prediksi (µg/m³)')

# Judul dinamis membaca periode data uji otomatis dari file
sample_df = next(iter(dfs.values()))
dates_dt = pd.to_datetime(sample_df['date'])
period_str = f"{dates_dt.min().strftime('%d %b %Y')}–{dates_dt.max().strftime('%d %b %Y')}"

fig.suptitle(
    f'Perbandingan Konsentrasi PM2.5 Aktual dan Prediksi – Mode Nowcast ({period_str})',
    fontsize=12.5, fontweight='bold', y=1.01
)

plt.tight_layout()

# Colorbar densitas bersama dengan skala seragam
if USE_DENSITY_COLOR and sc_ref is not None:
    fig.subplots_adjust(right=0.92)
    cbar_ax = fig.add_axes([0.935, 0.16, 0.015, 0.70])
    cbar = fig.colorbar(sc_ref, cax=cbar_ax)
    cbar.set_label('Kepadatan Titik (KDE)', fontsize=9.5)

plt.savefig('scatter_pm25_publication.png', dpi=300, bbox_inches='tight')
plt.show()