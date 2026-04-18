# -*- coding: utf-8 -*-
"""
============================================================
  SISTEM RUTE OPTIMAL MOBIL HIS
  (Travelling Salesman Problem - Generate and Test)
  Studi Kasus : Mobil HIS Mengantarkan Penumpang
  Referensi   : Konsep Kecerdasan Buatan - Teknik Dasar Pencarian
============================================================

Deskripsi:
  Mobil HIS adalah layanan antar-jemput yang harus mengunjungi
  semua lokasi tujuan penumpang TEPAT SATU KALI, lalu kembali
  ke pool/garasi awal dengan rute TERPENDEK agar hemat BBM & waktu.

Algoritma Generate-and-Test:
  1. Bangkitkan semua kemungkinan urutan rute antar lokasi
  2. Hitung total jarak setiap rute, simpan yang terpendek
  3. Ulangi sampai semua kombinasi rute habis diperiksa

Output: Tabel kombinasi rute Mobil HIS (format Tabel 2.1 buku referensi)
"""

import itertools
import os
import sys

# Paksa output UTF-8 di Windows
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from typing import Dict, List, Tuple, Optional


# ─────────────────────────────────────────────────
#  Konstanta warna terminal (ANSI)
# ─────────────────────────────────────────────────
class Color:
    RESET   = "\033[0m"
    BOLD    = "\033[1m"
    CYAN    = "\033[96m"
    GREEN   = "\033[92m"
    YELLOW  = "\033[93m"
    RED     = "\033[91m"
    BLUE    = "\033[94m"
    MAGENTA = "\033[95m"
    WHITE   = "\033[97m"
    GRAY    = "\033[90m"
    BG_DARK = "\033[40m"

def supports_color() -> bool:
    """Periksa apakah terminal mendukung warna ANSI."""
    return hasattr(sys.stdout, 'isatty') and sys.stdout.isatty()

USE_COLOR = supports_color()

def c(text: str, color: str) -> str:
    """Terapkan warna jika terminal mendukung."""
    return f"{color}{text}{Color.RESET}" if USE_COLOR else text


# ─────────────────────────────────────────────────
#  Fungsi Kalkulasi Jarak
# ─────────────────────────────────────────────────
def hitung_panjang_lintasan(
    lintasan: Tuple[str, ...],
    jarak: Dict[Tuple[str, str], float],
    kembali_ke_awal: bool = True
) -> Optional[float]:
    """
    Hitung total panjang lintasan TSP.

    Args:
        lintasan     : Tuple urutan kota yang dikunjungi
        jarak        : Dict pasangan kota → jarak
        kembali_ke_awal: Apakah sales harus kembali ke kota awal

    Returns:
        Total panjang lintasan, atau None jika ada edge yang tidak ada
    """
    total = 0.0
    kota_list = list(lintasan)

    if kembali_ke_awal:
        kota_list.append(lintasan[0])  # kembali ke awal

    for i in range(len(kota_list) - 1):
        kota_a = kota_list[i]
        kota_b = kota_list[i + 1]

        # Cek kedua arah (graf tidak berarah)
        if (kota_a, kota_b) in jarak:
            total += jarak[(kota_a, kota_b)]
        elif (kota_b, kota_a) in jarak:
            total += jarak[(kota_b, kota_a)]
        else:
            return None  # Edge tidak ada

    return total


# ─────────────────────────────────────────────────
#  Algoritma Generate and Test
# ─────────────────────────────────────────────────
def generate_and_test(
    kota_list: List[str],
    jarak: Dict[Tuple[str, str], float],
    kembali_ke_awal: bool = True
) -> Tuple[List[dict], Optional[Tuple[str, ...]], Optional[float]]:
    """
    Jalankan algoritma Generate-and-Test untuk TSP.

    Prinsip: Gabungan depth first dan breadth first search.
    - Generate: Bangkitkan semua kemungkinan lintasan (permutasi)
    - Test: Bandingkan panjang lintasan, simpan yang terpendek

    Args:
        kota_list      : Daftar nama kota
        jarak          : Dict jarak antar kota
        kembali_ke_awal: Apakah perjalanan harus kembali ke awal

    Returns:
        (tabel_hasil, lintasan_terbaik, panjang_terbaik)
    """
    # Kota pertama sebagai titik awal (fix untuk mengurangi duplikasi simetri)
    kota_awal = kota_list[0]
    kota_lainnya = kota_list[1:]

    # Generate semua permutasi kota selain kota awal
    semua_permutasi = list(itertools.permutations(kota_lainnya))

    tabel_hasil = []
    lintasan_terbaik = None
    panjang_terbaik = float('inf')

    for no, perm in enumerate(semua_permutasi, start=1):
        # Bentuk lintasan lengkap (mulai dari kota awal)
        lintasan = (kota_awal,) + perm

        # Hitung panjang lintasan
        panjang = hitung_panjang_lintasan(lintasan, jarak, kembali_ke_awal)

        if panjang is None:
            # Lintasan tidak valid (ada edge yang tidak tersambung)
            tabel_hasil.append({
                "no"              : no,
                "lintasan"        : lintasan,
                "panjang"         : None,
                "lintasan_dipilih": lintasan_terbaik,
                "panjang_dipilih" : panjang_terbaik if lintasan_terbaik else None,
                "is_update"       : False,
                "valid"           : False,
            })
            continue

        # TEST: Apakah lintasan ini lebih baik dari yang sebelumnya?
        is_update = False
        if panjang < panjang_terbaik:
            lintasan_terbaik = lintasan
            panjang_terbaik = panjang
            is_update = True

        tabel_hasil.append({
            "no"              : no,
            "lintasan"        : lintasan,
            "panjang"         : panjang,
            "lintasan_dipilih": lintasan_terbaik,
            "panjang_dipilih" : panjang_terbaik,
            "is_update"       : is_update,
            "valid"           : True,
        })

    return tabel_hasil, lintasan_terbaik, panjang_terbaik


# ─────────────────────────────────────────────────
#  Tampilan Output
# ─────────────────────────────────────────────────
def format_lintasan(lintasan: Tuple[str, ...], kembali_ke_awal: bool = True) -> str:
    """Format lintasan menjadi string yang mudah dibaca."""
    nama = [k.upper() for k in lintasan]
    if kembali_ke_awal:
        nama.append(lintasan[0].upper())
    return "-".join(nama)


def cetak_header():
    """Cetak header program."""
    lebar = 70
    print()
    print(c("=" * lebar, Color.CYAN))
    print(c(f"{'SISTEM RUTE OPTIMAL MOBIL HIS':^{lebar}}", Color.BOLD + Color.CYAN))
    print(c(f"{'Antar Penumpang - Metode: Generate and Test':^{lebar}}", Color.CYAN))
    print(c(f"{'Studi Kasus Kecerdasan Buatan':^{lebar}}", Color.GRAY))
    print(c("=" * lebar, Color.CYAN))
    print()


def cetak_tabel(
    tabel_hasil: List[dict],
    kembali_ke_awal: bool = True,
    tampilkan_semua: bool = True
):
    """
    Cetak tabel kombinasi lintasan seperti Tabel 2.1 di buku.

    Format:
    | No | Lintasan | Panjang | Lintasan Dipilih | Panjang Dipilih |
    """
    # Tentukan lebar kolom
    col_no     = 6
    col_lin    = 24
    col_pan    = 10
    col_dipil  = 28
    col_terpan = 10

    sep = c("|", Color.GRAY)

    def baris_pemisah(char="-", corner="+"):
        parts = [
            corner + char * (col_no + 2),
            corner + char * (col_lin + 2),
            corner + char * (col_pan + 2),
            corner + char * (col_dipil + 2),
            corner + char * (col_terpan + 2) + corner,
        ]
        return c("".join(parts), Color.GRAY)

    # Header tabel
    print(c("\n[TABEL] KOMBINASI LINTASAN", Color.BOLD + Color.YELLOW))
    print(baris_pemisah("═", "╔").replace("╔─", "╔═").replace("─╔", "═╔").replace("-", "═"))

    header = (
        f"{sep} {'No':^{col_no}} "
        f"{sep} {'Lintasan':^{col_lin}} "
        f"{sep} {'Panjang':^{col_pan}} "
        f"{sep} {'Lintasan yang Dipilih':^{col_dipil}} "
        f"{sep} {'Panjang':^{col_terpan}} {sep}"
    )
    print(c(header, Color.BOLD + Color.WHITE))
    print(baris_pemisah())

    for baris in tabel_hasil:
        no    = baris["no"]
        valid = baris["valid"]

        if valid:
            lin_str  = format_lintasan(baris["lintasan"], kembali_ke_awal)
            pan_str  = f"{baris['panjang']:.1f}" if baris["panjang"] is not None else "-"

            if baris["lintasan_dipilih"]:
                ldip_str = format_lintasan(baris["lintasan_dipilih"], kembali_ke_awal)
                pdip_str = f"{baris['panjang_dipilih']:.1f}"
            else:
                ldip_str = "-"
                pdip_str = "-"
        else:
            lin_str  = format_lintasan(baris["lintasan"], kembali_ke_awal)
            pan_str  = "N/A"
            ldip_str = format_lintasan(baris["lintasan_dipilih"], kembali_ke_awal) if baris["lintasan_dipilih"] else "-"
            pdip_str = f"{baris['panjang_dipilih']:.1f}" if baris["panjang_dipilih"] else "-"

        # Warna baris
        if baris.get("is_update"):
            warna_baris = Color.GREEN  # Lintasan baru terbaik
        elif not valid:
            warna_baris = Color.RED    # Lintasan tidak valid
        else:
            warna_baris = Color.WHITE

        baris_str = (
            f"{sep} {str(no):^{col_no}} "
            f"{sep} {lin_str:^{col_lin}} "
            f"{sep} {pan_str:^{col_pan}} "
            f"{sep} {ldip_str:^{col_dipil}} "
            f"{sep} {pdip_str:^{col_terpan}} {sep}"
        )
        print(c(baris_str, warna_baris))

    print(baris_pemisah("═", "╚").replace("╚─", "╚═").replace("─╚", "═╚").replace("-", "═"))

    # Keterangan warna
    print()
    if USE_COLOR:
        print(c("  [+] Hijau", Color.GREEN) + " = Lintasan baru yang lebih pendek ditemukan")
        print(c("  [-] Merah", Color.RED)   + " = Lintasan tidak valid (edge tidak tersambung)")
        print(c("  [ ] Putih", Color.WHITE)  + " = Lintasan valid tapi bukan yang terpendek")


def cetak_hasil_akhir(
    lintasan_terbaik: Optional[Tuple[str, ...]],
    panjang_terbaik: Optional[float],
    kembali_ke_awal: bool,
    total_pencarian: int
):
    """Cetak ringkasan hasil akhir perjalanan Mobil HIS."""
    print()
    print(c("=" * 60, Color.CYAN))
    print(c(f"{'HASIL AKHIR - RUTE OPTIMAL MOBIL HIS':^60}", Color.BOLD + Color.CYAN))
    print(c("=" * 60, Color.CYAN))

    if lintasan_terbaik:
        lin_str = format_lintasan(lintasan_terbaik, kembali_ke_awal)
        print(c(f"\n  [TERBAIK] Rute Terpendek Mobil HIS : {lin_str}", Color.BOLD + Color.GREEN))
        print(c(f"  [JARAK]   Total Jarak Tempuh       : {panjang_terbaik:.1f} km", Color.GREEN))
    else:
        print(c("\n  [!] Tidak ditemukan rute yang valid untuk Mobil HIS!", Color.RED))

    print(c(f"\n  [>] Total Rute yang Diuji    : {total_pencarian} kombinasi", Color.YELLOW))
    print(c(f"  [>] Total Permutasi          : (n-1)! di mana n = jumlah lokasi", Color.YELLOW))
    print()
    print(c("  [*] Kesimpulan:", Color.BOLD + Color.CYAN))
    print(c(f"     Rute optimal Mobil HIS untuk mengantarkan semua penumpang", Color.WHITE))
    if lintasan_terbaik:
        print(c(f"     adalah {lin_str}", Color.BOLD + Color.WHITE))
        print(c(f"     dengan total jarak = {panjang_terbaik:.1f} km (paling hemat BBM!)", Color.WHITE))
    print()


# ─────────────────────────────────────────────────
#  Input dari Pengguna
# ─────────────────────────────────────────────────
def input_kota() -> List[str]:
    """Input daftar lokasi tujuan penumpang Mobil HIS."""
    print(c("\n[INPUT] LOKASI TUJUAN PENUMPANG", Color.BOLD + Color.YELLOW))
    print(c("-" * 40, Color.GRAY))
    print("Masukkan nama lokasi yang akan dikunjungi Mobil HIS.")
    print(c("Contoh default (6 lokasi): a b c d e f", Color.GRAY))
    print(c("(Tekan Enter untuk pakai data default 6 lokasi)", Color.GRAY))
    print()

    while True:
        inp = input(c("  Masukkan nama lokasi (pisah spasi) : ", Color.CYAN)).strip()

        if not inp:
            # Gunakan default 6 lokasi a-f
            kota_list = ['a', 'b', 'c', 'd', 'e', 'f']
            print(c(f"  → Menggunakan default 6 lokasi Mobil HIS: {kota_list}", Color.GRAY))
            return kota_list

        kota_list = [k.strip().lower() for k in inp.split() if k.strip()]

        if len(kota_list) < 2:
            print(c("  [!] Minimal 2 lokasi! Coba lagi.", Color.RED))
            continue

        if len(set(kota_list)) != len(kota_list):
            print(c("  [!] Nama lokasi tidak boleh duplikat! Coba lagi.", Color.RED))
            continue

        # Peringatan jika terlalu banyak lokasi
        import math
        jumlah_perm = math.factorial(len(kota_list) - 1)
        if jumlah_perm > 40320:  # > 9!
            print(c(f"  [!] Peringatan: {len(kota_list)} lokasi menghasilkan {jumlah_perm:,} kombinasi rute.", Color.YELLOW))
            konfirmasi = input(c("     Lanjutkan? (y/n) : ", Color.YELLOW)).strip().lower()
            if konfirmasi != 'y':
                continue

        return kota_list


def input_jarak(kota_list: List[str]) -> Dict[Tuple[str, str], float]:
    """Input jarak antar lokasi tujuan Mobil HIS."""
    n = len(kota_list)
    print(c(f"\n[INPUT] JARAK ANTAR LOKASI ({n} lokasi)", Color.BOLD + Color.YELLOW))
    print(c("-" * 50, Color.GRAY))
    print(c("  Jarak dalam satuan kilometer (km)", Color.GRAY))

    # Pilihan mode input
    print("\nPilih mode input jarak antar lokasi:")
    print(c("  1. Manual per ruas jalan (pasangan lokasi)", Color.WHITE))
    print(c("  2. Matriks lengkap (input semua pasangan lokasi)", Color.WHITE))
    print(c("  3. Gunakan data default 6 lokasi Mobil HIS", Color.WHITE))
    print()

    while True:
        mode = input(c("  Pilih mode (1/2/3) [default=3]: ", Color.CYAN)).strip()
        if mode in ('', '3'):
            return get_jarak_default(kota_list)
        elif mode == '1':
            return input_jarak_manual(kota_list)
        elif mode == '2':
            return input_jarak_matriks(kota_list)
        else:
            print(c("  ⚠  Pilihan tidak valid!", Color.RED))


def get_jarak_default(kota_list: List[str]) -> Dict[Tuple[str, str], float]:
    """
    Jarak default untuk 6 lokasi Mobil HIS (a, b, c, d, e, f).
    Jarak dalam satuan kilometer (km).
    """
    # Data jarak antar lokasi default Mobil HIS
    default_6lokasi = {
        ('a','b'): 2, ('a','c'): 4, ('a','d'): 1,
        ('a','e'): 3, ('a','f'): 5,
        ('b','c'): 3, ('b','d'): 4, ('b','e'): 2,
        ('b','f'): 1,
        ('c','d'): 3, ('c','e'): 5, ('c','f'): 2,
        ('d','e'): 1, ('d','f'): 4,
        ('e','f'): 3,
    }

    # Sesuaikan dengan lokasi yang diberikan
    if kota_list == ['a', 'b', 'c', 'd', 'e', 'f'] or len(kota_list) == 6:
        kota_map = {lk: kota_list[i] for i, lk in enumerate(['a','b','c','d','e','f'])}
        jarak = {}
        for (k1, k2), val in default_6lokasi.items():
            nk1 = kota_map.get(k1, k1)
            nk2 = kota_map.get(k2, k2)
            if nk1 in kota_list and nk2 in kota_list:
                jarak[(nk1, nk2)] = val
    else:
        # Lokasi jumlah berbeda → generate jarak acak konsisten
        import random
        random.seed(42)
        jarak = {}
        for i in range(len(kota_list)):
            for j in range(i+1, len(kota_list)):
                jarak[(kota_list[i], kota_list[j])] = random.randint(1, 10)

    print(c(f"\n  [OK] Menggunakan data jarak default lokasi Mobil HIS:", Color.GREEN))
    cetak_matriks_jarak(kota_list, jarak)
    return jarak


def input_jarak_manual(kota_list: List[str]) -> Dict[Tuple[str, str], float]:
    """Input jarak antar lokasi Mobil HIS secara manual per ruas jalan."""
    jarak = {}
    n = len(kota_list)

    print("\n  Masukkan jarak (km) untuk setiap ruas jalan antar lokasi.")
    print(c("  Tekan Enter untuk melewati (tidak ada jalan langsung).", Color.GRAY))
    print()

    for i in range(n):
        for j in range(i+1, n):
            k1, k2 = kota_list[i], kota_list[j]
            while True:
                inp = input(c(f"  Jarak {k1.upper()} → {k2.upper()} (km) : ", Color.CYAN)).strip()
                if inp == '':
                    break  # Tidak ada jalan langsung
                try:
                    val = float(inp)
                    if val < 0:
                        print(c("  [!] Jarak tidak boleh negatif!", Color.RED))
                        continue
                    jarak[(k1, k2)] = val
                    break
                except ValueError:
                    print(c("  [!] Masukkan angka yang valid!", Color.RED))

    cetak_matriks_jarak(kota_list, jarak)
    return jarak


def input_jarak_matriks(kota_list: List[str]) -> Dict[Tuple[str, str], float]:
    """Input jarak dalam format matriks."""
    n = len(kota_list)
    jarak = {}

    print(f"\n  Masukkan matriks jarak {n}x{n}.")
    print(c(f"  (Hanya bagian segitiga atas yang diperlukan)", Color.GRAY))
    print(c(f"  Ketik 0 atau kosong = tidak ada edge", Color.GRAY))
    print()

    # Cetak header kolom
    header = "      " + "  ".join(f"{k.upper():>4}" for k in kota_list)
    print(c(header, Color.BOLD))

    for i in range(n):
        row_vals = []
        print(c(f"  {kota_list[i].upper()} |", Color.BOLD), end="")
        for j in range(n):
            if j <= i:
                print(f"{'  -':>5}", end="")
            else:
                while True:
                    try:
                        inp = input(c(f"  [{kota_list[i].upper()}-{kota_list[j].upper()}]: ", Color.CYAN)).strip()
                        val = float(inp) if inp else 0.0
                        if val < 0:
                            print(c("  [!] Jarak tidak boleh negatif!", Color.RED))
                            continue
                        if val > 0:
                            jarak[(kota_list[i], kota_list[j])] = val
                        break
                    except ValueError:
                        print(c("  [!] Masukkan angka yang valid!", Color.RED))

    cetak_matriks_jarak(kota_list, jarak)
    return jarak


def cetak_matriks_jarak(kota_list: List[str], jarak: Dict[Tuple[str, str], float]):
    """Tampilkan matriks jarak antar lokasi Mobil HIS dalam bentuk tabel."""
    n = len(kota_list)
    print(c("\n  [MATRIKS] Jarak Antar Lokasi (km):", Color.BOLD + Color.YELLOW))

    # Header
    lebar_sel = 6
    header = "       " + "".join(f"{k.upper():^{lebar_sel}}" for k in kota_list)
    print(c(header, Color.BOLD + Color.WHITE))
    print(c("       " + "-" * (n * lebar_sel), Color.GRAY))

    for i, k1 in enumerate(kota_list):
        baris = c(f"  {k1.upper():>3} | ", Color.BOLD + Color.WHITE)
        for j, k2 in enumerate(kota_list):
            if i == j:
                baris += c(f"{'0':^{lebar_sel}}", Color.GRAY)
            else:
                key = (k1, k2) if (k1, k2) in jarak else (k2, k1) if (k2, k1) in jarak else None
                if key:
                    val = jarak[key]
                    baris += c(f"{val:^{lebar_sel}.0f}", Color.CYAN)
                else:
                    baris += c(f"{'∞':^{lebar_sel}}", Color.RED)
        print(baris)
    print()


def input_opsi() -> dict:
    """Input opsi konfigurasi perjalanan Mobil HIS."""
    print(c("\n[CONFIG] KONFIGURASI PERJALANAN", Color.BOLD + Color.YELLOW))
    print(c("-" * 40, Color.GRAY))

    # Kembali ke pool/garasi?
    while True:
        inp = input(c("  Mobil HIS harus kembali ke lokasi awal/pool? (y/n) [default=y]: ", Color.CYAN)).strip().lower()
        if inp in ('', 'y', 'yes'):
            kembali = True
            break
        elif inp in ('n', 'no'):
            kembali = False
            break
        print(c("  [!] Masukkan y atau n!", Color.RED))

    # Tampilkan semua rute?
    while True:
        inp = input(c("  Tampilkan semua kombinasi rute di tabel? (y/n) [default=y]: ", Color.CYAN)).strip().lower()
        if inp in ('', 'y', 'yes'):
            tampilkan_semua = True
            break
        elif inp in ('n', 'no'):
            tampilkan_semua = False
            break
        print(c("  [!] Masukkan y atau n!", Color.RED))

    return {
        "kembali_ke_awal" : kembali,
        "tampilkan_semua" : tampilkan_semua,
    }


# ─────────────────────────────────────────────────
#  Simpan Output ke File
# ─────────────────────────────────────────────────
def simpan_ke_file(
    kota_list: List[str],
    jarak: Dict[Tuple[str, str], float],
    tabel_hasil: List[dict],
    lintasan_terbaik: Optional[Tuple[str, ...]],
    panjang_terbaik: Optional[float],
    kembali_ke_awal: bool
):
    """Simpan hasil perjalanan Mobil HIS ke file teks."""
    nama_file = "hasil_tsp.txt"
    try:
        with open(nama_file, 'w', encoding='utf-8') as f:
            f.write("=" * 65 + "\n")
            f.write(f"{'SISTEM RUTE OPTIMAL MOBIL HIS':^65}\n")
            f.write(f"{'Antar Penumpang - Metode: Generate and Test':^65}\n")
            f.write("=" * 65 + "\n\n")

            f.write(f"Lokasi Tujuan : {', '.join(k.upper() for k in kota_list)}\n")
            f.write(f"Jumlah Lokasi : {len(kota_list)}\n")
            f.write(f"Kembali ke Pool/Garasi: {'Ya' if kembali_ke_awal else 'Tidak'}\n\n")

            f.write("MATRIKS JARAK:\n")
            f.write("-" * 40 + "\n")
            n = len(kota_list)
            header = "      " + "".join(f"{k.upper():^6}" for k in kota_list)
            f.write(header + "\n")
            for k1 in kota_list:
                baris = f"{k1.upper():>5} |"
                for k2 in kota_list:
                    if k1 == k2:
                        baris += f"{'0':^6}"
                    else:
                        key = (k1, k2) if (k1, k2) in jarak else (k2, k1) if (k2, k1) in jarak else None
                        baris += f"{jarak[key]:^6.0f}" if key else f"{'∞':^6}"
                f.write(baris + "\n")
            f.write("\n")

            f.write("TABEL KOMBINASI RUTE MOBIL HIS:\n")
            f.write("-" * 65 + "\n")
            f.write(f"{'No':^5} | {'Rute Perjalanan':^20} | {'Jarak(km)':^9} | {'Rute Dipilih':^20} | {'Jarak':^8}\n")
            f.write("-" * 65 + "\n")

            for baris in tabel_hasil:
                no = baris["no"]
                lin = format_lintasan(baris["lintasan"], kembali_ke_awal)
                pan = f"{baris['panjang']:.1f}" if baris["panjang"] is not None else "N/A"

                if baris["lintasan_dipilih"]:
                    ldip = format_lintasan(baris["lintasan_dipilih"], kembali_ke_awal)
                    pdip = f"{baris['panjang_dipilih']:.1f}"
                else:
                    ldip = "-"
                    pdip = "-"

                f.write(f"{str(no):^5} | {lin:^20} | {pan:^9} | {ldip:^20} | {pdip:^8}\n")

            f.write("-" * 65 + "\n\n")

            f.write("HASIL AKHIR - RUTE OPTIMAL MOBIL HIS:\n")
            f.write("=" * 65 + "\n")
            if lintasan_terbaik:
                f.write(f"Rute Terpendek     : {format_lintasan(lintasan_terbaik, kembali_ke_awal)}\n")
                f.write(f"Total Jarak Tempuh : {panjang_terbaik:.1f} km\n")
            else:
                f.write("Tidak ditemukan rute yang valid untuk Mobil HIS!\n")
            f.write(f"Total Rute Diuji   : {len(tabel_hasil)} kombinasi\n")

        print(c(f"  [OK] Hasil disimpan ke: {os.path.abspath(nama_file)}", Color.GREEN))

    except Exception as e:
        print(c(f"\n  [!] Gagal menyimpan file: {e}", Color.RED))


# ─────────────────────────────────────────────────
#  Main Program
# ─────────────────────────────────────────────────
def main():
    """Fungsi utama Sistem Rute Optimal Mobil HIS - Generate and Test."""
    # Aktifkan ANSI di Windows
    if sys.platform == 'win32':
        os.system('color')

    cetak_header()

    # ── Latar Belakang & Teori ──
    print(c("[*] LATAR BELAKANG:", Color.BOLD + Color.YELLOW))
    print(c("-" * 50, Color.GRAY))
    print(c("  Mobil HIS adalah layanan antar-jemput penumpang yang", Color.WHITE))
    print(c("  harus mengunjungi semua lokasi tujuan TEPAT SATU KALI", Color.WHITE))
    print(c("  lalu kembali ke pool/garasi awal.", Color.WHITE))
    print(c("  Tujuannya: cari rute TERPENDEK agar hemat BBM & waktu!", Color.GREEN))
    print()
    print(c("[*] METODE: GENERATE-AND-TEST", Color.BOLD + Color.YELLOW))
    print(c("-" * 50, Color.GRAY))
    print(c("  Algoritma Generate-and-Test merupakan gabungan antara", Color.WHITE))
    print(c("  teknik pencarian depth first dan breadth first.", Color.WHITE))
    print()
    print(c("  Cara kerja:", Color.BOLD))
    print(c("  1. Generate : Bangkitkan semua kemungkinan urutan rute", Color.WHITE))
    print(c("  2. Test     : Hitung jarak tiap rute, simpan yang terpendek", Color.WHITE))
    print(c("  3. Ulangi sampai semua kombinasi rute habis diperiksa", Color.WHITE))
    print(c("  [v] Jika rute baru lebih pendek → update rute terbaik", Color.GRAY))
    print()

    # ── Input dari Pengguna ──
    kota_list = input_kota()
    jarak     = input_jarak(kota_list)
    opsi      = input_opsi()

    kembali_ke_awal = opsi["kembali_ke_awal"]
    tampilkan_semua = opsi["tampilkan_semua"]

    import math
    n_perm = math.factorial(len(kota_list) - 1)
    print(c(f"\n  [#] Total kombinasi rute yang akan diuji: {n_perm:,} ({len(kota_list)-1}!)", Color.YELLOW))
    print(c(f"  [...] Mobil HIS sedang mencari rute terpendek...", Color.CYAN))

    # ── Jalankan Algoritma ──
    tabel_hasil, lintasan_terbaik, panjang_terbaik = generate_and_test(
        kota_list, jarak, kembali_ke_awal
    )

    # ── Tampilkan Hasil ──
    if tampilkan_semua:
        cetak_tabel(tabel_hasil, kembali_ke_awal, tampilkan_semua)
    else:
        filtered = [b for b in tabel_hasil if b.get("is_update")]
        print(c(f"\n  [i] Menampilkan {len(filtered)} baris (hanya saat rute terbaik diperbarui)", Color.GRAY))
        cetak_tabel(filtered, kembali_ke_awal, tampilkan_semua)

    cetak_hasil_akhir(
        lintasan_terbaik,
        panjang_terbaik if panjang_terbaik != float('inf') else None,
        kembali_ke_awal,
        len(tabel_hasil)
    )

    # ── Simpan ke File? ──
    while True:
        simpan = input(c("  [?] Simpan hasil rute Mobil HIS ke file? (y/n) [default=y]: ", Color.CYAN)).strip().lower()
        if simpan in ('', 'y', 'yes'):
            simpan_ke_file(kota_list, jarak, tabel_hasil, lintasan_terbaik,
                           panjang_terbaik if panjang_terbaik != float('inf') else None,
                           kembali_ke_awal)
            break
        elif simpan in ('n', 'no'):
            break
        print(c("  [!] Masukkan y atau n!", Color.RED))

    # ── Jalankan Lagi? ──
    print()
    while True:
        lagi = input(c("  [?] Coba dengan data lokasi berbeda? (y/n) [default=n]: ", Color.CYAN)).strip().lower()
        if lagi in ('', 'n', 'no'):
            break
        elif lagi in ('y', 'yes'):
            main()
            return
        print(c("  [!] Masukkan y atau n!", Color.RED))

    print()
    print(c("  Terima kasih! Mobil HIS siap berangkat! --", Color.BOLD + Color.CYAN))
    print()


# ─────────────────────────────────────────────────
#  Entry Point
# ─────────────────────────────────────────────────
if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(c("\n\n  Program dihentikan.", Color.YELLOW))
        sys.exit(0)
