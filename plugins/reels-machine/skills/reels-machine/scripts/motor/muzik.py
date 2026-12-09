"""Telifsiz, kodla üretilen alt müzik (numpy). Ruh halleri: lofi, enerjik, gerilim, yok."""
import wave

import numpy as np

SR = 44100


def _nota(m):
    return 440 * 2 ** ((m - 69) / 12)


def uret(sure, cikti, ruh="lofi", pop_zamanlari=(), tohum=3):
    N = int(sure * SR) + SR
    out = np.zeros(N)
    rng = np.random.default_rng(tohum)

    def ekle(i0, sig):
        n = min(len(sig), N - i0)
        if n > 0 and i0 >= 0:
            out[i0:i0 + n] += sig[:n]

    if ruh == "yok":
        pass
    else:
        ayar = {
            "lofi": dict(bpm=92, akorlar=[[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]], kick=(0, 2), snare=(1, 3),
                         hat=2, arp=.10, pad=.035),
            "enerjik": dict(bpm=118, akorlar=[[60, 64, 67], [57, 60, 64], [53, 57, 60], [55, 59, 62]], kick=(0, 1, 2, 3),
                            snare=(1, 3), hat=4, arp=.09, pad=.03),
            "gerilim": dict(bpm=84, akorlar=[[45, 48, 52], [45, 48, 52], [46, 50, 53], [44, 47, 52]], kick=(0,), snare=(),
                            hat=0, arp=.07, pad=.05),
        }.get(ruh)
        if ayar is None:
            raise ValueError(f"Bilinmeyen müzik ruhu: {ruh} (lofi, enerjik, gerilim, yok)")
        vurus = 60 / ayar["bpm"]
        for bar in range(int(sure / (4 * vurus)) + 2):
            ak = ayar["akorlar"][bar % 4]
            for b8 in range(8):
                tt = (bar * 4 + b8 * .5) * vurus
                f = _nota(ak[(b8 * 2) % 3] + 12 if b8 % 2 else ak[b8 % 3])
                n = int(.42 * SR)
                x = np.arange(n) / SR
                sig = (2 * np.abs(2 * ((x * f) % 1) - 1) - 1) * np.exp(-x * 7) * ayar["arp"]
                ekle(int(tt * SR), sig)
            i0, n = int(bar * 4 * vurus * SR), int(4 * vurus * SR)
            x = np.arange(n) / SR
            pad = sum(np.sin(2 * np.pi * _nota(m - 12) * x) for m in ak) * ayar["pad"]
            ekle(i0, pad * np.minimum(1, x * 4) * np.minimum(1, (4 * vurus - x) * 4))
            if ruh == "gerilim":  # tik-tak
                for b in range(8):
                    i1 = int((bar * 4 + b * .5) * vurus * SR)
                    n2 = int(.03 * SR)
                    ekle(i1, rng.standard_normal(n2) * np.exp(-np.arange(n2) / SR * 120) * .05)
            for b in range(4):
                i1 = int((bar * 4 + b) * vurus * SR)
                if b in ayar["kick"]:
                    n2 = int(.25 * SR)
                    x = np.arange(n2) / SR
                    fr = 45 + 60 * np.exp(-x * 35)
                    ekle(i1, np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-x * 14) * .5)
                if b in ayar["snare"]:
                    n2 = int(.18 * SR)
                    x = np.arange(n2) / SR
                    ekle(i1, np.convolve(rng.standard_normal(n2), np.ones(6) / 6, "same") * np.exp(-x * 22) * .12)
                for h in range(ayar["hat"]):
                    i2 = int((bar * 4 + b + h / max(1, ayar["hat"])) * vurus * SR)
                    n2 = int(.05 * SR)
                    x = np.arange(n2) / SR
                    hh = rng.standard_normal(n2)
                    hh = hh - np.convolve(hh, np.ones(3) / 3, "same")
                    ekle(i2, hh * np.exp(-x * 80) * .05)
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
