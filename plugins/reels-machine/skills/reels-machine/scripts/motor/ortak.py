"""Ortak sabitler ve yardımcılar: boyutlar, güvenli alan, renk, easing, Türkçe harf işlemleri, yazı tipleri."""
import os
import re
import unicodedata

from PIL import ImageFont

W, H, FPS = 1080, 1920, 30
# Instagram/TikTok/Shorts arayüzlerinin kaplamadığı alan (yaklaşık)
GUVENLI = (70, 260, W - 130, 1500)          # x0, y0, x1, y1: hiçbir yazı bunun dışına taşmaz
ICERIK = (80, 300, W - 140, 1250)            # sahne içerikleri
ALTYAZI_Y = 1390                              # altyazı satırının merkezi

KOK = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FONT_DIR = os.path.join(KOK, "fonts")
STIL_DIR = os.path.join(KOK, "stiller")


def cl(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def p(t, a, b):
    return cl((t - a) / (b - a)) if b != a else float(t >= a)


def eo(x):  # ease-out cubic
    return 1 - (1 - x) ** 3


def eback(x, s=1.7):  # hafif taşan pop
    x -= 1
    return 1 + (s + 1) * x ** 3 + s * x ** 2


def hex2rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def rgba(c, a=1.0):
    if isinstance(c, str):
        c = hex2rgb(c)
    return (int(c[0]), int(c[1]), int(c[2]), int(255 * cl(a)))


# --- Türkçe harf işlemleri (str.upper() 'i' → 'I' yapar; Türkçede 'İ' olmalı) ---
def tr_upper(s):
    return s.replace("i", "İ").replace("ı", "I").upper()


def tr_lower(s):
    return s.replace("I", "ı").replace("İ", "i").lower()


def norm(s):
    """Eşleştirme için: Türkçe küçük harf, şapkasız, noktalama yok."""
    s = tr_lower(s)
    s = s.replace("â", "a").replace("î", "i").replace("û", "u")
    s = unicodedata.normalize("NFC", s)
    return re.sub(r"[^\w%]+", "", s)


_fc = {}


def font_yolu(yol):
    """Paket içi yazı tipi yolunu tam yola çevirir. Eski adları da tanır: 'Montserrat[wght].ttf' → 'Montserrat-VF.ttf'."""
    tam = os.path.join(FONT_DIR, yol)
    if not os.path.exists(tam) and "[" in yol:
        yeni = os.path.join(FONT_DIR, re.sub(r"\[[^\]]+\]\.ttf$", "-VF.ttf", yol))
        if os.path.exists(yeni):
            return yeni
    return tam


def font(spec, size):
    """spec: ["aile/dosya.ttf", agirlik] ya da "aile/dosya.ttf"."""
    if isinstance(spec, str):
        spec = [spec, None]
    yol, agirlik = spec[0], spec[1] if len(spec) > 1 else None
    k = (yol, agirlik, int(size))
    if k in _fc:
        return _fc[k]
    tam = font_yolu(yol)
    try:
        f = ImageFont.truetype(tam, int(size))
        if agirlik:
            try:
                f.set_variation_by_axes([agirlik])
            except Exception:
                pass
    except OSError:
        f = ImageFont.load_default(int(size)) if hasattr(ImageFont, "load_default") else ImageFont.load_default()
    _fc[k] = f
    return f


_cmap = {}
_EMOJI = re.compile("[\U0001F000-\U0001FAFF\U00002190-\U000021FF\U00002300-\U000027BF\U00002B00-\U00002BFF\uFE0F\u200D]")


def desteklenen(metin, spec):
    """Yazı tipinde olmayan karakterleri (emoji, ok, sembol) çıkarır; kutu (tofu) görünmesin."""
    if isinstance(spec, str):
        spec = [spec, None]
    yol = font_yolu(spec[0])
    if yol not in _cmap:
        try:
            from fontTools.ttLib import TTFont
            _cmap[yol] = set(TTFont(yol, lazy=True).getBestCmap())
        except Exception:
            _cmap[yol] = None
    cm = _cmap[yol]
    if cm is None:
        temiz = _EMOJI.sub("", metin)
    else:
        temiz = "".join(ch for ch in metin if ch.isspace() or ord(ch) in cm)
    return re.sub(r"\s{2,}", " ", temiz).strip()


def fit_size(f_spec, text, start, max_w, min_size=28):
    s = int(start)
    while s > min_size and font(f_spec, s).getlength(text) > max_w:
        s -= 4
    return s


def wrap(f, text, max_w):
    satirlar, s = [], ""
    for k in text.split():
        dene = (s + " " + k).strip()
        if f.getlength(dene) <= max_w or not s:
            s = dene
        else:
            satirlar.append(s)
            s = k
    if s:
        satirlar.append(s)
    return satirlar


# ---------------- ffmpeg ----------------
def ffmpeg_yolu():
    """Sistemdeki ffmpeg; yoksa imageio-ffmpeg paketinin getirdiği hazır ffmpeg (Homebrew gerekmez). Yoksa None."""
    import shutil
    yol = shutil.which("ffmpeg")
    if yol:
        return yol
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return None


def medya_bilgi(yol):
    """ffprobe'un JSON çıktısının sade hâli. ffprobe varsa onu, yoksa 'ffmpeg -i' çıktısını kullanır."""
    import json
    import shutil
    import subprocess
    if shutil.which("ffprobe"):
        out = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries",
                                       "format=duration:stream=codec_type,width,height", "-of", "json", yol])
        return json.loads(out)
    r = subprocess.run([ffmpeg_yolu(), "-hide_banner", "-i", yol], capture_output=True, text=True)
    m = re.search(r"Duration:\s*(\d+):(\d+):([\d.]+)", r.stderr)
    sure = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3)) if m else 0.0
    akislar = []
    for satir in r.stderr.splitlines():
        if "Stream #" in satir and "Video:" in satir:
            b = re.search(r"\b(\d{2,5})x(\d{2,5})\b", satir)
            akislar.append({"codec_type": "video", "width": int(b.group(1)) if b else 0,
                            "height": int(b.group(2)) if b else 0})
        elif "Stream #" in satir and "Audio:" in satir:
            akislar.append({"codec_type": "audio"})
    return {"format": {"duration": sure}, "streams": akislar}


def ffmpeg_yetenek():
    """Gereken kodlayıcı ve filtreler bu ffmpeg'de var mı? Eksiklerin listesini döndürür."""
    import subprocess
    e = ffmpeg_yolu()
    if not e:
        return ["ffmpeg"]
    kod = subprocess.run([e, "-hide_banner", "-encoders"], capture_output=True, text=True).stdout
    fil = subprocess.run([e, "-hide_banner", "-filters"], capture_output=True, text=True).stdout
    eksik = [x for x in ("libx264", "aac") if f" {x} " not in kod]
    eksik += [x for x in ("loudnorm", "sidechaincompress", "alimiter", "atempo", "amix") if f" {x} " not in fil]
    return eksik
