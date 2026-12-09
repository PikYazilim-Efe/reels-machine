"""Kelime zamanları: ElevenLabs karakter hizalamasından kelimelere, tahmini zamanlama ve sahne çapası eşleştirme."""
import difflib
import json
import re

from .ortak import norm

UNLU = set("aeıioöuüâîûAEIİOÖUÜ")


def _etiketleri_at(metin):
    """[excited] gibi ses etiketlerini altyazı ve eşleştirme için çıkarır."""
    return re.sub(r"\[[^\]]*\]", " ", metin)


def hizalamadan_kelimeler(alignment):
    """alignment: {characters, character_start_times_seconds, character_end_times_seconds}."""
    ch = alignment["characters"]
    st = alignment["character_start_times_seconds"]
    en = alignment["character_end_times_seconds"]
    kelimeler, cur, t0, t1, parantez = [], "", None, None, 0
    for c, a, b in zip(ch, st, en):
        if c == "[":
            parantez += 1
            continue
        if c == "]":
            parantez = max(0, parantez - 1)
            continue
        if parantez:
            continue
        if c.isspace():
            if cur.strip():
                kelimeler.append({"text": cur, "start": round(t0, 3), "end": round(t1, 3)})
            cur, t0 = "", None
            continue
        if t0 is None:
            t0 = a
        cur += c
        t1 = b
    if cur.strip():
        kelimeler.append({"text": cur, "start": round(t0, 3), "end": round(t1, 3)})
    # yalnızca noktalama olan parçaları öncekine ekle
    temiz = []
    for k in kelimeler:
        if not norm(k["text"]) and temiz:
            temiz[-1]["text"] += k["text"]
            temiz[-1]["end"] = k["end"]
        else:
            temiz.append(k)
    return temiz


def tahmini_kelimeler(metin, hiz=1.0):
    """Ses yokken (kredi harcamadan önizleme) yaklaşık zamanlar: hece sayısı + noktalama duraklaması."""
    t, out = 0.15, []
    for k in _etiketleri_at(metin).split():
        hece = max(1, sum(ch in UNLU for ch in k))
        if any(ch.isdigit() for ch in k):
            hece += 2
        sure = (0.11 + 0.125 * hece) / hiz
        out.append({"text": k, "start": round(t, 3), "end": round(t + sure, 3)})
        t += sure + 0.04 / hiz
        if k.endswith((".", "!", "?", "…")):
            t += 0.42 / hiz
        elif k.endswith((",", ";", ":")):
            t += 0.22 / hiz
    return out


def hiz_uygula(kelimeler, hiz):
    return [{"text": k["text"], "start": round(k["start"] / hiz, 3), "end": round(k["end"] / hiz, 3)} for k in kelimeler]


def senaryo_ozeti(metin):
    import hashlib
    return hashlib.sha256(" ".join(metin.split()).encode()).hexdigest()[:16]


def kaydet(yol, kelimeler, kaynak, senaryo=None):
    d = {"kaynak": kaynak, "words": kelimeler}
    if senaryo is not None:
        d["senaryo_ozeti"] = senaryo_ozeti(senaryo)
    json.dump(d, open(yol, "w", encoding="utf-8"), ensure_ascii=False, indent=0)


def ozet_oku(yol):
    try:
        return json.load(open(yol, encoding="utf-8")).get("senaryo_ozeti")
    except (OSError, ValueError):
        return None


def yukle(yol):
    d = json.load(open(yol, encoding="utf-8"))
    return d["words"], d.get("kaynak", "?")


def capa_bul(kelimeler, ifade, bas=0):
    """'ifade' ile başlayan ilk kelime dizisinin indeksini döndürür (bas'tan itibaren)."""
    hedef = [norm(x) for x in _etiketleri_at(ifade).split() if norm(x)]
    if not hedef:
        raise ValueError("Boş çapa ifadesi")
    nk = [norm(k["text"]) for k in kelimeler]
    for i in range(bas, len(nk)):
        if all(i + j < len(nk) and (nk[i + j] == h or (j == len(hedef) - 1 and nk[i + j].startswith(h)))
               for j, h in enumerate(hedef)):
            return i
    yakin = " ".join(k["text"] for k in kelimeler[bas:bas + 18])
    raise ValueError(f"Çapa bulunamadı: \"{ifade}\". Aramaya başlanan yerden sonraki kelimeler: {yakin} …")


def stt_kelimeleri_oku(veri):
    """ElevenLabs konuşmadan yazıya (Scribe) çıktısının farklı biçimlerinden kelime listesini çıkarır."""
    if isinstance(veri, dict):
        if "transcripts" in veri:
            out = []
            for tr in veri["transcripts"]:
                out += stt_kelimeleri_oku(tr)
            return out
        veri = veri.get("words") or veri.get("kelimeler") or []
    out = []
    for w in veri:
        if w.get("type", "word") != "word":
            continue
        metin = w.get("text") or w.get("word") or ""
        if metin.strip():
            out.append({"text": metin.strip(), "start": float(w["start"]), "end": float(w["end"])})
    return out


def stt_hizala(senaryo, stt):
    """Senaryodaki kelimeleri (yazımı korunarak) konuşmadan-yazıya zamanlarına hizalar.
    Eşleşmeyen kelimeler komşu zamanlar arasında harf sayısına göre dağıtılır."""
    kel = _etiketleri_at(senaryo).split()
    if not kel or not stt:
        raise ValueError("Senaryo ya da zaman damgaları boş.")
    a = [norm(k) for k in kel]
    b = [norm(w["text"]) for w in stt]
    zam = [None] * len(kel)
    for blok in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        for j in range(blok.size):
            w = stt[blok.b + j]
            zam[blok.a + j] = (w["start"], w["end"])
    eslesen = sum(z is not None for z in zam)
    i = 0
    while i < len(kel):
        if zam[i] is not None:
            i += 1
            continue
        j = i
        while j < len(kel) and zam[j] is None:
            j += 1
        bas = zam[i - 1][1] if i > 0 else (stt[0]["start"] if stt else 0.0)
        son = zam[j][0] if j < len(kel) else stt[-1]["end"]
        if son <= bas:
            son = bas + 0.25 * (j - i)
        agirlik = [max(1, len(kel[k])) for k in range(i, j)]
        top = sum(agirlik)
        t = bas
        for n, k in enumerate(range(i, j)):
            d = (son - bas) * agirlik[n] / top
            zam[k] = (t, t + d * .9)
            t += d
        i = j
    out = [{"text": k, "start": round(z[0], 3), "end": round(max(z[1], z[0] + .05), 3)} for k, z in zip(kel, zam)]
    return out, eslesen / len(kel)
