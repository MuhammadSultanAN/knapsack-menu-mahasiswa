"""Tampilkan menu terpilih Greedy vs DP untuk satu anggaran.
Pakai:  python coba.py          (anggaran default 35 ribu)
        python coba.py 25       (anggaran 25 ribu)
"""
import os
import sys
from knapsack import greedy_density, dp_knapsack
from data_loader import load_items

DATA = os.path.join(os.path.dirname(__file__), "..", "data", "menu_dataset.csv")
SKALA = 500


def cetak(judul, total, menu, W_unit):
    biaya_unit = sum(m.bobot for m in menu)
    print(f"\n{judul}")
    print("-" * 48)
    print(f"{'No':<3} {'Menu':<22} {'Harga':>8} {'Kalori':>10}")
    print("-" * 48)
    for i, m in enumerate(sorted(menu, key=lambda m: -m.nilai), 1):
        harga = "Rp" + format(m.bobot * SKALA, ",").replace(",", ".")
        print(f"{i:<3} {m.nama:<22} {harga:>8} {m.nilai:>5} kkal")
    print("-" * 48)
    print(f"{'Total':<26} Rp{biaya_unit * SKALA:>6,}".replace(",", ".") + f" {total:>5} kkal")
    print(f"Sisa uang: Rp{(W_unit - biaya_unit) * SKALA:,}".replace(",", "."))


if __name__ == "__main__":
    W_ribu = int(sys.argv[1]) if len(sys.argv) > 1 else 35
    W_unit = (W_ribu * 1000) // SKALA
    items = load_items(DATA, skala=SKALA)
    kal_dp, menu_dp = dp_knapsack(items, W_unit)
    kal_gr, menu_gr = greedy_density(items, W_unit)

    print("=" * 48)
    print(f"ANGGARAN: Rp{W_ribu * 1000:,}".replace(",", ".") + f"  |  jumlah menu tersedia: {len(items)}")
    print("=" * 48)
    cetak("DYNAMIC PROGRAMMING (optimal)", kal_dp, menu_dp, W_unit)
    cetak("GREEDY (rasio kalori/harga)", kal_gr, menu_gr, W_unit)

    opt = (kal_gr / kal_dp * 100) if kal_dp > 0 else 0.0
    print("\nPERBANDINGAN")
    print("-" * 48)
    print(f"Selisih kalori : {kal_dp - kal_gr} kkal")
    print(f"Optimalitas    : {opt:.2f}%")
    hanya_dp = sorted({m.nama for m in menu_dp} - {m.nama for m in menu_gr})
    hanya_gr = sorted({m.nama for m in menu_gr} - {m.nama for m in menu_dp})
    print(f"Hanya di DP    : {', '.join(hanya_dp) or '-'}")
    print(f"Hanya di Greedy: {', '.join(hanya_gr) or '-'}")