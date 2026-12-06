import os
import sys
import tkinter as tk
from tkinter import ttk, messagebox

# Hubungkan ke folder src/
ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
SRC_DIR = os.path.join(ROOT_DIR, "src")
sys.path.insert(0, SRC_DIR)

from knapsack import greedy_density, dp_knapsack
from data_loader import load_items

DATA_PATH = os.path.join(ROOT_DIR, "data", "menu_dataset.csv")
SKALA = 500


class KnapsackApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Optimasi Menu Mahasiswa — DP vs Greedy (0/1 Knapsack)")
        self.root.geometry("950x620")
        self.root.configure(bg="#f4f6f9")

        try:
            self.items = load_items(DATA_PATH, skala=SKALA)
        except Exception as e:
            messagebox.showerror("Error Dataset", f"Gagal memuat CSV:\n{e}")
            self.items = []

        self._build_ui()
        self.hitung()  # Jalankan otomatis dengan anggaran default 15.000

    def _build_ui(self):
        # Header & Input Anggaran
        top_frame = tk.Frame(self.root, bg="#1e293b", padx=20, pady=15)
        top_frame.pack(fill="x")

        tk.Label(
            top_frame,
            text="Optimasi Pemilihan Menu Bergizi (0/1 Knapsack)",
            font=("Segoe UI", 14, "bold"),
            fg="white",
            bg="#1e293b",
        ).pack(anchor="w")

        ctrl_frame = tk.Frame(top_frame, bg="#1e293b", pady=8)
        ctrl_frame.pack(fill="x")

        tk.Label(
            ctrl_frame,
            text="Anggaran Makan (Rp):",
            font=("Segoe UI", 10),
            fg="#cbd5e1",
            bg="#1e293b",
        ).pack(side="left")

        self.entry_anggaran = tk.Entry(ctrl_frame, font=("Segoe UI", 11), width=15)
        self.entry_anggaran.insert(0, "15000")
        self.entry_anggaran.pack(side="left", padx=10)
        self.entry_anggaran.bind("<Return>", lambda event: self.hitung())

        btn_hitung = tk.Button(
            ctrl_frame,
            text="Hitung & Bandingkan",
            font=("Segoe UI", 10, "bold"),
            bg="#2563eb",
            fg="white",
            activebackground="#1d4ed8",
            activeforeground="white",
            relief="flat",
            padx=14,
            pady=4,
            cursor="hand2",
            command=self.hitung,
        )
        btn_hitung.pack(side="left")

        # Preset cepat anggaran
        for nom in (11000, 15000, 18000, 25000, 35000):
            tk.Button(
                ctrl_frame,
                text=f"Rp{nom // 1000}rb",
                font=("Segoe UI", 9),
                bg="#334155",
                fg="white",
                relief="flat",
                padx=8,
                pady=4,
                cursor="hand2",
                command=lambda n=nom: self._set_preset(n),
            ).pack(side="left", padx=(6, 0))

        # Ringkasan Perbandingan
        self.summary_var = tk.StringVar()
        summary_label = tk.Label(
            self.root,
            textvariable=self.summary_var,
            font=("Segoe UI", 10, "bold"),
            bg="#e2e8f0",
            fg="#0f172a",
            pady=10,
            padx=20,
            anchor="w",
        )
        summary_label.pack(fill="x")

        # Area Dua Tabel (Kiri: DP, Kanan: Greedy)
        main_frame = tk.Frame(self.root, bg="#f4f6f9", padx=15, pady=15)
        main_frame.pack(fill="both", expand=True)
        main_frame.columnconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(0, weight=1)

        self.tree_dp, self.lbl_dp = self._buat_panel_tabel(
            main_frame, 0, "Dynamic Programming (Optimal)", "#16a34a"
        )
        self.tree_gr, self.lbl_gr = self._buat_panel_tabel(
            main_frame, 1, "Greedy (Rasio Kalori / Harga)", "#d97706"
        )

    def _buat_panel_tabel(self, parent, col, judul, warna_aksen):
        card = tk.Frame(parent, bg="white", bd=1, relief="solid")
        card.grid(row=0, column=col, sticky="nsew", padx=8)

        tk.Label(
            card,
            text=judul,
            font=("Segoe UI", 11, "bold"),
            bg=warna_aksen,
            fg="white",
            pady=8,
        ).pack(fill="x")

        cols = ("no", "menu", "harga", "kalori")
        tree = ttk.Treeview(card, columns=cols, show="headings", height=14)
        tree.heading("no", text="No")
        tree.heading("menu", text="Nama Menu")
        tree.heading("harga", text="Harga")
        tree.heading("kalori", text="Kalori")

        tree.column("no", width=40, anchor="center")
        tree.column("menu", width=210, anchor="w")
        tree.column("harga", width=95, anchor="e")
        tree.column("kalori", width=85, anchor="e")
        tree.pack(fill="both", expand=True, padx=8, pady=8)

        footer = tk.Label(
            card,
            text="Total: Rp0 | 0 kkal",
            font=("Segoe UI", 10, "bold"),
            bg="#f8fafc",
            fg="#1e293b",
            pady=8,
            padx=10,
            anchor="e",
        )
        footer.pack(fill="x")
        return tree, footer

    def _set_preset(self, nominal):
        self.entry_anggaran.delete(0, tk.END)
        self.entry_anggaran.insert(0, str(nominal))
        self.hitung()

    def _isi_tabel(self, tree, footer_lbl, menu_list, total_kal, W_unit):
        for row in tree.get_children():
            tree.delete(row)

        biaya_unit = sum(m.bobot for m in menu_list)
        urut = sorted(menu_list, key=lambda m: -m.nilai)
        for i, m in enumerate(urut, 1):
            harga_fmt = f"Rp{m.bobot * SKALA:,}".replace(",", ".")
            tree.insert("", "end", values=(i, m.nama, harga_fmt, f"{m.nilai} kkal"))

        total_rp = f"Rp{biaya_unit * SKALA:,}".replace(",", ".")
        sisa_rp = f"Rp{(W_unit - biaya_unit) * SKALA:,}".replace(",", ".")
        footer_lbl.config(text=f"Total: {total_rp} (Sisa {sisa_rp})  |  {total_kal} kkal")

    def hitung(self):
        raw = self.entry_anggaran.get().replace(".", "").replace(",", "").strip()
        if not raw.isdigit() or int(raw) < 1000:
            messagebox.showwarning("Input Tidak Valid", "Masukkan nominal anggaran minimal Rp1.000.")
            return

        anggaran_rp = int(raw)
        W_unit = anggaran_rp // SKALA

        kal_dp, menu_dp = dp_knapsack(self.items, W_unit)
        kal_gr, menu_gr = greedy_density(self.items, W_unit)

        self._isi_tabel(self.tree_dp, self.lbl_dp, menu_dp, kal_dp, W_unit)
        self._isi_tabel(self.tree_gr, self.lbl_gr, menu_gr, kal_gr, W_unit)

        opt = (kal_gr / kal_dp * 100) if kal_dp > 0 else 0.0
        selisih = kal_dp - kal_gr
        anggaran_fmt = f"Rp{anggaran_rp:,}".replace(",", ".")
        self.summary_var.set(
            f"Anggaran: {anggaran_fmt}   |   Selisih Kalori: {selisih} kkal   |   Optimalitas Greedy: {opt:.2f}%"
        )


if __name__ == "__main__":
    root = tk.Tk()
    app = KnapsackApp(root)
    root.mainloop()