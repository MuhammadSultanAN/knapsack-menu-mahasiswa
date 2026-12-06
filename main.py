import os
import sys

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
SRC_DIR = os.path.join(ROOT_DIR, "src")
sys.path.insert(0, SRC_DIR)

from knapsack import greedy_density, dp_knapsack
from data_loader import load_items
from coba import cetak
import benchmark

DATA_PATH = os.path.join(ROOT_DIR, "data", "menu_dataset.csv")
SKALA = 500


def jalankan_simulasi(items):
    try:
        anggaran_rp = int(input("\nMasukkan anggaran makan (dalam Rupiah, misal 15000): ").strip())
        if anggaran_rp < 1000:
            print("Anggaran terlalu kecil (minimal Rp1.000).")
            return
    except ValueError:
        print("Input tidak valid. Masukkan angka saja tanpa titik/huruf.")
        return

    W_unit = anggaran_rp // SKALA
    kal_dp, menu_dp = dp_knapsack(items, W_unit)
    kal_gr, menu_gr = greedy_density(items, W_unit)

    print("\n" + "=" * 48)
    print(f"ANGGARAN: Rp{anggaran_rp:,}".replace(",", ".") + f"  |  jumlah menu tersedia: {len(items)}")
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


def jalankan_benchmark(items):
    print("\nMenjalankan benchmark optimalitas, waktu, dan skala...")
    benchmark.simpan(
        "optimalitas.csv",
        ["W_Rp", "DP_kkal", "Greedy_kkal", "selisih", "optimalitas_%"],
        benchmark.uji_optimalitas(items),
    )
    benchmark.simpan(
        "waktu.csv",
        ["n", "W_Rp", "greedy_ms", "dp_ms", "speedup_x"],
        benchmark.uji_waktu(items),
    )
    benchmark.simpan(
        "skala_W.csv",
        ["n", "W_ribu", "greedy_ms", "dp_ms"],
        benchmark.uji_skala(items),
    )
    print("\nSelesai! Semua hasil tersimpan di folder results/.")


def main():
    items = load_items(DATA_PATH, skala=SKALA)

    while True:
        print("\n" + "=" * 48)
        print("  OPTIMASI MENU MAKAN MAHASISWA (0/1 KNAPSACK)  ")
        print("=" * 48)
        print("1. Simulasi Pemilihan Menu (DP vs Greedy)")
        print("2. Jalankan Benchmark & Simpan ke CSV")
        print("3. Lihat Daftar Menu & Rasio Kalori/Harga")
        print("0. Keluar")
        pilihan = input("Pilih menu [0-3]: ").strip()

        if pilihan == "1":
            jalankan_simulasi(items)
        elif pilihan == "2":
            jalankan_benchmark(items)
        elif pilihan == "3":
            print(f"\n{'No':<3} {'Menu':<22} {'Harga':>9} {'Kalori':>8} {'Rasio':>9}")
            print("-" * 55)
            urut = sorted(items, key=lambda x: x.nilai / (x.bobot * SKALA), reverse=True)
            for i, m in enumerate(urut, 1):
                harga_rp = m.bobot * SKALA
                rasio = m.nilai / (harga_rp / 1000)
                print(f"{i:<3} {m.nama:<22} Rp{harga_rp:>7,} {m.nilai:>5} kkal {rasio:>6.1f}/rb".replace(",", "."))
        elif pilihan == "0":
            print("Keluar dari program.")
            break
        else:
            print("Pilihan tidak tersedia.")


if __name__ == "__main__":
    main()