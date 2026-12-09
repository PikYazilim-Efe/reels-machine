"""ElevenLabs: kullanıcının kendi anahtarıyla zaman damgalı seslendirme.

Güvenlik: Anahtar yalnızca ELEVENLABS_API_KEY ortam değişkeninden ya da bir .env dosyasından okunur.
Hiçbir zaman ekrana, loga ya da proje dosyalarına yazılmaz.
Kredi: Üretim yalnızca açık onayla (--onay) yapılır; aynı metin + ses + model için önbellek kullanılır.
"""
import base64
import hashlib
import json
import os
import shutil
import urllib.error
import urllib.request

from . import zaman
from .ortak import KOK

API = "https://api.elevenlabs.io"
ENV_ADI = "ELEVENLABS_API_KEY"


def _env_dosyasi_oku(yol):
    try:
        for satir in open(yol, encoding="utf-8"):
            satir = satir.strip()
            if satir.startswith(ENV_ADI + "="):
                return satir.split("=", 1)[1].strip().strip('"').strip("'") or None
    except OSError:
        return None
    return None


def anahtar_bul(proje=None):
    if os.environ.get(ENV_ADI):
        return os.environ[ENV_ADI].strip(), "ortam değişkeni"
    adaylar = []
    if proje:
        adaylar.append(os.path.join(proje, ".env"))
    adaylar += [os.path.join(os.getcwd(), ".env"), os.path.join(KOK, ".env"),
                os.path.expanduser("~/.config/reels-machine/.env")]
    for y in adaylar:
        k = _env_dosyasi_oku(y)
        if k:
            return k, y
    return None, None


class ElevenHata(Exception):
    pass


def _istek(anahtar, yontem, yol, govde=None, zaman_asimi=180):
    veri = json.dumps(govde).encode() if govde is not None else None
    req = urllib.request.Request(API + yol, data=veri, method=yontem,
                                 headers={"xi-api-key": anahtar, "Content-Type": "application/json",
                                          "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=zaman_asimi) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        try:
            detay = json.loads(e.read().decode()).get("detail", "")
            if isinstance(detay, dict):
                detay = detay.get("message") or detay.get("status") or ""
        except Exception:
            detay = ""
        mesaj = {401: "Anahtar geçersiz ya da yetkisiz (401). ElevenLabs panelinden anahtarı kontrol et.",
                 402: "Ödeme gerekli / plan bu özelliği içermiyor (402).",
                 422: "İstek reddedildi (422): model, ses ya da metin uygun değil.",
                 429: "Kota ya da hız sınırı aşıldı (429). Kalan krediyi ve planını kontrol et."}.get(
            e.code, f"ElevenLabs hata verdi ({e.code}).")
        raise ElevenHata(f"{mesaj} {detay}".strip()) from None
    except urllib.error.URLError as e:
        raise ElevenHata(f"ElevenLabs'e bağlanılamadı: {e.reason}. İnternet/ağ izni var mı?") from None


def sesler(anahtar):
    d = _istek(anahtar, "GET", "/v1/voices")
    out = []
    for v in d.get("voices", []):
        lb = v.get("labels") or {}
        out.append({"voice_id": v.get("voice_id"), "ad": v.get("name"), "kategori": v.get("category"),
                    "dil": lb.get("language") or "", "aksan": lb.get("accent") or "", "cinsiyet": lb.get("gender") or "",
                    "aciklama": lb.get("description") or lb.get("descriptive") or ""})
    return out


def modeller(anahtar):
    d = _istek(anahtar, "GET", "/v1/models")
    out = []
    for m in d if isinstance(d, list) else []:
        if not m.get("can_do_text_to_speech"):
            continue
        diller = [x.get("language_id") for x in m.get("languages", [])]
        out.append({"model_id": m.get("model_id"), "ad": m.get("name"), "turkce": "tr" in diller,
                    "karakter_maliyeti": (m.get("model_rates") or {}).get("character_cost_multiplier")})
    return out


def kalan_kredi(anahtar):
    try:
        d = _istek(anahtar, "GET", "/v1/user/subscription", zaman_asimi=30)
        return int(d.get("character_limit", 0)) - int(d.get("character_count", 0))
    except ElevenHata:
        return None


def _onbellek_anahtari(metin, ses):
    h = hashlib.sha256()
    h.update(json.dumps([metin, ses.get("voice_id"), ses.get("model_id"), ses.get("ayarlar"), ses.get("dil_zorla")],
                        ensure_ascii=False, sort_keys=True).encode())
    return h.hexdigest()[:20]


def tahmin(metin, ses):
    return {"karakter": len(metin), "model": ses.get("model_id"), "ses": ses.get("voice_id")}


def seslendir(proje_klasoru, metin, ses, onay=False):
    """Döndürür: ('onbellek'|'uretildi'|'onay_gerekli', bilgi sözlüğü)."""
    if not ses.get("voice_id"):
        raise ElevenHata("ayar.json → ses.voice_id boş. 'reels.py sesler' ile bir ses seçip ID'sini yaz.")
    obk = os.path.join(proje_klasoru, ".onbellek")
    os.makedirs(obk, exist_ok=True)
    anahtar_id = _onbellek_anahtari(metin, ses)
    mp3, js = os.path.join(obk, anahtar_id + ".mp3"), os.path.join(obk, anahtar_id + ".json")
    hedef_mp3 = os.path.join(proje_klasoru, "ses.mp3")
    hedef_kel = os.path.join(proje_klasoru, "kelimeler.json")
    if os.path.exists(mp3) and os.path.exists(js):
        shutil.copy(mp3, hedef_mp3)
        kel = zaman.hizalamadan_kelimeler(json.load(open(js, encoding="utf-8")))
        zaman.kaydet(hedef_kel, kel, "elevenlabs", metin)
        return "onbellek", {"kelime": len(kel)}
    bilgi = tahmin(metin, ses)
    if not onay:
        return "onay_gerekli", bilgi
    anahtar, _ = anahtar_bul(proje_klasoru)
    if not anahtar:
        raise ElevenHata("ElevenLabs anahtarı bulunamadı. Terminalde kendin ayarla: "
                         f"export {ENV_ADI}=... ya da proje klasörüne .env dosyası koy. Anahtarı sohbete yazma.")
    govde = {"text": metin, "model_id": ses.get("model_id") or "eleven_multilingual_v2"}
    if ses.get("ayarlar"):
        govde["voice_settings"] = ses["ayarlar"]
    if ses.get("dil_zorla"):
        govde["language_code"] = ses.get("dil", "tr")
    d = _istek(anahtar, "POST", f"/v1/text-to-speech/{ses['voice_id']}/with-timestamps?output_format=mp3_44100_128",
               govde)
    hiz = d.get("alignment") or d.get("normalized_alignment")
    if not d.get("audio_base64") or not hiz:
        raise ElevenHata("Yanıtta ses ya da zaman damgası yok.")
    open(mp3, "wb").write(base64.b64decode(d["audio_base64"]))
    json.dump(hiz, open(js, "w", encoding="utf-8"), ensure_ascii=False)
    shutil.copy(mp3, hedef_mp3)
    kel = zaman.hizalamadan_kelimeler(hiz)
    zaman.kaydet(hedef_kel, kel, "elevenlabs", metin)
    bilgi["kelime"] = len(kel)
    return "uretildi", bilgi


def yaziya_cevir(anahtar, dosya, dil="tr"):
    """ElevenLabs konuşmadan yazıya (Scribe): kelime zamanlı döküm döndürür. Kredi harcar; çağırmadan önce onay al."""
    import uuid
    sinir = uuid.uuid4().hex
    alanlar = {"model_id": "scribe_v1", "timestamps_granularity": "word", "tag_audio_events": "false"}
    if dil:
        alanlar["language_code"] = dil
    govde = b""
    for k, v in alanlar.items():
        govde += f"--{sinir}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n".encode()
    govde += (f"--{sinir}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"{os.path.basename(dosya)}\"\r\n"
              f"Content-Type: application/octet-stream\r\n\r\n").encode() + open(dosya, "rb").read() + \
        f"\r\n--{sinir}--\r\n".encode()
    req = urllib.request.Request(API + "/v1/speech-to-text", data=govde, method="POST",
                                 headers={"xi-api-key": anahtar, "Content-Type": f"multipart/form-data; boundary={sinir}",
                                          "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        raise ElevenHata(f"Konuşmadan yazıya hata verdi ({e.code}): {e.read().decode()[:300]}") from None
    except urllib.error.URLError as e:
        raise ElevenHata(f"ElevenLabs'e bağlanılamadı: {e.reason}") from None
