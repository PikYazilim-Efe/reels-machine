"""Kapak: 1080×1920, başlık 3:4 profil ızgarası alanında (y 240–1680) kalacak şekilde."""
from PIL import ImageDraw

from .ortak import ICERIK, W, rgba
from .sahneler import Tuval

IZGARA = (240, 1680)


def kapak_ciz(stil, kapak):
    satirlar = kapak.get("metin") or ["BAŞLIK"]
    satirlar = satirlar if isinstance(satirlar, list) else [satirlar]
    vurgu = kapak.get("vurgu", len(satirlar) - 1)
    c = Tuval(stil, stil.zemin())
    c.ilk = True
    cx = W / 2
    gen = W - 160
    bas = 260 if "bebas" in stil.f["baslik"][0].lower() else 170
    boyut = bas
    for x in satirlar:
        while boyut > 70 and stil.genislik(x, "baslik", boyut) > gen:
            boyut -= 6
    ara = boyut * 1.06
    orta = (IZGARA[0] + IZGARA[1]) / 2
    y0 = orta - ara * (len(satirlar) - 1) / 2
    if kapak.get("ust"):
        u = stil.yazi(stil.baslik_metni(kapak["ust"]), "govde", 52, stil.r["vurgu"], parilti=False)
        f = stil.F("govde", 52)
        w = f.getlength(stil.temiz(stil.baslik_metni(kapak["ust"]), "govde")) + 70
        yy = y0 - boyut * .95 - 20
        c.d.rounded_rectangle([cx - w / 2, yy - 46, cx + w / 2, yy + 46], radius=46, fill=rgba(stil.r["metin"], 1))
        u2 = stil.yazi(stil.baslik_metni(kapak["ust"]), "govde", 52, stil.r["zemin"], parilti=False)
        c.koy(u2, cx, yy, 0, 0)
    for i, x in enumerate(satirlar):
        renk = stil.r["vurgu"] if i == vurgu else stil.r["metin"]
        c.koy(stil.yazi(stil.baslik_metni(x), "baslik", boyut, renk), cx, y0 + i * ara, 0, 0)
    if kapak.get("alt"):
        c.koy(stil.yazi(kapak["alt"], "govde", 56, stil.r["soluk"], parilti=False), cx,
              y0 + (len(satirlar) - 1) * ara + boyut * .9, 0, 0)
    d = ImageDraw.Draw(c.im, "RGBA")
    yb = y0 + (len(satirlar) - 1) * ara + boyut * (1.55 if kapak.get("alt") else 1.0)
    d.rounded_rectangle([cx - 90, yb, cx + 90, yb + 14], radius=7, fill=rgba(stil.r["vurgu"], 1))
    if stil.logo is not None and "kapak" in stil.logo_yerleri:
        stil.logo_koy(c, cx, min(IZGARA[1] - 90, yb + 150), 120)
    return c.im, c.log


def kapak_metni(plan):
    if plan.get("kapak"):
        return plan["kapak"]
    from .proje import tip_coz
    for s in plan.get("sahneler", []):
        tip = tip_coz(s.get("tip") or s.get("type"))
        if tip == "baslik":
            m = s["metin"]
            return {"metin": m if isinstance(m, list) else [m], "ust": s.get("ust")}
        if tip == "kinetik":  # kinetik kanca: kelimeleri 2–3 satıra böl
            k = s["metin"].split()
            n = max(1, (len(k) + 2) // 3)
            return {"metin": [" ".join(k[i:i + n]) for i in range(0, len(k), n)][:3]}
    return {"metin": ["YENİ VİDEO"]}
