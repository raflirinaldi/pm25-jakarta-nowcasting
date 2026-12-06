# Simulasi Konduksi Panas 1D pada Jaringan Kulit Dua Lapis (Persamaan Pennes Bioheat / FDM)

Proyek ini membangun simulasi numerik perpindahan panas satu dimensi (1D) pada jaringan kulit dua lapis (Epidermis dan Dermis) menggunakan metode beda hingga eksplisit (*Finite Difference Method*, skema FTCS) untuk memodelkan dinamika pendinginan jaringan selama terapi kompres dingin ($t = 300\text{ s}$) serta memvalidasi solusi keadaan tunak ($t = 2000\text{ s}$) terhadap solusi analitik eksak.

## Latar Belakang & Tujuan

Pemodelan perpindahan panas pada jaringan biologis memerlukan perhitungan konduksi antar-lapisan jaringan serta efek termoregulasi dari perfusi aliran darah dan panas metabolik. Proyek ini bertujuan untuk:

1. Mengimplementasikan *solver* beda hingga eksplisit (*Forward-Time Central-Space*, FTCS) tervektorisasi untuk menyelesaikan Persamaan Pennes Bioheat 1D pada domain heterogen dua lapis (Epidermis avaskular dan Dermis tervaskularisasi).
2. Memverifikasi kestabilan numerik skema eksplisit terhadap batas langkah waktu kritis ($\Delta t < \Delta t_{\max}$) yang dipengaruhi oleh difusi termal dan laju perfusi darah.
3. Memvalidasi akurasi skema numerik pada keadaan tunak ($t = 2000\text{ s}$) terhadap solusi analitik eksak serta mengukur laju konvergensi spasial ($L_2$-norm) pada variasi resolusi grid.
4. Menganalisis sensitivitas profil suhu jaringan terhadap variasi kondisi fisiologis laju perfusi darah (vasokonstriksi, kondisi normal, dan vasodilatasi).

## Metodologi

### 1. Domain Spasial & Parameter Fisis Jaringan

Simulasi dilakukan pada ketebalan jaringan kulit total $L = 0{,}01\text{ m}$ ($10\text{ mm}$) yang terbagi menjadi dua lapisan dengan batas antarmuka di $x_{\text{epi}} = 0{,}001\text{ m}$ ($1\text{ mm}$):

$$
\rho c \frac{\partial T}{\partial t} = \frac{\partial}{\partial x}\left(k \frac{\partial T}{\partial x}\right) - \omega_b \rho_b c_b (T - T_a) + q_m
$$

* **Lapisan 1 — Epidermis ($0 \le x < 1\text{ mm}$, Avaskular)**:
  * Konduktivitas termal ($k_1$): $0{,}24\text{ W/(m}\cdot\text{K)}$
  * Densitas ($\rho_1$) & kalor jenis ($c_1$): $1200\text{ kg/m}^3$ dan $3590\text{ J/(kg}\cdot\text{K)}$
  * Laju perfusi darah ($\omega_{b1}$) & panas metabolik ($q_{m1}$): $0\text{ s}^{-1}$ dan $0\text{ W/m}^3$

* **Lapisan 2 — Dermis ($1\text{ mm} \le x \le 10\text{ mm}$, Tervaskularisasi)**:
  * Konduktivitas termal ($k_2$): $0{,}45\text{ W/(m}\cdot\text{K)}$
  * Densitas ($\rho_2$) & kalor jenis ($c_2$): $1200\text{ kg/m}^3$ dan $3300\text{ J/(kg}\cdot\text{K)}$
  * Laju perfusi darah normal ($\omega_{b2}$) & panas metabolik ($q_{m2}$): $0{,}00125\text{ s}^{-1}$ dan $368{,}0\text{ W/m}^3$

* **Parameter Darah Arteri & Kondisi Batas**:
  * Densitas ($\rho_b$), kalor jenis ($c_b$), dan suhu arteri ($T_a$): $1060\text{ kg/m}^3$, $3770\text{ J/(kg}\cdot\text{K)}$, dan $37{,}0\text{ }^\circ\text{C}$
  * Kondisi Awal ($t = 0$): Suhu fisiologis seragam $T(x, 0) = 37{,}0\text{ }^\circ\text{C}$
  * Kondisi Batas Dirichlet ($t > 0$): Suhu permukaan dingin $T(0, t) = 5{,}0\text{ }^\circ\text{C}$ dan suhu inti tubuh $T(L, t) = 37{,}0\text{ }^\circ\text{C}$

### 2. Diskretisasi Numerik & Syarat Kestabilan

* **Perlakuan Antarmuka (*Interface*)**: Konduktivitas termal dievaluasi pada titik tengah antar-grid (`k_face`), sedangkan sifat volumetrik ($\rho c$, $\omega_b$, $q_m$) dirata-ratakan apabila titik grid berimpit tepat pada batas $x = 1\text{ mm}$.
* **Kestabilan Eksplisit FTCS**: Langkah waktu $\Delta t$ ditentukan menggunakan faktor keamanan `0.8` dari batas stabilitas maksimum ($\Delta t_{\max}$) yang memperhitungkan suku difusi dan perfusi darah:
  * Untuk simulasi utama ($N = 101$, $\Delta x = 0{,}1\text{ mm}$, $t_{\text{akhir}} = 300\text{ s}$): diperoleh $\Delta t_{\max} = 0{,}043998\text{ s}$ dan digunakan $\Delta t = 0{,}035195\text{ s}$ sebanyak $8524$ iterasi waktu.

### 3. Validasi Analitik & Uji Konvergensi Grid

* **Solusi Analitik Eksak**: Pada keadaan tunak ($\partial T / \partial t = 0$), profil suhu membentuk distribusi linier pada epidermis dan kombinasi fungsi hiperbolik ($\sinh$) pada dermis dengan kontinuitas suhu serta fluks panas di $x = 1\text{ mm}$.
* **Skenario Pengujian**: Simulasi dijalankan hingga $t = 2000\text{ s}$ pada tiga resolusi grid ($N = 51, 101, 201$) untuk menghitung galat relatif $L_2$-norm dan orde konvergensi empiris.

## Hasil Evaluasi & Verifikasi

### 1. Tabel Uji Konvergensi Grid (Keadaan Tunak, $t = 2000\text{ s}$)

| Resolusi Grid ($N$) | Langkah Ruang $\Delta x$ ($\text{mm}$) | Galat Relatif $L_2$-Norm | Orde Konvergensi Teramati | Status Kestabilan |
| :--- | :---: | :---: | :---: | :---: |
| $51$ | $0{,}2000$ | $6{,}759311 \times 10^{-6}$ | — | Stabil ($\Delta t < \Delta t_{\max}$) |
| $101$ | $0{,}1000$ | $1{,}697087 \times 10^{-6}$ | $1{,}9938$ | Stabil ($\Delta t < \Delta t_{\max}$) |
| $201$ | $0{,}0500$ | $4{,}254275 \times 10^{-7}$ | $1{,}9961$ | Stabil ($\Delta t < \Delta t_{\max}$) |

### 2. Visualisasi Hasil Simulasi

#### A. Evolusi Distribusi Suhu Jaringan ($t = 0\text{ s}$ hingga $300\text{ s}$)
![Evolusi Distribusi Suhu](outputs/gambar1_evolusi_suhu.png)

#### B. Validasi Keadaan Tunak vs Solusi Analitik & Kurva Konvergensi Grid ($L_2$)
![Validasi Analitik dan Konvergensi Grid](outputs/gambar2_validasi_konvergensi.png)

#### C. Analisis Sensitivitas Laju Perfusi Darah ($t = 300\text{ s}$)
![Analisis Sensitivitas Laju Perfusi Darah](outputs/gambar3_sensitivitas_perfusi.png)

#### D. Animasi Dinamika Pendinginan Jaringan Kulit
![Animasi Pendinginan Jaringan Kulit](outputs/animasi_bioheat_kulit.gif)

## Temuan Utama

* **Akurasi tinggi dan konvergensi orde ke-2**: Skema FTCS menghasilkan kesesuaian yang sangat rapat dengan solusi analitik eksak dengan galat relatif $L_2$ mencapai $1{,}70 \times 10^{-6}$ pada $N = 101$ dan menurun menjadi $4{,}25 \times 10^{-7}$ pada $N = 201$, dengan orde konvergensi empiris $\approx 2{,}0$ sesuai teori $O(\Delta x^2)$.
* **Perbedaan gradien termal antar-lapisan jaringan**: Karena lapisan epidermis bersifat avaskular dan memiliki konduktivitas lebih rendah ($k_1 = 0{,}24\text{ W/(m}\cdot\text{K)}$), penurunan suhu berlangsung lebih curam di zona $0\text{–}1\text{ mm}$ sebelum melandai secara eksponensial/hiperbolik di lapisan dermis akibat suplai panas perfusi darah arteri ($37\text{ }^\circ\text{C}$).
* **Peran regulasi perfusi darah terhadap penetrasi dingin**: Peningkatan laju perfusi darah pada kondisi vasodilatasi ($\omega_{b2} = 0{,}00500\text{ s}^{-1}$) menahan penetrasi pendinginan lebih dalam ke jaringan dermis dibandingkan kondisi vasokonstriksi ($\omega_{b2} = 0{,}00025\text{ s}^{-1}$).

## Struktur Direktori

```text
simulasi-konduksi-panas-1d-fdm/
├── outputs/
│   ├── gambar1_evolusi_suhu.png
│   ├── gambar2_validasi_konvergensi.png
│   ├── gambar3_sensitivitas_perfusi.png
│   └── animasi_bioheat_kulit.gif
├── simulasi_konduksi_1d.ipynb
├── .gitignore
├── requirements.txt
└── README.md
```

## Cara Menjalankan Proyek

1. Kloning repositori ini:
   ```bash
   git clone https://github.com/raflirinaldi/simulasi-konduksi-panas-1d-fdm.git
   cd simulasi-konduksi-panas-1d-fdm
   ```

2. Pasang seluruh dependensi:
   ```bash
   pip install -r requirements.txt
   ```

3. Buka dan jalankan seluruh sel pada notebook `simulasi_konduksi_1d.ipynb` untuk melakukan perhitungan numerik, verifikasi galat $L_2$, serta menghasilkan seluruh grafik `.png` dan animasi `.gif` di folder `outputs/`:
   ```bash
   jupyter notebook simulasi_konduksi_1d.ipynb
   ```

## Teknologi yang Digunakan

* **Bahasa & Komputasi Numerik**: Python, NumPy (vektorisasi *time-stepping* FTCS dan perhitungan galat $L_2$-norm)
* **Visualisasi & Animasi**: Matplotlib (`FuncAnimation`, resolusi publikasi 300 DPI) dan Pillow (`PillowWriter` untuk ekspor `.gif`)