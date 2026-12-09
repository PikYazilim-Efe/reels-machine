"""Telifsiz, kodla üretilen alt müzik (numpy). Her parça her seferinde aynı çıkar (sabit tohum).

Ruh halleri: RUHLAR sözlüğünde. Her biri bir tempo, dört akorluk bir döngü, davul deseni (16'lık vuruşlar)
ve enstrüman seçiminden oluşur. Seslendirmenin altında kalacak şekilde sade tutulur.
"""
import wave

import numpy as np

SR = 44100

RUHLAR = {
    "lofi": "Sakin, yumuşak davul, sıcak akorlar (varsayılan)",
    "enerjik": "Hızlı, dört vuruş davul, parlak",
    "gerilim": "Yavaş, minör, tik-tak; gizem ve uyarı",
    "duygusal": "Yavaş piyano ve yaylılar, davulsuz",
    "kurumsal": "Orta tempo, temiz ve iyimser",
    "eglenceli": "Zıplayan ritim, el çırpma, neşeli",
    "ambient": "Davulsuz, uzun yumuşak katmanlar, çan sesleri",
    "hiphop": "Boom-bap davul, kalın bas, sallanan ritim",
    "elektronik": "House: her vuruşta davul, açık hi-hat, bas",
    "sinematik": "Derin vuruşlar, yaylılar, tekrar eden motif",
    "yok": "Müzik yok (yalnızca sahne geçiş sesleri)",
}

# Akorlar: MIDI nota üçlüleri. Davul ve enstrüman konumları 16'lık vuruş (0–15) olarak.
_MAJOR = [[60, 64, 67], [55, 59, 62], [57, 60, 64], [53, 57, 60]]          # C G Am F
_MINOR = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]          # Am F C G
AYARLAR = {
    "lofi": dict(bpm=92, akor=_MINOR, kick=[0, 8], snare=[4, 12], hat=[0, 2, 4, 6, 8, 10, 12, 14], enst="ucgen",
                 arp=[0, 2, 4, 6, 8, 10, 12, 14], arp_sev=.10, pad=.035, swing=.10),
    "enerjik": dict(bpm=118, akor=_MAJOR, kick=[0, 4, 8, 12], snare=[4, 12], hat=list(range(0, 16, 2)) + [3, 11],
                    enst="ucgen", arp=[0, 2, 4, 6, 8, 10, 12, 14], arp_sev=.09, pad=.03),
    "gerilim": dict(bpm=84, akor=[[45, 48, 52], [45, 48, 52], [46, 50, 53], [44, 47, 52]], kick=[0], enst="ucgen",
                    arp=[0, 2, 4, 6, 8, 10, 12, 14], arp_sev=.07, pad=.05, tik=True),
    "duygusal": dict(bpm=72, akor=_MINOR, enst="piyano", arp=[0, 4, 8, 12], arp_sev=.16, pad=.045, pad_tip="yayli"),
    "kurumsal": dict(bpm=108, akor=_MAJOR, kick=[0, 8], clap=[4, 12], hat=list(range(0, 16, 2)), hat_sev=.6,
                     enst="pluck", arp=list(range(0, 16, 2)), arp_sev=.11, pad=.025, bas=[0, 6, 8, 14]),
    "eglenceli": dict(bpm=124, akor=[[53, 57, 60], [60, 64, 67], [55, 59, 62], [60, 64, 67]], kick=[0, 6, 8],
                      clap=[4, 12], hat=list(range(16)), hat_sev=.5, enst="pluck", arp=[0, 3, 6, 8, 10, 13],
                      arp_sev=.12, pad=.02, bas=[0, 3, 8, 11], swing=.06),
    "ambient": dict(bpm=60, akor=[[52, 59, 64], [48, 55, 64], [45, 52, 60], [50, 57, 62]], enst="zil", arp=[0, 10],
                    arp_sev=.08, pad=.06, pad_tip="yayli"),
    "hiphop": dict(bpm=88, akor=_MINOR, kick=[0, 7, 10], snare=[4, 12], hat=list(range(0, 16, 2)), enst="piyano",
                   arp=[0, 6], arp_sev=.12, pad=.02, bas808=[0, 7, 10], swing=.18),
    "elektronik": dict(bpm=122, akor=_MINOR, kick=[0, 4, 8, 12], clap=[4, 12], hat=[2, 6, 10, 14], hat_acik=True,
                       enst="pluck", arp=[2, 6, 10, 14], arp_sev=.11, pad=.02, bas=[2, 6, 10, 14]),
    "sinematik": dict(bpm=70, akor=[[45, 52, 57], [41, 48, 53], [48, 55, 60], [43, 50, 55]], boom=[0, 10],
                      enst="ucgen", arp=list(range(0, 16, 2)), arp_sev=.06, pad=.07, pad_tip="yayli"),
}


def _nota(m):
    return 440 * 2 ** ((m - 69) / 12)


def _enstruman(tip, f, n):
    x = np.arange(n) / SR
    if tip == "piyano":
        return (np.sin(2 * np.pi * f * x) + .45 * np.sin(4 * np.pi * f * x) * np.exp(-x * 4)
                + .2 * np.sin(6 * np.pi * f * x) * np.exp(-x * 7)) * np.exp(-x * 2.6) * np.minimum(1, x * 400)
    if tip == "pluck":
        return sum(np.sin(2 * np.pi * h * f * x) / h * np.exp(-x * (5 + h * 3)) for h in range(1, 7)) \
            * np.minimum(1, x * 600)
    if tip == "zil":
        return sum(a * np.sin(2 * np.pi * f * r * x) * np.exp(-x * d)
                   for r, a, d in ((1, 1, 1.2), (2.76, .5, 2.2), (5.4, .25, 3.5)))
    return (2 * np.abs(2 * ((x * f) % 1) - 1) - 1) * np.exp(-x * 7)       # üçgen dalga


def _pad(tip, akor, n):
    x = np.arange(n) / SR
    if tip == "yayli":  # hafif akortsuz testere dalgalar, yavaş açılış
        sig = sum(sum(np.sin(2 * np.pi * _nota(m - 12) * d * h * x) / h for h in range(1, 7))
                  for m in akor for d in (.997, 1.003))
        zarf = np.minimum(1, x * 1.2) * np.minimum(1, (n / SR - x) * 3)
        return sig * zarf * .35
    return sum(np.sin(2 * np.pi * _nota(m - 12) * x) for m in akor) * np.minimum(1, x * 4) * np.minimum(1, (n / SR - x) * 4)


def uret(sure, cikti, ruh="lofi", pop_zamanlari=(), tohum=3):
    N = int(sure * SR) + SR
    out = np.zeros(N)
    rng = np.random.default_rng(tohum)

    def ekle(i0, sig):
        n = min(len(sig), N - i0)
        if n > 0 and i0 >= 0:
            out[i0:i0 + n] += sig[:n]

    def gurultu(n, kes=80, yumusat=0):
        g = rng.standard_normal(n)
        if yumusat:
            g = np.convolve(g, np.ones(yumusat) / yumusat, "same")
        else:
            g = g - np.convolve(g, np.ones(3) / 3, "same")
        return g * np.exp(-np.arange(n) / SR * kes)

    if ruh not in RUHLAR:
        raise ValueError(f"Bilinmeyen müzik: {ruh}. Seçenekler: {', '.join(RUHLAR)}")
    if ruh != "yok":
        a = AYARLAR[ruh]
        on6 = 60 / a["bpm"] / 4                       # bir 16'lık vuruşun süresi
        swing = a.get("swing", 0)
        zaman = lambda bar, k: (bar * 16 + k + (swing if k % 2 else 0)) * on6
        for bar in range(int(sure / (16 * on6)) + 2):
            ak = a["akor"][bar % 4]
            i_bar, n_bar = int(bar * 16 * on6 * SR), int(16 * on6 * SR)
            if a.get("pad"):
                ekle(i_bar, _pad(a.get("pad_tip", "sin"), ak, n_bar) * a["pad"])
            for j, k in enumerate(a.get("arp", [])):
                m = ak[j % 3] + (12 if (j // 3) % 2 else 0)
                n = int((1.6 if a["enst"] in ("piyano", "zil") else .42) * SR)
                ekle(int(zaman(bar, k) * SR), _enstruman(a["enst"], _nota(m), n) * a["arp_sev"])
            for k in a.get("bas", []):                 # kısa bas
                n = int(on6 * 1.8 * SR)
                x = np.arange(n) / SR
                f = _nota(ak[0] - 24)
                ekle(int(zaman(bar, k) * SR), (np.sin(2 * np.pi * f * x) + .3 * np.sin(4 * np.pi * f * x))
                     * np.exp(-x * 6) * np.minimum(1, x * 300) * .22)
            for k in a.get("bas808", []):              # uzun, kayan 808 bas
                n = int(.7 * SR)
                x = np.arange(n) / SR
                fr = _nota(ak[0] - 24) * (1 + .5 * np.exp(-x * 30))
                ekle(int(zaman(bar, k) * SR), np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-x * 3) * .35)
            for k in a.get("kick", []):
                n = int(.25 * SR)
                x = np.arange(n) / SR
                fr = 45 + 60 * np.exp(-x * 35)
                ekle(int(zaman(bar, k) * SR), np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-x * 14) * .5)
            for k in a.get("boom", []):                # sinematik derin vuruş
                n = int(1.4 * SR)
                x = np.arange(n) / SR
                fr = 38 + 40 * np.exp(-x * 12)
                ekle(int(zaman(bar, k) * SR), (np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-x * 2.5) * .7
                                               + gurultu(n, 9, 40) * .08))
            for k in a.get("snare", []):
                ekle(int(zaman(bar, k) * SR), gurultu(int(.18 * SR), 22, 6) * .12)
            for k in a.get("clap", []):
                for d in (0, .011, .023):
                    ekle(int((zaman(bar, k) + d) * SR), gurultu(int(.09 * SR), 45) * .09)
            for k in a.get("hat", []):
                acik = a.get("hat_acik")
                ekle(int(zaman(bar, k) * SR), gurultu(int((.16 if acik else .05) * SR), 18 if acik else 80)
                     * .05 * a.get("hat_sev", 1))
            if a.get("tik"):                           # gerilim: tik-tak
                for k in range(0, 16, 2):
                    ekle(int(zaman(bar, k) * SR), gurultu(int(.03 * SR), 120, 1) * .05)
    for pt in pop_zamanlari:  # sahne geçişlerinde hafif "pop"
        n = int(.12 * SR)
        x = np.arange(n) / SR
        fr = 900 * np.exp(-x * 25) + 300
        ekle(int(pt * SR), np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-x * 30) * .3)
    out = out[:int(sure * SR)]
    if len(out) > SR:
        fade = int(.8 * SR)
        out[-fade:] *= np.linspace(1, 0, fade)
    tepe = np.max(np.abs(out)) or 1
    out = out / tepe * .9
    with wave.open(cikti, "w") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.stack([out, out], 1) * 32767).astype(np.int16).tobytes())
    return cikti
