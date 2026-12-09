#!/usr/bin/env python3
"""reels-machine: konu → senaryo → ElevenLabs seslendirme → stil seçilebilen 1080×1920 Reels.

Komutlar:
  kontrol                         ortamı ve anahtarı kontrol eder (anahtarı göstermez)
  stiller [--galeri DOSYA]        stilleri listeler; --galeri ile yan yana önizleme görseli üretir
  marka --ad AD [--logo L] …      logo, renk ve yazı tipinden marka stili üretir (kullanıcı klasörüne)
  seri-olustur --ad AD …          tekrar eden format: stil, ses, rozet, kapanış, açıklama, bölüm no
  seriler                         kayıtlı seriler
  seri-yeni SERI KLASOR --konu K | --konular DOSYA   sıradaki numaralarla bölüm projeleri açar
  toplu-seslendir KLASOR [--onay] (anahtar yolu) bütün bölümlerin toplam maliyeti, tek onayla üretim
  toplu KLASOR [--sadece-onizleme] bütün bölümleri üretir/önizler, özet tablo verir
  sesler [--ara KELIME]           ElevenLabs hesabındaki sesleri ve Türkçe destekleyen modelleri listeler
  yeni PROJE [--stil AD]          boş proje klasörü oluşturur
  tahmini PROJE                   kredi harcamadan tahmini zamanlama (önizleme için)
  seslendir PROJE [--onay]        (API anahtarı yolu) seslendirir; --onay olmadan yalnızca maliyet tahmini
  ses-al PROJE --ses S --stt J    (bağlayıcı / kendi kaydın) sesi ve kelime zamanlarını projeye alır
  onizle PROJE [--stil AD]        önizleme kareleri (cikti/onizleme.jpg)
  uret PROJE [--isci N]           video + kapak + önizleme + kalite kontrol
  kapak PROJE                     yalnızca kapak
  qc PROJE                        yalnızca kalite kontrol
"""
import argparse
import json
import os
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import importlib.util  # noqa: E402

_eksik = [p for m, p in (("PIL", "pillow"), ("numpy", "numpy")) if importlib.util.find_spec(m) is None]
if _eksik:
    _req = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "requirements.txt")
    print(f"Eksik Python paketi: {', '.join(_eksik)}\nKur: {sys.executable} -m pip install -r \"{_req}\"\n"
          "(macOS'ta 'externally-managed' hatası alırsan sonuna --user ekle ya da bir sanal ortam kullan.)")
    sys.exit(1)

from motor import elevenlabs as el  # noqa: E402
from motor import zaman  # noqa: E402
from motor.ortak import ffmpeg_yolu, font  # noqa: E402
from motor.stil import stil_listesi  # noqa: E402


def _yaz(baslik, satirlar):
    print(baslik)
    for s in satirlar:
        print("  " + s)


def kontrol(_):
    sorun = 0
    print(f"Python {sys.version.split()[0]}")
    for mod in ("PIL", "numpy"):
        try:
            __import__(mod)
            print(f"  ✓ {mod}")
        except ImportError:
            sorun += 1
            print(f"  ✗ {mod} yok → pip install {'pillow' if mod == 'PIL' else mod}")
    try:
        __import__("fontTools")
        print("  ✓ fontTools")
    except ImportError:
        print("  · fontTools yok (isteğe bağlı) → pip install fonttools")
    from motor.ortak import ffmpeg_yetenek
    e = ffmpeg_yolu()
    if not e:
        sorun += 1
        print("  ✗ ffmpeg yok → en kolayı: pip install imageio-ffmpeg (hazır ffmpeg getirir, Homebrew gerekmez)\n"
              "              ya da macOS: brew install ffmpeg · Ubuntu: sudo apt install ffmpeg · Windows: winget install ffmpeg")
    else:
        kaynak_ff = "sistem" if shutil.which("ffmpeg") == e else "imageio-ffmpeg"
        eksik = ffmpeg_yetenek()
        if eksik:
            sorun += 1
            print(f"  ✗ ffmpeg ({kaynak_ff}) eksik özellik: {', '.join(eksik)} → pip install imageio-ffmpeg ya da tam ffmpeg kur")
        else:
            print(f"  ✓ ffmpeg ({kaynak_ff})")
    if not shutil.which("ffprobe"):
        print("  · ffprobe yok (gerekmez; süre ve çözünürlük ffmpeg ile okunur)")
    k, kaynak = el.anahtar_bul(None)
    if k:
        print(f"  ✓ ElevenLabs anahtarı bulundu ({kaynak}). Anahtar gösterilmez.")
        try:
            kalan = el.kalan_kredi(k)
            if kalan is not None:
                print(f"    kalan karakter kredisi: {kalan:,}".replace(",", "."))
        except el.ElevenHata as e:
            print(f"    ! {e}")
    else:
        print(f"  · ElevenLabs anahtarı yok. Kendi terminalinde ayarla: export {el.ENV_ADI}=... "
              "(ya da proje klasörüne .env). Anahtarı sohbete yazma.")
    print("Hazır." if not sorun else f"{sorun} eksik var.")
    return 1 if sorun else 0


GALERI_METIN = "Bu kahve günde üç bin fincan satıyor. Sırrı ne? Birincisi taze çekim. İkincisi doğru su."
GALERI_PLAN = {"sahneler": [
    {"tip": "baslik", "ust": "Stil önizleme", "metin": ["Günde 3.000", "fincan satan", "kahve"], "vurgu": 2},
    {"tip": "liste", "baslangic": "Sırrı ne", "baslik": "Sırrı ne?", "ogeler": [
        {"metin": "Taze çekim", "baslangic": "Birincisi"}, {"metin": "Doğru su", "baslangic": "İkincisi"}]}]}


def stiller(a):
    lst = stil_listesi()
    for ad, d in lst:
        etiket = " [marka]" if d.get("marka") else ""
        en = f" / {d['ad_en']}" if d.get("ad_en") and d["ad_en"] != d["ad"] else ""
        print(f"{ad:11} {d['ad']}{en}{etiket}: {d['aciklama']}\n            Uygun: {d.get('uygun', '')}")
    if a.galeri:
        from PIL import Image, ImageDraw
        from motor.proje import Proje
        tmp = tempfile.mkdtemp()
        open(os.path.join(tmp, "senaryo.txt"), "w", encoding="utf-8").write(GALERI_METIN)
        json.dump(GALERI_PLAN, open(os.path.join(tmp, "plan.json"), "w", encoding="utf-8"), ensure_ascii=False)
        zaman.kaydet(os.path.join(tmp, "kelimeler.json"), zaman.tahmini_kelimeler(GALERI_METIN), "galeri")
        kw, kh = 300, 533
        sutun = 3
        satir = (len(lst) + sutun - 1) // sutun
        sayfa = Image.new("RGB", (sutun * (kw * 2 + 24) + 24, satir * (kh + 70) + 24), (22, 22, 22))
        d = ImageDraw.Draw(sayfa)
        for i, (ad, dd) in enumerate(lst):
            pr = Proje(tmp, ad)
            x = 24 + (i % sutun) * (kw * 2 + 24)
            y = 24 + (i // sutun) * (kh + 70)
            sayfa.paste(pr.kare(1.2).resize((kw, kh)), (x, y))
            sayfa.paste(pr.kare(pr.sahneler[1]["ogeler"][1]["t"] + .5).resize((kw, kh)), (x + kw + 6, y))
            en = f" / {dd['ad_en']}" if dd.get("ad_en") and dd["ad_en"] != dd["ad"] else ""
            d.text((x, y + kh + 14), f"{ad}  ·  {dd['ad']}{en}", fill=(235, 235, 235),
                   font=font(["montserrat/Montserrat-VF.ttf", 700], 30))
        sayfa.save(a.galeri, quality=90)
        shutil.rmtree(tmp, ignore_errors=True)
        print(f"Galeri: {a.galeri}")
    return 0


def marka(a):
    from motor import marka as mk
    renkler = [x.strip() for x in a.renk.split(",")] if a.renk else None
    yol, st, notlar = mk.olustur(a.ad, logo=a.logo, renkler=renkler, baslik_font=a.baslik_font,
                                 govde_font=a.govde_font, taban=a.taban, zemin=a.zemin, seffaf_yap=a.seffaf,
                                 filigran=a.filigran)
    print(f"Marka stili kaydedildi: {yol}")
    print(f"  Kullanmak için ayar.json → \"stil\": \"{a.ad}\"  (ya da --stil {a.ad})")
    r = st["renk"]
    print(f"  Renkler: zemin {r['zemin']} · metin {r['metin']} · vurgu {r['vurgu']} · vurgu2 {r['vurgu2']}")
    print(f"  Yazı tipleri: başlık {os.path.basename(st['font']['baslik'][0])} · gövde {os.path.basename(st['font']['govde'][0])}")
    for n in notlar:
        print("  ! " + n)
    if a.onizleme:
        from PIL import Image
        from motor.kapak import kapak_ciz
        from motor.proje import Proje
        tmp = tempfile.mkdtemp()
        open(os.path.join(tmp, "senaryo.txt"), "w", encoding="utf-8").write(GALERI_METIN + " Kaydet, lazım olur.")
        plan = json.loads(json.dumps(GALERI_PLAN))
        plan["sahneler"].append({"tip": "kapanis", "baslangic": "Kaydet", "metin": ["Kaydet", "lazım olur"],
                                 "buton": "Kaydet"})
        json.dump(plan, open(os.path.join(tmp, "plan.json"), "w", encoding="utf-8"), ensure_ascii=False)
        zaman.kaydet(os.path.join(tmp, "kelimeler.json"),
                     zaman.tahmini_kelimeler(GALERI_METIN + " Kaydet, lazım olur."), "galeri")
        pr = Proje(tmp, a.ad)
        kw, kh = 360, 640
        sayfa = Image.new("RGB", (4 * kw + 50, kh + 20), (22, 22, 22))
        kareler = [pr.kare(1.2), pr.kare(pr.sahneler[1]["ogeler"][1]["t"] + .5), pr.kare(pr.sahneler[2]["t0"] + .8),
                   kapak_ciz(pr.stil, {"ust": a.ad.upper(), "metin": ["Marka", "önizlemesi"]})[0]]
        for i, im in enumerate(kareler):
            sayfa.paste(im.resize((kw, kh)), (10 + i * (kw + 10), 10))
        sayfa.save(a.onizleme, quality=90)
        shutil.rmtree(tmp, ignore_errors=True)
        print(f"  Önizleme: {a.onizleme}")
    return 0


# ---------------- seri ----------------
def seri_olustur(a):
    from motor import seri
    ses = {"voice_id": a.voice_id or "", "model_id": a.model_id}
    if a.stil:
        a.stil = _stil_dogrula(a.stil)
    yol, s = seri.olustur(
        a.ad, gorunen_ad=a.gorunen, stil=a.stil, ses=ses, hiz=a.hiz, muzik=a.muzik, sonraki_no=a.baslangic_no,
        kapanis_cumlesi=a.kapanis_cumlesi or "", kapanis_metin=a.kapanis_metin.split("|") if a.kapanis_metin else [],
        kapanis_buton=a.buton, hashtagler=[h.strip() for h in a.hashtag.split(",")] if a.hashtag else [],
        senaryo_kurallari=a.kural or "", sure_hedefi=a.sure, rozet=not a.rozetsiz)
    print(f"Seri kaydedildi: {yol}")
    print(f"  {s['gorunen_ad']} · stil {s['stil']} · sıradaki bölüm #{s['sonraki_no']}")
    if not s["ses"]["voice_id"]:
        print("  ! Ses seçilmedi: bölümlerin ayar.json'ına ya da seri dosyasına voice_id yazılmalı.")
    return 0


def seriler(_):
    from motor import seri
    lst = seri.liste()
    if not lst:
        print("Henüz seri yok. Oluştur: reels.py seri-olustur --ad pazartesi-ipucu …")
        return 0
    for s in lst:
        print(f"{s['ad']:<22} {s['gorunen_ad']:<24} stil {s['stil']:<10} sıradaki #{s['sonraki_no']}  "
              f"({len(s.get('bolumler', []))} bölüm)")
    return 0


def seri_yeni(a):
    from motor import seri
    konular = []
    if a.konu:
        konular.append(a.konu)
    if a.konular:
        konular += [x.strip() for x in open(a.konular, encoding="utf-8") if x.strip() and not x.startswith("#")]
    if not konular:
        print("--konu ya da --konular (satır başına bir konu) ver.")
        return 1
    s = seri.yukle(a.seri)
    for konu in konular:
        k, no = seri.yeni_bolum(a.seri, a.klasor, konu)
        print(f"  #{no:<3} {konu}  →  {k}")
    print(f"{len(konular)} bölüm hazır. Her bölümde senaryo.txt, plan.json ve plan → 'aciklama' doldurulmalı.")
    if s.get("senaryo_kurallari"):
        print(f"Seri kuralları: {s['senaryo_kurallari']}")
    if s.get("kapanis_cumlesi"):
        print(f"Her senaryo şu cümleyle bitmeli: \"{s['kapanis_cumlesi']}\"")
    return 0


# ---------------- toplu ----------------
def _bolumler(klasor):
    k = os.path.abspath(klasor)
    out = sorted(os.path.join(k, d) for d in os.listdir(k) if os.path.isfile(os.path.join(k, d, "plan.json")))
    if not out:
        raise SystemExit(f"Proje bulunamadı: {k} altında plan.json içeren klasör yok.")
    return out


def toplu_seslendir(a):
    """API anahtarı yolu: bütün bölümlerin toplam maliyeti, tek onay, sırayla üretim."""
    projeler = _bolumler(a.klasor)
    bekleyen, toplam = [], 0
    for k in projeler:
        if not _senaryo_hazir_mi(k):
            print(f"  - {os.path.basename(k)}: senaryo yazılmamış, atlandı")
            continue
        kyol = os.path.join(k, "kelimeler.json")
        if os.path.exists(os.path.join(k, "ses.mp3")) and zaman.ozet_oku(kyol) == zaman.senaryo_ozeti(_senaryo(k)):
            print(f"  ✓ {os.path.basename(k)}: ses hazır (senaryo değişmemiş)")
            continue
        ayar = json.load(open(os.path.join(k, "ayar.json"), encoding="utf-8"))
        durum, bilgi = el.seslendir(k, _senaryo(k), ayar.get("ses", {}), onay=False) \
            if ayar.get("ses", {}).get("voice_id") else ("ses_yok", {})
        if durum == "onbellek":
            print(f"  ✓ {os.path.basename(k)}: önbellekte, kredi yok")
        elif durum == "ses_yok":
            print(f"  ! {os.path.basename(k)}: voice_id yok")
        else:
            bekleyen.append(k)
            toplam += bilgi["karakter"]
            print(f"  · {os.path.basename(k)}: {bilgi['karakter']} karakter")
    if not bekleyen:
        print("Seslendirilecek bölüm yok.")
        return 0
    print(f"Toplam: {len(bekleyen)} bölüm, {toplam} karakter (çoğu modelde ≈ {toplam} kredi).")
    if not a.onay:
        print("Kullanıcı onaylarsa: reels.py toplu-seslendir KLASOR --onay")
        return 2
    for k in bekleyen:
        ayar = json.load(open(os.path.join(k, "ayar.json"), encoding="utf-8"))
        try:
            durum, _ = el.seslendir(k, _senaryo(k), ayar["ses"], onay=True)
            print(f"  ✓ {os.path.basename(k)}: {durum}")
        except el.ElevenHata as e:
            print(f"  ✗ {os.path.basename(k)}: {e}  (otomatik tekrar denenmedi)")
            return 1
    return 0


def toplu(a):
    """Bütün bölümleri işler: sesi olanları üretir, olmayanlara kredisiz önizleme çıkarır, özet verir."""
    from motor.proje import Proje
    from motor.qc import HATA, denetle
    from motor.kapak import kapak_ciz, kapak_metni
    satirlar = []
    for k in _bolumler(a.klasor):
        ad = os.path.basename(k)
        if not _senaryo_hazir_mi(k):
            satirlar.append((ad, "—", "senaryo yok", ""))
            continue
        kyol = os.path.join(k, "kelimeler.json")
        try:
            if not os.path.exists(kyol):
                zaman.kaydet(kyol, zaman.tahmini_kelimeler(_senaryo(k)), "tahmini")
            pr = Proje(k, a.stil)
            if pr.gercek_ses and not a.sadece_onizleme:
                video = pr.render(isci=a.isci)
                im, _ = kapak_ciz(pr.stil, kapak_metni(pr.plan))
                im.save(pr.yol("cikti", "kapak.jpg"), quality=92)
                open(pr.yol("cikti", "aciklama.txt"), "w", encoding="utf-8").write(pr.aciklama())
                pr.onizleme()
                sonuc = denetle(pr, video)
                hata = [m for s, m in sonuc if s == HATA]
                satirlar.append((ad, f"{pr.toplam:.0f} sn", "HAZIR" if not hata else "QC HATASI", "; ".join(hata)[:90]))
            else:
                pr.onizleme()
                sonuc = denetle(pr)
                hata = [m for s, m in sonuc if s == HATA]
                satirlar.append((ad, f"≈{pr.toplam:.0f} sn", "önizleme (ses bekliyor)", "; ".join(hata)[:90]))
        except SystemExit as e:
            satirlar.append((ad, "—", "HATA", str(e)[:90]))
    print(f"\n{'Bölüm':<34} {'Süre':<8} {'Durum':<24} Not")
    for r in satirlar:
        print(f"{r[0][:33]:<34} {r[1]:<8} {r[2]:<24} {r[3]}")
    hazir = sum(1 for r in satirlar if r[2] == "HAZIR")
    print(f"\n{hazir}/{len(satirlar)} bölüm yayına hazır. Videolar: <bölüm>/cikti/ (reels.mp4, kapak.jpg, aciklama.txt)")
    return 0 if all(r[2] in ("HAZIR", "önizleme (ses bekliyor)") for r in satirlar) else 1


def sesler(a):
    k, _ = el.anahtar_bul(None)
    if not k:
        print(f"Anahtar yok. Kendi terminalinde: export {el.ENV_ADI}=...  (anahtarı sohbete yazma)")
        return 1
    try:
        vs = el.sesler(k)
        ms = el.modeller(k)
    except el.ElevenHata as e:
        print(e)
        return 1
    if a.ara:
        q = a.ara.lower()
        vs = [v for v in vs if q in json.dumps(v, ensure_ascii=False).lower()]
    print(f"{len(vs)} ses:")
    for v in vs:
        print(f"  {v['voice_id']}  {v['ad']:<22} {v['cinsiyet']:<7} {v['dil'] or v['aksan']:<12} {v['aciklama']}")
    print("Türkçe destekleyen modeller:")
    for m in ms:
        if m["turkce"]:
            print(f"  {m['model_id']:<28} {m['ad']}  (karakter maliyet çarpanı: {m['karakter_maliyeti']})")
    return 0


PLAN_SABLON = {
    "kapak": {"ust": "KISA ETİKET", "metin": ["KAPAK", "BAŞLIĞI"]},
    "sahneler": [
        {"tip": "baslik", "metin": ["Kanca cümlesi", "buraya"], "vurgu": 1},
        {"tip": "rakam", "baslangic": "seslendirmede bu sahnenin başladığı kelimeler", "deger": 73, "son_ek": "%",
         "alt": "Açıklama"},
        {"tip": "kapanis", "baslangic": "kapanış kelimeleri", "metin": ["Kaydet", "lazım olur"], "buton": "Kaydet"},
    ],
}


def _stil_dogrula(ad, proje=None):
    """Kullanıcının yazdığı stil adını (Türkçe/İngilizce/takma) dosya adına çevirir; bulunamazsa listeyle çıkar."""
    from motor.stil import stil_coz
    bulunan = stil_coz(ad, proje)
    if not bulunan:
        secenek = ", ".join(f"{x} ({d.get('ad_en', d['ad'])})" for x, d in stil_listesi(proje))
        raise SystemExit(f"Stil bulunamadı: {ad}. Seçenekler: {secenek}")
    return bulunan


def yeni(a):
    a.stil = _stil_dogrula(a.stil)
    k = os.path.abspath(a.proje)
    if os.path.exists(os.path.join(k, "plan.json")):
        print(f"Zaten var: {k}")
        return 1
    os.makedirs(k, exist_ok=True)
    json.dump({"stil": a.stil, "ses": {"voice_id": "", "model_id": "eleven_multilingual_v2"}, "hiz": 1.0,
               "muzik": "stil", "altyazi": True}, open(os.path.join(k, "ayar.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    json.dump(PLAN_SABLON, open(os.path.join(k, "plan.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    open(os.path.join(k, "senaryo.txt"), "w", encoding="utf-8").write("Seslendirilecek düz metin buraya.\n")
    open(os.path.join(k, ".gitignore"), "w").write(".env\n.onbellek/\n.gecici/\n")
    print(f"Proje: {k}")
    return 0


def _senaryo(k):
    return open(os.path.join(k, "senaryo.txt"), encoding="utf-8").read().strip()


def _senaryo_hazir_mi(k):
    m = _senaryo(k)
    return not ("Seslendirilecek" in m and "buraya." in m) and not m.startswith("[Konu:")


def tahmini(a):
    k = os.path.abspath(a.proje)
    kel = zaman.tahmini_kelimeler(_senaryo(k))
    zaman.kaydet(os.path.join(k, "kelimeler.json"), kel, "tahmini")
    print(f"Tahmini zamanlama: {len(kel)} kelime, ≈{kel[-1]['end']:.1f} sn. (Ses yok; yalnızca önizleme için.)")
    return 0


def seslendir(a):
    k = os.path.abspath(a.proje)
    if not _senaryo_hazir_mi(k):
        print("senaryo.txt hâlâ şablon metni içeriyor; önce senaryoyu yaz.")
        return 1
    ayar = json.load(open(os.path.join(k, "ayar.json"), encoding="utf-8"))
    metin = _senaryo(k)
    if len(metin) > 2500:
        print(f"Uyarı: Senaryo {len(metin)} karakter; Reels için uzun (40 sn ≈ 500–700 karakter).")
    try:
        durum, bilgi = el.seslendir(k, metin, ayar.get("ses", {}), onay=a.onay)
    except el.ElevenHata as e:
        print(f"Seslendirme yapılamadı: {e}")
        return 1
    if durum == "onay_gerekli":
        print(f"Onay gerekli: {bilgi['karakter']} karakter seslendirilecek (model {bilgi['model']}). "
              "Çoğu modelde karakter başına yaklaşık 1 kredi harcanır; Flash/Turbo modelleri daha ucuzdur.")
        kk, _ = el.anahtar_bul(k)
        if kk:
            kalan = el.kalan_kredi(kk)
            if kalan is not None:
                print(f"Hesapta kalan: {kalan:,} karakter.".replace(",", "."))
        print("Kullanıcı onaylarsa: reels.py seslendir PROJE --onay")
        return 2
    print("Önbellekten alındı, kredi harcanmadı." if durum == "onbellek" else "Seslendirme hazır: ses.mp3 + kelimeler.json")
    return 0


def ses_al(a):
    """Bağlayıcıyla üretilmiş ya da kendi kaydın olan sesi ve konuşmadan-yazıya zamanlarını projeye alır."""
    import subprocess
    k = os.path.abspath(a.proje)
    if not os.path.exists(a.ses):
        print(f"Ses dosyası yok: {a.ses}")
        return 1
    hedef = os.path.join(k, "ses.mp3")
    if a.ses.lower().endswith(".mp3"):
        if os.path.abspath(a.ses) != hedef:
            shutil.copy(a.ses, hedef)
    else:
        subprocess.run([ffmpeg_yolu(), "-y", "-loglevel", "error", "-i", a.ses, "-codec:a", "libmp3lame", "-b:a", "192k",
                        hedef], check=True)
    stt = zaman.stt_kelimeleri_oku(json.load(open(a.stt, encoding="utf-8")))
    if not stt:
        print("Zaman damgası dosyasında kelime bulunamadı (beklenen: words[] içinde text/start/end).")
        return 1
    kel, oran = zaman.stt_hizala(_senaryo(k), stt)
    kaynak = "kayit" if a.kayit else "elevenlabs"
    zaman.kaydet(os.path.join(k, "kelimeler.json"), kel, kaynak, _senaryo(k))
    print(f"Ses alındı: {len(kel)} kelime, ≈{kel[-1]['end']:.1f} sn · senaryoyla eşleşme %{oran * 100:.0f}")
    if oran < .85:
        print("Uyarı: Ses ile senaryo.txt epey farklı. Okunan metin senaryodan farklıysa senaryo.txt'yi sesle aynı yap.")
    return 0


def _proje(a):
    from motor.proje import Proje
    return Proje(a.proje, getattr(a, "stil", None))


def onizle(a):
    pr = _proje(a)
    print(pr.onizleme())
    for i, s in enumerate(pr.sahneler, 1):
        print(f"  {i}. {s['tip']:<13} {s['t0']:6.2f} → {s['t1']:6.2f} sn")
    return 0


def kapak(a):
    from motor.kapak import kapak_ciz, kapak_metni
    pr = _proje(a)
    im, _ = kapak_ciz(pr.stil, kapak_metni(pr.plan))
    os.makedirs(pr.yol("cikti"), exist_ok=True)
    yol = pr.yol("cikti", "kapak.jpg")
    im.save(yol, quality=92)
    print(yol)
    return 0


def qc(a, video=None):
    from motor.qc import HATA, denetle
    pr = _proje(a)
    video = video or pr.yol("cikti", "reels.mp4")
    sonuc = denetle(pr, video if os.path.exists(video) else None)
    simge = {"HATA": "✗", "UYARI": "!", "TAMAM": "✓"}
    for sev, m in sonuc:
        print(f"  {simge[sev]} {m}")
    return 1 if any(s == HATA for s, _ in sonuc) else 0


def uret(a):
    pr = _proje(a)
    print(f"Stil: {pr.ayar['stil']} · süre ≈ {pr.toplam:.1f} sn · {len(pr.sahneler)} sahne · zamanlama: {pr.kaynak}")
    video = pr.render(isci=a.isci)
    print(f"Video: {video}")
    open(pr.yol("cikti", "aciklama.txt"), "w", encoding="utf-8").write(pr.aciklama())
    print(f"Açıklama: {pr.yol('cikti', 'aciklama.txt')}")
    kapak(a)
    print(pr.onizleme())
    print("Kalite kontrol:")
    return qc(a, video)


# ---------------- keşif komutları ----------------
ORNEK_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "ornekler")


def ornek(a):
    """Örnek projeleri listeler ya da birini yeni bir klasöre kopyalar."""
    adlar = sorted(d for d in os.listdir(ORNEK_DIR) if os.path.isdir(os.path.join(ORNEK_DIR, d)))
    if not a.ad:
        print("Örnek projeler (kopyala: reels.py ornek <ad> <hedef-klasör>):")
        for ad in adlar:
            ay = json.load(open(os.path.join(ORNEK_DIR, ad, "ayar.json"), encoding="utf-8"))
            pl = json.load(open(os.path.join(ORNEK_DIR, ad, "plan.json"), encoding="utf-8"))
            turler = sorted({x["tip"] for x in pl["sahneler"]})
            print(f"  {ad:24} stil: {ay.get('stil', 'minimal'):11} sahneler: {', '.join(turler)}")
        return 0
    if a.ad not in adlar:
        raise SystemExit(f"Örnek yok: {a.ad}. Seçenekler: {', '.join(adlar)}")
    if not a.hedef:
        raise SystemExit("Hedef klasörü ver: reels.py ornek <ad> <hedef-klasör>")
    hedef = os.path.abspath(a.hedef)
    if os.path.exists(hedef) and os.listdir(hedef):
        raise SystemExit(f"Hedef klasör boş değil: {hedef}")
    shutil.copytree(os.path.join(ORNEK_DIR, a.ad), hedef, dirs_exist_ok=True)
    print(f"Kopyalandı: {hedef}\nKredisiz önizleme: reels.py tahmini {hedef} && reels.py onizle {hedef}")
    return 0


def sahneler(a):
    """Sahne türlerini (Türkçe/İngilizce ad ve alanlarıyla) listeler; --galeri ile hepsinin görselini üretir."""
    from motor.proje import ALANLAR, TIP_EN, Proje
    if not a.galeri:
        for tip, alan in ALANLAR.items():
            print(f"  {tip:16} / {TIP_EN.get(tip, tip):13} {alan}")
        print(f"Toplam {len(ALANLAR)} sahne türü. Görsel vitrin: reels.py sahneler --galeri vitrin.jpg [--stil neon]")
        return 0
    from PIL import Image, ImageDraw
    with tempfile.TemporaryDirectory() as tmp:
        k = os.path.join(tmp, "vitrin")
        shutil.copytree(os.path.join(os.path.dirname(os.path.abspath(__file__)), "vitrin"), k)
        for i, (r1, r2) in enumerate((((236, 120, 80), (60, 40, 120)), ((40, 160, 140), (250, 220, 120)))):
            im = Image.new("RGB", (900, 1200), r1)
            d = ImageDraw.Draw(im)
            for j in range(12):
                d.ellipse([60 + j * 60, 200 + (j % 3) * 260, 360 + j * 60, 500 + (j % 3) * 260], fill=r2)
            im.save(os.path.join(k, f"foto{i + 1}.jpg"), quality=85)
        zaman.kaydet(os.path.join(k, "kelimeler.json"), zaman.tahmini_kelimeler(_senaryo(k)), "galeri")
        pr = Proje(k, a.stil)
        pr.kaynak = "galeri"
        kw, kh, lab, sut = 216, 384, 34, 5
        sat = -(-len(pr.sahneler) // sut)
        o = Image.new("RGB", (sut * kw, sat * (kh + lab)), (18, 18, 20))
        d = ImageDraw.Draw(o)
        f = font(["montserrat/Montserrat-VF.ttf", 700], 15)
        for i, s in enumerate(pr.sahneler):
            x, y = (i % sut) * kw, (i // sut) * (kh + lab)
            o.paste(pr.kare(max(s["t0"], s["t1"] - .08)).resize((kw, kh), Image.LANCZOS), (x, y))
            d.text((x + 8, y + kh + 8), f"{s['tip']} / {TIP_EN.get(s['tip'], '')}", font=f, fill=(235, 235, 235))
        o.save(a.galeri, quality=86)
    print(f"Sahne vitrini ({pr.stil.ad}, {len(pr.sahneler)} sahne): {a.galeri}")
    return 0


def secenekler(a):
    """ayar.json'da seçilebilen her şeyi listeler; --muzik-dinle ile müzik havalarının örneğini üretir."""
    from motor.altyazi import MODLAR
    from motor.muzik import RUHLAR, uret
    from motor.sahneler import ANIMASYONLAR
    from motor.sahneler4 import GRAFIK_TURLERI
    from motor.stil import LOGO_YERLERI
    gruplar = [("animasyon", "Giriş animasyonu (stilinkini ezer)", ANIMASYONLAR),
               ("altyazi_modu", "Altyazı vurgu modu (stilinkini ezer)", MODLAR),
               ("muzik", "Müzik havası (\"stil\" = stilin seçtiği)", RUHLAR),
               ("logo_yerleri", "Logo yerleşimi (liste; marka stillerinde)", LOGO_YERLERI),
               ("grafik → tur", "Grafik çeşidi (grafik sahnesinde)", GRAFIK_TURLERI)]
    for anahtar, baslik, d in gruplar:
        print(f"\n{baslik}: ayar.json → \"{anahtar}\" ({len(d)})")
        for k, v in d.items():
            print(f"  {k:14} {v}")
    print('\nSinematik katman: ayar.json → "sinematik" (varsayılan true; false = düz görünüm)')
    print("  İçerik ekranı doldurur, yavaş kamera, zeminde dolaşan ışık, stile özel geçiş, gren + vinyet.")
    if a.muzik_dinle:
        parcalar = []
        with tempfile.TemporaryDirectory() as tmp:
            for i, r in enumerate(x for x in RUHLAR if x != "yok"):
                y = os.path.join(tmp, f"{i:02d}.wav")
                uret(7, y, r)
                parcalar.append(y)
            liste = os.path.join(tmp, "l.txt")
            with open(liste, "w") as fh:
                for y in parcalar:
                    fh.write(f"file '{y}'\n")
            import subprocess
            subprocess.run([ffmpeg_yolu(), "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", liste,
                            "-c:a", "libmp3lame", "-b:a", "160k", a.muzik_dinle], check=True)
        sira = [x for x in RUHLAR if x != "yok"]
        print(f"\nMüzik örnekleri (her biri 7 sn, sırayla: {', '.join(sira)}): {a.muzik_dinle}")
    return 0


def altyazi_ekle(a):
    """Kendi videona kelime kelime altyazı + sessizlik kesme."""
    from motor import kendi
    from motor.ortak import medya_bilgi
    from motor.stil import Stil
    video = os.path.abspath(a.video)
    if not os.path.exists(video):
        raise SystemExit(f"Video yok: {video}")
    stt = a.stt
    if not stt:
        sure = float(medya_bilgi(video)["format"]["duration"])
        anahtar, _ = el.anahtar_bul(os.path.dirname(video))
        if not anahtar:
            raise SystemExit(
                "Kelime zamanları gerekli. Üç yol var:\n"
                "  1) ElevenLabs bağlayıcısıyla videoyu yazıya çevir, kelime listesini JSON olarak kaydet: --stt dosya.json\n"
                "  2) Elindeki altyazı dosyasını ver (CapCut, YouTube, Premiere): --stt altyazi.srt\n"
                "  3) Terminalde ELEVENLABS_API_KEY ayarlıysa: --yaziya-cevir --onay")
        if not a.yaziya_cevir:
            raise SystemExit(f"Kelime zamanı yok. Anahtar bulundu; {sure:.0f} sn'lik konuşmayı yazıya çevirmek "
                             "ElevenLabs kredisi harcar. Onaylıyorsan: --yaziya-cevir --onay")
        if not a.onay:
            print(f"Yazıya çevrilecek: {sure:.0f} sn ({sure / 60:.1f} dk). Ücret dakika başına; "
                  "planındaki fiyata ElevenLabs panelinden bak. Onaylıyorsan aynı komuta --onay ekle.")
            return 0
        with tempfile.TemporaryDirectory() as tmp:
            ses = os.path.join(tmp, "ses.mp3")
            import subprocess
            subprocess.run([ffmpeg_yolu(), "-y", "-loglevel", "error", "-i", video, "-vn", "-ac", "1", "-ar", "16000",
                            "-b:a", "64k", ses], check=True)
            veri = el.yaziya_cevir(anahtar, ses, a.dil)
        stt = os.path.splitext(video)[0] + "_stt.json"
        json.dump(veri, open(stt, "w", encoding="utf-8"), ensure_ascii=False)
        print(f"Döküm kaydedildi: {stt}")
    stil = Stil(_stil_dogrula(a.stil or "neon"))
    cikti = os.path.abspath(a.cikti or os.path.splitext(video)[0] + "_altyazili.mp4")
    if a.altyazi_modu:
        from motor.altyazi import MODLAR
        if a.altyazi_modu not in MODLAR:
            raise SystemExit(f"Bilinmeyen altyazı modu. Seçenekler: {', '.join(MODLAR)}")
    sonuc = kendi.isle(video, stt, cikti, stil, mod=a.altyazi_modu, kes=not a.kesme, esik=a.esik,
                       dolgu_kes=a.dolgu, baslik=a.baslik, ruh=a.muzik or "yok", muzik_seviye=a.muzik_seviye,
                       temizle=a.temizle)
    print(f"Video: {cikti}\n  süre {sonuc['sure_once']:.1f} → {sonuc['sure_sonra']:.1f} sn "
          f"({sonuc['kesilen']:.1f} sn boşluk kesildi, {sonuc['parca']} parça) · {sonuc['kelime']} kelime · "
          f"görüntü: {sonuc['doldurma']}")
    if sonuc["kesinlik"] == "yaklasik":
        print("  Not: SRT/VTT satır bazında zaman verir; kelime vurgusu yaklaşık. Tam senkron için konuşmadan yazıya JSON'u kullan.")
    return 0


def main():
    p = argparse.ArgumentParser(description="reels-machine")
    alt = p.add_subparsers(dest="komut", required=True)
    alt.add_parser("kontrol")
    s = alt.add_parser("stiller")
    s.add_argument("--galeri")
    s = alt.add_parser("marka", help="logo/renk/yazı tipinden marka stili")
    s.add_argument("--ad", required=True, help="küçük harf-tire, ör. avlu-kahvalti")
    s.add_argument("--logo", help="logo dosyası (PNG önerilir)")
    s.add_argument("--renk", help="'#hex,#hex' (yoksa logodan çıkarılır)")
    s.add_argument("--baslik-font", help="paket içi aile (montserrat, poppins…) ya da .ttf yolu")
    s.add_argument("--govde-font", help="paket içi aile ya da .ttf yolu")
    s.add_argument("--taban", default="minimal", help="minimal, neon, brutal, gazete, pastel, sinema")
    s.add_argument("--zemin", help="zemin rengi '#hex' (yoksa taban stilinki)")
    s.add_argument("--seffaf", action="store_true", help="logonun beyaz arka planını şeffaf yap")
    s.add_argument("--filigran", action="store_true", help="her karede köşede küçük logo")
    s.add_argument("--onizleme", help="önizleme görseli yolu")
    s = alt.add_parser("seri-olustur", help="tekrar eden format (seri) tanımla")
    s.add_argument("--ad", required=True)
    s.add_argument("--gorunen", help="ekranda görünen seri adı, ör. 'Pazartesi İpucu'")
    s.add_argument("--stil", default="minimal")
    s.add_argument("--voice-id")
    s.add_argument("--model-id", default="eleven_multilingual_v2")
    s.add_argument("--hiz", type=float, default=1.0)
    s.add_argument("--muzik", default="stil")
    s.add_argument("--baslangic-no", type=int, default=1)
    s.add_argument("--kapanis-cumlesi", help="her bölümün son seslendirme cümlesi")
    s.add_argument("--kapanis-metin", help="kapanış ekran yazısı, satırlar | ile")
    s.add_argument("--buton", default="Takip et")
    s.add_argument("--hashtag", help="'#a,#b' (bölüm başına toplam en fazla 5)")
    s.add_argument("--kural", help="senaryo kuralları (ton, uzunluk, yapı)")
    s.add_argument("--sure", default="30–45 sn")
    s.add_argument("--rozetsiz", action="store_true")
    alt.add_parser("seriler")
    s = alt.add_parser("seri-yeni", help="seriden yeni bölüm(ler)")
    s.add_argument("seri")
    s.add_argument("klasor", help="bölüm klasörlerinin açılacağı ana klasör")
    s.add_argument("--konu")
    s.add_argument("--konular", help="satır başına bir konu olan dosya")
    s = alt.add_parser("toplu-seslendir", help="(anahtar yolu) bütün bölümler: toplam maliyet, tek onay")
    s.add_argument("klasor")
    s.add_argument("--onay", action="store_true")
    s = alt.add_parser("toplu", help="bütün bölümleri üret/önizle, özet ver")
    s.add_argument("klasor")
    s.add_argument("--stil")
    s.add_argument("--isci", type=int)
    s.add_argument("--sadece-onizleme", action="store_true")
    s = alt.add_parser("sesler")
    s.add_argument("--ara")
    s = alt.add_parser("yeni")
    s.add_argument("proje")
    s.add_argument("--stil", default="minimal")
    for ad in ("tahmini", "kapak", "qc", "onizle"):
        s = alt.add_parser(ad)
        s.add_argument("proje")
        s.add_argument("--stil")
    s = alt.add_parser("seslendir")
    s.add_argument("proje")
    s.add_argument("--onay", action="store_true")
    s = alt.add_parser("ses-al")
    s.add_argument("proje")
    s.add_argument("--ses", required=True, help="ses dosyası (mp3/wav/m4a)")
    s.add_argument("--stt", required=True, help="konuşmadan-yazıya JSON (kelime zamanları)")
    s.add_argument("--kayit", action="store_true", help="kendi ses kaydın")
    s = alt.add_parser("uret")
    s.add_argument("proje")
    s.add_argument("--stil")
    s.add_argument("--isci", type=int)
    s = alt.add_parser("ornek", help="örnek projeleri listele ya da kopyala")
    s.add_argument("ad", nargs="?")
    s.add_argument("hedef", nargs="?")
    s = alt.add_parser("sahneler", help="sahne türleri; --galeri ile görsel vitrin")
    s.add_argument("--galeri")
    s.add_argument("--stil")
    s = alt.add_parser("secenekler", help="animasyon, altyazı modu, müzik, logo yeri, grafik seçenekleri")
    s.add_argument("--muzik-dinle", dest="muzik_dinle")
    s = alt.add_parser("altyazi-ekle", help="kendi videona kelime kelime altyazı + sessizlik kesme")
    s.add_argument("video")
    s.add_argument("--stt", help="kelime zamanları: ElevenLabs Scribe JSON ya da .srt/.vtt")
    s.add_argument("--cikti")
    s.add_argument("--stil")
    s.add_argument("--altyazi-modu", dest="altyazi_modu")
    s.add_argument("--baslik", help="ilk 3 saniyede üstte görünen kanca yazısı")
    s.add_argument("--kesme", action="store_true", help="sessizlikleri kesme")
    s.add_argument("--esik", type=float, default=.45, help="bu süreden (sn) uzun boşluklar kesilir")
    s.add_argument("--dolgu", action="store_true", help="'ıı, eee, şey' gibi dolgu seslerini de kes")
    s.add_argument("--muzik", help="alt müzik (ör. lofi); varsayılan yok")
    s.add_argument("--muzik-seviye", dest="muzik_seviye", type=float, default=.35)
    s.add_argument("--temizle", action="store_true", help="uğultu ve hışırtı azaltma")
    s.add_argument("--yaziya-cevir", dest="yaziya_cevir", action="store_true")
    s.add_argument("--onay", action="store_true")
    s.add_argument("--dil", default="tr")
    a = p.parse_args()
    f = {"kontrol": kontrol, "stiller": stiller, "marka": marka, "seri-olustur": seri_olustur, "seriler": seriler,
         "seri-yeni": seri_yeni, "toplu-seslendir": toplu_seslendir, "toplu": toplu, "sesler": sesler, "yeni": yeni, "tahmini": tahmini,
         "seslendir": seslendir, "ses-al": ses_al, "onizle": onizle, "uret": uret, "kapak": kapak, "qc": qc,
         "ornek": ornek, "sahneler": sahneler, "secenekler": secenekler, "altyazi-ekle": altyazi_ekle}[a.komut]
    sys.exit(f(a))


if __name__ == "__main__":
    main()
