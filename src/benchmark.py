"""Benchmark optimalitas dan waktu eksekusi. Jalankan dari folder src/: python benchmark.py"""
import csv, os, statistics, time
from knapsack import greedy_density, dp_knapsack
from data_loader import load_items

DATA = os.path.join(os.path.dirname(__file__), "..", "data", "menu_dataset.csv")
OUT = os.path.join(os.path.dirname(__file__), "..", "results")


def waktu_ms(fn, *args, ulang=200):
    hasil = []
    for _ in range(ulang):
        t = time.perf_counter()
        fn(*args)
        hasil.append((time.perf_counter() - t) * 1000)
    return statistics.median(hasil)


def uji_optimalitas(items):
    baris = []
    for W in (15, 25, 35, 50):
        dp, _ = dp_knapsack(items, W)
        gr, _ = greedy_density(items, W)
        baris.append([W * 1000, dp, gr, dp - gr, round(gr / dp * 100, 2)])
    return baris


def uji_waktu(items):
    baris = []
    for n, W in ((10, 25), (20, 25), (30, 35), (40, 50)):
        sub = items[:n]
        g = waktu_ms(greedy_density, sub, W)
        d = waktu_ms(dp_knapsack, sub, W, ulang=50)
        baris.append([n, W * 1000, round(g, 4), round(d, 4), round(d / g, 1)])
    return baris


def uji_skala(items):
    """Pseudo-polynomial: n tetap, W membesar."""
    baris = []
    for W in (25, 50, 100, 200, 400, 800):
        g = waktu_ms(greedy_density, items, W, ulang=100)
        d = waktu_ms(dp_knapsack, items, W, ulang=10)
        baris.append([len(items), W, round(g, 4), round(d, 4)])
    return baris


def simpan(nama, header, baris):
    with open(os.path.join(OUT, nama), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(header); w.writerows(baris)
    print(f"\n== {nama} ==")
    print(header)
    for b in baris: print(b)


if __name__ == "__main__":
    items = load_items(DATA)
    simpan("optimalitas.csv", ["W_Rp", "DP_kkal", "Greedy_kkal", "selisih", "optimalitas_%"], uji_optimalitas(items))
    simpan("waktu.csv", ["n", "W_Rp", "greedy_ms", "dp_ms", "speedup_x"], uji_waktu(items))
    simpan("skala_W.csv", ["n", "W_ribu", "greedy_ms", "dp_ms"], uji_skala(items))
