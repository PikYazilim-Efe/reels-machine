# Yeni stil eklemek

> Bir işletmenin logosu ve renkleriyle stil kurmak için önce `reels.py marka` komutuna bak (SKILL.md → Marka kiti); bu dosya elle stil yazmak içindir.

Bir stil tek bir JSON dosyasıdır. Aranma sırası: proje klasöründeki `stiller/`, kullanıcı klasörü (`~/.config/reels-machine/stiller/`), skill'in `stiller/` klasörü. Sahne türleri stilden bağımsızdır; stil yalnızca görünüşü belirler. En kolay yol mevcut bir stili kopyalayıp değiştirmek.

```json
{
 "ad": "Görünen ad",
 "aciklama": "Tek cümle: nasıl görünür?",
 "uygun": "hangi konulara yakışır",
 "renk": {
  "zemin": "#F6F5F1", "zemin2": "#ECEAE3",
  "metin": "#111111", "vurgu": "#2F5BFF", "vurgu2": "#FF4D2E",
  "soluk": "#8A8A86", "kart": "#FFFFFF", "kart_metin": "#111111",
  "golge": "#D9D6CC", "cizgi": "#111111"
 },
 "font": {
  "baslik": ["montserrat/Montserrat-VF.ttf", 900],
  "govde": ["montserrat/Montserrat-VF.ttf", 600],
  "altyazi": ["montserrat/Montserrat-VF.ttf", 800],
  "rakam": ["montserrat/Montserrat-VF.ttf", 900]
 },
 "buyuk_harf": false,
 "zemin": "duz",
 "kart": "cizgi",
 "parilti": false,
 "giris": "kay",
 "altyazi": {"boyut": 66, "renk": "#111111", "kontur": "#F6F5F1", "kontur_kalinlik": 0,
             "vurgu_modu": "kutu", "vurgu_renk": "#2F5BFF", "kutu_metin": "#FFFFFF", "pasif": "#9A9A96"},
 "muzik": "lofi",
 "logo": "/tam/yol/logo.png",
 "logo_yerleri": ["kapanis", "kapak", "filigran"]
}
```
`renk` içinde isteğe bağlı `iyi` (doğru/onay, varsayılan yeşil) ve `kotu` (yanlış, varsayılan kırmızı) renkleri de verilebilir. `logo` alanları isteğe bağlıdır.

| Alan | Seçenekler |
|---|---|
| `zemin` | `duz`, `gradyan` (zemin → zemin2), `isik` (köşelerde renkli ışık), `noktalar`, `kagit` (doku + üst çizgi), `film` (gren + kenar karartma), `karatahta` (tebeşir izleri + ahşap çerçeve; çerçeve rengi zemin2), `halftone` (ışınlar + noktalı baskı), `gunbatimi` (gökyüzü, çizgili güneş, `cizgi` renginde ızgara), `defter` (çizgili sayfa + kırmızı kenar), `aurora` (vurgu/vurgu2/zemin2 renginde ışık bulutları), `piksel` (ızgara + renkli pikseller), `luks` (ortadan ışık + `cizgi` renginde çift çerçeve), `cizgili` (geçiş + çapraz çizgi) |
| `kart` | `cizgi`, `brutal` (kalın çerçeve + keskin renkli gölge), `yumusak`, `cam`, `cerceve`, `tebesir` (el çizimi kenar), `yapiskan` (yapışkan not + bant), `piksel` (basamaklı köşe + keskin gölge), `bant` (haber alt bandı: solda vurgu şeridi) |
| `giris` | `pop` (büyüyerek), `kay` (aşağıdan kayarak) |
| `altyazi.vurgu_modu` | `renk`, `kutu` (kelimenin arkasında renkli kutu), `alt` (alt çizgi) |
| `font` | `fonts/` altındaki dosya yolu + değişken yazı tiplerinde ağırlık (100–900); sabit yazı tiplerinde `null` |
| `buyuk_harf` | Başlık ve rakamları Türkçe kurallarla büyük harfe çevirir. Yalnızca büyük harfli yazı tiplerinde (Bebas Neue gibi) **zorunlu**. |
| `muzik` | `lofi`, `enerjik`, `gerilim`, `yok` (ayar.json'da `"muzik": "stil"` olunca kullanılır) |

## Yeni yazı tipi eklerken
1. Yazı tipini lisansıyla (OFL/Apache) `fonts/<aile>/` altına koy.
2. Türkçe harfleri test et:
   ```bash
   python3 -c "from fontTools.ttLib import TTFont; cm=TTFont('fonts/aile/dosya.ttf').getBestCmap(); print([c for c in 'ĞÜŞİÖÇğüşıöç' if ord(c) not in cm] or 'tamam')"
   ```
   Eksik harf varsa kullanma.
3. `reels.py stiller --galeri galeri.jpg` ile yeni stilin önizlemesine bak, sonra örnek projede `reels.py qc` çalıştır.

## Bu açık sürümde olmayanlar
Markalara ait imza stiller ve maskot karakterler bu depoda yoktur. Kendi markan için stil üretip kendi kopyanda tutabilirsin.
