"""Ek sahne türleri: grafik, zaman_cizelgesi, telefon, once_sonra, kod, soru."""
import math

from PIL import Image, ImageDraw

from .ortak import ICERIK, cl, eo, font, p, rgba, wrap
from .sahneler import CX, GEN, ORTA_Y, _cikis, _rakam_bicim, _satirlar, _tik, _carpi

MONO = ["jetbrainsmono/JetBrainsMono-VF.ttf", 600]
_GORSEL = {}


def _gorsel(yol):
    if yol not in _GORSEL:
        _GORSEL[yol] = Image.open(yol).convert("RGB")
    return _GORSEL[yol]


def _kapla(src, w, h, odak_y=.5):
    oran = max(w / src.width, h / src.height)
    rs = src.resize((int(src.width * oran) + 1, int(src.height * oran) + 1), Image.BILINEAR)
    x = (rs.width - w) // 2
    y = int((rs.height - h) * odak_y)
    return rs.crop((x, y, x + w, y + h))


def _baslik_ust(c, t, s, y=None):
    """Sahnenin üstünde kısa başlık; kapladığı yüksekliği döndürür."""
    if not s.get("baslik"):
        return 0
    st = c.stil
    sat, b = _satirlar(st, s["baslik"], "baslik", 84, max_satir=2, en_az=48)
    y = y if y is not None else ICERIK[1] + 60
    for i, x in enumerate(sat):
        c.koy(st.yazi(x, "baslik", b, st.r["metin"]), CX, y + i * b * 1.05, t, s["t0"], cikis=_cikis(s))
    return len(sat) * b * 1.05 + 40


# ---------------- grafik ----------------
def grafik(c, t, s):
    st = c.stil
    veri = s["veriler"]
    tur = s.get("tur", "sutun" if len(veri) <= 5 else "yatay")
    ust = ICERIK[1] + 60 + _baslik_ust(c, t, s)
    alt = ICERIK[3] - 30
    birim = s.get("birim", "")
    ond = int(s.get("ondalik", 0))
    mx = max(float(v["deger"]) for v in veri) or 1
    vurgu = s.get("vurgu")
    vurgu = [vurgu] if isinstance(vurgu, int) else (vurgu or [])
    sc, a, dy = c.giris(t, s["t0"])
    if a <= .01:
        return
    d = c.d
    deger = lambda v, k: f"{_rakam_bicim(float(v) * k, ond)}{birim}"
    from .sahneler4 import GRAFIK_EK, GRAFIK_TURLERI
    if tur not in GRAFIK_TURLERI:
        raise SystemExit(f"Bilinmeyen grafik türü: {tur}. Seçenekler: {', '.join(GRAFIK_TURLERI)}")
    if tur in GRAFIK_EK:
        GRAFIK_EK[tur](c, t, s, veri, ust, alt, deger, vurgu, mx, a, dy)
    elif tur == "sutun":
        n = len(veri)
        alan_w = GEN - 40
        bw = min(170, alan_w / n * .62)
        aralik = alan_w / n
        taban = alt - 120
        h_max = taban - ust - 90
        for i, v in enumerate(veri):
            ti = s["t0"] + .15 + i * .12
            k = eo(p(t, ti, ti + .6))
            cx = ICERIK[0] + 20 + aralik * (i + .5)
            h = h_max * float(v["deger"]) / mx * k
            renk = st.r["vurgu"] if (i in vurgu or not vurgu) else st.r["soluk"]
            if h > 1:
                d.rounded_rectangle([cx - bw / 2, taban - h + dy, cx + bw / 2, taban + dy], radius=int(min(18, bw / 4)),
                                    fill=rgba(renk, a))
            if k > .05:
                yz = st.yazi(deger(v["deger"], k), "rakam", int(min(64, bw * .42)), st.r["metin"], parilti=False)
                c.koy(yz, cx, taban - h - 44 + dy, t, ti)
            sat, b = _satirlar(st, str(v["etiket"]), "govde", 36, max_w=aralik - 10, max_satir=2, en_az=24)
            for j, x in enumerate(sat):
                c.koy(st.yazi(x, "govde", b, st.r["metin"], parilti=False), cx, taban + 40 + j * b * 1.15, t, ti)
        d.line([(ICERIK[0] + 20, taban + dy), (ICERIK[2] - 20, taban + dy)], fill=rgba(st.r["cizgi"], a * .6), width=3)
    elif tur == "yatay":
        n = len(veri)
        satir_h = min(150, (alt - ust) / n)
        etiket_w = 300
        x0 = ICERIK[0] + 20 + etiket_w
        w_max = ICERIK[2] - 40 - x0 - 170
        for i, v in enumerate(veri):
            ti = s["t0"] + .15 + i * .1
            k = eo(p(t, ti, ti + .55))
            y = ust + satir_h * (i + .5)
            sat, b = _satirlar(st, str(v["etiket"]), "govde", 40, max_w=etiket_w - 20, max_satir=2, en_az=26)
            for j, x in enumerate(sat):
                c.koy(st.yazi(x, "govde", b, st.r["metin"], parilti=False), ICERIK[0] + 20,
                      y + (j - (len(sat) - 1) / 2) * b * 1.15, t, ti, hiza="sol")
            w = w_max * float(v["deger"]) / mx * k
            renk = st.r["vurgu"] if (i in vurgu or not vurgu) else st.r["soluk"]
            if w > 1:
                d.rounded_rectangle([x0, y - satir_h * .28 + dy, x0 + w, y + satir_h * .28 + dy], radius=12,
                                    fill=rgba(renk, a))
            if k > .05:
                c.koy(st.yazi(deger(v["deger"], k), "rakam", 50, st.r["metin"], parilti=False), x0 + w + 20, y, t, ti,
                      hiza="sol")
    else:  # cizgi
        n = len(veri)
        x0, x1 = ICERIK[0] + 60, ICERIK[2] - 60
        taban, tavan = alt - 130, ust + 90
        mn = min(0, min(float(v["deger"]) for v in veri))
        pts = []
        for i, v in enumerate(veri):
            x = x0 + (x1 - x0) * i / max(1, n - 1)
            y = taban - (taban - tavan) * (float(v["deger"]) - mn) / (mx - mn or 1)
            pts.append((x, y + dy))
        d.line([(x0, taban + dy), (x1, taban + dy)], fill=rgba(st.r["cizgi"], a * .5), width=3)
        k = eo(p(t, s["t0"] + .15, s["t0"] + 1.4)) * (n - 1)
        cizilecek = [pts[0]]
        for i in range(1, n):
            if k >= i:
                cizilecek.append(pts[i])
            elif k > i - 1:
                f = k - (i - 1)
                cizilecek.append((pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * f,
                                  pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * f))
                break
        if len(cizilecek) > 1:
            d.line(cizilecek, fill=rgba(st.r["vurgu"], a), width=10, joint="curve")
        for i, (x, y) in enumerate(pts):
            if k + 1e-6 >= i:
                son = i == n - 1 or i in vurgu
                r = 16 if son else 11
                d.ellipse([x - r, y - r, x + r, y + r], fill=rgba(st.r["vurgu"] if son else st.r["kart"], a),
                          outline=rgba(st.r["vurgu"], a), width=5)
                c.koy(st.yazi(deger(veri[i]["deger"], 1), "rakam", 40, st.r["metin"], parilti=False), x,
                      y - 46, t, s["t0"])
                sat, b = _satirlar(st, str(veri[i]["etiket"]), "govde", 32, max_w=(x1 - x0) / n, max_satir=1,
                                   en_az=22)
                c.koy(st.yazi(sat[0], "govde", b, st.r["soluk"], parilti=False), x, taban + 44, t, s["t0"])
    if s.get("kaynak"):
        c.koy(st.yazi("Kaynak: " + s["kaynak"], "govde", 28, st.r["soluk"], parilti=False), CX, ICERIK[3] - 10, t,
              s["t0"] + .4, cikis=_cikis(s))


# ---------------- zaman çizelgesi ----------------
def zaman_cizelgesi(c, t, s):
    st = c.stil
    olaylar = s["olaylar"]
    ust = ICERIK[1] + 60 + _baslik_ust(c, t, s)
    alt = ICERIK[3] - 20
    satir_h = min(190, (alt - ust) / max(1, len(olaylar)))
    xc = ICERIK[0] + 70
    gorunen = [o for o in olaylar if t >= o["t"]]
    if not gorunen:
        return
    son_y = ust + satir_h * (len(gorunen) - .5)
    k = eo(p(t, gorunen[-1]["t"], gorunen[-1]["t"] + .3))
    onceki_y = ust + satir_h * (len(gorunen) - 1.5) if len(gorunen) > 1 else ust + satir_h * .5
    hat_y = onceki_y + (son_y - onceki_y) * k
    c.d.line([(xc, ust + satir_h * .5), (xc, hat_y)], fill=rgba(st.r["cizgi"], .6), width=6)
    for i, o in enumerate(gorunen):
        y = ust + satir_h * (i + .5)
        aktif = i == len(gorunen) - 1
        sc, a, dy = c.giris(t, o["t"])
        r = 22 * sc
        c.d.ellipse([xc - r, y - r, xc + r, y + r], fill=rgba(st.r["vurgu"] if aktif else st.r["kart"], a),
                    outline=rgba(st.r["vurgu"], a), width=6)
        c.koy(st.yazi(str(o.get("etiket", "")), "rakam", 64, st.r["vurgu"] if aktif else st.r["soluk"], parilti=False),
              xc + 60, y - 30, t, o["t"], hiza="sol", cikis=_cikis(s))
        sat, b = _satirlar(st, o["metin"], "govde", 44, max_w=ICERIK[2] - xc - 90, max_satir=2, en_az=30)
        for j, x in enumerate(sat):
            c.koy(st.yazi(x, "govde", b, st.r["metin"] if aktif else st.r["soluk"], parilti=False), xc + 60,
                  y + 28 + j * b * 1.2, t, o["t"] + .05, hiza="sol", cikis=_cikis(s))


# ---------------- telefon ----------------
def telefon(c, t, s):
    st = c.stil
    pw, ph = 560, 1000
    x0, y0 = CX - pw / 2, ICERIK[1] + 20
    sc, a, dy = c.giris(t, s["t0"], "kay")
    if a <= .01:
        return
    d = c.d
    y0 += dy
    d.rounded_rectangle([x0 - 18, y0 - 18, x0 + pw + 18, y0 + ph + 18], radius=78, fill=rgba((20, 20, 24), a))
    ekran = (int(x0), int(y0), int(x0 + pw), int(y0 + ph))
    maske = Image.new("L", (pw, ph), 0)
    ImageDraw.Draw(maske).rounded_rectangle([0, 0, pw, ph], radius=62, fill=int(255 * a))
    if s.get("_tam_yol"):
        src = _gorsel(s["_tam_yol"])
        if s.get("kaydir"):
            oran = pw / src.width
            tam = src.resize((pw, int(src.height * oran)), Image.BILINEAR)
            kay = (tam.height - ph) * eo(p(t, s["t0"] + .5, s["t1"] - .3)) if tam.height > ph else 0
            ic = tam.crop((0, int(kay), pw, int(kay) + ph)) if tam.height > ph else _kapla(src, pw, ph)
        else:
            ic = _kapla(src, pw, ph, 0)
    else:
        ic = Image.new("RGB", (pw, ph), st.r["zemin2"])
    c.im.paste(ic, ekran[:2], maske)
    d.rounded_rectangle([CX - 70, y0 + 18, CX + 70, y0 + 44], radius=13, fill=rgba((20, 20, 24), a))
    c.log.append((x0, y0, x0 + pw, y0 + ph, "telefon"))
    f_b, f_m = st.F("govde", 34), st.F("govde", 30)
    y = y0 + 90
    for i, b in enumerate(s.get("bildirimler", [])):
        if t < b["t"]:
            continue
        sc2, a2, dy2 = c.giris(t, b["t"], "pop")
        satirlar = wrap(f_m, st.temiz(b.get("metin", ""), "govde"), pw - 170)[:2]
        bh = 70 + len(satirlar) * 38
        bx0, bx1 = x0 + 22, x0 + pw - 22
        cy = y + bh / 2
        kutu = [CX + (bx0 - CX) * sc2, cy - bh / 2 * sc2, CX + (bx1 - CX) * sc2, cy + bh / 2 * sc2]
        d.rounded_rectangle(kutu, radius=30, fill=rgba((248, 248, 250), .96 * a2))
        if sc2 > .95:
            d.ellipse([bx0 + 20, y + 20, bx0 + 76, y + 76], fill=rgba(st.r["vurgu"], a2))
            harf = st.temiz(b.get("baslik", "?"), "govde")[:1].upper() or "?"
            d.text((bx0 + 48, y + 48), harf, font=st.F("govde", 30), fill=rgba((255, 255, 255), a2), anchor="mm")
            d.text((bx0 + 94, y + 22), st.temiz(b.get("baslik", ""), "govde"), font=f_b, fill=rgba((20, 20, 24), a2))
            d.text((bx1 - 24, y + 26), b.get("zaman", "şimdi"), font=f_m, fill=rgba((130, 130, 140), a2), anchor="ra")
            for j, x in enumerate(satirlar):
                d.text((bx0 + 94, y + 64 + j * 38), x, font=f_m, fill=rgba((60, 60, 70), a2))
        y += bh + 16


# ---------------- önce / sonra ----------------
def once_sonra(c, t, s):
    st = c.stil
    bw, bh = GEN - 40, 800
    x0, y0 = CX - bw // 2, ICERIK[1] + 10
    sc, a, dy = c.giris(t, s["t0"], "kay")
    if a <= .01:
        return
    once = _kapla(_gorsel(s["_tam_yol_once"]), bw, bh)
    sonra = _kapla(_gorsel(s["_tam_yol_sonra"]), bw, bh)
    t_gecis = s.get("_t_gecis", s["t0"] + .8)
    k = eo(p(t, t_gecis, t_gecis + 1.1))
    ayrim = int(bw * (1 - k))
    birlesik = sonra.copy()
    birlesik.paste(once.crop((0, 0, ayrim, bh)), (0, 0))
    maske = Image.new("L", (bw, bh), 0)
    ImageDraw.Draw(maske).rounded_rectangle([0, 0, bw, bh], radius=36, fill=int(255 * a))
    c.im.paste(birlesik, (x0, y0 + dy), maske)
    d = c.d
    if 0 < k < 1:
        d.rectangle([x0 + ayrim - 4, y0 + dy, x0 + ayrim + 4, y0 + bh + dy], fill=rgba((255, 255, 255), a))
        d.ellipse([x0 + ayrim - 34, y0 + bh / 2 - 34 + dy, x0 + ayrim + 34, y0 + bh / 2 + 34 + dy],
                  fill=rgba((255, 255, 255), a))
    et = s.get("etiketler", ["Önce", "Sonra"])
    for i, (metin, x, gor) in enumerate([(et[0], x0 + 30, k < .98), (et[1], x0 + bw - 30, k > .02)]):
        if not gor:
            continue
        f = st.F("govde", 40)
        m = st.temiz(st.baslik_metni(metin), "govde")
        w = f.getlength(m) + 48
        bx = x if i == 0 else x - w
        d.rounded_rectangle([bx, y0 + 30 + dy, bx + w, y0 + 96 + dy], radius=33,
                            fill=rgba(st.r["vurgu"] if i else (20, 20, 24), a * .92))
        d.text((bx + w / 2, y0 + 63 + dy), m, font=f, fill=rgba((255, 255, 255), a), anchor="mm")
    c.log.append((x0, y0, x0 + bw, y0 + bh, "once_sonra"))
    if s.get("alt"):
        sat, b = _satirlar(st, s["alt"], "baslik", 60, max_satir=1, en_az=36)
        c.koy(st.yazi(sat[0], "baslik", b, st.r["metin"]), CX, y0 + bh + 60, t, s["t0"] + .2, cikis=_cikis(s))


# ---------------- kod ----------------
def kod(c, t, s):
    st = c.stil
    satirlar = s["kod"].rstrip("\n").split("\n")[:14]
    boyut = 40
    while boyut > 24 and max(font(MONO, boyut).getlength(x) for x in satirlar) > GEN - 110:
        boyut -= 2
    f = font(MONO, boyut)
    lh = boyut * 1.45
    ust_bas = _baslik_ust(c, t, s)
    h = len(satirlar) * lh + 150
    y0 = max(ICERIK[1] + 40 + ust_bas, ORTA_Y - h / 2)
    box = (ICERIK[0] + 10, y0, ICERIK[2] - 10, y0 + h)
    sc, a, dy = c.giris(t, s["t0"], "kay")
    if a <= .01:
        return
    d = c.d
    koyu = (24, 26, 33)
    d.rounded_rectangle([box[0], box[1] + dy, box[2], box[3] + dy], radius=26, fill=rgba(koyu, a))
    for i, col in enumerate(((255, 95, 86), (255, 189, 46), (39, 201, 63))):
        d.ellipse([box[0] + 30 + i * 36, box[1] + 30 + dy, box[0] + 52 + i * 36, box[1] + 52 + dy], fill=rgba(col, a))
    if s.get("dil"):
        d.text((box[2] - 30, box[1] + 41 + dy), s["dil"], font=font(MONO, 26), fill=rgba((140, 146, 160), a),
               anchor="rm")
    cps = float(s.get("hiz", 38))
    toplam = sum(len(x) + 1 for x in satirlar)
    yazilan = int(cl((t - s["t0"] - .3) * cps, 0, toplam)) if not (c.ilk and s["t0"] <= .6) else toplam
    vurgu = s.get("vurgu_satir")
    vurgu = [vurgu] if isinstance(vurgu, int) else (vurgu or [])
    y = box[1] + 100 + dy
    kalan = yazilan
    for i, ln in enumerate(satirlar):
        if i + 1 in vurgu and kalan > 0:
            d.rectangle([box[0] + 8, y - 6, box[2] - 8, y + lh - 10], fill=rgba(st.r["vurgu"], .25 * a))
        gor = ln[:max(0, kalan)]
        d.text((box[0] + 40, y), gor, font=f, fill=rgba((230, 233, 240), a))
        if 0 <= kalan <= len(ln) and int(t * 2.5) % 2 == 0:
            cx = box[0] + 40 + f.getlength(gor)
            d.rectangle([cx + 2, y + 2, cx + boyut * .55, y + boyut * 1.1], fill=rgba(st.r["vurgu"], a))
        kalan -= len(ln) + 1
        y += lh
    c.log.append((box[0], box[1], box[2], box[3], "kod"))


# ---------------- soru (quiz) ----------------
def soru(c, t, s):
    st = c.stil
    sat, b = _satirlar(st, s["soru"], "baslik", 90, max_satir=3, en_az=50)
    y = ICERIK[1] + 80
    for i, x in enumerate(sat):
        c.koy(st.yazi(x, "baslik", b, st.r["metin"]), CX, y + i * b * 1.06, t, s["t0"], cikis=_cikis(s))
    y += len(sat) * b * 1.06 + 50
    sec = s["secenekler"]
    dogru = int(s.get("dogru", 0))
    t_cevap = s.get("_t_cevap", s["t1"] - 1.2)
    acik = t >= t_cevap
    h = min(150, (ICERIK[3] - y - 40) / len(sec) - 22)
    for i, m in enumerate(sec):
        ti = s["t0"] + .25 + i * .12
        yy = y + i * (h + 22)
        box = (ICERIK[0] + 20, yy, ICERIK[2] - 20, yy + h)
        if acik and i == dogru:
            dolgu = st.r["iyi"]
        else:
            dolgu = st.r["kart"]
        c.kart(box, t, ti, dolgu=dolgu, cikis=_cikis(s))
        sc, a, dy = c.giris(t, ti)
        if a > .9:
            harf = "ABCD"[i]
            yazi_renk = (255, 255, 255) if acik and i == dogru else st.r["kart_metin"]
            soluk = acik and i != dogru
            c.d.text((box[0] + 50, yy + h / 2), harf, font=st.F("rakam", int(h * .42)),
                     fill=rgba(st.r["vurgu"] if not (acik and i == dogru) else (255, 255, 255), .35 if soluk else 1),
                     anchor="mm")
            satm, bm = _satirlar(st, m, "govde", int(h * .32), max_w=box[2] - box[0] - 190, max_satir=2, en_az=28)
            for j, x in enumerate(satm):
                c.d.text((box[0] + 100, yy + h / 2 + (j - (len(satm) - 1) / 2) * bm * 1.2), x,
                         font=st.F("govde", bm), fill=rgba(yazi_renk, .35 if soluk else 1), anchor="lm")
            c.log.append((box[0] + 100, yy, box[2], yy + h, "soru"))
            if acik and i == dogru:
                _tik(c.d, box[2] - 60, yy + h / 2, h * .42, (255, 255, 255))
            elif acik:
                _carpi(c.d, box[2] - 60, yy + h / 2, h * .3, st.r["kotu"], .7)
    if not acik and t >= s["t0"] + .6 and s.get("geri_sayim", True):
        kalan = max(0, t_cevap - t)
        if kalan < 3.2:
            r = 52
            cx, cy = CX, ICERIK[3] - 20
            c.d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=rgba(st.r["cizgi"], .3), width=8)
            c.d.arc([cx - r, cy - r, cx + r, cy + r], -90, -90 + 360 * (kalan % 1 or 1), fill=rgba(st.r["vurgu"], 1),
                    width=8)
            c.d.text((cx, cy), str(int(math.ceil(kalan))), font=st.F("rakam", 48), fill=rgba(st.r["metin"], 1),
                     anchor="mm")


TURLER2 = {"grafik": grafik, "zaman_cizelgesi": zaman_cizelgesi, "telefon": telefon, "once_sonra": once_sonra,
           "kod": kod, "soru": soru}

ALANLAR2 = {
    "grafik": "tur (sutun|yatay|cizgi|alan|pasta|halka|lolipop|yigin|ilerleme|piktogram), baslik, veriler: [{etiket, deger}], birim, ondalik, vurgu, kaynak, maks (ilerleme), merkez + merkez_alt (halka)",
    "zaman_cizelgesi": "baslik, olaylar: [{etiket, metin, baslangic}]",
    "telefon": "dosya (ekran görüntüsü, isteğe bağlı), kaydir, bildirimler: [{baslik, metin, zaman, baslangic}]",
    "once_sonra": "once (dosya), sonra (dosya), gecis_baslangic, etiketler, alt",
    "kod": "kod (\\n ile satırlar), dil, baslik, vurgu_satir, hiz",
    "soru": "soru, secenekler (2–4), dogru (0'dan başlayan sıra), cevap_baslangic, geri_sayim",
}
ZORUNLU2 = {"grafik": ["veriler"], "zaman_cizelgesi": ["olaylar"], "telefon": [], "once_sonra": ["once", "sonra"],
            "kod": ["kod"], "soru": ["soru", "secenekler"]}
ALT_LISTE = {"liste": "ogeler", "sohbet": "mesajlar", "zaman_cizelgesi": "olaylar", "telefon": "bildirimler"}
DOSYA_ALANI = {"resim": ["dosya"], "telefon": ["dosya"], "once_sonra": ["once", "sonra"]}
