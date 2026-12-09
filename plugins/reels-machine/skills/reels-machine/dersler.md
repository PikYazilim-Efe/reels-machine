# Dersler (bilinen tuzaklar)

Bu motoru yazarken ve ondan önce yüzlerce kısa video üretirken çarptığımız duvarlar. Yeni bir hata bulursan buraya ekle.

## Türkçe
- **Büyük/küçük harf:** Python'un `"i".upper()` sonucu `I`'dır; Türkçede `İ` olmalı. `"I".lower()` → `i` (doğrusu `ı`). Motor `tr_upper` / `tr_lower` kullanır. Kendi kodunda `str.upper()` kullanma.
- **Kelime eşleştirme:** "IBM" gibi kısaltmalar Türkçe küçük harfe çevrilince "ıbm" olur; çapada aradığın kelime bulunamaz. Motor eşleştirmede iki tarafı da aynı şekilde normalize eder. Hata alırsan çapada kısaltma yerine yanındaki kelimeyi kullan.
- **Yazı tipi seçimi:** Bazı popüler yazı tiplerinde (ör. Fredoka, Lilita One) `Ğ Ş İ ğ ş` yok; videoda kutu çıkar. Yeni yazı tipi eklemeden önce Türkçe harfleri test et (`stiller/STIL_EKLE.md`).
- **Sadece büyük harfli yazı tipleri** (ör. Bebas Neue) küçük `i`'yi noktasız `I` gibi çizer. Bu stillerde metin önce Türkçe kurallarla büyütülür (`buyuk_harf: true`).
- **Emoji ve semboller** (😢 ➜ ✓) yazı tiplerinde yok; motor bunları atar ve QC uyarır. Onay/ret işaretleri `karsilastirma` sahnesinde çizimle yapılır.

## Ses
- **Kredi:** ElevenLabs çoğu modelde karakter başına ücretlendirir. Aynı metni ikinci kez üretmemek için motor ses dosyasını ve hizalamayı `.onbellek/` içinde saklar. Senaryoda tek harf değişirse yeni üretim gerekir.
- **Hız:** Sesi hızlandırmak için yeniden seslendirme yapma; `ayar.json → hiz: 1.1` sesi ffmpeg `atempo` ile hızlandırır ve kelime zamanlarını buna göre böler (kredi yok). 1.15'in üstü kulağa yapay gelir.
- **Bağlayıcıda varyasyon sayısı:** ElevenLabs bağlayıcısının konuşma üretme aracı varsayılan olarak 2 varyasyon üretir; bu iki kat kredi demek. Her zaman `generations_count: 1` ver ve yeniden denemek için aracı tekrar çağırma.
- **Senaryo ile ses farkı:** Konuşmadan yazıya çıkan kelimeler ("12" ↔ "on iki") senaryodan farklı olabilir. `ses-al`, senaryodaki kelimeleri zamanlara hizalar, eşleşmeyenleri komşu kelimeler arasında dağıtır. Eşleşme %85'in altındaysa okunan metin senaryodan farklıdır.
- **Ses etiketleri:** `[excited]` gibi etiketler altyazıdan ve çapa eşleştirmeden çıkarılır.
- **Seviye:** Final miks -14 LUFS'a çekilir; müzik konuşma sırasında otomatik kısılır (sidechain). Müzik çok baskınsa `muzik_seviye: 0.4`.

## Görüntü
- **Güvenli alan:** Instagram/TikTok arayüzü üstte ~250 px, altta ~420 px ve sağda ~120 px kaplar. Motor içeriği bu alanın içine yerleştirir; QC taşmaları yakalar. Uzun kelimeler büyük harfe çevrilince genişler; sığdırma her zaman ekranda çizilecek metinle ölçülür.
- **İlk kare:** Kanca 0. saniyede tam görünmelidir; ilk sahnede giriş animasyonu kapatılır.
- **Tempo:** Ekranda 6 saniyeden uzun süre hiçbir şey değişmezse izleyici kaydırır. QC uyarır.

## Marka kiti
- **Logodan renk:** Kenar yumuşatma pikselleri ana renklerin karışımını üretir (yeşil + turuncu → zeytin). Renk çıkarma doygunluğu düşük ve birbirine çok yakın tonları eler; yine de sonucu önizlemede kullanıcıya göster.
- **Kontrast:** Marka rengi açık zeminde okunmayabilir (sarı, açık turuncu). Ton korunarak koyulaştırılır; kullanıcıya hangi rengin değiştiğini söyle.
- **Beyaz arka planlı logo:** JPEG logolar şeffaf değildir; `--seffaf` beyazı kaldırır ama beyaz detaylar da gidebilir. Mümkünse şeffaf PNG iste.

## Seriler ve toplu üretim
- **Senaryo sonradan değişirse:** Ses eski metne aittir; ekrandaki yazılar yeni metne göre çizilir ve kayar. `kelimeler.json` senaryonun özetini saklar; QC değişikliği yakalar. Çözüm: yeniden seslendir (onaylı) ya da eski metne dön.
- **Kapanış cümlesi:** Seri kapanışı, senaryodaki kapanış cümlesinin ilk kelimelerine bağlanır. Cümleyi senaryoda değiştirirsen seri dosyasını da güncelle.
- **Toplu seslendirmede hata:** Bir bölüm hata verirse toplu işlem durur; otomatik tekrar denenmez (her deneme ücretlidir). Sebebi çöz, yalnız o bölümü yeniden başlat; diğerleri önbellekte ya da hazır.
- **Bölüm numarası:** Numara bölüm açılırken verilir. Açıp vazgeçtiğin bölümün numarası boşa gider; seri dosyasında `sonraki_no` değerini elle düzeltebilirsin.

## Render ve dosyalar
- **Yarım kalan render:** Her parça önce geçici adla yazılır, ffmpeg başarıyla biterse yeniden adlandırılır; yarım dosya oynatılabilir görünse de kullanılmaz.
- **Paralel render:** Varsayılan işçi sayısı çekirdek sayısıdır (en fazla 6). Bellek azsa `uret --isci 2`.
- **Büyük dosya yükleme:** Bazı web arayüzleri 25 MB'tan büyük dosyayı kabul etmez. 40 sn'lik video genellikle 5–15 MB'tır; uzun videoda `-crf 23` ile yeniden kodla.
- **macOS:** `multiprocessing` "spawn" ile çalışır; motor buna göre yazıldı. ffmpeg için Homebrew şart değil: `imageio-ffmpeg` Apple Silicon dahil hazır ffmpeg getirir. ffprobe kullanılmıyor (o pakette yok); süre ve çözünürlük `ffmpeg -i` çıktısından okunur.
- **Kurulum testi:** Python 3.9 (macOS'un hazır sürümü) ve 3.10'da boş sanal ortam + boş ev klasörüyle baştan sona test edildi. f-string içinde aynı tırnağı tekrar kullanma (3.12 öncesi sürümlerde hata).

## Yeni stiller ve sahneler (Aralık 2026)
- `zaman` alanı motorda sahnenin başlama saniyesi için ayrılmış. Sahnelere bu adla başka bir alan koyma (yorum sahnesindeki "2 sa" bu yüzden `tarih`).
- ₺ işareti her yazı tipinde yok (DM Serif, Rubik, Outfit…). `fiyat` sahnesi işareti yazı tipinde bulamazsa kendiliğinden "TL" yazar.
- Press Start 2P çok geniş: başlıklar küçülür, büyük İ küçük i gibi görünür (yazı tipinin tasarımı). Piksel stilinde başlıkları kısa tut.
- `vs` çubukları her ölçütte kendi içinde ölçeklenir; farklı birimler (mg, puan, dakika) aynı sahnede karışabilir.
- Damga ve rozet gibi döndürülmüş yazılar ayrı görsel olarak çizilip döndürülür; genişlikleri sınırlı tutulmazsa geniş yazı tiplerinde kartın yazısını kapatır.
- Retro stilde güneş içerik alanının arkasında kalır; yazılar ışıltılı olduğu için okunur ama uzun gövde metinlerini bu stilde kart içine al.
- **Dosya adları:** Claude uygulaması skill dosya yollarında `[ ]` kabul etmiyor. Değişken yazı tipleri bu yüzden `Aile-VF.ttf` adıyla duruyor (Google Fonts'taki `Aile[wght].ttf`). Eski adla kaydedilmiş stiller otomatik olarak yeni ada yönlenir.

- **Bağlayıcıdan kelime zamanları:** ElevenLabs bağlayıcısının çalışma durumu yanıtı, üretilen sesin kelime zamanlarını (`words`) da veriyor. Bu varsa ayrı bir yazıya çevirme çalıştırma; ek kredi harcanmaz. İlk gerçek testte (30 sn, 376 kredi) eşleşme %100 çıktı.
- **Rakam sahnesi:** Uzun rakamlar ("25 milyon dolar") küçülürken `ust` etiketi eskiden yerinde kalıp rakamın üstüne biniyordu; artık rakamın boyuna göre yerleşiyor. Geniş yazı tiplerinde (Press Start 2P) rakam 44 px'e kadar küçülebiliyor.

## v1.1: seçenekler 10'a, stiller 20'ye (Aralık 2026)
- **Animasyonlar** `Tuval.efekt()` içinde: ölçek, saydamlık, dx/dy, dönüş, soldan açılma (kırpma) ve bulanıklık. Doğrudan çizilen şekiller (üçgen, halka) yalnızca ölçek/saydamlık/dy alır; bu kasıtlı, yoksa sahne kodlarının hepsi değişirdi.
- **Bokeh zemini**: saydam katmanı bulanıklaştırmadan önce `RGBa` (önceden çarpılmış) moduna çevir; yoksa dairelerin çevresinde koyu halka kalır.
- **Konfeti** içerik ve altyazı alanına hiç düşmez; düşerse yazı okunmaz.
- **Kontrast denetimi** eklenince 3 yerleşik stilin (brutal, cizgiroman, pastel) vurgu rengi 3:1'in altında çıktı; ton korunarak koyulaştırıldı.
- **Hashtag**: açıklama üretilirken 5'ten fazlası zaten kesiliyor; kalite kontrolü kullanıcının yazdığı ham metne bakar ki kesildiğinden haberi olsun.
- **Grafik göstergeleri** (pasta, halka, yığın, piktogram): grafik boyutu, gösterge satırları ve kaynak satırı sığacak şekilde hesaplanır; sabit boyut altyazıyla çakışıyordu.
- **Örneklerde tarih**: gün adını elle yazma, hesapla (13 Aralık 2026 Pazar, 19 Aralık 2026 Cumartesi gibi).

## Kendi videona altyazı (v1.2)
- **Kesme kelime zamanlarına göre yapılır**, ses eşiğine göre değil: konuşma içindeki kısa nefesleri bozmadan yalnızca `esik`ten uzun boşluklar atılır; her parçaya 0,12 sn pay ve 15–20 ms ses geçişi eklenir ki "tık" sesi olmasın.
- **Altyazı katmanı** kare kare değil, değişen her durum bir kez çizilir (15 fps örnekleme + özet karşılaştırma) ve süresiyle birleştirilir; 30 saniyelik video ~30 saniyede çıkar.
- **Okunurluk**: stillerin altyazı renkleri kendi zeminleri için seçildi; gerçek görüntü üstünde koyu yazı kaybolur. Bu modda altyazı açık renge çevrilir, kontur en az 7 px olur.
- **Test**: gerçek bir konuşma kaydına 1,3 sn'lik yapay sessizlikler ve "ıı" dolgusu eklenerek denendi; çıktıda 0,5 sn'den uzun sessizlik kalmadı, kelimeler arası en büyük boşluk 0,44 sn. Gerçek bir kameraya konuşma videosuyla ve API anahtarıyla yazıya çevirme yolu henüz denenmedi.
