# Knapsack Menu Mahasiswa: Greedy vs Dynamic Programming

Perbandingan algoritma Greedy (by density) dan Dynamic Programming (bottom-up) pada 0/1 Knapsack
untuk memilih menu bergizi dengan anggaran harian terbatas. Mata kuliah Desain & Analisis Algoritma, UNS 2026.

## Struktur
- `src/knapsack.py`   : Greedy, DP + backtracking, brute force (validasi)
- `src/data_loader.py`: baca CSV + normalisasi harga ke ribuan rupiah
- `src/benchmark.py`  : uji optimalitas, waktu eksekusi, skala W
- `data/menu_dataset.csv`: dataset menu (**GANTI dengan data riil kampus + kalori TKPI**)
- `tests/`            : pytest (DP == brute force, kelayakan solusi, kasus Greedy gagal)
- `results/`          : keluaran CSV benchmark

## Menjalankan
```bash
pip install -r requirements.txt
pytest -q
cd src && python benchmark.py
```
