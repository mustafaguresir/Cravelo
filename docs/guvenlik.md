# Cravelo — Aşama 3 Güvenlik Kontrol Listesi ve Mimari Denetim Raporu

**Proje Adı:** Cravelo — Yemek Sipariş ve Akıllı Kurye Atama Sistemi  
**Geliştirici (Bireysel Proje):** Mustafa Güreşir (`mustafaguresir@gmail.com`)  
**Denetim Kapsamı:** PHP 8.2+ PDO/MySQL Veri Katmanı, Kimlik Doğrulama, Yetkilendirme (RBAC & IDOR), CSRF/XSS Koruması ve Gizli Bilgi Hijyeni

---

## 1. Kapsamlı Güvenlik Kontrol Listesi (Security Checklist)

| # | Güvenlik Alanı | Kontrol Edilen Risk | Uygulanan Teknik Önlem ve Dosya Konumu | Durum |
| :---: | :--- | :--- | :--- | :---: |
| **1** | **SQL Injection Koruması** | Ham string birleştirme veya emüle edilmiş parametrelerle SQL enjeksiyonu | Tüm `src/Repository/MySql/*Repository.php` sorgularında `PDO::prepare()` + `execute()` parametreli bağlama (`?` / `:param`); `DatabaseConnection::createPdo()` içinde `PDO::ATTR_EMULATE_PREPARES => false` ve `PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION` zorunludur. `PdoMySqlRepositoriesTest::testPreparedStatementsBlockSqlInjectionPayloadsAcrossRepositories` ile `' OR '1'='1`, `DROP TABLE`, `UNION SELECT`, zararlı tarih ve yorum payload'ları otomatik doğrulanmıştır. | ✅ Tamamlandı |
| **2** | **Parola Güvenliği** | Düz metin veya zayıf hash (MD5/SHA1) kullanımı | Kayıt, giriş ve tohumlamada `password_hash($password, PASSWORD_BCRYPT)` ve `password_verify()` kullanılır (`src/Model/User.php`, `src/Service/AuthService.php`, `bin/seed_db.php`, `database/seed.sql`). Parola doğrulaması en az 6 karakter sınırını zorunlu kılar. | ✅ Tamamlandı |
| **3** | **CSRF Koruması** | Çapraz site istek sahteciliği (Login, Register, Sipariş, Çıkış, KDS/Kurye POST işlemleri) | `Session::getCsrfToken()` + `Session::validateCsrfToken()` her formda gizli `_csrf_token` ve `fetch()` isteklerinde `X-CSRF-Token` başlığıyla doğrulanır; giriş sonrası `Session::regenerate()` token'ı yeniler. `GET /logout` kapatılmıştır; çıkış işlemi yalnızca CSRF doğrulamalı `POST /logout` ile çalışır (`public/index.php`, `src/Controller/AuthController.php`). | ✅ Tamamlandı |
| **4** | **XSS (Cross-Site Scripting)** | Kullanıcı adı, restoran/ürün adı, adres veya yorum alanlarından script enjeksiyonu | Sunucu tarafı PHP şablonlarında tüm dinamik çıktılar `e()` (`htmlspecialchars(..., ENT_QUOTES, 'UTF-8')` — `src/Core/View.php`) ile kaçışlanır; istemci tarafı JS katmanında (`public/js/*`) `escapeHtml()` ve görsel URL şema doğrulaması (`https?://` / `img/`) uygulanır. | ✅ Tamamlandı |
| **5** | **IDOR Önlemi** | Müşterinin URL veya API `order_id` parametresini değiştirerek başka siparişe erişmesi | `OrderService::assertSessionUserCanAccessOrder()` ve `AuthService::assertCanAccessOrder()` siparişin müşteri (`customer_id`), ilgili restoran sahibi (`restaurant_id`) veya atanmış kuryeye (`courier_id`) ait olmadığını tespit ederse HTTP `403 Forbidden` fırlatır (`OrderController`, `ApiController`). | ✅ Tamamlandı |
| **6** | **RBAC & Yönetici Kilidi** | Kayıt formunda `role=admin` göndererek yönetici hesabı açılması | `AuthService::register()` yalnızca `customer` rolüne izin verir; farklı rol gönderimi `InvalidArgumentException` ile reddedilir. Tek korumalı yönetici (`admin_mustafa` — Mustafa Güreşir) yalnızca tohumlama verisinden gelir (`SecurityAndAuthTest::testCannotRegisterAdminUser`). | ✅ Tamamlandı |
| **7** | **Oturum & PRG Akışı** | Girişsiz ziyaretçinin korumalı rotalara erişimi ve F5 ile mükerrer sipariş | `public/index.php` içindeki Auth Guard oturumsuz istekleri HTTP `303 See Other` ile `/login` sayfasına yönlendirir; `/api/*` uçları JSON HTTP `401 Unauthorized` döner. `Session::getFlash()` mesajları okunduğu anda temizler ve `oldInput` parola alanlarını asla saklamaz. | ✅ Tamamlandı |
| **8** | **Gizli Bilgi & `.env` Hijyeni** | Gerçek DB şifrelerinin veya `.env` dosyasının Git deposuna sızması | `.gitignore` içinde `.env` dışlanmıştır. Depoda yalnızca doldurulabilir şablon `.env.example` (`DB_PASS=your_mysql_password_here`) bulunur. `README.md` ve dokümanlar gerçek şifre içermez. | ✅ Tamamlandı |
| **9** | **Path Traversal & Statik Sunum** | PHP dahili web sunucusu (`php -S -t public`) üzerinden üst dizin okumaları | `public/index.php` içinde `php_sapi_name() === 'cli-server'` bloğu `realpath()` kullanarak çözümlenen yolun yalnızca `__DIR__` (`public/`) altında kaldığını doğrular; üst dizin kaçışları engellenir. | ✅ Tamamlandı |
| **10** | **CLI Betik Koruması** | `bin/migrate.php`, `bin/seed_db.php` ve `bin/seed.php` betiklerinin tarayıcıdan tetiklenmesi | Tüm `bin/*.php` CLI betikleri `PHP_SAPI !== 'cli'` kontrolü ile web sunucusu üzerinden doğrudan çalıştırmayı `exit(1)` ile reddeder. | ✅ Tamamlandı |
| **11** | **Eşzamanlılık & Atomiklik** | İki isteğin aynı siparişi veya JSON dosyasını bozması | MySQL modunda `beginTransaction()`/`commit()`/`rollBack()` ve koşullu SQL `UPDATE ... WHERE status = :expected`; JSON modunda `.lock` üzerinde `flock(LOCK_EX)` ve `.tmp` atomik `rename()` uygulanır. | ✅ Tamamlandı |

---

## 2. Güvenlik Testleri Eşleştirmesi

* **`tests/Unit/PdoMySqlRepositoriesTest.php`:** SQL Injection payload engeli (`' OR '1'='1`, `ahmet_musteri' --`, `'; DROP TABLE users; --`, `UNION SELECT`, zararlı tarih ve yorum), FK rollback (`0` yetim satır), eşzamanlı koşullu durum kilidi, Bcrypt `seed.sql` doğrulaması ve atomik cüzdan düşümü (11 test, 72 assertion).
* **`tests/Unit/SecurityAndAuthTest.php`:** Bcrypt şifreleme doğrulaması, IDOR (`403`) engeli, RBAC yönetici erişimi, `admin` kayıt engeli, minimum 3 karakter kullanıcı adı ve 6 karakter parola sınır değer testleri.
* **`tests/Unit/SecurityAndRepositoriesTest.php`:** `AuthController` giriş/kayıt/çıkış CSRF ve `OrderService` atomik depo güvenliği testleri.
* **`tests/test_deep_audit_fixes.js`:** `GET /logout` kapatılması, şube `rId` izolasyonu ve kullanıcı değişikliğinde istemci state temizliği (`CRV-01`, `CRV-11`).
* **`tests/test_landing_and_auth_gate.js`:** Oturumsuz `/api/order-status` çağrısında `401 Unauthorized` kontrolü ve Backend Auth Guard `303` doğrulaması.
