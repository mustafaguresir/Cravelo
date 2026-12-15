# Cravelo — Yazılım Gereksinim Şartnamesi (SRS)
## Software Requirements Specification — IEEE 830 Standardı

**Ders:** PHP Programlama – Tasarım ve Mimari (Aşama 1–3 Final)  
**Proje Adı:** Cravelo (Food Delivery & Smart Courier Dispatch System)  
**Doküman Sürümü:** 3.0.0 (Aşama 3 MySQL/MariaDB PDO Final Uyumu)  
**Tarih:** 15 Aralık 2026  
**Geliştirici (Bireysel Proje):** Mustafa Güreşir (`@mustafaguresir` — Proje Yöneticisi, Yazılım Mimarı & Full-Stack Geliştirici)

---

## 1. Giriş (Introduction)

### 1.1 Dokümanın Amacı
Bu Yazılım Gereksinim Şartnamesi (SRS), **Cravelo Yemek Sipariş ve Kurye Takip Sistemi**'nin fonksiyonel ve fonksiyonel olmayan tüm isterlerini, sistem aktörlerini, çekirdek durum makinesi kurallarını, Haversine küresel mesafe atama algoritmasını ve veri saklama kısıtlamalarını IEEE 830 standartlarına uygun olarak tanımlar.

### 1.2 Proje Kapsamı
Cravelo; Müşteri, Restoran, Kurye ve Yönetici olmak üzere 4 temel aktörün etkileşimde bulunduğu, sipariş aşamalarını katı bir **Durum Makinesi (State Machine)** ile yöneten, kurye atamasını küresel coğrafi mesafe (**Haversine formülü**) ve kurye iş yükü katsayısıyla optimize eden ilişkisel bir web platformudur.

### 1.3 Kapsam Sınırları (Constraints & Boundaries)
Dersin resmi şartnamesi uyarınca sistemin sınırları kesin olarak çizilmiştir:
- **Harita Servisi:** Canlı Google Maps API vb. ücretli dış harita servisleri kullanılmaz; İstanbul'un sabit mahalle koordinatları (Kadıköy Moda, Kadıköy Rıhtım, Fenerbahçe, Beşiktaş vb.) ve 30x30 şematik ızgara kullanılır.
- **Canlı GPS:** Kurye anlık GPS takibi yapılmaz; kurye koordinatları mahalle/ızgara konumları üzerinden tutulur.
- **Ödeme Altyapısı:** Gerçek banka sanal POS veya kart ödeme gateway entegrasyonu yoktur; simüle edilmiş sipariş tamamlama kullanılır.

---

## 2. Genel Sistem Tanımı (Overall Description)

### 2.1 Kullanıcı Rolleri ve Yetki Matrisi (RBAC)

| Rol Adı | Sistemdeki Karşılığı | Temel Yetkileri |
|---|---|---|
| **Müşteri (Customer)** | `role = 'customer'` | Restoran menülerini inceleme, sepete ürün ekleme, sipariş verme, siparişini sayfa yenilemeden canlı takip etme, hazırlanmadan önce iptal etme. |
| **Restoran (Restaurant)** | `role = 'restaurant'` | Gelen siparişleri görme, siparişi "Hazırlanıyor"a alma, paket hazır olunca "Hazır" durumuna getirme (otomatik kurye tetiklenir), günlük satış ve ciro raporunu izleme. |
| **Kurye (Courier)** | `role = 'courier'` | Üzerine atanan siparişleri listeleme, yola çıkınca "Yolda" durumuna getirme, teslim edince "Teslim Edildi" olarak onaylama, canlı iş yükünü izleme. |
| **Yönetici (Admin)** | `role = 'admin'` | Tüm restoran, kurye ve siparişleri izleme, kurye filosu iş yükü optimizasyonunu denetleme, `order_status_log` denetim tarihçesini inceleme. |

### 2.2 Kullanıcı Hikâyeleri (User Stories - US)

* **US-01 (Müşteri Sipariş & Canlı Takip):**  
  *Bir müşteri olarak*, lezzetli yemekleri seçebilmek, sepetime ekleyebilmek, adresimi seçip sipariş verebilmek ve siparişimin aşamalarını (`alindi ➔ hazirlaniyor ➔ hazir ➔ yolda ➔ teslim_edildi`) harita üzerinde yalnızca siparişimi getiren kuryeyi görerek sayfa yenilemeden canlı izlemek istiyorum.  
  *Kabul Kriterleri:* Yeni sipariş mutlaka `alindi` durumuyla başlar (FR-01). Mutfak hazırlığına geçmeden önce iptal edilebilir (FR-03). Hazırlanan sipariş iptal edilemez (FR-03). Canlı takip F5 gerekmeden anlık senkronize olur (FR-12).

* **US-02 (Restoran Mutfak & Hazırlık):**  
  *Bir restoran yetkilisi olarak*, gelen siparişleri mutfak ekranımda görebilmek, yemeği pişirmeye aldığımda durumunu "Hazırlanıyor", kurye çağırmak için paketlendiğinde "Hazır" olarak ilerletebilmek ve gün sonu ciromu takip etmek istiyorum.  
  *Kabul Kriterleri:* Sipariş durumları sırasız atlanamaz (FR-01). Pişen yemek iptal edilemez (FR-03). Paket hazır olunca sistem kurye atamasını tetikler (FR-05, FR-06).

* **US-03 (Kurye Teslimatı & Akıllı Atama):**  
  *Bir kurye olarak*, restoran mesafeme ve anlık iş yüküme göre bana en adil ve en uygun siparişlerin otomatik atanmasını, paketi restorandan aldığımda "Yolda", kapıda müşteriye verdiğimde "Teslim Edildi" durumuna getirebilmeyi istiyorum.  
  *Kabul Kriterleri:* Kurye seçimi Haversine mesafesi ve iş yükü puanlama formülüyle ($Puan = Mesafe + 2 \times Aktif$) yapılır (FR-04, FR-05, FR-06). Yoldaki sipariş geriye mutfağa dönemez (FR-02).

* **US-04 (Yönetici Denetimi & Güvenlik):**  
  *Bir sistem yöneticisi olarak*, tüm sipariş akışını ve kurye filosunu denetleyebilmek, kullanıcı parolalarının şifreli tutulmasını ve müşterilerin başkalarının siparişlerine yetkisiz erişememesini (IDOR) güvenceye almak istiyorum.  
  *Kabul Kriterleri:* Parolalar `password_hash` ile Bcrypt şifrelenir (FR-15). IDOR saldırıları 403 Forbidden ile engellenir (NFR-01). Veritabanısız depolamada veriler `flock(LOCK_EX)` ile atomik saklanır (FR-08, FR-09).

### 2.3 Mimari Tasarım Prensipleri
- **Katmanlı Mimari (Layered Architecture):** `Router → Controller → Service → Repository → Model/Database`.
- **Katman Atlaması Yasağı:** Controller asla doğrudan SQL yazamaz veya Repository ile konuşamaz; mutlaka Service katmanını çağırır.
- **Veri Yalıtımı:** JSON (`Json*Repository`) katmanından MySQL/MariaDB (`MySql*Repository`) PDO katmanına geçildiğinde yalnızca `src/Repository/` altındaki somut sınıflar ve `RepositoryFactory` devrededir; Controller, Service ve durum makinesi iş kodu değişmez.

---

## 3. Fonksiyonel Gereksinimler (Functional Requirements - FR)

### 3.1 Sipariş Durum Makinesi (State Pattern)
* **FR-01 (Sıralı Durum Akışı):** Sipariş durumu yalnızca şu sırada ilerleyebilir:  
  $$\text{alındı} \longrightarrow \text{hazırlanıyor} \longrightarrow \text{hazır} \longrightarrow \text{yolda} \longrightarrow \text{teslim edildi}$$
* **FR-02 (Geçersiz Geçişlerin Kesin Reddi):** "Yolda" durumundaki bir sipariş geriye "hazırlanıyor" veya "alındı" durumuna alınamaz. Böyle bir istek geldiğinde sistem `InvalidOrderTransitionException` fırlatmalı ve HTTP `400 Bad Request` yanıtı vermelidir *(Sunum Kanıtı 1)*.
* **FR-03 (Koşullu İptal Yetkisi):** Müşteri yalnızca sipariş "alındı" aşamasındayken siparişi iptal edebilir. Restoran mutfakta yemeği "hazırlanıyor" aşamasına aldıktan sonra iptal butonu arayüzde kilitlenmeli, API üzerinden gelen istekler HTTP `400` ile reddedilmelidir.

### 3.2 Akıllı Kurye Atama Algoritması (Strategy Pattern & Haversine)
* **FR-04 (Haversine Küresel Mesafe Hesabı):** Dünya yarıçapı $R = 6371\text{ km}$ kabul edilerek restoran ile kurye arasındaki küresel büyük daire mesafesi `HaversineDistanceService` tarafından hesaplanmalıdır:
  $$d = 2R \arcsin\left(\sqrt{\sin^2\left(\frac{\Delta\phi}{2}\right) + \cos\phi_1 \cos\phi_2 \sin^2\left(\frac{\Delta\lambda}{2}\right)}\right)$$
* **FR-05 (Ağırlıklı Kurye Puanlama Formülü):** Sistem müsait kuryeler arasından en uygun olanı şu formülle seçmelidir:
  $$\text{Puan} = \text{Mesafe (km)} + 2 \times \text{Aktif Sipariş Sayısı}$$
  *Kural:* En düşük puana sahip kurye seçilir.
* **FR-06 (Kurye Seçim Test Doğrulaması):** Yakında ama meşgul olan Kurye Ali ($0.71\text{ km}$, 2 sipariş $\rightarrow$ Puan: 4.71) yerine, daha uzakta ama boşta olan Kurye Veli ($1.31\text{ km}$, 0 sipariş $\rightarrow$ Puan: 1.31) seçilmelidir *(Sunum Kanıtı 2)*.
* **FR-07 (Müsait Kurye Yoksa Bekleme Kuyruğu):** Bölgede müsait kurye yoksa sistem `NoAvailableCourierException` fırlatmalı, sipariş hazır kuyruğunda bekletilmeli ve HTTP `409 Conflict` dönmelidir.

### 3.3 Veritabanı ve Atomik İşlemler (Repository & Unit of Work)
* **FR-08 (Asgari 7 Tablo — Aşama 3'te 11 Tablo):** Sistem ilişkisel 3NF MySQL/InnoDB şemasında asgari 7 çekirdek tablo (`users`, `restaurants`, `menu_items`, `orders`, `order_items`, `couriers`, `order_status_log`) ve 4 ek platform tablosu (`reviews`, `order_messages`, `user_addresses`, `user_wallets`) olmak üzere toplam 11 tablo barındırır (`database/schema.sql`).
* **FR-09 (PDO Transaction Bütünlüğü):** Sipariş kaydı oluşturulurken `orders`, `order_items` ve `order_status_log` tablolarına yazma işlemi PDO `beginTransaction()`, `commit()` ve `rollBack()` bloğu içinde atomik olarak gerçekleştirilmelidir (`saveWithTransaction`).
* **FR-10 (Çoklu SQL JOIN):** Sipariş detayları; sipariş, müşteri, restoran, kurye ve menü kalemleri olmak üzere 5 tablo `JOIN` edilerek tek seferde çekilmelidir (`getOrderWithDetails`).
* **FR-11 (Eşzamanlı Kurye Seçimi Koruması):** İki siparişin aynı kuryeyi aynı anda kapmasını önlemek için kurye atamasında koşullu SQL UPDATE kullanılmalıdır:
  `UPDATE couriers SET active_orders_count = active_orders_count + 1 WHERE id = :id AND status = 'musait'`.

### 3.4 Kullanıcı Arayüzü ve Canlı Senkronizasyon (AJAX)
* **FR-12 (Sayfa Yenilemesiz Canlı Takip):** Müşteri canlı sipariş takip paneli, restoran durum güncellediğinde F5 yapılmaksızın 5 saniyelik AJAX polling (`craveloApiFetch`) ile anlık olarak güncellenmelidir *(Sunum Kanıtı 3)*.
* **FR-13 (Restoran Günlük Satış Raporu):** Restoran mutfak panelinde o gün teslim edilen siparişlerin toplam adedi ve toplam cirosu dinamik olarak raporlanmalıdır (`getDailySummary` / `getDailyReport`).
* **FR-14 (Kota Gereksinimi):** Sistem en az 3 restoran ve toplamda en az 10 ürün içermelidir (Projemizde 7 restoran ve 27 ürün aktiftir).
* **FR-15 (Parola Güvenliği ve Rol Kilidi):** Kullanıcı parolaları `password_hash()` (Bcrypt) ile şifrelenmeli, kayıt ekranından yalnızca `customer` rolü açılabilmeli ve tek yetkili yönetici hesabı (`admin_mustafa`) tohum verisiyle korunmalıdır.
* **FR-16 (Girdi Sınır Değerleri):** Kayıt sırasında 3 karakterden kısa kullanıcı adı ve 6 karakterden kısa parola reddedilmeli; geçerli sınır değerleri kabul edilmelidir.

---

## 4. Fonksiyonel Olmayan Gereksinimler (Non-Functional Requirements - NFR)

| Kod | Kategori | Gereksinim Açıklaması |
|---|---|---|
| **NFR-01** | **IDOR & Erişim Güvenliği** | Müşteriler başka kullanıcıların siparişlerine URL/API manipülasyonu ile erişememelidir (`403 Forbidden`); tüm sorgularda PDO Native Prepared Statements (`EMULATE_PREPARES = false`) ve CSRF koruması aktif olmalıdır. |
| **NFR-02** | **RBAC & Parola Güvenliği** | Yönetici (`admin`), restoran (`restaurant`), kurye (`courier`) ve müşteri (`customer`) rolleri katı biçimde izole edilmeli; parolalar yalnızca `password_hash` (Bcrypt) ile saklanmalıdır. |
| **NFR-03** | **Performans & Veri Bütünlüğü** | Veritabanında 3NF ve InnoDB Foreign Key/Cascade kuralları uygulanmalı, sık sorgulanan sütunlarda indeks (`idx_orders_status`, `idx_orders_rest_date`, `uk_reviews_order_user`) bulunmalı ve yerel AJAX yanıtları 200 ms altında dönmelidir. |
| **NFR-04** | **Taşınabilirlik** | Kod tabanı PSR-4 otomatik yükleme standardına uymalı, hiçbir dosyada `require_once` spagettisi bulunmamalıdır. |
| **NFR-05** | **Kullanılabilirlik** | Arayüz modern renk paleti, koyu/açık tema desteği, termal durum göstergeleri ve mobil uyumlu responsive ızgara yapısına sahip olmalıdır. |

---

## 5. Şartnamede İstenen 3 Zorunlu Kanıt Matrisi

| Kanıt No | Resmi Şartname Kriteri | Sistemdeki Teknik Çözüm | Otomatik Test Dosyası |
|:---:|---|---|---|
| **Kanıt 1** | Geçersiz durum geçişinin reddi (Yolda $\rightarrow$ Hazırlanıyor engeli) | `OnWayState` ve `OrderStateMachineService` HTTP 400 döner. | `tests/verify_system.py::test_proof_1` |
| **Kanıt 2** | İki kurye arasında doğru seçimi gösteren birim testi | Haversine + iş yükü formülüyle Kurye Veli (Puan: 1.31) seçilir. | `tests/verify_system.py::test_proof_2` |
| **Kanıt 3** | Müşteri panelinin sayfa yenilemeden güncellenmesi | `public/js/state.js` ve AJAX polling mekanizması. | Canlı Web Arayüzü & Playwright Testi |

---

## 6. Risk Tablosu ve Önlem Planı

| Risk No | Risk Tanımı | Olasılık | Etki | Teknik Önlem Planı |
|:---:|---|:---:|:---:|---|
| **R-1** | **Race Condition (Kurye Çakışması):** İki siparişin aynı anda aynı kuryeye atanması | Yüksek | Yüksek | Koşullu SQL `UPDATE couriers SET active_orders_count = active_orders_count + 1 WHERE id = :id AND status = 'musait'` ve PDO Transaction. |
| **R-2** | **Durum İhlali:** Yetkisiz sırayla durum atlatma isteği gönderilmesi | Yüksek | Yüksek | State Deseni ile `InvalidOrderTransitionException` fırlatılması ve HTTP 400 yanıtı. |
| **R-3** | **Erken/Geç İptal Riski:** Mutfak yemeği pişirirken müşterinin siparişi iptal etmesi | Orta | Yüksek | `PreparingState` aşamasından itibaren iptal yetkisinin hem arayüzde hem API'de kilitlenmesi. |
| **R-4** | **Kurye Havuzunun Tükenmesi:** Yoğun saatte müsait kurye kalmaması | Orta | Yüksek | Siparişin hazır kuyruğunda bekletilmesi (`409 Conflict`), ilk teslimatla birlikte otomatik tetiklenmesi. |
| **R-5** | **Mimari İhlal (Katman Atlama):** Controller içine SQL yazılması veya Serviste HTML üretilmesi | Yüksek | Orta | Katman sorumluluk tablosunun uygulanması ve Interface soyutlaması. |
| **R-6** | **AJAX Sunucu Yükü:** Sık polling sorgularının veritabanı bağlantısını veya JSON dosyalarını kilitlemesi | Orta | Orta | Polling aralığının 3-5 saniyeye çekilmesi, arka plan sekmesinde (`document.hidden`) durdurulması ve indekslenmiş hafif durum sorgularının (`idx_orders_status`, `idx_orders_rest_date`) kullanılması. |
