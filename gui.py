import os
import sys
import time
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

# Palet Warna Modern Slate & Emerald
COLORS = {
    "bg_main": "#F8FAFC",
    "bg_header": "#0F172A",
    "bg_card": "#FFFFFF",
    "border": "#E2E8F0",
    "text_primary": "#0F172A",
    "text_secondary": "#475569",
    "text_muted": "#94A3B8",
    "accent_blue": "#2563EB",
    "accent_blue_hover": "#1D4ED8",
    "dp_primary": "#059669",
    "dp_soft": "#ECFDF5",
    "gr_primary": "#D97706",
    "gr_soft": "#FFFBEB",
    "zebra": "#F8FAFC",
}


class KnapsackDashboard:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Knapsack Menu Optimizer — Analisis DP vs Greedy")
        self.root.geometry("1120x720")
        self.root.minsize(960, 620)
        self.root.configure(bg=COLORS["bg_main"])

        try:
            self.items = load_items(DATA_PATH, skala=SKALA)
        except Exception as e:
            messagebox.showerror("Error Dataset", f"Gagal memuat dataset CSV:\n{e}")
            self.items = []

        self._setup_styles()
        self._build_header()
        self._build_notebook()
        self._populate_dataset_table()
        self.hitung()

    def _setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "TNotebook",
            background=COLORS["bg_main"],
            borderwidth=0,
            tabmargins=[16, 8, 16, 0],
        )
        style.configure(
            "TNotebook.Tab",
            font=("Segoe UI", 10, "bold"),
            padding=[16, 8],
            background="#E2E8F0",
            foreground=COLORS["text_secondary"],
            borderwidth=0,
        )
        style.map(
            "TNotebook.Tab",
            background=[("selected", COLORS["bg_card"])],
            foreground=[("selected", COLORS["accent_blue"])],
        )

        style.configure(
            "Custom.Treeview",
            background=COLORS["bg_card"],
            foreground=COLORS["text_primary"],
            rowheight=28,
            fieldbackground=COLORS["bg_card"],
            borderwidth=0,
            font=("Segoe UI", 9),
        )
        style.configure(
            "Custom.Treeview.Heading",
            background="#F1F5F9",
            foreground=COLORS["text_secondary"],
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            padding=[6, 6],
        )
        style.map(
            "Custom.Treeview",
            background=[("selected", "#DBEAFE")],
            foreground=[("selected", COLORS["text_primary"])],
        )

    def _build_header(self):
        header = tk.Frame(self.root, bg=COLORS["bg_header"], padx=24, pady=16)
        header.pack(fill="x")

        title_row = tk.Frame(header, bg=COLORS["bg_header"])
        title_row.pack(fill="x")

        tk.Label(
            title_row,
            text="0/1 KNAPSACK MENU OPTIMIZER",
            font=("Segoe UI", 14, "bold"),
            fg="#FFFFFF",
            bg=COLORS["bg_header"],
        ).pack(side="left")

        tk.Label(
            title_row,
            text=f"Dataset: {len(self.items)} Menu  •  Skala Presisi: Rp{SKALA}",
            font=("Segoe UI", 9),
            fg=COLORS["text_muted"],
            bg=COLORS["bg_header"],
        ).pack(side="right", pady=4)

        tk.Label(
            header,
            text="Perbandingan Solusi Optimal (Dynamic Programming) vs Heuristik (Greedy by Density)",
            font=("Segoe UI", 9),
            fg="#CBD5E1",
            bg=COLORS["bg_header"],
        ).pack(anchor="w", pady=(2, 12))

        # Control Bar
        ctrl = tk.Frame(header, bg=COLORS["bg_header"])
        ctrl.pack(fill="x")

        tk.Label(
            ctrl,
            text="Anggaran (Rp):",
            font=("Segoe UI", 10, "bold"),
            fg="#E2E8F0",
            bg=COLORS["bg_header"],
        ).pack(side="left")

        self.entry_anggaran = tk.Entry(
            ctrl,
            font=("Segoe UI", 11, "bold"),
            width=14,
            relief="flat",
            bg="#1E293B",
            fg="#FFFFFF",
            insertbackground="#FFFFFF",
        )
        self.entry_anggaran.insert(0, "15000")
        self.entry_anggaran.pack(side="left", padx=(8, 10), ipady=5)
        self.entry_anggaran.bind("<Return>", lambda _: self.hitung())

        btn_run = tk.Button(
            ctrl,
            text="Analisis Anggaran",
            font=("Segoe UI", 9, "bold"),
            bg=COLORS["accent_blue"],
            fg="#FFFFFF",
            activebackground=COLORS["accent_blue_hover"],
            activeforeground="#FFFFFF",
            relief="flat",
            padx=16,
            pady=6,
            cursor="hand2",
            command=self.hitung,
        )
        btn_run.pack(side="left", padx=(0, 16))

        tk.Label(
            ctrl,
            text="Skenario Cepat:",
            font=("Segoe UI", 9),
            fg=COLORS["text_muted"],
            bg=COLORS["bg_header"],
        ).pack(side="left", padx=(0, 6))

        for nom in (11000, 15000, 18000, 25000, 35000):
            tk.Button(
                ctrl,
                text=f"Rp{nom // 1000}rb",
                font=("Segoe UI", 9),
                bg="#1E293B",
                fg="#E2E8F0",
                activebackground="#334155",
                activeforeground="#FFFFFF",
                relief="flat",
                padx=10,
                pady=5,
                cursor="hand2",
                command=lambda n=nom: self._set_preset(n),
            ).pack(side="left", padx=3)

    def _build_notebook(self):
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True)

        self.tab_simulasi = tk.Frame(self.notebook, bg=COLORS["bg_main"])
        self.tab_dataset = tk.Frame(self.notebook, bg=COLORS["bg_main"])

        self.notebook.add(self.tab_simulasi, text="  Simulasi Perbandingan  ")
        self.notebook.add(self.tab_dataset, text="  Eksplorasi Dataset Menu  ")

        self._build_simulasi_tab()
        self._build_dataset_tab()

    def _build_simulasi_tab(self):
        # Baris 4 Kartu KPI
        kpi_frame = tk.Frame(self.tab_simulasi, bg=COLORS["bg_main"], padx=16, pady=14)
        kpi_frame.pack(fill="x")
        for i in range(4):
            kpi_frame.columnconfigure(i, weight=1)

        self.kpi_anggaran = self._buat_kpi_card(kpi_frame, 0, "ANGGARAN UJI", "Rp0", COLORS["accent_blue"])
        self.kpi_dp = self._buat_kpi_card(kpi_frame, 1, "KALORI OPTIMAL (DP)", "0 kkal", COLORS["dp_primary"])
        self.kpi_selisih = self._buat_kpi_card(kpi_frame, 2, "SELISIH KALORI (DP - GR)", "0 kkal", "#DC2626")
        self.kpi_opt = self._buat_kpi_card(kpi_frame, 3, "OPTIMALITAS GREEDY", "0.00%", COLORS["gr_primary"])

        # Keterangan Warna Sorotan
        legend = tk.Frame(self.tab_simulasi, bg=COLORS["bg_main"], padx=20)
        legend.pack(fill="x", pady=(0, 6))
        tk.Label(
            legend,
            text="Keterangan: Baris berwarna menunjukkan menu unik yang membedakan pilihan DP dan Greedy.",
            font=("Segoe UI", 8, "italic"),
            fg=COLORS["text_secondary"],
            bg=COLORS["bg_main"],
        ).pack(side="left")

        # Grid Dua Panel Perbandingan
        grid = tk.Frame(self.tab_simulasi, bg=COLORS["bg_main"], padx=16, pady=4)
        grid.pack(fill="both", expand=True, pady=(0, 14))
        grid.columnconfigure(0, weight=1)
        grid.columnconfigure(1, weight=1)
        grid.rowconfigure(0, weight=1)

        self.tree_dp, self.meta_dp, self.footer_dp = self._buat_panel_algoritma(
            grid, 0, "DYNAMIC PROGRAMMING (Bottom-Up)", COLORS["dp_primary"], COLORS["dp_soft"]
        )
        self.tree_gr, self.meta_gr, self.footer_gr = self._buat_panel_algoritma(
            grid, 1, "GREEDY BY DENSITY (Kalori / Harga)", COLORS["gr_primary"], COLORS["gr_soft"]
        )

    def _buat_kpi_card(self, parent, col, judul, nilai_awal, warna_aksen):
        outer = tk.Frame(
            parent,
            bg=COLORS["bg_card"],
            highlightbackground=COLORS["border"],
            highlightthickness=1,
        )
        outer.grid(row=0, column=col, sticky="ew", padx=6)

        bar = tk.Frame(outer, bg=warna_aksen, height=3)
        bar.pack(fill="x")

        body = tk.Frame(outer, bg=COLORS["bg_card"], padx=14, pady=10)
        body.pack(fill="both")

        tk.Label(
            body,
            text=judul,
            font=("Segoe UI", 8, "bold"),
            fg=COLORS["text_secondary"],
            bg=COLORS["bg_card"],
        ).pack(anchor="w")

        val_lbl = tk.Label(
            body,
            text=nilai_awal,
            font=("Segoe UI", 15, "bold"),
            fg=COLORS["text_primary"],
            bg=COLORS["bg_card"],
        )
        val_lbl.pack(anchor="w", pady=(2, 0))
        return val_lbl

    def _buat_panel_algoritma(self, parent, col, judul, warna_header, warna_diff):
        card = tk.Frame(
            parent,
            bg=COLORS["bg_card"],
            highlightbackground=COLORS["border"],
            highlightthickness=1,
        )
        card.grid(row=0, column=col, sticky="nsew", padx=6)

        # Header Kartu
        hdr = tk.Frame(card, bg=COLORS["bg_card"], padx=14, pady=10)
        hdr.pack(fill="x")

        tk.Label(
            hdr,
            text="●",
            font=("Segoe UI", 11),
            fg=warna_header,
            bg=COLORS["bg_card"],
        ).pack(side="left", padx=(0, 6))

        tk.Label(
            hdr,
            text=judul,
            font=("Segoe UI", 10, "bold"),
            fg=COLORS["text_primary"],
            bg=COLORS["bg_card"],
        ).pack(side="left")

        meta_lbl = tk.Label(
            hdr,
            text="0.000 ms",
            font=("Segoe UI", 8, "bold"),
            fg=warna_header,
            bg=warna_diff,
            padx=8,
            pady=2,
        )
        meta_lbl.pack(side="right")

        tk.Frame(card, bg=COLORS["border"], height=1).pack(fill="x")

        # Tabel + Scrollbar
        tbl_wrap = tk.Frame(card, bg=COLORS["bg_card"])
        tbl_wrap.pack(fill="both", expand=True)

        cols = ("no", "menu", "harga", "kalori", "rasio")
        tree = ttk.Treeview(tbl_wrap, columns=cols, show="headings", style="Custom.Treeview")
        tree.heading("no", text="No")
        tree.heading("menu", text="Nama Menu")
        tree.heading("harga", text="Harga")
        tree.heading("kalori", text="Kalori")
        tree.heading("rasio", text="Rasio")

        tree.column("no", width=38, anchor="center")
        tree.column("menu", width=190, anchor="w")
        tree.column("harga", width=85, anchor="e")
        tree.column("kalori", width=80, anchor="e")
        tree.column("rasio", width=75, anchor="e")

        tree.tag_configure("diff", background=warna_diff, font=("Segoe UI", 9, "bold"))
        tree.tag_configure("normal", background=COLORS["bg_card"])

        sb = ttk.Scrollbar(tbl_wrap, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=sb.set)
        tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        tk.Frame(card, bg=COLORS["border"], height=1).pack(fill="x")

        # Footer Total
        footer = tk.Label(
            card,
            text="Total: Rp0  |  0 kkal",
            font=("Segoe UI", 9, "bold"),
            bg="#F8FAFC",
            fg=COLORS["text_primary"],
            pady=10,
            padx=14,
            anchor="e",
        )
        footer.pack(fill="x")
        return tree, meta_lbl, footer

    def _build_dataset_tab(self):
        top = tk.Frame(self.tab_dataset, bg=COLORS["bg_main"], padx=20, pady=14)
        top.pack(fill="x")

        tk.Label(
            top,
            text="Cari Menu:",
            font=("Segoe UI", 10, "bold"),
            fg=COLORS["text_primary"],
            bg=COLORS["bg_main"],
        ).pack(side="left")

        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *_: self._populate_dataset_table())
        entry_search = tk.Entry(
            top,
            textvariable=self.search_var,
            font=("Segoe UI", 10),
            width=30,
            relief="solid",
            bd=1,
        )
        entry_search.pack(side="left", padx=10, ipady=3)

        tk.Label(
            top,
            text="(Diurutkan berdasarkan rasio kalori/harga tertinggi)",
            font=("Segoe UI", 9),
            fg=COLORS["text_secondary"],
            bg=COLORS["bg_main"],
        ).pack(side="left")

        card = tk.Frame(
            self.tab_dataset,
            bg=COLORS["bg_card"],
            highlightbackground=COLORS["border"],
            highlightthickness=1,
        )
        card.pack(fill="both", expand=True, padx=20, pady=(0, 16))

        cols = ("rank", "menu", "harga", "kalori", "rasio")
        self.tree_dataset = ttk.Treeview(card, columns=cols, show="headings", style="Custom.Treeview")
        self.tree_dataset.heading("rank", text="Peringkat Rasio")
        self.tree_dataset.heading("menu", text="Nama Menu")
        self.tree_dataset.heading("harga", text="Harga (Rp)")
        self.tree_dataset.heading("kalori", text="Kalori (kkal)")
        self.tree_dataset.heading("rasio", text="Efisiensi (kkal / Rp1.000)")

        self.tree_dataset.column("rank", width=110, anchor="center")
        self.tree_dataset.column("menu", width=320, anchor="w")
        self.tree_dataset.column("harga", width=140, anchor="e")
        self.tree_dataset.column("kalori", width=140, anchor="e")
        self.tree_dataset.column("rasio", width=180, anchor="e")

        self.tree_dataset.tag_configure("odd", background=COLORS["zebra"])
        self.tree_dataset.tag_configure("even", background=COLORS["bg_card"])

        sb = ttk.Scrollbar(card, orient="vertical", command=self.tree_dataset.yview)
        self.tree_dataset.configure(yscrollcommand=sb.set)
        self.tree_dataset.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

    def _populate_dataset_table(self):
        for row in self.tree_dataset.get_children():
            self.tree_dataset.delete(row)

        keyword = self.search_var.get().strip().lower()
        urut = sorted(self.items, key=lambda x: x.nilai / (x.bobot * SKALA), reverse=True)

        for idx, m in enumerate(urut, 1):
            if keyword and keyword not in m.nama.lower():
                continue
            harga_rp = m.bobot * SKALA
            rasio = m.nilai / (harga_rp / 1000)
            tag = "odd" if idx % 2 == 1 else "even"
            self.tree_dataset.insert(
                "",
                "end",
                values=(
                    f"#{idx}",
                    m.nama,
                    f"Rp{harga_rp:,}".replace(",", "."),
                    f"{m.nilai} kkal",
                    f"{rasio:.2f} kkal/rb",
                ),
                tags=(tag,),
            )

    def _set_preset(self, nominal: int):
        self.entry_anggaran.delete(0, tk.END)
        self.entry_anggaran.insert(0, str(nominal))
        self.hitung()

    def _isi_tabel_hasil(self, tree, footer_lbl, menu_list, total_kal, W_unit, set_lawan):
        for row in tree.get_children():
            tree.delete(row)

        biaya_unit = sum(m.bobot for m in menu_list)
        urut = sorted(menu_list, key=lambda m: -m.nilai)
        for i, m in enumerate(urut, 1):
            harga_rp = m.bobot * SKALA
            rasio = m.nilai / (harga_rp / 1000)
            harga_fmt = f"Rp{harga_rp:,}".replace(",", ".")
            tag = "diff" if m.nama not in set_lawan else "normal"
            tree.insert(
                "",
                "end",
                values=(i, m.nama, harga_fmt, f"{m.nilai} kkal", f"{rasio:.1f}/rb"),
                tags=(tag,),
            )

        total_rp = f"Rp{biaya_unit * SKALA:,}".replace(",", ".")
        sisa_rp = f"Rp{(W_unit - biaya_unit) * SKALA:,}".replace(",", ".")
        footer_lbl.config(
            text=f"{len(menu_list)} Item  •  Terpakai: {total_rp} (Sisa {sisa_rp})  •  Total: {total_kal:,} kkal".replace(",", ".")
        )

    def hitung(self):
        raw = self.entry_anggaran.get().replace(".", "").replace(",", "").strip()
        if not raw.isdigit() or int(raw) < 1000:
            messagebox.showwarning("Input Tidak Valid", "Masukkan nominal anggaran minimal Rp1.000.")
            return

        anggaran_rp = int(raw)
        W_unit = anggaran_rp // SKALA

        t0 = time.perf_counter()
        kal_dp, menu_dp = dp_knapsack(self.items, W_unit)
        ms_dp = (time.perf_counter() - t0) * 1000

        t1 = time.perf_counter()
        kal_gr, menu_gr = greedy_density(self.items, W_unit)
        ms_gr = (time.perf_counter() - t1) * 1000

        nama_dp = {m.nama for m in menu_dp}
        nama_gr = {m.nama for m in menu_gr}

        self._isi_tabel_hasil(self.tree_dp, self.footer_dp, menu_dp, kal_dp, W_unit, nama_gr)
        self._isi_tabel_hasil(self.tree_gr, self.footer_gr, menu_gr, kal_gr, W_unit, nama_dp)

        self.meta_dp.config(text=f"Waktu: {ms_dp:.3f} ms")
        self.meta_gr.config(text=f"Waktu: {ms_gr:.3f} ms")

        opt = (kal_gr / kal_dp * 100) if kal_dp > 0 else 0.0
        selisih = kal_dp - kal_gr

        self.kpi_anggaran.config(text=f"Rp{anggaran_rp:,}".replace(",", "."))
        self.kpi_dp.config(text=f"{kal_dp:,} kkal".replace(",", "."))
        self.kpi_selisih.config(
            text=f"+{selisih} kkal" if selisih > 0 else "0 kkal (Identik)",
            fg="#DC2626" if selisih > 0 else COLORS["dp_primary"],
        )
        self.kpi_opt.config(
            text=f"{opt:.2f}%",
            fg=COLORS["gr_primary"] if opt < 100 else COLORS["dp_primary"],
        )


if __name__ == "__main__":
    root = tk.Tk()
    app = KnapsackDashboard(root)
    root.mainloop()