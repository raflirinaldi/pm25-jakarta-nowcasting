from pathlib import Path
import pandas as pd

LAT_MIN, LAT_MAX = -6.5, -5.0
LON_MIN, LON_MAX = 106.5, 107.0

# Lokasi folder tempat 'DKI Jakarta.py' berada
BASE_DIR = Path(__file__).resolve().parent

# Cari di folder script maupun subfolder di dalamnya
files = sorted(BASE_DIR.rglob("merged_2014_*.txt"))
print("Folder script:", BASE_DIR)
print("Jumlah file ditemukan:", len(files))

if not files:
    # Bantu cek file .txt apa saja yang sebenarnya ada di folder tersebut
    semua_txt = [p.name for p in BASE_DIR.rglob("*.txt")]
    raise FileNotFoundError(
        f"File 'merged_2014_*.txt' tidak ditemukan di {BASE_DIR}.\n"
        f"Daftar file .txt yang ada: {semua_txt[:10]}"
    )

data = pd.concat([pd.read_csv(f, sep=r'\s+') for f in files], ignore_index=True)

jakarta = data[
    (data['latitude'] >= LAT_MIN) &
    (data['latitude'] <= LAT_MAX) &
    (data['longitude'] >= LON_MIN) &
    (data['longitude'] <= LON_MAX)
]

output_dir = BASE_DIR / "jakarta"
output_dir.mkdir(exist_ok=True)

output_path = output_dir / "jakarta_2014_filtered.csv"
jakarta.to_csv(output_path, index=False)
print("Jumlah baris hasil filter:", len(jakarta))
print("Output:", output_path)