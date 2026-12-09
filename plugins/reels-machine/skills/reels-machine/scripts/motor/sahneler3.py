"""Üçüncü paket sahne türleri: kinetik, sira, mit_gercek, yuzde, yorum, vs, fiyat, takvim."""
import math

from PIL import Image, ImageDraw

from .ortak import ICERIK, cl, desteklenen, eback, eo, p, rgba
from .sahneler import CX, GEN, ORTA_Y, _carpi, _cikis, _rakam_bicim, _satirlar, _tik, _ust_etiket
from .sahneler2 import _gorsel, _kapla

_SPRITE = {}


def _yaziyla(c, metin, rol, boyut, renk, x, y, a=1.0, anchor="mm"):
    """Animasyonsuz düz yazı (kart içleri için); QC kaydı da tutar."""
    st = c.stil
    m = st.bicim(metin, rol)
    f = st.F(rol, int(boyut))
    c.d.text((x, y), m, font=f, fill=rgba(renk, a), anchor=anchor)
    bb = c.d.textbbox((x, y), m, font=f, anchor=anchor)
    c.log.append((*bb, "yazi"))
    return bb


def _sigdir(st, metin, rol, bas, max_w, en_az=36):
    b = bas
    while b > en_az and st.genislik(metin, rol, b) > max_w:
        b -= 4
    return b


def _ilk_kare(c, s):
    return c.ilk and s["t0"] <= .6


# ---------------- kinetik yazı ----------------
def kinetik(c, t, s):
    """Söylenen kelime söylendiği anda ekrana çarpar. Kancalar ve güçlü cümleler için."""
    st = c.stil
    kelimeler = s["metin"].split()
    zamanlar = s.get("_kelime_t") or [s["t0"] + (s["t1"] - s["t0"]) * .8 * i / len(kelimeler)
                                      for i in range(len(kelimeler))]
    vurgu = {x.strip(".,!?:;").lower() for x in s.get("vurgu", [])}
    gor = [st.bicim(k, "baslik") for k in kelimeler]
    max_w = GEN - 40
    boyut = int(s.get("boyut", 150))
    while True:
        bosluk = st.F("baslik", boyut).getlength(" ")
        satirlar, sat, gen = [], [], 0
        for i, k in enumerate(gor):
            w = st.genislik(kelimeler[i], "baslik", boyut)
            if sat and gen + bosluk + w > max_w:
                satirlar.append(sat)
                sat, gen = [], 0
            sat.append((i, w))
            gen += (bosluk if len(sat) > 1 else 0) + w
        satirlar.append(sat)
        if (len(satirlar) <= 6 and all(w <= max_w for _, w in sum(satirlar, []))) or boyut <= 56:
            break
        boyut -= 8
    ara = boyut * 1.12
    y0 = ORTA_Y - ara * (len(satirlar) - 1) / 2
    hepsi = _ilk_kare(c, s)
    simdiki = max([i for i, z in enumerate(zamanlar) if t >= z] or [-1])
    for r, sat in enumerate(satirlar):
        top = sum(w for _, w in sat) + bosluk * (len(sat) - 1)
        x = CX - top / 2
        for i, w in sat:
            if t < zamanlar[i] and not hepsi:
                x += w + bosluk
                continue
            if i == simdiki:
                renk = st.r["vurgu"]
            elif kelimeler[i].strip(".,!?:;").lower() in vurgu:
                renk = st.r["vurgu2"]
            else:
                renk = st.r["metin"]
            sp = st.yazi(kelimeler[i], "baslik", boyut, renk)
            c.koy(sp, x + w / 2, y0 + r * ara, t, s["t0"] if hepsi else zamanlar[i], tip="pop", cikis=_cikis(s))
            x += w + bosluk


# ---------------- sıralama / geri sayım ----------------
def sira(c, t, s):
    """'En iyi 5' tarzı geri sayım: sıralar baştan boş görünür, söylendikçe açılır."""
    st = c.stil
    ogeler = s["ogeler"]
    n = len(ogeler)
    for k, o in enumerate(ogeler):
        o.setdefault("no", n - k)
    y = ICERIK[1] + 50
    if s.get("baslik"):
        sat, b = _satirlar(st, st.baslik_metni(s["baslik"]), "baslik", 92, max_satir=2, en_az=50)
        for i, x in enumerate(sat):
            c.koy(st.yazi(x, "baslik", b, st.r["metin"]), CX, y + i * b * 1.05, t, s["t0"], cikis=_cikis(s))
        y += len(sat) * b * 1.05 + 40
    sirali = sorted(ogeler, key=lambda o: int(o["no"]))
    satir_h = min(160, (ICERIK[3] - y) / max(1, n))
    acik = [o for o in ogeler if t >= o["t"]]
    aktif = acik[-1] if acik else None
    for r, o in enumerate(sirali):
        yy = y + r * satir_h + satir_h / 2
        box = (ICERIK[0] + 10, yy - satir_h * .42, ICERIK[2] - 10, yy + satir_h * .42)
        gorundu = t >= o["t"]
        c.kart(box, t, s["t0"] + r * .06, dolgu=st.r["kart"],
               golge=st.r["vurgu"] if o is aktif else None, cikis=_cikis(s))
        sc, a, dy = c.giris(t, s["t0"] + r * .06)
        if a < .9:
            continue
        renk_no = st.r["vurgu"] if o is aktif else (st.r["kart_metin"] if gorundu else st.r["soluk"])
        no = st.yazi(f"#{o['no']}", "rakam", int(satir_h * .46), renk_no, parilti=False)
        c.koy(no, box[0] + 85, yy, t, s["t0"], cikis=_cikis(s))
        if gorundu:
            sat, b = _satirlar(st, o["metin"], "govde", int(satir_h * .34), max_w=box[2] - box[0] - 220,
                               max_satir=2, en_az=32)
            for j, x in enumerate(sat):
                sp = st.yazi(x, "govde", b, st.r["kart_metin"], parilti=False)
                c.koy(sp, box[0] + 170, yy + (j - (len(sat) - 1) / 2) * b * 1.2, t, o["t"], tip="pop",
                      cikis=_cikis(s), hiza="sol")
        else:
            c.koy(st.yazi("? ? ?", "govde", int(satir_h * .32), st.r["soluk"], parilti=False), box[0] + 170, yy,
                  t, s["t0"], cikis=_cikis(s), hiza="sol")


# ---------------- mit / gerçek ----------------
def _damga(st, metin, renk, boyut=120):
    k = (st.ad, metin, tuple(renk), boyut)
    if k not in _SPRITE:
        m = st.bicim(metin, "baslik")
        while boyut > 40 and st.F("baslik", boyut).getlength(m) > 330:
            boyut -= 4
        f = st.F("baslik", boyut)
        bb = f.getbbox(m)
        w, h = bb[2] - bb[0] + 90, bb[3] - bb[1] + 70
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([6, 6, w - 6, h - 6], radius=18, outline=rgba(renk, 1), width=10)
        d.text((w / 2, h / 2), m, font=f, fill=rgba(renk, 1), anchor="mm")
        _SPRITE[k] = im.rotate(-13, expand=True, resample=Image.BICUBIC)
    return _SPRITE[k]


def _etiket_cip(c, metin, x, y, renk, a=1.0):
    st = c.stil
    f = st.F("govde", 34)
    m = st.bicim(metin, "baslik")
    w = f.getlength(m) + 44
    c.d.rounded_rectangle([x, y - 28, x + w, y + 28], radius=28, fill=rgba(renk, a))
    c.d.text((x + w / 2, y), m, font=f, fill=rgba((255, 255, 255), a), anchor="mm")
    c.log.append((x, y - 28, x + w, y + 28, "etiket"))


def mit_gercek(c, t, s):
    """Üstte yaygın inanış; 'YANLIŞ' damgası iner; altta gerçek açılır."""
    st = c.stil
    t_g = s.get("_t_gecis", s["t0"] + (s["t1"] - s["t0"]) * .45)
    etiket = s.get("etiketler", ["Yaygın inanış", "Gerçek"])
    dondu = t >= t_g
    kx0, kx1 = ICERIK[0] + 10, ICERIK[2] - 10
    sat, b = _satirlar(st, s["mit"], "govde", 56, max_w=kx1 - kx0 - 100, max_satir=3, en_az=36)
    h1 = len(sat) * b * 1.28 + 160
    sat2, b2 = _satirlar(st, s["gercek"], "baslik", 72, max_w=kx1 - kx0 - 100, max_satir=4, en_az=40)
    h2 = len(sat2) * b2 * 1.15 + 160
    y1 = max(ICERIK[1] + 20, ORTA_Y - (h1 + 70 + h2) / 2)
    c.kart((kx0, y1, kx1, y1 + h1), t, s["t0"], cikis=_cikis(s))
    sc, a, dy = c.giris(t, s["t0"])
    if a > .9:
        _etiket_cip(c, etiket[0], kx0 + 40, y1 + 50, st.r["soluk"])
        for i, x in enumerate(sat):
            _yaziyla(c, x, "govde", b, st.r["kart_metin"], CX, y1 + 125 + i * b * 1.28, .55 if dondu else 1)
    if dondu:
        k = eo(p(t, t_g, t_g + .22))
        dm = _damga(st, s.get("damga", "Yanlış"), st.r["kotu"], 84)
        olc = 1.7 - .7 * k
        im = dm.resize((int(dm.width * olc), int(dm.height * olc)), Image.BILINEAR)
        if k < 1:
            im.putalpha(im.getchannel("A").point(lambda v: int(v * cl(k * 1.5))))
        mx, my = kx1 - dm.width / 2 + 20, y1 + h1 + 12  # kartın sağ alt köşesine biner
        x, y = int(mx - im.width / 2), int(my - im.height / 2)
        c.im.paste(im, (x, y), im)
        c.log.append((x, y, x + im.width, y + im.height, "damga"))
        t2 = t_g + .3
        y2 = y1 + h1 + 70
        c.kart((kx0, y2, kx1, y2 + h2), t, t2, golge=st.r["iyi"], cikis=_cikis(s))
        sc, a2, dy2 = c.giris(t, t2)
        if a2 > .9:
            _etiket_cip(c, etiket[1], kx0 + 40, y2 + 50, st.r["iyi"])
            _tik(c.d, kx1 - 70, y2 + 50, 50, st.r["iyi"])
            for i, x in enumerate(sat2):
                _yaziyla(c, st.baslik_metni(x), "baslik", b2, st.r["kart_metin"], CX, y2 + 130 + i * b2 * 1.15)


# ---------------- yüzde halkası ----------------
def yuzde(c, t, s):
    st = c.stil
    hedef = float(s["deger"])
    ond = int(s.get("ondalik", 0))
    k = 1 if _ilk_kare(c, s) else eo(p(t, s["t0"] + .1, s["t0"] + 1.3))
    sc, a, dy = c.giris(t, s["t0"])
    if a <= .01:
        return
    r, kal = 270, 46
    cx, cy = CX, ORTA_Y - 80 + dy
    _ust_etiket(c, t, s, cy - r - 80)
    box = [cx - r, cy - r, cx + r, cy + r]
    c.d.ellipse(box, outline=rgba(st.r["cizgi"], a * .35), width=kal)
    aci = 360 * cl(hedef / 100) * k
    if aci > .5:
        c.d.arc(box, -90, -90 + aci, fill=rgba(st.r["vurgu"], a), width=kal)
        for ang in (-90, -90 + aci):  # yuvarlak uçlar
            rr = math.radians(ang)
            px, py = cx + (r - kal / 2) * math.cos(rr), cy + (r - kal / 2) * math.sin(rr)
            c.d.ellipse([px - kal / 2, py - kal / 2, px + kal / 2, py + kal / 2], fill=rgba(st.r["vurgu"], a))
    yazi = f"{s.get('on_ek', '%')}{_rakam_bicim(hedef * k, ond)}{s.get('son_ek', '')}"
    son = f"{s.get('on_ek', '%')}{_rakam_bicim(hedef, ond)}{s.get('son_ek', '')}"
    b = _sigdir(st, son, "rakam", 170, r * 1.45, 60)
    c.koy(st.yazi(yazi, "rakam", b, st.r["metin"], parilti=False), cx, cy, t, s["t0"], cikis=_cikis(s))
    c.log.append((*box, "halka"))
    if s.get("alt"):
        sat, b2 = _satirlar(st, s["alt"], "govde", 56, max_satir=3)
        for i, x in enumerate(sat):
            c.koy(st.yazi(x, "govde", b2, st.r["metin"], parilti=False), CX, cy + r + 90 + i * b2 * 1.25, t,
                  s["t0"] + .4, cikis=_cikis(s))


# ---------------- yorum cevabı ----------------
def _kalp(d, x, y, s, renk, a=1):
    d.ellipse([x - s, y - s * .6, x, y + s * .4], fill=rgba(renk, a))
    d.ellipse([x, y - s * .6, x + s, y + s * .4], fill=rgba(renk, a))
    d.polygon([(x - s * .97, y), (x + s * .97, y), (x, y + s * 1.05)], fill=rgba(renk, a))


def yorum(c, t, s):
    """Takipçi yorumu kartı + videonun cevabı. Gerçek yorumu sahibinin izniyle ya da isimsiz kullan."""
    st = c.stil
    kx0, kx1 = ICERIK[0] + 10, ICERIK[2] - 10
    sat, b = _satirlar(st, s["metin"], "govde", 48, max_w=kx1 - kx0 - 190, max_satir=4, en_az=34)
    h = len(sat) * b * 1.28 + 190
    t_c = s.get("_t_cevap", s["t0"] + (s["t1"] - s["t0"]) * .35)
    cevapli = bool(s.get("cevap"))
    y0 = ICERIK[1] + 40 if cevapli else ORTA_Y - h / 2
    c.kart((kx0, y0, kx1, y0 + h), t, s["t0"], cikis=_cikis(s))
    sc, a, dy = c.giris(t, s["t0"])
    if a > .9:
        ad = s.get("kullanici", "takipci")
        c.d.ellipse([kx0 + 36, y0 + 36, kx0 + 126, y0 + 126], fill=rgba(st.r["vurgu2"], 1))
        bas = desteklenen(ad, st.f["baslik"])[:1].upper() or "?"
        _yaziyla(c, bas, "baslik", 50, (255, 255, 255), kx0 + 81, y0 + 81)
        _yaziyla(c, ad, "govde", 38, st.r["kart_metin"], kx0 + 150, y0 + 62, anchor="lm")
        if s.get("tarih"):
            _yaziyla(c, s["tarih"], "govde", 30, st.r["soluk"], kx1 - 40, y0 + 62, anchor="rm")
        for i, x in enumerate(sat):
            _yaziyla(c, x, "govde", b, st.r["kart_metin"], kx0 + 150, y0 + 120 + i * b * 1.28, anchor="lm")
        yb = y0 + h - 48
        _kalp(c.d, kx0 + 172, yb - 4, 20, st.r["kotu"])
        if s.get("begeni") is not None:
            v = s["begeni"]
            v = _rakam_bicim(float(v), 0) if isinstance(v, (int, float)) else str(v)
            _yaziyla(c, v, "govde", 32, st.r["soluk"], kx0 + 205, yb, anchor="lm")
        _yaziyla(c, s.get("yanitla", "Yanıtla"), "govde", 32, st.r["soluk"], kx0 + 330, yb, anchor="lm")
    if cevapli and t >= t_c:
        y = y0 + h + 90
        _etiket_cip(c, s.get("cevap_etiket", "Cevap"), CX - 80, y, st.r["vurgu"], cl(p(t, t_c, t_c + .2)))
        sat2, b2 = _satirlar(st, st.baslik_metni(s["cevap"]), "baslik", 92, max_satir=4, en_az=48)
        for i, x in enumerate(sat2):
            c.koy(st.yazi(x, "baslik", b2, st.r["metin"]), CX, y + 110 + i * b2 * 1.08, t, t_c + .1 + i * .07,
                  cikis=_cikis(s))


# ---------------- VS ----------------
def vs(c, t, s):
    """İki rakip, ölçüt ölçüt çubuklarla kapışır."""
    st = c.stil
    sol, sag = s["sol"], s["sag"]
    sol = sol if isinstance(sol, dict) else {"ad": sol}
    sag = sag if isinstance(sag, dict) else {"ad": sag}
    yarim = GEN / 2 - 110
    y = ICERIK[1] + 110
    for i, ko in enumerate((sol, sag)):
        sat, b = _satirlar(st, st.baslik_metni(ko["ad"]), "baslik", 96, max_w=yarim, max_satir=2, en_az=28)
        x = ICERIK[0] + yarim / 2 + 10 if i == 0 else ICERIK[2] - yarim / 2 - 10
        renk = st.r["vurgu"] if i == 0 else st.r["vurgu2"]
        for j, satir in enumerate(sat):
            c.koy(st.yazi(satir, "baslik", b, renk), x, y + (j - (len(sat) - 1) / 2) * b * 1.08, t,
                  s["t0"] + i * .1, cikis=_cikis(s))
    sc, a, dy = c.giris(t, s["t0"] + .2, "pop")
    if a > .01:
        r = 78 * sc
        c.d.ellipse([CX - r, y - r, CX + r, y + r], fill=rgba(st.r["metin"], a))
        c.d.text((CX, y), "VS", font=st.F("rakam", int(64 * sc) + 1), fill=rgba(st.r["zemin"], a), anchor="mm")
    olc = s.get("olcutler", [])
    if not olc:
        return
    y = ICERIK[1] + 280
    adim = min(170, (ICERIK[3] - y) / len(olc))
    ond = int(s.get("ondalik", 0))
    birim = s.get("birim", "")
    yarim_bar = GEN / 2 - 120
    for i, o in enumerate(olc):
        if t < o["t"]:
            continue
        yy = y + i * adim + adim * .3
        k = 1 if _ilk_kare(c, s) else eo(p(t, o["t"], o["t"] + .55))
        _yaziyla(c, st.bicim(o["etiket"], "govde"), "govde", 36, st.r["metin"], CX, yy, cl(k * 3))
        by = yy + 52
        vs_, vg = float(o["sol"]), float(o["sag"])
        mx = max(vs_, vg) or 1  # her ölçüt kendi içinde ölçeklenir (farklı birimler karışabilir)
        for j, v in enumerate((vs_, vg)):
            w = yarim_bar * v / mx * k
            kazandi = v >= (vg if j == 0 else vs_)
            renk = st.r["vurgu"] if j == 0 else st.r["vurgu2"]
            aa = 1 if kazandi else .45
            c.d.rounded_rectangle([CX - 8 - yarim_bar, by - 20, CX - 8, by + 20] if j == 0 else
                                  [CX + 8, by - 20, CX + 8 + yarim_bar, by + 20], radius=20,
                                  fill=rgba(st.r["cizgi"], .25))
            if w > 2:
                kutu = [CX - 8 - w, by - 20, CX - 8, by + 20] if j == 0 else [CX + 8, by - 20, CX + 8 + w, by + 20]
                c.d.rounded_rectangle(kutu, radius=20, fill=rgba(renk, aa))
            deger = f"{_rakam_bicim(v * k, ond)}{birim}"
            _yaziyla(c, deger, "rakam", 40, st.r["metin"], CX - 30 - yarim_bar if j == 0 else CX + 30 + yarim_bar,
                     by, cl(k * 2), anchor="rm" if j == 0 else "lm")


# ---------------- fiyat etiketi ----------------
def _para(st, v, ondalik=None):
    if isinstance(v, str):
        return v
    ond = ondalik if ondalik is not None else (0 if float(v).is_integer() else 2)
    return _rakam_bicim(float(v), ond)


def fiyat(c, t, s):
    """Ürün + eski fiyat (çizilir) + yeni fiyat + indirim rozeti. Esnaf ve e-ticaret için."""
    st = c.stil
    para = s.get("para", "₺")
    if para == "₺" and not desteklenen("₺", st.f["rakam"]):
        para = "TL"
    ek = lambda v: f"{_para(st, v)} {para}" if para else _para(st, v)
    sat, b = _satirlar(st, st.baslik_metni(s["urun"]), "baslik", 84, max_satir=2, en_az=44)
    m_eski = ek(s["eski"]) if s.get("eski") is not None else None
    be = _sigdir(st, m_eski, "rakam", 76, GEN - 100, 40) if m_eski else 0
    m_yeni = ek(s["yeni"])
    bn = _sigdir(st, m_yeni, "rakam", 170, GEN - 60, 60)
    sat2, b2 = _satirlar(st, s["alt"], "govde", 46, max_satir=2) if s.get("alt") else ([], 0)
    diger = 50 + len(sat) * b * 1.05 + 30 + (be * 1.1 + 25 if m_eski else 0) + bn * 1.05 + len(sat2) * b2 * 1.25
    y = ICERIK[1] + 10
    if s.get("_tam_yol"):
        bw = GEN - 40
        bh = int(max(300, min(560, ICERIK[3] - y - 40 - diger)))
        k = 1 + .06 * p(t, s["t0"], s["t1"])
        src = _gorsel(s["_tam_yol"])
        kirp = _kapla(src, int(bw * k), int(bh * k)).resize((bw, bh), Image.BILINEAR) if k > 1.001 else _kapla(src, bw, bh)
        sc, a, dy = c.giris(t, s["t0"], "kay")
        if a > .01:
            mask = Image.new("L", (bw, bh), 0)
            ImageDraw.Draw(mask).rounded_rectangle([0, 0, bw, bh], radius=34, fill=int(255 * a))
            c.im.paste(kirp, (int(CX - bw / 2), int(y + dy)), mask)
            c.log.append((CX - bw / 2, y, CX + bw / 2, y + bh, "resim"))
        rozet_xy = (ICERIK[2] - 110, y + 70)
        y += bh + 30
    else:
        y = ORTA_Y - diger / 2 - 20
        rozet_xy = (ICERIK[2] - 120, y - 30)
    for i, x in enumerate(sat):
        c.koy(st.yazi(x, "baslik", b, st.r["metin"]), CX, y + 50 + i * b * 1.05, t, s["t0"] + .1, cikis=_cikis(s))
    y += 50 + len(sat) * b * 1.05 + 30
    t_eski = s["t0"] + .35
    if m_eski:
        c.koy(st.yazi(m_eski, "rakam", be, st.r["soluk"], parilti=False), CX, y, t, t_eski, cikis=_cikis(s))
        kk = eo(p(t, t_eski + .35, t_eski + .7))
        if kk > 0:
            w = st.genislik(m_eski, "rakam", be) + 30
            c.d.line([(CX - w / 2, y + be * .1), (CX - w / 2 + w * kk, y - be * .15)], fill=rgba(st.r["kotu"], 1),
                     width=max(6, be // 10))
        y += be * 1.1 + 25
    t_yeni = t_eski + (.75 if m_eski else 0)
    c.koy(st.yazi(m_yeni, "rakam", bn, st.r["vurgu"]), CX, y + bn * .45, t, t_yeni, tip="pop", cikis=_cikis(s))
    y += bn * 1.05
    for i, x in enumerate(sat2):
        c.koy(st.yazi(x, "govde", b2, st.r["soluk"], parilti=False), CX, y + i * b2 * 1.25, t, t_yeni + .2,
              cikis=_cikis(s))
    if s.get("rozet"):
        sc, a, dy = c.giris(t, t_yeni + .15, "pop")
        if a > .01:
            rx, ry = rozet_xy
            r = 105 * sc
            pts = []
            for i in range(32):
                ang = math.pi * 2 * i / 32 + t * .4
                rr = r if i % 2 == 0 else r * .86
                pts.append((rx + rr * math.cos(ang), ry + rr * math.sin(ang)))
            c.d.polygon(pts, fill=rgba(st.r["kotu"], a))
            satr, br = _satirlar(st, st.baslik_metni(s["rozet"]), "baslik", 46, max_w=r * 1.4, max_satir=2, en_az=22)
            for i, x in enumerate(satr):
                c.d.text((rx, ry + (i - (len(satr) - 1) / 2) * br * 1.05), x, font=st.F("baslik", br),
                         fill=rgba((255, 255, 255), a), anchor="mm")
            c.log.append((rx - r, ry - r, rx + r, ry + r, "rozet"))


# ---------------- takvim ----------------
def takvim(c, t, s):
    """Tarih duyurusu: takvim yaprağı + etkinlik adı + saat ve yer."""
    st = c.stil
    sc, a, dy = c.giris(t, s["t0"])
    if a <= .01:
        return
    w, h = 520, 560
    x0, y0 = CX - w / 2, ICERIK[1] + 40 + dy
    c.d.rounded_rectangle([x0 + 10, y0 + 18, x0 + w + 10, y0 + h + 18], radius=36, fill=rgba(st.r["golge"], a * .25))
    c.d.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=36, fill=rgba((255, 255, 255), a))
    c.d.rounded_rectangle([x0, y0, x0 + w, y0 + 150], radius=36, fill=rgba(st.r["vurgu"], a))
    c.d.rectangle([x0, y0 + 110, x0 + w, y0 + 150], fill=rgba(st.r["vurgu"], a))
    for hx in (x0 + 120, x0 + w - 120):
        c.d.rounded_rectangle([hx - 14, y0 - 30, hx + 14, y0 + 40], radius=14, fill=rgba((60, 60, 70), a))
    c.log.append((x0, y0, x0 + w, y0 + h, "takvim"))
    if a > .9:
        ay = st.bicim(s["ay"], "baslik")
        ay = ay if not st.d.get("buyuk_harf") else ay
        _yaziyla(c, st.baslik_metni(s["ay"]) + (f" {s['yil']}" if s.get("yil") else ""), "baslik",
                 _sigdir(st, st.baslik_metni(s["ay"]), "baslik", 70, w - 60, 30), (255, 255, 255), CX, y0 + 78)
        k = 1 if _ilk_kare(c, s) else eback(p(t, s["t0"] + .2, s["t0"] + .55))
        if k > .02:
            bg = int(250 * max(k, .05))
            c.d.text((CX, y0 + 340), str(s["gun"]), font=st.F("rakam", bg), fill=rgba((25, 25, 30), cl(k * 2)),
                     anchor="mm")
            c.log.append((CX - 150, y0 + 220, CX + 150, y0 + 460, "yazi"))
        if s.get("gun_adi"):
            _yaziyla(c, s["gun_adi"], "govde", 44, (110, 110, 120), CX, y0 + h - 60)
    y = ICERIK[1] + 40 + h + 110
    if s.get("metin"):
        sat, b = _satirlar(st, st.baslik_metni(s["metin"]), "baslik", 96, max_satir=2, en_az=48)
        for i, x in enumerate(sat):
            c.koy(st.yazi(x, "baslik", b, st.r["metin"]), CX, y + i * b * 1.06, t, s["t0"] + .35, cikis=_cikis(s))
        y += len(sat) * b * 1.06 + 20
    detay = " · ".join(x for x in (s.get("saat"), s.get("alt")) if x)
    if detay:
        sat2, b2 = _satirlar(st, detay, "govde", 50, max_satir=2)
        for i, x in enumerate(sat2):
            c.koy(st.yazi(x, "govde", b2, st.r["soluk"], parilti=False), CX, y + 20 + i * b2 * 1.25, t, s["t0"] + .5,
                  cikis=_cikis(s))


TURLER3 = {"kinetik": kinetik, "sira": sira, "mit_gercek": mit_gercek, "yuzde": yuzde, "yorum": yorum, "vs": vs,
           "fiyat": fiyat, "takvim": takvim}
ALANLAR3 = {
    "kinetik": "metin (seslendirmede geçen cümle; kelimeler söylendikçe çıkar), vurgu (kalıcı renkli kelimeler), boyut",
    "sira": "baslik, ogeler: [{metin, no, baslangic}] (söylenme sırasıyla: 5, 4, 3, 2, 1)",
    "mit_gercek": "mit, gercek, gecis_baslangic (damganın ineceği kelimeler), etiketler [2], damga",
    "yuzde": "deger (0–100), on_ek (varsayılan %), son_ek, ondalik, ust, alt",
    "yorum": "kullanici, metin, begeni, tarih (ör. 2 sa), cevap, cevap_baslangic",
    "vs": "sol {ad}, sag {ad}, olcutler: [{etiket, sol, sag, baslangic}], birim, ondalik",
    "fiyat": "urun, yeni, eski, para (varsayılan ₺), rozet, alt, dosya (ürün fotoğrafı, isteğe bağlı)",
    "takvim": "gun, ay, yil, gun_adi, metin (etkinlik), saat, alt (yer)",
}
ZORUNLU3 = {"kinetik": ["metin"], "sira": ["ogeler"], "mit_gercek": ["mit", "gercek"], "yuzde": ["deger"],
            "yorum": ["metin"], "vs": ["sol", "sag"], "fiyat": ["urun", "yeni"], "takvim": ["gun", "ay"]}
ALT_LISTE3 = {"sira": "ogeler", "vs": "olcutler"}
DOSYA_ALANI3 = {"fiyat": ["dosya"]}
