"""Kelime kelime altyazı. Konuşulan kelime stile göre vurgulanır (renk, kutu ya da alt çizgi)."""
from .ortak import ALTYAZI_Y, GUVENLI, ICERIK, rgba, hex2rgb

MAX_KELIME = 3


class Altyazi:
    def __init__(self, stil, kelimeler):
        self.st = stil
        a = stil.alt
        self.boyut = a.get("boyut", 64)
        self.f = stil.F("altyazi", self.boyut)
        self.renk = hex2rgb(a["renk"])
        self.pasif = hex2rgb(a.get("pasif", a["renk"]))
        self.vurgu = hex2rgb(a["vurgu_renk"])
        self.kutu_metin = hex2rgb(a.get("kutu_metin", "#FFFFFF"))
        self.kontur = a.get("kontur_kalinlik", 0)
        self.kontur_renk = hex2rgb(a.get("kontur", "#000000"))
        self.mod = a.get("vurgu_modu", "renk")
        self.max_w = (ICERIK[2] - ICERIK[0]) - 20
        kelimeler = [dict(k, text=stil.temiz(k["text"], "altyazi")) for k in kelimeler]
        self.parcalar = self._parcala([k for k in kelimeler if k["text"]])

    def _parcala(self, kelimeler):
        parcalar, cur = [], []
        bosluk = self.f.getlength(" ")
        for k in kelimeler:
            yeni = cur + [k]
            gen = sum(self.f.getlength(x["text"]) for x in yeni) + bosluk * (len(yeni) - 1)
            if cur and (len(cur) >= MAX_KELIME or gen > self.max_w):
                parcalar.append(cur)
                cur = [k]
            else:
                cur = yeni
            if k["text"].endswith((".", ",", "?", "!", ":", ";", "…")):
                parcalar.append(cur)
                cur = []
        if cur:
            parcalar.append(cur)
        return parcalar

    def ciz(self, c, t):
        hedef = None
        for i, pc in enumerate(self.parcalar):
            if pc[0]["start"] <= t + .03:
                hedef = i
            else:
                break
        if hedef is None:
            return
        pc = self.parcalar[hedef]
        sonraki = self.parcalar[hedef + 1][0]["start"] if hedef + 1 < len(self.parcalar) else 1e9
        if t > pc[-1]["end"] + .5 and sonraki > t:
            return
        f, bosluk = self.f, self.f.getlength(" ") * 1.1
        gen = sum(f.getlength(k["text"]) for k in pc) + bosluk * (len(pc) - 1)
        cx = (ICERIK[0] + ICERIK[2]) / 2
        x = cx - gen / 2
        y = ALTYAZI_Y
        for k in pc:
            w = f.getlength(k["text"])
            aktif = k["start"] <= t + .03 < max(k["end"], k["start"] + .18)
            soylendi = k["start"] <= t + .03
            renk = self.renk if soylendi else self.pasif
            if aktif:
                if self.mod == "kutu":
                    c.d.rounded_rectangle([x - 14, y - self.boyut * .66, x + w + 14, y + self.boyut * .62], radius=14,
                                          fill=rgba(self.vurgu, 1))
                    renk = self.kutu_metin
                elif self.mod == "alt":
                    c.d.rectangle([x, y + self.boyut * .5, x + w, y + self.boyut * .5 + 8], fill=rgba(self.vurgu, 1))
                else:
                    renk = self.vurgu
            c.d.text((x, y), k["text"], font=f, fill=rgba(renk, 1), anchor="lm",
                     stroke_width=self.kontur, stroke_fill=rgba(self.kontur_renk, 1) if self.kontur else None)
            x += w + bosluk
        c.log.append((cx - gen / 2, y - self.boyut * .6, cx + gen / 2, y + self.boyut * .6, "altyazi"))
