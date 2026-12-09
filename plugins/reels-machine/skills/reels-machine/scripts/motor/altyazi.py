"""Kelime kelime altyazı. Konuşulan kelime stile ya da ayar.json → "altyazi_modu"na göre vurgulanır."""
import math

from .ortak import ALTYAZI_Y, GUVENLI, ICERIK, rgba, hex2rgb

MAX_KELIME = 3
MODLAR = {
    "renk": "Konuşulan kelime vurgu renginde", "kutu": "Konuşulan kelime renkli kutu içinde",
    "alt": "Konuşulan kelimenin altı çizili", "buyut": "Konuşulan kelime büyür",
    "zipla": "Konuşulan kelime zıplar", "golge": "Konuşulan kelimenin arkasında renkli gölge",
    "cerceve": "Konuşulan kelime çerçeve içinde", "tek": "Tek seferde tek kelime, büyük",
    "bant": "Satır yarı saydam bir bant üstünde", "fosfor": "Konuşulan kelime fosforlu kalemle çizilir",
}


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
        cx = (ICERIK[0] + ICERIK[2]) / 2
        y = ALTYAZI_Y
        kontur = dict(stroke_width=self.kontur, stroke_fill=rgba(self.kontur_renk, 1) if self.kontur else None)
        aktifler = [k for k in pc if k["start"] <= t + .03 < max(k["end"], k["start"] + .18)]
        if self.mod == "tek":  # yalnızca şu an söylenen (ya da son söylenen) kelime
            soylenen = [k for k in pc if k["start"] <= t + .03]
            if not soylenen:
                return
            k = soylenen[-1]
            b = int(self.boyut * 1.45)
            f2 = self.st.F("altyazi", b)
            while b > 40 and f2.getlength(k["text"]) > self.max_w:
                b -= 4
                f2 = self.st.F("altyazi", b)
            kk = min(1, (t - k["start"]) / .12)
            renk = self.vurgu if k in aktifler else self.renk
            c.d.text((cx, y), k["text"], font=f2, fill=rgba(renk, 1), anchor="mm",
                     stroke_width=max(self.kontur, 4), stroke_fill=rgba(self.kontur_renk, 1))
            w = f2.getlength(k["text"])
            c.log.append((cx - w / 2, y - b * .6, cx + w / 2, y + b * .6, "altyazi"))
            return
        f, bosluk = self.f, self.f.getlength(" ") * 1.1
        buyuk = self.st.F("altyazi", int(self.boyut * 1.22)) if self.mod == "buyut" else None
        gen_k = lambda k: (buyuk if (buyuk and k in aktifler) else f).getlength(k["text"])
        gen = sum(gen_k(k) for k in pc) + bosluk * (len(pc) - 1)
        x = cx - gen / 2
        if self.mod == "bant":
            c.d.rounded_rectangle([ICERIK[0] - 10, y - self.boyut * .78, ICERIK[2] + 10, y + self.boyut * .74], radius=18,
                                  fill=rgba(self.st.r["kart"], .82))
        for k in pc:
            aktif = k in aktifler
            soylendi = k["start"] <= t + .03
            renk = self.renk if soylendi else self.pasif
            fk = buyuk if (buyuk and aktif) else f
            w = fk.getlength(k["text"])
            dy = 0
            if aktif:
                kk = (t - k["start"]) / max(.15, k["end"] - k["start"])
                if self.mod == "kutu":
                    c.d.rounded_rectangle([x - 14, y - self.boyut * .66, x + w + 14, y + self.boyut * .62], radius=14,
                                          fill=rgba(self.vurgu, 1))
                    renk = self.kutu_metin
                elif self.mod == "alt":
                    c.d.rectangle([x, y + self.boyut * .5, x + w, y + self.boyut * .5 + 8], fill=rgba(self.vurgu, 1))
                elif self.mod == "golge":
                    c.d.text((x + 9, y + 9), k["text"], font=fk, fill=rgba(self.vurgu, 1), anchor="lm",
                             stroke_width=max(3, self.kontur), stroke_fill=rgba(self.vurgu, 1))
                elif self.mod == "cerceve":
                    c.d.rounded_rectangle([x - 14, y - self.boyut * .66, x + w + 14, y + self.boyut * .62], radius=14,
                                          outline=rgba(self.vurgu, 1), width=5)
                elif self.mod == "fosfor":
                    g = (w + 16) * max(.3, min(1, kk * 1.6))
                    c.d.polygon([(x - 8, y - self.boyut * .28), (x - 8 + g + 10, y - self.boyut * .36),
                                 (x - 8 + g, y + self.boyut * .42), (x - 14, y + self.boyut * .48)],
                                fill=rgba(self.vurgu, .55))
                elif self.mod == "zipla":
                    dy = -int(20 * math.sin(math.pi * min(1, kk * 2.2)))
                    renk = self.vurgu
                else:  # renk, buyut, bant
                    renk = self.vurgu
            ozel = dict(stroke_width=0) if (aktif and self.mod == "kutu") else kontur  # kutu içinde kontur okunurluğu bozar
            c.d.text((x, y + dy), k["text"], font=fk, fill=rgba(renk, 1), anchor="lm", **ozel)
            x += w + bosluk
        c.log.append((cx - gen / 2, y - self.boyut * .6, cx + gen / 2, y + self.boyut * .6, "altyazi"))
