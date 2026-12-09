<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/logo/logo-koyu.svg">
    <img src="assets/logo/logo.svg" alt="reels machine" width="420">
  </picture>
</p>

# reels-machine (Claude Skill)

**Claude'a konuyu yaz, Türkçe altyazılı, seslendirmeli, müzikli Reels'i hazır MP4 olarak al.**

Claude konuyu araştırır, senaryoyu yazar, senin ElevenLabs hesabınla seslendirir ve seçtiğin stilde kelime kelime altyazılı 1080×1920 video üretir: kapak, önizleme ve kalite kontrol dahil. Instagram Reels, TikTok ve YouTube Shorts için hazır.

![Stil galerisi](assets/stil-galerisi.jpg)

## Neden?
- **Tek cümleyle başla:** "Deepfake dolandırıcılığı hakkında 40 saniyelik Reels yap." Gerisini Claude yapar, her kritik adımda senin onayını alır.
- **20 stil, Türkçe ve İngilizce adlarıyla:** Minimal, Neon, Brutal (Brutalist), Gazete (Newspaper), Pastel, Sinema (Cinema), Kurumsal (Corporate), Kara tahta (Chalkboard), Çizgi roman (Comic), Retro 80'ler (Retro 80s), Defter (Notebook), Aurora, Piksel (Pixel), Lüks (Luxury), Haber (News), Uzay (Space), Parti (Party), Teknik çizim (Blueprint), Okyanus (Ocean), Şehir ışıkları (City Lights). Stil değiştirmek ücretsizdir; video yeniden çizilir, ses aynı kalır.
- **25 sahne türü:** kelime kelime çarpan kinetik yazı, "en iyi 5" geri sayımı, mit/gerçek damgası, VS kapışması, indirimli fiyat etiketi, takvim duyurusu, takipçi yorumuna cevap, 10 çeşit grafik, test sorusu, telefon bildirimleri, önce/sonra, kod yazımı…
- **Her şey seçilebilir:** 10 giriş animasyonu, 10 altyazı modu, telifsiz 10 müzik havası, 10 logo yerleşimi; her biri stilden bağımsız açılıp kapatılabilir.
- **10 hazır örnek:** kafe kampanyası, emlak ilanı, otel erken rezervasyon, İngilizce kelimeler, aylık rapor… Kopyala, kendi bilginle değiştir.
- **Kendi videona altyazı:** Kameraya konuştuğun videoyu ver; kelime kelime altyazı eklensin, boşluklar ve "ıı, eee"ler kesilsin, ses düzeltilsin. Yatay video da 9:16'ya oturur.
- **Marka kiti:** Logonu ver; renkler ve yazı tipleriyle sana özel stil kurulsun, logon her videoda olsun.
- **Seriler ve toplu üretim:** "Pazartesi İpucu #1, #2, #3…" formatını bir kez kur; haftanın bütün videolarını tek onayla üret.
- **Gerçek kelime senkronu:** Her kelime konuşulduğu anda yanar, sahneler doğru kelimede değişir. Zamanlar senin senaryona hizalanır, yazım bozulmaz.
- **Anahtarla uğraşma:** ElevenLabs'i Claude'a bağla, gerisini Claude yapsın. Kendi sesinle de olur.
- **Türkçe'ye göre yapıldı:** İ/ı dönüşümleri, Türkçe harfleri tam destekleyen yazı tipleri, Türkçe kelime eşleştirme.
- **Paran boşa gitmez:** Önce kredisiz önizleme; seslendirme yalnızca sen onaylayınca yapılır, aynı metin ikinci kez ücretlendirilmez.
- **Platform kurallarını bilir:** 20 noktalı kalite kontrolü arayüzün kapladığı alanlara yazı koymaz, kancayı ilk karede gösterir, okunmayan renkleri, çok hızlı konuşmayı, fazla hashtag'i ve uzun ekran yazısını yakalar, sesi -14 LUFS'a ayarlar.

## Nasıl çalışır?
```
konu → araştırma → senaryo (onay) → sahne planı → kredisiz önizleme (onay)
     → ElevenLabs seslendirme (maliyet + onay) → render → kalite kontrol → MP4 + kapak
```
Her video bir proje klasörüdür:
```
benim-videom/
  senaryo.txt      seslendirilecek metin
  plan.json        sahneler: hangi kelimede hangi görsel
  ayar.json        stil, ses, hız, müzik
  cikti/reels.mp4  cikti/kapak.jpg  cikti/onizleme.jpg
```

## Kurulum
**Gerekenler:** kod çalıştırabilen bir Claude ortamı (Claude Code ya da kod çalıştırma açık Claude uygulaması) ve bir ElevenLabs hesabı (ücretsiz plan da olur). Bilgisayarda çalışırken Python 3.9+ yeter (macOS'taki hazır `python3` olur); ffmpeg'i ayrıca kurman gerekmez.

### A) Claude Code: tek komut (önerilen)
```
/plugin install reels-machine --marketplace PikYazilim-Efe/reels-machine
```
Daha eski Claude Code sürümlerinde iki adım:
```
/plugin marketplace add PikYazilim-Efe/reels-machine
/plugin install reels-machine@pik-yazilim
```
Sonra Claude'a "bu konuyu Reels yap" demen yeter, ya da komutla başlat: `/reels-machine:reels-machine stiller` (eklenti skilleri eklenti adıyla başlar). İlk kullanımda Claude ortamı kontrol eder ve eksik Python paketlerini senin onayınla kurar. Güncellemeleri almak için: `/plugin marketplace update pik-yazilim`.

### B) Claude uygulaması (web, masaüstü, mobil)
1. [Releases](https://github.com/PikYazilim-Efe/reels-machine/releases/latest) sayfasından `reels-machine.skill` dosyasını indir.
2. Claude'da **Customize > Skills** bölümünden yükle. Ayarlarda kod çalıştırma (dosya oluşturma) açık olmalı.
3. ElevenLabs bağlayıcısını bağla (aşağıda). Video sana dosya olarak gelir.

### C) Elle kurulum
```bash
git clone https://github.com/PikYazilim-Efe/reels-machine.git
mkdir -p ~/.claude/skills && cp -R reels-machine/plugins/reels-machine/skills/reels-machine ~/.claude/skills/
python3 -m pip install --user -r ~/.claude/skills/reels-machine/requirements.txt
python3 ~/.claude/skills/reels-machine/scripts/reels.py kontrol
```

## ElevenLabs'i bağla
Seslendirme senin ElevenLabs hesabınla yapılır (ücretsiz plan da olur). İki yol var:

**1. Claude'a bağla (en kolayı).** Claude'da **Ayarlar → Bağlayıcılar**'dan ElevenLabs'i bağla. Claude sesleri listeler, önce kaç kredi tutacağını gösterir, onay verince seslendirir ve kelime zamanlarını alır. Anahtar kopyalamaya gerek yok.

**2. API anahtarı (terminal / Claude Code).** Anahtarını Claude'a ya da sohbete yazma. Kendi terminalinde ayarla:
```bash
export ELEVENLABS_API_KEY=buraya_anahtarin      # ya da proje klasörüne .env dosyası:
cp .env.ornek benim-videom/.env                  # içine ELEVENLABS_API_KEY=... yaz
```
Skill anahtarı yalnızca bu yollardan okur; ekrana yazmaz, dosyalara kopyalamaz. `.env` dosyası `.gitignore`'dadır.

**Kendi sesinle:** Senaryoyu kendin okuyup ses dosyasını verirsen, Claude kelime zamanlarını çıkarır ve videoyu senin sesinle üretir.

**Maliyet:** ElevenLabs çoğu modelde karakter başına ücretlendirir. 40 saniyelik bir Reels yaklaşık 500–700 karakterdir; kelime zamanlarını çıkarmak küçük bir ek kredi harcar. Claude üretmeden önce maliyeti gösterir ve onayını bekler.

## Kullanım

Komutla başlat; stili ve konuyu aynı satırda verebilirsin:
```
/reels-machine neon deepfake dolandırıcılığı
/reels-machine luxury yılbaşı koleksiyonu     ← İngilizce stil adı da olur
/reels-machine çizgi roman kampanya duyurusu
/reels-machine kara tahta İngilizcede en çok karıştırılan 5 kelime
/reels-machine stiller        ← 20 stilin galerisini gösterir
```
Komutun adı kurulum yoluna göre değişir: elle kurulumda `/reels-machine`, eklenti olarak kurulumda `/reels-machine:reels-machine`; Claude uygulamasında `/reels` yazınca listede çıkar. Komut kullanmadan "bu konuyu Reels'e çevir" demen de yeter; Claude skili kendisi açar ve stili sana sorar.

Ya da Claude'a doğal dille yaz:
- "Telefon dolandırıcılığı hakkında 40 sn'lik Reels yap, neon stil."
- "Bu metni videoya çevir, brutal stilde, sesim şu ID."
- "Aynı videoyu pastel stilde de çıkar." (ses tekrar üretilmez)

Elle de kullanabilirsin:
```bash
R=~/.claude/skills/reels-machine/scripts/reels.py
python3 $R stiller --galeri galeri.jpg     # stilleri gör
python3 $R sesler --ara turkish            # hesabındaki sesler (anahtar yolu)
python3 $R yeni ~/reels/ilk --stil neon    # proje iskeleti
python3 $R tahmini ~/reels/ilk && python3 $R onizle ~/reels/ilk   # kredisiz önizleme
python3 $R seslendir ~/reels/ilk           # maliyet tahmini (anahtar yolu)
python3 $R seslendir ~/reels/ilk --onay    # seslendir
# bağlayıcıyla ya da kendi kaydınla üretilmiş ses için:
python3 $R ses-al ~/reels/ilk --ses ses.mp3 --stt kelime_zamanlari.json
python3 $R uret ~/reels/ilk                # video + kapak + kalite kontrol
```
Hazır örnekler: [`ornekler/`](plugins/reels-machine/skills/reels-machine/ornekler/README.md).

## Stiller
| Stil | Görünüm | Yakışır |
|---|---|---|
| `minimal` | Kırık beyaz zemin, büyük siyah başlık, mavi vurgu | eğitim, ipucu, iş dünyası |
| `neon` | Gece mavisi, parıltılı pembe-camgöbeği yazılar | teknoloji, yapay zekâ, oyun |
| `brutal` · Brutalist | Kâğıt zemin, kalın çerçeveli kartlar, keskin gölgeler | butik, kafe, liste videoları |
| `gazete` · Newspaper | Eski kâğıt, serif manşet, kırmızı vurgu | hikâye, tarih, belgesel |
| `pastel` | Pembe-mavi geçiş, yuvarlak kartlar | kafe, pastane, güzellik |
| `sinema` · Cinema | Siyah, film greni, dev ince başlıklar | geri sayım, gizem, dramatik |
| `kurumsal` · Corporate | Açık zemin, lacivert yazı, yumuşak kartlar | B2B, emlak, hukuk, klinik, LinkedIn |
| `karatahta` · Chalkboard | Yeşil tahta, tebeşir el yazısı, ahşap çerçeve | eğitim, kurs, dil öğrenme |
| `cizgiroman` · Comic | Sarı ışınlı zemin, noktalı baskı, kalın paneller | eğlence, çocuk, yemek, kampanya |
| `retro` · Retro 80s | Mor gökyüzü, çizgili gün batımı, neon ızgara | müzik, oyun, gece hayatı, nostalji |
| `defter` · Notebook | Çizgili sayfa, mavi el yazısı, yapışkan notlar | ipucu, tarif, öğrenci içeriği |
| `aurora` | Koyu zemin, yumuşak renkli ışık bulutları | uygulama, yapay zekâ, lansman |
| `piksel` · Pixel | Izgara zemin, 8-bit yazı, basamaklı kartlar | oyun, e-spor, yazılım |
| `luks` · Luxury | Siyah zemin, altın çerçeve, serif başlıklar | kuyumcu, otel, butik, güzellik |
| `haber` · News | Lacivert zemin, kırmızı bantlar, sıkışık başlıklar | gündem, duyuru, uyarı |
| `uzay` · Space | Yıldızlı gökyüzü, mor bulutsu, neon ışıklı kartlar | bilim, astronomi, yapay zekâ |
| `parti` · Party | Mor zemin, konfeti, yukarıdan düşen başlıklar, zıplayan altyazı | kampanya, açılış, çekiliş, kutlama |
| `blueprint` · Teknik çizim | Mavi teknik çizim kâğıdı, beyaz ızgara, soldan açılan yazılar | mühendislik, mimarlık, yazılım |
| `okyanus` · Ocean | Turkuaz–lacivert geçiş, katmanlı dalgalar, bant altyazı | turizm, otel, spa, sağlık |
| `sehir` · City Lights | Gece şehri ışıkları (bokeh), ışıklı kartlar, büyüyen altyazı | gece hayatı, restoran, etkinlik, moda |

Kendi stilini eklemek: [`stiller/STIL_EKLE.md`](plugins/reels-machine/skills/reels-machine/stiller/STIL_EKLE.md).

## Seçenekler
Stilin hazır seçimlerini `ayar.json`'da tek satırla değiştirebilirsin (ya da Claude'a "altyazı tek kelime olsun, müzik sinematik olsun" demen yeter). Hepsini açıklamalarıyla görmek için: `reels.py secenekler`.

| Ayar | Sayı | Seçenekler |
|---|---|---|
| `animasyon` | 10 | `pop` zıplar · `kay` aşağıdan kayar · `dus` yukarıdan düşer · `sol` · `sag` · `buyu` · `kucul` · `don` döner · `silme` soldan açılır · `bulanik` bulanıktan netleşir |
| `altyazi_modu` | 10 | `renk` · `kutu` · `alt` altı çizili · `buyut` · `zipla` · `golge` · `cerceve` · `tek` tek kelime büyük · `bant` · `fosfor` fosforlu kalem |
| `muzik` | 10 + yok | `lofi` · `enerjik` · `gerilim` · `duygusal` · `kurumsal` · `eglenceli` · `ambient` · `hiphop` · `elektronik` · `sinematik`. Hepsi kodla üretilir, telifsizdir. Dinlemek için: `reels.py secenekler --muzik-dinle muzikler.mp3` |
| `logo_yerleri` | 10 | `kapanis` · `kapak` · `filigran` (sol üst) · `filigran_orta` · `filigran_sag` · `filigran_alt` · `ilk_sahne` · `son` · `gecis` · `damga` (ortada soluk) |
| `sinematik` | açık / kapalı | Varsayılan açık: içerik ekranı doldurur, yavaş kamera yaklaşması, zeminde dolaşan ışık, stile özel geçişler (brutal itme · gazete sayfa çevirme · piksel blok · neon glitch · lüks ışık · karatahta silgi · diğerleri yakınlaşma), gren ve vinyet. `false` ile düz görünüm |
| grafik `tur` | 10 | `sutun` · `yatay` · `cizgi` · `alan` · `pasta` · `halka` · `lolipop` · `yigin` · `ilerleme` · `piktogram` |

Görsel kimlik tarafında 20 zemin deseni, 10 kart tasarımı ve Türkçe harfleri tam destekleyen 21 açık lisanslı yazı tipi ailesi var.

## Kendi videona altyazı
Kendi çektiğin konuşma videosu için (kameraya anlatım, röportaj, ürün tanıtımı). Seslendirme kredisi harcanmaz; yalnızca konuşmanın kelime zamanları gerekir.

Claude uygulamasında videoyu sohbete ekleyip "buna altyazı ekle, boşlukları kes" demen yeter. Terminalde:
```bash
python3 scripts/reels.py altyazi-ekle video.mp4 --stt stt.json --altyazi-modu tek --baslik "Kanca yazısı" --dolgu
```
- **Kelime zamanları:** ElevenLabs bağlayıcısıyla yazıya çevirme (Claude halleder), elindeki `.srt`/`.vtt` dosyası ya da API anahtarıyla `--yaziya-cevir`.
- **Boşluk kesme:** 0,45 saniyeden uzun sessizlikler kesilir (`--esik` ile değişir, `--kesme` kapatır); `--dolgu` "ıı, eee, şey" gibi dolguları da atar.
- **Görüntü:** Dikey video kırpılır, yatay video bulanık arka planla 1080×1920'ye oturur. 10 altyazı modunun ve 20 stilin hepsi kullanılabilir; altyazı gerçek görüntü üstünde okunsun diye her zaman açık renk ve kalın konturla çizilir.
- **Ses:** -14 LUFS'a ayarlanır; `--temizle` uğultuyu azaltır, `--muzik lofi` alta müzik koyar (konuşunca kısılır).

## Seriler ve toplu üretim
"Her pazartesi bir ipucu" gibi bir formatı bir kez tanımla: stil, ses, açılış rozeti ("Pazartesi İpucu #7"), sabit kapanış, kapak ve açıklama şablonu, hashtag'ler. Sonra haftanın bütün bölümlerini tek seferde üret:
```bash
python3 $R seri-olustur --ad pazartesi-ipucu --gorunen "Pazartesi İpucu" --stil brutal \
    --kapanis-cumlesi "Her pazartesi yeni ipucu için takip et." --hashtag "#ipucu"
python3 $R seri-yeni pazartesi-ipucu ~/reels/hafta-50 --konular konular.txt   # #1, #2, #3…
python3 $R toplu ~/reels/hafta-50 --sadece-onizleme                          # kredisiz önizleme
python3 $R toplu ~/reels/hafta-50                                            # videolar + kapaklar + açıklamalar
```
- Bölüm numaraları kendiliğinden ilerler. Rozet, kapanış ve kapak etiketi her bölümde otomatik.
- Seslendirmede bütün bölümlerin **toplam** maliyeti tek seferde gösterilir, tek onayla üretilir. Sesi hazır bölümler tekrar ücretlendirilmez.
- Her bölüme `aciklama.txt` hazırlanır: senin metnin + seri etiketi + en fazla 5 hashtag + yapay zekâ notu.
- Seslendirmeden sonra senaryo değişirse kalite kontrol uyarır; ses ile ekran yazısı birbirini tutmaz.

## Marka kiti
Logonu ver, gerisini Claude ayarlasın: "Bu logoyla kafem için marka stili kur." Renkler logodan çıkarılır, okunurluk kontrol edilir, logon kapanışa, kapağa ve istersen köşeye filigran olarak eklenir. Bütün videoların aynı kimlikte çıkar.
```bash
python3 $R marka --ad kafem --logo logo.png --taban pastel --seffaf --onizleme marka.jpg
```

![Marka kiti örneği](assets/marka-ornegi.jpg)

## Sahne türleri
Planda `tip` alanına Türkçe ya da İngilizce adı yazabilirsin.

| Tür (TR / EN) | Ne için |
|---|---|
| `baslik` / `title`, `metin` / `text`, `alinti` / `quote` | Kanca, açıklama, söz |
| `rakam` / `number` | Sıfırdan sayarak artan sayı ("%73") |
| `madde` / `item`, `liste` / `list` | "1 numara…", tek tek eklenen maddeler |
| `karsilastirma` / `compare` | ✗ yanlış / ✓ doğru iki sütun |
| `grafik` / `chart` | 10 çeşit: sütun, yatay, çizgi, alan, pasta, halka, lolipop, yığın, ilerleme, piktogram; büyüyerek çizilir |
| `zaman_cizelgesi` / `timeline` | Tarihçe ya da adım adım süreç |
| `soru` / `quiz` | Test sorusu: seçenekler, 3-2-1 geri sayım, doğru cevap |
| `sohbet` / `chat` | Markasız mesajlaşma ekranı ("yazıyor…" balonu dahil) |
| `telefon` / `phone` | Markasız telefon: kendi ekran görüntün (kaydırarak) ya da beliren bildirimler |
| `once_sonra` / `before_after` | İki fotoğraf arasında kaydırmalı önce/sonra geçişi |
| `kod` / `code` | Kodun daktiloyla yazılması, satır vurgusu |
| `uyari` / `warning`, `resim` / `image`, `kapanis` / `outro` | Dikkat işareti, kendi fotoğrafın, çağrı butonu (+ logon) |
| `kinetik` / `kinetic` | Kelimeler söylendiği anda büyük harflerle ekrana çarpar (kanca için ideal) |
| `sira` / `ranking` | "En iyi 5" geri sayımı: sıralar boş başlar, söylendikçe açılır, 1 numara en sona kalır |
| `mit_gercek` / `myth_fact` | Yaygın inanış, üstüne inen "YANLIŞ" damgası, sonra gerçek |
| `yuzde` / `percent` | Dolan yüzde halkası |
| `yorum` / `comment` | Takipçi yorumu kartı ve videonun cevabı |
| `vs` / `versus` | İki rakip, ölçüt ölçüt karşılıklı çubuklarla kapışır |
| `fiyat` / `price` | Ürün fotoğrafı, üstü çizilen eski fiyat, yeni fiyat, dönen indirim rozeti |
| `takvim` / `calendar` | Takvim yaprağı ile tarih duyurusu (etkinlik, açılış, kampanya bitişi) |

Hepsinin bir arada görüntüsü (`reels.py sahneler --galeri vitrin.jpg` ile istediğin stilde üretebilirsin):

![25 sahne türü](assets/sahne-vitrini.jpg)

![10 grafik çeşidi](assets/grafikler.jpg)

## Kurallar
- Gerçek bir kişinin sesini taklit etmek, gerçek kişiyi konuşuyormuş gibi göstermek ve sahte haber videosu üretmek yasak; skill bunu yapmaz.
- Açıklamaya "Seslendirme yapay zekâ ile üretilmiştir." notunu ekle ve platformun yapay zekâ etiketini aç.
- Müzik kodla üretilir, telifsizdir. Kendi müziğini eklersen lisansı senin sorumluluğundadır.
- Skill paylaşım yapmaz; videoyu sen yayınlarsın.

## Kardeş skill
`turkce-sosyal-medya` skill'i kuruluysa reels-machine kanca formülünü, kategori kurallarını (fiyat, alkol, sağlık reklamı, EİDS…) ve açıklama denetleyicisini oradan kullanır. İkisi birbirinden bağımsız da çalışır.

## Sorun giderme
Bilinen tuzaklar (Türkçe büyük harf, eksik glif, ses hızı, dosya boyutu): [`dersler.md`](plugins/reels-machine/skills/reels-machine/dersler.md).

## Lisans
Kod: MIT ([LICENSE](LICENSE)) · Yazı tipleri: SIL Open Font License 1.1 ([fonts/](plugins/reels-machine/skills/reels-machine/fonts/README.md))
