"""Grafik sahnesinin ek çeşitleri: alan, pasta, halka, lolipop, yigin, ilerleme, piktogram.

Hepsi `grafik` sahnesinden `tur` alanıyla seçilir; veri biçimi aynıdır: veriler: [{etiket, deger}].
"""
import colorsys
import math

from PIL import Image, ImageDraw

from .ortak import ICERIK, cl, eo, hex2rgb, p, rgba
from .sahneler import CX, GEN, _rakam_bicim, _satirlar

GRAFIK_TURLERI = {
    "sutun": "Dikey sütunlar", "yatay": "Yatay çubuklar", "cizgi": "Zaman içinde değişim (çizgi)",
    "alan": "Çizginin altı dolu (alan)", "pasta": "Pasta dilimleri (bütünün parçaları)",
    "halka": "Halka (ortası boş pasta, ortada toplam)", "lolipop": "İnce çubuk + nokta (sade sıralama)",
    "yigin": "Tek %100 çubukta paylar", "ilerleme": "İlerleme çubukları (hedefe göre doluluk)",
    "piktogram": "10×10 nokta tablosu (100 kişiden kaçı)",
}


GOSTERGE_H = 58  # gösterge satır yüksekliği


def renkler(st, n):
    """Stilin renklerinden n renklik palet; yetmezse vurgu renginin tonunu döndürerek üretir."""
    taban = [st.r["vurgu"], st.r["vurgu2"], st.r["iyi"], st.r["kotu"], st.r["soluk"]]
    out = []
    for r in taban:
        if tuple(r) not in [tuple(x) for x in out]:
            out.append(tuple(r))
    h, l, s = colorsys.rgb_to_hls(*[x / 255 for x in st.r["vurgu"]])
    i = 1
    while len(out) < n:
        rr, gg, bb = colorsys.hls_to_rgb((h + i * .13) % 1, l, s)
        out.append((int(rr * 255), int(gg * 255), int(bb * 255)))
        i += 1
    return out[:n]


def _gosterge(c, t, s, veri, renk, y, deger_metni, ti=None):
    """Renk noktası + etiket + değer satırları (pasta, halka, yığın, piktogram için)."""
    st = c.stil
    satir_h = GOSTERGE_H
    for i, v in enumerate(veri):
        yy = y + i * satir_h
        tt = (ti if ti is not None else s["t0"]) + .1 * i
        sc, a, dy = c.giris(t, tt)
        if a <= .01:
            continue
        c.d.ellipse([ICERIK[0] + 60, yy - 16 + dy, ICERIK[0] + 92, yy + 16 + dy], fill=rgba(renk[i], a))
        sat, b = _satirlar(st, str(v["etiket"]), "govde", 40, max_w=GEN - 330, max_satir=1, en_az=26)
        c.koy(st.yazi(sat[0], "govde", b, st.r["metin"], parilti=False), ICERIK[0] + 116, yy, t, tt, hiza="sol")
        c.koy(st.yazi(deger_metni(v), "rakam", 42, st.r["metin"], parilti=False), ICERIK[2] - 60
              - st.genislik(deger_metni(v), "rakam", 42), yy, t, tt, hiza="sol")
    return y + len(veri) * satir_h


def _yuzde(v, toplam, ond):
    return f"%{_rakam_bicim(100 * float(v) / (toplam or 1), ond)}"


def _pasta(c, t, s, veri, ust, alt, deger, vurgu, mx, a, dy, halka=False):
    st = c.stil
    toplam = sum(float(v["deger"]) for v in veri) or 1
    ond = int(s.get("ondalik", 0))
    renk = renkler(st, len(veri))
    r = int(max(110, min(260, (alt - 40 - ust - 20 - 60 - len(veri) * GOSTERGE_H) / 2)))
    cx, cy = CX, ust + r + 20
    k = 1 if (c.ilk and s["t0"] <= .6) else eo(p(t, s["t0"] + .1, s["t0"] + 1.1))
    olc = 2
    katman = Image.new("RGBA", (2 * r * olc, 2 * r * olc), (0, 0, 0, 0))
    d = ImageDraw.Draw(katman)
    bas = -90.0
    for i, v in enumerate(veri):
        aci = 360 * float(v["deger"]) / toplam
        son = min(bas + aci, -90 + 360 * k)
        if son > bas:
            d.pieslice([0, 0, 2 * r * olc - 1, 2 * r * olc - 1], bas, son, fill=rgba(renk[i], a))
        bas += aci
    if halka:
        ic = int(r * .58 * olc)
        d.ellipse([r * olc - ic, r * olc - ic, r * olc + ic, r * olc + ic], fill=(0, 0, 0, 0))
    katman = katman.resize((2 * r, 2 * r), Image.LANCZOS)
    c.im.paste(katman, (int(cx - r), int(cy - r + dy)), katman)
    c.log.append((cx - r, cy - r, cx + r, cy + r, "grafik"))
    if halka:
        merkez = s.get("merkez") or deger(toplam, k)
        b = int(r * .42)
        while b > 30 and st.genislik(str(merkez), "rakam", b) > r * 1.0:
            b -= 4
        c.koy(st.yazi(str(merkez), "rakam", b, st.r["metin"], parilti=False), cx,
              cy - (22 if s.get("merkez_alt") else 0) + dy, t, s["t0"])
        if s.get("merkez_alt"):
            c.koy(st.yazi(s["merkez_alt"], "govde", 32, st.r["soluk"], parilti=False), cx, cy + b * .62 + 26 + dy, t,
                  s["t0"])
    metin = (lambda v: deger(v["deger"], 1)) if s.get("birim") else (lambda v: _yuzde(v["deger"], toplam, ond))
    _gosterge(c, t, s, veri, renk, cy + r + 60, metin, s["t0"] + .5)


def pasta(c, t, s, *args):
    _pasta(c, t, s, *args, halka=False)


def halka(c, t, s, *args):
    _pasta(c, t, s, *args, halka=True)


def alan(c, t, s, veri, ust, alt, deger, vurgu, mx, a, dy):
    st, d = c.stil, c.d
    n = len(veri)
    x0, x1 = ICERIK[0] + 60, ICERIK[2] - 60
    taban, tavan = alt - 130, ust + 90
    mn = min(0, min(float(v["deger"]) for v in veri))
    pts = [(x0 + (x1 - x0) * i / max(1, n - 1),
            taban - (taban - tavan) * (float(v["deger"]) - mn) / (mx - mn or 1) + dy) for i, v in enumerate(veri)]
    k = 1 if (c.ilk and s["t0"] <= .6) else eo(p(t, s["t0"] + .15, s["t0"] + 1.4))
    xs = x0 + (x1 - x0) * k
    gorunen = [pt for pt in pts if pt[0] <= xs + .5]
    if len(gorunen) < n and len(gorunen) >= 1:
        j = len(gorunen)
        (ax, ay), (bx, by) = pts[j - 1], pts[j]
        f = (xs - ax) / (bx - ax or 1)
        gorunen.append((xs, ay + (by - ay) * f))
    if len(gorunen) > 1:
        d.polygon(gorunen + [(gorunen[-1][0], taban + dy), (gorunen[0][0], taban + dy)],
                  fill=rgba(st.r["vurgu"], a * .35))
        d.line(gorunen, fill=rgba(st.r["vurgu"], a), width=8, joint="curve")
    d.line([(x0, taban + dy), (x1, taban + dy)], fill=rgba(st.r["cizgi"], a * .5), width=3)
    for i, (x, y) in enumerate(pts):
        if x <= xs + .5:
            c.koy(st.yazi(deger(veri[i]["deger"], 1), "rakam", 38, st.r["metin"], parilti=False), x, y - 44, t,
                  s["t0"])
            sat, b = _satirlar(st, str(veri[i]["etiket"]), "govde", 32, max_w=(x1 - x0) / n, max_satir=1, en_az=22)
            c.koy(st.yazi(sat[0], "govde", b, st.r["soluk"], parilti=False), x, taban + 44, t, s["t0"])


def lolipop(c, t, s, veri, ust, alt, deger, vurgu, mx, a, dy):
    st, d = c.stil, c.d
    n = len(veri)
    satir_h = min(150, (alt - ust) / n)
    for i, v in enumerate(veri):
        ti = s["t0"] + .15 + i * .1
        k = eo(p(t, ti, ti + .55)) if not (c.ilk and s["t0"] <= .6) else 1
        y = ust + satir_h * (i + .3)
        sat, b = _satirlar(st, str(v["etiket"]), "govde", 38, max_w=GEN - 200, max_satir=1, en_az=24)
        c.koy(st.yazi(sat[0], "govde", b, st.r["metin"], parilti=False), ICERIK[0] + 20, y, t, ti, hiza="sol")
        x0 = ICERIK[0] + 30
        w = (ICERIK[2] - 190 - x0) * float(v["deger"]) / mx * k
        yy = y + satir_h * .38 + dy
        renk = st.r["vurgu"] if (i in vurgu or not vurgu) else st.r["soluk"]
        if k > .01:
            d.line([(x0, yy), (x0 + w, yy)], fill=rgba(renk, a), width=6)
            d.ellipse([x0 + w - 18, yy - 18, x0 + w + 18, yy + 18], fill=rgba(renk, a))
            c.koy(st.yazi(deger(v["deger"], k), "rakam", 42, st.r["metin"], parilti=False), x0 + w + 34, yy, t, ti,
                  hiza="sol")


def yigin(c, t, s, veri, ust, alt, deger, vurgu, mx, a, dy):
    st, d = c.stil, c.d
    toplam = sum(float(v["deger"]) for v in veri) or 1
    ond = int(s.get("ondalik", 0))
    renk = renkler(st, len(veri))
    x0, x1 = ICERIK[0] + 30, ICERIK[2] - 30
    y0, y1 = ust + 40, ust + 200
    k = 1 if (c.ilk and s["t0"] <= .6) else eo(p(t, s["t0"] + .1, s["t0"] + 1.1))
    xs = x0 + (x1 - x0) * k
    x = x0
    for i, v in enumerate(veri):
        w = (x1 - x0) * float(v["deger"]) / toplam
        sag = min(x + w, xs)
        if sag > x + 1:
            d.rectangle([x, y0 + dy, sag, y1 + dy], fill=rgba(renk[i], a))
            yz = _yuzde(v["deger"], toplam, ond)
            if w > 130 and sag >= x + w - 1:
                c.koy(st.yazi(yz, "rakam", 44, (255, 255, 255), parilti=False), x + w / 2, (y0 + y1) / 2 + dy, t,
                      s["t0"])
        x += w
    c.log.append((x0, y0, x1, y1, "grafik"))
    metin = (lambda v: deger(v["deger"], 1)) if s.get("birim") else (lambda v: _yuzde(v["deger"], toplam, ond))
    _gosterge(c, t, s, veri, renk, y1 + 90, metin, s["t0"] + .6)


def ilerleme(c, t, s, veri, ust, alt, deger, vurgu, mx, a, dy):
    st, d = c.stil, c.d
    maks = float(s.get("maks", 100))
    n = len(veri)
    satir_h = min(170, (alt - ust) / n)
    for i, v in enumerate(veri):
        ti = s["t0"] + .15 + i * .12
        k = eo(p(t, ti, ti + .7)) if not (c.ilk and s["t0"] <= .6) else 1
        y = ust + satir_h * i + 30
        sat, b = _satirlar(st, str(v["etiket"]), "govde", 38, max_w=GEN - 260, max_satir=1, en_az=24)
        c.koy(st.yazi(sat[0], "govde", b, st.r["metin"], parilti=False), ICERIK[0] + 20, y, t, ti, hiza="sol")
        yz = deger(v["deger"], k) if s.get("birim") else f"%{_rakam_bicim(100 * float(v['deger']) / maks * k, 0)}"
        c.koy(st.yazi(yz, "rakam", 40, st.r["metin"], parilti=False), ICERIK[2] - 20 - st.genislik(yz, "rakam", 40),
              y, t, ti, hiza="sol")
        x0, x1 = ICERIK[0] + 20, ICERIK[2] - 20
        yy = y + 56 + dy
        d.rounded_rectangle([x0, yy - 16, x1, yy + 16], radius=16, fill=rgba(st.r["cizgi"], a * .3))
        w = (x1 - x0) * cl(float(v["deger"]) / maks) * k
        renk = st.r["vurgu"] if (i in vurgu or not vurgu) else st.r["soluk"]
        if w > 32:
            d.rounded_rectangle([x0, yy - 16, x0 + w, yy + 16], radius=16, fill=rgba(renk, a))


def piktogram(c, t, s, veri, ust, alt, deger, vurgu, mx, a, dy):
    st, d = c.stil, c.d
    toplam = sum(float(v["deger"]) for v in veri)
    olcek = 100 / toplam if toplam > 100 else 1          # toplam 100'ü aşarsa paylara çevir
    adet = [round(float(v["deger"]) * olcek) for v in veri]
    renk = renkler(st, len(veri))
    hucre = max(36, min(76, (GEN - 60) / 10, (alt - 40 - ust - 30 - 60 - len(veri) * GOSTERGE_H) / 10))
    x0 = CX - hucre * 5
    y0 = ust + 30
    k = 1 if (c.ilk and s["t0"] <= .6) else p(t, s["t0"] + .1, s["t0"] + 1.6)
    dolu = int(100 * k)
    sira = []
    for i, n in enumerate(adet):
        sira += [i] * n
    r = hucre * .36
    for j in range(100):
        cx, cy = x0 + hucre * (j % 10 + .5), y0 + hucre * (j // 10 + .5) + dy
        if j < len(sira) and j < dolu:
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=rgba(renk[sira[j]], a))
        else:
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=rgba(st.r["cizgi"], a * .25))
    c.log.append((x0, y0, x0 + hucre * 10, y0 + hucre * 10, "grafik"))
    _gosterge(c, t, s, veri, renk, y0 + hucre * 10 + 50, lambda v: f"{round(float(v['deger']) * olcek)}/100",
              s["t0"] + .8)


GRAFIK_EK = {"alan": alan, "pasta": pasta, "halka": halka, "lolipop": lolipop, "yigin": yigin,
             "ilerleme": ilerleme, "piktogram": piktogram}
