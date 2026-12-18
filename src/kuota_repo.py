
"""Modul repositori penyimpanan kuota pertunjukan budaya."""

import sqlite3


class KuotaRepository:
    """Mengelola transaksi basis data SQLite untuk kuota tiket."""

    def __init__(self, conn: sqlite3.Connection) -> None:
        self.conn = conn

    def inisialisasi_tabel(self) -> None:
        """Membuat tabel kuota_event jika belum tersedia."""
        cursor = self.conn.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS kuota_event (
                id_event TEXT PRIMARY KEY,
                sisa_kuota INTEGER NOT NULL
            )
            """
        )
        self.conn.commit()

    def tambah_event(self, id_event: str, kuota_awal: int) -> None:
        """Menambahkan data event budaya baru beserta kuota awal."""
        cursor = self.conn.cursor()
        cursor.execute(
            "INSERT INTO kuota_event (id_event, sisa_kuota) VALUES (?, ?)",
            (id_event, kuota_awal),
        )
        self.conn.commit()

    def cek_sisa_kuota(self, id_event: str) -> int:
        """Mengambil jumlah sisa kuota tiket berdasarkan ID event."""
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT sisa_kuota FROM kuota_event WHERE id_event = ?",
            (id_event,),
        )
        baris = cursor.fetchone()
        if baris is None:
            raise ValueError("ID event tidak ditemukan.")
        return int(baris[0])

    def kurangi_kuota(self, id_event: str, jumlah: int) -> None:
        """Mengurangi sisa kuota tiket di basis data."""
        sisa = self.cek_sisa_kuota(id_event)
        if jumlah <= 0 or jumlah > sisa:
            raise ValueError("Jumlah tiket tidak valid atau kuota habis.")
        cursor = self.conn.cursor()
        cursor.execute(
            "UPDATE kuota_event SET sisa_kuota = ? WHERE id_event = ?",
            (sisa - jumlah, id_event),
        )
        self.conn.commit()
