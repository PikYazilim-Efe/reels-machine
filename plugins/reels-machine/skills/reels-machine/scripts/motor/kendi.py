"""Kendi videona altyazı: kullanıcının çektiği konuşma videosuna kelime kelime altyazı ekler,
sessiz boşlukları ve (istersen) "ıı, eee" gibi dolgu seslerini keser, sesi -14 LUFS'a ayarlar.

Kelime zamanları dışarıdan gelir: ElevenLabs konuşmadan yazıya (Scribe) JSON'u ya da SRT/VTT altyazı dosyası.
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile

from PIL import Image, ImageDraw

from . import muzik
from .altyazi import Altyazi
from .ortak import ALTYAZI_Y, FPS, H, ICERIK, W, ffmpeg_yolu, medya_bilgi, norm, rgba
from .zaman import stt_kelimeleri_oku

DOLGU = {"ıı", "ııı", "ıııı", "ee", "eee", "eeee", "ah", "eh", "hı", "hıı", "hm", "hmm", "mmm", "şey", "ımm", "ım", "aa"}
OVERLAY_FPS = 15


# ---------------- kelime zamanları ----------------
def _zaman(s):
    s = s.strip().replace(",", ".")
    p = s.split(":")
    return float(p[-3] if len(p) >= 3 else 0) * 3600 + float(p[-2]) * 60 + float(p[-1])


def altyazi_dosyasi_oku(yol):
    """SRT/VTT: her satırın süresi, kelimelere harf sayısına göre bölünür (yaklaşık zamanlama)."""
    metin = open(yol, encoding="utf-8-sig").read()
    out = []
    for blok in re.split(r"\n\s*\n", metin):
        m = re.search(r"(\d[\d:.,]*)\s*-->\s*(\d[\d:.,]*)", blok)
        if not m:
            continue
        t0, t1 = _zaman(m.group(1)), _zaman(m.group(2))
        satirlar = blok[m.end():].strip()
        kelimeler = re.sub(r"<[^>]+>", "", satirlar).split()
        if not kelimeler:
            continue
        toplam = sum(len(k) + 1 for k in kelimeler)
        t = t0
        for k in kelimeler:
            d = (t1 - t0) * (len(k) + 1) / toplam
            out.append({"text": k, "start": round(t, 3), "end": round(t + d * .92, 3)})
            t += d
    return out


def kelimeleri_oku(yol):
    if yol.lower().endswith((".srt", ".vtt")):
        return altyazi_dosyasi_oku(yol), "yaklasik"
    return stt_kelimeleri_oku(json.load(open(yol, encoding="utf-8"))), "kelime"


# ---------------- kesme ----------------
def kesimler(kelimeler, sure, esik=.45, pay=.12, dolgu_kes=False):
    """Konuşulan bölümleri (başlangıç, bitiş) listesi olarak döndürür; aradaki uzun boşluklar atılır."""
    kel = [k for k in kelimeler if not (dolgu_kes and norm(k["text"]) in DOLGU)]
    if not kel:
        return [(0.0, sure)], []
    parcalar = []
    bas, son = max(0.0, kel[0]["start"] - pay), kel[0]["end"]
    for k in kel[1:]:
        if k["start"] - son > esik:
            parcalar.append((bas, min(sure, son + pay)))
            bas = max(0.0, k["start"] - pay)
        son = max(son, k["end"])
    parcalar.append((bas, min(sure, son + pay + .25)))
    birlesik = []
    for a, b in parcalar:  # payların üst üste bindiği parçaları birleştir
        if birlesik and a <= birlesik[-1][1] + .02:
            birlesik[-1] = (birlesik[-1][0], b)
        else:
            birlesik.append((a, b))
    return birlesik, kel


def yeniden_zamanla(kelimeler, parcalar):
    """Kesilmiş videonun zaman çizelgesine göre kelime zamanlarını kaydırır."""
    out, ofset = [], 0.0
    for a, b in parcalar:
        for k in kelimeler:
            if a - 1e-6 <= k["start"] < b:
                out.append({"text": k["text"], "start": round(k["start"] - a + ofset, 3),
                            "end": round(min(k["end"], b) - a + ofset, 3)})
        ofset += b - a
    return out


# ---------------- görüntü ----------------
class _Tuval:  # Altyazi.ciz'in beklediği en küçük arayüz
    def __init__(self, im):
        self.im = im
        self.d = ImageDraw.Draw(im, "RGBA")
        self.log = []


def _bant_karesi(stil, alt, t, baslik_bitti=True):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    alt.ciz(_Tuval(im), t)
    y0, y1 = ALTYAZI_Y - 170, ALTYAZI_Y + 150
    return im.crop((0, y0, W, y1)), y0


def _baslik_gorseli(stil, metin, yol):
    from .sahneler import _satirlar
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im, "RGBA")
    sat, b = _satirlar(stil, stil.baslik_metni(metin), "baslik", 96, max_satir=3, en_az=48)
    y = ICERIK[1] + 40
    for i, x in enumerate(sat):
        renk = stil.r["vurgu"] if i == len(sat) - 1 and len(sat) > 1 else (255, 255, 255)
        d.text((W / 2, y + i * b * 1.08), stil.bicim(x, "baslik"), font=stil.F("baslik", b), anchor="mm",
               fill=rgba(renk, 1), stroke_width=max(6, b // 12), stroke_fill=rgba((0, 0, 0), .85))
    im.save(yol)


def _cek(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit("ffmpeg hata verdi:\n" + r.stderr[-1500:])


def isle(video, kelime_yolu, cikti, stil, mod=None, kes=True, esik=.45, dolgu_kes=False, baslik=None,
         ruh="yok", muzik_seviye=.35, temizle=False, doldurma="otomatik"):
    """Ana iş: kes → 1080×1920'ye getir → altyazı (+ başlık, logo) bindir → ses düzeyi (+ müzik)."""
    ff = ffmpeg_yolu()
    bilgi = medya_bilgi(video)
    sure = float(bilgi["format"]["duration"])
    v = [s for s in bilgi["streams"] if s["codec_type"] == "video"]
    if not v:
        raise SystemExit("Dosyada görüntü yok. Bu komut video ister (yalnız ses için 'ses-al' kullan).")
    if not [s for s in bilgi["streams"] if s["codec_type"] == "audio"]:
        raise SystemExit("Videoda ses yok; altyazı için konuşma gerekli.")
    vw, vh = v[0]["width"], v[0]["height"]
    kelimeler, kesinlik = kelimeleri_oku(kelime_yolu)
    if not kelimeler:
        raise SystemExit("Kelime zamanları boş. Konuşmadan yazıya çıktısını ya da SRT/VTT dosyasını kontrol et.")
    if kes:
        parcalar, kelimeler = kesimler(kelimeler, sure, esik, dolgu_kes=dolgu_kes)
    else:
        parcalar = [(0.0, sure)]
        if dolgu_kes:  # kesmeden de olsa dolgu sesleri altyazıda görünmesin
            kelimeler = [k for k in kelimeler if norm(k["text"]) not in DOLGU]
    yeni = yeniden_zamanla(kelimeler, parcalar)
    yeni_sure = sum(b - a for a, b in parcalar)
    tmp = tempfile.mkdtemp(prefix="kendi_")
    try:
        # 1) kes + 1080×1920 + 30 fps
        oran = vw / vh
        if doldurma == "otomatik":
            doldurma = "kirp" if .5 <= oran <= .62 else "bulanik"
        if doldurma == "kirp":
            gor = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,fps={FPS}"
        else:  # bulanık arka plan + ortada tam görüntü
            gor = (f"split=2[on][ar];[ar]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=30:5,"
                   f"eq=brightness=-0.08[arka];[on]scale={W}:{H}:force_original_aspect_ratio=decrease[on2];"
                   f"[arka][on2]overlay=(W-w)/2:(H-h)/2,setsar=1,fps={FPS}")
        parca_f = []
        for i, (a, b) in enumerate(parcalar):
            parca_f.append(f"[0:v]trim=start={a:.3f}:end={b:.3f},setpts=PTS-STARTPTS[v{i}];"
                           f"[0:a]atrim=start={a:.3f}:end={b:.3f},asetpts=PTS-STARTPTS,"
                           f"afade=t=in:d=0.015,afade=t=out:st={max(0, b - a - .02):.3f}:d=0.02[a{i}]")
        girisler = "".join(f"[v{i}][a{i}]" for i in range(len(parcalar)))
        filtre = ";".join(parca_f) + f";{girisler}concat=n={len(parcalar)}:v=1:a=1[vc][ac];[vc]{gor}[vo]"
        taban = os.path.join(tmp, "taban.mp4")
        _cek([ff, "-y", "-loglevel", "error", "-i", video, "-filter_complex", filtre, "-map", "[vo]", "-map", "[ac]",
              "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a",
              "192k", "-ar", "44100", taban])
        # 2) altyazı bandı: farklı her kare bir kez çizilir, süresiyle birleştirilir
        alt = Altyazi(stil, yeni)
        if mod:
            alt.mod = mod
        # Gerçek görüntü üstünde okunurluk: koyu altyazı rengi beyaza çevrilir, kontur her zaman kalın olur.
        parlak = lambda c: (.299 * c[0] + .587 * c[1] + .114 * c[2]) / 255
        if parlak(alt.renk) < .55:
            alt.renk, alt.pasif = (255, 255, 255), (225, 225, 225)
        alt.kontur_renk = (0, 0, 0) if parlak(alt.renk) >= .55 else alt.kontur_renk
        alt.kontur = max(alt.kontur, 7)
        if parlak(alt.pasif) < .55:
            alt.pasif = (225, 225, 225)
        liste, onceki, sayac = [], None, 0
        n = int(yeni_sure * OVERLAY_FPS) + 1
        bant_y = ALTYAZI_Y - 170
        for i in range(n):
            t = i / OVERLAY_FPS
            kare, bant_y = _bant_karesi(stil, alt, t)
            h = hashlib.md5(kare.tobytes()).hexdigest()
            if h == onceki:
                liste[-1][1] += 1 / OVERLAY_FPS
                continue
            yol = os.path.join(tmp, f"b{sayac:05d}.png")
            kare.save(yol, compress_level=1)
            liste.append([yol, 1 / OVERLAY_FPS])
            onceki, sayac = h, sayac + 1
        with open(os.path.join(tmp, "bant.txt"), "w") as f:
            for yol, d in liste:
                f.write(f"file '{yol}'\nduration {d:.4f}\n")
            f.write(f"file '{liste[-1][0]}'\n")
        bant = os.path.join(tmp, "bant.mov")
        _cek([ff, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(tmp, "bant.txt"),
              "-vf", f"fps={FPS},format=rgba", "-c:v", "png", bant])
        # 3) bindir + ses
        girdi = [ff, "-y", "-loglevel", "error", "-i", taban, "-i", bant]
        katman = f"[0:v][1:v]overlay=0:{bant_y}:format=auto:eof_action=pass[v1]"
        son_v = "[v1]"
        ek = 2
        if baslik:
            bg = os.path.join(tmp, "baslik.png")
            _baslik_gorseli(stil, baslik, bg)
            girdi += ["-loop", "1", "-t", "3.2", "-i", bg]
            katman += f";[{ek}:v]format=rgba,fade=t=out:st=2.7:d=0.4:alpha=1[bs];{son_v}[bs]overlay=0:0:eof_action=pass[v2]"
            son_v, ek = "[v2]", ek + 1
        if stil.logo is not None and stil.logo_yerleri & {"filigran", "filigran_orta", "filigran_sag", "filigran_alt"}:
            lg = os.path.join(tmp, "logo.png")
            im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            stil.logo_koy(_Tuval(im), 0, 296, 52, .85, sol=84)
            im.save(lg)
            girdi += ["-i", lg]
            katman += f";{son_v}[{ek}:v]overlay=0:0[v3]"
            son_v, ek = "[v3]", ek + 1
        ses_f = "[0:a]" + ("highpass=f=80,afftdn=nf=-25," if temizle else "")
        if ruh and ruh != "yok":
            mwav = os.path.join(tmp, "muzik.wav")
            muzik.uret(yeni_sure + .5, mwav, ruh)
            girdi += ["-i", mwav]
            katman += (f";{ses_f}aformat=channel_layouts=stereo,asplit=2[s1][s2];[{ek}:a]volume={muzik_seviye}[m];"
                       "[m][s1]sidechaincompress=threshold=0.04:ratio=6:attack=15:release=300[md];"
                       "[s2][md]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.95,"
                       "loudnorm=I=-14:TP=-1.5:LRA=11[a]")
        else:
            katman += f";{ses_f}loudnorm=I=-14:TP=-1.5:LRA=11[a]"
        os.makedirs(os.path.dirname(os.path.abspath(cikti)) or ".", exist_ok=True)
        gecici = cikti + ".tmp.mp4"
        _cek(girdi + ["-filter_complex", katman, "-map", son_v, "-map", "[a]", "-c:v", "libx264", "-preset",
                      "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "44100",
                      "-t", f"{yeni_sure:.3f}", "-movflags", "+faststart", gecici])
        os.replace(gecici, cikti)
        json.dump({"kelimeler": yeni, "parcalar": parcalar}, open(os.path.splitext(cikti)[0] + "_zamanlar.json", "w"),
                  ensure_ascii=False)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return {"sure_once": sure, "sure_sonra": yeni_sure, "kesilen": sure - yeni_sure, "parca": len(parcalar),
            "kelime": len(yeni), "kesinlik": kesinlik, "doldurma": doldurma, "kare": sayac}
