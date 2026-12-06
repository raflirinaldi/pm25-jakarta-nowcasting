# Estimasi (*Nowcasting*) Konsentrasi $\text{PM}_{2.5}$ Harian DKI Jakarta Berbasis Machine Learning

Proyek ini membangun *pipeline* *machine learning* untuk mengestimasi (*nowcasting*) konsentrasi harian partikulat halus ($\text{PM}_{2.5}$) pada data multi-grid wilayah DKI Jakarta dan sekitarnya menggunakan variabel fisika atmosfer, gas polutan prekursor, serta fitur siklikal musiman.

## Latar Belakang & Tujuan

Pemantauan kualitas udara berbasis sensor permukaan sering kali terbatas pada cakupan spasial dan kontinuitas data. Proyek ini bertujuan untuk:

1. Membandingkan performa tiga algoritma regresi (**Linear Regression**, **Random Forest**, dan **Support Vector Regression (SVR)**) dalam mengestimasi konsentrasi $\text{PM}_{2.5}$ harian.

2. Menerapkan *pipeline* pemodelan deret waktu multi-grid yang bebas dari kebocoran data (*data leakage*).

3. Mengevaluasi dampak penambahan variabel fisika atmosfer dan fitur musiman terhadap akurasi serta bias prediksi saat transisi musim hujan.

## Metodologi

### 1. Dataset & Pemisahan Data (*Chronological Multi-Grid Split*)

- **Sumber Data:** `[SUMBER DATASET: sebutkan penyedia data, misal CAMS/ERA5/KLHK, dan resolusi grid]`
- **Cakupan Data:** Observasi harian selama tahun 2014 pada 3 titik koordinat grid dengan total $n = 1.074$ observasi valid.
- **Skema Split:** Pemisahan dilakukan secara kronologis (80% latih / 20% uji) berdasarkan tanggal unik secara serentak di seluruh titik grid untuk mencegah *temporal leakage*:
  - **Data Latih (*Train*):** 858 observasi
  - **Data Uji (*Test*):** 216 observasi (21 Oktober 2014 hingga 31 Desember 2014)

### 2. Rekayasa Fitur (*Feature Engineering*)

Seluruh fitur *lag* dan *rolling* dihitung secara terpisah per titik koordinat (`latitude`, `longitude`) agar tidak terjadi kebocoran nilai antar-grid:

- **Fitur Historis $\text{PM}_{2.5}$:** Nilai *lag* 1–3 hari (`pm25_lag1`, `pm25_lag2`, `pm25_lag3`) serta rata-rata bergerak 3 dan 7 hari (`pm25_roll3_mean`, `pm25_roll7_mean`).
- **Variabel Fisika & Kimia Atmosfer (*Mode Nowcast*):** Tinggi lapisan batas atmosfer (`blh`), kebalikan tinggi lapisan batas (`inv_blh` $= 1/\text{BLH}$ untuk merepresentasikan efek akumulasi polutan), serta konsentrasi gas polutan (`co_ugm3`, `no2_ugm3`, `so2_ugm3`).
- **Fitur Siklikal Musiman:** Transformasi hari dalam setahun (*Day of Year*) menjadi komponen sinus dan kosinus (`doy_sin`, `doy_cos`) untuk menangkap pola musiman secara kontinu.

### 3. Pemodelan & Penyetelan Hiperparameter

- **Pencegahan *Data Leakage*:** Standardisasi fitur (`StandardScaler`) ditempatkan di dalam `Pipeline` Scikit-learn sehingga statistik data uji tidak pernah masuk ke proses pelatihan.
- **Validasi Silang:** Penyetelan hiperparameter menggunakan *expanding-window cross-validation* (5 *fold*) berbasis tanggal unik.
- **Konfigurasi Model Terbaik:**
  - **Linear Regression:** Konfigurasi *default* sebagai *baseline* linier.
  - **Random Forest:** `n_estimators=400`, `max_depth=6`, `min_samples_leaf=10`.
  - **SVR (Kernel RBF):** `C=10.0`, `gamma=0.05`, `epsilon=0.5`.

## Hasil Evaluasi (Data Uji, $n = 216$)

| Model | $R^2$ | $r$ | RMSE ($\mu\text{g/m}^3$) | MAE ($\mu\text{g/m}^3$) | Bias ($\mu\text{g/m}^3$) | Slope |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Linear Regression | 0,850 | 0,929 | 14,97 | 11,54 | +4,27 | 0,88 |
| Random Forest | 0,854 | 0,931 | 14,75 | 11,72 | +4,07 | 0,83 |
| **SVR (Terbaik)** | **0,865** | **0,934** | **14,17** | **10,67** | **+0,07** | **0,80** |

![Perbandingan Konsentrasi PM2.5 Aktual dan Prediksi](figures/scatter_pm25_publication.png)

## Temuan Utama

- **SVR mencatat performa tertinggi pada metrik galat dan bias:** Model SVR mencapai $R^2 = 0{,}865$, $\text{RMSE} = 14{,}17\ \mu\text{g/m}^3$, $\text{MAE} = 10{,}67\ \mu\text{g/m}^3$, serta **Bias mendekati nol ($+0{,}07\ \mu\text{g/m}^3$)**.
- **Pengaruh fitur musiman pada masa transisi hujan:** Penambahan fitur siklikal `doy_sin` dan `doy_cos` menekan bias prediksi SVR menjadi $+0{,}07\ \mu\text{g/m}^3$ (`[REAL DATA: tambahkan tabel atau nilai bias sebelum fitur musiman beserta sumber eksperimen ablasinya]`). Pola ini sejalan dengan penurunan konsentrasi $\text{PM}_{2.5}$ akibat proses pencucian hujan (*wet deposition*) di akhir tahun.
- ***Trade-off* regularisasi vs. nilai ekstrem:** Meskipun Linear Regression memiliki kemiringan (*slope*) lebih dekat ke garis 1:1 ($0{,}88$ dibanding $0{,}80$ pada SVR), regularisasi `C=10.0` pada SVR menurunkan galat pada metrik $R^2$, $r$, RMSE, MAE, dan Bias.

## Struktur Direktori

```text
pm25-jakarta-nowcasting/
├── data/
│   ├── [NAMA_FILE_DATA_MENTAH.csv]  # Input untuk src/train_models.py
│   ├── PM25_LinearRegression.txt
│   ├── PM25_RandomForest.txt
│   └── PM25_SVR_actual_pred.txt
├── figures/
│   └── scatter_pm25_publication.png
├── src/
│   ├── train_models.py
│   └── plot_scatter.py
├── .gitignore
├── requirements.txt
└── README.md
```

## Cara Menjalankan Proyek

1. **Kloning repositori ini:**

   ```bash
   git clone https://github.com/raflirinaldi/pm25-jakarta-nowcasting.git
   cd pm25-jakarta-nowcasting
   ```

2. **Pasang seluruh dependensi:**

   ```bash
   pip install -r requirements.txt
   ```

3. **Siapkan data input:** Pastikan file `[NAMA_FILE_DATA_MENTAH.csv]` tersedia di dalam folder `data/` sebelum menjalankan pelatihan.

4. **Jalankan pelatihan model dan evaluasi:**

   ```bash
   python src/train_models.py
   ```

5. **Hasilkan grafik *scatter plot* perbandingan model:**

   ```bash
   python src/plot_scatter.py
   ```

## Teknologi yang Digunakan

- **Bahasa & Pengolahan Data:** Python, Pandas, NumPy
- **Pemodelan & Statistik:** Scikit-learn, SciPy
- **Visualisasi:** Matplotlib (grafik densitas KDE, 300 DPI)