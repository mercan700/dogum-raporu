# Doğum Raporu

Claude için bir eklenti. Doğum tarihini, saatini, yerini ve adını verirsin, Claude sana kendini anlatan uzun bir rapor yazar.

12 farklı gelenek aynı ana bakar: Batı astrolojisi, sabit yıldızlar, ebced ve yıldızname, numeroloji, Çin'in BaZi ve Zi Wei sistemleri, Vedik astroloji, Human Design, Maya takvimi, tarot doğum kartı, Gene Keys ve Dokuz Yıldız Ki.

Raporda şunlar var:

- kısa bir özet ve terimsiz, sade bir anlatım; kaynağını merak eden "Nereden çıktı?" satırını açar
- genel profilin: insanların gördüğü sen, evdeki sen, zihnin, duyguların, çelişkilerin
- iş, ilişki, özel hayat ve para için tavsiyeler
- hayatının dönüm noktaları: hangi yaşlarda kırılma görünüyor, kariyer, ilişki ve ev tarafında hangi dönem neyi anlatıyor
- her haritadaki işaretlerin genel anlamı ve sende neye karşılık geldiği
- haritaların anlaştığı ve ayrıldığı yerler
- seni nadir yapan özellikler, 6000 rastgele doğumla karşılaştırılarak

## Nasıl eklenir?

Ücretsiz Claude hesabıyla da olur. Önce Ayarlar (Settings) > Capabilities bölümünde "Code execution and file creation" açık olmalı.

### Adresle ekle

1. [claude.ai/plugins](https://claude.ai/plugins) sayfasını aç.
2. Add > Add marketplace > Add from a repository seç.
3. `mercan700/dogum-raporu` yaz ve listeden Doğum Raporu eklentisini kur.

### Dosyayla ekle

1. [dogum-raporu.zip dosyasını indir](https://github.com/mercan700/dogum-raporu/releases/latest/download/dogum-raporu.zip). İçini açma.
2. [claude.ai/plugins](https://claude.ai/plugins) sayfasında Add > Upload plugin seç ve dosyayı yükle.
3. Menüde Plugins yerine Customize görüyorsan: Customize > Skills > + > Create skill > Upload a skill.

### Claude Code

```
/plugin marketplace add mercan700/dogum-raporu
/plugin install dogum-raporu@dogum-raporu
```

## Nasıl kullanılır?

Yeni bir sohbet aç ve şunu yaz:

> Doğum raporumu çıkar.

Claude bilgilerini sorar ve raporu bir web sayfası olarak verir. Doğum saatini bilmiyorsan söyle. O zaman rapor yalnızca gün boyu değişmeyen bilgileri kullanır, saate bağlı bölümleri atlar.

Rapor uzundur ve Claude kullanım hakkının bir kısmını harcar. Sınıra takılırsan hakkın yenilenince "devam et" yaz.

## Ne kadar doğru?

Gökyüzü ve takvim hesaplarını Claude değil, buradaki kod yapar. Gezegen konumları NASA/JPL Horizons ile iki tarihte karşılaştırıldı, en büyük fark 0,29 yay dakikasıydı. Yükselen, evler, Zi Wei ve Human Design sonuçları 300 rastgele doğumda başka açık kaynak programlarla tuttu. BaZi ve Zi Wei on yıllık dönemleri 300 rastgele doğumda iki açık kaynak kütüphaneyle tuttu. Maya, tarot, Vedik dönem ve ilerletilmiş harita hesapları bu kadar kapsamlı denenmedi.

Kırılma yaşları, farklı sistemlerdeki dönem değişimlerinin ve yavaş gezegen geçişlerinin bir yıl içinde üst üste geldiği yerlerdir. Hangi olaya ne kadar ağırlık verildiği bizim seçimimizdir. Bu yaşlarda gerçekten bir şey olduğunu gösteren bir kanıt yoktur, rapor da kesin olay söylemez.

Yorumlar eski geleneklerin sözüdür, bilimsel dayanakları yoktur ve kaynak kitaplarla tek tek karşılaştırılmadı. Eğlenmek ve kendin üzerine düşünmek için oku. Sağlık, para ya da hukuk kararını buna göre verme.

## Bilgilerin nereye gidiyor?

Kod internete bağlanmaz ve eklentinin sahibine hiçbir şey göndermez. Yazdıkların, her sohbette olduğu gibi kendi Claude hesabında kalır ve Anthropic'in gizlilik kurallarına tabidir. Başka biri için rapor çıkaracaksan önce ona sor.

## English

A Claude plugin that writes a long, personal birth report in Turkish. All charts are calculated offline by bundled Python code with no dependencies to install; Claude writes only the reading. If the birth hour is unknown, the report uses only what holds for the whole day.

## Lisans

[PolyForm Noncommercial 1.0.0](LICENSE): ticari olmayan kullanım serbesttir. İçindeki [Astronomy Engine](https://github.com/cosinekitty/astronomy) MIT lisanslıdır (Don Cross). Saat dilimi verisi IANA tz veritabanından, [tzdata](https://github.com/python/tzdata) paketiyle gelir.

Human Design ve Gene Keys adları sahiplerine aittir. Bu projenin onlarla bir bağı yoktur.
