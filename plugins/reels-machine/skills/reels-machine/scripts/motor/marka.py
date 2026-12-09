"""Marka kiti: logo + renkler + yazı tipinden kullanıcıya özel stil üretir.

Stiller kullanıcı klasörüne yazılır (skill'in içine değil):
  ~/.config/reels-machine/stiller/<ad>.json        (REELS_MACHINE_EV ile değiştirilebilir)
  ~/.config/reels-machine/markalar/<ad>/            logo ve yazı tipleri
"""
import colorsys
import json
import os
import re
import shutil

from PIL import Image

from .ortak import FONT_DIR, STIL_DIR, hex2rgb

TR_HARFLER = "ĞÜŞİÖÇğüşıöç"


def ev_klasoru():
    return os.environ.get("REELS_MACHINE_EV") or os.path.expanduser("~/.config/reels-machine")


def kullanici_stil_klasoru():
    return os.path.join(ev_klasoru(), "stiller")


# ---------- renk ----------
def _hex(rgb):
    return "#{:02X}{:02X}{:02X}".format(*[int(max(0, min(255, round(v)))) for v in rgb])


def _parlaklik(rgb):
    def k(c):
        c = c / 255
        return c / 12.92 if c <= .03928 else ((c + .055) / 1.055) ** 2.4
    r, g, b = rgb
    return .2126 * k(r) + .7152 * k(g) + .0722 * k(b)


def kontrast(a, b):
    la, lb = _parlaklik(a), _parlaklik(b)
    return (max(la, lb) + .05) / (min(la, lb) + .05)


def kontrasta_cek(renk, zemin, hedef=3.0):
    """Rengin tonunu koruyup açıklığını, zemine karşı hedef kontrasta ulaşana kadar değiştirir."""
    h, l, s = colorsys.rgb_to_hls(*[c / 255 for c in renk])
    koyu_zemin = _parlaklik(zemin) < .3
    for _ in range(60):
        if kontrast([c * 255 for c in colorsys.hls_to_rgb(h, l, s)], zemin) >= hedef:
            break
        l = min(.95, l + .02) if koyu_zemin else max(.05, l - .02)
    return tuple(c * 255 for c in colorsys.hls_to_rgb(h, l, s))


def logodan_renkler(yol, adet=2):
    im = Image.open(yol).convert("RGBA")
    im.thumbnail((200, 200))
    arka = Image.new("RGBA", im.size, (255, 255, 255, 255))
    arka.alpha_composite(im)
    alfa = im.getchannel("A")
    q = arka.convert("RGB").quantize(colors=16, method=Image.Quantize.MAXCOVERAGE)
    pal = q.getpalette()
    sayim = {}
    for (idx, a) in zip(q.getdata(), alfa.getdata()):
        if a > 128:
            sayim[idx] = sayim.get(idx, 0) + 1
    puanli = []
    for idx, n in sayim.items():
        rgb = tuple(pal[idx * 3: idx * 3 + 3])
        h, l, s = colorsys.rgb_to_hls(*[c / 255 for c in rgb])
        if s < .3 or l > .92 or l < .08:      # beyaz, siyah, gri ve kenar karışımları değil
            continue
        puanli.append((n * (s ** 2), h, rgb))
    adaylar, tonlar = [], []
    for _, h, rgb in sorted(puanli, reverse=True):
        if any(min(abs(h - x), 1 - abs(h - x)) < .08 for x in tonlar):
            continue
        adaylar.append(rgb)
        tonlar.append(h)
    return adaylar[:adet]


# ---------- yazı tipi ----------
def turkce_eksik(yol):
    try:
        from fontTools.ttLib import TTFont
        cm = TTFont(yol, lazy=True).getBestCmap()
        return [c for c in TR_HARFLER if ord(c) not in cm]
    except ImportError:
        return []


def font_coz(deger, hedef_klasor):
    """'montserrat' gibi paket içi aile adı ya da .ttf/.otf dosya yolu → [yol, ağırlık]."""
    if not deger:
        return None
    if os.path.exists(deger):
        eksik = turkce_eksik(deger)
        if eksik:
            raise SystemExit(f"Yazı tipinde Türkçe harfler eksik: {' '.join(eksik)} → {deger}. Başka bir yazı tipi seç.")
        os.makedirs(hedef_klasor, exist_ok=True)
        hedef = os.path.join(hedef_klasor, os.path.basename(deger))
        shutil.copy(deger, hedef)
        return [hedef, 800 if "[" in os.path.basename(deger) else None]
    aile = deger.lower().replace(" ", "")
    d = os.path.join(FONT_DIR, aile)
    if os.path.isdir(d):
        dosyalar = sorted(f for f in os.listdir(d) if f.endswith((".ttf", ".otf")))
        tercih = [f for f in dosyalar if "ExtraBold" in f or "Bold" in f] or dosyalar
        f = tercih[0]
        return [f"{aile}/{f}", 800 if "[" in f else None]
    mevcut = ", ".join(sorted(x for x in os.listdir(FONT_DIR) if os.path.isdir(os.path.join(FONT_DIR, x))))
    raise SystemExit(f"Yazı tipi bulunamadı: {deger}. Paket içindekiler: {mevcut} — ya da bir .ttf dosya yolu ver.")


# ---------- marka ----------
def olustur(ad, logo=None, renkler=None, baslik_font=None, govde_font=None, taban="minimal", zemin=None,
            seffaf_yap=False, filigran=False):
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{1,40}", ad):
        raise SystemExit("Marka adı küçük harf, rakam ve tire olmalı (ör. 'avlu-kahvalti').")
    taban_yol = os.path.join(STIL_DIR, taban + ".json")
    if not os.path.exists(taban_yol):
        raise SystemExit(f"Taban stil yok: {taban}")
    st = json.load(open(taban_yol, encoding="utf-8"))
    marka_dir = os.path.join(ev_klasoru(), "markalar", ad)
    os.makedirs(marka_dir, exist_ok=True)
    notlar = []

    if logo:
        if not os.path.exists(logo):
            raise SystemExit(f"Logo dosyası yok: {logo}")
        im = Image.open(logo).convert("RGBA")
        if seffaf_yap:
            px = im.load()
            for y in range(im.height):
                for x in range(im.width):
                    r, g, b, a = px[x, y]
                    if r > 238 and g > 238 and b > 238:
                        px[x, y] = (r, g, b, 0)
        hedef_logo = os.path.join(marka_dir, "logo.png")
        im.save(hedef_logo)
        st["logo"] = hedef_logo
        st["logo_yerleri"] = ["kapanis", "kapak"] + (["filigran"] if filigran else [])

    r = {k: hex2rgb(v) for k, v in st["renk"].items()}
    if zemin:
        r["zemin"] = hex2rgb(zemin)
        h, l, s = colorsys.rgb_to_hls(*[c / 255 for c in r["zemin"]])
        r["zemin2"] = tuple(c * 255 for c in colorsys.hls_to_rgb(h, max(0, l - .06) if l > .5 else min(1, l + .08), s))
        koyu = _parlaklik(r["zemin"]) < .3
        r["metin"] = (245, 245, 245) if koyu else (17, 17, 17)
        r["kart"] = tuple(c * 255 for c in colorsys.hls_to_rgb(h, min(1, l + .06) if koyu else min(1, l + .04), s)) \
            if koyu else (255, 255, 255)
        r["kart_metin"] = r["metin"]
        r["cizgi"] = r["metin"]
        r["soluk"] = tuple((a + b) / 2 for a, b in zip(r["metin"], r["zemin"]))
    ana = [hex2rgb(x) for x in renkler] if renkler else (logodan_renkler(logo) if logo else [])
    if not ana:
        notlar.append("Renk verilmedi ve logodan renk çıkarılamadı; taban stilin vurgu rengi kullanıldı.")
    if ana:
        v1 = kontrasta_cek(ana[0], r["zemin"], 3.0)
        if _hex(v1) != _hex(ana[0]):
            notlar.append(f"Vurgu rengi zemin üzerinde okunsun diye {_hex(ana[0])} → {_hex(v1)} yapıldı.")
        r["vurgu"] = v1
        r["vurgu2"] = kontrasta_cek(ana[1], r["zemin"], 3.0) if len(ana) > 1 else r.get("vurgu2", v1)
        if st.get("kart") == "brutal":
            r["golge"] = r["vurgu"]
    st["renk"] = {k: _hex(v) for k, v in r.items()}
    a = st["altyazi"]
    a["renk"] = _hex(r["metin"])
    a["pasif"] = _hex(r["soluk"])
    a["vurgu_renk"] = _hex(r["vurgu"]) if a.get("vurgu_modu") != "kutu" else a.get("vurgu_renk", _hex(r["vurgu"]))
    if a.get("vurgu_modu") == "kutu":
        a["vurgu_renk"] = _hex(r["vurgu"])
        a["kutu_metin"] = "#FFFFFF" if kontrast((255, 255, 255), r["vurgu"]) >= kontrast((17, 17, 17), r["vurgu"]) \
            else "#111111"
    if a.get("kontur_kalinlik"):
        a["kontur"] = _hex(r["zemin"])
    fdir = os.path.join(marka_dir, "fonts")
    bf = font_coz(baslik_font, fdir)
    gf = font_coz(govde_font, fdir)
    if bf:
        st["font"]["baslik"] = bf
        st["font"]["rakam"] = bf
    if gf:
        st["font"]["govde"] = gf
        st["font"]["altyazi"] = [gf[0], 800 if gf[1] else None]
    st["ad"] = ad
    st["aciklama"] = f"{ad} marka stili ({taban} tabanlı)"
    st["uygun"] = "bu markanın bütün videoları"
    st["marka"] = True
    hedef = os.path.join(kullanici_stil_klasoru(), ad + ".json")
    os.makedirs(os.path.dirname(hedef), exist_ok=True)
    json.dump(st, open(hedef, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return hedef, st, notlar
