## 2.3 Perancangan Algoritma Greedy by Density

Algoritma Greedy membangun solusi secara bertahap dengan memilih menu yang tampak terbaik secara lokal pada setiap langkah (*greedy choice property*). Kriteria "terbaik" didefinisikan melalui rasio kerapatan gizi per rupiah:

$$r_i = \frac{v_i}{w_i}$$

dengan $v_i$ kalori (kkal) dan $w_i$ harga menu ke-$i$ (ribu rupiah). Menu dengan $r_i$ lebih tinggi memberi kalori lebih banyak per rupiah, sehingga diprioritaskan. Menu diurutkan menurun berdasarkan $r_i$, lalu ditelusuri satu per satu; menu dibeli jika harganya masih muat pada sisa anggaran, dan dilewati jika tidak.

**Pseudocode**
```
function GREEDY_KNAPSACK(items[1..n], W)
    for i <- 1 to n do
        r[i] <- v[i] / w[i]
    urutkan items menurun berdasarkan r            // O(n log n)
    sisa <- W ; total <- 0 ; S <- {}
    for each item i pada urutan do                 // O(n)
        if w[i] <= sisa then
            S <- S ∪ {i}
            sisa <- sisa - w[i]
            total <- total + v[i]
    return total, S
```

**Analisis kompleksitas.** Pengurutan membutuhkan $O(n \log n)$ dan seleksi linier $O(n)$, sehingga kompleksitas waktu total $O(n \log n)$ dan tidak bergantung pada $W$. Kompleksitas memori $O(1)$ di luar penampung data (pada implementasi Python yang mengurutkan salinan, $O(n)$).

**Keterbatasan.** Pada 0/1 Knapsack item tidak dapat dipecah, sehingga pilihan lokal tidak menjamin optimum global: sisa anggaran dapat tidak cukup untuk menu berikutnya (*capacity fragmentation*).

## 2.4 Perancangan Algoritma Dynamic Programming

DP bertumpu pada **prinsip optimalitas Bellman**: solusi optimal untuk $i$ menu pertama dengan anggaran $w$ tersusun dari solusi optimal sub-masalah yang lebih kecil. Sub-masalah yang sama dipanggil berulang (*overlapping subproblems*), sehingga hasilnya disimpan dalam tabel $dp[i][w]$, yaitu nilai gizi maksimum dari $i$ menu pertama dengan anggaran $w$.

**Relasi rekurensi**

$$dp[i][w] = \begin{cases} 0, & i = 0 \text{ atau } w = 0 \\ dp[i-1][w], & w_i > w \\ \max\big(dp[i-1][w],\; dp[i-1][w-w_i] + v_i\big), & w_i \le w \end{cases}$$

**Pseudocode (bottom-up + backtracking)**
```
function DP_KNAPSACK(items[1..n], W)
    dp[0..n][0..W] <- 0
    for i <- 1 to n do
        for w <- 0 to W do
            dp[i][w] <- dp[i-1][w]
            if w[i] <= w and dp[i-1][w - w[i]] + v[i] > dp[i][w] then
                dp[i][w] <- dp[i-1][w - w[i]] + v[i]
    // backtracking
    w <- W ; S <- {}
    for i <- n downto 1 do
        if dp[i][w] != dp[i-1][w] then       // menu i dipilih
            S <- S ∪ {i} ; w <- w - w[i]
    return dp[n][W], S
```

**Analisis kompleksitas.** Tabel berukuran $(n+1)\times(W+1)$ dengan setiap sel dihitung $O(1)$, sehingga waktu $O(n\cdot W)$ dan memori $O(n\cdot W)$. Ini *pseudo-polynomial*: polinomial terhadap nilai $W$, tetapi eksponensial terhadap panjang bit $W$. Normalisasi harga ke ribuan rupiah mengecilkan $W$ (Rp50.000 menjadi 50, bukan 50.000) sehingga tabel tetap kecil. Tanpa backtracking, memori dapat ditekan menjadi $O(W)$.
