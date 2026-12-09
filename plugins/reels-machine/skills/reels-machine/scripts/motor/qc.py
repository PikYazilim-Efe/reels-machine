"""Kalite kontrol (20 denetim): içerik, zamanlama, okunurluk, güvenli alan, açıklama ve video dosyası."""
import json
import os
import re
import subprocess

from .ortak import ALTYAZI_Y, GUVENLI, desteklenen
from .ortak import ffmpeg_yolu, medya_bilgi
from .proje import ffmpeg_var

HATA, UYARI, TAMAM = "HATA", "UYARI", "TAMAM"


def _ffprobe(yol):
    return medya_bilgi(yol)


def _yukseklik(yol):
    r = subprocess.run([ffmpeg_yolu(), "-hide_banner", "-nostats", "-i", yol, "-af", "loudnorm=print_format=json", "-f", "null",
                        "-"], capture_output=True, text=True)
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r.stderr, re.S)
    return float(json.loads(m.group(0))["input_i"]) if m else None


def _metinler(s):
    for k in ("metin", "alt", "ust", "baslik", "buton", "isim", "kaynak", "soru", "birim"):
        v = s.get(k)
        if isinstance(v, str):
            yield v
        elif isinstance(v, list):
            yield from (x for x in v if isinstance(x, str))
    for o in s.get("ogeler", []) + s.get("mesajlar", []) + s.get("olaylar", []) + s.get("bildirimler", []):
        if isinstance(o, dict):
            for k in ("metin", "baslik", "etiket"):
                if o.get(k):
                    yield str(o[k])
        elif isinstance(o, str):
            yield o
    for v in s.get("veriler", []):
        yield str(v.get("etiket", ""))
    yield from (x for x in s.get("secenekler", []) if isinstance(x, str))
    for k in ("sol", "sag"):
        if isinstance(s.get(k), dict):
            yield s[k].get("baslik", "")
            yield from s[k].get("maddeler", [])


def denetle(pr, video=None):
    sonuc = []
    ekle = lambda sev, m: sonuc.append((sev, m))
    # 1) içerik / zamanlama
    if not pr.gercek_ses:
        ekle(UYARI, "Ses yok, zamanlama tahmini. Yayın için önce seslendir (bağlayıcı ya da anahtar) ve 'ses-al' / 'seslendir --onay' çalıştır.")
    senaryo = open(pr.yol("senaryo.txt"), encoding="utf-8").read() if os.path.exists(pr.yol("senaryo.txt")) else ""
    if "buraya." in senaryo and ("Seslendirilecek" in senaryo):
        ekle(HATA, "senaryo.txt hâlâ şablon metnini içeriyor.")
    if pr.seri:
        kc = pr.seri.get("kapanis_cumlesi", "").strip()
        from .ortak import norm
        if kc and norm(kc[-40:]) not in norm(senaryo):
            ekle(UYARI, f"Seri kapanış cümlesi senaryoda yok: \"{kc}\"")
    if pr.gercek_ses:
        from .zaman import ozet_oku, senaryo_ozeti
        oz = ozet_oku(pr.yol("kelimeler.json"))
        if oz and oz != senaryo_ozeti(senaryo):
            ekle(HATA, "senaryo.txt seslendirmeden sonra değişmiş: ses ile ekran yazıları uyuşmayabilir. "
                       "Yeniden seslendir ya da eski metne dön.")
    if not (pr.plan.get("aciklama") or "").strip():
        ekle(UYARI, "plan.json → 'aciklama' boş; paylaşım metni yazılmadı.")
    # konuşma hızı (gerçek seste)
    if pr.gercek_ses and len(pr.kelimeler) > 8:
        sure_konusma = pr.kelimeler[-1]["end"] - pr.kelimeler[0]["start"]
        hiz = len(pr.kelimeler) / max(1, sure_konusma)
        if hiz > 3.8:
            ekle(UYARI, f"Konuşma çok hızlı: saniyede {hiz:.1f} kelime (rahat dinlenen aralık ≈ 2–3,5). "
                        f"Metni kısalt ya da 'hiz' ayarını düşür.")
        elif hiz < 1.6:
            ekle(UYARI, f"Konuşma yavaş: saniyede {hiz:.1f} kelime. Tempo düşebilir; 'hiz' 1.05–1.1 deneyebilirsin.")
    # renk kontrastı (özellikle marka stillerinde)
    from .marka import kontrast
    z = pr.stil.r["zemin"]
    for ad, renk in (("metin", pr.stil.r["metin"]), ("vurgu", pr.stil.r["vurgu"]),
                     ("altyazı", tuple(int(pr.stil.alt["renk"][i:i + 2], 16) for i in (1, 3, 5)))):
        oran = kontrast(tuple(renk), tuple(z))
        if oran < 3:
            ekle(UYARI, f"Stilin {ad} rengi zemin üzerinde zor okunuyor (kontrast {oran:.1f}:1, en az 3:1 önerilir).")
    # açıklama: hashtag sayısı ve genel etiketler
    acik = pr.plan.get("aciklama") or ""
    etiketler = re.findall(r"#\w+", acik)
    if len(etiketler) > 5:
        ekle(UYARI, f"Açıklamada {len(etiketler)} hashtag var; Instagram en fazla 5'e izin verdiği için ilk 5'i "
                    f"kullanıldı, gerisi kesildi. En önemli 5'ini sen seç.")
    genel = {"#keşfet", "#keşfetteyiz", "#kesfet", "#fyp", "#foryou", "#viral", "#explore", "#explorepage"}
    gereksiz = [e for e in etiketler if e.lower() in genel]
    if gereksiz:
        ekle(UYARI, f"Genel etiketler erişim getirmez, yer kaplar: {' '.join(gereksiz)}. Konuya özel etiket kullan.")
    # ekran yazısı uzunluğu
    for i, s in enumerate(pr.sahneler):
        if s["tip"] == "baslik":
            satirlar = s["metin"] if isinstance(s["metin"], list) else [s["metin"]]
            if len(satirlar) > 3 or any(len(str(x).split()) > 4 for x in satirlar):
                ekle(UYARI, f"Sahne {i + 1} (baslik): ekran yazısı uzun. Satır başına en fazla 4 kelime, en fazla 3 satır.")
        elif s["tip"] == "kinetik" and len(s["metin"].split()) > 14:
            ekle(UYARI, f"Sahne {i + 1} (kinetik): {len(s['metin'].split())} kelime; kinetik yazı 14 kelimeyi geçmesin.")
    im, log = pr.kare(0.0, log=True)
    if not [b for b in log if b[4] != "altyazi"]:
        ekle(HATA, "İlk karede yazı yok: kanca 0. saniyede görünmeli.")
    for i, s in enumerate(pr.sahneler):
        sure = s["t1"] - s["t0"]
        if sure > 6.5 and s["tip"] not in ("liste", "sohbet", "karsilastirma", "zaman_cizelgesi", "telefon", "kod",
                                            "soru", "grafik", "sira", "mit_gercek", "yorum", "vs"):
            ekle(UYARI, f"Sahne {i + 1} ({s['tip']}) {sure:.1f} sn sürüyor; tempo düşebilir, ikiye bölmeyi düşün.")
        if sure < .7:
            ekle(UYARI, f"Sahne {i + 1} ({s['tip']}) çok kısa ({sure:.2f} sn).")
    # 2) güvenli alan
    tasan, cakisan = set(), set()
    bant = (ALTYAZI_Y - pr.stil.alt.get("boyut", 64) * .62, ALTYAZI_Y + pr.stil.alt.get("boyut", 64) * .62)
    for s in pr.sahneler:
        for t in (s["t0"] + .6, (s["t0"] + s["t1"]) / 2, s["t1"] - .1):
            if t < 0 or t >= pr.toplam:
                continue
            _, log = pr.kare(t, log=True)
            for x0, y0, x1, y1, et in log:
                if pr.altyazi and s.get("altyazi", True) and et != "altyazi" and y1 > bant[0] + 4 and y0 < bant[1] - 4:
                    cakisan.add(f"{s['tip']} @ {t:.1f} sn")
                if x0 < GUVENLI[0] - 4 or y0 < GUVENLI[1] - 4 or x1 > GUVENLI[2] + 4 or y1 > GUVENLI[3] + 4:
                    tasan.add(f"{et} @ {t:.1f} sn ({int(x0)},{int(y0)})–({int(x1)},{int(y1)})")
    for x in sorted(tasan)[:8]:
        ekle(HATA, f"Güvenli alan dışına taşma: {x}")
    for x in sorted(cakisan)[:6]:
        ekle(HATA, f"İçerik altyazı bandıyla çakışıyor: {x} (içeriği kısalt ya da bu sahnede \"altyazi\": false)")
    # 3) yazı tipinde olmayan karakterler
    kayip = set()
    for s in pr.plan.get("sahneler", []):
        for m in _metinler(s):
            for rol in ("baslik", "govde"):
                temiz = desteklenen(m, pr.stil.f[rol])
                kayip |= {ch for ch in m if not ch.isspace() and ch not in temiz}
    if kayip:
        ekle(UYARI, "Yazı tipinde olmadığı için çizilmeyen karakterler: " + " ".join(sorted(kayip)))
    # 4) dosya
    if video:
        if not ffmpeg_var():
            ekle(HATA, "ffprobe yok; video denetlenemedi.")
        elif not os.path.exists(video):
            ekle(HATA, f"Video yok: {video}")
        else:
            d = _ffprobe(video)
            sure = float(d["format"]["duration"])
            v = [x for x in d["streams"] if x["codec_type"] == "video"]
            a = [x for x in d["streams"] if x["codec_type"] == "audio"]
            if not v or (v[0]["width"], v[0]["height"]) != (1080, 1920):
                ekle(HATA, "Video 1080×1920 değil.")
            if not a:
                ekle(HATA, "Videoda ses kanalı yok.")
            if abs(sure - pr.toplam) > .5:
                ekle(UYARI, f"Süre beklenenden farklı: {sure:.1f} sn (beklenen {pr.toplam:.1f}).")
            if sure > 90:
                ekle(UYARI, f"Video {sure:.0f} sn. Reels için 20–60 sn önerilir; 3 dakikayı asla geçme.")
            if pr.gercek_ses and a:
                lufs = _yukseklik(video)
                if lufs is not None and not (-16.5 <= lufs <= -11.5):
                    ekle(UYARI, f"Ses yüksekliği {lufs:.1f} LUFS (hedef ≈ -14).")
            if not any(s == HATA for s, _ in sonuc):
                ekle(TAMAM, f"{os.path.basename(video)}: {sure:.1f} sn, 1080×1920, ses var.")
    return sonuc
