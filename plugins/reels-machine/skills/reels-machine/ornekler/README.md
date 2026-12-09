# Örnek projeler

Her klasör eksiksiz bir proje: `senaryo.txt` (seslendirilecek metin), `plan.json` (sahneler), `ayar.json` (stil ve ses).

Kredisiz önizleme:
```bash
python3 scripts/reels.py ornek kahve-hatalari ~/reels/kahve
python3 scripts/reels.py tahmini ~/reels/kahve
python3 scripts/reels.py onizle ~/reels/kahve          # cikti/onizleme.jpg
python3 scripts/reels.py onizle ~/reels/kahve --stil pastel
```

Gerçek video: En kolayı Claude'a "bu örneği seslendir ve videoyu üret" demek (ElevenLabs bağlayıcısı bağlıysa Claude maliyeti gösterip onayını alır). Terminal yolunda `ayar.json → ses.voice_id` alanına kendi ElevenLabs ses ID'ni yaz, sonra
```bash
python3 scripts/reels.py seslendir ~/reels/kahve          # maliyet tahmini
python3 scripts/reels.py seslendir ~/reels/kahve --onay   # seslendirir
python3 scripts/reels.py uret ~/reels/kahve               # cikti/reels.mp4
```

| Örnek | Stil | Sahne türleri |
|---|---|---|
| `dolandiricilik-uyarisi` | neon | baslik, rakam, uyari, sohbet, liste, kapanis |
| `kahve-hatalari` | brutal | baslik, rakam, uyari, madde, karsilastirma, kapanis |
| `yapay-zeka-tarihi` | gazete | baslik, zaman_cizelgesi, soru, kapanis |
| `kafe-kampanya` | parti | kinetik, baslik, fiyat, takvim, kapanis |
| `ingilizce-kelimeler` | karatahta | kinetik, sira, soru, kapanis |
| `emlak-ilan` | kurumsal | baslik, rakam, karsilastirma, takvim, kapanis |
| `uzay-mitleri` | uzay | kinetik, mit_gercek, baslik, liste, kapanis |
| `yazilim-paketleri` | blueprint | kinetik, vs, rakam, metin, kapanis |
| `aylik-rapor` | aurora | kinetik, grafik (halka, ilerleme, piktogram), baslik, kapanis |
| `otel-erken-rezervasyon` | okyanus | kinetik, baslik, fiyat, takvim, liste, kapanis |

İşletme örneklerindeki adlar (Örnek Kafe, Örnek Otel, Örnek ilan) kurgudur; fiyatları, tarihleri ve verileri kendi gerçek bilginle değiştir. `aylik-rapor` grafiklerindeki sayılar örnek veridir. `uzay-mitleri` NASA kaynaklıdır.

Hızlı kopyalama: `python3 scripts/reels.py ornek` örnekleri listeler, `python3 scripts/reels.py ornek kafe-kampanya ~/reels/kafe` kopyalar.
