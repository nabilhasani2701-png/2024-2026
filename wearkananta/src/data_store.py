"""Logika data aplikasi wearkananta (tanpa UI, jadi mudah diuji).

Semua data disimpan dalam satu file JSON di penyimpanan aplikasi.
"""
from __future__ import annotations

import base64
import csv
import hashlib
import io
import json
import math
import os
import uuid
from datetime import date, datetime, timedelta

PUTRA, PUTRI = "putra", "putri"
MASUK, KELUAR = "masuk", "keluar"
BULAN = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun",
         "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]
HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
KATEGORI_MASUK = ["Iuran Kas", "Infak/Sedekah", "Donasi", "Lainnya"]
KATEGORI_KELUAR = ["Konsumsi", "Perlengkapan", "Kegiatan", "Kebersihan",
                   "Listrik/Air", "Transport", "Lainnya"]

SETTING_DEFAULT = {
    "target_putra": 0, "target_putri": 0,      # target kas yang ingin dikumpulkan
    "iuran_putra": 0, "iuran_putri": 0,        # kas standar per santri
    "batas_putra": 0, "batas_putri": 0,        # batas pengeluaran per bulan
    "awal_putra": 0, "awal_putri": 0,          # saldo awal
}
PREF_DEFAULT = {
    "mode": "terang", "wallpaper": "krem", "kartu_opasitas": 92, "gelap_foto": 35,
    "animasi": 1, "lembaga": "", "bendahara": "", "pin": "",
}


# ---------------------------------------------------------------- util
def rupiah(n) -> str:
    n = int(round(n))
    s = f"{abs(n):,}".replace(",", ".")
    return ("-" if n < 0 else "") + "Rp " + s


def compact(n) -> str:
    """Format singkat untuk label sumbu grafik: 1,5jt / 500rb."""
    n = float(n)
    if abs(n) >= 1_000_000:
        return f"{n / 1_000_000:.1f}".rstrip("0").rstrip(".").replace(".", ",") + "jt"
    if abs(n) >= 1_000:
        return f"{n / 1_000:.1f}".rstrip("0").rstrip(".").replace(".", ",") + "rb"
    return f"{n:.0f}"


def parse_uang(teks) -> int:
    digit = "".join(ch for ch in str(teks or "") if ch.isdigit())
    return int(digit) if digit else 0


def tgl_indo(iso: str) -> str:
    d = date.fromisoformat(iso)
    return f"{d.day} {BULAN[d.month - 1]} {d.year}"


def hari_tgl(iso: str | None = None) -> str:
    d = date.fromisoformat(iso) if iso else date.today()
    return f"{HARI[d.weekday()]}, {tgl_indo(d.isoformat())}"


def nice_max(v) -> float:
    """Batas atas sumbu Y yang 'bulat'."""
    if v <= 0:
        return 100_000
    exp = 10 ** int(math.floor(math.log10(v)))
    for m in (1, 2, 2.5, 5, 10):
        if v <= m * exp:
            return m * exp
    return 10 * exp


def label_gender(g: str) -> str:
    return "Putra" if g == PUTRA else "Putri"


def rentang_bulan(hari_ini: date | None = None, geser: int = 0):
    """(tanggal_awal_iso, tanggal_akhir_iso) untuk bulan ini (geser=0) / bulan lalu (-1)."""
    h = hari_ini or date.today()
    y, m = h.year, h.month + geser
    while m < 1:
        m += 12
        y -= 1
    while m > 12:
        m -= 12
        y += 1
    awal = date(y, m, 1)
    akhir = (date(y + 1, 1, 1) if m == 12 else date(y, m + 1, 1)) - timedelta(days=1)
    return awal.isoformat(), akhir.isoformat()


def hash_pin(pin: str) -> str:
    return hashlib.sha256(("wk-" + str(pin)).encode()).hexdigest()


def data_dir() -> str:
    # Di HP (hasil build Flet) variabel ini menunjuk folder yang aman untuk menyimpan data.
    d = os.getenv("FLET_APP_STORAGE_DATA")
    if not d:
        d = os.path.join(os.path.expanduser("~"), ".wearkananta")
    os.makedirs(d, exist_ok=True)
    return d


def _baru() -> dict:
    return {"santri": [], "transaksi": [],
            "setting": dict(SETTING_DEFAULT), "prefs": dict(PREF_DEFAULT)}


# --------------------------------------------------------------- store
class Store:
    def __init__(self, path: str | None = None):
        self.path = path or os.path.join(data_dir(), "kas_wearkananta.json")
        self.data = _baru()
        self.load()

    # ---- simpan / muat
    def load(self):
        try:
            with open(self.path, "r", encoding="utf-8") as f:
                self._terima(json.load(f))
        except (FileNotFoundError, json.JSONDecodeError, ValueError, OSError):
            self.data = _baru()

    def _terima(self, d: dict, pin_lama: str | None = None):
        if not isinstance(d, dict):
            raise ValueError("format salah")
        baru = _baru()
        baru["santri"] = [s for s in d.get("santri", []) if isinstance(s, dict)]
        baru["transaksi"] = [t for t in d.get("transaksi", []) if isinstance(t, dict)]
        for k, v in (d.get("setting") or {}).items():
            if k in baru["setting"]:
                baru["setting"][k] = int(v)
        for k, dv in PREF_DEFAULT.items():
            v = (d.get("prefs") or {}).get(k, dv)
            try:
                baru["prefs"][k] = int(v) if isinstance(dv, int) else str(v)
            except (TypeError, ValueError):
                baru["prefs"][k] = dv
        if pin_lama is not None:
            baru["prefs"]["pin"] = pin_lama
        self.data = baru

    def save(self):
        tmp = self.path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(self.data, f, ensure_ascii=False, indent=1)
        os.replace(tmp, self.path)

    def export_json(self) -> str:
        d = json.loads(json.dumps(self.data))
        d["prefs"].pop("pin", None)       # PIN tidak ikut dicadangkan
        return json.dumps(d, ensure_ascii=False)

    def import_json(self, teks: str):
        self._terima(json.loads(teks), pin_lama=self.pref("pin"))
        self.save()

    def reset(self):
        pin = self.pref("pin")
        self.data = _baru()
        self.data["prefs"]["pin"] = pin
        self.save()

    # ---- preferensi tampilan / profil
    def pref(self, key: str):
        return self.data["prefs"].get(key, PREF_DEFAULT[key])

    def set_pref(self, **kw):
        for k, v in kw.items():
            if k in PREF_DEFAULT:
                self.data["prefs"][k] = int(v) if isinstance(PREF_DEFAULT[k], int) else str(v)
        self.save()

    def ada_pin(self) -> bool:
        return bool(self.pref("pin"))

    def set_pin(self, pin: str | None):
        self.set_pref(pin=hash_pin(pin) if pin else "")

    def cek_pin(self, pin: str) -> bool:
        return self.ada_pin() and hash_pin(pin) == self.pref("pin")

    # ---- foto wallpaper
    def _foto_path(self) -> str:
        return os.path.join(os.path.dirname(self.path), "wallpaper_foto.bin")

    def simpan_foto(self, data: bytes):
        with open(self._foto_path(), "wb") as f:
            f.write(data)

    def foto_b64(self) -> str | None:
        try:
            with open(self._foto_path(), "rb") as f:
                return base64.b64encode(f.read()).decode()
        except OSError:
            return None

    def hapus_foto(self):
        try:
            os.remove(self._foto_path())
        except OSError:
            pass

    # ---- pengaturan angka
    def setting(self, key: str) -> int:
        return int(self.data["setting"].get(key, 0))

    def set_setting(self, **kw):
        for k, v in kw.items():
            if k in SETTING_DEFAULT:
                self.data["setting"][k] = int(v)
        self.save()

    def target(self, g: str) -> int:
        return self.setting(f"target_{g}")

    def iuran_standar(self, g: str) -> int:
        return self.setting(f"iuran_{g}")

    def batas(self, g: str) -> int:
        return self.setting(f"batas_{g}")

    def awal(self, g: str) -> int:
        return self.setting(f"awal_{g}")

    # ---- santri
    def daftar_santri(self, g: str | None = None, q: str = "") -> list:
        q = (q or "").strip().lower()
        res = [s for s in self.data["santri"]
               if g in (None, s["gender"]) and (not q or q in s["nama"].lower())]
        return sorted(res, key=lambda s: s["nama"].lower())

    def santri(self, sid: str):
        return next((s for s in self.data["santri"] if s["id"] == sid), None)

    def tambah_santri(self, nama: str, gender: str, iuran: int) -> dict:
        s = {"id": uuid.uuid4().hex[:10], "nama": nama.strip(),
             "gender": gender, "iuran": int(iuran)}
        self.data["santri"].append(s)
        self.save()
        return s

    def ubah_santri(self, sid: str, nama: str, gender: str, iuran: int):
        s = self.santri(sid)
        if s:
            s.update(nama=nama.strip(), gender=gender, iuran=int(iuran))
            for t in self.data["transaksi"]:      # sinkronkan nama di riwayat
                if t.get("santri_id") == sid:
                    t["santri_nama"] = s["nama"]
            self.save()

    def hapus_santri(self, sid: str):
        self.data["santri"] = [s for s in self.data["santri"] if s["id"] != sid]
        self.save()  # riwayat kas tetap ada (nama tersimpan di transaksi)

    def terapkan_iuran(self, g: str, iuran: int) -> int:
        n = 0
        for s in self.data["santri"]:
            if s["gender"] == g:
                s["iuran"] = int(iuran)
                n += 1
        self.save()
        return n

    def total_bayar(self, sid: str) -> int:
        return sum(t["jumlah"] for t in self.data["transaksi"]
                   if t.get("santri_id") == sid and t["jenis"] == MASUK)

    def bayar_periode(self, sid: str, dari: str, sampai: str) -> int:
        return sum(t["jumlah"] for t in self.data["transaksi"]
                   if t.get("santri_id") == sid and t["jenis"] == MASUK
                   and dari <= t["tanggal"] <= sampai)

    def bayar_bulan_ini(self, sid: str, hari_ini: date | None = None) -> int:
        return self.bayar_periode(sid, *rentang_bulan(hari_ini))

    def status_bulanan(self, sid: str, n: int = 6, hari_ini: date | None = None):
        """[(label_bulan, dibayar, lunas)] n bulan terakhir, terlama dulu."""
        s = self.santri(sid)
        iuran = s["iuran"] if s else 0
        hasil = []
        for geser in range(-(n - 1), 1):
            dari, sampai = rentang_bulan(hari_ini, geser)
            dibayar = self.bayar_periode(sid, dari, sampai)
            hasil.append((BULAN[int(dari[5:7]) - 1], dibayar,
                          iuran > 0 and dibayar >= iuran))
        return hasil

    def belum_bayar(self, gender=None, hari_ini: date | None = None):
        """[(santri, kekurangan)] santri yang belum melunasi kas bulan ini."""
        hasil = []
        for s in self.daftar_santri(gender):
            if s["iuran"] > 0:
                kurang = s["iuran"] - self.bayar_bulan_ini(s["id"], hari_ini)
                if kurang > 0:
                    hasil.append((s, kurang))
        return hasil

    # ---- transaksi
    def tambah_tx(self, gender, jenis, jumlah, keterangan="", tanggal=None,
                  santri_id=None, kategori="Lainnya") -> dict:
        s = self.santri(santri_id) if santri_id else None
        t = {"id": uuid.uuid4().hex[:10],
             "tanggal": tanggal or date.today().isoformat(),
             "gender": gender, "jenis": jenis, "jumlah": int(jumlah),
             "keterangan": keterangan.strip(), "kategori": kategori,
             "santri_id": s["id"] if s else None,
             "santri_nama": s["nama"] if s else ""}
        self.data["transaksi"].append(t)
        self.save()
        return t

    def ubah_tx(self, tid, gender, jenis, jumlah, keterangan, tanggal,
                santri_id=None, kategori="Lainnya"):
        t = self.tx(tid)
        if not t:
            return
        s = self.santri(santri_id) if santri_id else None
        t.update(gender=gender, jenis=jenis, jumlah=int(jumlah),
                 keterangan=keterangan.strip(), tanggal=tanggal, kategori=kategori,
                 santri_id=s["id"] if s else None,
                 santri_nama=s["nama"] if s else "")
        self.save()

    def tx(self, tid: str):
        return next((t for t in self.data["transaksi"] if t["id"] == tid), None)

    def hapus_tx(self, tid: str):
        self.data["transaksi"] = [t for t in self.data["transaksi"] if t["id"] != tid]
        self.save()

    def daftar_tx(self, gender=None, jenis=None, dari=None, sampai=None, q="") -> list:
        q = (q or "").strip().lower()
        res = []
        for t in self.data["transaksi"]:
            if gender not in (None, t["gender"]) or jenis not in (None, t["jenis"]):
                continue
            if dari and t["tanggal"] < dari:
                continue
            if sampai and t["tanggal"] > sampai:
                continue
            if q and q not in (t["keterangan"] + " " + t.get("santri_nama", "") + " "
                               + t.get("kategori", "")).lower():
                continue
            res.append(t)
        return sorted(res, key=lambda t: (t["tanggal"], t["id"]), reverse=True)

    def tx_santri(self, sid: str) -> list:
        return [t for t in self.daftar_tx() if t.get("santri_id") == sid]

    # ---- ringkasan
    def ringkasan(self, gender=None, dari=None, sampai=None) -> dict:
        masuk = keluar = 0
        for t in self.daftar_tx(gender, None, dari, sampai):
            if t["jenis"] == MASUK:
                masuk += t["jumlah"]
            else:
                keluar += t["jumlah"]
        # saldo awal hanya dihitung untuk ringkasan seluruh waktu
        awal = 0
        if not dari and not sampai:
            awal = sum(self.awal(g) for g in (PUTRA, PUTRI) if gender in (None, g))
        return {"masuk": masuk, "keluar": keluar, "awal": awal,
                "saldo": awal + masuk - keluar}

    def persen_target(self, g: str) -> float:
        tgt = self.target(g)
        return (self.ringkasan(g)["masuk"] / tgt * 100) if tgt > 0 else 0.0

    def terpakai_bulan_ini(self, g: str, hari_ini: date | None = None) -> int:
        return self.ringkasan(g, *rentang_bulan(hari_ini))["keluar"]

    def per_kategori(self, jenis: str, gender=None):
        """[(kategori, total)] urut terbesar, tanpa yang nol."""
        jumlah: dict = {}
        for t in self.daftar_tx(gender, jenis):
            k = t.get("kategori") or "Lainnya"
            jumlah[k] = jumlah.get(k, 0) + t["jumlah"]
        return sorted(((k, v) for k, v in jumlah.items() if v > 0),
                      key=lambda x: x[1], reverse=True)

    def bulanan(self, gender, jenis, n=6, hari_ini: date | None = None):
        """(label_bulan, nilai) untuk n bulan terakhir, urut dari yang terlama."""
        h = hari_ini or date.today()
        bulan = []
        y, m = h.year, h.month
        for _ in range(n):
            bulan.append((y, m))
            m -= 1
            if m == 0:
                y, m = y - 1, 12
        bulan.reverse()
        jumlah = {k: 0 for k in bulan}
        for t in self.data["transaksi"]:
            if t["gender"] != gender or t["jenis"] != jenis:
                continue
            d = datetime.fromisoformat(t["tanggal"])
            if (d.year, d.month) in jumlah:
                jumlah[(d.year, d.month)] += t["jumlah"]
        return [(BULAN[m - 1], jumlah[(y, m)]) for (y, m) in bulan]

    # ---- laporan
    def laporan_teks(self) -> str:
        tot = self.ringkasan()
        lembaga = self.pref("lembaga")
        baris = ["LAPORAN KAS SANTRI" + (f" - {lembaga}" if lembaga else ""),
                 f"Tanggal: {hari_tgl()}"]
        if self.pref("bendahara"):
            baris.append(f"Bendahara: {self.pref('bendahara')}")
        baris.append("")
        for g in (PUTRA, PUTRI):
            r = self.ringkasan(g)
            baris += [f"== Santri {label_gender(g)} ({len(self.daftar_santri(g))} santri) =="]
            if r["awal"]:
                baris.append(f"Saldo awal : {rupiah(r['awal'])}")
            baris += [f"Pemasukan : {rupiah(r['masuk'])}",
                      f"Pengeluaran: {rupiah(r['keluar'])}",
                      f"Saldo     : {rupiah(r['saldo'])}"]
            if self.target(g) > 0:
                baris.append(f"Target    : {rupiah(self.target(g))} "
                             f"({self.persen_target(g):.0f}% terkumpul)")
            baris.append("")
        baris += ["== TOTAL SELURUHNYA ==",
                  f"Pemasukan : {rupiah(tot['masuk'])}",
                  f"Pengeluaran: {rupiah(tot['keluar'])}",
                  f"Saldo     : {rupiah(tot['saldo'])}", ""]
        bb = self.belum_bayar()
        if bb:
            baris.append(f"== BELUM BAYAR BULAN INI ({len(bb)} santri) ==")
            baris += [f"- {s['nama']} ({label_gender(s['gender'])}): kurang {rupiah(k)}"
                      for s, k in bb]
            baris.append("")
        baris.append("== RINCIAN ==")
        for t in sorted(self.data["transaksi"], key=lambda t: t["tanggal"]):
            tanda = "+" if t["jenis"] == MASUK else "-"
            nama = f" [{t['santri_nama']}]" if t.get("santri_nama") else ""
            baris.append(f"{tgl_indo(t['tanggal'])} | {label_gender(t['gender'])} | "
                         f"{t.get('kategori', 'Lainnya')} | {tanda}{rupiah(t['jumlah'])} | "
                         f"{t['keterangan'] or '-'}{nama}")
        return "\n".join(baris)

    def csv_teks(self) -> str:
        buf = io.StringIO()
        w = csv.writer(buf, lineterminator="\n")
        w.writerow(["Tanggal", "Kelompok", "Jenis", "Kategori", "Jumlah", "Keterangan",
                    "Nama Santri"])
        for t in sorted(self.data["transaksi"], key=lambda t: t["tanggal"]):
            w.writerow([t["tanggal"], label_gender(t["gender"]),
                        "Pemasukan" if t["jenis"] == MASUK else "Pengeluaran",
                        t.get("kategori", "Lainnya"), t["jumlah"], t["keterangan"],
                        t.get("santri_nama", "")])
        return buf.getvalue()
