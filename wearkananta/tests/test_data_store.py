"""Tes logika kas. Jalankan:  python -m unittest discover -s tests -v  (dari folder proyek)"""
import os, sys, tempfile, unittest
from datetime import date

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from data_store import (Store, PUTRA, PUTRI, MASUK, KELUAR, rupiah, compact,
                        parse_uang, nice_max, tgl_indo, rentang_bulan, hash_pin)


class TestKas(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.tmp.name, "kas.json")
        self.s = Store(self.path)

    def tearDown(self):
        self.tmp.cleanup()

    def test_format(self):
        self.assertEqual(rupiah(1500000), "Rp 1.500.000")
        self.assertEqual(rupiah(-2500), "-Rp 2.500")
        self.assertEqual(compact(1500000), "1,5jt")
        self.assertEqual(compact(500000), "500rb")
        self.assertEqual(parse_uang("Rp 12.500"), 12500)
        self.assertEqual(parse_uang(""), 0)
        self.assertEqual(nice_max(0), 100000)
        self.assertEqual(nice_max(730000), 1000000)
        self.assertEqual(tgl_indo("2026-12-21"), "21 Des 2026")

    def test_total_putra_putri(self):
        a = self.s.tambah_santri("Ahmad", PUTRA, 10000)
        b = self.s.tambah_santri("Aisyah", PUTRI, 15000)
        self.s.tambah_tx(PUTRA, MASUK, 10000, "Iuran", santri_id=a["id"])
        self.s.tambah_tx(PUTRI, MASUK, 15000, "Iuran", santri_id=b["id"])
        self.s.tambah_tx(PUTRA, KELUAR, 4000, "Beli spidol")
        self.s.tambah_tx(PUTRI, KELUAR, 5000, "Beli buku")
        self.assertEqual(self.s.ringkasan(PUTRA), {"masuk": 10000, "keluar": 4000, "awal": 0, "saldo": 6000})
        self.assertEqual(self.s.ringkasan(PUTRI), {"masuk": 15000, "keluar": 5000, "awal": 0, "saldo": 10000})
        self.assertEqual(self.s.ringkasan(), {"masuk": 25000, "keluar": 9000, "awal": 0, "saldo": 16000})
        self.assertEqual(self.s.total_bayar(a["id"]), 10000)

    def test_target(self):
        self.s.set_setting(target_putra=40000)
        self.s.tambah_tx(PUTRA, MASUK, 10000)
        self.assertAlmostEqual(self.s.persen_target(PUTRA), 25.0)
        self.assertEqual(self.s.persen_target(PUTRI), 0.0)  # target 0 -> 0, tanpa error

    def test_ubah_hapus(self):
        a = self.s.tambah_santri("Budi", PUTRA, 5000)
        t = self.s.tambah_tx(PUTRA, MASUK, 5000, "x", santri_id=a["id"])
        self.s.ubah_santri(a["id"], "Budi S", PUTRA, 6000)
        self.assertEqual(self.s.tx(t["id"])["santri_nama"], "Budi S")
        self.s.hapus_santri(a["id"])
        self.assertEqual(self.s.tx(t["id"])["santri_nama"], "Budi S")  # riwayat aman
        self.s.ubah_tx(t["id"], PUTRI, KELUAR, 700, "y", "2026-01-02")
        self.assertEqual(self.s.ringkasan(PUTRI)["keluar"], 700)
        self.s.hapus_tx(t["id"])
        self.assertEqual(self.s.ringkasan()["saldo"], 0)

    def test_bulanan_lintas_tahun(self):
        self.s.tambah_tx(PUTRA, MASUK, 100, tanggal="2026-01-10")
        self.s.tambah_tx(PUTRA, MASUK, 50, tanggal="2025-12-05")
        self.s.tambah_tx(PUTRA, MASUK, 999, tanggal="2025-06-05")  # di luar 6 bulan
        r = self.s.bulanan(PUTRA, MASUK, 6, hari_ini=date(2026, 2, 15))
        self.assertEqual([x[0] for x in r], ["Sep", "Okt", "Nov", "Des", "Jan", "Feb"])
        self.assertEqual([x[1] for x in r], [0, 0, 0, 50, 100, 0])

    def test_simpan_muat_cadangan(self):
        self.s.tambah_santri("Citra", PUTRI, 1000)
        self.s.tambah_tx(PUTRI, MASUK, 1000, "ok")
        s2 = Store(self.path)
        self.assertEqual(len(s2.data["santri"]), 1)
        kode = s2.export_json()
        s2.reset()
        self.assertEqual(s2.ringkasan()["masuk"], 0)
        s2.import_json(kode)
        self.assertEqual(s2.ringkasan()["masuk"], 1000)
        with self.assertRaises(Exception):
            s2.import_json("bukan json")
        self.assertIn("TOTAL SELURUHNYA", s2.laporan_teks())

    def test_file_rusak(self):
        with open(self.path, "w") as f:
            f.write("{rusak")
        self.assertEqual(Store(self.path).data["transaksi"], [])

    def test_saldo_awal_dan_periode(self):
        self.s.set_setting(awal_putra=1000, awal_putri=500)
        self.s.tambah_tx(PUTRA, MASUK, 200, tanggal="2026-01-05")
        self.s.tambah_tx(PUTRA, KELUAR, 50, tanggal="2026-02-05")
        self.assertEqual(self.s.ringkasan(PUTRA)["saldo"], 1150)
        self.assertEqual(self.s.ringkasan()["saldo"], 1650)
        r = self.s.ringkasan(PUTRA, "2026-01-01", "2026-01-31")   # periode: tanpa saldo awal
        self.assertEqual((r["masuk"], r["keluar"], r["saldo"]), (200, 0, 200))

    def test_rentang_bulan(self):
        self.assertEqual(rentang_bulan(date(2026, 2, 10)), ("2026-02-01", "2026-02-28"))
        self.assertEqual(rentang_bulan(date(2026, 1, 10), -1), ("2025-12-01", "2025-12-31"))
        self.assertEqual(rentang_bulan(date(2026, 12, 1)), ("2026-12-01", "2026-12-31"))

    def test_tunggakan_dan_status(self):
        h = date(2026, 12, 21)
        a = self.s.tambah_santri("Ahmad", PUTRA, 10000)
        b = self.s.tambah_santri("Budi", PUTRA, 10000)
        self.s.tambah_santri("Citra", PUTRI, 0)           # tanpa kas -> tidak dihitung
        self.s.tambah_tx(PUTRA, MASUK, 10000, tanggal="2026-12-03", santri_id=a["id"])
        self.s.tambah_tx(PUTRA, MASUK, 4000, tanggal="2026-12-04", santri_id=b["id"])
        bb = self.s.belum_bayar(hari_ini=h)
        self.assertEqual([(x["nama"], k) for x, k in bb], [("Budi", 6000)])
        st = self.s.status_bulanan(a["id"], 3, h)
        self.assertEqual([x[0] for x in st], ["Okt", "Nov", "Des"])
        self.assertEqual([x[2] for x in st], [False, False, True])

    def test_kategori_cari_csv(self):
        self.s.tambah_tx(PUTRA, KELUAR, 3000, "Beli sapu", kategori="Kebersihan")
        self.s.tambah_tx(PUTRI, KELUAR, 7000, "Snack", kategori="Konsumsi")
        self.s.tambah_tx(PUTRI, KELUAR, 1000, "Snack lagi", kategori="Konsumsi")
        self.assertEqual(self.s.per_kategori(KELUAR), [("Konsumsi", 8000), ("Kebersihan", 3000)])
        self.assertEqual(len(self.s.daftar_tx(q="sapu")), 1)
        self.assertEqual(len(self.s.daftar_tx(q="konsumsi")), 2)
        self.assertTrue(self.s.csv_teks().startswith("Tanggal,Kelompok"))

    def test_pin_pref_foto(self):
        self.assertFalse(self.s.ada_pin())
        self.s.set_pin("1234")
        self.assertTrue(self.s.cek_pin("1234"))
        self.assertFalse(self.s.cek_pin("0000"))
        self.assertNotIn("1234", open(self.path).read())          # hanya hash tersimpan
        self.s.set_pref(mode="gelap", wallpaper="mocha", kartu_opasitas=70)
        s2 = Store(self.path)
        self.assertEqual((s2.pref("mode"), s2.pref("wallpaper"), s2.pref("kartu_opasitas")),
                         ("gelap", "mocha", 70))
        kode = s2.export_json()
        self.assertNotIn(hash_pin("1234"), kode)                   # PIN tidak ikut cadangan
        s2.import_json(kode)
        self.assertTrue(s2.cek_pin("1234"))                        # PIN tetap setelah pulih
        s2.reset()
        self.assertTrue(s2.cek_pin("1234"))
        self.assertIsNone(s2.foto_b64())
        s2.simpan_foto(b"abc")
        self.assertEqual(s2.foto_b64(), "YWJj")
        s2.hapus_foto()
        self.assertIsNone(s2.foto_b64())


if __name__ == "__main__":
    unittest.main()
