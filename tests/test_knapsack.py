import os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from knapsack import Item, greedy_density, dp_knapsack, brute_force


def test_dp_sama_dengan_brute_force():
    random.seed(1)
    for _ in range(200):
        items = [Item(str(i), random.randint(1, 12), random.randint(10, 300)) for i in range(random.randint(1, 12))]
        W = random.randint(1, 40)
        nilai, pilih = dp_knapsack(items, W)
        assert nilai == brute_force(items, W)
        assert sum(i.bobot for i in pilih) <= W
        assert sum(i.nilai for i in pilih) == nilai


def test_greedy_feasible_dan_tidak_melebihi_dp():
    random.seed(2)
    for _ in range(200):
        items = [Item(str(i), random.randint(1, 12), random.randint(10, 300)) for i in range(15)]
        W = random.randint(5, 50)
        g, pilih = greedy_density(items, W)
        assert sum(i.bobot for i in pilih) <= W
        assert g <= dp_knapsack(items, W)[0]


def test_kasus_greedy_gagal():
    items = [Item("A", 6, 66), Item("B", 5, 50), Item("C", 5, 50)]
    assert greedy_density(items, 10)[0] == 66
    assert dp_knapsack(items, 10)[0] == 100
