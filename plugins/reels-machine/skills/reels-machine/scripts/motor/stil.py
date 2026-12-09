"""Stil: renkler, yazı tipleri, zemin, kart ve yazı 'sprite'ları. Stiller stiller/<ad>.json dosyalarından okunur."""
import json
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from .ortak import FONT_DIR, H, STIL_DIR, W, desteklenen, font, font_yolu, hex2rgb, rgba, tr_upper


def _stil_klasorleri(proje=None):
    from .marka import kullanici_stil_klasoru
    k = []
    if proje:
        k.append(os.path.join(proje, "stiller"))
    k += [kullanici_stil_klasoru(), STIL_DIR]
    return k


LOGO_YERLERI = {
    "kapanis": "Kapanış sahnesinde, çağrının üstünde", "kapak": "Kapak görselinde",
    "filigran": "Her karede sol üstte küçük", "filigran_orta": "Her karede üst ortada küçük",
    "filigran_sag": "Her karede sağ üstte küçük", "filigran_alt": "Her karede altyazının altında küçük",
    "ilk_sahne": "Yalnızca ilk sahnede, üstte", "son": "Videonun son 1,5 saniyesinde üstte belirir",
    "gecis": "Her sahne geçişinde üstte kısa bir an", "damga": "Ortada çok soluk büyük logo (içeriğin arkasında)",
}


def _anahtar(s):
    """Stil adı eşleştirme: büyük/küçük harf, Türkçe karakter, boşluk ve tire önemsiz."""
    s = str(s).replace("I", "ı").replace("İ", "i").lower()
    for a, b in zip("çğıöşüâîû", "cgiosuaiu"):
        s = s.replace(a, b)
    return "".join(ch for ch in s if ch.isalnum())


def stil_coz(ad, proje=None):
    """Türkçe ya da İngilizce adı, takma adı veya dosya adını stilin dosya adına çevirir. Bulamazsa None."""
    hedef = _anahtar(ad)
    if not hedef:
        return None
    for dosya, d in stil_listesi(proje):
        adaylar = [dosya, d.get("ad", ""), d.get("ad_en", "")] + list(d.get("takma", []))
        if hedef in {_anahtar(x) for x in adaylar if x}:
            return dosya
    return None


def stil_yolu(ad, proje=None):
    ad = stil_coz(ad, proje) or ad
    for k in _stil_klasorleri(proje):
        y = os.path.join(k, ad + ".json")
        if os.path.exists(y):
            return y
    return None


def stil_listesi(proje=None):
    out, gorulen = [], set()
    for k in _stil_klasorleri(proje):
        if not os.path.isdir(k):
            continue
        for f in sorted(os.listdir(k)):
            if f.endswith(".json") and f[:-5] not in gorulen:
                gorulen.add(f[:-5])
                out.append((f[:-5], json.load(open(os.path.join(k, f), encoding="utf-8"))))
    return out


class Stil:
    def __init__(self, ad, proje=None):
        yol = stil_yolu(ad, proje)
        if not yol:
            secenek = ", ".join(f"{a} ({d.get('ad_en', d['ad'])})" for a, d in stil_listesi(proje))
            raise SystemExit(f"Stil bulunamadı: {ad}. Seçenekler: {secenek}")
        self.ad = os.path.basename(yol)[:-5]
        self.d = json.load(open(yol, encoding="utf-8"))
        self.r = {k: hex2rgb(v) for k, v in self.d["renk"].items()}
        self.r.setdefault("iyi", hex2rgb("#16A34A"))   # doğru / onay
        self.r.setdefault("kotu", hex2rgb("#E5484D"))  # yanlış / tehlike
        self.f = self.d["font"]
        self.alt = self.d["altyazi"]
        self._zemin = None
        self._sprite = {}
        for anahtar, spec in self.f.items():
            if not os.path.exists(font_yolu(spec[0])):
                raise SystemExit(f"Yazı tipi eksik: {spec[0]}")
        self.logo = None
        self.logo_yerleri = set(self.d.get("logo_yerleri", []))
        if self.d.get("logo") and os.path.exists(self.d["logo"]):
            self.logo = Image.open(self.d["logo"]).convert("RGBA")
        self._logo_cache = {}

    # ---------- logo ----------
    def logo_koy(self, c, cx, cy, h, a=1.0, etiket="logo", sol=None):
        if self.logo is None or a <= .01:
            return 0
        h = int(h)
        if h not in self._logo_cache:
            w = max(1, int(self.logo.width * h / self.logo.height))
            w = min(w, 600)
            self._logo_cache[h] = self.logo.resize((w, int(self.logo.height * w / self.logo.width)), Image.LANCZOS)
        im = self._logo_cache[h]
        if a < .99:
            im = im.copy()
            im.putalpha(im.getchannel("A").point(lambda v: int(v * a)))
        x, y = int(cx - im.width / 2 if sol is None else sol), int(cy - im.height / 2)
        c.im.paste(im, (x, y), im)
        c.log.append((x, y, x + im.width, y + im.height, etiket))
        return im.height

    # ---------- metin ----------
    def baslik_metni(self, s):
        return tr_upper(s) if self.d.get("buyuk_harf") else s

    def F(self, rol, boyut):
        return font(self.f[rol], boyut)

    def temiz(self, metin, rol):
        return desteklenen(metin, self.f[rol])

    def bicim(self, metin, rol):
        """Ekranda gerçekten çizilecek metin (desteklenmeyen karakterler atılmış, gerekiyorsa büyük harf)."""
        m = desteklenen(metin, self.f[rol]) or " "
        if rol in ("baslik", "rakam") and self.d.get("buyuk_harf"):
            m = tr_upper(m)
        return m

    def genislik(self, metin, rol, boyut):
        return self.F(rol, boyut).getlength(self.bicim(metin, rol))

    # ---------- zemin ----------
    def zemin(self):
        if self._zemin is None:
            self._zemin = self._zemin_ciz()
        return self._zemin

    def _zemin_ciz(self):
        z1, z2 = np.array(self.r["zemin"], float), np.array(self.r["zemin2"], float)
        tip = self.d.get("zemin", "duz")
        ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
        if tip == "gradyan":
            k = ((ys / H) * .75 + (xs / W) * .25)[..., None]
            arr = z1 * (1 - k) + z2 * k
        elif tip == "isik":
            d1 = np.sqrt(((xs - W * .2) / W) ** 2 + ((ys - H * .18) / H) ** 2)
            d2 = np.sqrt(((xs - W * .9) / W) ** 2 + ((ys - H * .85) / H) ** 2)
            k = np.clip(1 - d1 * 2.2, 0, 1) ** 2 * .8 + np.clip(1 - d2 * 2.4, 0, 1) ** 2 * .6
            arr = z1 + (z2 - z1) * k[..., None]
        else:
            arr = np.broadcast_to(z1, (H, W, 3)).copy()
        if tip in ("kagit", "film"):
            rng = np.random.default_rng(7)
            g = rng.normal(0, 7 if tip == "kagit" else 10, (H // 2, W // 2)).astype(np.float32)
            g = np.kron(g, np.ones((2, 2), np.float32))[:H, :W]
            arr = arr + g[..., None]
            if tip == "kagit":  # kenar kararması
                v = np.sqrt(((xs - W / 2) / (W / 2)) ** 2 + ((ys - H / 2) / (H / 2)) ** 2)
                arr = arr * (1 - .10 * np.clip(v - .6, 0, 1))[..., None]
        if tip == "film":
            v = np.sqrt(((xs - W / 2) / (W / 2)) ** 2 + ((ys - H / 2) / (H / 2)) ** 2)
            arr = arr * (1 - .45 * np.clip(v - .55, 0, 1))[..., None]
        arr = self._ozel_zemin(tip, arr, xs, ys, z1, z2)
        im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")
        im = self._ozel_zemin_ciz(tip, im)
        d = ImageDraw.Draw(im)
        if tip == "noktalar":
            for y in range(40, H, 54):
                for x in range(27 if (y // 54) % 2 else 54, W, 54):
                    d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=self.r["zemin2"])
        if tip == "kagit":  # üst-alt sütun çizgileri
            d.line([(60, 230), (W - 60, 230)], fill=self.r["cizgi"], width=4)
            d.line([(60, 242), (W - 60, 242)], fill=self.r["cizgi"], width=1)
        return im

    def _ozel_zemin(self, tip, arr, xs, ys, z1, z2):
        """Piksel düzeyinde çizilen zeminler (numpy)."""
        rng = np.random.default_rng(11)
        v1 = np.array(self.r["vurgu"], float)
        v2 = np.array(self.r["vurgu2"], float)
        if tip == "karatahta":
            arr = np.broadcast_to(z1, (H, W, 3)).copy()
            g = rng.normal(0, 5, (H // 3 + 1, W // 3 + 1)).astype(np.float32)
            arr += np.kron(g, np.ones((3, 3), np.float32))[:H, :W, None]
            leke = np.zeros((H, W), np.float32)
            for _ in range(9):  # silinmiş tebeşir izleri
                cx, cy = rng.uniform(0, W), rng.uniform(0, H)
                rx, ry = rng.uniform(150, 420), rng.uniform(60, 160)
                leke += np.exp(-(((xs - cx) / rx) ** 2 + ((ys - cy) / ry) ** 2)) * rng.uniform(.25, .6)
            arr += (np.clip(leke, 0, 1) * 22)[..., None]
        elif tip == "halftone":
            aci = np.arctan2(ys - H * .45, xs - W / 2)
            isin = (np.floor((aci + np.pi) / (np.pi / 14)) % 2)[..., None]
            arr = z1 * (1 - isin) + z2 * isin
        elif tip == "gunbatimi":
            ufuk = 1330
            k = np.clip(ys / ufuk, 0, 1)[..., None] ** 1.6
            arr = z1 * (1 - k) + z2 * k
            yer = ys > ufuk
            arr[yer] = z1 * .6
            r = 330
            d = np.sqrt((xs - W / 2) ** 2 + (ys - ufuk) ** 2)
            gunes = (d < r) & (ys < ufuk)
            kk = np.clip((ys - (ufuk - r)) / r, 0, 1)
            serit = ((ufuk - ys) % 46 < 46 * (1 - kk) * .85) | (kk < .45)
            renk = v2[None, None, :] * (1 - kk[..., None]) + v1[None, None, :] * kk[..., None]
            m = gunes & serit
            arr[m] = arr[m] * .45 + renk[m] * .55
            parilti = np.exp(-((d - r) / 90) ** 2) * (ys < ufuk) * .35
            arr += (v1 - arr) * parilti[..., None]
        elif tip == "aurora":
            arr = np.broadcast_to(z1, (H, W, 3)).copy()
            for (cx, cy, rx, ry, renk, g) in ((W * .15, H * .2, 520, 480, v1, .55), (W * .95, H * .45, 560, 520, v2, .5),
                                              (W * .35, H * .9, 620, 420, z2, .7)):
                k = np.exp(-(((xs - cx) / rx) ** 2 + ((ys - cy) / ry) ** 2)) * g
                arr += (renk - arr) * k[..., None]
            g = rng.normal(0, 4, (H // 2, W // 2)).astype(np.float32)
            arr += np.kron(g, np.ones((2, 2), np.float32))[:H, :W, None]
        elif tip == "luks":
            d1 = np.sqrt(((xs - W * .5) / W) ** 2 + ((ys - H * .35) / H) ** 2)
            k = np.clip(1 - d1 * 1.8, 0, 1) ** 2
            arr = z1 + (z2 - z1) * k[..., None]
        elif tip == "yildizli":
            arr = np.broadcast_to(z1, (H, W, 3)).copy()
            for (cx, cy, rx, ry, renk, g) in ((W * .8, H * .25, 520, 380, z2, .45), (W * .1, H * .75, 480, 420, v1, .18)):
                kk = np.exp(-(((xs - cx) / rx) ** 2 + ((ys - cy) / ry) ** 2)) * g
                arr += (renk - arr) * kk[..., None]
        elif tip == "dalga":
            k = np.clip(ys / H, 0, 1)[..., None]
            arr = z1 * (1 - k) + z2 * k
            for j, (yuk, gen, faz, renk, g) in enumerate(((1490, 40, .0, v2, .20), (1590, 50, 1.7, v2 * .5 + z2 * .5, .35),
                                                          (1710, 40, 3.1, z2, .55))):
                dalga_y = yuk + gen * np.sin(xs / W * np.pi * 2.2 + faz) + 18 * np.sin(xs / W * np.pi * 7 + faz * 2)
                m = (ys > dalga_y)[..., None]
                arr = np.where(m, arr * (1 - g) + renk * g, arr)
        elif tip == "cizgili":
            k = ((ys / H) * .8 + (xs / W) * .2)[..., None]
            arr = z1 * (1 - k) + z2 * k
            arr *= (1 - .06 * (((xs + ys) // 22) % 2 == 0))[..., None]
        return arr

    def _ozel_zemin_ciz(self, tip, im):
        """Vektör olarak çizilen zemin süsleri."""
        rng = np.random.default_rng(5)
        d = ImageDraw.Draw(im, "RGBA")
        cz = self.r["cizgi"]
        if tip == "karatahta":  # ahşap çerçeve
            for i, a in ((0, 1), (10, .5)):
                d.rectangle([i, i, W - 1 - i, H - 1 - i], outline=rgba(self.r["zemin2"], a), width=22 - i)
        elif tip == "halftone":
            for y in range(0, H, 34):
                for x in range(0 if (y // 34) % 2 else 17, W, 34):
                    k = max(abs(x - W / 2) / (W / 2), abs(y - H / 2) / (H / 2))
                    r = max(0, (k - .55) * 30)
                    if r > .6:
                        d.ellipse([x - r, y - r, x + r, y + r], fill=rgba(cz, .22))
        elif tip == "gunbatimi":  # perspektif zemin ızgarası
            ufuk, v2 = 1330, self.r["vurgu2"]
            for i in range(-14, 15):
                d.line([(W / 2 + i * 36, ufuk), (W / 2 + i * 260, H)], fill=rgba(cz, .55), width=2)
            yy = 0
            for j in range(12):
                yy = ufuk + (H - ufuk) * (j / 11) ** 2.1
                d.line([(0, yy), (W, yy)], fill=rgba(cz, .55), width=2)
        elif tip == "defter":
            for y in range(214, H, 66):
                d.line([(0, y), (W, y)], fill=rgba(cz, .55), width=2)
            d.line([(112, 0), (112, H)], fill=rgba(self.r["kotu"], .55), width=3)
            for y in (420, 960, 1500):
                d.ellipse([28, y - 22, 72, y + 22], fill=rgba(self.r["zemin2"], 1))
        elif tip == "piksel":
            for x in range(0, W, 40):
                d.line([(x, 0), (x, H)], fill=rgba(cz, .25), width=1)
            for y in range(0, H, 40):
                d.line([(0, y), (W, y)], fill=rgba(cz, .25), width=1)
            for _ in range(70):
                x, y = int(rng.integers(0, W // 40)) * 40, int(rng.integers(0, H // 40)) * 40
                renk = self.r["vurgu"] if rng.random() < .5 else self.r["vurgu2"]
                d.rectangle([x + 1, y + 1, x + 39, y + 39], fill=rgba(renk, float(rng.uniform(.08, .3))))
        elif tip == "yildizli":
            for _ in range(260):
                x, y = float(rng.uniform(0, W)), float(rng.uniform(0, H))
                r = float(rng.choice([1.2, 1.6, 2.2, 3.2], p=[.5, .3, .15, .05]))
                d.ellipse([x - r, y - r, x + r, y + r], fill=rgba(cz, float(rng.uniform(.35, 1))))
        elif tip == "izgara":
            for x in range(0, W, 36):
                d.line([(x, 0), (x, H)], fill=rgba(cz, .28 if x % 180 == 0 else .1), width=2 if x % 180 == 0 else 1)
            for y in range(0, H, 36):
                d.line([(0, y), (W, y)], fill=rgba(cz, .28 if y % 180 == 0 else .1), width=2 if y % 180 == 0 else 1)
        elif tip == "bokeh":
            katman = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            dk = ImageDraw.Draw(katman)
            palet = [self.r["vurgu"], self.r["vurgu2"], self.r["zemin2"]]
            for _ in range(38):
                x, y = float(rng.uniform(-60, W + 60)), float(rng.uniform(-60, H + 60))
                r = float(rng.uniform(30, 120))
                dk.ellipse([x - r, y - r, x + r, y + r], fill=rgba(palet[int(rng.integers(0, 3))], float(rng.uniform(.12, .35))))
            katman = katman.convert("RGBa").filter(ImageFilter.GaussianBlur(10)).convert("RGBA")  # koyu kenar olmasın
            im.paste(katman, (0, 0), katman)
            d = ImageDraw.Draw(im, "RGBA")
        elif tip == "konfeti":
            palet = [self.r["vurgu"], self.r["vurgu2"], self.r["iyi"], self.r["cizgi"]]
            for _ in range(140):
                x, y = float(rng.uniform(0, W)), float(rng.uniform(0, H))
                if 280 < y < 1460 and 70 < x < 1010:  # içerik ve altyazı alanına konfeti düşmez
                    continue
                w_, h_ = float(rng.uniform(10, 24)), float(rng.uniform(5, 10))
                aci = float(rng.uniform(0, np.pi))
                ca, sa = np.cos(aci), np.sin(aci)
                pts = [(x + ca * dx - sa * dy, y + sa * dx + ca * dy) for dx, dy in
                       ((-w_, -h_), (w_, -h_), (w_, h_), (-w_, h_))]
                d.polygon(pts, fill=rgba(palet[int(rng.integers(0, 4))], float(rng.uniform(.55, .95))))
        elif tip == "geometrik":
            adim = 180
            for gy in range(-1, H // adim + 2):
                for gx in range(-1, W // adim + 2):
                    x0, y0 = gx * adim + (adim / 2 if gy % 2 else 0), gy * adim
                    for tri in (((x0, y0), (x0 + adim, y0), (x0 + adim / 2, y0 + adim)),
                                ((x0 + adim / 2, y0 + adim), (x0 + adim, y0), (x0 + adim * 1.5, y0 + adim))):
                        ton = float(rng.uniform(-.06, .06))
                        renk = self.r["zemin2"] if ton > 0 else self.r["zemin"]
                        d.polygon(tri, fill=rgba(renk, abs(ton) * 9))
        elif tip == "luks":
            for i, w in ((44, 3), (58, 1)):
                d.rectangle([i, i, W - 1 - i, H - 1 - i], outline=rgba(cz, .8), width=w)
        return im

    # ---------- kart ----------
    def kart(self, d, box, a=1.0, dolgu=None, golge=None):
        x0, y0, x1, y1 = [int(v) for v in box]
        tip = self.d.get("kart", "yumusak")
        dolgu = dolgu or self.r["kart"]
        if tip == "brutal":
            off = 14
            d.rectangle([x0 + off, y0 + off, x1 + off, y1 + off], fill=rgba(golge or self.r["golge"], a))
            d.rectangle([x0, y0, x1, y1], fill=rgba(dolgu, a), outline=rgba(self.r["cizgi"], a), width=7)
        elif tip == "yumusak":
            d.rounded_rectangle([x0 + 4, y0 + 12, x1 + 4, y1 + 12], radius=44, fill=rgba(golge or self.r["golge"], a * .7))
            d.rounded_rectangle([x0, y0, x1, y1], radius=44, fill=rgba(dolgu, a))
        elif tip == "cam":
            d.rounded_rectangle([x0, y0, x1, y1], radius=28, fill=rgba(dolgu, a * .82), outline=rgba(self.r["cizgi"], a), width=3)
        elif tip == "cerceve":
            d.rectangle([x0, y0, x1, y1], fill=rgba(dolgu, a), outline=rgba(self.r["cizgi"], a), width=4)
            d.rectangle([x0 + 12, y0 + 12, x1 - 12, y1 - 12], outline=rgba(self.r["cizgi"], a * .5), width=1)
        elif tip == "cizgi":
            d.rounded_rectangle([x0, y0, x1, y1], radius=18, fill=rgba(dolgu, a), outline=rgba(self.r["cizgi"], a), width=5)
        elif tip == "tebesir":
            d.rectangle([x0, y0, x1, y1], fill=rgba(dolgu, a * .45))
            rng = np.random.default_rng((x0 * 7 + y0 * 13) % 9973)
            for _ in range(3):
                j = lambda: float(rng.uniform(-5, 5))
                pts = [(x0 + j(), y0 + j()), (x1 + j(), y0 + j()), (x1 + j(), y1 + j()), (x0 + j(), y1 + j()),
                       (x0 + j(), y0 + j())]
                d.line(pts, fill=rgba(self.r["cizgi"], a * .45), width=4)
        elif tip == "yapiskan":
            d.rectangle([x0 + 6, y0 + 16, x1 + 6, y1 + 16], fill=rgba(golge or self.r["golge"], a * .25))
            d.rectangle([x0, y0, x1, y1], fill=rgba(dolgu, a))
            d.polygon([(x1 - 60, y1), (x1, y1 - 60), (x1, y1)], fill=rgba(self.r["zemin"], a))
            d.polygon([(x1 - 60, y1), (x1, y1 - 60), (x1 - 60, y1 - 60)], fill=rgba(self.r["zemin2"], a))
            cx = (x0 + x1) / 2
            d.rectangle([cx - 90, y0 - 22, cx + 90, y0 + 22], fill=rgba(self.r["cizgi"], a * .35))
        elif tip == "piksel":
            k, off = 16, 12
            def kose(ox, oy):
                return [(x0 + k + ox, y0 + oy), (x1 - k + ox, y0 + oy), (x1 - k + ox, y0 + k + oy), (x1 + ox, y0 + k + oy),
                        (x1 + ox, y1 - k + oy), (x1 - k + ox, y1 - k + oy), (x1 - k + ox, y1 + oy), (x0 + k + ox, y1 + oy),
                        (x0 + k + ox, y1 - k + oy), (x0 + ox, y1 - k + oy), (x0 + ox, y0 + k + oy), (x0 + k + ox, y0 + k + oy)]
            d.polygon(kose(off, off), fill=rgba(golge or self.r["golge"], a))
            d.polygon(kose(0, 0), fill=rgba(dolgu, a), outline=rgba(self.r["cizgi"], a), width=6)
        elif tip == "isikli":  # neon ışıklı kenar
            d.rounded_rectangle([x0, y0, x1, y1], radius=22, fill=rgba(dolgu, a * .72))
            renk = golge or self.r["vurgu"]
            for gw, ga in ((18, .07), (12, .12), (7, .22), (3, 1)):
                d.rounded_rectangle([x0 - gw / 2, y0 - gw / 2, x1 + gw / 2, y1 + gw / 2], radius=22 + gw // 2,
                                    outline=rgba(renk, a * ga), width=gw if gw > 3 else 3)
        elif tip == "bant":
            d.rectangle([x0, y0, x1, y1], fill=rgba(dolgu, a))
            d.rectangle([x0, y0, x0 + 18, y1], fill=rgba(self.r["vurgu"], a))
            d.rectangle([x0, y1 - 6, x1, y1], fill=rgba(self.r["vurgu"], a * .6))
        else:
            d.rounded_rectangle([x0, y0, x1, y1], radius=24, fill=rgba(dolgu, a))

    # ---------- yazı sprite ----------
    def yazi(self, metin, rol, boyut, renk, kontur=0, kontur_renk=None, parilti=None):
        """Şeffaf RGBA görsel olarak bir satır yazı (önbellekli)."""
        parilti = self.d.get("parilti") if parilti is None else parilti
        k = (metin, rol, int(boyut), tuple(renk), kontur, tuple(kontur_renk or ()), parilti)
        if k in self._sprite:
            return self._sprite[k]
        f = self.F(rol, boyut)
        metin = self.bicim(metin, rol)  # büyük harf yazı tiplerinde 'i' → 'İ' (noktasız I görünmesin)
        pad = int(boyut * .6) + kontur * 2
        bb = f.getbbox(metin, stroke_width=kontur)
        w, h = bb[2] - bb[0] + pad * 2, bb[3] - bb[1] + pad * 2
        im = Image.new("RGBA", (max(w, 2), max(h, 2)), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        xy = (pad - bb[0], pad - bb[1])
        if parilti:
            g = Image.new("RGBA", im.size, (0, 0, 0, 0))
            ImageDraw.Draw(g).text(xy, metin, font=f, fill=rgba(renk, 1), stroke_width=max(4, boyut // 18),
                                   stroke_fill=rgba(renk, 1))
            g = g.filter(ImageFilter.GaussianBlur(boyut / 9))
            im = Image.alpha_composite(im, g)
            d = ImageDraw.Draw(im)
        d.text(xy, metin, font=f, fill=rgba(renk, 1), stroke_width=kontur,
               stroke_fill=rgba(kontur_renk, 1) if kontur else None)
        # sprite'ın "mantıksal" merkezi: metnin kutusu
        im.info["merkez"] = (pad + (bb[2] - bb[0]) / 2, pad + (bb[3] - bb[1]) / 2)
        im.info["genislik"] = bb[2] - bb[0]
        im.info["yukseklik"] = bb[3] - bb[1]
        im.info["pad"] = pad
        self._sprite[k] = im
        return im
