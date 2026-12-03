"""Algoritma 0/1 Knapsack: Greedy by density dan Dynamic Programming (bottom-up)."""
from dataclasses import dataclass
from typing import List, Tuple


@dataclass(frozen=True)
class Item:
    nama: str
    bobot: int   # harga (satuan ribu rupiah, bilangan bulat)
    nilai: int   # kalori (kkal)


def greedy_density(items: List[Item], W: int) -> Tuple[int, List[Item]]:
    """Greedy berdasarkan rasio nilai/bobot (kalori per ribu rupiah).
    Waktu O(n log n) (pengurutan) + O(n) seleksi. Memori tambahan O(n) untuk salinan terurut."""
    urut = sorted(items, key=lambda it: it.nilai / it.bobot, reverse=True)
    sisa, total, dipilih = W, 0, []
    for it in urut:
        if it.bobot <= sisa:
            dipilih.append(it)
            sisa -= it.bobot
            total += it.nilai
    return total, dipilih


def dp_knapsack(items: List[Item], W: int) -> Tuple[int, List[Item]]:
    """Dynamic Programming bottom-up dengan tabel 2D + backtracking.
    Waktu O(n*W), memori O(n*W)."""
    n = len(items)
    dp = [[0] * (W + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        wi, vi = items[i - 1].bobot, items[i - 1].nilai
        for w in range(W + 1):
            dp[i][w] = dp[i - 1][w]
            if wi <= w and dp[i - 1][w - wi] + vi > dp[i][w]:
                dp[i][w] = dp[i - 1][w - wi] + vi
    dipilih, w = [], W
    for i in range(n, 0, -1):
        if dp[i][w] != dp[i - 1][w]:
            dipilih.append(items[i - 1])
            w -= items[i - 1].bobot
    dipilih.reverse()
    return dp[n][W], dipilih


def brute_force(items: List[Item], W: int) -> int:
    """Pembanding validasi (hanya untuk n kecil, O(2^n))."""
    best = 0
    n = len(items)
    for mask in range(1 << n):
        b = v = 0
        for i in range(n):
            if mask >> i & 1:
                b += items[i].bobot
                v += items[i].nilai
        if b <= W and v > best:
            best = v
    return best
