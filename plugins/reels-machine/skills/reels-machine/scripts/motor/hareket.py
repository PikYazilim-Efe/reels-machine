"""Sinematik katman: canlı arka plan, ekranı dolduran içerik, yavaş kamera, stile özel sahne geçişleri, gren + vinyet.

Sahne kodlarına dokunmaz. Her sahne siyah ve beyaz zemin üzerine iki kez çizilir; iki görüntünün farkından
içeriğin gerçek saydamlığı (alfa) çıkarılır. Böylece içerik zeminden ayrılır, büyütülür, kamerayla oynatılır
ve hareket eden zeminin üstüne geri konur.
"""
import numpy as np
from PIL import Image, ImageFilter

from .ortak import FPS, H, ICERIK, W, cl, eo
from .sahneler import Tuval

GECIS_SURE = .38
GECISLER = {
    "itme": ("brutal", "cizgiroman", "haber", "parti"),
    "sayfa": ("gazete", "defter"),
    "piksel": ("piksel", "retro"),
    "glitch": ("neon", "uzay", "sehir"),
    "isik": ("luks", "sinema", "aurora", "okyanus"),
    "silgi": ("karatahta", "blueprint"),
}
GREN = {"luks": 3.5, "sinema": 4.5, "gazete": 4, "retro": 4, "karatahta": 3.5, "defter": 2.5, "cizgiroman": 2.5,
        "aurora": 2.5, "uzay": 2.5, "piksel": 0, "minimal": 1.5, "kurumsal": 1}
MAKS_BUYUTME = 1.5


def _eio(x):
    x = cl(x)
    return 4 * x * x * x if x < .5 else 1 - (-2 * x + 2) ** 3 / 2


class Sinema:
    def __init__(self, pr):
        self.pr, st = pr, pr.stil
        self.st = st
        ad = st.ad
        self.gecis_tipi = next((g for g, adlar in GECISLER.items() if ad in adlar), "zoom")
        # zeminin geometrisi sabit kalır (çerçeveli zeminler kaymasın); üstünde yavaşça süzülen bir ışık dolaşır
        self.z = np.asarray(st.zemin().convert("RGB"), dtype=np.float32)
        self.koyu = sum(st.r["zemin"]) < 300
        self.isik_renk = (np.array(st.r["vurgu"], np.float32) * .55 + (90 if self.koyu else 160)) / 255
        self._qy, self._qx = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32) * 4
        self.siyah = Image.new("RGB", (W, H), (0, 0, 0))
        self.beyaz = Image.new("RGB", (W, H), (255, 255, 255))
        self._olcek = {}
        self._son_kare = {}
        rng = np.random.default_rng(11)
        g = GREN.get(ad, 4)
        # sabit gren: her karede değişen gren dosyayı ~10 kat büyütüyor (3 sn: 0,7 MB → 4,8 MB)
        self.gren = np.repeat(np.repeat(rng.normal(0, g, (H // 2, W // 2)).astype(np.float32), 2, 0), 2, 1)[:H, :W, None] \
            if g else None
        ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((xs - W / 2) / (W * .62)) ** 2 + ((ys - H / 2) / (H * .62)) ** 2)
        self.vinyet = (1 - (.30 if self.koyu else .14) * np.clip(r - .45, 0, 1) ** 1.6)[..., None].astype(np.float32)

    # ---------- zemin ----------
    def isik(self, t, cx=None, cy=None, guc=None):
        """Yumuşak, yavaşça dolaşan ışık lekesi: (H, W, 1) 0..1."""
        cx = W * (.5 + .32 * np.sin(t * .23)) if cx is None else cx
        cy = H * (.42 + .22 * np.sin(t * .17 + 1.3)) if cy is None else cy
        r2 = ((self._qx - cx) ** 2 + (self._qy - cy) ** 2) / (2 * (W * .42) ** 2)
        q = Image.fromarray((np.exp(-r2) * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)
        return np.asarray(q, dtype=np.float32)[..., None] / 255 * (guc if guc is not None else (.16 if self.koyu else .10))

    def zemin(self, t):
        arr = self.z + self.isik(t) * self.isik_renk * 255
        return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))

    # ---------- içerik ----------
    def _ciz(self, zemin, i, s, t):
        c = Tuval(self.st, zemin)
        c.ilk, c.anim = i == 0, self.pr.anim
        self.pr.turler[s["tip"]](c, t, s)
        return c

    def _ayir(self, i, s, t):
        """Sahne içeriğini RGBA (önceden çarpılmış, 'RGBa') ve çizim kayıtlarıyla döndürür."""
        cs = self._ciz(self.siyah, i, s, t)
        cb = self._ciz(self.beyaz, i, s, t)
        b = np.asarray(cs.im.convert("RGB"), dtype=np.int16)
        w = np.asarray(cb.im.convert("RGB"), dtype=np.int16)
        a = np.clip(255 - (w - b).mean(axis=2), 0, 255).astype(np.uint8)
        # siyah zeminli çizim = renk × alfa, yani zaten önceden çarpılmış değer
        rgba = np.dstack([np.minimum(b, a[..., None]).astype(np.uint8), a])
        return Image.fromarray(rgba, "RGBa"), cs.log

    def _yerlesim(self, i, s):
        """Sahne oturmuş hâliyle içerik kutusu → büyütme oranı ve hedef merkez (sahne başına bir kez)."""
        if i in self._olcek:
            return self._olcek[i]
        im, log = self._ayir(i, s, max(s["t0"], s["t1"] - .06))
        kutu = im.getchannel(3).point(lambda v: 255 if v > 10 else 0).getbbox()
        if kutu and log:
            kutu = (min([kutu[0]] + [b[0] for b in log]), min([kutu[1]] + [b[1] for b in log]),
                    max([kutu[2]] + [b[2] for b in log]), max([kutu[3]] + [b[3] for b in log]))
        if not kutu:
            self._olcek[i] = (1.0, (W / 2, H / 2), (W / 2, H / 2))
            return self._olcek[i]
        x0, y0, x1, y1 = kutu
        alt = ICERIK[3] + 20 if (self.pr.altyazi and s.get("altyazi", True)) else 1480
        bw, bh = x1 - x0, y1 - y0
        hx0, hx1, hy0 = ICERIK[0] + 10, ICERIK[2] - 10, ICERIK[1]
        k = min(MAKS_BUYUTME, (hx1 - hx0) / max(bw, 1), (alt - hy0) / max(bh, 1))
        k = max(1.0, k)
        merkez = ((x0 + x1) / 2, (y0 + y1) / 2)
        hedef = ((hx0 + hx1) / 2, (hy0 + alt) / 2)
        self._olcek[i] = (k, merkez, hedef)
        return self._olcek[i]

    def sahne(self, i, s, t):
        """Zemin + büyütülmüş, kamerası oynayan içerik (altyazısız)."""
        k, (mx, my), (hx, hy) = self._yerlesim(i, s)
        ilerleme = cl((t - s["t0"]) / max(.5, s["t1"] - s["t0"]))
        kk = k * (1 + .035 * ilerleme)           # yavaş yaklaşma
        icerik, log = self._ayir(i, s, t)
        kare = self.zemin(t).convert("RGBA")
        kutu = icerik.getchannel(3).getbbox()
        if kutu:
            parca = icerik.crop(kutu)
            if abs(kk - 1) > .002:
                parca = parca.resize((max(1, round(parca.width * kk)), max(1, round(parca.height * kk))), Image.LANCZOS)
                if kk > 1.15:
                    parca = parca.filter(ImageFilter.UnsharpMask(1.4, 45, 2))
            x = round(hx + (kutu[0] - mx) * kk)
            y = round(hy + (kutu[1] - my) * kk)
            kare.alpha_composite(parca.convert("RGBA"), (x, y))
        donustur = lambda bx: (hx + (bx[0] - mx) * kk, hy + (bx[1] - my) * kk, hx + (bx[2] - mx) * kk,
                               hy + (bx[3] - my) * kk) + tuple(bx[4:])
        return kare.convert("RGB"), [donustur(b) for b in log]

    # ---------- geçiş ----------
    def onceki(self, i):
        if i not in self._son_kare:
            s = self.pr.sahneler[i]
            self._son_kare[i] = self.sahne(i, s, s["t1"] - 1 / FPS)[0]
        return self._son_kare[i]

    def gecis(self, a, b, k):
        """a: önceki sahnenin son karesi, b: yeni sahne; k: 0→1."""
        g = self.gecis_tipi
        if g == "itme":
            e = _eio(k)
            x = int(W * e)
            out = Image.new("RGB", (W, H))
            out.paste(a, (-x, 0))
            out.paste(b, (W - x, 0))
            return out
        if g == "sayfa":
            e = _eio(k)
            x = int(W * (1 - e))
            out = a.copy()
            out.paste(b.crop((x, 0, W, H)), (x, 0))
            if 0 < x < W:  # sayfa kenarındaki gölge
                gol = Image.linear_gradient("L").rotate(90).resize((60, H))
                golge = Image.new("RGB", (60, H), (0, 0, 0))
                out.paste(golge, (x, 0), gol.point(lambda v: int(v * .35)))
            return out
        if g == "piksel":
            blok = 60
            rng = np.random.default_rng(3)
            sira = rng.random((H // blok + 1, W // blok + 1))
            m = (sira < _eio(k)).repeat(blok, 0).repeat(blok, 1)[:H, :W]
            return Image.composite(b, a, Image.fromarray((m * 255).astype(np.uint8)))
        if g == "glitch":
            src = b if k > .35 else a
            kuvvet = 1 - abs(k - .35) / .65
            arr = np.asarray(src).copy()
            rng = np.random.default_rng(int(k * 1000))
            for _ in range(int(10 * kuvvet)):
                y0 = int(rng.integers(0, H - 40))
                h = int(rng.integers(12, 120))
                arr[y0:y0 + h] = np.roll(arr[y0:y0 + h], int(rng.integers(-80, 80) * kuvvet), axis=1)
            kay = int(18 * kuvvet)
            arr[..., 0] = np.roll(arr[..., 0], kay, axis=1)
            arr[..., 2] = np.roll(arr[..., 2], -kay, axis=1)
            return Image.fromarray(arr)
        if g == "isik":
            e = _eio(k)
            out = Image.blend(a, b, e)
            arr = np.asarray(out, dtype=np.float32)
            arr = arr + self.isik(0, W / 2, H * .42, .22 * np.sin(np.pi * e)) * self.isik_renk * 255
            return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
        if g == "silgi":
            e = _eio(k)
            x = int((W + 240) * e) - 120
            maske = Image.new("L", (W, H), 0)
            maske.paste(255, (0, 0, max(0, x), H))
            maske = maske.filter(ImageFilter.GaussianBlur(50))
            return Image.composite(b, a, maske)
        # zoom
        e = _eio(k)
        a2 = a.resize((int(W * (1 + .12 * e)), int(H * (1 + .12 * e))), Image.BILINEAR)
        a2 = a2.crop(((a2.width - W) // 2, (a2.height - H) // 2, (a2.width - W) // 2 + W, (a2.height - H) // 2 + H))
        return Image.blend(a2, b, e)

    # ---------- doku ----------
    def doku(self, im, t):
        arr = np.asarray(im, dtype=np.float32) * self.vinyet
        if self.gren is not None:
            arr = arr + self.gren
        return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))

    # ---------- kare ----------
    def kare(self, t):
        pr = self.pr
        i = max(j for j, s in enumerate(pr.sahneler) if s["t0"] <= t + 1e-6)
        s = pr.sahneler[i]
        im, log = self.sahne(i, s, t)
        if i > 0 and t - s["t0"] < GECIS_SURE:
            im = self.gecis(self.onceki(i - 1), im, (t - s["t0"]) / GECIS_SURE)
        im = self.doku(im, t)
        c = Tuval(self.st, im)
        c.log = log
        return c, i, s
