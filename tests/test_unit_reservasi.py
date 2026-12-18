
"""Pengujian unit untuk KuotaRepository dan ReservasiService."""

import sqlite3

import pytest

from src.kuota_repo import KuotaRepository
from src.reservasi_service import ReservasiService


@pytest.fixture
def setup_reservasi():
    conn = sqlite3.connect(":memory:")
    repo = KuotaRepository(conn)
    repo.inisialisasi_tabel()
    repo.tambah_event("EVT-UNIT-01", 10)

    service = ReservasiService(repo)

    yield repo, service

    conn.close()


def test_inisialisasi_tabel(setup_reservasi):
    repo, _ = setup_reservasi
    assert repo.cek_sisa_kuota("EVT-UNIT-01") == 10


def test_tambah_event(setup_reservasi):
    repo, _ = setup_reservasi
    repo.tambah_event("EVT-UNIT-02", 15)
    assert repo.cek_sisa_kuota("EVT-UNIT-02") == 15


def test_cek_event_tidak_ditemukan(setup_reservasi):
    repo, _ = setup_reservasi

    with pytest.raises(ValueError, match="ID event tidak ditemukan"):
        repo.cek_sisa_kuota("EVT-ASING")


def test_kurangi_kuota(setup_reservasi):
    repo, _ = setup_reservasi
    repo.kurangi_kuota("EVT-UNIT-01", 3)
    assert repo.cek_sisa_kuota("EVT-UNIT-01") == 7


@pytest.mark.parametrize("jumlah", [0, -1, 11])
def test_kurangi_kuota_tidak_valid(setup_reservasi, jumlah):
    repo, _ = setup_reservasi

    with pytest.raises(ValueError):
        repo.kurangi_kuota("EVT-UNIT-01", jumlah)


def test_reservasi_berhasil(setup_reservasi):
    repo, service = setup_reservasi
    hasil = service.buat_reservasi("EVT-UNIT-01", 4)

    assert hasil["status"] == "TERKONFIRMASI"
    assert hasil["jumlah_dipesan"] == 4
    assert hasil["sisa_kuota"] == 6


@pytest.mark.parametrize("id_event", ["", "   ", None, 123])
def test_validasi_id_event(setup_reservasi, id_event):
    _, service = setup_reservasi

    with pytest.raises(ValueError, match="ID event wajib diisi"):
        service.buat_reservasi(id_event, 1)


@pytest.mark.parametrize("jumlah", [0, -1, 1.5, True, "2"])
def test_validasi_jumlah_tiket(setup_reservasi, jumlah):
    _, service = setup_reservasi

    with pytest.raises(ValueError, match="Jumlah tiket minimal 1"):
        service.buat_reservasi("EVT-UNIT-01", jumlah)
