"""Palet warna cokelat elegan + daftar wallpaper (tanpa ketergantungan Flet)."""

WALLPAPERS = [
    {"id": "krem", "nama": "Krem Klasik", "warna": ["#FBF5EC", "#EBDCC9"], "gelap": False},
    {"id": "latte", "nama": "Latte", "warna": ["#F6E9DC", "#D9BC9C"], "gelap": False},
    {"id": "emas", "nama": "Emas Pagi", "warna": ["#F4E3B8", "#D9B073", "#A77B50"], "gelap": False},
    {"id": "karamel", "nama": "Senja Karamel", "warna": ["#F2C48D", "#A0674B", "#3E2723"], "gelap": True},
    {"id": "mocha", "nama": "Mocha", "warna": ["#A1887F", "#6D4C41", "#4E342E"], "gelap": True},
    {"id": "hutan", "nama": "Hijau Kopi", "warna": ["#A3B18A", "#6B705C", "#3A2E27"], "gelap": True},
    {"id": "espresso", "nama": "Espresso", "warna": ["#4E342E", "#2A1B16", "#150D0A"], "gelap": True},
    {"id": "malam", "nama": "Malam Cokelat", "warna": ["#3B2A25", "#1C130F"], "gelap": True},
]
FOTO = {"id": "foto", "nama": "Foto Saya", "warna": ["#4E342E", "#1B100C"], "gelap": True}

# Warna tetap (netral terhadap tema)
C_PUTRA = "#5B84C4"
C_PUTRI = "#C8668A"
C_MASUK = "#5E9B6B"
C_KELUAR = "#C0584F"
HERO = ["#3E2723", "#6D4C41", "#A1887F"]
KAT_WARNA = ["#8D6E63", "#C9A227", "#A1887F", "#5D4037", "#D7B899", "#6D8B74", "#B5651D"]

P: dict = {}


def cari_wp(wid: str) -> dict:
    if wid == "foto":
        return FOTO
    return next((w for w in WALLPAPERS if w["id"] == wid), WALLPAPERS[0])


def set_palet(mode: str, wp_gelap: bool, opasitas: int = 92):
    gelap = mode == "gelap"
    P.clear()
    P.update(
        mode=mode,
        gelap=gelap,
        teks="#F3E7DC" if gelap else "#3B2A25",
        redup="#B9A597" if gelap else "#8A7468",
        kartu="#3A2A25" if gelap else "#FFFFFF",
        kartu_op=max(0.4, min(1.0, opasitas / 100)),
        tombol="#8D6E63" if gelap else "#6D4C41",
        brand="#D9B99B" if gelap else "#6D4C41",
        emas="#E0B84C" if gelap else "#B8902B",
        judul="#F6EBDD" if wp_gelap else "#3B2A25",
        judul_sub="#DCC9B7" if wp_gelap else "#7A6054",
        nav="#2B1D18" if gelap else "#FFF8F0",
    )
    return P


set_palet("terang", False)
