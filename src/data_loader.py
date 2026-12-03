import csv
from typing import List
from knapsack import Item


def load_items(path: str, skala: int = 1000) -> List[Item]:
    """Baca CSV dan normalisasi harga: Rp -> satuan ribu rupiah (dibulatkan ke atas
    agar anggaran tidak pernah terlampaui; Rp1.500 menjadi 2)."""
    items = []
    with open(path, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            harga = -(-int(r["harga_rp"]) // skala)  # ceil
            items.append(Item(r["nama"], harga, int(r["kalori_kkal"])))
    return items
