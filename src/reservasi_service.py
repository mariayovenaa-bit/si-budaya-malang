
"""Modul layanan bisnis pemesanan tiket SI-Budaya Malang."""

from src.kuota_repo import KuotaRepository


class ReservasiService:
    """Menangani logika bisnis reservasi dengan integrasi repositori."""

    def __init__(self, repository: KuotaRepository) -> None:
        self.repository = repository

    def buat_reservasi(self, id_event: str, jumlah: int) -> dict[str, str | int]:
        """Memvalidasi kuota dan memproses pemesanan tiket."""
        if not isinstance(id_event, str) or not id_event.strip():
            raise ValueError("ID event wajib diisi.")

        if (
            isinstance(jumlah, bool)
            or not isinstance(jumlah, int)
            or jumlah < 1
        ):
            raise ValueError("Jumlah tiket minimal 1.")

        self.repository.kurangi_kuota(id_event.strip(), jumlah)
        sisa_terbaru = self.repository.cek_sisa_kuota(id_event.strip())

        return {
            "status": "TERKONFIRMASI",
            "id_event": id_event.strip(),
            "jumlah_dipesan": jumlah,
            "sisa_kuota": sisa_terbaru,
        }
