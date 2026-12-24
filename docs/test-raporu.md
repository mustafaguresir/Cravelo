# Cravelo — Aşama 3 Kapsamlı Test ve Doğrulama Raporu

**Proje Adı:** Cravelo — Yemek Sipariş ve Akıllı Kurye Atama Sistemi  
**Geliştirici (Bireysel Proje):** Mustafa Güreşir (`mustafaguresir@gmail.com`)  
**Aşama:** Aşama 3 (MySQL/MariaDB PDO İlişkisel Sürüm + Tam Geriye Dönük JSON Desteği)  
**Son Test Koşumu Özeti:** **384 / 384 Otomatik Test Başarılı**, **PHPStan Seviye 5: 0 Hata**

---

## 1. Test Paketleri ve Gözlenen Koşum Sonuçları

Tüm otomatik testler yerel Windows PHP 8.2.35 (`-d extension_dir=php/ext -d extension=mbstring -d extension=pdo_mysql -d extension=pdo_sqlite`), Python 3, Node.js ortamlarında ve `.github/workflows/ci.yml` altında Ubuntu üzerinde (`verify` + canlı `mysql:8.0` servisli `mysql-integration` işleriyle) yürütülmüştür.

| Kategori | Test Dosyası / Araç | Kapsam | Gözlenen Test / Assertion | Durum |
| :--- | :--- | :--- | :---: | :---: |
| **Statik Analiz** | `vendor/bin/phpstan analyse --memory-limit=512M` | `src/` tamamı — Seviye 5 tip, null ve ölü dal denetimi | **0 Hata** | ✅ GEÇTİ |
| **Birim & Entegrasyon** | `vendor/bin/phpunit` (9 sınıf; `PdoMySqlRepositoriesTest` dahil) | State Machine, Haversine, Güvenlik/IDOR, `flock`, OrderController, Platform Özellikleri, **PDO Transaction / JOIN / SQL Injection / MySQL-SQLite Uyum** | **78 test, 350 assertion** | ✅ GEÇTİ |
| **Çekirdek PHP (CLI)** | `tests/run_tests.php` | Sipariş durum akışı, iptal kilidi, Haversine, `flock`, IDOR/RBAC, sınır değerler | **20 / 20** | ✅ GEÇTİ |
| **Mimari PHP Akışı** | `tests/test_architectural_flows.php` | Request Base Path, Flash/Old Input, View XSS/URL helper'ları, `JsonStorageHelper` | **12 / 12** | ✅ GEÇTİ |
| **Python M1 Mimari** | `tests/test_architectural_flows.py` | Base Path sınır çakışması, PRG 303, Reader-Writer `flock` yarış testi, DIP | **31 / 31** | ✅ GEÇTİ |
| **Python Çekirdek Şartname** | `tests/run_all_cmd_tests.py` | Durum makinesi, kurye puanlama (`Veli 1.31 < Ali 4.71`), güvenlik & sınır kuralları | **20 / 20** | ✅ GEÇTİ |
| **Python Sistem Doğrulama** | `tests/verify_system.py` | 3 Zorunlu Kanıt, `storage/*.json` şema ve 7 restoran / 27 ürün kotası | **8 / 8** | ✅ GEÇTİ |
| **Node.js Adres & KDS** | `tests/test_address_and_restaurant.js` | 10 kullanıcı, adres senkronu/silme, çoklu şube KDS ve yönetici görünüm switcher | **31 / 31** | ✅ GEÇTİ |
| **Node.js Rol & Harita** | `tests/test_comprehensive_improvements.js` | Rol izolasyonu, kategori özelleştirme profili (tatlı/burger/kebap), Harita HUD | **42 / 42** | ✅ GEÇTİ |
| **Node.js Giriş & Kayıt** | `tests/test_login_and_registration.js` | Var olmayan/yanlış parola reddi, 3+ kullanıcı adı, 6+ parola, yeni müşteri kaydı | **24 / 24** | ✅ GEÇTİ |
| **Node.js Karşılama & Auth** | `tests/test_landing_and_auth_gate.js` | Landing/Auth Gate, 4 rol panel izolasyonu, `/api/*` `401` koruma testleri | **35 / 35** | ✅ GEÇTİ |
| **Node.js Hero Scrollytelling** | `tests/test_burger_hero_scrollytelling.js` | 7 SVG katmanlı GSAP ScrollTrigger zaman çizelgesi, Türkçe mikro metin, CSS GPU | **58 / 58** | ✅ GEÇTİ |
| **Node.js Derin Denetim** | `tests/test_deep_audit_fixes.js` | `CRV-01..CRV-16` regresyon seti (GET `/logout` kapalı, `rId` fiyat eşleşmesi, cüzdan sıfırlama) | **10 / 10** | ✅ GEÇTİ |
| **Node.js Platform & SQL** | `tests/test_platform_features.js` | Modüler UI özellikleri, sunucu katalog/profil hidrasyonu, 11 tablo `schema.sql` & `seed.sql` hizası | **15 / 15** | ✅ GEÇTİ |
| **GENEL TOPLAM** | `TESTLERI_CALISTIR.bat` & CI `verify` | Tüm PHPUnit, PHPStan, PHP, Python ve Node.js paketleri | **384 / 384 + PHPStan 0 Hata** | ✅ %100 GEÇTİ |

> **Not — Canlı MySQL 8.0 Entegrasyon Koşumu:** Yerel geliştirme makinesinde WAMP MariaDB/MySQL servisleri kurulu olup kapalı (`Manual`) bırakıldığından `tests/Unit/PdoMySqlRepositoriesTest.php` yerel koşumda `pdo_sqlite :memory:` sürücüsü üzerinden çalışarak tüm 11 PDO repository/transaction/JOIN/SQL Injection/index testini (72 assertion) doğrular. Gerçek MySQL 8.0 sunucusu üzerindeki tam migration + seed + PDO doğrulaması `.github/workflows/ci.yml` içindeki `mysql-integration` işinde `mysql:8.0` servis konteyneri ve `DB_TEST_MYSQL=1` ortam değişkeniyle otomatik çalıştırılır (`php bin/migrate.php`, `php bin/seed_db.php --fresh`, `vendor/bin/phpunit tests/Unit/PdoMySqlRepositoriesTest.php`).

---

## 2. Denenen Senaryolar: Beklenen vs. Gerçekleşen Sonuçlar

| Senaryo Kodu | Denenen Senaryo ve Yöntem | Beklenen Sonuç | Gerçekleşen Sonuç | Doğrulayan Kanıt |
| :--- | :--- | :--- | :--- | :--- |
| **S-01** | Sipariş oluşturma atomikliği (`saveWithTransaction`) ve hata anında rollback | Geçerli sipariş onaylanmalı; var olmayan `menu_item_id = 999999` gönderildiğinde istisna fırlatılıp rollback çalışmalı ve yetim satır bırakılmamalıdır. | PDO transaction `rollBack()` devreye girer; `orders` tablosunda yalnızca ilk geçerli kayıt (1) kalır, yetim satır 0'dır. | `PdoMySqlRepositoriesTest::testOrderRepositorySaveWithTransactionCommitsAndRollsBackOnError` |
| **S-02** | 4-tablolu JOIN sipariş detay sorgusu (`getOrderWithDetails`) | Tek SQL sorgusunda `orders`, `users` (müşteri), `restaurants`, `couriers` ve ilişkili `order_items` verileri dönmelidir. | Müşteri adı (`Ahmet Yılmaz`), restoran (`Lezzet Kebap Salonu`), kurye (`Ali Kaya (Rıhtım)`) ve ürün kalemleri tek çağrıda gelir. | `PdoMySqlRepositoriesTest::testOrderRepositoryJoinQueriesAndDailyReport` |
| **S-03** | Yoldaki siparişin mutfağa geri çevrilmesi (Sunum Kanıtı 1) | `OnWayState` yalnızca `teslim_edildi` geçişine izin vermeli; `hazirlaniyor` isteği HTTP `400` / `InvalidOrderTransitionException` ile reddedilmelidir. | Hata istisnası fırlatılır ve sipariş durumu değişmez. | `OrderStateMachineTest::testReverseTransitionFromOnWayToPreparingIsRejected` |
| **S-04** | Yakında/meşgul Ali vs. uzakta/boşta Veli seçimi (Sunum Kanıtı 2) | $Puan = Mesafe + 2 \times Aktif$ formülüyle Veli (`1.31`) Ali'ye (`4.71`) tercih edilmelidir. | Kazanan her koşulda **Veli Demir** olur; eşit puanda aktif siparişi az olan seçilir. | `CourierAssignmentStrategyTest::testLowerWorkloadCourierIsSelectedOverCloserBusyCourier` |
| **S-05** | Pişmeye başlayan siparişin iptal engeli | `alindi` durumunda iptal izni verilir, `hazirlaniyor` sonrasında `DomainException` fırlatılır. | İlk aşamada iptal başarılı; hazırlıkta reddedildi. | `OrderStateMachineTest::testOrderCannotBeCancelledWhilePreparing` |
| **S-06** | Müşteri canlı takip ve AJAX polling (Sunum Kanıtı 3) | `/api/order-status`, `/api/kds-orders`, `/api/courier-tasks`, `/api/audit-logs` uçları sayfa yenilenmeden JSON döner. | Tüm uçlar JSON döner; arka plan sekmesinde (`document.hidden`) gereksiz polling atlanır. | `test_platform_features.js` & `test_landing_and_auth_gate.js` |
| **S-07** | Restoran günlük ciro raporu (`getDailyReport`) | Yalnızca ilgili restorana ait bugünün geçerli siparişleri sayılmalı, `iptal` ve geçersiz takvim tarihleri (`2026-02-31`) hariç tutulmalıdır. | Hem SQL `SUM/COUNT` (`MySqlOrderRepository`) hem JSON filtreleme iptali dışlayarak doğru toplam (`1 sipariş / 380.00 ₺`) döndürür. | `PdoMySqlRepositoriesTest::testOrderRepositoryJoinQueriesAndDailyReport` & `testDailyReportHandlesInvalidCalendarDatesSafelyAndDuplicateEmailUpdateBlocked` |
| **S-08** | IDOR & RBAC yetkilendirme | Müşteri A başkasının siparişini sorguladığında `403` / yetki reddi almalı; oturumsuz `/api/*` isteği `401` dönmelidir. | Müşteri IDOR engellendi; yönetici denetimi ve sahip erişimi serbest bırakıldı. | `SecurityAndAuthTest::testIdorProtectionPreventsUnauthorizedOrderAccess` |
| **S-09** | `RepositoryFactory` sürücü geçişi ve uçtan uca platform özellikleri | `OrderService` + `PlatformFeatureService` PDO üzerinden profil, adres, cüzdan puanı, yorum, mesaj ve KDS menü eklemeyi çalıştırmalıdır. | PDO SQLite/MySQL altında sipariş + kurye ataması + değerlendirme (+25 puan) + KDS ürün ekleme + audit log eksiksiz çalıştı. | `PdoMySqlRepositoriesTest::testOrderServiceAndPlatformFeatureServiceRunEndToEndOnPdoRepositories` |
| **S-10** | Migration & Seed SQL doğrulaması | `.env.example`, `database/migrations/001..003` var olmalı ve `database/seed.sql` gerçek `hash123` Bcrypt özetini içermelidir. | Tüm migration dosyaları doğrulandı; `password_verify('hash123', $hash)` `true` döndü. | `PdoMySqlRepositoriesTest::testMigrationSqlFilesExistAndSeedSqlUsesValidHash123Bcrypt` |
| **S-11** | SQL Injection payload direnci (`PDO::prepare` + `EMULATE_PREPARES=false`) | `' OR '1'='1`, `ahmet_musteri' --`, `'; DROP TABLE users; --`, `UNION SELECT`, zararlı rapor tarihi ve zararlı yorum gönderildiğinde sızıntı/tablo silinmesi olmamalıdır. | Tüm kimlik/sorgu payload'ları `null`/0 kayıt döndü; `users` ve `reviews` tabloları sağlam kaldı ve yorum düz metin olarak saklandı. | `PdoMySqlRepositoriesTest::testPreparedStatementsBlockSqlInjectionPayloadsAcrossRepositories` |

---

## 3. Eşzamanlılık (Race Condition) ve Kilitleme Test Kanıtları

Projenin hem Aşama 2 JSON deposunda hem Aşama 3 MySQL/PDO deposunda yarış durumları test edilmiştir:

1. **SQL Koşullu Güncelleme — Optimistic Locking (`MySqlOrderRepository::updateStatusConditional` & `assignCourier`):**
   - İki eşzamanlı istek aynı siparişi `alindi ➔ hazirlaniyor` durumuna geçirmeye çalıştığında, ilk sorgu `UPDATE orders SET status = :next WHERE id = :id AND status = :expected` ile `rowCount() === 1` (`true`) alır.
   - İkinci yarışan istek aynı beklenen eski durum (`alindi`) ile çalıştığında etkilenen satır `0` kalır ve metot `false` döndürerek çakışmayı engeller (`PdoMySqlRepositoriesTest::testUpdateStatusConditionalPreventsConcurrentDoubleTransition`).
   - Benzer şekilde `MySqlCourierRepository::incrementActiveOrders()` atomik `active_orders_count = active_orders_count + 1` artırımını ve `CASE WHEN active_orders_count + 1 >= 3 THEN 'mesgul' ELSE status END` geçişini tek SQL cümlesinde yapar.

2. **PDO Transaction Atomikliği (`MySqlOrderRepository::saveWithTransaction`):**
   - `orders`, `order_items` ve `order_status_log` eklemeleri tek transaction (`beginTransaction()` / `commit()` / `rollBack()`) içinde yürütülür; iç içe hatalarda kısmi satır bırakılmaz (`testOrderRepositorySaveWithTransactionCommitsAndRollsBackOnError`).

3. **JSON Dosya Kilitleme — `flock(LOCK_EX)` & Okuyucu-Yazıcı Yarışı:**
   - `JsonStorageFlockTest::testFlockExclusiveLockRejectsConcurrentNonBlockingLock`: İlk tanıtıcı `LOCK_EX` tutarken ikinci tanıtıcının `LOCK_EX | LOCK_NB` denemesi reddedilir (`wouldBlock = 1`).
   - `tests/test_architectural_flows.py` **TEST 4.3 & TEST 4.5**: 5 eşzamanlı iş parçacığıyla 50 artışı sıfır veri kaybıyla tamamlamış; okuyucu-yazıcı yarış testinde **korumasız okuyucu farklı koşumlarda 45–53 kez boş dosya** okurken **`JsonStorageHelper::read()` 0 hata (sıfır boş okuma)** üretmiştir.

---

## 4. Çapraz Testlerde Bulunan Hatalar ve Yapılan Düzeltmeler

| # | Tespit Edilen Hata / Tutarsızlık | Nerede Bulundu? | Uygulanan Kalıcı Düzeltme |
| :---: | :--- | :--- | :--- |
| **1** | `PDO::ATTR_EMULATE_PREPARES => false` açıkken `findByUsernameOrEmail` sorgusunda aynı `:q` parametresinin iki kez kullanılması MySQL sürücüsünde `SQLSTATE[HY093]` hatasına yol açıyordu. | `MySqlUserRepository::findByUsernameOrEmail()` | Sorgu ayrı parametrelerle (`username = :uname OR email = :uemail`) yeniden yazıldı. |
| **2** | `database/seed.sql` başlangıç verisindeki Bcrypt özeti `'password'` parolasına aitti; doküman ve giriş ekranındaki `'hash123'` parolasıyla uyuşmuyordu. | `database/seed.sql` | `password_hash('hash123', PASSWORD_BCRYPT)` ile üretilen ve `PdoMySqlRepositoriesTest` ile doğrulanan yeni hash ile güncellendi. |
| **3** | MySQL'de `couriers.user_id` `NULL` geldiğinde `Courier::fromArray()` modelindeki `?? $data['id']` yedek kuralı kuryeyi yanlış `user_id` değerine bağlıyordu. | `MySqlCourierRepository::hydrate()` | SQL satırı okunurken `$row['user_id'] ?? 0` ile açık hidrasyon (`explicit hydration`) uygulandı. |
| **4** | PHPStan Seviye 5 analizinde `catch (Throwable $e)` içindeki `$startedTx && $this->pdo->inTransaction()` koşulu `inTransaction()`'ın false olduğu ön kabulüyle `booleanAnd.rightAlwaysFalse` hatası verdi ve varsayılan 128M bellek limiti aşıldı. | `MySqlOrderRepository`, `MySqlPlatformDataRepository`, `TESTLERI_CALISTIR.bat`, `ci.yml` | Rollback blokları güvenli `if ($startedTx) { try { $this->pdo->rollBack(); } catch (Throwable) {} }` biçimine alındı ve PHPStan `--memory-limit=512M` parametresiyle çalıştırıldı. |
| **5** | `PdoMySqlRepositoriesTest` içindeki `preg_match("/'(\$2y\$10\$[^']+)'/", ...)` çift tırnaklı dizgede PCRE `$` satır sonu çapası olarak yorumlandığı için başarısız oldu. | `tests/Unit/PdoMySqlRepositoriesTest.php:481` | Tek tırnaklı kaçışlı regex (`'~\'(\$2y\$10\$[^\']+)\'~'`) ile düzeltildi. |
| **6** | Müşteri harici hesaplarda `GET /logout` rotasının açık kalması, restoran çoklu şube `rId` fiyat çakışması ve kullanıcı değişiminde cüzdan kalıntısı riski (`CRV-01..CRV-16`). | `public/index.php`, `public/js/*` | GET `/logout` kapatılıp yalnız CSRF doğrulamalı POST `/logout` bırakıldı; `getEffectiveItemPrice` `rId` ile sınırlandı ve oturum geçişinde bellek state sıfırlandı. |

---

## 5. Mutasyon Testi Kanıtları

Testlerin sahte geçer (false-positive) üretmediğini doğrulamak için çekirdek kurallar kasıtlı olarak bozulmuş ve testlerin anında başarısız olduğu gözlenmiştir (detaylı terminal çıktıları [`docs/izlenebilirlik.md`](izlenebilirlik.md) Bölüm 3'tedir):
- **Deney 1 (`PreparingState::canCancel()` `false ➔ true`):** `OrderStateMachineTest::testOrderCannotBeCancelledWhilePreparing` ve CMD Test 8 anında başarısız oldu; kod geri alındığında tekrar yeşile döndü.
- **Deney 2 (`ScoreBasedAssignmentStrategy` katsayı `2.0 ➔ 0.0`):** `CourierAssignmentStrategyTest::testLowerWorkloadCourierIsSelectedOverCloserBusyCourier` `Veli Demir` yerine `Ali Kaya` bekleyip başarısız oldu; katsayı `2.0` geri konulduğunda test geçti.

---

## 6. Bilinen Eksikler ve Kapsam Sınırları

* **Ders Şartnamesi Kapsam Sınırları:** Gerçek ücretli dış harita API'si (Google Maps API key / ücretli yönlendirme), canlı GPS telemetrisi ve sanal POS/kart ödeme entegrasyonu şartname gereği bilinçli olarak kapsam dışındadır; İstanbul Kadıköy sabit koordinatları ve simüle ödeme/cüzdan akışı kullanılır.
* **SPA (`public/index.html`) vs. Dinamik PHP Giriş Noktası (`public/index.php`):** Doğrudan statik `public/index.html` dosyası açıldığında sunucu PHP oturumu olmadan istemci tarafı demoyu (`localStorage` + `data.js`) gösterir; gerçek MySQL/PDO veritabanı ve oturum güvenliği için uygulamanın PHP Front Controller (`public/index.php`) üzerinden çalıştırılması gerekir.
* **Canlı MySQL Servis Bağımlılığı:** Varsayılan `.env` yoksa veya `DB_DRIVER=json` bırakıldığında sistem `storage/*.json` üzerinde çalışır; gerçek MySQL/MariaDB bağlantısı için `.env` yapılandırması ve `php bin/migrate.php` + `php bin/seed_db.php` adımlarının çalıştırılması gerekir.
