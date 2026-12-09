"""Proje: ayar + senaryo + plan + kelime zamanları → kareler, video, ses miksi, kapak, önizleme."""
import json
import math
import multiprocessing as mp
import os
import shutil
import subprocess

from PIL import Image, ImageDraw

from . import muzik, seri as seri_mod, zaman
from .altyazi import Altyazi
from .ortak import FPS, H, W, cl, eo, rgba
from .ortak import ffmpeg_yolu, medya_bilgi
from .sahneler import ALANLAR as _AL1, TURLER as _TU1, Tuval
from .sahneler2 import ALANLAR2, ALT_LISTE, DOSYA_ALANI, TURLER2, ZORUNLU2
from .sahneler3 import ALANLAR3, ALT_LISTE3, DOSYA_ALANI3, TURLER3, ZORUNLU3

# Sahne türlerinin İngilizce adları (plan.json'da ikisi de yazılabilir)
TIP_EN = {"baslik": "title", "metin": "text", "rakam": "number", "madde": "item", "liste": "list",
          "karsilastirma": "compare", "alinti": "quote", "sohbet": "chat", "uyari": "warning", "resim": "image",
          "kapanis": "outro", "grafik": "chart", "zaman_cizelgesi": "timeline", "telefon": "phone",
          "once_sonra": "before_after", "kod": "code", "soru": "quiz", "kinetik": "kinetic", "sira": "ranking",
          "mit_gercek": "myth_fact", "yuzde": "percent", "yorum": "comment", "vs": "versus", "fiyat": "price",
          "takvim": "calendar"}
_TIP_TAKMA = {**{v: k for k, v in TIP_EN.items()}, "headline": "baslik", "hook": "baslik", "countdown": "sira",
              "top": "sira", "stat": "rakam", "cta": "kapanis", "closing": "kapanis", "photo": "resim",
              "event": "takvim", "date": "takvim", "sale": "fiyat", "discount": "fiyat", "vs": "vs"}


def tip_coz(tip):
    t = str(tip or "").strip().lower().replace("-", "_").replace(" ", "_")
    return t if t in TIP_EN else _TIP_TAKMA.get(t, t)


ALT_LISTE.update(ALT_LISTE3)
DOSYA_ALANI.update(DOSYA_ALANI3)

TURLER = {**_TU1, **TURLER2, **TURLER3}
ALANLAR = {**_AL1, **ALANLAR2, **ALANLAR3}
from .stil import Stil

VARSAYILAN_AYAR = {
    "stil": "minimal",
    "ses": {"voice_id": "", "model_id": "eleven_multilingual_v2", "dil": "tr"},
    "hiz": 1.0,
    "muzik": "stil",
    "muzik_seviye": 0.55,
    "altyazi": True,
    "son_bekleme": 1.0,
}

GERCEK_SES = {"elevenlabs", "kayit"}

ZORUNLU = {"baslik": ["metin"], "metin": ["metin"], "rakam": ["deger"], "madde": ["metin"], "liste": ["ogeler"],
           "karsilastirma": ["sol", "sag"], "alinti": ["metin"], "sohbet": ["mesajlar"], "uyari": ["metin"],
           "resim": ["dosya"], "kapanis": ["metin"], **ZORUNLU2, **ZORUNLU3}


def ffmpeg_var():
    return bool(ffmpeg_yolu())


def sure_olc(yol):
    return float(medya_bilgi(yol)["format"]["duration"])


class Proje:
    def __init__(self, klasor, stil=None):
        self.k = os.path.abspath(klasor)
        if not os.path.isdir(self.k):
            raise SystemExit(f"Proje klasörü yok: {self.k}")
        self.ayar = dict(VARSAYILAN_AYAR)
        yol = self.yol("ayar.json")
        if os.path.exists(yol):
            d = json.load(open(yol, encoding="utf-8"))
            self.ayar.update(d)
            self.ayar["ses"] = {**VARSAYILAN_AYAR["ses"], **d.get("ses", {})}
        if stil:
            self.ayar["stil"] = stil
        self.stil = Stil(self.ayar["stil"], self.k)
        self.plan = json.load(open(self.yol("plan.json"), encoding="utf-8"))
        self.seri = seri_mod.proje_serisi(self.k, self.plan)
        self.hiz = float(self.ayar.get("hiz", 1.0))
        kyol = self.yol("kelimeler.json")
        if not os.path.exists(kyol):
            raise SystemExit("kelimeler.json yok. Önce 'seslendir' (ElevenLabs) ya da 'tahmini' (kredisiz önizleme) çalıştır.")
        ham, self.kaynak = zaman.yukle(kyol)
        self.gercek_ses = self.kaynak in GERCEK_SES and os.path.exists(self.yol("ses.mp3"))
        self.kelimeler = zaman.hiz_uygula(ham, self.hiz) if self.gercek_ses and self.hiz != 1 else ham
        self.toplam = round(self.kelimeler[-1]["end"] + float(self.ayar.get("son_bekleme", 1.0)), 3)
        self.sahneler = self._coz()
        self.altyazi = Altyazi(self.stil, self.kelimeler) if self.ayar.get("altyazi", True) else None
        if self.altyazi and self.ayar.get("altyazi_modu"):
            from .altyazi import MODLAR
            if self.ayar["altyazi_modu"] not in MODLAR:
                raise SystemExit(f"Bilinmeyen altyazi_modu: {self.ayar['altyazi_modu']}. Seçenekler: {', '.join(MODLAR)}")
            self.altyazi.mod = self.ayar["altyazi_modu"]
        from .sahneler import ANIMASYONLAR
        self.anim = self.ayar.get("animasyon")
        if self.anim and self.anim not in ANIMASYONLAR:
            raise SystemExit(f"Bilinmeyen animasyon: {self.anim}. Seçenekler: {', '.join(ANIMASYONLAR)}")
        if self.ayar.get("logo_yerleri") is not None:
            from .stil import LOGO_YERLERI
            yanlis = [x for x in self.ayar["logo_yerleri"] if x not in LOGO_YERLERI]
            if yanlis:
                raise SystemExit(f"Bilinmeyen logo yeri: {', '.join(yanlis)}. Seçenekler: {', '.join(LOGO_YERLERI)}")
            self.stil.logo_yerleri = set(self.ayar["logo_yerleri"])

    _sinema = None
    turler = property(lambda self: TURLER)

    def yol(self, *p):
        return os.path.join(self.k, *p)

    # ---------- plan → zamanlar ----------
    def _coz(self):
        ham = list(self.plan.get("sahneler", []))
        if not ham:
            raise SystemExit("plan.json'da 'sahneler' boş.")
        kc = (self.seri or {}).get("kapanis_cumlesi", "").strip()
        if kc and not any(tip_coz(s.get("tip") or s.get("type")) == "kapanis" for s in ham):
            ilk = " ".join(kc.split()[:3])
            ham.append({"tip": "kapanis", "baslangic": ilk, "_otomatik": True,
                        "metin": self.seri.get("kapanis_metin") or [self.seri.get("gorunen_ad", "")],
                        "buton": self.seri.get("kapanis_buton") or None})
        out, idx = [], 0
        for i, s in enumerate(ham):
            s = dict(s)
            s["tip"] = tip = tip_coz(s.get("tip") or s.get("type"))
            if tip not in TURLER:
                raise SystemExit(f"Sahne {i + 1}: bilinmeyen tür '{tip}'. Türler: "
                                 f"{', '.join(f'{k} ({TIP_EN[k]})' for k in TURLER)}")
            eksik = [a for a in ZORUNLU[tip] if a not in s]
            if eksik:
                raise SystemExit(f"Sahne {i + 1} ({tip}): eksik alan {eksik}. Alanlar: {ALANLAR[tip]}")
            if i == 0:
                s["t0"] = 0.0
                if s.get("baslangic"):
                    idx = zaman.capa_bul(self.kelimeler, s["baslangic"], 0)
            elif "zaman" in s:
                s["t0"] = float(s["zaman"]) / (self.hiz if self.gercek_ses else 1)
            else:
                if not s.get("baslangic"):
                    raise SystemExit(f"Sahne {i + 1} ({tip}): 'baslangic' (seslendirmedeki ilk kelimeler) gerekli.")
                try:
                    idx = zaman.capa_bul(self.kelimeler, s["baslangic"], idx)
                except ValueError as e:
                    if s.get("_otomatik"):
                        raise SystemExit(f"Seri kapanışı bulunamadı. senaryo.txt'nin sonuna serinin kapanış cümlesini "
                                         f"ekle: \"{kc}\"")
                    raise SystemExit(f"Sahne {i + 1} ({tip}): {e}")
                s["t0"] = max(0.0, self.kelimeler[idx]["start"] - 0.08)
            for alan in DOSYA_ALANI.get(tip, []):
                if s.get(alan):
                    tam = self.yol(s[alan])
                    if not os.path.exists(tam):
                        raise SystemExit(f"Sahne {i + 1} ({tip}): dosya yok: {s[alan]}")
                    s["_tam_yol" if alan == "dosya" else f"_tam_yol_{alan}"] = tam
            s["_idx"] = idx
            anahtar = ALT_LISTE.get(tip)
            if anahtar:
                s[anahtar] = [dict(o) if isinstance(o, dict) else {"metin": o} for o in s.get(anahtar, [])]
            if tip == "soru" and not (2 <= len(s["secenekler"]) <= 4):
                raise SystemExit(f"Sahne {i + 1} (soru): 2–4 seçenek olmalı.")
            out.append(s)
        for i, s in enumerate(out):
            s["t1"] = out[i + 1]["t0"] if i + 1 < len(out) else self.toplam
            if s["t1"] < s["t0"]:
                raise SystemExit(f"Sahne {i + 1} sırası bozuk: çapalar seslendirmedeki sırayla olmalı.")
            for alan, hedef in (("cevap_baslangic", "_t_cevap"), ("gecis_baslangic", "_t_gecis")):
                if s.get(alan):
                    try:
                        j = zaman.capa_bul(self.kelimeler, s[alan], s["_idx"])
                    except ValueError as e:
                        raise SystemExit(f"Sahne {i + 1} ({alan}): {e}")
                    s[hedef] = max(s["t0"], self.kelimeler[j]["start"] - .05)
            if s["tip"] == "kinetik":
                s["_kelime_t"] = self._kelime_zamanlari(s)
            alt_liste = s.get(ALT_LISTE.get(s["tip"], "_yok"))
            if alt_liste:
                j = s["_idx"]
                for n, o in enumerate(alt_liste):
                    if o.get("baslangic"):
                        try:
                            j = zaman.capa_bul(self.kelimeler, o["baslangic"], j)
                        except ValueError as e:
                            raise SystemExit(f"Sahne {i + 1} öğe {n + 1}: {e}")
                        o["t"] = max(s["t0"], self.kelimeler[j]["start"] - .05)
                    else:
                        o["t"] = s["t0"] + .15 + (s["t1"] - s["t0"] - .3) * n / max(1, len(alt_liste))
        return out

    def _kelime_zamanlari(self, s):
        """Kinetik sahne: her kelimeyi seslendirmedeki karşılığına bağlar; bulunamayanları ara değerle doldurur."""
        from .ortak import norm
        kel = s["metin"].split()
        zt = [None] * len(kel)
        j = s["_idx"]
        for i, k in enumerate(kel):
            n = norm(k)
            for m in range(j, min(j + 6, len(self.kelimeler))):
                if norm(self.kelimeler[m]["text"]) == n and self.kelimeler[m]["start"] < s["t1"]:
                    zt[i] = max(s["t0"], self.kelimeler[m]["start"] - .03)
                    j = m + 1
                    break
        bilinen = [(i, v) for i, v in enumerate(zt) if v is not None]
        if not bilinen:
            sure = (s["t1"] - s["t0"]) * .8
            return [s["t0"] + sure * i / len(kel) for i in range(len(kel))]
        for i in range(len(kel)):
            if zt[i] is None:
                once = [(a, v) for a, v in bilinen if a < i]
                sonra = [(a, v) for a, v in bilinen if a > i]
                if once and sonra:
                    (a0, v0), (a1, v1) = once[-1], sonra[0]
                    zt[i] = v0 + (v1 - v0) * (i - a0) / (a1 - a0)
                elif once:
                    zt[i] = min(s["t1"] - .1, once[-1][1] + .25 * (i - once[-1][0]))
                else:
                    zt[i] = max(s["t0"], sonra[0][1] - .25 * (sonra[0][0] - i))
        return zt

    # ---------- kare ----------
    def kare(self, t, log=False):
        if self.ayar.get("sinematik", True):
            if self._sinema is None:
                from .hareket import Sinema
                self._sinema = Sinema(self)
            c, i, s = self._sinema.kare(t)
        else:
            i = max(j for j, s in enumerate(self.sahneler) if s["t0"] <= t + 1e-6)
            s = self.sahneler[i]
            c = Tuval(self.stil, self.stil.zemin())
            c.ilk = i == 0
            c.anim = self.anim
            if "damga" in self.stil.logo_yerleri:  # ortada çok soluk büyük logo, içeriğin arkasında
                self.stil.logo_koy(c, W / 2, 830, 420, .06, etiket="damga")
            TURLER[s["tip"]](c, t, s)
        if i == 0 and self.seri and self.seri.get("rozet", True):
            self._rozet(c)
        if self.altyazi and s.get("altyazi", True):
            self.altyazi.ciz(c, t)
        self._logolar(c, t, i, s)
        if not self.gercek_ses and self.kaynak != "galeri":
            f = self.stil.F("govde", 30)
            c.d.text((W / 2, 150), "ÖNİZLEME · tahmini zamanlama · ses yok", font=f,
                     fill=rgba(self.stil.r["soluk"], .9), anchor="mm")
        return (c.im, c.log) if log else c.im

    def _logolar(self, c, t, i, s):
        """Kapanış ve kapak dışındaki logo yerleşimleri (Stil.LOGO_YERLERI)."""
        st, yer = self.stil, self.stil.logo_yerleri
        if st.logo is None or not yer:
            return
        if s["tip"] != "kapanis":
            if "filigran" in yer:
                st.logo_koy(c, 0, 296, 52, .85, etiket="filigran", sol=84)
            if "filigran_orta" in yer:
                st.logo_koy(c, W / 2, 296, 52, .85, etiket="filigran")
            if "filigran_sag" in yer:
                h = 52
                w = st.logo.width * h / st.logo.height
                st.logo_koy(c, 0, 296, h, .85, etiket="filigran", sol=int(940 - min(w, 600)))
            if "filigran_alt" in yer:
                st.logo_koy(c, W / 2, 1468, 44, .8, etiket="filigran")
        if "ilk_sahne" in yer and i == 0:
            st.logo_koy(c, W / 2, 296, 64, 1.0, etiket="logo")
        if "son" in yer and t > self.toplam - 1.6:
            st.logo_koy(c, W / 2, 296, 64, cl((t - (self.toplam - 1.6)) / .3), etiket="logo")
        if "gecis" in yer and i > 0 and s["tip"] != "kapanis":
            k = (t - s["t0"]) / .5
            if 0 <= k <= 1:
                st.logo_koy(c, W / 2, 296, 64 * (.7 + .3 * eo(min(1, k * 2))), 1 - max(0, k - .6) / .4, etiket="logo")

    def _rozet(self, c):
        st = self.stil
        metin = st.temiz(st.baslik_metni(seri_mod.doldur(self.seri.get("rozet_sablonu", "{seri} #{no}"), self.seri,
                                                          self.seri.get("no", 1))), "govde")
        f = st.F("govde", 38)
        w = f.getlength(metin) + 56
        cx, cy = (80 + (W - 140)) / 2, 318
        from .marka import kontrast
        yazi = (255, 255, 255) if kontrast((255, 255, 255), st.r["vurgu"]) >= kontrast((17, 17, 17), st.r["vurgu"]) \
            else (17, 17, 17)
        c.d.rounded_rectangle([cx - w / 2, cy - 32, cx + w / 2, cy + 32], radius=32, fill=rgba(st.r["vurgu"], 1))
        c.d.text((cx, cy), metin, font=f, fill=rgba(yazi, 1), anchor="mm")
        c.log.append((cx - w / 2, cy - 32, cx + w / 2, cy + 32, "rozet"))

    def aciklama(self):
        return seri_mod.aciklama_yaz(self.plan, self.seri)

    # ---------- render ----------
    def render(self, isci=None, cikti_adi="reels.mp4"):
        if not ffmpeg_var():
            raise SystemExit("ffmpeg bulunamadı. En kolayı: pip install imageio-ffmpeg · ayrıntı: 'reels.py kontrol'")
        os.makedirs(self.yol("cikti"), exist_ok=True)
        tmp = self.yol(".gecici")
        os.makedirs(tmp, exist_ok=True)
        n_kare = int(math.ceil(self.toplam * FPS))
        isci = isci or max(1, min(6, (os.cpu_count() or 2)))
        parca = int(math.ceil(n_kare / isci))
        isler = [(self.k, self.ayar["stil"], a, min(n_kare, a + parca), os.path.join(tmp, f"p{a:06d}.mp4"))
                 for a in range(0, n_kare, parca)]
        ctx = mp.get_context("spawn")
        with ctx.Pool(len(isler)) as pool:
            for r in pool.imap_unordered(_parca_render, isler):
                print(f"  parça hazır: {os.path.basename(r)}", flush=True)
        liste = os.path.join(tmp, "liste.txt")
        with open(liste, "w") as f:
            for _, _, _, _, out in isler:
                f.write(f"file '{out}'\n")
        sessiz = os.path.join(tmp, "video.mp4")
        subprocess.run([ffmpeg_yolu(), "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", liste, "-c", "copy",
                        sessiz], check=True)
        # müzik
        ruh = self.ayar.get("muzik", "stil")
        if ruh == "stil":
            ruh = self.stil.d.get("muzik", "lofi")
        pops = [s["t0"] for s in self.sahneler[1:]]
        mwav = os.path.join(tmp, "muzik.wav")
        muzik.uret(self.toplam, mwav, ruh, pops)
        son = self.yol("cikti", cikti_adi)
        gecici_son = son + ".tmp.mp4"
        seviye = float(self.ayar.get("muzik_seviye", .55))
        ses = self.yol("ses.mp3")
        if self.gercek_ses:
            girdi = ses
            if self.hiz != 1:
                girdi = os.path.join(tmp, "ses_hizli.wav")
                subprocess.run([ffmpeg_yolu(), "-y", "-loglevel", "error", "-i", ses, "-af", f"atempo={self.hiz}", "-ar", "44100",
                                "-ac", "2", girdi], check=True)
            filtre = (f"[1:a]aresample=44100,aformat=channel_layouts=stereo,apad[vp];[2:a]volume={seviye}[m];"
                      "[vp]asplit=2[v1][v2];[m][v1]sidechaincompress=threshold=0.04:ratio=6:attack=15:release=300[md];"
                      "[v2][md]amix=inputs=2:normalize=0:duration=shortest,alimiter=limit=0.95,"
                      "loudnorm=I=-14:TP=-1.5:LRA=11[a]")
            cmd = [ffmpeg_yolu(), "-y", "-loglevel", "error", "-i", sessiz, "-i", girdi, "-i", mwav, "-filter_complex", filtre,
                   "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "44100",
                   "-t", str(self.toplam), "-movflags", "+faststart", gecici_son]
        else:
            cmd = [ffmpeg_yolu(), "-y", "-loglevel", "error", "-i", sessiz, "-i", mwav, "-filter_complex",
                   f"[1:a]volume={seviye * .6},loudnorm=I=-20:TP=-2[a]", "-map", "0:v", "-map", "[a]", "-c:v", "copy",
                   "-c:a", "aac", "-b:a", "160k", "-t", str(self.toplam), "-movflags", "+faststart", gecici_son]
        subprocess.run(cmd, check=True)
        os.replace(gecici_son, son)
        shutil.rmtree(tmp, ignore_errors=True)
        return son

    # ---------- önizleme ----------
    def onizleme(self, zamanlar=None, cikti="onizleme.jpg"):
        if not zamanlar:
            zamanlar = [0.0] + [min(s["t1"] - .05, s["t0"] + max(.6, (s["t1"] - s["t0"]) * .7)) for s in self.sahneler]
            zamanlar = zamanlar[:8]
        kw, kh = 270, 480
        sutun = min(4, len(zamanlar))
        satir = int(math.ceil(len(zamanlar) / sutun))
        sayfa = Image.new("RGB", (sutun * kw + (sutun + 1) * 12, satir * (kh + 40) + 12), (24, 24, 24))
        d = ImageDraw.Draw(sayfa)
        for i, t in enumerate(zamanlar):
            im = self.kare(t).resize((kw, kh), Image.LANCZOS)
            x, y = 12 + (i % sutun) * (kw + 12), 12 + (i // sutun) * (kh + 40)
            sayfa.paste(im, (x, y))
            d.text((x, y + kh + 6), f"{t:.1f} sn", fill=(220, 220, 220))
        os.makedirs(self.yol("cikti"), exist_ok=True)
        yol = self.yol("cikti", cikti)
        sayfa.save(yol, quality=88)
        return yol


def _parca_render(arg):
    klasor, stil, a, b, out = arg
    pr = Proje(klasor, stil)
    tmp = out + ".tmp.mp4"
    proc = subprocess.Popen([ffmpeg_yolu(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                             "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
                             "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for fi in range(a, b):
        proc.stdin.write(pr.kare(fi / FPS).tobytes())
    proc.stdin.close()
    proc.wait()
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg hata verdi ({out})")
    os.replace(tmp, out)
    return out
