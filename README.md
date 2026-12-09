<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/logo/logo-koyu.svg">
    <img src="assets/logo/logo.svg" alt="reels machine" width="440">
  </picture>
</p>

<p align="center"><b>🇹🇷 Türkçe</b> · <a href="README.en.md">🇬🇧 English</a></p>

<h3 align="center">Konuyu yaz, bitmiş Reels'i al.</h3>

<p align="center">
  Araştırma, senaryo, seslendirme, kelime kelime altyazı, müzik, kapak ve kalite kontrol.<br>
  Hepsi Claude'un içinde, tek sohbette. Instagram Reels, TikTok ve YouTube Shorts için 1080×1920 MP4.
</p>

<p align="center">
  <a href="https://github.com/PikYazilim-Efe/reels-machine/releases/latest"><img alt="Sürüm" src="https://img.shields.io/badge/s%C3%BCr%C3%BCm-1.3.0-FF5A1F?style=flat-square"></a>
  <a href="LICENSE"><img alt="Lisans" src="https://img.shields.io/badge/lisans-MIT-111111?style=flat-square"></a>
  <img alt="Claude Skill" src="https://img.shields.io/badge/Claude-Skill%20%26%20Plugin-111111?style=flat-square">
  <a href="README.md"><img alt="Türkçe" src="https://img.shields.io/badge/dil-T%C3%BCrk%C3%A7e-FFD43B?style=flat-square"></a>
  <a href="README.en.md"><img alt="English" src="https://img.shields.io/badge/language-English-4A90E2?style=flat-square"></a>
  <img alt="Telifsiz müzik" src="https://img.shields.io/badge/m%C3%BCzik-telifsiz-F8AE8F?style=flat-square">
</p>

<p align="center">
  <a href="#-kurulum">Kurulum</a> ·
  <a href="#-kullanım">Kullanım</a> ·
  <a href="#-stiller">Stiller</a> ·
  <a href="#%EF%B8%8F-seçenekler">Seçenekler</a> ·
  <a href="#-sık-sorulanlar">SSS</a> ·
  <a href="#-ekip">Ekip</a>
</p>

<p align="center">
  <img src="assets/demo.gif" alt="reels-machine demo: Lüks, Brutal, Neon, Piksel, Kara tahta, Gazete ve Parti stilleri" width="320">
  <br><sub>Aynı motor, yedi farklı stil. Her stilin kendi sahne geçişi var. (GIF sessizdir; videolar seslendirmeli ve müziklidir.)</sub>
</p>

---

## ✨ Tek cümleyle başla

> **Sen:** Deepfake dolandırıcılığı hakkında 30 saniyelik Reels yap, lüks stil.
>
> **Claude:** Konuyu araştırdım, 2024'teki Hong Kong vakasını kullanacağım. Senaryo ve sahne planı aşağıda. Seslendirme 376 kredi tutar, onaylıyor musun?
>
> **Sen:** Tamam.
>
> **Claude:** Hazır: `reels.mp4` (31 sn), `kapak.jpg` ve paylaşıma hazır açıklama. Kalite kontrolünden geçti.

Her kritik adımda onayın alınır. Önce kredisiz önizleme görürsün; seslendirme yalnızca sen onaylayınca yapılır.

## 🧩 Neler yapar?

<table>
<tr>
<td width="33%" valign="top">

**🎬 Konudan videoya**<br>
Araştırır, kanca ile başlayan senaryoyu yazar, sahneleri planlar, seslendirir ve videoyu üretir.

</td>
<td width="33%" valign="top">

**🎨 20 stil, 25 sahne**<br>
Lüks, Neon, Brutal, Gazete, Piksel, Kara tahta… Geri sayım, VS kapışması, mit/gerçek damgası, fiyat etiketi, 10 çeşit grafik.

</td>
<td width="33%" valign="top">

**🎥 Sinematik hareket**<br>
İçerik ekranı doldurur, kamera yavaşça yaklaşır, zeminde ışık dolaşır, her stil kendi geçişiyle sahne değiştirir.

</td>
</tr>
<tr>
<td valign="top">

**💬 Kelime kelime altyazı**<br>
Her kelime söylendiği anda yanar. 10 altyazı modu var; Türkçe büyük/küçük harf kuralları doğru uygulanır.

</td>
<td valign="top">

**🎙️ Senin ElevenLabs hesabın**<br>
Bağlayıcıyla anahtar kopyalamadan çalışır. Maliyet önce gösterilir, aynı metin iki kez ücretlendirilmez.

</td>
<td valign="top">

**✅ Platform kurallarını bilir**<br>
20 noktalı kalite kontrolü: arayüzün kapladığı alanlar, okunurluk, konuşma hızı, hashtag sayısı, ses seviyesi (-14 LUFS).

</td>
</tr>
<tr>
<td valign="top">

**🏷️ Marka kiti**<br>
Logonu ver; renkler logodan çıkarılır, sana özel stil kurulur, logon her videoda olur.

</td>
<td valign="top">

**📅 Seriler ve toplu üretim**<br>
"Pazartesi İpucu #1, #2, #3…" formatını bir kez kur, haftanın bütün videolarını tek onayla üret.

</td>
<td valign="top">

**✂️ Kendi videona altyazı** <sup>deneysel</sup><br>
Kameraya konuştuğun videoya altyazı ekler, sessizlikleri ve "ıı, eee"leri keser.

</td>
</tr>
</table>

## ⚙️ Nasıl çalışır?

```mermaid
flowchart LR
    A([Konu]) --> B[Araştırma<br>ve senaryo]
    B -->|onay| C[Kredisiz<br>önizleme]
    C -->|maliyet + onay| D[ElevenLabs<br>seslendirme]
    D --> E[Render ve<br>kalite kontrol]
    E --> F([MP4 + kapak<br>+ açıklama])
```

Her video bir proje klasörüdür; istediğin an stil değiştirip yeniden üretebilirsin. Ses tekrar üretilmez.

```
benim-videom/
├── senaryo.txt      seslendirilecek metin
├── plan.json        sahneler: hangi kelimede hangi görsel
├── ayar.json        stil, ses, hız, müzik, altyazı modu
└── cikti/           reels.mp4 · kapak.jpg · onizleme.jpg · aciklama.txt
```

## 🚀 Kurulum

**Gerekenler:** kod çalıştırabilen bir Claude ortamı (Claude Code ya da kod çalıştırma açık Claude uygulaması) ve bir ElevenLabs hesabı (ücretsiz plan da olur). Bilgisayarda Python 3.9+ yeter; ffmpeg'i ayrıca kurman gerekmez.

<details open>
<summary><b>A) Claude Code: tek komut (önerilen)</b></summary>

```
/plugin install reels-machine --marketplace PikYazilim-Efe/reels-machine
```
Daha eski Claude Code sürümlerinde iki adım:
```
/plugin marketplace add PikYazilim-Efe/reels-machine
/plugin install reels-machine@pik-yazilim
```
Sonra "bu konuyu Reels yap" demen yeter ya da komutla başlat: `/reels-machine:reels-machine stiller`. İlk kullanımda Claude ortamı kontrol eder, eksik Python paketlerini senin onayınla kurar. Güncellemek için: `/plugin marketplace update pik-yazilim`.
</details>

<details>
<summary><b>B) Claude uygulaması (web, masaüstü, mobil)</b></summary>

1. [Releases](https://github.com/PikYazilim-Efe/reels-machine/releases/latest) sayfasından `reels-machine.skill` dosyasını indir.
2. Claude'da **Customize > Skills** bölümünden yükle. Ayarlarda kod çalıştırma (dosya oluşturma) açık olmalı.
3. ElevenLabs bağlayıcısını bağla (aşağıda). Video sana dosya olarak gelir.
</details>

<details>
<summary><b>C) Elle kurulum</b></summary>

```bash
git clone https://github.com/PikYazilim-Efe/reels-machine.git
mkdir -p ~/.claude/skills && cp -R reels-machine/plugins/reels-machine/skills/reels-machine ~/.claude/skills/
python3 -m pip install --user -r ~/.claude/skills/reels-machine/requirements.txt
python3 ~/.claude/skills/reels-machine/scripts/reels.py kontrol
```
</details>

### ElevenLabs'i bağla

**1. Claude'a bağla (en kolayı).** Claude'da **Ayarlar → Bağlayıcılar**'dan ElevenLabs'i bağla. Claude sesleri listeler, kaç kredi tutacağını gösterir, onay verince seslendirir ve kelime zamanlarını alır. Anahtar kopyalamaya gerek yok.

**2. API anahtarı (terminal / Claude Code).** Anahtarını sohbete yazma; kendi terminalinde ayarla:
```bash
export ELEVENLABS_API_KEY=buraya_anahtarin      # ya da proje klasörüne .env dosyası:
cp .env.ornek benim-videom/.env                  # içine ELEVENLABS_API_KEY=... yaz
```
Skill anahtarı yalnızca bu yollardan okur; ekrana yazmaz, dosyalara kopyalamaz.

**Kendi sesinle:** Senaryoyu kendin okuyup ses dosyasını verirsen, kelime zamanları çıkarılır ve video senin sesinle üretilir.

**Maliyet:** 40 saniyelik bir Reels yaklaşık 500–700 karakterdir. Claude üretmeden önce maliyeti gösterir ve onayını bekler.

## 💡 Kullanım

```
/reels-machine neon deepfake dolandırıcılığı
/reels-machine luxury yılbaşı koleksiyonu        ← İngilizce stil adı da olur
/reels-machine kara tahta İngilizcede en çok karıştırılan 5 kelime
/reels-machine stiller                           ← 20 stilin galerisi
```
Komut adı kuruluma göre değişir: elle kurulumda `/reels-machine`, eklentide `/reels-machine:reels-machine`. Claude uygulamasında `/reels` yazınca listede çıkar. Komutsuz da olur: "Telefon dolandırıcılığı hakkında 40 sn'lik Reels yap, neon stil." ya da "Aynı videoyu pastel stilde de çıkar."

Hazır 10 örnek (kafe kampanyası, emlak ilanı, otel erken rezervasyon, İngilizce kelimeler, aylık rapor…): [`ornekler/`](plugins/reels-machine/skills/reels-machine/ornekler/README.md). Kopyala, kendi bilginle değiştir.

<details>
<summary><b>Terminalden elle kullanım</b></summary>

```bash
R=~/.claude/skills/reels-machine/scripts/reels.py
python3 $R stiller --galeri galeri.jpg     # stilleri gör
python3 $R sesler --ara turkish            # hesabındaki sesler (anahtar yolu)
python3 $R yeni ~/reels/ilk --stil neon    # proje iskeleti
python3 $R tahmini ~/reels/ilk && python3 $R onizle ~/reels/ilk   # kredisiz önizleme
python3 $R seslendir ~/reels/ilk           # maliyet tahmini
python3 $R seslendir ~/reels/ilk --onay    # seslendir
python3 $R ses-al ~/reels/ilk --ses ses.mp3 --stt kelime_zamanlari.json   # hazır ses için
python3 $R uret ~/reels/ilk                # video + kapak + kalite kontrol
```
</details>

## 🎨 Stiller

![Stil galerisi](assets/stil-galerisi.jpg)

Stil değiştirmek ücretsizdir: video yeniden çizilir, ses aynı kalır. Her stilin Türkçe ve İngilizce adı var.

<details>
<summary><b>20 stilin hepsi ve neye yakıştıkları</b></summary>

| Stil | Görünüm | Yakışır |
|---|---|---|
| `minimal` | Kırık beyaz zemin, büyük siyah başlık, mavi vurgu | eğitim, ipucu, iş dünyası |
| `neon` | Gece mavisi, parıltılı pembe-camgöbeği yazılar | teknoloji, yapay zekâ, oyun |
| `brutal` · Brutalist | Kâğıt zemin, kalın çerçeveli kartlar, keskin gölgeler | butik, kafe, liste videoları |
| `gazete` · Newspaper | Eski kâğıt, serif manşet, kırmızı vurgu | hikâye, tarih, belgesel |
| `pastel` | Pembe-mavi geçiş, yuvarlak kartlar | kafe, pastane, güzellik |
| `sinema` · Cinema | Siyah, film greni, dev ince başlıklar | geri sayım, gizem, dramatik |
| `kurumsal` · Corporate | Açık zemin, lacivert yazı, yumuşak kartlar | B2B, emlak, hukuk, klinik |
| `karatahta` · Chalkboard | Yeşil tahta, tebeşir el yazısı, ahşap çerçeve | eğitim, kurs, dil öğrenme |
| `cizgiroman` · Comic | Sarı ışınlı zemin, noktalı baskı, kalın paneller | eğlence, çocuk, yemek |
| `retro` · Retro 80s | Mor gökyüzü, çizgili gün batımı, neon ızgara | müzik, oyun, nostalji |
| `defter` · Notebook | Çizgili sayfa, mavi el yazısı, yapışkan notlar | ipucu, tarif, öğrenci |
| `aurora` | Koyu zemin, yumuşak renkli ışık bulutları | uygulama, yapay zekâ, lansman |
| `piksel` · Pixel | Izgara zemin, 8-bit yazı, basamaklı kartlar | oyun, e-spor, yazılım |
| `luks` · Luxury | Siyah zemin, altın çerçeve, serif başlıklar | kuyumcu, otel, butik |
| `haber` · News | Lacivert zemin, kırmızı bantlar | gündem, duyuru, uyarı |
| `uzay` · Space | Yıldızlı gökyüzü, mor bulutsu, ışıklı kartlar | bilim, astronomi |
| `parti` · Party | Mor zemin, konfeti, düşen başlıklar | kampanya, açılış, çekiliş |
| `blueprint` · Teknik çizim | Mavi teknik çizim kâğıdı, beyaz ızgara | mühendislik, mimarlık |
| `okyanus` · Ocean | Turkuaz–lacivert geçiş, katmanlı dalgalar | turizm, otel, spa |
| `sehir` · City Lights | Gece şehri ışıkları, ışıklı kartlar | gece hayatı, restoran, etkinlik |

Kendi stilini eklemek: [`stiller/STIL_EKLE.md`](plugins/reels-machine/skills/reels-machine/stiller/STIL_EKLE.md).
</details>

### Stile özel geçişler

<details>
<summary><b>Brutal itme · Piksel blok · Neon glitch · Gazete sayfa · Kara tahta silgi · Pastel yakınlaşma</b></summary>

![Geçiş örnekleri](assets/gecisler.jpg)
</details>

## 🎛️ Seçenekler

Stilin hazır seçimlerini `ayar.json`'da tek satırla değiştirebilirsin ya da Claude'a "altyazı tek kelime olsun, müzik sinematik olsun" demen yeter. Hepsini görmek için: `reels.py secenekler`.

| Ayar | Sayı | Seçenekler |
|---|---|---|
| `animasyon` | 10 | `pop` · `kay` · `dus` · `sol` · `sag` · `buyu` · `kucul` · `don` · `silme` · `bulanik` |
| `altyazi_modu` | 10 | `renk` · `kutu` · `alt` · `buyut` · `zipla` · `golge` · `cerceve` · `tek` · `bant` · `fosfor` |
| `muzik` | 10 + yok | `lofi` · `enerjik` · `gerilim` · `duygusal` · `kurumsal` · `eglenceli` · `ambient` · `hiphop` · `elektronik` · `sinematik`. Kodla üretilir, telifsizdir. |
| `logo_yerleri` | 10 | `kapanis` · `kapak` · `filigran` · `filigran_orta` · `filigran_sag` · `filigran_alt` · `ilk_sahne` · `son` · `gecis` · `damga` |
| `sinematik` | açık / kapalı | Varsayılan açık: ekranı dolduran içerik, yavaş kamera, dolaşan ışık, stile özel geçiş, gren ve vinyet. `false` ile düz görünüm. |
| grafik `tur` | 10 | `sutun` · `yatay` · `cizgi` · `alan` · `pasta` · `halka` · `lolipop` · `yigin` · `ilerleme` · `piktogram` |

Görsel kimlik tarafında 20 zemin deseni, 10 kart tasarımı ve Türkçe harfleri tam destekleyen 21 açık lisanslı yazı tipi ailesi var.

## 🧱 Sahne türleri

![25 sahne türü](assets/sahne-vitrini.jpg)

<details>
<summary><b>25 sahne türünün listesi (Türkçe / İngilizce adlarıyla)</b></summary>

| Tür (TR / EN) | Ne için |
|---|---|
| `baslik` / `title`, `metin` / `text`, `alinti` / `quote` | Kanca, açıklama, söz |
| `rakam` / `number` | Sıfırdan sayarak artan sayı ("%73") |
| `madde` / `item`, `liste` / `list` | "1 numara…", tek tek eklenen maddeler |
| `karsilastirma` / `compare` | ✗ yanlış / ✓ doğru iki sütun |
| `grafik` / `chart` | 10 çeşit grafik, büyüyerek çizilir |
| `zaman_cizelgesi` / `timeline` | Tarihçe ya da adım adım süreç |
| `soru` / `quiz` | Test sorusu: seçenekler, 3-2-1 geri sayım, doğru cevap |
| `sohbet` / `chat` | Markasız mesajlaşma ekranı ("yazıyor…" balonu dahil) |
| `telefon` / `phone` | Markasız telefon: kendi ekran görüntün ya da beliren bildirimler |
| `once_sonra` / `before_after` | İki fotoğraf arasında kaydırmalı geçiş |
| `kod` / `code` | Kodun daktiloyla yazılması, satır vurgusu |
| `uyari` / `warning`, `resim` / `image`, `kapanis` / `outro` | Dikkat işareti, kendi fotoğrafın, çağrı butonu |
| `kinetik` / `kinetic` | Kelimeler söylendiği anda ekrana çarpar |
| `sira` / `ranking` | "En iyi 5" geri sayımı, 1 numara en sona kalır |
| `mit_gercek` / `myth_fact` | Yaygın inanış, "YANLIŞ" damgası, sonra gerçek |
| `yuzde` / `percent` | Dolan yüzde halkası |
| `yorum` / `comment` | Takipçi yorumu kartı ve videonun cevabı |
| `vs` / `versus` | İki rakip, ölçüt ölçüt kapışır |
| `fiyat` / `price` | Ürün fotoğrafı, üstü çizilen eski fiyat, indirim rozeti |
| `takvim` / `calendar` | Takvim yaprağı ile tarih duyurusu |

![10 grafik çeşidi](assets/grafikler.jpg)
</details>

## 🧰 Daha fazlası

<details>
<summary><b>✂️ Kendi videona altyazı (deneysel)</b></summary>

Kendi çektiğin konuşma videosu için. Seslendirme kredisi harcanmaz; yalnızca konuşmanın kelime zamanları gerekir. Claude uygulamasında videoyu sohbete ekleyip "buna altyazı ekle, boşlukları kes" demen yeter. Terminalde:
```bash
python3 scripts/reels.py altyazi-ekle video.mp4 --stt stt.json --altyazi-modu tek --baslik "Kanca yazısı" --dolgu
```
- **Kelime zamanları:** ElevenLabs bağlayıcısı, elindeki `.srt`/`.vtt` ya da API anahtarıyla `--yaziya-cevir`.
- **Boşluk kesme:** 0,45 sn'den uzun sessizlikler kesilir (`--esik`, `--kesme`); `--dolgu` "ıı, eee, şey" gibi dolguları da atar.
- **Görüntü:** Dikey video kırpılır, yatay video bulanık arka planla 9:16'ya oturur.
- **Ses:** -14 LUFS'a ayarlanır; `--temizle` uğultuyu azaltır, `--muzik lofi` alta müzik koyar.

Bu özellik henüz gerçek çekimlerle yeterince denenmedi; sorun görürsen issue açman çok yardımcı olur.
</details>

<details>
<summary><b>📅 Seriler ve toplu üretim</b></summary>

```bash
python3 $R seri-olustur --ad pazartesi-ipucu --gorunen "Pazartesi İpucu" --stil brutal \
    --kapanis-cumlesi "Her pazartesi yeni ipucu için takip et." --hashtag "#ipucu"
python3 $R seri-yeni pazartesi-ipucu ~/reels/hafta-50 --konular konular.txt   # #1, #2, #3…
python3 $R toplu ~/reels/hafta-50 --sadece-onizleme                          # kredisiz önizleme
python3 $R toplu ~/reels/hafta-50                                            # videolar + kapaklar + açıklamalar
```
Bölüm numaraları kendiliğinden ilerler; rozet, kapanış ve kapak etiketi otomatik. Seslendirmede bütün bölümlerin toplam maliyeti tek seferde gösterilir.
</details>

<details>
<summary><b>🏷️ Marka kiti</b></summary>

"Bu logoyla kafem için marka stili kur." Renkler logodan çıkarılır, okunurluk kontrol edilir, logon kapanışa, kapağa ve istersen köşeye eklenir.
```bash
python3 $R marka --ad kafem --logo logo.png --taban pastel --seffaf --onizleme marka.jpg
```
![Marka kiti örneği](assets/marka-ornegi.jpg)
</details>

<details>
<summary><b>🤝 Kardeş skill</b></summary>

`turkce-sosyal-medya` skill'i kuruluysa reels-machine kanca formülünü, kategori kurallarını (fiyat, alkol, sağlık reklamı, EİDS…) ve açıklama denetleyicisini oradan kullanır. İkisi birbirinden bağımsız da çalışır.
</details>

## ❓ Sık sorulanlar

<details>
<summary><b>Ücretli mi?</b></summary>

Skill ücretsiz ve açık kaynak (MIT). Seslendirme senin ElevenLabs hesabınla yapılır; ücretsiz planla da başlayabilirsin. Müzik kodla üretilir, telif ücreti yoktur. Videoda filigran yoktur.
</details>

<details>
<summary><b>Ses olmadan deneyebilir miyim?</b></summary>

Evet. `tahmini` ve `onizle` komutları hiç kredi harcamadan zamanlamayı ve görüntüyü gösterir. Seslendirme yalnızca sen onaylayınca yapılır.
</details>

<details>
<summary><b>Gerçek bir kişinin sesini ya da görüntüsünü kullanabilir miyim?</b></summary>

Hayır. Gerçek bir kişinin sesini taklit etmek, onu konuşuyormuş gibi göstermek ve sahte haber videosu üretmek yasak; skill bunu yapmaz. Kendi sesini kullanabilirsin.
</details>

<details>
<summary><b>Yapay zekâ etiketi gerekiyor mu?</b></summary>

Açıklamaya "Seslendirme yapay zekâ ile üretilmiştir." notu otomatik eklenir. Paylaşırken platformun yapay zekâ etiketini de aç. Skill paylaşım yapmaz; videoyu sen yayınlarsın.
</details>

<details>
<summary><b>Bir şey ters gitti</b></summary>

Önce `reels.py kontrol` çalıştır. Bilinen tuzaklar (Türkçe büyük harf, eksik glif, ses hızı, dosya boyutu): [`dersler.md`](plugins/reels-machine/skills/reels-machine/dersler.md). Çözemezsen issue aç.
</details>

## 🗒️ Sürüm notları

| Sürüm | Yenilikler |
|---|---|
| **1.3.0** | Sinematik katman: ekranı dolduran içerik, yavaş kamera, dolaşan ışık, stile özel geçişler, gren ve vinyet. Yeni logo. |
| 1.2.0 | Kendi videona altyazı ve sessizlik kesme (deneysel). |
| 1.1.0 | 20 stil; animasyon, altyazı, müzik ve logo seçenekleri 10'ar; 10 hazır örnek. |
| 1.0.0 | İlk sürüm: konudan Reels, ElevenLabs bağlayıcısı, kalite kontrol. |

## 👥 Ekip

reels-machine, **Pik Yazılım** çatısı altında iki geliştiricinin ortak çalışmasıdır.

<table>
<tr>
<td align="center" width="200">
<a href="https://github.com/PikYazilim-Efe"><img src="https://github.com/PikYazilim-Efe.png?size=160" width="96" alt="PikYazilim-Efe"><br><b>PikYazilim-Efe</b></a>
</td>
<td align="center" width="200">
<a href="https://github.com/pikyusufaslan"><img src="https://github.com/pikyusufaslan.png?size=160" width="96" alt="pikyusufaslan"><br><b>pikyusufaslan</b></a>
</td>
</tr>
</table>

Katkılar açık: yeni stil, sahne türü ya da hata düzeltmesi için pull request gönderebilir, fikirlerin için issue açabilirsin.

## 📄 Lisans

Kod: MIT ([LICENSE](LICENSE)) · Yazı tipleri: SIL Open Font License 1.1 ([fonts/](plugins/reels-machine/skills/reels-machine/fonts/README.md)) · Seslendirme hakları kullanıcının ElevenLabs planına tabidir.

<p align="center"><sub>Pik Yazılım · Konuyu yaz, bitmiş Reels'i al.</sub></p>
