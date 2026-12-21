"""wearkananta v2 - Kas Santri Putra & Putri (Python + Flet 0.28.x). Tema cokelat elegan."""
import ast
import random
import threading
import time
from datetime import date, datetime

import flet as ft

from data_store import (
    KATEGORI_KELUAR, KATEGORI_MASUK, KELUAR, MASUK, PUTRA, PUTRI, BULAN, Store, compact,
    hari_tgl, label_gender, nice_max, parse_uang, rentang_bulan, rupiah, tgl_indo,
)
from theme import (
    C_KELUAR, C_MASUK, C_PUTRA, C_PUTRI, HERO, KAT_WARNA, P, WALLPAPERS, cari_wp, set_palet,
)

VERSI = "2.0"
KAT_IKON = {
    "Iuran Kas": "PAYMENTS", "Infak/Sedekah": "VOLUNTEER_ACTIVISM", "Donasi": "CARD_GIFTCARD",
    "Konsumsi": "RESTAURANT", "Perlengkapan": "INVENTORY_2", "Kegiatan": "EVENT",
    "Kebersihan": "CLEANING_SERVICES", "Listrik/Air": "BOLT", "Transport": "DIRECTIONS_BUS",
    "Lainnya": "MORE_HORIZ",
}
CREAM = "#F6EBDD"


# ------------------------------------------------------------ pembantu
def I(nama: str):
    """Ikon aman: tidak crash bila nama ikon tidak ada."""
    return getattr(ft.Icons, nama, ft.Icons.CIRCLE)


def op(warna, o=0.12):
    return ft.Colors.with_opacity(o, warna)


def txt(v, size=14, color=None, bold=False, **kw):
    weight = kw.pop("weight", None) or (ft.FontWeight.BOLD if bold else None)
    return ft.Text(str(v), size=size, color=color or P["teks"], weight=weight, **kw)


def warna_g(g):
    return C_PUTRA if g == PUTRA else C_PUTRI


def safe_update(c):
    try:
        c.update()
    except Exception:
        pass


def pilih(e):
    sel = e.control.selected
    if sel:
        return next(iter(sel))
    try:
        return ast.literal_eval(e.data)[0]
    except Exception:
        return None


def segmented(opsi, terpilih, saat_pilih):
    def ch(e):
        v = pilih(e)
        if v is not None:
            saat_pilih(v)
    return ft.SegmentedButton(
        selected={terpilih}, allow_multiple_selection=False,
        segments=[ft.Segment(value=v, label=ft.Text(t, size=12)) for v, t in opsi],
        on_change=ch)


def kartu(content, padding=16, gradient=None, border=None, bgcolor=None, on_click=None):
    bg = None if gradient else (bgcolor or op(P["kartu"], P["kartu_op"]))
    return ft.Container(
        content=content, padding=padding, border_radius=22, gradient=gradient,
        bgcolor=bg, on_click=on_click, ink=bool(on_click),
        border=border or ft.border.all(1, op(P["emas"], 0.28)),
        shadow=ft.BoxShadow(blur_radius=16, color=op("#2B1D18", 0.16), offset=ft.Offset(0, 5)))


def pil(teks, warna):
    return ft.Container(
        content=ft.Text(teks, size=11, weight=ft.FontWeight.BOLD, color=warna),
        padding=ft.padding.symmetric(horizontal=10, vertical=3),
        border_radius=20, bgcolor=op(warna, 0.16))


def tombol_utama(teks, ikon, fn):
    return ft.FilledButton(teks, icon=I(ikon), on_click=fn, height=48,
                           style=ft.ButtonStyle(bgcolor=P["tombol"], color=CREAM))


def tombol_tonal(teks, ikon, fn):
    return ft.FilledTonalButton(text=teks, icon=I(ikon), on_click=fn)


def salam():
    h = datetime.now().hour
    return ("Selamat pagi" if 4 <= h < 11 else "Selamat siang" if h < 15
            else "Selamat sore" if h < 18 else "Selamat malam")


# ------------------------------------------------------------ animasi
class Reveal:
    """Animasi satu tampilan: transisi halaman, kartu muncul bertahap (memantul),
    angka hitung-naik, bar terisi, dan animasi berulang (kilau / denyut)."""

    def __init__(self, rid_getter, rid):
        self.items, self.after, self.halaman = [], [], None
        self._get, self.rid = rid_getter, rid

    def hidup(self):
        return self._get() == self.rid

    def wrap(self, ctrl):
        if len(self.items) >= 14:        # daftar panjang: tanpa animasi agar ringan
            return ctrl
        w = ft.Container(
            content=ctrl, opacity=0, offset=ft.Offset(0, 0.18),
            animate_opacity=ft.Animation(550, ft.AnimationCurve.EASE_OUT),
            animate_offset=ft.Animation(700, ft.AnimationCurve.EASE_OUT_BACK))
        self.items.append(w)
        return w

    def hitung_naik(self, teks_ctrl, nilai):
        def jalan():
            langkah = 30
            for i in range(1, langkah + 1):
                if not self.hidup():
                    return
                t = i / langkah
                teks_ctrl.value = rupiah(nilai * (1 - (1 - t) ** 3))
                safe_update(teks_ctrl)
                time.sleep(0.028)
            teks_ctrl.value = rupiah(nilai)
            safe_update(teks_ctrl)
        self.after.append(lambda: threading.Thread(target=jalan, daemon=True).start())

    def bar(self, bar_ctrl, lebar_akhir):
        def mulai():
            bar_ctrl.width = lebar_akhir
            safe_update(bar_ctrl)
        self.after.append(mulai)

    def ulang(self, fn, jeda=1.0):
        """Jalankan fn(langkah) berulang selama tampilan ini masih tampil."""
        def loop():
            i = 0
            time.sleep(0.8)
            while self.hidup():
                try:
                    fn(i)
                except Exception:
                    pass
                i += 1
                time.sleep(jeda)
        self.after.append(lambda: threading.Thread(target=loop, daemon=True,
                                                   name="loop").start())

    def jalan(self):
        def go():
            if self.halaman is not None:
                self.halaman.opacity = 1
                self.halaman.offset = ft.Offset(0, 0)
                safe_update(self.halaman)
            time.sleep(0.1)
            for w in self.items:
                if not self.hidup():
                    return
                w.opacity = 1
                w.offset = ft.Offset(0, 0)
                safe_update(w)
                time.sleep(0.08)
            for fn in self.after:
                if not self.hidup():
                    return
                try:
                    fn()
                except Exception:
                    pass
        threading.Thread(target=go, daemon=True).start()


# ================================================================ APLIKASI
def main(page: ft.Page):
    page.title = "wearkananta"
    page.padding = 0
    try:
        page.window.width, page.window.height = 400, 820   # hanya berpengaruh di komputer
    except Exception:
        pass

    store = Store()
    state = {"tab": 0, "form": None, "rid": 0, "bg": 0,
             "f_gender": "semua", "f_jenis": "semua", "periode": "semua",
             "cari_kas": "", "cari_santri": "", "s_gender": PUTRA, "s_status": "semua",
             "metrik": MASUK, "foto": None}

    # ----------------------------------------------------- tema
    def terapkan_tema():
        wid = store.pref("wallpaper")
        if wid == "foto" and not state["foto"]:
            state["foto"] = store.foto_b64()
            if not state["foto"]:
                wid = "krem"
        wp = cari_wp(wid)
        set_palet(store.pref("mode"), wp["gelap"], store.pref("kartu_opasitas"))
        tema = ft.Theme(color_scheme_seed=P["tombol"])
        page.theme, page.dark_theme = tema, tema
        page.theme_mode = ft.ThemeMode.DARK if P["gelap"] else ft.ThemeMode.LIGHT
        page.bgcolor = wp["warna"][-1]
        nav.bgcolor = P["nav"]
        nav.indicator_color = op(P["emas"], 0.30)
        return wp, wid

    nav = ft.NavigationBar(
        selected_index=0, on_change=lambda e: goto(e.control.selected_index),
        destinations=[
            ft.NavigationBarDestination(icon=I("HOME_OUTLINED"), selected_icon=I("HOME"),
                                        label="Beranda"),
            ft.NavigationBarDestination(icon=I("ACCOUNT_BALANCE_WALLET_OUTLINED"),
                                        selected_icon=I("ACCOUNT_BALANCE_WALLET"), label="Kas"),
            ft.NavigationBarDestination(icon=I("PEOPLE_OUTLINE"), selected_icon=I("PEOPLE"),
                                        label="Santri"),
            ft.NavigationBarDestination(icon=I("PIE_CHART_OUTLINE"),
                                        selected_icon=I("PIE_CHART"), label="Grafik"),
            ft.NavigationBarDestination(icon=I("SETTINGS_OUTLINED"),
                                        selected_icon=I("SETTINGS"), label="Setelan"),
        ])
    nav.visible = False
    page.navigation_bar = nav

    # ------------------------------------------------ lapisan latar
    wp_layer = ft.Container(expand=True,
                            animate_opacity=ft.Animation(450, ft.AnimationCurve.EASE_IN_OUT))
    bubbles = ft.Stack(expand=True)
    body = ft.Column(expand=True, horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=0)
    root = ft.Stack([wp_layer, bubbles, ft.SafeArea(content=body, expand=True)], expand=True)

    def isi_wallpaper():
        wp, wid = terapkan_tema()
        if wid == "foto" and state["foto"]:
            wp_layer.gradient = None
            wp_layer.content = ft.Stack([
                ft.Image(src_base64=state["foto"], fit=ft.ImageFit.COVER, expand=True),
                ft.Container(expand=True,
                             bgcolor=op("#000000", store.pref("gelap_foto") / 100))],
                expand=True)
        else:
            wp_layer.content = None
            wp_layer.gradient = ft.LinearGradient(
                begin=ft.alignment.top_center, end=ft.alignment.bottom_center,
                colors=wp["warna"])

    def pasang_wallpaper(animasi=True):
        """Ganti wallpaper dengan efek pudar halus, lalu render ulang."""
        def go():
            if animasi:
                wp_layer.opacity = 0
                safe_update(wp_layer)
                time.sleep(0.45)
            isi_wallpaper()
            wp_layer.opacity = 1
            mulai_bubbles()
            render()
        if animasi:
            threading.Thread(target=go, daemon=True).start()
        else:
            go()

    def mulai_bubbles():
        """Gelembung emas yang melayang pelan di latar (bisa dimatikan di Setelan)."""
        state["bg"] += 1
        bid = state["bg"]
        if not store.pref("animasi"):
            bubbles.controls = []
            safe_update(bubbles)
            return
        w, h = page.width or 400, page.height or 800
        bs = []
        for _ in range(8):
            d = random.randint(60, 190)
            bs.append(ft.Container(
                left=random.uniform(-40, max(w - 60, 10)), top=random.uniform(0, max(h - 120, 10)),
                width=d, height=d, border_radius=d / 2,
                bgcolor=op(P["emas"], random.uniform(0.05, 0.13)),
                animate_position=ft.Animation(random.randint(5000, 9000),
                                              ft.AnimationCurve.EASE_IN_OUT),
                animate_scale=ft.Animation(4500, ft.AnimationCurve.EASE_IN_OUT)))
        bubbles.controls = bs
        safe_update(bubbles)

        def loop():
            while state["bg"] == bid:
                time.sleep(5)
                for c in bs:
                    c.left = random.uniform(-40, max(w - 60, 10))
                    c.top = random.uniform(0, max(h - 120, 10))
                    c.scale = random.uniform(0.8, 1.35)
                    safe_update(c)
        threading.Thread(target=loop, daemon=True, name="loop").start()

    # --------------------------------------------------- bantu umum
    def toast(pesan, warna=None):
        page.open(ft.SnackBar(ft.Text(pesan, color=CREAM), bgcolor=warna or "#5D4037"))

    def konfirmasi(judul_, isi, aksi):
        def ya(e):
            page.close(dlg)
            aksi()
        dlg = ft.AlertDialog(
            modal=True, title=ft.Text(judul_), content=ft.Text(isi),
            actions=[ft.TextButton("Batal", on_click=lambda e: page.close(dlg)),
                     ft.TextButton("Ya", on_click=ya)],
            actions_alignment=ft.MainAxisAlignment.END)
        page.open(dlg)

    def lebar_isi():
        return min(page.width or 380, 640)

    def lebar_bar():
        return max(100, lebar_isi() - 2 * 14 - 2 * 16)

    def judul(teks, sub=None):
        k = [ft.Text(teks, size=22, weight=ft.FontWeight.BOLD, color=P["judul"])]
        if sub:
            k.append(ft.Text(sub, size=12, color=P["judul_sub"]))
        return ft.Column(k, spacing=0)

    def kolom(*kontrol):
        return ft.Column(list(kontrol), scroll=ft.ScrollMode.AUTO, spacing=12)

    def spacer():
        return ft.Container(height=90)

    def kosong(ikon, teks, sub=None):
        k = [ft.Icon(I(ikon), size=52, color=op(P["emas"], 0.6)), txt(teks, color=P["redup"])]
        if sub:
            k.append(txt(sub, 12, P["redup"]))
        return ft.Container(ft.Column(k, horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                                      spacing=6), alignment=ft.alignment.center, padding=30)

    # ----------------------------------------------------- navigasi
    def goto(i):
        state["tab"], state["form"] = i, None
        render()

    def tutup_form():
        state["form"] = None
        render()

    def render():
        state["rid"] += 1
        rid = state["rid"]
        rv = Reveal(lambda: state["rid"], rid)
        if state["form"]:
            view = state["form"](rv)
            page.floating_action_button = None
        else:
            view = [view_beranda, view_kas, view_santri, view_grafik,
                    view_pengaturan][state["tab"]](rv)
            page.floating_action_button = fab_untuk(state["tab"])
        halaman = ft.Container(
            content=view, width=lebar_isi(), expand=True,
            padding=ft.padding.symmetric(horizontal=14),
            opacity=0, offset=ft.Offset(0.05, 0),
            animate_opacity=ft.Animation(380, ft.AnimationCurve.EASE_OUT),
            animate_offset=ft.Animation(420, ft.AnimationCurve.EASE_OUT))
        rv.halaman = halaman
        body.controls = [halaman]
        nav.selected_index = state["tab"]
        page.update()
        rv.jalan()

    def fab_untuk(tab):
        if tab in (0, 1):
            return ft.FloatingActionButton(
                icon=I("ADD"), text="Catat Kas", bgcolor=P["tombol"], foreground_color=CREAM,
                on_click=lambda e: sheet_cepat())
        if tab == 2:
            return ft.FloatingActionButton(
                icon=I("PERSON_ADD"), text="Santri Baru", bgcolor=P["tombol"],
                foreground_color=CREAM, on_click=lambda e: buka_form_santri())
        return None

    def sheet_cepat():
        def ke(g, j):
            page.close(bs)
            buka_form_tx(gender=g, jenis=j)

        def tile(label, ikon, warna, g, j):
            return ft.Container(
                content=ft.Row([
                    ft.Container(ft.Icon(I(ikon), color=warna), padding=10, border_radius=14,
                                 bgcolor=op(warna, 0.16)),
                    txt(label, 15, bold=True, expand=True),
                    ft.Icon(I("CHEVRON_RIGHT"), color=P["redup"])], spacing=12),
                padding=12, border_radius=16, bgcolor=op(warna, 0.08), ink=True,
                on_click=lambda e: ke(g, j))

        bs = ft.BottomSheet(ft.Container(
            bgcolor=P["kartu"], padding=20,
            content=ft.Column([
                txt("Catat apa hari ini?", 18, P["brand"], True),
                tile("Pemasukan Santri Putra", "ARROW_DOWNWARD", C_PUTRA, PUTRA, MASUK),
                tile("Pemasukan Santri Putri", "ARROW_DOWNWARD", C_PUTRI, PUTRI, MASUK),
                tile("Pengeluaran Santri Putra", "ARROW_UPWARD", C_PUTRA, PUTRA, KELUAR),
                tile("Pengeluaran Santri Putri", "ARROW_UPWARD", C_PUTRI, PUTRI, KELUAR),
            ], tight=True, spacing=10)))
        page.open(bs)

    # ================================================== BERANDA
    def view_beranda(rv):
        tot = store.ringkasan()
        lembaga = store.pref("lembaga") or "Arkananta"

        kepala = ft.Row([
            ft.Column([ft.Text(salam(), size=13, color=P["judul_sub"]),
                       ft.Text(lembaga, size=24, weight=ft.FontWeight.BOLD, color=P["judul"],
                               max_lines=1, overflow=ft.TextOverflow.ELLIPSIS),
                       ft.Text(hari_tgl(), size=12, color=P["judul_sub"])],
                      spacing=0, expand=True),
            ft.Container(ft.Image(src="logo.png", width=52, height=52, fit=ft.ImageFit.COVER),
                         width=52, height=52, border_radius=26, bgcolor="#F7F7F7",
                         clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
                         border=ft.border.all(2, P["emas"]))],
            vertical_alignment=ft.CrossAxisAlignment.CENTER)

        # ---- kartu total (gradien cokelat + kilau emas yang menyapu)
        saldo_txt = ft.Text(rupiah(0), size=34, weight=ft.FontWeight.BOLD, color=CREAM)
        rv.hitung_naik(saldo_txt, tot["saldo"])

        def mini(label, nilai, ikon):
            return ft.Row([
                ft.Container(ft.Icon(I(ikon), color=CREAM, size=18), padding=6,
                             border_radius=20, bgcolor=op("#FFFFFF", 0.18)),
                ft.Column([ft.Text(label, size=11, color=op(CREAM, 0.8)),
                           ft.Text(rupiah(nilai), size=14, weight=ft.FontWeight.BOLD,
                                   color=CREAM)], spacing=0, expand=True)],
                expand=True, spacing=8)

        kilau = ft.Container(width=70, height=320, left=0, top=-40, offset=ft.Offset(-2, 0),
                             bgcolor=op("#FFFFFF", 0.10),
                             animate_offset=ft.Animation(1800, ft.AnimationCurve.EASE_IN_OUT))
        rv.ulang(lambda i: (setattr(kilau, "offset", ft.Offset(9 if i % 2 == 0 else -2, 0)),
                            safe_update(kilau)), jeda=4.5)
        hero = ft.Container(
            border_radius=26, clip_behavior=ft.ClipBehavior.HARD_EDGE,
            border=ft.border.all(1.5, op(P["emas"], 0.7)),
            gradient=ft.LinearGradient(begin=ft.alignment.top_left,
                                       end=ft.alignment.bottom_right, colors=HERO),
            shadow=ft.BoxShadow(blur_radius=22, color=op("#2B1D18", 0.35),
                                offset=ft.Offset(0, 8)),
            content=ft.Stack([
                ft.Container(padding=20, content=ft.Column([
                    ft.Row([ft.Icon(I("SAVINGS"), color=P["emas"], size=20),
                            ft.Text("Total Kas Seluruh Santri", size=14, color=CREAM,
                                    weight=ft.FontWeight.W_500)], spacing=8),
                    saldo_txt,
                    ft.Divider(color=op("#FFFFFF", 0.22), height=14),
                    ft.Row([mini("Pemasukan", tot["masuk"], "ARROW_DOWNWARD"),
                            mini("Pengeluaran", tot["keluar"], "ARROW_UPWARD")])],
                    spacing=4)),
                kilau]))

        # ---- tunggakan bulan ini
        bb = store.belum_bayar()
        kartu_tunggak = None
        if bb:
            kurang = sum(k for _, k in bb)

            def lihat(e):
                state.update(tab=2, s_status="belum", form=None)
                render()
            kartu_tunggak = kartu(ft.Row([
                ft.Container(ft.Icon(I("NOTIFICATIONS_ACTIVE"), color=C_KELUAR), padding=10,
                             border_radius=14, bgcolor=op(C_KELUAR, 0.15)),
                ft.Column([txt(f"{len(bb)} santri belum bayar kas bulan ini", 14, bold=True),
                           txt(f"Kekurangan {rupiah(kurang)}", 12, P["redup"])],
                          spacing=1, expand=True),
                ft.Icon(I("CHEVRON_RIGHT"), color=P["redup"])], spacing=12),
                on_click=lihat, border=ft.border.all(1, op(C_KELUAR, 0.4)))

        # ---- kartu putra / putri
        def kartu_g(g):
            r = store.ringkasan(g)
            w = warna_g(g)
            tgt, pct = store.target(g), store.persen_target(g)
            saldo = ft.Text(rupiah(0), size=24, weight=ft.FontWeight.BOLD, color=w)
            rv.hitung_naik(saldo, r["saldo"])

            kepala_g = ft.Row([
                ft.Container(ft.Icon(I("MAN" if g == PUTRA else "WOMAN"), color=w),
                             padding=8, border_radius=14, bgcolor=op(w, 0.16)),
                ft.Column([txt(f"Santri {label_gender(g)}", 15, bold=True),
                           txt(f"{len(store.daftar_santri(g))} santri", 12, P["redup"])],
                          spacing=0, expand=True),
                pil("SALDO", w)])

            def sel(label, nilai, warna):
                return ft.Column([txt(label, 11, P["redup"]),
                                  txt(rupiah(nilai), 13, warna, True)], spacing=0, expand=True)

            isi = [kepala_g, saldo,
                   ft.Row([sel("Pemasukan", r["masuk"], C_MASUK),
                           sel("Pengeluaran", r["keluar"], C_KELUAR)])]

            def bar_progres(nilai_pct, warna):
                lebar = lebar_bar()
                isi_bar = ft.Container(width=0, height=12, border_radius=6, bgcolor=warna,
                                       animate=ft.Animation(1200, ft.AnimationCurve.EASE_OUT))
                rv.bar(isi_bar, lebar * min(nilai_pct, 100) / 100)
                return ft.Container(content=isi_bar, width=lebar, height=12, border_radius=6,
                                    bgcolor=op(warna, 0.16),
                                    alignment=ft.alignment.center_left)

            if tgt > 0:
                tercapai = pct >= 100
                piala = ft.Container(ft.Icon(I("EMOJI_EVENTS"), color=P["emas"], size=20),
                                     scale=1, animate_scale=ft.Animation(
                                         700, ft.AnimationCurve.EASE_IN_OUT))
                if tercapai:
                    rv.ulang(lambda i: (setattr(piala, "scale", 1.35 if i % 2 == 0 else 1),
                                        safe_update(piala)), jeda=0.8)
                isi += [ft.Row([
                    ft.Row([piala if tercapai else ft.Icon(I("FLAG"), color=w, size=18),
                            txt("Target kas", 12, bold=True)], spacing=6),
                    txt("Target tercapai!" if tercapai else f"{pct:.0f}% dari target", 12,
                        P["emas"] if tercapai else w, True)],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                    bar_progres(pct, w),
                    txt(f"Terkumpul {rupiah(r['masuk'])} dari {rupiah(tgt)}", 11, P["redup"])]
            else:
                isi.append(txt("Target belum diatur (menu Setelan).", 11, P["redup"],
                               italic=True))

            batas = store.batas(g)
            if batas > 0:
                pakai = store.terpakai_bulan_ini(g)
                p2 = pakai / batas * 100
                warna_b = C_KELUAR if p2 >= 100 else (P["emas"] if p2 >= 80 else C_MASUK)
                isi += [ft.Row([txt("Pengeluaran bulan ini", 12, bold=True),
                                txt(f"{rupiah(pakai)} / {rupiah(batas)}", 11, warna_b, True)],
                               alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                        bar_progres(p2, warna_b)]
                if p2 >= 100:
                    isi.append(txt("Batas pengeluaran bulan ini terlampaui!", 11, C_KELUAR, True))
            return kartu(ft.Column(isi, spacing=8),
                         border=ft.border.only(left=ft.BorderSide(5, w)))

        terbaru = store.daftar_tx()[:5]
        daftar = [rv.wrap(tx_tile(t)) for t in terbaru] or [
            txt("Belum ada catatan. Tekan tombol Catat Kas.", 13, P["judul_sub"])]

        konten = [ft.Container(height=6), kepala, rv.wrap(hero)]
        if kartu_tunggak:
            konten.append(rv.wrap(kartu_tunggak))
        konten += [rv.wrap(kartu_g(PUTRA)), rv.wrap(kartu_g(PUTRI)),
                   judul("Catatan Terbaru"), *daftar, spacer()]
        return kolom(*konten)

    # ============================================= TILE TRANSAKSI
    def tx_tile(t, menu=False):
        masuk = t["jenis"] == MASUK
        w = C_MASUK if masuk else C_KELUAR
        kat = t.get("kategori") or "Lainnya"
        sub = f"{tgl_indo(t['tanggal'])}  •  {label_gender(t['gender'])}  •  {kat}"
        if t.get("santri_nama"):
            sub += f"  •  {t['santri_nama']}"
        kanan = [txt(("+ " if masuk else "- ") + rupiah(t["jumlah"]), 14, w, True)]
        if menu:
            kanan.append(ft.PopupMenuButton(items=[
                ft.PopupMenuItem(text="Ubah", icon=I("EDIT"),
                                 on_click=lambda e, t=t: buka_form_tx(tx=t)),
                ft.PopupMenuItem(text="Hapus", icon=I("DELETE"),
                                 on_click=lambda e, t=t: hapus_tx(t))]))
        return kartu(ft.Row([
            ft.Container(ft.Icon(I(KAT_IKON.get(kat, "MORE_HORIZ")), color=w, size=20),
                         padding=8, border_radius=14, bgcolor=op(w, 0.16)),
            ft.Column([txt(t["keterangan"] or "(tanpa keterangan)", 14,
                           weight=ft.FontWeight.W_600, max_lines=2,
                           overflow=ft.TextOverflow.ELLIPSIS),
                       txt(sub, 11, P["redup"])], spacing=2, expand=True),
            *kanan], spacing=10, vertical_alignment=ft.CrossAxisAlignment.CENTER),
            padding=ft.padding.only(left=12, right=6 if menu else 12, top=10, bottom=10),
            border=ft.border.only(left=ft.BorderSide(5, warna_g(t["gender"]))))

    def hapus_tx(t):
        def aksi():
            store.hapus_tx(t["id"])
            toast("Catatan dihapus")
            render()
        konfirmasi("Hapus catatan?",
                   f"{t['keterangan'] or 'Catatan'} - {rupiah(t['jumlah'])}", aksi)

    # ======================================================== KAS
    def rentang_periode():
        p = state["periode"]
        if p == "bulan":
            return rentang_bulan()
        if p == "lalu":
            return rentang_bulan(geser=-1)
        return None, None

    def view_kas(rv):
        g = None if state["f_gender"] == "semua" else state["f_gender"]
        j = None if state["f_jenis"] == "semua" else state["f_jenis"]
        dari, sampai = rentang_periode()
        r = store.ringkasan(g, dari, sampai)

        def set_f(k):
            def f(v):
                state[k] = v
                render()
            return f

        def isi_daftar(animasi):
            data = store.daftar_tx(g, j, dari, sampai, state["cari_kas"])
            if not data:
                return [kosong("RECEIPT_LONG", "Tidak ada catatan")]
            return [rv.wrap(tx_tile(t, True)) if animasi else tx_tile(t, True) for t in data]

        daftar_box = ft.Column(isi_daftar(True), spacing=12)

        def saat_cari(e):
            state["cari_kas"] = e.control.value or ""
            daftar_box.controls = isi_daftar(False)
            safe_update(daftar_box)

        ringkas = kartu(ft.Row([
            ft.Column([txt("Pemasukan", 11, P["redup"]), txt(rupiah(r["masuk"]), 13, C_MASUK, True)],
                      spacing=0, expand=True),
            ft.Column([txt("Pengeluaran", 11, P["redup"]), txt(rupiah(r["keluar"]), 13, C_KELUAR, True)],
                      spacing=0, expand=True),
            ft.Column([txt("Saldo", 11, P["redup"]), txt(rupiah(r["saldo"]), 13, P["brand"], True)],
                      spacing=0, expand=True)]))
        cari = ft.TextField(hint_text="Cari keterangan / nama / kategori", border_radius=16,
                            prefix_icon=I("SEARCH"), dense=True, value=state["cari_kas"],
                            on_change=saat_cari, filled=True,
                            bgcolor=op(P["kartu"], P["kartu_op"]))
        return kolom(
            ft.Container(height=4), judul("Daftar Kas", "Pemasukan & pengeluaran"), cari,
            segmented([("semua", "Semua"), (PUTRA, "Putra"), (PUTRI, "Putri")],
                      state["f_gender"], set_f("f_gender")),
            segmented([("semua", "Semua"), (MASUK, "Pemasukan"), (KELUAR, "Pengeluaran")],
                      state["f_jenis"], set_f("f_jenis")),
            segmented([("semua", "Semua waktu"), ("bulan", "Bulan ini"), ("lalu", "Bulan lalu")],
                      state["periode"], set_f("periode")),
            rv.wrap(ringkas), daftar_box, spacer())

    # ============================================== FORM TRANSAKSI
    def buka_form_tx(tx=None, gender=None, jenis=MASUK, santri_id=None, jumlah=0):
        state["form"] = lambda rv: form_tx(rv, tx, gender, jenis, santri_id, jumlah)
        render()

    def form_tx(rv, tx, gender, jenis, santri_id, jumlah):
        edit = tx is not None
        v = {"g": tx["gender"] if edit else (gender or (
                 PUTRA if state["f_gender"] == "semua" else state["f_gender"])),
             "j": tx["jenis"] if edit else jenis,
             "tgl": tx["tanggal"] if edit else date.today().isoformat(),
             "sid": (tx.get("santri_id") if edit else santri_id) or "-",
             "kat": (tx.get("kategori") if edit else None)}
        s0 = store.santri(santri_id) if (santri_id and not edit) else None
        if s0 and not v["kat"]:
            v["kat"] = "Iuran Kas"

        tf_jumlah = ft.TextField(
            label="Jumlah (Rp)", prefix_text="Rp ", keyboard_type=ft.KeyboardType.NUMBER,
            value=str(tx["jumlah"] if edit else (jumlah or "")), border_radius=14)
        tf_ket = ft.TextField(
            label="Keterangan", border_radius=14, multiline=True, min_lines=1, max_lines=3,
            value=tx["keterangan"] if edit else (f"Iuran kas - {s0['nama']}" if s0 else ""))
        err = txt("", 12, C_KELUAR)

        def opsi_santri():
            return [ft.dropdown.Option(key="-", text="- Umum / tanpa nama santri -")] + [
                ft.dropdown.Option(key=s["id"], text=s["nama"])
                for s in store.daftar_santri(v["g"])]

        def opsi_kat():
            daftar = KATEGORI_MASUK if v["j"] == MASUK else KATEGORI_KELUAR
            return [ft.dropdown.Option(key=k, text=k) for k in daftar]

        dd = ft.Dropdown(label="Dari santri (opsional)", options=opsi_santri(),
                         border_radius=14)
        dd.value = v["sid"] if store.santri(v["sid"]) else "-"
        dd_kat = ft.Dropdown(label="Kategori", options=opsi_kat(), border_radius=14)
        valid = KATEGORI_MASUK if v["j"] == MASUK else KATEGORI_KELUAR
        dd_kat.value = v["kat"] if v["kat"] in valid else valid[0]
        v["kat"] = dd_kat.value

        def saat_santri(e):
            v["sid"] = dd.value or "-"
            s = store.santri(v["sid"])
            if s:
                if not parse_uang(tf_jumlah.value) and s["iuran"]:
                    tf_jumlah.value = str(s["iuran"])
                if not tf_ket.value.strip():
                    tf_ket.value = f"Iuran kas - {s['nama']}"
                if v["j"] == MASUK:
                    dd_kat.value = v["kat"] = "Iuran Kas"
                page.update()
        dd.on_change = saat_santri
        dd_kat.on_change = lambda e: v.update(kat=dd_kat.value)

        def saat_gender(val):
            v["g"] = val
            dd.options = opsi_santri()
            dd.value, v["sid"] = "-", "-"
            page.update()

        def saat_jenis(val):
            v["j"] = val
            dd_kat.options = opsi_kat()
            dd_kat.value = v["kat"] = (KATEGORI_MASUK if val == MASUK else KATEGORI_KELUAR)[0]
            page.update()

        btn_tgl = ft.OutlinedButton(text=tgl_indo(v["tgl"]), icon=I("CALENDAR_MONTH"))

        def buka_tgl(e):
            def ok(ev):
                d = ev.control.value
                if d:
                    v["tgl"] = d.date().isoformat() if hasattr(d, "date") else str(d)[:10]
                    btn_tgl.text = tgl_indo(v["tgl"])
                    page.update()
            page.open(ft.DatePicker(first_date=datetime(2020, 1, 1),
                                    last_date=datetime(2040, 12, 31),
                                    value=datetime.fromisoformat(v["tgl"]), on_change=ok))
        btn_tgl.on_click = buka_tgl

        def simpan(e):
            j = parse_uang(tf_jumlah.value)
            if j <= 0:
                err.value = "Jumlah harus lebih dari 0."
                page.update()
                return
            sid = v["sid"] if v["sid"] != "-" else None
            if edit:
                store.ubah_tx(tx["id"], v["g"], v["j"], j, tf_ket.value, v["tgl"], sid, v["kat"])
            else:
                store.tambah_tx(v["g"], v["j"], j, tf_ket.value, v["tgl"], sid, v["kat"])
            toast("Tersimpan")
            tutup_form()

        return kolom(
            ft.Container(height=4),
            ft.Row([ft.IconButton(I("ARROW_BACK"), icon_color=P["judul"],
                                  on_click=lambda e: tutup_form()),
                    judul("Ubah Catatan" if edit else "Catat Kas Baru")]),
            rv.wrap(kartu(ft.Column([
                txt("Untuk siapa?", 12, P["redup"]),
                segmented([(PUTRA, "Santri Putra"), (PUTRI, "Santri Putri")], v["g"], saat_gender),
                txt("Jenis", 12, P["redup"]),
                segmented([(MASUK, "Pemasukan"), (KELUAR, "Pengeluaran")], v["j"], saat_jenis),
                dd, dd_kat, tf_jumlah, tf_ket, btn_tgl, err,
                tombol_utama("Simpan", "CHECK", simpan)], spacing=10))),
            spacer())

    # ====================================================== SANTRI
    def view_santri(rv):
        g = state["s_gender"]
        w = warna_g(g)

        def set_g(val):
            state["s_gender"] = val
            render()

        def set_status(val):
            state["s_status"] = val
            render()

        def terfilter():
            hasil = []
            for s in store.daftar_santri(g, state["cari_santri"]):
                lunas = s["iuran"] > 0 and store.bayar_bulan_ini(s["id"]) >= s["iuran"]
                belum = s["iuran"] > 0 and not lunas
                if state["s_status"] == "belum" and not belum:
                    continue
                if state["s_status"] == "lunas" and not lunas:
                    continue
                hasil.append(s)
            return hasil

        def kartu_santri(s):
            bayar_ini = store.bayar_bulan_ini(s["id"])
            if s["iuran"] <= 0:
                chip = pil("Kas belum diatur", P["redup"])
            elif bayar_ini >= s["iuran"]:
                chip = pil("Lunas bulan ini", C_MASUK)
            else:
                chip = pil(f"Kurang {rupiah(s['iuran'] - bayar_ini)}", C_KELUAR)
            return kartu(ft.Row([
                ft.Container(txt(s["nama"][:1].upper(), 18, CREAM, True), width=42, height=42,
                             border_radius=21, bgcolor=w, alignment=ft.alignment.center),
                ft.Column([txt(s["nama"], 15, bold=True, max_lines=1,
                               overflow=ft.TextOverflow.ELLIPSIS),
                           txt(f"Kas: {rupiah(s['iuran'])}", 12, P["redup"]), chip],
                          spacing=2, expand=True),
                ft.IconButton(I("PAYMENTS"), icon_color=C_MASUK, tooltip="Catat bayar kas",
                              on_click=lambda e, s=s: buka_form_tx(
                                  gender=s["gender"], jenis=MASUK, santri_id=s["id"],
                                  jumlah=max(s["iuran"] - store.bayar_bulan_ini(s["id"]), 0)
                                  or s["iuran"])),
                ft.PopupMenuButton(items=[
                    ft.PopupMenuItem(text="Detail & riwayat", icon=I("HISTORY"),
                                     on_click=lambda e, s=s: buka_detail(s["id"])),
                    ft.PopupMenuItem(text="Ubah", icon=I("EDIT"),
                                     on_click=lambda e, s=s: buka_form_santri(s)),
                    ft.PopupMenuItem(text="Hapus", icon=I("DELETE"),
                                     on_click=lambda e, s=s: hapus_santri(s))])],
                spacing=10, vertical_alignment=ft.CrossAxisAlignment.CENTER),
                padding=ft.padding.only(left=12, right=4, top=10, bottom=10),
                border=ft.border.only(left=ft.BorderSide(5, w)),
                on_click=lambda e, s=s: buka_detail(s["id"]))

        def isi_daftar(animasi):
            d = terfilter()
            if not d:
                return [kosong("GROUPS", f"Tidak ada santri {label_gender(g).lower()}",
                               "Tekan tombol Santri Baru")]
            return [rv.wrap(kartu_santri(s)) if animasi else kartu_santri(s) for s in d]

        daftar_box = ft.Column(isi_daftar(True), spacing=12)

        def saat_cari(e):
            state["cari_santri"] = e.control.value or ""
            daftar_box.controls = isi_daftar(False)
            safe_update(daftar_box)

        semua = store.daftar_santri(g)
        total_kas = sum(s["iuran"] for s in semua)
        cari = ft.TextField(hint_text="Cari nama santri", border_radius=16, dense=True,
                            prefix_icon=I("SEARCH"), value=state["cari_santri"],
                            on_change=saat_cari, filled=True,
                            bgcolor=op(P["kartu"], P["kartu_op"]))
        return kolom(
            ft.Container(height=4), judul("Daftar Santri", "Atur nama & jumlah kas"), cari,
            segmented([(PUTRA, "Putra"), (PUTRI, "Putri")], g, set_g),
            segmented([("semua", "Semua"), ("belum", "Belum bayar"), ("lunas", "Lunas")],
                      state["s_status"], set_status),
            ft.Row([pil(f"{len(semua)} santri", w),
                    pil(f"Kas/periode {rupiah(total_kas)}", w)], wrap=True),
            daftar_box, spacer())

    def hapus_santri(s):
        def aksi():
            store.hapus_santri(s["id"])
            toast("Santri dihapus (riwayat kas tetap tersimpan)")
            render()
        konfirmasi("Hapus santri?", f"{s['nama']} akan dihapus dari daftar.", aksi)

    def buka_form_santri(s=None):
        state["form"] = lambda rv: form_santri(rv, s)
        render()

    def form_santri(rv, s):
        edit = s is not None
        v = {"g": s["gender"] if edit else state["s_gender"]}
        tf_nama = ft.TextField(label="Nama santri", border_radius=14,
                               value=s["nama"] if edit else "",
                               capitalization=ft.TextCapitalization.WORDS)
        tf_iuran = ft.TextField(
            label="Jumlah kas per periode (Rp)", prefix_text="Rp ", border_radius=14,
            keyboard_type=ft.KeyboardType.NUMBER,
            value=str(s["iuran"] if edit else (store.iuran_standar(v["g"]) or "")))
        err = txt("", 12, C_KELUAR)

        def saat_gender(val):
            v["g"] = val
            if not edit:
                tf_iuran.value = str(store.iuran_standar(val) or "")
            page.update()

        def simpan(e):
            nama = tf_nama.value.strip()
            if not nama:
                err.value = "Nama santri wajib diisi."
                page.update()
                return
            iuran = parse_uang(tf_iuran.value)
            if edit:
                store.ubah_santri(s["id"], nama, v["g"], iuran)
            else:
                store.tambah_santri(nama, v["g"], iuran)
            state["s_gender"] = v["g"]
            toast("Data santri tersimpan")
            tutup_form()

        return kolom(
            ft.Container(height=4),
            ft.Row([ft.IconButton(I("ARROW_BACK"), icon_color=P["judul"],
                                  on_click=lambda e: tutup_form()),
                    judul("Ubah Santri" if edit else "Santri Baru")]),
            rv.wrap(kartu(ft.Column([
                tf_nama,
                segmented([(PUTRA, "Santri Putra"), (PUTRI, "Santri Putri")], v["g"],
                          saat_gender),
                tf_iuran, err, tombol_utama("Simpan", "CHECK", simpan)], spacing=10))),
            spacer())

    # ---- detail & riwayat satu santri
    def buka_detail(sid):
        state["form"] = lambda rv: view_detail(rv, sid)
        render()

    def view_detail(rv, sid):
        s = store.santri(sid)
        if not s:
            state["form"] = None
            return view_santri(rv)
        w = warna_g(s["gender"])
        status = store.status_bulanan(sid, 6)
        chips = ft.Row([
            ft.Column([ft.Container(ft.Icon(I("CHECK" if lunas else "CLOSE"), color=CREAM,
                                            size=18), width=36, height=36, border_radius=18,
                                    bgcolor=C_MASUK if lunas else op(P["redup"], 0.5),
                                    alignment=ft.alignment.center),
                       txt(bln, 11, P["redup"])],
                      horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=4)
            for bln, _, lunas in status], alignment=ft.MainAxisAlignment.SPACE_AROUND)
        riwayat = [rv.wrap(tx_tile(t)) for t in store.tx_santri(sid)] or [
            kosong("RECEIPT_LONG", "Belum ada pembayaran")]
        return kolom(
            ft.Container(height=4),
            ft.Row([ft.IconButton(I("ARROW_BACK"), icon_color=P["judul"],
                                  on_click=lambda e: tutup_form()),
                    judul("Kartu Kas Santri")]),
            rv.wrap(kartu(ft.Column([
                ft.Row([ft.Container(txt(s["nama"][:1].upper(), 24, CREAM, True), width=56,
                                     height=56, border_radius=28, bgcolor=w,
                                     alignment=ft.alignment.center),
                        ft.Column([txt(s["nama"], 18, bold=True),
                                   txt(f"Santri {label_gender(s['gender'])}", 12, w, True),
                                   txt(f"Kas per periode {rupiah(s['iuran'])}", 12, P["redup"])],
                                  spacing=1, expand=True)], spacing=12),
                ft.Divider(color=op(P["emas"], 0.3)),
                txt("Status 6 bulan terakhir", 12, P["redup"]), chips,
                txt(f"Total sudah dibayar: {rupiah(store.total_bayar(sid))}", 13, C_MASUK, True),
                ft.Row([tombol_tonal("Catat bayar", "PAYMENTS",
                                     lambda e: buka_form_tx(gender=s["gender"], jenis=MASUK,
                                                            santri_id=sid, jumlah=s["iuran"])),
                        tombol_tonal("Ubah", "EDIT", lambda e: buka_form_santri(s))],
                       wrap=True)], spacing=10),
                border=ft.border.only(left=ft.BorderSide(5, w)))),
            judul("Riwayat Pembayaran"), *riwayat, spacer())

    # ====================================================== GRAFIK
    def view_grafik(rv):
        metrik = state["metrik"]
        nama_metrik = "Pemasukan" if metrik == MASUK else "Pengeluaran"
        rp, ri = store.ringkasan(PUTRA), store.ringkasan(PUTRI)
        nilai_putra, nilai_putri = rp[metrik], ri[metrik]

        def set_m(val):
            state["metrik"] = val
            render()

        def legenda(*items):
            return ft.Row([ft.Row([ft.Container(width=12, height=12, border_radius=6,
                                                bgcolor=c), txt(t, 12)], spacing=6)
                           for t, c in items], spacing=16, wrap=True)

        def sumbu_y(maks):
            return ft.ChartAxis(
                labels=[ft.ChartAxisLabel(value=maks * i / 4,
                                          label=ft.Text(compact(maks * i / 4), size=10,
                                                        color=P["redup"]))
                        for i in range(5)], labels_size=46)

        grid = ft.ChartGridLines(color=op(P["teks"], 0.10), width=1, dash_pattern=[4, 4])
        tip = op("#2B1D18", 0.92)

        # ---- lingkaran Putra vs Putri
        total = nilai_putra + nilai_putri
        gaya = ft.TextStyle(size=14, color="#FFFFFF", weight=ft.FontWeight.BOLD)
        if total > 0:
            def seksi(nilai, warna):
                return ft.PieChartSection(value=nilai, color=warna, radius=62,
                                          title=f"{nilai / total * 100:.0f}%", title_style=gaya)
            pie = ft.PieChart(sections=[seksi(nilai_putra, C_PUTRA), seksi(nilai_putri, C_PUTRI)],
                              sections_space=3, center_space_radius=38, height=220)

            def hover(e):
                for i, sec in enumerate(pie.sections):
                    sec.radius = 74 if i == getattr(e, "section_index", -1) else 62
                safe_update(pie)
            pie.on_chart_event = hover
        else:
            pie = ft.PieChart(sections=[ft.PieChartSection(
                value=1, color=op(P["teks"], 0.14), radius=62, title="Belum ada data",
                title_style=ft.TextStyle(size=11, color=P["redup"]))],
                center_space_radius=38, height=220)
        k_pie = kartu(ft.Column([
            txt(f"{nama_metrik}: Putra vs Putri", 15, bold=True), pie,
            legenda((f"Putra {rupiah(nilai_putra)}", C_PUTRA),
                    (f"Putri {rupiah(nilai_putri)}", C_PUTRI))]))

        # ---- donat per kategori
        kat = store.per_kategori(metrik)
        if kat:
            tot_k = sum(v for _, v in kat)
            sek = [ft.PieChartSection(value=v, color=KAT_WARNA[i % len(KAT_WARNA)], radius=48,
                                      title=f"{v / tot_k * 100:.0f}%" if v / tot_k >= 0.06 else "",
                                      title_style=gaya) for i, (_, v) in enumerate(kat)]
            donat = ft.PieChart(sections=sek, sections_space=2, center_space_radius=48,
                                height=220)
            rincian = [ft.Row([ft.Container(width=12, height=12, border_radius=6,
                                            bgcolor=KAT_WARNA[i % len(KAT_WARNA)]),
                               txt(k, 12, expand=True), txt(rupiah(v), 12, bold=True)],
                              spacing=8) for i, (k, v) in enumerate(kat)]
            isi_kat = [donat, *rincian]
        else:
            isi_kat = [kosong("DONUT_LARGE", "Belum ada data kategori")]
        k_kat = kartu(ft.Column([txt(f"{nama_metrik} per Kategori", 15, bold=True), *isi_kat],
                                spacing=8))

        # ---- balok
        nilai = [rp["masuk"], rp["keluar"], ri["masuk"], ri["keluar"]]
        maks = nice_max(max(nilai))

        def rod(y, warna):
            return ft.BarChartRod(from_y=0, to_y=y, width=22, color=warna, tooltip=rupiah(y),
                                  border_radius=ft.border_radius.only(top_left=6, top_right=6))

        def label_x(nilai_x, teks, warna):
            return ft.ChartAxisLabel(value=nilai_x, label=ft.Container(
                txt(teks, 13, warna, True), padding=ft.padding.only(top=6)))

        bar = ft.BarChart(
            bar_groups=[
                ft.BarChartGroup(x=0, bars_space=6,
                                 bar_rods=[rod(rp["masuk"], C_MASUK), rod(rp["keluar"], C_KELUAR)]),
                ft.BarChartGroup(x=1, bars_space=6,
                                 bar_rods=[rod(ri["masuk"], C_MASUK), rod(ri["keluar"], C_KELUAR)])],
            left_axis=sumbu_y(maks),
            bottom_axis=ft.ChartAxis(labels=[label_x(0, "Putra", C_PUTRA),
                                             label_x(1, "Putri", C_PUTRI)], labels_size=34),
            horizontal_grid_lines=grid, min_y=0, max_y=maks, interactive=True,
            tooltip_bgcolor=tip, height=250)
        k_bar = kartu(ft.Column([
            txt("Pemasukan vs Pengeluaran", 15, bold=True), bar,
            legenda(("Pemasukan", C_MASUK), ("Pengeluaran", C_KELUAR))]))

        # ---- garis
        bln_putra = store.bulanan(PUTRA, metrik)
        bln_putri = store.bulanan(PUTRI, metrik)
        maks_g = nice_max(max([x[1] for x in bln_putra + bln_putri] + [0]))

        def seri(data, warna):
            kw = dict(data_points=[ft.LineChartDataPoint(i, y) for i, (_, y) in enumerate(data)],
                      stroke_width=3, color=warna, curved=True, stroke_cap_round=True,
                      below_line_bgcolor=op(warna, 0.12))
            try:
                return ft.LineChartData(point=True, **kw)
            except Exception:
                return ft.LineChartData(**kw)

        garis = ft.LineChart(
            data_series=[seri(bln_putra, C_PUTRA), seri(bln_putri, C_PUTRI)],
            min_x=0, max_x=len(bln_putra) - 1, min_y=0, max_y=maks_g,
            left_axis=sumbu_y(maks_g),
            bottom_axis=ft.ChartAxis(labels=[
                ft.ChartAxisLabel(value=i, label=ft.Container(
                    txt(nm, 11, P["redup"]), padding=ft.padding.only(top=6)))
                for i, (nm, _) in enumerate(bln_putra)], labels_size=32),
            horizontal_grid_lines=grid, tooltip_bgcolor=tip, height=250)
        k_garis = kartu(ft.Column([
            txt(f"Tren {nama_metrik} 6 Bulan Terakhir", 15, bold=True), garis,
            legenda(("Putra", C_PUTRA), ("Putri", C_PUTRI))]))

        # ---- rekap bulanan (tabel)
        mp, kp = store.bulanan(PUTRA, MASUK), store.bulanan(PUTRA, KELUAR)
        mi, ki = store.bulanan(PUTRI, MASUK), store.bulanan(PUTRI, KELUAR)

        def sel(a, b, warna):
            return ft.Column([txt("+" + compact(a), 11, C_MASUK, True),
                              txt("-" + compact(b), 11, C_KELUAR, True)], spacing=0, expand=True,
                             horizontal_alignment=ft.CrossAxisAlignment.CENTER)

        baris = [ft.Row([txt("Bulan", 11, P["redup"], True, expand=True),
                         txt("Putra", 11, C_PUTRA, True, expand=True, text_align=ft.TextAlign.CENTER),
                         txt("Putri", 11, C_PUTRI, True, expand=True, text_align=ft.TextAlign.CENTER)])]
        for i in range(len(mp) - 1, -1, -1):
            baris.append(ft.Divider(height=1, color=op(P["emas"], 0.25)))
            baris.append(ft.Row([txt(mp[i][0], 13, bold=True, expand=True),
                                 sel(mp[i][1], kp[i][1], C_PUTRA),
                                 sel(mi[i][1], ki[i][1], C_PUTRI)],
                                vertical_alignment=ft.CrossAxisAlignment.CENTER))
        k_rekap = kartu(ft.Column([txt("Rekap Bulanan", 15, bold=True),
                                   txt("Hijau = pemasukan, merah = pengeluaran", 11, P["redup"]),
                                   *baris], spacing=6))

        return kolom(
            ft.Container(height=4), judul("Grafik Kas", "Putra dibandingkan Putri"),
            segmented([(MASUK, "Pemasukan"), (KELUAR, "Pengeluaran")], metrik, set_m),
            rv.wrap(k_pie), rv.wrap(k_kat), rv.wrap(k_bar), rv.wrap(k_garis), rv.wrap(k_rekap),
            spacer())

    # =================================================== PENGATURAN
    def buka_galeri():
        state["form"] = lambda rv: form_galeri(rv)
        render()

    def buka_pin():
        state["form"] = lambda rv: form_pin(rv)
        render()

    def view_pengaturan(rv):
        def tf(label, nilai, uang=True):
            return ft.TextField(label=label, prefix_text="Rp " if uang else None,
                                border_radius=14, dense=True, value=str(nilai or ""),
                                keyboard_type=ft.KeyboardType.NUMBER if uang else None)

        def bagian(judul_, ikon, *isi, sub=None):
            k = [ft.Row([ft.Icon(I(ikon), color=P["emas"], size=20),
                         txt(judul_, 15, bold=True)], spacing=8)]
            if sub:
                k.append(txt(sub, 12, P["redup"]))
            return rv.wrap(kartu(ft.Column([*k, *isi], spacing=10)))

        # profil
        t_lembaga = ft.TextField(label="Nama pondok / kelas / lembaga", border_radius=14,
                                 dense=True, value=store.pref("lembaga"))
        t_bend = ft.TextField(label="Nama bendahara", border_radius=14, dense=True,
                              value=store.pref("bendahara"))

        def simpan_profil(e):
            store.set_pref(lembaga=t_lembaga.value.strip(), bendahara=t_bend.value.strip())
            toast("Profil disimpan")

        # tampilan
        def ganti_mode(val):
            store.set_pref(mode=val)
            pasang_wallpaper(animasi=False)

        def slider_kartu(e):
            store.set_pref(kartu_opasitas=int(e.control.value))
            pasang_wallpaper(animasi=False)

        def ganti_anim(e):
            store.set_pref(animasi=1 if e.control.value else 0)
            mulai_bubbles()
            toast("Animasi latar " + ("aktif" if e.control.value else "mati"))

        # angka
        t = {k: tf(l, store.setting(k)) for k, l in [
            ("target_putra", "Target kas Putra"), ("target_putri", "Target kas Putri"),
            ("batas_putra", "Batas pengeluaran/bulan Putra"),
            ("batas_putri", "Batas pengeluaran/bulan Putri"),
            ("awal_putra", "Saldo awal Putra"), ("awal_putri", "Saldo awal Putri"),
            ("iuran_putra", "Kas standar per santri Putra"),
            ("iuran_putri", "Kas standar per santri Putri")]}

        def simpan_angka(keys, pesan):
            def f(e):
                store.set_setting(**{k: parse_uang(t[k].value) for k in keys})
                toast(pesan)
            return f

        def terapkan(g):
            def aksi():
                nilai = parse_uang(t[f"iuran_{g}"].value)
                store.set_setting(**{f"iuran_{g}": nilai})
                n = store.terapkan_iuran(g, nilai)
                toast(f"Kas {n} santri {label_gender(g).lower()} diubah")
            konfirmasi("Terapkan ke semua?",
                       f"Jumlah kas semua santri {label_gender(g).lower()} diganti menjadi "
                       f"{rupiah(parse_uang(t[f'iuran_{g}'].value))}.", aksi)

        # laporan
        def salin(teks, pesan):
            def f(e):
                page.set_clipboard(teks())
                toast(pesan)
            return f

        tf_pulih = ft.TextField(label="Tempel kode cadangan di sini", multiline=True,
                                min_lines=2, max_lines=3, border_radius=14, dense=True)

        def pulihkan(e):
            def aksi():
                try:
                    store.import_json(tf_pulih.value)
                    toast("Data berhasil dipulihkan")
                    pasang_wallpaper(animasi=False)
                except Exception:
                    toast("Kode cadangan tidak valid", C_KELUAR)
            konfirmasi("Pulihkan data?", "Data saat ini akan diganti dengan cadangan.", aksi)

        def reset(e):
            def aksi():
                store.reset()
                toast("Semua data dihapus")
                render()
            konfirmasi("Hapus SEMUA data?", "Santri dan catatan kas akan hilang permanen.", aksi)

        return kolom(
            ft.Container(height=4), judul("Setelan", "Tampilan, target, keamanan, laporan"),
            bagian("Profil", "BADGE",
                   t_lembaga, t_bend, tombol_tonal("Simpan profil", "SAVE", simpan_profil),
                   sub="Tampil di Beranda dan laporan."),
            bagian("Tampilan & Wallpaper", "PALETTE",
                   txt("Mode warna", 12, P["redup"]),
                   segmented([("terang", "Terang Krem"), ("gelap", "Gelap Espresso")],
                             store.pref("mode"), ganti_mode),
                   tombol_tonal("Pilih wallpaper", "WALLPAPER", lambda e: buka_galeri()),
                   txt(f"Transparansi kartu: {store.pref('kartu_opasitas')}%", 12, P["redup"]),
                   ft.Slider(min=50, max=100, divisions=10, value=store.pref("kartu_opasitas"),
                             active_color=P["emas"], on_change_end=slider_kartu),
                   ft.Switch(label="Animasi gelembung emas di latar",
                             value=bool(store.pref("animasi")), on_change=ganti_anim,
                             active_color=P["emas"])),
            bagian("Target & Anggaran", "FLAG",
                   t["target_putra"], t["target_putri"], t["batas_putra"], t["batas_putri"],
                   t["awal_putra"], t["awal_putri"],
                   tombol_tonal("Simpan", "SAVE", simpan_angka(
                       ["target_putra", "target_putri", "batas_putra", "batas_putri",
                        "awal_putra", "awal_putri"], "Target & anggaran disimpan")),
                   sub="Target dibandingkan dengan total pemasukan. Batas pengeluaran "
                       "dihitung per bulan. Isi 0 untuk menonaktifkan."),
            bagian("Kas standar per santri", "PAYMENTS",
                   t["iuran_putra"], t["iuran_putri"],
                   tombol_tonal("Simpan", "SAVE", simpan_angka(
                       ["iuran_putra", "iuran_putri"], "Kas standar disimpan")),
                   ft.Row([ft.OutlinedButton("Terapkan ke semua Putra",
                                             on_click=lambda e: terapkan(PUTRA)),
                           ft.OutlinedButton("Terapkan ke semua Putri",
                                             on_click=lambda e: terapkan(PUTRI))], wrap=True),
                   sub="Dipakai otomatis saat menambah santri baru."),
            bagian("Keamanan", "LOCK",
                   txt("PIN aktif" if store.ada_pin() else "PIN belum diatur", 13,
                       C_MASUK if store.ada_pin() else P["redup"], True),
                   tombol_tonal("Atur / ubah / hapus PIN", "PASSWORD", lambda e: buka_pin()),
                   sub="Kunci aplikasi dengan PIN 4 angka."),
            bagian("Laporan & Cadangan", "SUMMARIZE",
                   tombol_tonal("Salin laporan (untuk WhatsApp)", "CONTENT_COPY",
                                salin(store.laporan_teks, "Laporan disalin. Tempel di WhatsApp.")),
                   tombol_tonal("Salin sebagai CSV (untuk Excel)", "TABLE_VIEW",
                                salin(store.csv_teks, "CSV disalin. Tempel di Excel/Sheets.")),
                   tombol_tonal("Salin cadangan data", "BACKUP",
                                salin(store.export_json, "Cadangan disalin. Simpan di tempat aman.")),
                   tf_pulih, tombol_tonal("Pulihkan dari cadangan", "RESTORE", pulihkan)),
            rv.wrap(kartu(ft.Column([
                txt("Zona berbahaya", 15, C_KELUAR, True),
                ft.OutlinedButton("Hapus semua data", icon=I("DELETE_FOREVER"), on_click=reset,
                                  style=ft.ButtonStyle(color=C_KELUAR))], spacing=10))),
            ft.Row([ft.Image(src="logo.png", width=40, height=40, border_radius=20),
                    txt(f"wearkananta v{VERSI}  •  Arkananta", 12, P["judul_sub"])],
                   alignment=ft.MainAxisAlignment.CENTER),
            spacer())

    # ---- galeri wallpaper
    picker = ft.FilePicker()

    def hasil_foto(e):
        try:
            if not e.files:
                return
            with open(e.files[0].path, "rb") as fh:
                data = fh.read()
            if len(data) > 6_000_000:
                toast("Foto terlalu besar (maks 6 MB). Pilih foto yang lebih kecil.", C_KELUAR)
                return
            store.simpan_foto(data)
            state["foto"] = store.foto_b64()
            store.set_pref(wallpaper="foto")
            pasang_wallpaper()
        except Exception:
            toast("Foto tidak bisa dibaca. Coba foto lain.", C_KELUAR)
    picker.on_result = hasil_foto
    page.overlay.append(picker)

    def form_galeri(rv):
        aktif = store.pref("wallpaper")

        def pilih_wp(wid):
            def f(e):
                store.set_pref(wallpaper=wid)
                pasang_wallpaper()
            return f

        def tile(wp):
            terpilih = wp["id"] == aktif
            return ft.Container(
                width=100, height=150, border_radius=16, ink=True, on_click=pilih_wp(wp["id"]),
                gradient=ft.LinearGradient(begin=ft.alignment.top_center,
                                           end=ft.alignment.bottom_center, colors=wp["warna"]),
                border=ft.border.all(3 if terpilih else 1,
                                     P["emas"] if terpilih else op("#FFFFFF", 0.5)),
                content=ft.Column([
                    ft.Container(ft.Icon(I("CHECK_CIRCLE"), color=P["emas"], size=24)
                                 if terpilih else None, padding=6),
                    ft.Container(ft.Text(wp["nama"], size=11, weight=ft.FontWeight.BOLD,
                                         color=CREAM if wp["gelap"] else "#3B2A25",
                                         text_align=ft.TextAlign.CENTER),
                                 padding=6, alignment=ft.alignment.center)],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    horizontal_alignment=ft.CrossAxisAlignment.END))

        def pilih_foto(e):
            try:
                picker.pick_files(allow_multiple=False, file_type=ft.FilePickerFileType.IMAGE)
            except Exception:
                toast("Pemilih foto tidak tersedia", C_KELUAR)

        def hapus_foto(e):
            store.hapus_foto()
            state["foto"] = None
            if store.pref("wallpaper") == "foto":
                store.set_pref(wallpaper="krem")
            pasang_wallpaper()

        def slider_foto(e):
            store.set_pref(gelap_foto=int(e.control.value))
            pasang_wallpaper(animasi=False)

        foto_tile = ft.Container(
            width=100, height=150, border_radius=16, ink=True, on_click=pilih_foto,
            bgcolor=op(P["kartu"], 0.9),
            border=ft.border.all(3 if aktif == "foto" else 1,
                                 P["emas"] if aktif == "foto" else op(P["emas"], 0.6)),
            content=ft.Column([ft.Icon(I("ADD_PHOTO_ALTERNATE"), color=P["emas"], size=34),
                               txt("Foto saya", 12, bold=True)],
                              alignment=ft.MainAxisAlignment.CENTER,
                              horizontal_alignment=ft.CrossAxisAlignment.CENTER))
        return kolom(
            ft.Container(height=4),
            ft.Row([ft.IconButton(I("ARROW_BACK"), icon_color=P["judul"],
                                  on_click=lambda e: tutup_form()),
                    judul("Wallpaper", "Pilih latar aplikasi")]),
            rv.wrap(kartu(ft.Column([
                txt("Warna cokelat bawaan", 13, bold=True),
                ft.Row([tile(w) for w in WALLPAPERS], wrap=True, spacing=10, run_spacing=10)],
                spacing=10))),
            rv.wrap(kartu(ft.Column([
                txt("Gunakan foto sendiri", 13, bold=True),
                ft.Row([foto_tile], wrap=True),
                txt(f"Gelapkan foto: {store.pref('gelap_foto')}%", 12, P["redup"]),
                ft.Slider(min=0, max=70, divisions=14, value=store.pref("gelap_foto"),
                          active_color=P["emas"], on_change_end=slider_foto),
                ft.OutlinedButton("Hapus foto wallpaper", icon=I("DELETE"),
                                  on_click=hapus_foto),
                txt("Gunakan foto ukuran maks 6 MB agar tetap lancar.", 11, P["redup"])],
                spacing=10))),
            spacer())

    # ---- PIN
    def form_pin(rv):
        ada = store.ada_pin()
        kw = dict(password=True, can_reveal_password=True, max_length=4,
                  keyboard_type=ft.KeyboardType.NUMBER, border_radius=14)
        t_lama = ft.TextField(label="PIN saat ini", **kw)
        t_baru = ft.TextField(label="PIN baru (4 angka)", **kw)
        t_ulang = ft.TextField(label="Ulangi PIN baru", **kw)
        err = txt("", 12, C_KELUAR)

        def gagal(pesan):
            err.value = pesan
            page.update()

        def simpan(e):
            if ada and not store.cek_pin(t_lama.value or ""):
                return gagal("PIN saat ini salah.")
            b = t_baru.value or ""
            if len(b) != 4 or not b.isdigit():
                return gagal("PIN baru harus 4 angka.")
            if b != (t_ulang.value or ""):
                return gagal("Ulangi PIN tidak sama.")
            store.set_pin(b)
            toast("PIN tersimpan. Aplikasi akan meminta PIN saat dibuka.")
            tutup_form()

        def hapus(e):
            if not store.cek_pin(t_lama.value or ""):
                return gagal("Isi PIN saat ini dengan benar untuk menghapus.")
            store.set_pin(None)
            toast("PIN dihapus")
            tutup_form()

        isi = ([t_lama] if ada else []) + [t_baru, t_ulang, err,
                                            tombol_utama("Simpan PIN", "CHECK", simpan)]
        if ada:
            isi.append(ft.OutlinedButton("Hapus PIN", icon=I("LOCK_OPEN"), on_click=hapus))
        return kolom(
            ft.Container(height=4),
            ft.Row([ft.IconButton(I("ARROW_BACK"), icon_color=P["judul"],
                                  on_click=lambda e: tutup_form()),
                    judul("PIN Keamanan", "Ubah PIN" if ada else "Atur PIN baru")]),
            rv.wrap(kartu(ft.Column(isi, spacing=10))), spacer())

    # ====================================================== SPLASH & KUNCI
    def gradien_gelap():
        return ft.LinearGradient(begin=ft.alignment.top_center, end=ft.alignment.bottom_center,
                                 colors=["#4E342E", "#2A1B16", "#150D0A"])

    def lencana_logo(ukuran):
        return ft.Container(
            ft.Image(src="logo.png", width=ukuran, height=ukuran, fit=ft.ImageFit.COVER),
            width=ukuran, height=ukuran, border_radius=ukuran / 2, bgcolor="#F7F7F7",
            clip_behavior=ft.ClipBehavior.ANTI_ALIAS)

    def splash():
        cincin = ft.Container(
            width=230, height=230, border_radius=115, scale=0.6, opacity=0,
            border=ft.border.all(3, "#E0B84C"), alignment=ft.alignment.center,
            animate_scale=ft.Animation(1100, ft.AnimationCurve.EASE_OUT_BACK),
            animate_opacity=ft.Animation(700, ft.AnimationCurve.EASE_IN),
            content=lencana_logo(196))
        garis = ft.Container(width=0, height=3, bgcolor="#E0B84C", border_radius=2,
                             animate=ft.Animation(900, ft.AnimationCurve.EASE_OUT))
        nama = ft.Container(ft.Text("wearkananta", size=32, weight=ft.FontWeight.BOLD,
                                    color=CREAM), opacity=0, offset=ft.Offset(0, 0.6),
                            animate_opacity=ft.Animation(800, ft.AnimationCurve.EASE_IN),
                            animate_offset=ft.Animation(800, ft.AnimationCurve.EASE_OUT))
        tag = ft.Container(ft.Text("Kas Santri Putra & Putri", size=14, color="#DCC9B7"),
                           opacity=0, offset=ft.Offset(0, 0.6),
                           animate_opacity=ft.Animation(1000, ft.AnimationCurve.EASE_IN),
                           animate_offset=ft.Animation(1000, ft.AnimationCurve.EASE_OUT))
        layar = ft.Container(
            expand=True, alignment=ft.alignment.center, gradient=gradien_gelap(),
            animate_opacity=ft.Animation(500, ft.AnimationCurve.EASE_IN),
            content=ft.Column([cincin, ft.Container(height=14), nama, garis, ft.Container(height=4),
                               tag], tight=True, spacing=6,
                              alignment=ft.MainAxisAlignment.CENTER,
                              horizontal_alignment=ft.CrossAxisAlignment.CENTER))
        page.add(layar)
        time.sleep(0.25)
        cincin.scale, cincin.opacity = 1, 1
        page.update()
        time.sleep(0.7)
        nama.opacity, nama.offset, garis.width = 1, ft.Offset(0, 0), 130
        page.update()
        time.sleep(0.5)
        tag.opacity, tag.offset = 1, ft.Offset(0, 0)
        page.update()
        time.sleep(0.4)
        cincin.scale = 1.08                     # denyut kecil sebelum masuk
        page.update()
        time.sleep(0.9)
        layar.opacity = 0
        page.update()
        time.sleep(0.5)

    def tampil_kunci():
        page.clean()
        page.floating_action_button = None
        nav.visible = False
        pin = {"v": ""}
        titik = [ft.Container(width=16, height=16, border_radius=8,
                              border=ft.border.all(2, "#E0B84C"),
                              animate_scale=ft.Animation(220, ft.AnimationCurve.EASE_OUT_BACK),
                              animate=ft.Animation(200, ft.AnimationCurve.EASE_OUT))
                 for _ in range(4)]
        kotak = ft.Container(ft.Row(titik, alignment=ft.MainAxisAlignment.CENTER, spacing=18),
                             animate_offset=ft.Animation(70, ft.AnimationCurve.LINEAR))
        status = ft.Text("Masukkan PIN", size=14, color="#DCC9B7")

        def gambar():
            for i, tt in enumerate(titik):
                tt.bgcolor = "#E0B84C" if i < len(pin["v"]) else None
                tt.scale = 1.3 if i == len(pin["v"]) - 1 else 1
            page.update()

        def getar():
            for dx in (0.12, -0.12, 0.09, -0.09, 0.04, 0):
                kotak.offset = ft.Offset(dx, 0)
                safe_update(kotak)
                time.sleep(0.07)

        def tekan(d):
            def f(e):
                c = e.control
                c.scale = 0.85
                safe_update(c)
                if d == "<":
                    pin["v"] = pin["v"][:-1]
                elif len(pin["v"]) < 4:
                    pin["v"] += str(d)
                gambar()
                time.sleep(0.08)
                c.scale = 1
                safe_update(c)
                if len(pin["v"]) == 4:
                    time.sleep(0.15)
                    if store.cek_pin(pin["v"]):
                        status.value = "Selamat datang"
                        status.color = "#E0B84C"
                        page.update()
                        time.sleep(0.5)
                        masuk_app()
                    else:
                        status.value = "PIN salah, coba lagi"
                        status.color = "#E58B80"
                        page.update()
                        getar()
                        pin["v"] = ""
                        gambar()
            return f

        def tombol_angka(d):
            if d == "":
                return ft.Container(width=76, height=76)
            return ft.Container(
                width=76, height=76, border_radius=38, alignment=ft.alignment.center,
                bgcolor=op("#FFFFFF", 0.10), ink=True, scale=1, on_click=tekan(d),
                animate_scale=ft.Animation(120, ft.AnimationCurve.EASE_OUT),
                content=ft.Icon(I("BACKSPACE_OUTLINED"), color=CREAM) if d == "<"
                else ft.Text(str(d), size=28, color=CREAM, weight=ft.FontWeight.W_500))

        baris = [ft.Row([tombol_angka(d) for d in b], alignment=ft.MainAxisAlignment.CENTER,
                        spacing=22) for b in ([1, 2, 3], [4, 5, 6], [7, 8, 9], ["", 0, "<"])]
        page.add(ft.Container(
            expand=True, gradient=gradien_gelap(), alignment=ft.alignment.center,
            content=ft.Column([lencana_logo(96), ft.Text("wearkananta", size=22, color=CREAM,
                                                          weight=ft.FontWeight.BOLD),
                               status, ft.Container(height=6), kotak, ft.Container(height=18),
                               *baris], spacing=16, tight=True,
                              horizontal_alignment=ft.CrossAxisAlignment.CENTER)))
        page.update()

    def masuk_app():
        page.clean()
        isi_wallpaper()
        page.add(root)
        nav.visible = True
        mulai_bubbles()
        render()

    # ------------------------------------------------------ mulai
    terapkan_tema()
    splash()
    page.clean()
    if store.ada_pin():
        tampil_kunci()
    else:
        masuk_app()


ft.app(target=main, assets_dir="assets")
