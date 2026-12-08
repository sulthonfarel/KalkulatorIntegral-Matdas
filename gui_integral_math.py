"""Antarmuka grafis Kalkulator Integral — Kasus E Matematika Dasar.

File ini mengatur interaksi pengguna dan penyajian hasil. Perhitungan
integral, integral tentu, penyimpanan riwayat, dan verifikasi tetap
dijalankan melalui fungsi yang diimpor dari main.py.

Alur aplikasi:
1. Pengguna memilih metode integral.
2. GUI menampilkan parameter yang sesuai dengan metode tersebut.
3. Input dibaca dan dikirim ke fungsi perhitungan di main.py.
4. Langkah, hasil, dan verifikasi ditampilkan pada panel kanan.
5. Riwayat disimpan melalui fungsi yang disediakan main.py.

Matplotlib MathText dipakai untuk merender rumus. Jika Matplotlib belum
terpasang, aplikasi menggunakan tampilan teks sebagai alternatif.
"""

import tkinter as tk
from tkinter import messagebox
import re

# Renderer rumus matematika (opsional; install dengan: pip install matplotlib)
try:
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    MATPLOTLIB_AVAILABLE = True
except ImportError:
    MATPLOTLIB_AVAILABLE = False

from main import (
    RIWAYAT_FILE,
    baca_riwayat,
    hitung_parsial,
    hitung_polinomial,
    hitung_substitusi_1,
    hitung_substitusi_2,
    hitung_substitusi_2_umum,
    hitung_tentu,
    simpan_riwayat,
    verifikasi_turunan_teks,
)

# ============================================================
# KONFIGURASI TAMPILAN
# Warna yang digunakan bersama oleh komponen-komponen GUI.
# ============================================================
# Palet warna sesuai DESIGN.md + aksen warna ilustrasi datar
PAPER = "#ffffff"
ECTO_GREEN = "#58cc02"
ECTO_DARK = "#46a302"
LINGOT_LIME = "#a5ed6e"
EEL_LIGHT = "#d7ffb8"
EEL_WASH = "#f1ffe6"
MACAW_BLUE = "#1cb0f6"
MACAW_DARK = "#128bc4"
BLUE_WASH = "#e6f6fe"
NAVY = "#042c60"
GRAPHITE = "#3c3c3c"
CHARCOAL = "#4b4b4b"
ASH = "#777777"
SOFT_BORDER = "#e5e5e5"

SUN_YELLOW = "#ffe700"
YELLOW_WASH = "#fffbe0"
CORAL_PINK = "#ff6b8b"
CORAL_WASH = "#fff0f3"
PURPLE_ACCENT = "#ce82ff"
PURPLE_WASH = "#f7ecff"


# ============================================================
# FUNGSI BANTU GAMBAR
# ============================================================
def gambar_rounded_rect(canvas, x1, y1, x2, y2, r=12, **kwargs):
    """Menggambar persegi panjang bersudut membulat pada Canvas."""
    r = min(r, abs(x2 - x1) / 2, abs(y2 - y1) / 2)
    pts = [
        x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r,
        x2, y2 - r, x2, y2, x2 - r, y2, x1 + r, y2,
        x1, y2, x1, y2 - r, x1, y1 + r, x1, y1,
    ]
    return canvas.create_polygon(pts, smooth=True, splinesteps=12, **kwargs)


# ============================================================
# PENGOLAHAN DATA VERIFIKASI
# Mengubah tabel teks menjadi data yang siap ditampilkan di GUI.
# ============================================================
def parse_tabel_verifikasi(teks_tabel):
    """Mengubah output df.to_string(index=False) dari main.py menjadi list of dicts."""
    baris_bersih = [line.strip() for line in teks_tabel.splitlines() if line.strip()]
    if len(baris_bersih) < 2:
        return []

    records = []
    for line in baris_bersih[1:]:
        parts = line.split()
        if len(parts) >= 4:
            status_str = " ".join(parts[3:])
            records.append({
                "Titik x": parts[0],
                "Integran f(x)": parts[1],
                "Turunan F'(x)": parts[2],
                "Status": status_str,
            })
    return records


# ============================================================
# KOMPONEN TOMBOL CUSTOM
# ============================================================
class TombolRounded3D(tk.Canvas):
    """Tombol berbasis Canvas dengan warna dan efek tekan khusus."""
    def __init__(self, parent, text, command, gaya="green", width=180, height=46):
        """Menyiapkan atribut awal dan membangun tampilan aplikasi."""
        super().__init__(
            parent,
            width=width,
            height=height,
            bg=parent["bg"],
            highlightthickness=0,
            bd=0,
            cursor="hand2",
        )
        self.text = text
        self.command = command
        self.gaya = gaya
        self.w = width
        self.h = height
        self.ditekan = False

        self._render()
        self.bind("<ButtonPress-1>", self._on_press)
        self.bind("<ButtonRelease-1>", self._on_release)

    def _warna(self):
        """Mengembalikan kombinasi warna sesuai gaya tombol."""
        if self.gaya == "green":
            return ECTO_GREEN, ECTO_DARK, PAPER, ECTO_GREEN
        if self.gaya == "blue":
            return PAPER, MACAW_DARK, MACAW_BLUE, MACAW_BLUE
        return PAPER, LINGOT_LIME, NAVY, LINGOT_LIME

    def _render(self):
        """Menggambar ulang tombol sesuai status tampilannya."""
        self.delete("all")
        fill, bawah, fg, outline = self._warna()
        dy = 2 if self.ditekan else 0
        tebal_bawah = 4 if self.ditekan else 6

        gambar_rounded_rect(
            self, 1, 5, self.w - 1, self.h - 1,
            r=12, fill=bawah, outline=bawah, width=1
        )
        gambar_rounded_rect(
            self, 1, 1 + dy, self.w - 1, self.h - tebal_bawah + dy,
            r=12, fill=fill, outline=outline, width=2
        )
        self.create_text(
            self.w / 2, (self.h - tebal_bawah) / 2 + 1 + dy,
            text=self.text, fill=fg, font=("Helvetica", 10, "bold")
        )

    def _on_press(self, _e):
        """Memberi umpan balik visual ketika tombol mulai ditekan."""
        self.ditekan = True
        self._render()

    def _on_release(self, e):
        """Mengembalikan tampilan tombol dan menjalankan perintahnya."""
        self.ditekan = False
        self._render()
        if 0 <= e.x <= self.w and 0 <= e.y <= self.h and self.command:
            self.command()


# ============================================================
# KARTU PILIHAN METODE INTEGRAL
# ============================================================
class KartuPilihanMode(tk.Canvas):
    """Kartu untuk memilih metode integral dan menandai metode yang aktif."""
    def __init__(self, parent, kode, judul, rumus, aksen, wash, on_select, width=182, height=62):
        """Menyiapkan atribut awal dan membangun tampilan aplikasi."""
        super().__init__(
            parent,
            width=width,
            height=height,
            bg=parent["bg"],
            highlightthickness=0,
            bd=0,
            cursor="hand2",
        )
        self.kode = kode
        self.judul = judul
        self.rumus = rumus
        self.aksen = aksen
        self.wash = wash
        self.on_select = on_select
        self.w = width
        self.h = height

        self.set_aktif(False)
        self.bind("<Button-1>", lambda _e: self.on_select(self.kode))

    def set_aktif(self, aktif):
        """Memperbarui tampilan kartu sesuai status metode yang dipilih."""
        self.delete("all")
        bg_card = self.wash if aktif else PAPER
        border_col = self.aksen if aktif else SOFT_BORDER
        tebal = 3 if aktif else 2

        gambar_rounded_rect(
            self, 2, 2, self.w - 2, self.h - 2,
            r=12, fill=bg_card, outline=border_col, width=tebal
        )
        gambar_rounded_rect(
            self, 2, 2, 12, self.h - 2,
            r=8, fill=self.aksen, outline=self.aksen, width=1
        )
        self.create_text(
            22, 21, text=self.judul, anchor="w",
            fill=NAVY if aktif else CHARCOAL, font=("Helvetica", 10, "bold")
        )
        self.create_text(
            22, 43, text=self.rumus, anchor="w",
            fill=CHARCOAL if aktif else ASH, font=("Helvetica", 9, "bold")
        )


# ============================================================
# MASKOT APLIKASI
# ============================================================
class MaskotBurungHantu(tk.Canvas):
    """Menggambar maskot sederhana pada bagian header aplikasi."""
    def __init__(self, parent, width=64, height=56):
        """Menyiapkan atribut awal dan membangun tampilan aplikasi."""
        super().__init__(
            parent, width=width, height=height,
            bg=PAPER, highlightthickness=0, bd=0
        )
        self.create_polygon(15, 15, 21, 4, 27, 14, fill=SUN_YELLOW, outline=GRAPHITE, width=2)
        self.create_polygon(37, 14, 43, 4, 49, 15, fill=SUN_YELLOW, outline=GRAPHITE, width=2)
        self.create_oval(13, 10, 51, 52, fill=ECTO_GREEN, outline=GRAPHITE, width=2)
        self.create_oval(21, 29, 43, 49, fill=EEL_LIGHT, outline=LINGOT_LIME, width=1.5)
        self.create_oval(18, 16, 32, 30, fill=PAPER, outline=GRAPHITE, width=2)
        self.create_oval(32, 16, 46, 30, fill=PAPER, outline=GRAPHITE, width=2)
        self.create_oval(23, 21, 29, 27, fill=NAVY, outline=NAVY)
        self.create_oval(35, 21, 41, 27, fill=NAVY, outline=NAVY)
        self.create_polygon(28, 28, 36, 28, 32, 36, fill=SUN_YELLOW, outline=GRAPHITE, width=2)
        self.create_oval(7, 25, 16, 40, fill=MACAW_BLUE, outline=GRAPHITE, width=2)
        self.create_oval(48, 25, 57, 40, fill=CORAL_PINK, outline=GRAPHITE, width=2)


# ============================================================
# KONVERSI DAN RENDERING RUMUS
# ============================================================
def _teks_ke_latex(teks):
    """Konversi notasi rumus umum dari output main.py ke format MathText."""
    s = teks.strip()

    # Simbol dan pangkat Unicode yang umum dipakai dalam output kalkulator.
    s = s.replace("∫", r"\int ")
    s = s.replace("√", r"\sqrt{}")
    s = s.replace("π", r"\pi")
    s = s.replace("∞", r"\infty")
    s = s.replace("≤", r"\leq").replace("≥", r"\geq")
    s = s.replace("≠", r"\neq").replace("·", r"\cdot")
    s = s.replace("×", r"\times").replace("−", "-")

    superscript_map = {
        "⁰": "0", "¹": "1", "²": "2", "³": "3", "⁴": "4",
        "⁵": "5", "⁶": "6", "⁷": "7", "⁸": "8", "⁹": "9",
        "ⁿ": "n",
    }
    for char, value in superscript_map.items():
        s = s.replace(char, "^{" + value + "}")

    # Ubah pangkat x^2 / x^(n+1) menjadi format MathText.
    s = re.sub(r"\^\(([^)]+)\)", r"^{\1}", s)
    s = re.sub(r"\^([A-Za-z0-9]+)", r"^{\1}", s)

    # Ubah bentuk pecahan sederhana seperti (a/(n+1)) menjadi pecahan bertingkat.
    s = re.sub(
        r"\(([A-Za-z0-9]+)\s*/\s*\(([^()]+)\)\)",
        r"\\frac{\1}{\2}",
        s
    )
    s = re.sub(
        r"\(([A-Za-z0-9.]+)\s*/\s*([A-Za-z0-9.]+)\)",
        r"\\frac{\1}{\2}",
        s
    )
    s = re.sub(
        r"([A-Za-z0-9.]+)\s*/\s*\(([^()]+)\)",
        r"\\frac{\1}{\2}",
        s
    )

    # Tanda kali yang ditulis sebagai * tidak diperlukan di rumus.
    s = s.replace("*", r"\,")

    # Rapikan dx dan du agar tampil sebagai diferensial.
    s = re.sub(r"\s*d([xut])\b", r"\\,d\1", s)
    return s


def _pecah_teks_dan_rumus(teks):
    """Pisahkan keterangan langkah dari rumus."""
    if ":" in teks:
        keterangan, rumus = teks.split(":", 1)
        return keterangan.strip(), rumus.strip()

    # Output hasil akhir main.py biasanya berbentuk:
    # "2. Hasil tak tentu F(x) = ... + C"
    posisi_hasil = teks.find("F(x)")
    if posisi_hasil > 0:
        return teks[:posisi_hasil].strip(), teks[posisi_hasil:].strip()

    return teks.strip(), None


def _buat_canvas_rumus(parent, rumus, bg, lebar=5.8):
    """Render rumus LaTeX/MathText langsung di dalam widget Tkinter."""
    if not MATPLOTLIB_AVAILABLE:
        tk.Label(
            parent, text=rumus, bg=bg, fg=NAVY,
            font=("Cambria Math", 12, "bold"),
            anchor="w", justify="left", wraplength=450
        ).pack(anchor="w", fill="x", pady=(3, 0))
        return

    latex = _teks_ke_latex(rumus)
    fig = Figure(figsize=(lebar, 0.48), dpi=100, facecolor=bg)
    ax = fig.add_axes([0.015, 0.05, 0.97, 0.9])
    ax.set_facecolor(bg)
    ax.axis("off")

    try:
        ax.text(
            0.0, 0.5, f"${latex}$",
            fontsize=13, color=NAVY,
            va="center", ha="left"
        )
        fig.tight_layout(pad=0)
        canvas = FigureCanvasTkAgg(fig, master=parent)
        canvas.draw()
        canvas.get_tk_widget().pack(anchor="w", fill="x", pady=(3, 0))
        # Simpan referensi agar objek Figure tidak dibersihkan oleh garbage collector.
        if not hasattr(parent, "_math_figures"):
            parent._math_figures = []
        parent._math_figures.append((fig, canvas))
    except Exception:
        # Jika ada notasi yang belum didukung MathText, tampilkan teks aslinya.
        tk.Label(
            parent, text=rumus, bg=bg, fg=NAVY,
            font=("Cambria Math", 12, "bold"),
            anchor="w", justify="left", wraplength=450
        ).pack(anchor="w", fill="x", pady=(3, 0))


# ============================================================
# KELAS UTAMA ANTARMUKA APLIKASI
# Mengelola layout, input, dan interaksi pengguna.
# ============================================================
class UIIntegralModern:
    """Mengelola tampilan dan interaksi utama Kalkulator Integral."""
    MODE_CONFIG = {
        "polinomial": (
            "1. Polinomial", "∫ (px² + qx + r) dx",
            ECTO_GREEN, EEL_WASH, ["p (x²)", "q (x)", "r (konstanta)"], hitung_polinomial
        ),
        "sub1": (
            "2. Substitusi 1", "∫ (ax + b)^n dx",
            MACAW_BLUE, BLUE_WASH, ["a", "b", "n"], hitung_substitusi_1
        ),
        "sub2": (
            "3. Substitusi 2", "∫ x(ax² + b)^n dx",
            PURPLE_ACCENT, PURPLE_WASH, ["a", "b", "n"], hitung_substitusi_2
        ),
        "sub2u": (
            "4. Substitusi 2 (Umum)", "∫ (Dx+E)(Ax²+Bx+C)^n dx",
            MACAW_DARK, BLUE_WASH,
            ["A (x²)", "B (x)", "C (konstanta)", "D (luar x)", "E (luar konst.)", "n"],
            hitung_substitusi_2_umum
        ),
        "parsial": (
            "5. Parsial", "∫ x(ax + b)^n dx",
            CORAL_PINK, CORAL_WASH, ["a", "b", "n"], hitung_parsial
        ),
    }

    def __init__(self, root):
        """Menyiapkan atribut awal dan membangun tampilan aplikasi."""
        self.root = root
        self.root.title("Kalkulator Integral — Kasus E Matdas")
        self.root.geometry("1020x800")
        self.root.configure(bg=PAPER)

        self.mode_aktif = "polinomial"
        self.pakai_tentu = tk.BooleanVar(value=False)
        self.kartu_mode = {}
        self.entries = []

        self._susun_ui()
        self._pilih_mode("polinomial")

    # --------------------------------------------------------
    # PENYUSUNAN LAYOUT DAN KOMPONEN GUI
    # --------------------------------------------------------
    def _susun_ui(self):
        """Menyusun header, pilihan metode, panel input, dan panel hasil."""
        nav = tk.Frame(self.root, bg=PAPER, padx=24, pady=12)
        nav.pack(fill="x")

        MaskotBurungHantu(nav).pack(side="left", padx=(0, 10))

        judul_box = tk.Frame(nav, bg=PAPER)
        judul_box.pack(side="left")

        tk.Label(
            judul_box, text="KALKULATOR INTEGRAL",
            font=("Helvetica", 21, "bold"), fg=ECTO_GREEN, bg=PAPER
        ).pack(anchor="w")

        tk.Label(
            judul_box, text="KASUS E MATDAS • BELAJAR & VERIFIKASI INTERAKTIF",
            font=("Helvetica", 9, "bold"), fg=ASH, bg=PAPER
        ).pack(anchor="w")

        badge = tk.Canvas(nav, width=215, height=36, bg=PAPER, highlightthickness=0, bd=0)
        badge.pack(side="right")
        gambar_rounded_rect(badge, 2, 2, 213, 34, r=12, fill=BLUE_WASH, outline=MACAW_BLUE, width=2)
        badge.create_text(107, 18, text="★ VERIFIKASI PANDAS AKTIF", fill=NAVY, font=("Helvetica", 9, "bold"))

        tk.Frame(self.root, bg=GRAPHITE, height=2).pack(fill="x")

        konten = tk.Frame(self.root, bg=PAPER, padx=24, pady=16)
        konten.pack(fill="both", expand=True)

        kiri = tk.Frame(konten, bg=PAPER, width=385)
        kiri.pack(side="left", fill="y", padx=(0, 22))
        kiri.pack_propagate(False)

        kanan = tk.Frame(konten, bg=PAPER)
        kanan.pack(side="left", fill="both", expand=True)

        tk.Label(
            kiri, text="Pilih Mode Integral",
            font=("Helvetica", 13, "bold"), fg=NAVY, bg=PAPER
        ).pack(anchor="w", pady=(0, 8))

        grid_mode = tk.Frame(kiri, bg=PAPER)
        grid_mode.pack(fill="x", pady=(0, 12))

        for idx, (kode, (judul, rumus, aksen, wash, _, _)) in enumerate(self.MODE_CONFIG.items()):
            r, c = divmod(idx, 2)
            kartu = KartuPilihanMode(
                grid_mode, kode, judul, rumus, aksen, wash,
                on_select=self._pilih_mode, width=182, height=60
            )
            kartu.grid(row=r, column=c, padx=3, pady=3)
            self.kartu_mode[kode] = kartu

        tk.Label(
            kiri, text="Isi Nilai Parameter",
            font=("Helvetica", 13, "bold"), fg=NAVY, bg=PAPER
        ).pack(anchor="w", pady=(6, 6))

        self.frame_param = tk.Frame(kiri, bg=PAPER)
        self.frame_param.pack(fill="x")

        tk.Checkbutton(
            kiri,
            text="Hitung Integral Tentu (batas a s/d b)",
            variable=self.pakai_tentu,
            command=self._toggle_batas,
            bg=PAPER, fg=NAVY, activebackground=PAPER, selectcolor=EEL_LIGHT,
            font=("Helvetica", 10, "bold"), cursor="hand2",
        ).pack(anchor="w", pady=(10, 4))

        frame_batas = tk.Frame(kiri, bg=PAPER)
        frame_batas.pack(fill="x")

        tk.Label(frame_batas, text="Batas bawah (a):", bg=PAPER, fg=CHARCOAL, font=("Helvetica", 10, "bold")).grid(row=0, column=0, sticky="w", pady=3)
        self.entry_a = tk.Entry(frame_batas, width=12, font=("Helvetica", 10, "bold"), fg=NAVY, relief="solid", bd=2)
        self.entry_a.grid(row=0, column=1, padx=8, pady=3)

        tk.Label(frame_batas, text="Batas atas (b):", bg=PAPER, fg=CHARCOAL, font=("Helvetica", 10, "bold")).grid(row=1, column=0, sticky="w", pady=3)
        self.entry_b = tk.Entry(frame_batas, width=12, font=("Helvetica", 10, "bold"), fg=NAVY, relief="solid", bd=2)
        self.entry_b.grid(row=1, column=1, padx=8, pady=3)
        self._toggle_batas()

        frame_aksi = tk.Frame(kiri, bg=PAPER)
        frame_aksi.pack(fill="x", pady=(16, 0))

        TombolRounded3D(
            frame_aksi, "HITUNG & VERIFIKASI SEKARANG",
            self.jalankan_hitung, gaya="green", width=372, height=46
        ).pack(pady=(0, 10))

        baris_bawah = tk.Frame(frame_aksi, bg=PAPER)
        baris_bawah.pack(fill="x")

        TombolRounded3D(
            baris_bawah, "LIHAT RIWAYAT",
            self.lihat_riwayat, gaya="blue", width=180, height=40
        ).pack(side="left")

        TombolRounded3D(
            baris_bawah, "BERSIHKAN",
            self.bersihkan, gaya="lime", width=180, height=40
        ).pack(side="right")

        tk.Label(
            kanan, text="Langkah Penyelesaian & Verifikasi",
            font=("Helvetica", 13, "bold"), fg=NAVY, bg=PAPER
        ).pack(anchor="w", pady=(0, 8))

        scrollbar_kanan = tk.Scrollbar(kanan, orient="vertical")
        scrollbar_kanan.pack(side="right", fill="y")

        panel_luar = tk.Canvas(kanan, bg=PAPER, highlightthickness=0, bd=0)
        panel_luar.configure(yscrollcommand=scrollbar_kanan.set)
        panel_luar.pack(fill="both", expand=True)
        scrollbar_kanan.configure(command=panel_luar.yview)
        self._panel_canvas = panel_luar

        self.panel_kanan = tk.Frame(panel_luar, bg=PAPER, padx=14, pady=12)
        self._panel_win = panel_luar.create_window((2, 2), window=self.panel_kanan, anchor="nw")

        def _sync_panel(event):
            gambar_rounded_rect(
                panel_luar, 1, 1, event.width - 1, event.height - 1,
                r=12, fill=PAPER, outline=MACAW_BLUE, width=2, tags="frame_bg"
            )
            panel_luar.tag_lower("frame_bg")
            panel_luar.itemconfigure(self._panel_win, width=max(event.width - 4, 100))

        panel_luar.bind("<Configure>", _sync_panel)

        def _sync_scrollregion(_event):
            tinggi = max(panel_luar.winfo_height(), self.panel_kanan.winfo_reqheight() + 24)
            panel_luar.configure(scrollregion=(0, 0, panel_luar.winfo_width(), tinggi))

        self.panel_kanan.bind("<Configure>", _sync_scrollregion)

        def _on_mousewheel(event):
            if event.delta:
                panel_luar.yview_scroll(int(-1 * (event.delta / 120)), "units")

        def _aktifkan_mousewheel(_event):
            panel_luar.bind_all("<MouseWheel>", _on_mousewheel)

        def _matikan_mousewheel(_event):
            panel_luar.unbind_all("<MouseWheel>")

        panel_luar.bind("<Enter>", _aktifkan_mousewheel)
        panel_luar.bind("<Leave>", _matikan_mousewheel)
        panel_luar.bind("<Button-4>", lambda _event: panel_luar.yview_scroll(-1, "units"))
        panel_luar.bind("<Button-5>", lambda _event: panel_luar.yview_scroll(1, "units"))

        self._tampilkan_pesan_awal("Pilih mode integral di kiri, masukkan koefisien/pangkat, lalu klik HITUNG & VERIFIKASI SEKARANG.")

    # --------------------------------------------------------
    # PENGELOLAAN MODE DAN PARAMETER
    # --------------------------------------------------------
    def _pilih_mode(self, kode):
        """Mengubah metode aktif dan menampilkan kolom parameter yang sesuai."""
        self.mode_aktif = kode

        # 1. Sorot kartu yang dipilih, nonaktifkan tampilan kartu lainnya
        for k, kartu in self.kartu_mode.items():
            kartu.set_aktif(k == kode)

        # 2. Hapus kolom input lama
        for widget in self.frame_param.winfo_children():
            widget.destroy()
        self.entries.clear()

        # 3. Buat kolom input baru sesuai label mode yang dipilih
        _, _, aksen, _, labels, _ = self.MODE_CONFIG[kode]
        self._buat_kolom_input(labels, aksen)

    def _buat_kolom_input(self, labels, aksen):
        """Membuat Label + Entry untuk tiap parameter.
        Jika parameter lebih dari 3 (mis. Substitusi Umum), disusun 2 kolom agar hemat tinggi."""
        dua_kolom = len(labels) > 3
        lebar_entry = 8 if dua_kolom else 16

        for idx, nama in enumerate(labels):
            if dua_kolom:
                baris, kolom = divmod(idx, 2)
                kolom *= 2
            else:
                baris, kolom = idx, 0

            tk.Label(
                self.frame_param, text=f"{nama}:",
                bg=PAPER, fg=CHARCOAL, font=("Helvetica", 10, "bold")
            ).grid(row=baris, column=kolom, sticky="w", pady=4)

            ent = tk.Entry(
                self.frame_param, width=lebar_entry, font=("Helvetica", 10, "bold"),
                fg=NAVY, bg=PAPER, relief="solid", bd=2,
                highlightthickness=1, highlightcolor=aksen
            )
            ent.grid(row=baris, column=kolom + 1, sticky="e", padx=(6, 10), pady=4)
            self.entries.append(ent)

    def _toggle_batas(self):
        """Mengaktifkan atau menonaktifkan kolom batas integral tentu."""
        aktif = self.pakai_tentu.get()
        state = "normal" if aktif else "disabled"
        self.entry_a.config(state=state, bg=PAPER if aktif else "#f4f4f4")
        self.entry_b.config(state=state, bg=PAPER if aktif else "#f4f4f4")

    def _bersihkan_panel_kanan(self):
        """Menghapus hasil sebelumnya sebelum hasil baru ditampilkan."""
        for w in self.panel_kanan.winfo_children():
            w.destroy()
        if hasattr(self, "_panel_win"):
            self.root.after_idle(self._kembali_ke_atas_panel)

    def _kembali_ke_atas_panel(self):
        """Mengembalikan tampilan panel hasil ke bagian paling atas."""
        self._panel_canvas.yview_moveto(0)

    def _tampilkan_pesan_awal(self, pesan, aksen=MACAW_BLUE, wash=BLUE_WASH):
        """Menampilkan petunjuk atau informasi pada panel hasil."""
        self._bersihkan_panel_kanan()
        kartu = tk.Frame(self.panel_kanan, bg=wash, highlightbackground=aksen, highlightthickness=2, padx=16, pady=14)
        kartu.pack(fill="x")
        tk.Label(
            kartu, text=pesan, bg=wash, fg=NAVY,
            font=("Helvetica", 10, "bold"), justify="left", wraplength=500
        ).pack(anchor="w")

    def _tambah_pill_langkah(self, nomor, teks, warna_badge, warna_bg):
        """Membuat kartu langkah berisi keterangan dan rumus."""
        row = tk.Frame(
            self.panel_kanan, bg=warna_bg,
            highlightbackground=warna_badge, highlightthickness=1,
            padx=10, pady=8
        )
        row.pack(fill="x", pady=3)

        badge = tk.Canvas(row, width=24, height=24, bg=warna_bg, highlightthickness=0, bd=0)
        badge.pack(side="left", padx=(0, 8), anchor="n")
        badge.create_oval(2, 2, 22, 22, fill=warna_badge, outline=warna_badge)
        badge.create_text(12, 12, text=str(nomor), fill=PAPER, font=("Helvetica", 9, "bold"))

        isi = tk.Frame(row, bg=warna_bg)
        isi.pack(side="left", fill="x", expand=True)

        keterangan, rumus = _pecah_teks_dan_rumus(teks)
        tk.Label(
            isi, text=keterangan, bg=warna_bg, fg=CHARCOAL,
            font=("Helvetica", 10, "bold"), anchor="w",
            justify="left", wraplength=465
        ).pack(anchor="w", fill="x")

        if rumus:
            _buat_canvas_rumus(isi, rumus, warna_bg)

    # --------------------------------------------------------
    # PROSES PERHITUNGAN DAN VERIFIKASI
    # --------------------------------------------------------
    def jalankan_hitung(self):
        """Membaca input, memanggil perhitungan, lalu menampilkan hasil dan verifikasi."""
        try:
            # Baca parameter sesuai urutan kolom pada mode yang sedang aktif.
            vals = [float(e.get().strip()) for e in self.entries]
            _, _, aksen, wash, _, fungsi_hitung = self.MODE_CONFIG[self.mode_aktif]
            # Fungsi dari main.py mengembalikan soal, langkah, integran, dan antiturunan.
            jenis, soal, hasil_tt, langkah_str, f, F = fungsi_hitung(*vals)

            bagian_tentu = None
            catatan_tentu = "Tak Tentu"

            if self.pakai_tentu.get():
                a = float(self.entry_a.get().strip())
                b = float(self.entry_b.get().strip())
                ringkasan, catatan_tentu = hitung_tentu(F, a, b)
                bagian_tentu = ringkasan

            # Hasil turunan antiturunan dibandingkan dengan integran pada titik uji.
            teks_tabel = verifikasi_turunan_teks(F, f)
            rows_verif = parse_tabel_verifikasi(teks_tabel)
            simpan_riwayat(jenis, soal, hasil_tt, catatan_tentu)

            self._bersihkan_panel_kanan()

            box_soal = tk.Frame(self.panel_kanan, bg=wash, highlightbackground=aksen, highlightthickness=2, padx=14, pady=10)
            box_soal.pack(fill="x", pady=(0, 10))
            tk.Label(box_soal, text=jenis.upper(), bg=wash, fg=aksen, font=("Helvetica", 9, "bold")).pack(anchor="w")
            tk.Label(box_soal, text=soal, bg=wash, fg=NAVY, font=("Cambria Math", 14, "bold")).pack(anchor="w", pady=(2, 0))

            tk.Label(self.panel_kanan, text="Langkah Penyelesaian", bg=PAPER, fg=NAVY, font=("Helvetica", 11, "bold")).pack(anchor="w", pady=(2, 4))
            palet_langkah = [
                (ECTO_GREEN, EEL_WASH),
                (MACAW_BLUE, BLUE_WASH),
                (PURPLE_ACCENT, PURPLE_WASH),
                (CORAL_PINK, CORAL_WASH),
            ]
            # Setiap baris langkah dibuat menjadi satu kartu pada panel hasil.
            langkah_items = [line.strip() for line in langkah_str.splitlines() if line.strip()]
            for idx, langkah in enumerate(langkah_items, start=1):
                wb, wg = palet_langkah[(idx - 1) % len(palet_langkah)]
                self._tambah_pill_langkah(idx, langkah, wb, wg)

            if bagian_tentu is not None:
                box_tentu = tk.Frame(self.panel_kanan, bg=YELLOW_WASH, highlightbackground=SUN_YELLOW, highlightthickness=2, padx=12, pady=8)
                box_tentu.pack(fill="x", pady=(8, 4))
                tk.Label(box_tentu, text="HASIL INTEGRAL TENTU", bg=YELLOW_WASH, fg=CHARCOAL, font=("Helvetica", 8, "bold")).pack(anchor="w")
                tk.Label(box_tentu, text=bagian_tentu, bg=YELLOW_WASH, fg=NAVY, font=("Helvetica", 11, "bold")).pack(anchor="w")

            tk.Label(self.panel_kanan, text="Verifikasi Turunan Numerik (x = 0, 1, 2)", bg=PAPER, fg=NAVY, font=("Helvetica", 11, "bold")).pack(anchor="w", pady=(10, 4))
            tabel = tk.Frame(self.panel_kanan, bg=PAPER, highlightbackground=SOFT_BORDER, highlightthickness=1)
            tabel.pack(fill="x")

            headers = ["Titik x", "Integran f(x)", "Turunan F'(x)", "Status"]
            for col_idx, h_text in enumerate(headers):
                tk.Label(
                    tabel, text=h_text, bg=NAVY, fg=PAPER,
                    font=("Helvetica", 9, "bold"), padx=10, pady=6
                ).grid(row=0, column=col_idx, sticky="nsew")
                tabel.columnconfigure(col_idx, weight=1)

            for r_idx, row_data in enumerate(rows_verif, start=1):
                cocok = "COCOK" in row_data["Status"] and "TIDAK" not in row_data["Status"]
                bg_row = PAPER if r_idx % 2 == 1 else "#fafafa"
                status_fg = ECTO_DARK if cocok else CORAL_PINK
                status_bg = EEL_WASH if cocok else CORAL_WASH

                vals_row = [
                    row_data["Titik x"],
                    row_data["Integran f(x)"],
                    row_data["Turunan F'(x)"],
                    f"● {row_data['Status']}",
                ]
                for c_idx, val in enumerate(vals_row):
                    is_status = c_idx == 3
                    tk.Label(
                        tabel,
                        text=val,
                        bg=status_bg if is_status else bg_row,
                        fg=status_fg if is_status else CHARCOAL,
                        font=("Helvetica", 9, "bold"),
                        padx=10,
                        pady=5,
                    ).grid(row=r_idx, column=c_idx, sticky="nsew")

            tk.Label(
                self.panel_kanan, text=f"✓ Tersimpan ke {RIWAYAT_FILE}",
                bg=PAPER, fg=ECTO_DARK, font=("Helvetica", 9, "bold")
            ).pack(anchor="e", pady=(8, 0))

        except ValueError as err:
            pesan = str(err) if str(err) else "Pastikan semua kolom terisi angka yang valid."
            messagebox.showwarning("Perhatian", pesan)

    # --------------------------------------------------------
    # TAMPILAN RIWAYAT PERHITUNGAN
    # --------------------------------------------------------
    def lihat_riwayat(self):
        """Mengambil dan menampilkan catatan perhitungan yang pernah disimpan."""
        isi = baca_riwayat()
        self._bersihkan_panel_kanan()

        tk.Label(
            self.panel_kanan, text=f"Riwayat Perhitungan ({RIWAYAT_FILE})",
            bg=PAPER, fg=NAVY, font=("Helvetica", 12, "bold")
        ).pack(anchor="w", pady=(0, 8))

        if isi.startswith("Belum ada"):
            self._tampilkan_pesan_awal(isi)
            return

        for baris in reversed(isi.splitlines()):
            if not baris.strip():
                continue
            kartu = tk.Frame(self.panel_kanan, bg=BLUE_WASH, highlightbackground=MACAW_BLUE, highlightthickness=1, padx=12, pady=8)
            kartu.pack(fill="x", pady=4)
            tk.Label(
                kartu, text=baris, bg=BLUE_WASH, fg=CHARCOAL,
                font=("Helvetica", 9, "bold"), anchor="w", justify="left", wraplength=500
            ).pack(anchor="w")

    # --------------------------------------------------------
    # RESET FORM DAN PANEL HASIL
    # --------------------------------------------------------
    def bersihkan(self):
        """Mengosongkan input dan mengembalikan panel ke kondisi awal."""
        for e in self.entries:
            e.delete(0, "end")
        self.entry_a.delete(0, "end")
        self.entry_b.delete(0, "end")
        self._tampilkan_pesan_awal("Form dibersihkan. Silakan pilih mode dan masukkan nilai baru.", aksen=ECTO_GREEN, wash=EEL_WASH)


# ============================================================
# TITIK MASUK PROGRAM
# ============================================================
if __name__ == "__main__":
    root = tk.Tk()
    app = UIIntegralModern(root)
    root.mainloop()