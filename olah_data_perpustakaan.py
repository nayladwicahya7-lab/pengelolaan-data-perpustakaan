"""Pengolahan Data Peminjaman Perpustakaan: hapus duplikat, masking PII, ringkasan tabular."""

import csv
from collections import defaultdict
from pathlib import Path


def baca_dan_filter_duplikat(path_csv: Path) -> tuple[list[dict], int]:
    """Baca CSV, buang baris dengan id_pinjam yang sudah pernah muncul."""
    id_tercatat, data_bersih, duplikat = set(), [], 0
    try:
        with path_csv.open("r", encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                id_pinjam = row["id_pinjam"].strip()
                if id_pinjam in id_tercatat:
                    duplikat += 1
                    continue
                id_tercatat.add(id_pinjam)
                data_bersih.append(row)
    except FileNotFoundError:
        print(f"[ERROR] File tidak ditemukan: {path_csv}")
    return data_bersih, duplikat


def samarkan(teks: str, awal: int = 4, akhir: int = 3) -> str:
    """Samarkan bagian tengah data sensitif (NIK / No. HP)."""
    teks = teks.strip()
    if len(teks) <= awal + akhir:
        return "*" * len(teks)
    return teks[:awal] + "*" * (len(teks) - awal - akhir) + teks[-akhir:]


def simpan_laporan_publik(data: list[dict], path_out: Path) -> None:
    """Tulis laporan publik: nama dihapus, NIK & No. HP disamarkan."""
    kolom = ["id_pinjam", "tanggal", "nik_masked", "hp_masked",
             "kategori_buku", "status", "denda"]
    baris = [{
        "id_pinjam": r["id_pinjam"].strip(),
        "tanggal": r["tanggal"].strip(),
        "nik_masked": samarkan(r["nik_anggota"]),
        "hp_masked": samarkan(r["no_hp"]),
        "kategori_buku": r["kategori_buku"].strip(),
        "status": r["status"].strip(),
        "denda": r["denda"].strip(),
    } for r in data]
    with path_out.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=kolom)
        writer.writeheader()
        writer.writerows(baris)


def cetak_ringkasan(data: list[dict]) -> None:
    """Tampilkan tabel ringkasan per kategori buku."""
    jumlah, denda = defaultdict(int), defaultdict(int)
    for r in data:
        jumlah[r["kategori_buku"]] += 1
        denda[r["kategori_buku"]] += int(r["denda"])

    print(f"\n{'Kategori Buku':<16}{'Jumlah Pinjam':>15}{'Total Denda (Rp)':>20}")
    print("-" * 51)
    for k in sorted(jumlah, key=jumlah.get, reverse=True):
        print(f"{k:<16}{jumlah[k]:>15}{denda[k]:>20,}")
    print("-" * 51)
    print(f"{'TOTAL':<16}{sum(jumlah.values()):>15}{sum(denda.values()):>20,}")


def main() -> None:
    folder = Path(__file__).parent
    data, duplikat = baca_dan_filter_duplikat(folder / "data_perpustakaan_mentah.csv")
    print(f"Data unik: {len(data)} | Duplikat dibuang: {duplikat}")
    simpan_laporan_publik(data, folder / "laporan_perpustakaan_publik.csv")
    print("Laporan publik tersimpan: laporan_perpustakaan_publik.csv")
    cetak_ringkasan(data)


if __name__ == "__main__":
    main()