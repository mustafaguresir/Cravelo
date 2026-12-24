# Cravelo — Aşama 3 Final Sunumu Detaylı Konuşma Metni (27 Slayt)

**Sunum Dosyası:** `Cravelo_Asama3_Final_Sunum.pptx`  
**Geliştirici (Bireysel Sunum):** Mustafa Güreşir (`mustafaguresir@gmail.com`)  
**Kullanım İpucu:** Bu metinlerin tamamı aynı zamanda PowerPoint içindeki **Sunucu Notları (Presenter View / `Alt + F5`)** alanına birebir gömülmüştür. Her slayt notunda önce **slaytın ana anlatımı**, ardından **veritabanı bağlantısı & teknik gerekçesi**, sonunda ise **hocanın o slaytta sorabileceği olası soruya kısa cevap** yer alır.

#### ⏱️ 12 Dakikalık Savunma Tempo Planı (27 Slayt)
| Bölüm | Slaytlar | Önerilen Süre | Odak |
| :--- | :---: | :---: | :--- |
| **Giriş & Mimari** | 1–3 | ~1,5 dk | Kapak, Aşama 3 hedefleri, yalnızca depolama katmanı değişti |
| **ER & Şema Tasarımı** | 4–8 | ~3,0 dk | Eski vs. Yeni ER, 11 tablo diyagramı, tablo ayrım/snapshot kararları, JOIN & indeks |
| **Kurulum & JSON → MySQL** | 9–11 | ~1,5 dk | `migrate.php` / `seed_db.php`, veri dönüşümü ve 5 PDO sınıfı |
| **Eşzamanlılık, Güvenlik & Test** | 12–18 | ~3,5 dk | Optimistic Lock, 3 DB testi, yedekleme, SQLi dahil 6 DB testi, kapatılan 6 açık, 384 test & gerçek hatalar |
| **Roller, Demo & Canlı Kanıt** | 19–23 | ~1,5 dk | 4 rol, Yönetici Paneli, Demo akışı, 4 ekran ve Slayt 23 gerçek terminal kanıtı |
| **Süreç, AI & Kapanış** | 24–27 | ~1,0 dk | Karşılaşılan sorunlar, AI günlüğü, kazanımlar ve teşekkür |

---

### Slayt 1 — Kapak (Cravelo — Aşama 3: İlişkisel Veritabanına Geçiş)

Merhaba hocam, hoş geldiniz. Ben Mustafa Güreşir. Bireysel olarak geliştirip sunduğum **Cravelo — Yemek Sipariş ve Akıllı Kurye Takip Sistemi** projesinin Aşama 3 final sunumunu yapacağım.

Projemiz; herhangi bir hazır PHP framework'ü (Laravel, Symfony vb.) kullanmadan, tamamen saf PHP 8.2+ ile katmanlı MVC mimarisinde geliştirilmiş bir yemek sipariş, restoran mutfak ekranı (KDS), akıllı kurye dağıtım ve yönetici denetim platformudur. Aşama 1'de gereksinim ve mimari tasarımımızı kurmuş, Aşama 2'de ise veritabanısız yani `storage/*.json` dosyaları ve `flock` dosya kilidiyle çalışan prototipi teslim etmiştik.

Bu son aşamada ise Aşama 2'de çalışan tüm iş kurallarını —yani sipariş durum makinesini, Haversine artı iş yükü tabanlı kurye atama algoritmasını, 4 kullanıcı rolünü ve canlı AJAX takibini— tek satır bozmadan **11 tablolu MySQL / MariaDB InnoDB (PDO)** ilişkisel veritabanına taşıdım. Sistemin son hâlini 78 PHPUnit testi (350 doğrulama, 11 PDO/SQL Injection testi dahil) ve toplam **384 otomatik test**, **PHPStan Seviye 5 (0 hata)**, 19 canlı HTTP smoke testi, 17 API stres testi ve canlı Chrome tarayıcı denetimleriyle doğruladım. Şimdi adım adım veritabanı tasarım kararlarımı, geçiş sürecini, eşzamanlılık çözümlerini, test kanıtlarını ve karşılaştığım sorunları aktarayım.

---

### Slayt 2 — Aşama 3'ün Amacı ve Veritabanı Hedeflerim

Hocam Aşama 3'e başlarken hedefim sadece JSON dosyalarını veritabanına kopyalamak değildi. Veritabanı tasarımını yaparken özellikle dört temel mühendislik hedefine odaklandım:

Birinci hedefim **kalıcılık ve 3NF düzeni**ydi. Aşama 2'deki `storage/*.json` dosyaları prototip için yeterliydi ama veri büyüdükçe tüm dosyayı belleğe okuyup tekrar diske yazmak hem yavaşlıyor hem de ilişkisel bütünlüğü yalnızca PHP kodunun insafına bırakıyordu. Veriyi 11 tablolu InnoDB veritabanına geçirerek geçişli bağımlılıkları ve gereksiz veri tekrarlarını ayıkladım.

İkinci hedefim **ilişkiler ve veritabanı kısıtları**ydı. İş kurallarını yalnızca PHP tarafında değil, veritabanının kendisinde de garantiye almak istedim: `FOREIGN KEY` ile yetim kayıtları, `UNIQUE` ile mükerrer hesap ve aynı siparişe iki kez puan verilmesini, `ENUM` ile geçersiz durum yazımını ve `DECIMAL(10,2)` ile parasal ondalık sapmaları doğrudan veritabanı motorunda engelledim.

Üçüncü hedefim **tutarlılık ve eşzamanlılık**tı. Aynı anda birden fazla kullanıcı sipariş verdiğinde veya mutfak ile müşteri aynı siparişe milisaniye farkla müdahale ettiğinde çakışma olmaması için PDO transaction (`beginTransaction`, `commit`, `rollBack`), koşullu `UPDATE` (iyimser kilitleme) ve atomik SQL sayaçları kurdum.

Dördüncü hedefim ise **tekrar kurulabilirlik**ti. Projeyi sizin bilgisayarınızda veya herhangi bir sunucuda kurarken el ile tek tek SQL yapıştırmak yerine `database/migrations/001..003` geçiş dosyalarını, `php bin/migrate.php` ve `php bin/seed_db.php` komutlarını yazdım; böylece tek komutla tüm şema, indeksler ve örnek veriler eksiksiz ayağa kalkıyor.

---

### Slayt 3 — Mimari: Yalnızca Depolama Katmanı Değişti

Hocam Aşama 1'de tasarım belgesinde bize sorduğunuz çok kritik bir mimari kontrol sorusu vardı: *"Veritabanını değiştirirsek projede hangi dosyalar değişir?"* Bu slayt, o sorunun canlı ve somut kanıtıdır.

Üstte kesikli çerçeve içinde gördüğünüz üç katman —yani tüm ekranlar ve Kontrolcüler (`HomeController`, `AuthController`, `OrderController`, `ApiController`), tüm Servisler (`OrderService`, `OrderStateMachineService`, `HaversineDistanceService`, `PlatformFeatureService`) ve 5 adet Veri Deposu Arayüzü— Aşama 2'den Aşama 3'e geçerken iş kuralı açısından **hiç değişmedi**. Kontrolcüler hâlâ doğrudan SQL yazmaz, doğrudan Repository çağırmaz; yalnızca servislerle konuşur.

Değişen tek yer en alttaki depolama katmanıdır. Sol tarafta Aşama 2'deki 5 adet `Json*Repository` sınıfı ve `JsonStorageHelper` (`flock` + `.tmp`) yer alırken, sağ tarafa aynı 5 arayüzü uygulayan 5 yeni `MySql*Repository` PDO sınıfı, `DatabaseConnection` ve `RepositoryFactory` eklendi.

Burada özellikle çift sürücülü (`RepositoryFactory`) bir yapı kurdum: `.env` dosyasında `DB_DRIVER=mysql` tanımlıysa sistem otomatik olarak MySQL PDO depolarını kullanıyor; eğer bir değerlendirici ortamında `.env` henüz oluşturulmadıysa veya MySQL servisi kapalıysa uygulama çökmek yerine geriye dönük `storage/*.json` yedeğiyle çalışmaya devam ediyor. Bu da hem Dependency Inversion prensibinin hem de geriye dönük test uyumluluğunun en net göstergesi.

---

### Slayt 4 — ER Diyagramı: Eski ve Yeni Hâli Arasındaki Farklar

Bu slaytta Aşama 1 ve 2'deki eski ER tasarımımızla Aşama 3'te teslim ettiğimiz son ER tasarımı arasındaki somut farkları karşılaştırdım.

Sol tarafta gördüğünüz **eski hâlde**, ders şartnamesinin asgari istediği 7 çekirdek varlık vardı: `users`, `restaurants`, `menu_items`, `couriers`, `orders`, `order_items` ve `order_status_log`. O aşamada konumlar yalnızca 2 boyutlu `x, y` ızgara koordinatlarıydı, sadece tek bir kurye teslimat modu vardı; değerlendirme, kurye–müşteri sohbeti, çoklu kayıtlı adres ve puan cüzdanı gibi özellikler henüz ayrı ilişkisel tablolar hâlinde değildi. Ayrıca hangi SQL geçişlerinin uygulandığını takip eden `schema_migrations` tablosu ve raporlama performans indeksleri yoktu.

Sağ taraftaki **yeni Aşama 3 final şemasında** ise:
- **4 yeni platform tablosu** eklendi (`Geçiş 002`): Müşteri değerlendirmeleri (`reviews`), çift yönlü sipariş mesajları (`order_messages`), çoklu kayıtlı adresler (`user_addresses`) ve 1:1 puan cüzdanı (`user_wallets`).
- Mevcut tablolara gerçek Kadıköy enlem/boylam kolonları (`latitude`, `longitude` — `DECIMAL(9,6)`) ve `neighborhood` alanı eklendi; böylece sunucu tarafındaki Haversine ($R = 6371\text{ km}$) hesabı doğrudan veritabanı koordinatlarıyla çalışıyor.
- `orders.delivery_mode` (`courier` / `takeaway`), `restaurants.is_active` (KDS şube aç/kapa), `menu_items.category` & `image_url` ve `order_status_log.actor_label` kolonları eklendi.
- Son olarak `Geçiş 003` ile raporlama ve dağıtım hızını artıran bileşik indeksler ve `schema_migrations` sürüm takip tablosu sisteme dahil edildi.

---

### Slayt 5 — Güncel 11 Tablolu ER Diyagramı ve Tablo İlişkileri

Hocam bu diyagram `database/schema.sql` dosyamızın birebir görsel karşılığıdır; tüm 11 uygulama tablosunu, birincil/tekil/yabancı anahtarlarını ve aralarındaki bütün ilişkileri düz ve kesikli çizgilerle gösteriyor. Düz çizgiler zorunlu yabancı anahtarları (`NOT NULL` / `CASCADE` veya `RESTRICT`), kesikli çizgiler ise boş (`NULL`) olabilen opsiyonel bağlantıları (`SET NULL`) temsil ediyor.

İlişkileri merkezden dışa doğru özetleyeyim:
- **Kullanıcılar (`users`)** sistemin kimlik merkezidir. Bir kullanıcı birden fazla restorana sahip olabilir (`1:N`, restoran silinirse bağlı sil), birden fazla sipariş verebilir (`1:N`), birden fazla teslimat adresi kaydedebilir (`1:N`), değerlendirme ve mesaj yazabilir (`1:N`). Buna karşılık her kullanıcının **tam olarak 1** cüzdanı vardır (`users 1:1 user_wallets` — `user_id` hem birincil hem yabancı anahtardır). Kuryelerle ilişkisi ise **`1:0..1`**dir (`couriers.user_id` tekildir ama boş olabilir; hesapsız filo kuryesi desteklenir ve kullanıcı silinirse `SET NULL` ile kurye geçmişi bozulmaz).
- **Restoranlar (`restaurants`)**, kendi menü ürünlerine (`1:N`, `CASCADE`), gelen siparişlere (`1:N`) ve restoran yorumlarına (`1:N`, `CASCADE`) bağlıdır.
- **Siparişler (`orders`)** işlem merkezidir: müşteri (`users`), restoran (`restaurants`) ve opsiyonel olarak kurye (`couriers`, kesikli çizgi `1:0..N` — Gel-Al siparişinde veya kurye beklerken boş kalabilir) ile bağlanır.
- Bir siparişte birden fazla ürün ve bir ürün de birden fazla siparişte bulunabileceği için **Siparişler ↔ Menü Ürünleri** arasındaki **N:M** ilişki **Sipariş Kalemleri (`order_items`)** ara tablosuyla iki adet `1:N` ilişkisine bölünmüştür (`order_id` `CASCADE`, `menu_item_id` `RESTRICT`).
- Her siparişin çok sayıda durum tarihçesi (`orders 1:N order_status_log`), çok sayıda sohbet mesajı (`orders 1:N order_messages`) ve aynı müşteri için en fazla bir değerlendirmesi (`orders 1:0..1 reviews`, `UNIQUE(order_id, user_id)`) olabilir.

---

### Slayt 6 — Tablolar Ne İşe Yarar? (11 Tablo Özeti)

Bu tabloda 11 tablonun her birinin tekil sorumluluğunu ve temel kısıtlarını özetledim. 3NF prensibine sadık kalarak hiçbir tabloya başka bir varlığın sorumluluğunu yüklemedik:

- **Kullanıcılar (`users`):** 4 rolün (`customer`, `restaurant`, `courier`, `admin`) giriş adı, e-postası, Bcrypt parola özeti ve iletişim bilgisi tutulur. `username` ve `email` tekildir.
- **Restoranlar (`restaurants`):** 7 Kadıköy şubesinin sahibi, sabit enlem/boylam koordinatı, mahallesi ve şubenin anlık sipariş alımına açık/kapalı (`is_active`) durumu saklanır.
- **Menü Ürünleri (`menu_items`):** 27'den fazla yemek/içecek kalemi, kategorisi, `DECIMAL(10,2)` fiyatı, görseli ve KDS mutfak ekranından anlık açılıp kapatılabilen stok durumu (`is_available`) tutulur.
- **Kuryeler (`couriers`):** Kurye filosu, araç tipi, anlık konum, vardiya durumu (`musait`, `mesgul`, `offline`) ve Haversine puanlama algoritmasında kullandığımız `active_orders_count` aktif iş yükü sayacı buradadır.
- **Siparişler (`orders`):** 6 aşamalı durum makinesi (`alindi`..`iptal`), teslimat modu (`courier` / `takeaway`), teslimat koordinatı ve toplam tutar burada saklanır.
- **Sipariş Kalemleri (`order_items`):** Sepetteki her ürünün adet, birim fiyat ve ara toplam anlık görüntüsü tutulur.
- **Durum Tarihçesi (`order_status_log`):** Her sipariş geçişi ve yönetici/sistem eylemi zaman damgası, aktör etiketi ve açıklamasıyla denetim kaydına alınır.
- **Son 4 Platform Tablosu:** `reviews` 3 kırılımlı (lezzet/hız/servis) değerlendirmeleri, `order_messages` kurye–müşteri sohbetini, `user_addresses` kayıtlı çoklu adresleri, `user_wallets` ise Cravelo Puan bakiyesini saklar.

---

### Slayt 7 — Şema Kararları ve Neden Böyle Ayırdık?

Hocam bu slayt *"Bu veritabanı tasarımını yaparken neden böyle düşündün, tabloları neden böyle ayırdın ve belli alanları neden tekrar tuttun?"* sorularının doğrudan cevabıdır.

Öncelikle **InnoDB** depolama motorunu seçtik çünkü MyISAM gibi eski motorlarda ne transaction ne satır düzeyi kilitleme ne de yabancı anahtar zorlaması vardır. Karakter kümesinde **`utf8mb4`** seçtik ki Türkçe harfler (`ğ, ş, ı, İ, ö, ü, ç`) ve arayüzdeki semboller kayıpsız saklansın.

**Tablo ayırma kararlarım şöyle:**
- `user_wallets` tablosunu `users`'tan özellikle ayırdım. Çünkü `users` kimlik tablosudur ve nadiren güncellenir; buna karşılık `user_wallets` her sipariş, her cüzdan yüklemesi ve her değerlendirmede (`+25 Puan`) güncellenir. Bu ikisini ayırmak hem Tek Sorumluluk (SRP) ilkesine uyar hem de yüksek yazma trafiğinde `users` satırlarında gereksiz kilit çekişmesini önler.
- `user_addresses` ayrı tablo çünkü bir müşterinin Ev, İş, Sahil gibi birden fazla adresi vardır; `users` içine `adres1, adres2` sütunları koymak 1NF ihlali olurdu.
- `couriers` ayrı tablo çünkü araç tipi, vardiya ve aktif paket sayısı yalnızca kuryelere aittir; tüm müşteriler ve restoranlar için `users` içinde boş (`NULL`) sütunlar biriktirmek yerine ayrıştırıldı.

**Belli alanların neden bilinçli tekrar tutulduğu (Snapshot) konusu ise çok kritik:**
`order_items` tablosunda `menu_item_id` yabancı anahtarı olmasına rağmen `item_name` ve `unit_price` sütunlarını bilinçli olarak saklıyoruz. Neden? Çünkü bugün `190 ₺` olan *"Adana Zırh Dürüm"* yarın restoranda `250 ₺`'ye zamlanırsa veya adı değişirse, iki ay önce verilmiş siparişin fişi ve restoranın geçmiş gün cirosu **asla değişmemelidir**. Bu bir 3NF ihlali değil, **İşlem Anı Görüntüsü (Point-in-Time Snapshot)** adı verilen zorunlu mali tutarlılık kararıdır. Aynı şekilde `order_status_log.actor_label` ve `order_messages.sender_name` de kullanıcı sonradan adını değiştirse veya silinse dahi geçmiş kayıtların okunabilir kalmasını sağlar.

---

### Slayt 8 — JOIN, Toplama / Gruplama ve İndeksler: Neden Gerekli?

Hocam 3NF normalizasyonun bedeli şudur: Veriyi temiz tutmak için `orders` tablosuna müşteri adını, restoran adını veya kurye adını yazmadık; sadece kimlik numaralarını (`customer_id`, `restaurant_id`, `courier_id`) koyduk. Ancak kullanıcıya ekranı çizerken bu isimlerin tamamı lazım.

Eğer biz 50 siparişi çekip PHP içinde `foreach` döngüsüyle her sipariş için ayrı ayrı müşteri, restoran ve kurye sorgusu atsaydık $1 + 50 \times 3 = 151$ SQL sorgusu çalışırdı — buna **N+1 sorgu problemi** diyoruz. İşte bunu engellemek için `MySqlOrderRepository::getOrderWithDetails()` ve `getCustomerOrdersWithJoin()` metotlarında **4 tabloyu tek bir SQL JOIN sorgusunda** birleştiriyoruz; sipariş kalemlerini de `WHERE order_id IN (?, ?, ?)` ile tek seferde çekiyoruz. Yani 50 sipariş için 151 sorgu yerine sadece 2 sorgu!

Burada özellikle dikkat ettiğim bir nokta: `users` ve `restaurants` için **`INNER JOIN`**, `couriers` için ise **`LEFT JOIN`** kullandım. Çünkü her siparişin mutlaka bir müşterisi ve restoranı vardır (`NOT NULL`), ama **Gel-Al (`takeaway`)** siparişinde veya henüz müsait kurye atanmamış bir siparişte `courier_id NULL` olur. Eğer kuryeye de `INNER JOIN` yazsaydık Gel-Al siparişleri müşterinin ve restoranın ekranından tamamen kaybolurdu!

Alt kutudaki **günlük ciro raporunda (`getDailyReport`)** ise `COUNT(*)` ve `COALESCE(SUM(total_amount), 0)` kullandım. `COALESCE` şart çünkü o gün hiç sipariş yoksa SQL `SUM()` fonksiyonu `0` değil `NULL` döndürür. Ayrıca tarih filtresinde `WHERE DATE(created_at) = :date` **YAZMADIM**; onun yerine `created_at >= :day_start AND created_at < :day_end` yarı-açık aralığını kullandım. Çünkü bir sütunu `DATE()` fonksiyonuyla sarmak MySQL'de indeksi devre dışı bırakıp **Tam Tablo Taramasına (Full Table Scan)** yol açar; aralık sorgusu ise `Geçiş 003`'te oluşturduğumuz `idx_orders_rest_date (restaurant_id, created_at)` bileşik indeksini tam verimle kullanır.

---

### Slayt 9 — Kurulum ve Örnek Veri

Veritabanının değerlendirici bilgisayarında sorunsuz ve tekrarlanabilir biçimde kurulması için kurulum sürecini 4 standart adıma indirdim.

İlk adımda `database/migrations/` altında 3 sıralı SQL geçiş dosyası bulunur: `001` çekirdek 7 tabloyu, `002` platformun 4 tablosunu, `003` ise raporlama ve dağıtım performans indekslerini kurar. İkinci adımda `php bin/migrate.php` çalıştırılır; bu betik önce veritabanı yoksa `utf8mb4` ile oluşturur, `schema_migrations` tablosunu kontrol eder ve yalnızca daha önce uygulanmamış geçiş dosyalarını çalıştırır — yani iki kez üst üste çalıştırılsa bile hata vermez.

Üçüncü adımda `php bin/seed_db.php --fresh` çalıştırıldığında 10 kullanıcı (4 rolün tamamı, doğrulanmış Bcrypt `hash123` parolasıyla), 7 Kadıköy restoranı, 27 menü ürünü, 4 kurye, 4 başlangıç siparişi, 5 sipariş kalemi, 4 denetim kaydı, 3 değerlendirme, 1 mesaj, 3 kayıtlı adres ve 145 cüzdan puanı yüklenir. Normal modda `ON DUPLICATE KEY UPDATE` kullandığı için tekrar çalıştırılabilir (idempotent) yapıdadır.

Güvenlik hijyeni açısından gerçek şifre barındıran `.env` dosyası `.gitignore` içindedir; depoda yalnızca doldurulabilir `.env.example` şablonu bulunur. Ayrıca `bin/migrate.php` ve `bin/seed_db.php` betikleri en başta `PHP_SAPI !== 'cli'` kontrolü yapar; yani birisi tarayıcıdan bu dosyaları açmaya kalkarsa anında HTTP `403` ile engellenir.

---

### Slayt 10 — JSON'dan MySQL'e Veri ve Yapı Dönüşümü

Bu slaytta Aşama 2'deki JSON dosyalarından Aşama 3'teki 11 InnoDB tablosuna geçerken yaptığımız veri tipi ve yapısal normalizasyon dönüşümlerini özetledim.

Üstteki akışta gördüğünüz gibi `storage/*.json` içindeki düz ve iç içe yapılar 3NF kurallarına göre ayrıştırılıp yabancı anahtar, tekillik ve `DECIMAL` kısıtlarıyla 11 InnoDB tablosuna dönüştürüldü.

Dönüşüm tablosundaki 5 temel yapı eşleşmesi şöyle:
1. JSON'daki `true / false` mantıksal değerleri (`is_active`, `is_available`) MySQL'de `TINYINT(1)` olarak modellendi.
2. `orders.json` içindeki her sipariş nesnesine gömülü `items[]` dizisi normalizasyon gereği ayrı `order_items` tablosuna `1:N` yabancı anahtarla açıldı.
3. Değerlendirmelerdeki etiket listesi (`["Sıcacık Geldi", "Süper Hızlı"]`) MySQL 8'in yerel `JSON` sütununda (`tags_json`) saklandı.
4. Tek dosya olan `user_profiles.json` iki ayrı sorumluluk taşıdığı için `user_addresses` (`1:N`) ve `user_wallets` (`1:1`) tablolarına bölündü.
5. JSON dosyalarındaki manuel ID artırımı ve `flock` dosya kilidi, MySQL'de `AUTO_INCREMENT`, PDO Transaction ve Optimistic Locking mekanizmalarına dönüştürüldü.

Sağ alttaki koyu kartın vurguladığı gibi diğer 7 JSON dosyası (`users`, `restaurants`, `menu_items`, `couriers`, `audit_logs`, `reviews`, `messages`) birebir ilgili tablolara karşılık geldi ve Aşama 2 ile Aşama 3 başlangıç verisi birebir `1:1` eşit tutuldu.

---

### Slayt 11 — Geçişi Nasıl Uyguladık? (Kod Katmanı ve Kurulum Akışı)

Hocam önceki slaytta veri yapısının nasıl dönüştüğünü gördük; burada ise *"Bu geçişi kod tarafında ve kurulum sürecinde adım adım nasıl uyguladın?"* sorusunu 3 somut mühendislik adımında netleştirdim:

**Birinci adım — 5 Arayüz ve 5 PDO Deposu:** Aşama 2'de zaten 4 temel Repository arayüzümüz vardı (`Order`, `User`, `Courier`, `Restaurant`). Aşama 3'te yorumlar, mesajlar, adresler, cüzdan ve denetim kayıtlarını da soyutlamak için 5. arayüz olarak `PlatformDataRepositoryInterface`'i çıkardım. Ardından `src/Repository/MySql/` altında bu 5 arayüzü uygulayan 5 yeni PDO sınıfı yazdım; böylece Controller, `OrderService`, durum makinesi ve Haversine sınıflarında tek satır iş kuralı bozulmadı.

**İkinci adım — Çift Sürücü (`RepositoryFactory` & `.env`):** `DatabaseConfig` ve `DatabaseConnection` ile `.env` içinden `DB_DRIVER=mysql` seçildiğinde otomatik MySQL PDO devreye giriyor; `.env` yoksa sistem çökmeden `storage/*.json` + `flock` yedeğiyle çalışmaya devam ediyor. Gerçek MySQL 8.0 entegrasyonu GitHub Actions CI üzerinde her push'ta otomatik doğrulanıyor.

**Üçüncü adım — Şema ve Tekrarlanabilir 1:1 Veri Yükleme:** Burada dürüst bir teknik ayrıntı paylaşayım: Repomuzda `storage/*.json` dosyalarını tek seferlik okuyup aktaran ayrı bir `json-tasi.php` betiği yerine, `php bin/migrate.php` ile `001..003` geçişlerini `schema_migrations`'a işleyip, Aşama 2'deki `bin/seed.php` başlangıç veri setinin **birebir 1:1 aynısını** `ON DUPLICATE KEY UPDATE` ile doğrudan MySQL'e yükleyen `bin/seed_db.php` ve `database/seed.sql` hazırladım. Böylece her değerlendirici ortamında aynı veri tek komutla tekrarlanabilir biçimde kuruluyor.

---

### Slayt 12 — Eşzamanlılık ve Tutarlılık

Hocam gerçek bir yemek sipariş sisteminde en tehlikeli sorun eşzamanlılık çakışmalarıdır (Race Condition). Örneğin tam restoran şefi siparişi `'hazirlaniyor'` butonuna basarken aynı milisaniyede müşteri de `'iptal'` butonuna basarsa ne olur? Veya iki müşteri aynı anda son boş kuryeyi almaya çalışırsa ne olur? Biz bunu arayüzde buton gizleyerek değil, doğrudan veritabanı katmanında 5 aşamalı bir korumayla çözüyoruz:

1. **PDO İşlemi (`BEGIN` — `saveWithTransaction` & `runInTransaction`):** Sipariş başlığı, sipariş kalemleri, kurye ataması ve cüzdan puanı düşümü tek bir ACID transaction içinde yürür. Ara adımlardan biri bile hata verirse `rollBack()` tüm adımları geri alır; veritabanında asla yarım veya yetim sipariş kalmaz.
2. **İyimser Kilitleme — Optimistic Locking (`updateStatusConditional`):** Durum geçişi körü körüne `UPDATE orders SET status = :yeni WHERE id = :id` şeklinde yapılmaz; **`WHERE id = :id AND status = :eski`** koşuluyla yapılır. Az önceki örnekte mutfak ve müşteri aynı `'alindi'` siparişi için yarıştığında, veritabanına ilk ulaşan istek `rowCount() === 1` (`true`) alır; ikincisi artık satır `'alindi'` olmadığı için `rowCount() === 0` (`false`) alır ve çakışma sıfır veri kaybıyla önlenir.
3. **Atomik SQL Sayacı:** Kuryenin aktif paket sayısı PHP'de okuyup +1 yazmak yerine doğrudan `UPDATE couriers SET active_orders_count = active_orders_count + 1` ile artırılır; azaltımda `CASE WHEN active_orders_count > 0 THEN active_orders_count - 1 ELSE 0 END` ile negatif olma engellenir.
4. **Veritabanı Tekillik Kısıtı (`UNIQUE`):** Bir kullanıcı aynı siparişe paralel iki tarayıcı sekmesinden değerlendirme gönderse bile `uk_reviews_order_user(order_id, user_id)` ikincisini `SQLSTATE 23000` ile keser, iki kez `+25 Puan` alınamaz.
5. **Ölçülmüş Kanıtlar:** Sağ tarafta iki gerçek test sonucumuz var: PDO çift geçiş testinde `2 → 1` (yalnız 1 geçiş kazanır); JSON yedek modumuzda ise 5 eşzamanlı iş parçacığıyla 50/50 kayıpsız yazma ve okuyucu-yazıcı yarış testinde korumasız okuyucunun farklı koşumlarda `45–53` boş okumasına karşı `flock(LOCK_SH)` korumalı okuyucunun **0 hata** verdiği kanıtlanmıştır.

---

### Slayt 13 — Veritabanı Test Senaryolarından 3 Örnek

Burada doğrudan `tests/Unit/PdoMySqlRepositoriesTest.php` dosyamızdan çalışan 3 somut veritabanı test senaryosunu göstermek istiyorum. Bu testler yerelde bellek içi PDO SQLite üzerinde anında, GitHub Actions'da ise gerçek `mysql:8.0` sunucusu üzerinde koşuyor:

- **1. Örnek — İşlem & Yabancı Anahtar Geri Alma (`testOrderRepositorySaveWithTransactionCommitsAndRollsBackOnError`):** Önce 2 adet Adana Zırh Dürüm içeren geçerli bir sipariş `saveWithTransaction()` ile kaydedilip onaylanıyor. Hemen ardından ikinci bir sipariş denemesinde veritabanında var olmayan `menu_item_id = 999999` gönderilerek kasıtlı olarak yabancı anahtar (FK) ihlali tetikleniyor. Beklenen sonuç `PDOException` fırlatılması, `rollBack()` ile işlemin kapatılması ve `orders` tablosunda yarım/yetim bir sipariş satırı kalmaması. Test sonucunda `inTransaction() === false` ve `findAll()` tam olarak yalnızca ilk geçerli siparişi (1 kayıt) döndürdü.
- **2. Örnek — 4 Tablo Birleştirme & Günlük Ciro (`testOrderRepositoryJoinQueriesAndDailyReport`):** Aynı güne bir geçerli (`380 ₺`) ve bir iptal (`190 ₺`) sipariş kaydediliyor. Önce `getOrderWithDetails()` ile tek JOIN sorgusunda müşteri adı, restoran adı, kurye adı ve kalemlerin eksiksiz geldiği; ardından `getDailyReport()` çağrısının iptal edilen `190 ₺`'lik siparişi dışlayarak tam `1 sipariş / 380.00 ₺` döndüğü doğrulanıyor.
- **3. Örnek — Eşzamanlı Çift Durum Geçişi Kilidi (`testUpdateStatusConditionalPreventsConcurrentDoubleTransition`):** `'alindi'` durumundaki aynı siparişe önce mutfak `'hazirlaniyor'`, hemen ardından müşteri `'iptal'` isteği gönderiyor. İlk çağrı `true` (`rowCount = 1`), ikinci çağrı `false` (`rowCount = 0`) dönüyor ve veritabanı tekrar okunduğunda durumun tutarlı biçimde `'hazirlaniyor'` kaldığı kanıtlanıyor.

---

### Slayt 14 — Güvenlik, Yedekleme, Felaket Kurtarma ve İstek Bombardımanı

Hocam bu slaytta veritabanı güvenliği, yedekleme, felaket kurtarma ve sürekli istek (AI/bot bombardımanı) konularında **repomuzda gerçekten ne olduğunu ve nelerin bilinçli olarak üretim yol haritasına bırakıldığını** şeffaf biçimde ayırdım:

1. **Parametreli Sorgular & Kimlik Güvenliği:** Tüm MySQL depolarımızda `PDO::prepare()` + `execute()` kullanılır ve `PDO::ATTR_EMULATE_PREPARES => false` zorunludur. Parolalar Bcrypt `password_hash` ile saklanır; her yazma ucu `_csrf_token` / `X-CSRF-Token` doğrular; `GET /logout` kapatılmıştır; her sipariş ve sohbet isteği IDOR sahiplik kontrolünden geçer.
2. **Yedekleme — Yazılım her istekte mi alır, biz mi?** Çok önemli bir mühendislik gerçeği: Sürekli istek gelirken **her HTTP isteğinde veritabanı yedeği ALINMAZ**! Her istekte yedek almaya kalkmak diski saniyeler içinde doldurur, I/O'yu kilitler ve sistemin kendi kendini çökertmesine (self-DoS) yol açar. Yedekleme istek akışından bağımsız, zamanlanmış (`cron`) yapılır. Repomuzda `backup_storage.sh` betiği vardır; bu betik `storage/` JSON deposunu `*.lock` dosyalarını hariç tutarak zaman damgalı `.tar.gz` arşivine alır ve 7 günden eski yedekleri otomatik temizler (`-mtime +7 -delete`) — bunu uygulama değil yönetici veya sunucu cron'u çalıştırır.
3. **Felaket Kurtarma (Disaster Recovery):** Ani elektrik/sunucu kesintisinde InnoDB Redo/Undo günlüğü ve PDO `rollBack()` yarım kayıtları geri alır; JSON tarafında ise `.tmp` + atomik `rename()` 0-bayt dosya bozulmasını önler. Veritabanı tamamen kaybolsa bile şema ve başlangıç verisi `php bin/migrate.php && php bin/seed_db.php` ile saniyeler içinde yeniden kurulabilir.
4. **Sürekli İstek / Bot Bombardımanı & Açık Sınırlarımız:** Repoda oturumsuz `/api/*` istekleri anında `401` ile kesilir, yazma uçları CSRF ister, ürün adedi (`1–99`), mesaj (`≤500` karakter), cüzdan yükleme (`1–1000 ₺`) ve denetim kaydı (`LIMIT ≤200`) sınırlandırılmıştır; ayrıca tarayıcı sekmesi arka plandayken (`document.hidden`) AJAX sorguları durdurulur. **Dürüstçe belirttiğim sınırlarımız ise** şunlardır: Uygulama içi otomatik `mysqldump` zamanlayıcısı ve IP bazlı Rate Limiting (Nginx `limit_req_zone` / Redis) + WAF/CAPTCHA ders kapsamı dışında bırakılmıştır; gerçek canlı üretimde ilk eklenecek sunucu katmanları bunlardır.

---

### Slayt 15 — Veritabanı Bütünlük ve Sorgu Testleri (6 Kanıt)

Bu slaytta doğrudan **PDO / SQL veritabanı katmanında** çalışan 6 kanıtlı bütünlük ve güvenlik testini topladım (`tests/Unit/PdoMySqlRepositoriesTest.php` — 11/11 test, 72 doğrulama):

1. **Yabancı Anahtar (FK) & İşlem Geri Alma:** Var olmayan `menu_item_id = 999999` ile sipariş kaydedilmeye çalışıldığında `PDOException` fırlatıldığı, `rollBack()` çalıştığı ve `orders` tablosunda `0` yetim kayıt kaldığı test edildi.
2. **SQL Injection Payload Testi (Yeni! — `testPreparedStatementsBlockSqlInjectionPayloadsAcrossRepositories`):** Hocam *"SQL Injection'ı sadece mimari olarak mı önledin, yoksa gerçek zararlı payload'larla test ettin mi?"* sorusuna somut kanıt olarak bu birim testi ekledim. `MySqlUserRepository`, `MySqlOrderRepository` ve `MySqlPlatformDataRepository` üzerine doğrudan `' OR '1'='1`, `ahmet_musteri' --`, `'; DROP TABLE users; --`, `' UNION SELECT ...`, zararlı tarih (`2026-04-01' OR '1'='1`) ve zararlı yorum (`Harika'); DROP TABLE reviews; --`) payload'ları gönderildi. Sonuç: `0` veri sızıntısı, hiçbir kullanıcı veya yetkisiz kayıt dönmedi, `users` ve `reviews` tabloları sapasağlam kaldı ve zararlı yorum yalnızca düz metin olarak saklandı.
3. **Eşzamanlı Çift Durum Geçişi Kilidi:** Aynı `'alindi'` siparişine paralel iki durum güncellemesi gönderildiğinde yalnızca ilkinin `true` (`rowCount = 1`), ikincisinin `false` (`rowCount = 0`) aldığı doğrulandı.
4. **Mükerrer Kayıt & Tekil E-Posta Kısıtı:** Aynı kullanıcı adıyla ikinci kayıt açma ve profil güncellemesinde başka kullanıcının (`mustafaguresir@gmail.com` / `lezzet@ornek.com`) e-postasını alma girişimleri engellendi.
5. **Bcrypt Parola & `seed.sql` Doğrulaması:** Düz metin parola tutulmadığı, `database/seed.sql` içindeki Bcrypt özetinin `password_verify('hash123', ...)` ile doğrulandığı ve min 3 karakter kullanıcı adı / min 6 karakter parola sınırları test edildi.
6. **Atomik Cüzdan & Geçersiz Takvim:** Cravelo Puan düşümünün `0` tabanının altına düşmediği ve `2026-02-31` gibi geçersiz bir takvim tarihinin sessizce Mart ayına kaymadan `0 sipariş / 0 ₺` döndüğü doğrulandı.

Bir sonraki slaytta ise veritabanı sorgularının üstündeki **uygulama ve arayüz katmanında** bizzat bulup kapattığımız 6 güvenlik açığını göstereceğim.

---

### Slayt 16 — Bulduğumuz Güvenlik Açıkları: Nasıl Bulduk, Nasıl Kapattık?

Hocam güvenliği yalnızca teorik bir kontrol listesi olarak bırakmadık; kod incelemesi, canlı API stres testi ve canlı tarayıcı denetimleri sırasında projede bizzat **6 somut güvenlik açığı / riski** yakalayıp her birini kalıcı biçimde kapattık ve otomatik testlere bağladık:

1. **IDOR (Başkasının Siparişine & Sohbetine Erişim):** İlk kod incelemesinde sipariş sorgulamada yalnızca "kullanıcı oturum açmış mı" (`isset($_SESSION['user'])`) kontrolü yapıldığını fark ettim. URL'deki `order_id` parametresi `1` yerine `2` yapılarak başka bir müşterinin siparişi ve sohbet geçmişi okunabiliyordu. Bunu kapatmak için `OrderService::assertSessionUserCanAccessOrder()` ve `AuthService::assertCanAccessOrder()` içine sıkı sahiplik kontrolü (`customer_id`, `restaurant_id`, `courier_id` eşleşmesi) ekledim; yetkisiz erişimler artık HTTP `403` ile kesiliyor ve hem `SecurityAndAuthTest` hem canlı HTTP Smoke Test 10 ile doğrulanıyor.

2. **Prototip Zinciri Giriş Açığı & DOM XSS (`public/login.html`):** Round 4 derin güvenlik denetiminde statik giriş ekranındaki `USER_REGISTRY[uLower]` sözlük aramasının JavaScript prototip zincirinden (`constructor`, `__proto__`) geçip demo parolasıyla girişe izin verebildiğini, ayrıca `fillLogin()` ve `handleRegister()` fonksiyonlarında kaçışsız `innerHTML` kullanımı olduğunu yakaladım. Tüm aramaları `Object.prototype.hasOwnProperty.call(USER_REGISTRY, key)` ile korudum, `escapeHtml()` ekledim ve canlı Chrome'da `constructor / hash123` denemesinin reddedildiğini doğruladım.

3. **E-Posta Ele Geçirme (Account Hijack) & `admin` Rol Yükseltme:** Canlı API stres testinde (`S11`) bir müşterinin profil güncellemesi sırasında yöneticinin e-postasını (`mustafaguresir@gmail.com`) kendi üzerine yazmaya çalışması senaryosunu denedik; ayrıca dış kayıt formundan `role=admin` gönderme riskini inceledik. `PlatformFeatureService::updateUserProfile()` ve `MySqlUserRepository::save()` içine mevcut kullanıcı harici benzersiz e-posta doğrulaması, `AuthService::register()` içine ise dış kayıtta yalnızca `customer` rolü kilidi koyarak kapattık.

4. **CSRF Korumasız `GET /logout` & Form Sahteciliği:** Derin denetim turunda (`CRV-01`) çıkış işleminin `GET /logout` üzerinden tetiklenebildiğini gördüm — bu, zararlı bir görsel veya bağlantı ile kullanıcının oturumunun habersiz kapatılmasına (Logout CSRF) yol açabilirdi. `GET /logout` rotasını tamamen kapatıp yalnız `_csrf_token` / `X-CSRF-Token` doğrulamalı `POST /logout` bıraktım ve her giriş sonrası `Session::regenerate()` ile token'ı yeniledim.

5. **KDS Görselinde `javascript:` XSS & Çapraz Şube Müdahalesi:** API stres testinde (`S12` ve `S13`) menü görsel alanına `javascript:alert(1)` zararlı bağlantısı gönderme ve bir restoran yetkilisinin başka bir şubenin menüsünü değiştirme denemeleri yaptık. Görsel URL'sine sıkı şema filtresi (`^(https?://|/img/|img/)`) ve restoran sahiplik kontrolü (`403`) ekleyerek kapattık.

6. **Fiyat / Cüzdan Manipülasyonu, Path Traversal & Web CLI Erişimi:** İstemci tarafında manipüle edilmiş düşük (`0.01 ₺`) veya aşırı (`999 ₺`) birim fiyat, `> 99` adet, cüzdan puanının yalnız tarayıcıda düşmesi, PHP dahili sunucusunda `/../composer.json` üst dizin kaçışı ve `bin/migrate.php` betiğinin tarayıcıdan tetiklenmesi risklerini test ettik. `OrderService::createOrder()` içinde fiyatları ve cüzdan düşümünü sunucu kataloğundan/veritabanından zorunlu hesapladık; `public/index.php`'de `realpath()` ile `public/` dışına çıkışı, `bin/*.php`'de ise `PHP_SAPI !== 'cli'` ile web erişimini `403` ile kapattık.

---

### Slayt 17 — Test Sonuçları

Test sonuçlarımıza toplu baktığımızda 4 ana metrik öne çıkıyor:
- **384 otomatik test** (78 PHPUnit birim/entegrasyon testi — 11 PDO/SQLi testi dahil, 32 bağımsız PHP testi, 59 Python mimari/şartname testi, 215 Node.js arayüz/güvenlik/SQL testi) — tamamı `%100` geçti.
- PHPUnit içinde **350 doğrulama (assertion)** tek koşumda sıfır hatayla tamamlandı.
- **0 hata / 0 başarısız** — yalnızca birim testlerde değil, **PHPStan Seviye 5** statik tip analizinde de `src/` altındaki tüm 59 kaynak dosyada 0 hata aldık.
- Buna ek olarak gerçek çalışan sunucu üzerinde **36 canlı doğrulama** (19 canlı HTTP smoke testi + 17 canlı API stres testi) ve 5 tur canlı Chrome tarayıcı denetimi yaptık.

Ayrıca alt satırda gördüğünüz gibi GitHub Actions CI hattımızda iki ayrı iş koşuyor: biri PHPStan ve tüm otomasyon paketlerini çalıştırırken, diğeri canlı bir **`mysql:8.0` konteyneri** ayağa kaldırıp `php bin/migrate.php`, `php bin/seed_db.php --fresh` ve `PdoMySqlRepositoriesTest.php` testlerini gerçek MySQL sunucusu üzerinde her push'ta doğruluyor. Yerelde ise tek tıkla `TESTLERI_CALISTIR.bat` tüm paketi çalıştırıyor.

---

### Slayt 18 — Bulunan Gerçek Hatalar ve Bilinen Eksikler

Hocam derslerde çok önemli bir ilke vurgulamıştınız: *"Zaten öyle olması gereken yerde hata çıkması (örneğin geçersiz geçişte 400 dönmesi) hata değildir."* Bu slaytta o ayrımı özellikle netleştirdim.

Sağ alttaki koyu kutuda yazdığı gibi: Yoldaki bir siparişi `'hazirlaniyor'`a çevirmeye çalışırken HTTP `400`, başkasının siparişini açmaya çalışırken HTTP `403 IDOR`, sepet boşken HTTP `400` almak uygulama hatası değildir — bunlar sistemin iş kurallarını doğru uyguladığını gösteren beklenen redlerdir.

Sol tarafta ise **gerçekten geçerli ve doğru işlem yaptığımız hâlde yanlış sonuç üreten**, yani çapraz testlerde ve canlı tarayıcı turlarında yakalayıp çözdüğümüz **somut gerçek hatalar** yer alıyor:
1. **`HY093` hazırlıklı sorgu hatası:** `EMULATE_PREPARES = false` açıldığında `MySqlUserRepository` içinde aynı `:q` parametresinin iki kez (`username = :q OR email = :q`) kullanılması gerçek MySQL sürücüsünde `SQLSTATE[HY093]` hatası verdi → ayrık `:uname` ve `:uemail` parametreleriyle düzeltildi.
2. **`seed.sql` parola uyuşmazlığı:** İlk tohum dosyasındaki Bcrypt özeti `'hash123'` yerine `'password'` parolasına aitti; geçerli kullanıcı şifreyle giriş yapamıyordu → gerçek `'hash123'` özeti üretilip otomatik teste bağlandı.
3. **Cüzdan puanı `F5` geri gelmesi:** Cravelo Cüzdan ile ödeme yapıldığında puan yalnız tarayıcıda düşüyor, sayfa yenilenince geri geliyordu → `use_wallet` parametresiyle sunucu tarafında atomik düşüm eklendi.
4. **Ücretsiz teslimat & KDS görsel engeli:** `Lezzet Kebap Salonu` kartında *"Ücretsiz Teslimat"* yazmasına rağmen sepette `15 ₺` kesiliyordu (`0 ₺` olarak eşitlendi); KDS'de boş görsel URL bırakıldığında harici Unsplash yedeği Chrome'da `ERR_BLOCKED_BY_ORB` hatası veriyordu (yerel `img/default-dish.svg` eklendi).
5. **Takvim / 500 & prototip açığı:** `2026-02-31` gibi geçersiz takvim tarihi raporda sessizce Mart ayına kayıyor, bozuk ürün verisi `500 TypeError` atıyor ve statik `login.html`'de `constructor` kelimesi prototip zincirinden geçebiliyordu — tamamı kapatılıp test eklendi.

Sağ üstte ise **bilinen eksiklerimizi** açıkça belirttim: `k6`/`JMeter` ile binlerce kullanıcılık uzun yük testi, OWASP ZAP taraması, IP hız sınırı, otomatik `mysqldump` zamanlayıcısı ve şartname kapsamı dışındaki gerçek POS / ücretli harita API.

---

### Slayt 19 — Kullanıcı Rolleri ve Yaptıkları İşlemler

Sistemimizde `users.role` ENUM sütunuyla birbirinden kesin olarak ayrılmış **4 kullanıcı rolü** var ve her rolün veritabanında okuyup yazabildiği tablolar RBAC + IDOR kurallarıyla sıkı biçimde izole edilmiştir:

1. **Müşteri (`customer` — `ahmet_musteri`, `ayse_musteri`, `mehmet_musteri` ve `/register` ile yeni kayıt olanlar):** 7 restorandan ürün seçer, kupon (`CRAVELO30`, `PIZZA50`, `BURGERFEST`), Gel-Al (`%20`) veya Cravelo Cüzdan ile sipariş verir. Canlı AJAX takip ekranında 5 aşamayı izler; yalnızca `'alindi'` aşamasında iptal edebilir, kurye ile mesajlaşır ve teslim sonrası `+25 Puan` kazandıran değerlendirme yazar. Veritabanında `orders`, `order_items`, `user_addresses`, `user_wallets`, `order_messages` ve `reviews` tablolarına yazar; IDOR sayesinde yalnızca kendi kayıtlarına erişir.
2. **Restoran / Mutfak (`restaurant` — `restoran_lezzet`, `restoran_burger`, `restoran_pizza`):** KDS mutfak ekranında yalnızca kendi şubelerine düşen siparişleri görür; `alindi → hazirlaniyor → hazir` (Gel-Al siparişlerinde `teslim_edildi`) geçişlerini yapar. Yeni yemek ekler/düzenler, anlık stok tükendi/mevcut açıp kapatır, şubeyi açıp kapatır ve günlük ciro raporunu izler. Veritabanında `orders`, `menu_items`, `restaurants` (`is_active`) ve `order_status_log` günceller; başka şubenin menüsüne erişimi `403` ile engellidir.
3. **Kurye (`courier` — `kurye_ali`, `kurye_veli`, `kurye_can`):** Haversine + `2 × AktifSipariş` algoritmasıyla kendisine atanan görevleri görür; `hazir → yolda → teslim_edildi` geçişlerini yapar. Vardiya durumunu (`musait` / `mesgul` / `offline` — üzerinde aktif paket varken çevrimdışı olamaz!) ve konumunu günceller, müşteriyle mesajlaşır. Veritabanında `orders`, `couriers` (teslimde `active_orders_count - 1`) ve `order_messages` tablolarını günceller.
4. **Sistem Yöneticisi (`admin` — `admin_mustafa`):** Tüm 11 tabloya tam denetim erişimi olan tek yetkili roldür; dışarıdan kayıt formuyla asla `admin` hesabı açılamaz.

---

### Slayt 20 — Yönetici Komuta ve Denetim Paneli

Yönetici paneline özel bir sayfa ayırdım hocam, çünkü veritabanımızdaki 11 tablonun tüm operasyonel görünürlüğü tek bir komuta merkezinde burada birleşiyor. Sol tarafta canlı çalışan Cravelo Yönetici Komuta Merkezi ekran görüntümüz var.

Yönetici panelinde (`admin_mustafa`) 5 kritik işlem yapılır ve her birinin veritabanında somut karşılığı vardır:
1. **Çok Boyutlu Ciro & Sipariş Analitiği (`PlatformFeatureService::getAdminAnalytics`):** `orders` ve `restaurants` tablolarını okuyarak restoran bazlı ciro sıralamasını, 6 sipariş durumunun dağılımını (`alindi`..`iptal`) ve Kurye vs. Gel-Al teslimat modu kırılımını hesaplar (CSV dışa aktarma destekli).
2. **Canlı Kurye Filosu & Manuel Yeniden Atama:** Tüm kuryelerin Haversine + iş yükü puanlarını gösterir. Yönetici bir siparişi başka kuryeye yeniden atadığında, tek bir **PDO Transaction** içinde `orders.courier_id` güncellenir, eski kuryenin `couriers.active_orders_count` değeri 1 azaltılır ve yeni kuryeninki 1 artırılır. Ayrıca Gel-Al bir siparişe kurye atanmaya çalışılırsa sunucu bunu HTTP `400` ile engeller.
3. **Şube Aç/Kapa ve Sipariş Müdahalesi:** `restaurants.is_active` sütunu anlık güncellenir; kapatılan şube müşteri ekranında *"ŞU AN KAPALI"* rozetiyle siparişten kilitlenir. Yönetici takılan siparişleri ilerletebilir veya ilk aşamada iptal edebilir.
4. **Gerçek Zamanlı Denetim Günlüğü (`order_status_log`):** Sistemdeki her sipariş, durum geçişi, kurye ataması, değerlendirme ve cüzdan yüklemesi zaman damgası, aktör ve detayıyla canlı akış hâlinde izlenir.
5. **Canlı Rol Önizleme & Güvenlik Kilidi:** Yönetici tek tıkla Müşteri, KDS veya Kurye ekranlarını inceleyip Yönetici Merkezine dönebilir; herhangi bir müşteri veya kuryenin `admin_analytics` ucunu çağırma denemesi HTTP `403 Forbidden` ile reddedilir.

---

### Slayt 21 — Demo Akışı

Canlı demoda 5 kısa adımda sistemin uçtan uca 8 veritabanı tablosunu nasıl tetiklediğini gösterebilirim:
1. **Giriş (`users`):** `/login` ekranında CSRF doğrulamalı giriş yapılır (`ahmet_musteri` / `hash123` veya yeni müşteri kaydı).
2. **Sipariş & Kupon/Cüzdan (`orders`, `order_items`, `user_wallets`):** `Lezzet Kebap Salonu` seçilir, `CRAVELO30` kuponu veya Cravelo Cüzdan uygulanarak sipariş verilir; sunucuda fiyat, indirim, cüzdan puanı düşümü ve en uygun kurye (Veli Demir — skor `1.31 < 4.71`) tek işlemde kaydedilir.
3. **Mutfak KDS (`menu_items`, `orders`, `order_status_log`):** `restoran_lezzet` ile giriş yapılıp sipariş `Hazırlanıyor → Hazır` yapılır, menüde stok aç/kapa ve yeni ürün ekleme gösterilir.
4. **Kurye Atama & Teslim (`couriers`, `orders`, `order_messages`):** Kurye hesabıyla sipariş `Yolda → Teslim Edildi` yapılır, kuryenin aktif iş yükü 1 düşer ve müşteriyle sohbet gösterilir.
5. **Rapor & Veritabanı (`order_status_log`, MySQL):** `admin_mustafa` panelinde günlük ciro artışı, denetim kayıtları ve veritabanındaki güncel satırlar doğrudan doğrulanır.

---

### Slayt 22 — Canlı Uygulama Ekranları (4 Rol)

Burada 4 farklı rolün canlı çalışan ekran görüntülerini tek bakışta topladım. Sol üstte **Müşteri Portalı** (koyu tema, restoran kartları, kupon/sepet ve canlı takip), sağ üstte **Restoran Mutfak Ekranı (KDS)** (canlı sipariş akışı, günlük ciro ve anlık menü stok yönetimi), sol altta **Kurye Kokpiti** (Haversine + iş yükü puan dökümü, vardiya ve teslimat adımları), sağ altta ise **Yönetici Komuta Merkezi** (filo, ciro grafikleri ve denetim günlüğü) yer alıyor.

Bu 4 ekranın tamamı tek giriş noktası `public/index.php` ve `/api/*` AJAX uçları üzerinden, arka planda `RepositoryFactory` aracılığıyla doğrudan MySQL PDO tablolarıyla (veya `.env` yoksa JSON yedeğiyle) eşzamanlı haberleşiyor.

---

### Slayt 23 — Canlı Veritabanı ve PDO Doğrulama Kanıtı

Hocam bu slayt, anlattığım her veritabanı iddiasının doğrudan **terminalden alınmış somut doğrulama kanıtıdır**.

Sol taraftaki terminal ekranında `vendor/bin/phpunit tests/Unit/PdoMySqlRepositoriesTest.php --testdox` komutunun birebir çıktısı yer alıyor: 11 PDO testinin tamamı (`72 assertion`) geçti — özellikle vurgulanan 11. satırda **`Prepared statements block sql injection payloads across repositories`** testi yeşil onaylıdır. Hemen altında tam PHPUnit paketi (**78 test, 350 assertion**, toplam **384/384 otomatik test**), **PHPStan Seviye 5 (`59/59` dosya, 0 hata)** ve GitHub Actions üzerinde canlı `mysql:8.0` konteyneriyle çalışan `bin/migrate.php` + `bin/seed_db.php --fresh` doğrulaması görülüyor.

Sağ üstte 11 InnoDB tablomuzun ve `schema_migrations` (`3` sürüm) tablosunun birebir tohum envanteri, sağ altta ise bu koşumda doğrulanmış 5 kritik SQL çıktısı yer alıyor: 4-tablo `JOIN` (`getOrderWithDetails` — Ahmet Yılmaz, Lezzet Kebap Salonu, Ali Kaya [Rıhtım], 1 satır / 2× Adana), iptal hariç günlük ciro (`380.00 ₺`), SQL Injection savunması (`0` sızıntı), eşzamanlı çift durum geçiş kilidi (`1` satır vs. `0` satır) ve yabancı anahtar `rollBack()` (`0` yetim satır).

---

### Slayt 24 — Süreç Nasıl Gitti ve Hangi Sorunlarla Karşılaştım?

Projeyi bireysel olarak Aşama 1'den Aşama 3'e planlı, test odaklı ve belgeli biçimde yürüttüm: Gereksinim ve mimari tasarım → katmanlı saf PHP 8.2+ geliştirme → 5 tur canlı Chrome tarayıcı denetimi, 17 API stres testi, PHPStan L5 ve 384 otomatik test → 7/7 güncel dokümantasyon ve canlı `mysql:8.0` CI hattı.

Sağ tarafta geliştirme sürecinde bizzat karşılaştığım ve çözdüğüm **5 somut teknik sorunu** paylaştım:
1. **`couriers.user_id` boş (`NULL`) veri dönüşümü:** MySQL'de hesapsız kuryenin `user_id` kolonu `NULL` geldiğinde `Courier::fromArray()` içindeki yedek kural yanlışlıkla kurye `id`'sini `user_id` olarak atıyordu → `MySqlCourierRepository::hydrate()` içine açık `NULL` dönüşümü yazılarak düzeltildi.
2. **PHPStan bellek ve geri alma uyarısı:** PHPStan varsayılan 128M bellek sınırına takıldı ve `catch` içindeki `inTransaction()` kontrolünü ölü dal olarak raporladı → `--memory-limit=512M` ve güvenli `try/catch` geri alma bloğu uygulandı.
3. **`F5` ile çift sipariş & çıkış yarışı:** Sipariş sonrası sayfayı yenileyince POST tekrarını önlemek için PRG (`303 Redirect`) + tek seferlik Flash mesaj, çıkış sırasında arka plan AJAX isteklerinin `401` uyarısı üretmemesi için de logout bayrağı eklendi.
4. **XAMPP alt dizin `404` sorunu:** Proje `localhost/yemek-kurye-sistemi/` altında açıldığında sabit `/login` yolları kırılıyordu → `Request::detectBasePath()` ile her ortamda çalışan dinamik yol çözümleyici geliştirildi.
5. **Mobil `390px` üst bar taşması:** Canlı mobil tarayıcı testinde KDS, Kurye ve Yönetici ekranlarında `Çıkış Yap` düğmesi ekran dışına taşıyordu → responsive CSS kırılımlarıyla 4 rolün tamamı `390px` içine sığdırıldı.

---

### Slayt 25 — Yapay Zekâdan Nasıl Faydalandık?

Yapay zekâ araçlarını mimari/şema taslakları, hata ayıklama, canlı tarayıcı denetimi, regresyon test yazımı ve dokümantasyon tutarlılığı için teknik danışman olarak kullandım. Ancak sol alttaki koyu kutuda yazdığı gibi çok net bir kural uyguladım: **Hiçbir yapay zekâ önerisi ders şartnamesinden, PHPStan Seviye 5'ten ve otomatik testlerden geçmeden kabul edilmedi.** Tüm kararları gerekçeleriyle `docs/ai-gunlugu.md` dosyasına işledim.

Sağ tarafta günlükten üç somut vaka kategorisi var:
- **Yanıldı:** Yapay zekâ Aşama 2'de şartnameye aykırı biçimde SQLite/PDO kurmayı önerdi; Aşama 3'te ise hazırlıklı sorguda aynı `:q` parametresini iki kez kullanarak MySQL `HY093` hatasına ve `seed.sql`'de `'hash123'` yerine `'password'` Bcrypt özetine yol açtı — hepsi inceleme ve testle yakalanıp düzeltildi.
- **Reddedildi:** Aşama 3'te `Json*Repository` sınıflarını tamamen silme önerisi ve yönlendirmelerde sabit `/login` kökü kullanma önerisi reddedildi; bunun yerine çift sürücülü `RepositoryFactory` ve dinamik `Request::detectBasePath()` uygulandı.
- **Değiştirildi:** 2D Öklid mesafesi küresel Haversine ($R=6371\text{ km}$) + `2 × AktifSipariş` formülüne; düz `file_put_contents()` `flock(LOCK_EX)` + `.tmp` + atomik `rename()` yapısına; yüzeysel oturum kontrolü ise IDOR sahiplik denetimine dönüştürüldü.

---

### Slayt 26 — Proje Boyunca Neler Yaptım, Ne Tecrübe Ettim?

Üç aşamalık yolculuğu özetlediğimde: Aşama 1'de sağlam gereksinim analizi, UML/ER diyagramları ve State/Strategy desenlerini kurdum; Aşama 2'de saf PHP 8.2+ ile çalışan, `flock` korumalı JSON prototipini ve 4 rol panelini hayata geçirdim; Aşama 3'te ise 11 tablolu InnoDB veritabanı, 3 migration, 5 PDO deposu, 384 test, PHPStan Seviye 5 ve canlı MySQL 8.0 CI ile üretim kalitesinde son ürüne ulaştım.

Bu süreçte edindiğim en büyük 4 mühendislik tecrübesi:
1. Başta doğru kurulan **Repository arayüzü** sonraki aşamayı zahmetsiz kılıyor — depoyu tamamen değiştirdik, servisler tek satır bozulmadı.
2. **Veritabanı kısıtları** (`FK`, `UNIQUE`, `DECIMAL`, `ENUM`) uygulama kodunun gözden kaçırabileceği hataları en alt katmanda yakalıyor.
3. **Eşzamanlılık** arayüzde buton gizleyerek değil, veritabanı katmanında (Transaction ve Optimistic Locking) çözülmelidir.
4. **Yapay zekâ** hızı ciddi biçimde artırıyor ama mimari sınırları koruma ve doğrulama sorumluluğu tamamen geliştiricidedir.

Sağ altta ise yolunda gitmeyen ve ders çıkardığım noktaları (yerel Windows PHP'de `mbstring`/`PDO` uzantılarının kapalı gelmesi, ilk `seed.sql` Bcrypt özetinin ve harici Unsplash yedeğinin canlı testte yakalanması, ön yüz–arka yüz kupon/cüzdan farklarının tarayıcı QA ile sıfırlanması ve uzun süreli `k6`/`JMeter` yük testi ile WAF/Rate-Limit'in üretim adımına ayrılması) açıkça özetledim.

---

### Slayt 27 — Teşekkürler

Dinlediğiniz ve zaman ayırdığınız için çok teşekkür ederim hocam. Cravelo'nun tüm kaynak kodları, 11 tablolu SQL şeması, `001..003` migration ve seed betikleri, 7 adet resmi proje belgesi ve 384 testlik doğrulama paketi GitHub deposunda eksiksiz ve çalışır durumda hazır. İsterseniz şimdi canlı uygulama üzerinden demo yapabilir veya veritabanı sorguları ve mimari kararlar hakkında sorularınızı yanıtlayabilirim.
