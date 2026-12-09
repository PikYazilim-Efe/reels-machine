"""Sahne türleri. Her tür stilden bağımsızdır; görünüşü seçilen stil belirler.

Bir sahne fonksiyonu: f(c, t, s) — c: Tuval, t: saniye, s: sahne sözlüğü (t0, t1 ve türün alanları).
"""
import math
import os

from PIL import Image, ImageDraw, ImageFilter

from .ortak import ICERIK, W, cl, eback, eo, p, rgba, wrap

CX = (ICERIK[0] + ICERIK[2]) // 2          # içerik yatay merkezi (sağdaki buton sütunu hariç)
GEN = ICERIK[2] - ICERIK[0]                 # kullanılabilir genişlik
ORTA_Y = 830


ANIMASYONLAR = {
    "pop": "Zıplayarak büyür", "kay": "Aşağıdan kayar", "dus": "Yukarıdan düşer, sekerek oturur",
    "sol": "Soldan kayar", "sag": "Sağdan kayar", "buyu": "Küçükten büyür (sekmeden)",
    "kucul": "Büyükten küçülerek oturur", "don": "Hafif dönerek gelir", "silme": "Soldan sağa açılır",
    "bulanik": "Bulanıktan netleşir",
}
ANIM_SURE = {"dus": .5, "silme": .4, "bulanik": .38, "don": .36}


def _sekme(k):
    """Sekerek oturma (bounce) eğrisi."""
    n, d = 7.5625, 2.75
    if k < 1 / d:
        return n * k * k
    if k < 2 / d:
        k -= 1.5 / d
        return n * k * k + .75
    if k < 2.5 / d:
        k -= 2.25 / d
        return n * k * k + .9375
    k -= 2.625 / d
    return n * k * k + .984375


class Tuval:
    def __init__(self, stil, zemin):
        self.stil = stil
        self.im = zemin.copy()
        self.d = ImageDraw.Draw(self.im, "RGBA")
        self.log = []          # QC için çizilen yazı/kart kutuları
        self.ilk = False       # ilk sahne: giriş animasyonu yok (kanca ilk karede görünmeli)
        self.anim = None       # ayar.json → "animasyon" stilin giriş animasyonunu ezer

    def efekt(self, t, t0, tip=None, sure=.32):
        """Giriş animasyonunun bu andaki değerleri: s (ölçek), a (saydamlık), dx, dy, rot (derece),
        kirp (soldan açılan genişlik oranı), bulanik (piksel)."""
        tip = tip or self.anim or self.stil.d.get("giris", "pop")
        e = {"s": 1.0, "a": 1.0, "dx": 0, "dy": 0, "rot": 0.0, "kirp": 1.0, "bulanik": 0.0}
        if self.ilk and t0 <= 0.6:
            return e
        if t < t0:
            e["a"] = 0.0
            return e
        sure = ANIM_SURE.get(tip, sure)
        k = p(t, t0, t0 + sure)
        if tip == "pop":
            e.update(s=max(eback(k), .02), a=cl(k * 3))
        elif tip == "dus":
            e.update(a=cl(k * 3), dy=int(-170 * (1 - _sekme(k))))
        elif tip == "sol":
            e.update(a=cl(k * 2), dx=int(-180 * (1 - eo(k))))
        elif tip == "sag":
            e.update(a=cl(k * 2), dx=int(180 * (1 - eo(k))))
        elif tip == "buyu":
            e.update(a=cl(k * 2), s=.55 + .45 * eo(k))
        elif tip == "kucul":
            e.update(a=cl(k * 2.5), s=1.5 - .5 * eo(k))
        elif tip == "don":
            e.update(a=cl(k * 2.5), s=.82 + .18 * eo(k), rot=-14 * (1 - eo(k)))
        elif tip == "silme":
            e.update(a=cl(k * 6), kirp=max(.02, eo(k)))
        elif tip == "bulanik":
            e.update(a=cl(k * 2), bulanik=10 * (1 - eo(k)), s=1.06 - .06 * eo(k))
        else:  # kay
            e.update(a=cl(k * 2), dy=int(70 * (1 - eo(k))))
        return e

    def giris(self, t, t0, tip=None, sure=.32):
        """(ölçek, saydamlık, dy) döndürür; sahnelerin doğrudan çizdiği şekiller için."""
        e = self.efekt(t, t0, tip, sure)
        return e["s"], e["a"], e["dy"]

    def koy(self, sprite, cx, cy, t, t0, tip=None, etiket="yazi", cikis=None, hiza="orta"):
        """hiza='orta': (cx, cy) metnin merkezi; hiza='sol': cx metnin sol kenarı."""
        e = self.efekt(t, t0, tip)
        s, a = e["s"], e["a"]
        if cikis is not None and t > cikis - .12:
            a *= cl((cikis - t) / .12)
        if a <= .01:
            return
        im = sprite
        if s != 1.0:
            w, h = max(2, int(im.width * s)), max(2, int(im.height * s))
            im = im.resize((w, h), Image.BILINEAR)
        if e["bulanik"] > .5:
            im = im.filter(ImageFilter.GaussianBlur(e["bulanik"]))
        if e["kirp"] < .999:
            im = im.crop((0, 0, max(1, int(im.width * e["kirp"])), im.height))
        if a < .99:
            im = im.copy()
            im.putalpha(im.getchannel("A").point(lambda v: int(v * a)))
        mx, my = sprite.info.get("merkez", (sprite.width / 2, sprite.height / 2))
        gw = sprite.info.get("genislik", sprite.width)
        if hiza == "sol":
            mx -= gw / 2
        x = int(cx - mx * s + e["dx"])
        y = int(cy - my * s + e["dy"])
        if abs(e["rot"]) > .2:
            w0, h0 = im.size
            im = im.rotate(e["rot"], expand=True, resample=Image.BICUBIC)
            x -= (im.width - w0) // 2
            y -= (im.height - h0) // 2
        self.im.paste(im, (x, y), im)
        pad = sprite.info.get("pad", 0)
        gh = sprite.info.get("yukseklik", sprite.height)
        self.log.append((x + pad * s, y + pad * s, x + (pad + gw) * s, y + (pad + gh) * s, etiket))

    def kart(self, box, t, t0, dolgu=None, golge=None, cikis=None):
        e = self.efekt(t, t0)
        s, a, dy = e["s"], e["a"], e["dy"] + 0
        if e["kirp"] < .999:  # silme: kart soldan açılır
            box = (box[0], box[1], box[0] + (box[2] - box[0]) * e["kirp"], box[3])
        if cikis is not None and t > cikis - .12:
            a *= cl((cikis - t) / .12)
        if a <= .01:
            return
        x0, y0, x1, y1 = box
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        sb = [cx + (x0 - cx) * s + e["dx"], cy + (y0 - cy) * s + dy, cx + (x1 - cx) * s + e["dx"], cy + (y1 - cy) * s + dy]
        self.stil.kart(self.d, sb, a, dolgu, golge)
        self.log.append((*box, "kart"))


# ---------------- yardımcılar ----------------
def _satirlar(st, metin, rol, bas_boyut, max_w=GEN - 40, en_az=44, max_satir=3):
    """Metni sığdır: önce boyut küçült, gerekirse satırlara böl."""
    metin = metin.strip()
    boyut = bas_boyut
    olcu = st.bicim(metin, rol)
    while boyut >= en_az:
        f = st.F(rol, boyut)
        sat = wrap(f, olcu, max_w)
        if len(sat) <= max_satir and all(f.getlength(x) <= max_w for x in sat):
            return sat, boyut
        boyut -= 6
    f = st.F(rol, en_az)
    return wrap(f, olcu, max_w)[:max_satir], en_az


def _rakam_bicim(v, ondalik):
    if ondalik:
        s = f"{v:,.{ondalik}f}"
    else:
        s = f"{int(round(v)):,}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def _cikis(s):
    return s.get("t1")


def _ust_etiket(c, t, s, y):
    if not s.get("ust"):
        return
    st = c.stil
    sp = st.yazi(st.baslik_metni(s["ust"]), "govde", 40, st.r["vurgu"], parilti=False)
    c.koy(sp, CX, y, t, s["t0"], cikis=_cikis(s))


# ---------------- sahne türleri ----------------
def baslik(c, t, s):
    st = c.stil
    satirlar = s["metin"] if isinstance(s["metin"], list) else [s["metin"]]
    satirlar = [st.baslik_metni(x) for x in satirlar]
    vurgu = s.get("vurgu", [len(satirlar) - 1] if len(satirlar) > 1 else [])
    vurgu = [vurgu] if isinstance(vurgu, int) else vurgu
    bas = 230 if "bebas" in st.f["baslik"][0].lower() else 150
    boyutlar = []
    for x in satirlar:
        b = bas
        while b > 60 and st.genislik(x, "baslik", b) > GEN - 30:
            b -= 6
        boyutlar.append(b)
    boyut = min(boyutlar)
    ara = boyut * 1.08
    y0 = ORTA_Y - ara * (len(satirlar) - 1) / 2 - (30 if s.get("alt") else 0)
    _ust_etiket(c, t, s, y0 - boyut * .95)
    for i, x in enumerate(satirlar):
        renk = st.r["vurgu"] if i in vurgu else st.r["metin"]
        sp = st.yazi(x, "baslik", boyut, renk)
        c.koy(sp, CX, y0 + i * ara, t, s["t0"] + i * .09, cikis=_cikis(s))
    if s.get("alt"):
        sat, b = _satirlar(st, s["alt"], "govde", 50, max_satir=2)
        y = y0 + (len(satirlar) - 1) * ara + boyut * .85
        for j, x in enumerate(sat):
            c.koy(st.yazi(x, "govde", b, st.r["soluk"], parilti=False), CX, y + j * b * 1.25, t,
                  s["t0"] + .25, cikis=_cikis(s))


def metin(c, t, s):
    st = c.stil
    sat, b = _satirlar(st, s["metin"], "govde", 60, max_w=GEN - 120, max_satir=5)
    bas_h = 80 if s.get("baslik") else 0
    h = len(sat) * b * 1.3 + bas_h + 110
    box = (ICERIK[0] + 10, ORTA_Y - h / 2, ICERIK[2] - 10, ORTA_Y + h / 2)
    c.kart(box, t, s["t0"], cikis=_cikis(s))
    y = box[1] + 55 + b * .5
    if s.get("baslik"):
        c.koy(st.yazi(st.baslik_metni(s["baslik"]), "baslik", 54, st.r["vurgu"], parilti=False), CX, y + 6, t,
              s["t0"] + .05, cikis=_cikis(s))
        y += bas_h
    for i, x in enumerate(sat):
        c.koy(st.yazi(x, "govde", b, st.r["kart_metin"], parilti=False), CX, y + i * b * 1.3, t,
              s["t0"] + .08 + i * .05, cikis=_cikis(s))


def rakam(c, t, s):
    st = c.stil
    hedef = float(s["deger"])
    ondalik = int(s.get("ondalik", 0))
    k = eo(p(t, s["t0"] + .05, s["t0"] + .95)) if not (c.ilk and s["t0"] <= .6) else 1
    yazi = f"{s.get('on_ek', '')}{_rakam_bicim(hedef * k, ondalik)}{s.get('son_ek', '')}"
    son = f"{s.get('on_ek', '')}{_rakam_bicim(hedef, ondalik)}{s.get('son_ek', '')}"
    boyut = 300 if "bebas" in st.f["rakam"][0].lower() else 230
    while boyut > 44 and st.genislik(son, "rakam", boyut) > GEN - 20:
        boyut -= 8
    _ust_etiket(c, t, s, ORTA_Y - 40 - boyut * .62 - 42)
    sp = st.yazi(yazi, "rakam", boyut, st.r["vurgu"])
    c.koy(sp, CX, ORTA_Y - 40, t, s["t0"], cikis=_cikis(s))
    if s.get("alt"):
        sat, b = _satirlar(st, s["alt"], "govde", 58, max_satir=3)
        for i, x in enumerate(sat):
            c.koy(st.yazi(x, "govde", b, st.r["metin"], parilti=False), CX, ORTA_Y + boyut * .55 + i * b * 1.25,
                  t, s["t0"] + .3, cikis=_cikis(s))


def madde(c, t, s):
    st = c.stil
    no = str(s.get("no", ""))
    nb = 260 if "bebas" in st.f["rakam"][0].lower() else 200
    c.koy(st.yazi(f"#{no}" if s.get("diyez", True) else no, "rakam", nb, st.r["vurgu"]), CX, ORTA_Y - 190, t,
          s["t0"], cikis=_cikis(s))
    sat, b = _satirlar(st, st.baslik_metni(s["metin"]), "baslik", 110, max_satir=2, en_az=56)
    for i, x in enumerate(sat):
        c.koy(st.yazi(x, "baslik", b, st.r["metin"]), CX, ORTA_Y + 20 + i * b * 1.08, t, s["t0"] + .12 + i * .06,
              cikis=_cikis(s))
    if s.get("alt"):
        sat2, b2 = _satirlar(st, s["alt"], "govde", 50, max_satir=2)
        y = ORTA_Y + 20 + len(sat) * b * 1.08 + 20
        for j, x in enumerate(sat2):
            c.koy(st.yazi(x, "govde", b2, st.r["soluk"], parilti=False), CX, y + j * b2 * 1.25, t, s["t0"] + .3,
                  cikis=_cikis(s))


def liste(c, t, s):
    st = c.stil
    ogeler = s["ogeler"]
    y = ICERIK[1] + 70
    if s.get("baslik"):
        sat, b = _satirlar(st, st.baslik_metni(s["baslik"]), "baslik", 96, max_satir=2, en_az=56)
        for i, x in enumerate(sat):
            c.koy(st.yazi(x, "baslik", b, st.r["metin"]), CX, y + i * b * 1.05, t, s["t0"], cikis=_cikis(s))
        y += len(sat) * b * 1.05 + 50
    satir_h = min(170, (ICERIK[3] - y) / max(1, len(ogeler)))
    son_gorunen = max([i for i, o in enumerate(ogeler) if t >= o["t"]] or [-1])
    for i, o in enumerate(ogeler):
        if t < o["t"]:
            continue
        yy = y + i * satir_h + satir_h / 2
        aktif = i == son_gorunen
        box = (ICERIK[0] + 10, yy - satir_h * .42, ICERIK[2] - 10, yy + satir_h * .42)
        c.kart(box, t, o["t"], dolgu=st.r["kart"], golge=st.r["vurgu"] if aktif else None, cikis=_cikis(s))
        num = st.yazi(str(o.get("no", i + 1)), "rakam", int(satir_h * .5), st.r["vurgu"] if aktif else st.r["soluk"],
                      parilti=False)
        c.koy(num, box[0] + 70, yy, t, o["t"], cikis=_cikis(s))
        sat, b = _satirlar(st, o["metin"], "govde", int(satir_h * .32), max_w=box[2] - box[0] - 190, max_satir=2,
                           en_az=34)
        for j, x in enumerate(sat):
            sp = st.yazi(x, "govde", b, st.r["kart_metin"], parilti=False)
            c.koy(sp, box[0] + 140, yy + (j - (len(sat) - 1) / 2) * b * 1.2, t, o["t"] + .05, cikis=_cikis(s),
                  hiza="sol")


def _tik(d, cx, cy, s, renk, a=1):
    d.line([(cx - s * .45, cy), (cx - s * .1, cy + s * .35), (cx + s * .5, cy - s * .4)], fill=rgba(renk, a),
           width=int(s * .2), joint="curve")


def _carpi(d, cx, cy, s, renk, a=1):
    d.line([(cx - s * .4, cy - s * .4), (cx + s * .4, cy + s * .4)], fill=rgba(renk, a), width=int(s * .2))
    d.line([(cx + s * .4, cy - s * .4), (cx - s * .4, cy + s * .4)], fill=rgba(renk, a), width=int(s * .2))


def karsilastirma(c, t, s):
    st = c.stil
    kol = [s["sol"], s["sag"]]
    ara = 24
    gw = (ICERIK[2] - ICERIK[0] - ara) / 2
    sure = max(.6, (s["t1"] - s["t0"]) * .6)
    en_cok = max(len(ko.get("maddeler", [])) for ko in kol)
    yuk = min(ICERIK[3] - ICERIK[1] - 100, 230 + en_cok * 92)
    ust = ORTA_Y - yuk / 2
    for k, ko in enumerate(kol):
        x0 = ICERIK[0] + k * (gw + ara)
        box = (x0, ust, x0 + gw, ust + yuk)
        t0 = s["t0"] + k * .15
        c.kart(box, t, t0, cikis=_cikis(s))
        renk = st.r["kotu"] if k == 0 else st.r["iyi"]
        sat, b = _satirlar(st, st.baslik_metni(ko["baslik"]), "baslik", 70, max_w=gw - 60, max_satir=2, en_az=40)
        for i, x in enumerate(sat):
            c.koy(st.yazi(x, "baslik", b, renk, parilti=False), x0 + gw / 2, box[1] + 80 + i * b * 1.05, t, t0,
                  cikis=_cikis(s))
        y = box[1] + 80 + len(sat) * b * 1.05 + 50
        ogeler = ko.get("maddeler", [])
        for i, m in enumerate(ogeler):
            ti = s["t0"] + .3 + sure * (i + k * .5) / max(1, len(ogeler))
            if t < ti:
                continue
            a = cl(p(t, ti, ti + .2))
            (_tik if k == 1 else _carpi)(c.d, x0 + 55, y + 8, 44, renk, a)
            sat2, b2 = _satirlar(st, m, "govde", 42, max_w=gw - 120, max_satir=2, en_az=30)
            for j, x in enumerate(sat2):
                sp = st.yazi(x, "govde", b2, st.r["kart_metin"], parilti=False)
                c.koy(sp, x0 + 100, y + j * b2 * 1.2, t, ti, tip="kay", cikis=_cikis(s), hiza="sol")
            y += max(1, len(sat2)) * b2 * 1.2 + 34


def alinti(c, t, s):
    st = c.stil
    sat, b = _satirlar(st, s["metin"], "govde", 64, max_w=GEN - 120, max_satir=5)
    h = len(sat) * b * 1.32 + 220
    box = (ICERIK[0] + 10, ORTA_Y - h / 2, ICERIK[2] - 10, ORTA_Y + h / 2)
    c.kart(box, t, s["t0"], cikis=_cikis(s))
    c.koy(st.yazi("“", "baslik", 220, st.r["vurgu"], parilti=False), box[0] + 90, box[1] + 70, t, s["t0"],
          cikis=_cikis(s))
    y = box[1] + 120 + b * .5
    for i, x in enumerate(sat):
        c.koy(st.yazi(x, "govde", b, st.r["kart_metin"], parilti=False), CX, y + i * b * 1.32, t,
              s["t0"] + .1 + i * .06, cikis=_cikis(s))
    if s.get("kaynak"):
        c.koy(st.yazi("— " + s["kaynak"], "govde", 40, st.r["soluk"], parilti=False), CX, box[3] - 60, t,
              s["t0"] + .35, cikis=_cikis(s))


def sohbet(c, t, s):
    st = c.stil
    box = (ICERIK[0] + 10, ICERIK[1] + 20, ICERIK[2] - 10, ICERIK[3] - 10)
    c.kart(box, t, s["t0"], dolgu=st.r["kart"], cikis=_cikis(s))
    if c.giris(t, s["t0"])[1] < .9:
        return
    d = c.d
    d.rectangle([box[0] + 8, box[1] + 8, box[2] - 8, box[1] + 110], fill=rgba(st.r["zemin2"], .9))
    d.ellipse([box[0] + 36, box[1] + 26, box[0] + 100, box[1] + 90], fill=rgba(st.r["soluk"], 1))
    c.koy(st.yazi(s.get("isim", "Bilinmeyen numara"), "govde", 40, st.r["kart_metin"], parilti=False),
          box[0] + 124, box[1] + 58, t, s["t0"], tip="kay", cikis=_cikis(s), hiza="sol")
    mesajlar = [m for m in s["mesajlar"] if t >= m["t"] - .45]
    alan_ust, y = box[1] + 140, box[3] - 40
    cizilecek = []
    for m in reversed(mesajlar):
        yaziyor = t < m["t"]
        f = st.F("govde", 44)
        sat = wrap(f, st.temiz(m["metin"], "govde"), (box[2] - box[0]) * .62) if not yaziyor else ["…"]
        bh = len(sat) * 56 + 40
        bw = max(f.getlength(x) for x in sat) + 60 if not yaziyor else 120
        y -= bh
        if y < alan_ust:
            break
        cizilecek.append((m, sat, bw, bh, y, yaziyor))
        y -= 22
    for m, sat, bw, bh, yy, yaziyor in cizilecek:
        sag = m.get("kim", "sol") == "sag"
        x0 = box[2] - 40 - bw if sag else box[0] + 40
        renk = st.r["vurgu"] if sag else st.r["zemin2"]
        yrenk = (255, 255, 255) if sag else st.r["metin"]
        a = cl(p(t, m["t"] - .45, m["t"] - .3)) if yaziyor else 1
        d.rounded_rectangle([x0, yy, x0 + bw, yy + bh], radius=30, fill=rgba(renk, a))
        if yaziyor:
            for i in range(3):
                faz = (math.sin(t * 9 - i) + 1) / 2
                d.ellipse([x0 + 28 + i * 26, yy + bh / 2 - 8 - faz * 6, x0 + 44 + i * 26, yy + bh / 2 + 8 - faz * 6],
                          fill=rgba(yrenk, .8))
            continue
        for j, x in enumerate(sat):
            d.text((x0 + 30, yy + 20 + j * 56), x, font=st.F("govde", 44), fill=rgba(yrenk, 1))
            c.log.append((x0 + 30, yy + 20 + j * 56, x0 + 30 + st.F("govde", 44).getlength(x), yy + 70 + j * 56,
                          "sohbet"))


def uyari(c, t, s):
    st = c.stil
    sc, a, dy = c.giris(t, s["t0"])
    if a > .01:
        r = 150 * sc
        cx, cy = CX, ORTA_Y - 230 + dy
        tri = [(cx, cy - r), (cx + r * 1.05, cy + r * .8), (cx - r * 1.05, cy + r * .8)]
        c.d.polygon(tri, fill=rgba(st.r.get("uyari_renk", (245, 180, 0)), a))
        c.d.rounded_rectangle([cx - 14 * sc, cy - r * .45, cx + 14 * sc, cy + r * .35], radius=8,
                              fill=rgba((20, 20, 20), a))
        c.d.ellipse([cx - 16 * sc, cy + r * .48, cx + 16 * sc, cy + r * .68], fill=rgba((20, 20, 20), a))
    sat, b = _satirlar(st, st.baslik_metni(s["metin"]), "baslik", 110, max_satir=2, en_az=56)
    for i, x in enumerate(sat):
        c.koy(st.yazi(x, "baslik", b, st.r["metin"]), CX, ORTA_Y + 40 + i * b * 1.08, t, s["t0"] + .1, cikis=_cikis(s))
    if s.get("alt"):
        sat2, b2 = _satirlar(st, s["alt"], "govde", 50, max_satir=3)
        y = ORTA_Y + 40 + len(sat) * b * 1.08 + 10
        for j, x in enumerate(sat2):
            c.koy(st.yazi(x, "govde", b2, st.r["soluk"], parilti=False), CX, y + j * b2 * 1.25, t, s["t0"] + .3,
                  cikis=_cikis(s))


_RESIM = {}


def resim(c, t, s):
    st = c.stil
    yol = s["_tam_yol"]
    if yol not in _RESIM:
        _RESIM[yol] = Image.open(yol).convert("RGB")
    src = _RESIM[yol]
    bw, bh = GEN - 40, 900
    k = 1 + .08 * p(t, s["t0"], s["t1"])
    oran = max(bw / src.width, bh / src.height) * k
    rs = src.resize((int(src.width * oran) + 1, int(src.height * oran) + 1), Image.BILINEAR)
    x = (rs.width - bw) // 2
    y = (rs.height - bh) // 2
    kirp = rs.crop((x, y, x + bw, y + bh))
    maske = Image.new("L", (bw, bh), 0)
    ImageDraw.Draw(maske).rounded_rectangle([0, 0, bw, bh], radius=36, fill=255)
    sc, a, dy = c.giris(t, s["t0"], "kay")
    if a > .01:
        if a < .99:
            maske = maske.point(lambda v: int(v * a))
        c.im.paste(kirp, (CX - bw // 2, ICERIK[1] + 20 + dy), maske)
        c.log.append((CX - bw // 2, ICERIK[1] + 20, CX + bw // 2, ICERIK[1] + 20 + bh, "resim"))
    if s.get("alt"):
        sat, b = _satirlar(st, s["alt"], "baslik", 64, max_satir=2, en_az=40)
        for i, x in enumerate(sat):
            c.koy(st.yazi(st.baslik_metni(x), "baslik", b, st.r["metin"]), CX, ICERIK[1] + 20 + bh + 70 + i * b * 1.1,
                  t, s["t0"] + .2, cikis=_cikis(s))


def kapanis(c, t, s):
    st = c.stil
    satirlar = s["metin"] if isinstance(s["metin"], list) else [s["metin"]]
    boyut = 120
    for x in satirlar:
        while boyut > 56 and st.genislik(x, "baslik", boyut) > GEN - 40:
            boyut -= 6
    y0 = ORTA_Y - 120 - (len(satirlar) - 1) * boyut * .55
    if st.logo is not None and "kapanis" in st.logo_yerleri:
        sc, a, dy = c.giris(t, s["t0"])
        st.logo_koy(c, CX, y0 - boyut * .55 - 110 + dy, 150, a)
    for i, x in enumerate(satirlar):
        renk = st.r["vurgu"] if i == len(satirlar) - 1 else st.r["metin"]
        c.koy(st.yazi(st.baslik_metni(x), "baslik", boyut, renk), CX, y0 + i * boyut * 1.08, t, s["t0"] + i * .08)
    if s.get("buton"):
        f = st.F("govde", 50)
        s = dict(s, buton=st.temiz(s["buton"], "govde"))
        bw = f.getlength(s["buton"]) + 110
        nab = 1 + .035 * math.sin(max(0, t - s["t0"]) * 6)
        yb = y0 + len(satirlar) * boyut * 1.08 + 80
        box = (CX - bw / 2 * nab, yb - 52 * nab, CX + bw / 2 * nab, yb + 52 * nab)
        sc, a, dy = c.giris(t, s["t0"] + .3)
        if a > .01:
            c.d.rounded_rectangle([box[0], box[1] + dy, box[2], box[3] + dy], radius=52, fill=rgba(st.r["vurgu"], a))
            c.d.text((CX, yb + dy), s["buton"], font=f, fill=rgba((255, 255, 255), a), anchor="mm")
            c.log.append((*box, "buton"))


TURLER = {"baslik": baslik, "metin": metin, "rakam": rakam, "madde": madde, "liste": liste,
          "karsilastirma": karsilastirma, "alinti": alinti, "sohbet": sohbet, "uyari": uyari, "resim": resim,
          "kapanis": kapanis}

ALANLAR = {
    "baslik": "metin (yazı ya da 1–3 satırlık liste), vurgu (satır no), ust, alt",
    "metin": "metin, baslik",
    "rakam": "deger, on_ek, son_ek, ondalik, ust, alt",
    "madde": "no, metin, alt, diyez (true/false)",
    "liste": "baslik, ogeler: [{metin, baslangic}]",
    "karsilastirma": "sol: {baslik, maddeler[]}, sag: {baslik, maddeler[]}",
    "alinti": "metin, kaynak",
    "sohbet": "isim, mesajlar: [{kim: sol|sag, metin, baslangic}]",
    "uyari": "metin, alt",
    "resim": "dosya (proje klasörüne göre), alt",
    "kapanis": "metin (liste), buton",
}


def dosya_var_mi(proje, s):
    return os.path.exists(os.path.join(proje, s.get("dosya", "")))
