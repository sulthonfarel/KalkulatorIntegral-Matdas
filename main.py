import pandas as pd

from fractions import Fraction

RIWAYAT_FILE = "riwayat_integral.txt"


# Fungsi bantuan untuk menyimpan riwayat perhitungan (Materi Operasi File)
def simpan_riwayat(jenis, soal, hasil_tak_tentu, hasil_tentu):
    with open(RIWAYAT_FILE, "a", encoding="utf-8") as file:
        file.write(
            f"Jenis: {jenis} | Soal: {soal} | "
            f"Tak Tentu: {hasil_tak_tentu} | Tentu: {hasil_tentu}\n"
        )


def baca_riwayat():
    try:
        with open(RIWAYAT_FILE, "r", encoding="utf-8") as file:
            isi = file.read().strip()
            return isi if isi else "Belum ada riwayat perhitungan yang tersimpan."
    except FileNotFoundError:
        return "Belum ada riwayat perhitungan yang tersimpan."


# Fungsi verifikasi turunan numerik di x = 0, 1, 2 (Fitur Wajib 4)
def verifikasi_turunan_teks(fungsi_F, fungsi_f):
    h = 0.00001
    data_uji = []

    for x in [0, 1, 2]:
        # Rumus turunan numerik: (F(x+h) - F(x-h)) / 2h
        turunan_F = (fungsi_F(x + h) - fungsi_F(x - h)) / (2 * h)
        nilai_integran = fungsi_f(x)
        status = "COCOK" if abs(turunan_F - nilai_integran) < 0.001 else "TIDAK COCOK"

        data_uji.append({
            "Titik x": x,
            "Integran f(x)": round(nilai_integran, 4),
            "Turunan F'(x)": round(turunan_F, 4),
            "Status": status,
        })

    df = pd.DataFrame(data_uji)
    return df.to_string(index=False)


# 1. INTEGRAL DASAR POLINOMIAL: px^2 + qx + r
def hitung_polinomial(p, q, r):
    kp = p / 3
    kq = q / 2
    kr = r

    soal = f"∫ ({p:g}x² + {q:g}x + {r:g}) dx"
    hasil_tak_tentu = f"{kp:.2f}x³ + {kq:.2f}x² + {kr:.2f}x + C"
    langkah = (
        "1. Terapkan kaidah pangkat per suku: ∫ ax^n dx = (a/(n+1))x^(n+1)\n"
        f"2. Hasil tak tentu F(x) = {hasil_tak_tentu}"
    )

    f = lambda x: p * (x ** 2) + q * x + r
    F = lambda x: kp * (x ** 3) + kq * (x ** 2) + kr * x
    return "Integral Dasar", soal, hasil_tak_tentu, langkah, f, F


# 2A. INTEGRAL SUBSTITUSI 1: ∫ (ax + b)^n dx
def hitung_substitusi_1(a, b, n):
    if n == -1 or a == 0:
        raise ValueError("Nilai n tidak boleh -1 (menghasilkan ln) dan a tidak boleh 0.")

    penyebut = a * (n + 1)
    pangkat_baru = n + 1
    soal = f"∫ ({a:g}x + {b:g})^{n:g} dx"
    hasil_tak_tentu = f"(1/{penyebut:.2f})({a:g}x + {b:g})^{pangkat_baru:.0f} + C"
    langkah = (
        f"1. Misalkan u = {a:g}x + {b:g}\n"
        f"2. Turunkan: du = {a:g} dx  =>  dx = du / {a:g}\n"
        f"3. Integralkan: (1/{a:g}) * ∫ u^{n:g} du = (1/{penyebut:.2f}) u^{pangkat_baru:.0f} + C\n"
        f"4. Substitusi kembali u: F(x) = {hasil_tak_tentu}"
    )

    f = lambda x: (a * x + b) ** n
    F = lambda x: ((a * x + b) ** pangkat_baru) / penyebut
    return "Substitusi 1", soal, hasil_tak_tentu, langkah, f, F


# 2B. INTEGRAL SUBSTITUSI 2: ∫ x(ax^2 + b)^n dx
def hitung_substitusi_2(a, b, n):
    if n == -1 or a == 0:
        raise ValueError("Nilai n tidak boleh -1 dan a tidak boleh 0.")

    penyebut = 2 * a * (n + 1)
    pangkat_baru = n + 1
    soal = f"∫ x({a:g}x² + {b:g})^{n:g} dx"
    hasil_tak_tentu = f"(1/{penyebut:.2f})({a:g}x² + {b:g})^{pangkat_baru:.0f} + C"
    langkah = (
        f"1. Misalkan u = {a:g}x² + {b:g}\n"
        f"2. Turunkan: du = {2*a:g}x dx  =>  x dx = du / {2*a:g}\n"
        f"3. Integralkan: (1/{2*a:g}) * ∫ u^{n:g} du = (1/{penyebut:.2f}) u^{pangkat_baru:.0f} + C\n"
        f"4. Substitusi kembali u: F(x) = {hasil_tak_tentu}"
    )

    f = lambda x: x * ((a * (x ** 2) + b) ** n)
    F = lambda x: ((a * (x ** 2) + b) ** pangkat_baru) / penyebut
    return "Substitusi 2", soal, hasil_tak_tentu, langkah, f, F

# 2C. SUBSTITUSI UMUM: faktor luar merupakan kelipatan turunan fungsi dalam
# ∫ (Dx + E)(Ax² + Bx + C)^n dx, dengan syarat Dx + E = k(2Ax + B)
def hitung_substitusi_2_umum(A, B, C, D, E, n):
    if n == -1:
        raise ValueError("Pangkat n = -1 memerlukan aturan logaritma.")

    turunan_x = 2 * A
    turunan_konstanta = B

    # Cari faktor pengali k dari hubungan: Dx + E = k(2Ax + B)
    if abs(turunan_x) > 1e-12:
        k = D / turunan_x
    elif abs(turunan_konstanta) > 1e-12:
        k = E / turunan_konstanta
    else:
        raise ValueError("Fungsi dalam harus memiliki turunan tidak nol.")

    # Pastikan kedua koefisien benar-benar sebanding
    if (
        abs(D - k * turunan_x) > 1e-9
        or abs(E - k * turunan_konstanta) > 1e-9
    ):
        raise ValueError("Faktor luar bukan kelipatan turunan fungsi dalam.")

    pangkat_baru = n + 1
    penyebut = n + 1

    def dalam(x):
        return A * x ** 2 + B * x + C

    def luar(x):
        return D * x + E

    # Koefisien k/(n+1) ditampilkan sebagai pecahan, misalnya 1/8
    koef = (
        Fraction(k).limit_denominator(1000)
        / Fraction(penyebut).limit_denominator(1000)
    )

    soal = f"∫ ({D:g}x + {E:g})({A:g}x² + {B:g}x + {C:g})^{n:g} dx"
    hasil_tak_tentu = f"({koef})({A:g}x² + {B:g}x + {C:g})^{pangkat_baru:g} + C"
    langkah = (
        f"1. Misalkan u = {A:g}x² + {B:g}x + {C:g}\n"
        f"2. Turunkan: du = ({2*A:g}x + {B:g}) dx\n"
        f"3. Faktor luar ({D:g}x + {E:g}) = {k:g} * ({2*A:g}x + {B:g}), sehingga = {k:g} du\n"
        f"4. Integralkan: {k:g} * ∫ u^{n:g} du = ({koef}) u^{pangkat_baru:g} + C\n"
        f"5. Substitusi kembali u: F(x) = {hasil_tak_tentu}"
    )

    f = lambda x: luar(x) * (dalam(x) ** n)
    F = lambda x: k * (dalam(x) ** pangkat_baru) / penyebut

    return "Substitusi Umum", soal, hasil_tak_tentu, langkah, f, F


# 3. INTEGRAL PARSIAL: ∫ x(ax + b)^n dx
def hitung_parsial(a, b, n):
    if n == -1 or n == -2 or a == 0:
        raise ValueError("Nilai n tidak boleh -1 atau -2, dan a tidak boleh 0.")

    p1 = a * (n + 1)
    p2 = (a ** 2) * (n + 1) * (n + 2)
    soal = f"∫ x({a:g}x + {b:g})^{n:g} dx"
    hasil_tak_tentu = f"[x({a:g}x + {b:g})^{n+1:.0f}]/{p1:.2f} - [({a:g}x + {b:g})^{n+2:.0f}]/{p2:.2f} + C"
    langkah = (
        "1. Pilih u = x  =>  du = dx\n"
        f"2. Pilih dv = ({a:g}x + {b:g})^{n:g} dx  =>  v = ({a:g}x + {b:g})^{n+1:.0f} / {p1:.2f}\n"
        "3. Rumus Parsial: ∫ u dv = u*v - ∫ v du\n"
        f"4. Hasil akhir: F(x) = {hasil_tak_tentu}"
    )

    f = lambda x: x * ((a * x + b) ** n)
    F = lambda x: (x * ((a * x + b) ** (n + 1)) / p1) - (((a * x + b) ** (n + 2)) / p2)
    return "Integral Parsial", soal, hasil_tak_tentu, langkah, f, F


def hitung_tentu(fungsi_F, batas_a, batas_b):
    nilai_Fb = fungsi_F(batas_b)
    nilai_Fa = fungsi_F(batas_a)
    hasil_tentu = nilai_Fb - nilai_Fa
    ringkasan = (
        f"F({batas_b:g}) - F({batas_a:g}) = "
        f"{nilai_Fb:.4f} - {nilai_Fa:.4f} = {hasil_tentu:.4f}"
    )
    catatan_riwayat = f"{hasil_tentu:.4f} (batas {batas_a:g} s/d {batas_b:g})"
    return ringkasan, catatan_riwayat


# Mode CLI hanya jalan jika logic_integral.py dijalankan langsung
if __name__ == "__main__":
    while True:
        print("\n==========================================")
        print("   KALKULATOR INTEGRAL (KASUS E MATDAS)   ")
        print("==========================================")
        print("1. Integral Dasar Polinomial")
        print("2. Integral Substitusi 1: ∫ (ax + b)^n dx")
        print("3. Integral Substitusi 2: ∫ x(ax² + b)^n dx")
        print("4. Integral Parsial     : ∫ x(ax + b)^n dx")
        print("5. Lihat Riwayat Perhitungan (Baca File)")
        print("0. Keluar")

        pilihan = input("Pilih menu (0-5): ")
        if pilihan == "0":
            print("Program selesai. Terima kasih!")
            break
        if pilihan == "5":
            print("\n--- RIWAYAT PERHITUNGAN ---")
            print(baca_riwayat())
            continue

        try:
            if pilihan == "1":
                p = float(input("Masukkan koefisien p (x²): "))
                q = float(input("Masukkan koefisien q (x) : "))
                r = float(input("Masukkan konstanta r   : "))
                jenis, soal, hasil_tt, langkah, f, F = hitung_polinomial(p, q, r)
            elif pilihan == "2":
                a = float(input("Masukkan nilai a: "))
                b = float(input("Masukkan nilai b: "))
                n = float(input("Masukkan pangkat n: "))
                jenis, soal, hasil_tt, langkah, f, F = hitung_substitusi_1(a, b, n)
            elif pilihan == "3":
                a = float(input("Masukkan nilai a: "))
                b = float(input("Masukkan nilai b: "))
                n = float(input("Masukkan pangkat n: "))
                jenis, soal, hasil_tt, langkah, f, F = hitung_substitusi_2(a, b, n)
            elif pilihan == "4":
                a = float(input("Masukkan nilai a: "))
                b = float(input("Masukkan nilai b: "))
                n = float(input("Masukkan pangkat n: "))
                jenis, soal, hasil_tt, langkah, f, F = hitung_parsial(a, b, n)
            else:
                print("Pilihan tidak valid!")
                continue
        except ValueError as err:
            print("ERROR:", err)
            continue

        print(f"\nSoal: {soal}\n{langkah}")
        print("\n--- TABEL VERIFIKASI TURUNAN (x = 0, 1, 2) ---")
        print(verifikasi_turunan_teks(F, f))

        tanya = input("\nApakah ingin menghitung integral tentu? (y/n): ").lower()
        if tanya == "y":
            batas_a = float(input("Masukkan batas bawah (a): "))
            batas_b = float(input("Masukkan batas atas  (b): "))
            ringkasan, catatan = hitung_tentu(F, batas_a, batas_b)
            print(f"\n--- HASIL INTEGRAL TENTU ---\n{ringkasan}")
            simpan_riwayat(jenis, soal, hasil_tt, catatan)
        else:
            simpan_riwayat(jenis, soal, hasil_tt, "Tak Tentu")