"""Seri şablonu: bir kez tanımlanan format (stil, ses, rozet, kapanış, kapak, açıklama) + bölüm numarası.

Seriler kullanıcı klasöründe durur: ~/.config/reels-machine/seriler/<ad>.json
Her bölüm projesine serinin o anki kopyası (seri.json) yazılır; proje kendi başına yeniden üretilebilir.
"""
import datetime as dt
import json
import os
import re

from .marka import ev_klasoru

VARSAYILAN = {
    "gorunen_ad": "",
    "stil": "minimal",
    "ses": {"voice_id": "", "model_id": "eleven_multilingual_v2"},
    "hiz": 1.0,
    "muzik": "stil",
    "sonraki_no": 1,
    "rozet": True,
    "rozet_sablonu": "{seri} #{no}",
    "kapanis_cumlesi": "",
    "kapanis_metin": [],
    "kapanis_buton": "Takip et",
    "kapak_ust_sablonu": "{seri} #{no}",
    "aciklama_alt": "{seri} #{no}",
    "hashtagler": [],
    "sure_hedefi": "30–45 sn",
    "senaryo_kurallari": "",
    "bolumler": [],
}


def seri_klasoru():
    return os.path.join(ev_klasoru(), "seriler")


def _yol(ad):
    return os.path.join(seri_klasoru(), ad + ".json")


def olustur(ad, **alanlar):
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{1,40}", ad):
        raise SystemExit("Seri adı küçük harf, rakam ve tire olmalı (ör. 'pazartesi-ipucu').")
    if os.path.exists(_yol(ad)):
        raise SystemExit(f"Bu seri zaten var: {ad}. Değiştirmek için dosyayı düzenle: {_yol(ad)}")
    s = json.loads(json.dumps(VARSAYILAN))
    for k, v in alanlar.items():
        if v is not None:
            s[k] = v
    s["ad"] = ad
    s["gorunen_ad"] = s["gorunen_ad"] or ad.replace("-", " ").title()
    os.makedirs(seri_klasoru(), exist_ok=True)
    json.dump(s, open(_yol(ad), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return _yol(ad), s


def yukle(ad):
    if not os.path.exists(_yol(ad)):
        mevcut = ", ".join(x[:-5] for x in sorted(os.listdir(seri_klasoru()))) if os.path.isdir(seri_klasoru()) else "yok"
        raise SystemExit(f"Seri bulunamadı: {ad}. Mevcut seriler: {mevcut}")
    return json.load(open(_yol(ad), encoding="utf-8"))


def liste():
    k = seri_klasoru()
    if not os.path.isdir(k):
        return []
    return [json.load(open(os.path.join(k, f), encoding="utf-8")) for f in sorted(os.listdir(k)) if f.endswith(".json")]


def doldur(sablon, s, no):
    return sablon.replace("{seri}", s.get("gorunen_ad", "")).replace("{no}", str(no))


def _klasor_adi(no, konu):
    ascii_ = konu.lower()
    for a, b in zip("çğıöşüâîû", "cgiosuaiu"):
        ascii_ = ascii_.replace(a, b)
    ascii_ = re.sub(r"[^a-z0-9]+", "-", ascii_).strip("-")[:40] or "bolum"
    return f"{no:03d}-{ascii_}"


def yeni_bolum(ad, ana_klasor, konu):
    """Serinin sıradaki numarasıyla bölüm projesi kurar ve numarayı ilerletir."""
    s = yukle(ad)
    no = int(s.get("sonraki_no", 1))
    k = os.path.join(os.path.abspath(ana_klasor), _klasor_adi(no, konu))
    if os.path.exists(os.path.join(k, "plan.json")):
        raise SystemExit(f"Zaten var: {k}")
    os.makedirs(k, exist_ok=True)
    json.dump({"stil": s["stil"], "ses": s["ses"], "hiz": s.get("hiz", 1.0), "muzik": s.get("muzik", "stil"),
               "altyazi": True}, open(os.path.join(k, "ayar.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    plan = {"seri": {"ad": ad, "no": no}, "konu": konu,
            "kapak": {"ust": doldur(s["kapak_ust_sablonu"], s, no), "metin": ["KAPAK", "BAŞLIĞI"]},
            "aciklama": "",
            "sahneler": [{"tip": "baslik", "metin": ["Kanca", "cümlesi"], "vurgu": 1}]}
    json.dump(plan, open(os.path.join(k, "plan.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    kapanis = s.get("kapanis_cumlesi", "").strip()
    open(os.path.join(k, "senaryo.txt"), "w", encoding="utf-8").write(
        f"[Konu: {konu}] Seslendirilecek metin buraya." + (f" {kapanis}" if kapanis else "") + "\n")
    kopya = dict(s)
    kopya.pop("bolumler", None)
    kopya["no"] = no
    json.dump(kopya, open(os.path.join(k, "seri.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    open(os.path.join(k, ".gitignore"), "w").write(".env\n.onbellek/\n.gecici/\n")
    s["sonraki_no"] = no + 1
    s.setdefault("bolumler", []).append({"no": no, "konu": konu, "proje": k, "tarih": dt.date.today().isoformat()})
    json.dump(s, open(_yol(ad), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return k, no


def proje_serisi(proje_klasoru, plan):
    """Projedeki seri kopyasını döndürür (yoksa None)."""
    if not plan.get("seri"):
        return None
    yol = os.path.join(proje_klasoru, "seri.json")
    if os.path.exists(yol):
        s = json.load(open(yol, encoding="utf-8"))
    else:
        s = yukle(plan["seri"]["ad"])
    s["no"] = plan["seri"].get("no", s.get("no", 1))
    return s


def aciklama_yaz(plan, s):
    """Bölüm açıklaması: plan['aciklama'] + seri alt satırı + en fazla 5 hashtag + yapay zekâ notu."""
    govde = (plan.get("aciklama") or "").strip()
    etiketler = re.findall(r"#\w+", govde)
    govde = re.sub(r"(\s*#\w+)+\s*$", "", govde).strip()
    for h in (s.get("hashtagler", []) if s else []):
        if h.lower() not in [e.lower() for e in etiketler]:
            etiketler.append(h if h.startswith("#") else "#" + h)
    satirlar = [govde] if govde else []
    if s and s.get("aciklama_alt"):
        satirlar.append(doldur(s["aciklama_alt"], s, s.get("no", 1)))
    if etiketler:
        satirlar.append(" ".join(etiketler[:5]))
    satirlar.append("(Seslendirme yapay zekâ ile üretilmiştir.)")
    return "\n\n".join(satirlar) + "\n"
