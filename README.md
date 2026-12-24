# Cravelo — Yemek Sipariş ve Akıllı Kurye Atama Sistemi
## Aşama 3: MySQL/MariaDB PDO Üretim Sürümü + JSON Geriye Dönük Destek (Saf PHP 8.2+ MVC)

[![PHP Version](https://img.shields.io/badge/PHP-8.2%2B-777BB4?logo=php&logoColor=white)](https://php.net)
[![Database](https://img.shields.io/badge/MySQL%208.0%20%7C%20MariaDB-PDO%20%2B%20JSON-4479A1?logo=mysql&logoColor=white)](database/schema.sql)
[![PSR-4](https://img.shields.io/badge/Autoload-PSR--4-blue)](https://www.php-fig.org/psr/psr-4/)
[![PSR-12](https://img.shields.io/badge/Style-PSR--12-brightgreen)](https://www.php-fig.org/psr/psr-12/)
[![Architecture](https://img.shields.io/badge/Architecture-Pure%20MVC-orange)](#-mimari-ve-katman-sorumlulukları)
[![Server](https://img.shields.io/badge/Server-XAMPP%20%7C%20WAMP%20%7C%20PHP%20CLI-success)](#-kurulum-ve-çalıştırma-seçenekleri)
[![Tests](https://img.shields.io/badge/Tests-384%20Passing-green)](tests/)
[![PHPStan](https://img.shields.io/badge/PHPStan-Level%205%20%E2%80%94%200%20Errors-brightgreen)](phpstan.neon)

Modern, katmanlı mimariye sahip **Aşama 3 (MySQL/MariaDB PDO İlişkisel Sürüm)** şartnamesine %100 uyumlu saf PHP 8.2+ web uygulaması.

Bu proje `.env` yapılandırmasıyla **MySQL 8.0 / MariaDB** üzerinde **11 tablolu 3NF InnoDB şeması**, **PDO Transaction (`beginTransaction`/`commit`/`rollBack`)**, **Native Prepared Statements (`EMULATE_PREPARES=false`)** ve çoklu **SQL JOIN** sorgularıyla çalışır; `.env` dosyası olmadığında (`DB_DRIVER=json`) geriye dönük uyumluluk için `storage/*.json` (`flock(LOCK_EX)` + `.tmp` atomik `rename()`) deposuyla kesintisiz çalışmaya devam eder.

---

## 👤 Proje Yöneticisi ve Geliştirici

* **Mustafa Güreşir** (Proje Yöneticisi & Full-Stack Geliştirici — `mustafaguresir@gmail.com`)

---

## 📌 Aşama 3 Şartname Kriterleri ve Projedeki Karşılıkları

| Şartname Kriteri | Beklenen Gereksinim | Cravelo Sistemindeki Karşılığı |
|---|---|---|
| **Ortam & PHP Sürümü** | PHP 8.2+ (`pdo_mysql`, `mbstring`), Composer, PSR-4, PSR-12 | `composer.json`, `composer.lock`, `App\` namespace, Enumlar (`OrderStatus`, `CourierStatus`, `UserRole`) |
| **Framework Yasağı** | Laravel/Symfony yok, saf PHP | Saf PHP ile sıfırdan geliştirilen Front Controller & katmanlı MVC |
| **Giriş Noktası & Katmanlar** | Front Controller → Router → Controller → Service → Repository → Model/DB | `public/index.php`, `src/Core/*`, `src/Controller/*`, `src/Service/*`, `src/Repository/RepositoryFactory.php` |
| **Veritabanı (MySQL / MariaDB)** | 3NF ilişkisel şema, sıralı migration, seed betikleri & `.env` ayarı | **11 Tablolu InnoDB Şema** (`database/schema.sql`), `database/migrations/001..003`, `database/seed.sql`, `bin/migrate.php`, `bin/seed_db.php`, `.env.example` |
| **PDO Transaction & JOIN** | Atomik sipariş kaydı, koşullu UPDATE yarış koruması ve çoklu JOIN | `src/Repository/MySql/MySqlOrderRepository.php` (`saveWithTransaction`, `getOrderWithDetails`, `updateStatusConditional`, `getDailyReport`) |
| **Geriye Dönük JSON Kilidi** | `DB_DRIVER=json` modunda eşzamanlı yazma koruması (`flock` + `.tmp`) | `src/Storage/JsonStorageHelper.php` & `src/Repository/Json/*` |
| **Başlangıç Verisi (Seeder)** | Temel iş akışlarını ve 4 rolü gösteren tekrarlanabilir tohum verisi | `bin/seed_db.php` / `database/seed.sql` & `bin/seed.php` (10 kullanıcı, 7 restoran, 27 menü ürünü, 4 kurye, 4 sipariş, 3 yorum, 1 mesaj, 3 adres) |
| **Auth, CSRF & IDOR** | Kayıt, giriş, çıkış (`password_hash`), PRG (HTTP 303), CSRF, IDOR `403` | `AuthService.php`, `AuthController.php`, `Session.php`, `OrderService::assertSessionUserCanAccessOrder()` |
| **Çekirdek Problem** | Sipariş durum makinesi (State Pattern) ve Haversine kurye puanlama optimizasyonu | `OrderStateMachineService.php`, `ScoreBasedAssignmentStrategy.php`, `OrderService.php` |
| **Testler & Statik Analiz** | `vendor/bin/phpunit` (PDO + JSON + InMemory), eşzamanlılık ve PHPStan Seviye 5 | **78 PHPUnit 11 Testi (350 Assertion — 11 PDO/SQLi dahil)** + **PHPStan Seviye 5 (0 Hata)** + **306 Ek Test (Toplam 384/384)** |
| **Kısmi Yenileme (AJAX)** | Sayfa yenilemeden JSON ile arayüz parçasını güncelleme + HTTP hata yönetimi | `craveloApiFetch()` (`/api/order-status`, `/api/kds-orders`, `/api/courier-tasks`) & hata toast bildirimi |
| **XAMPP / WAMP Uyumu** | Alt klasörde ve Apache `mod_rewrite` ile çalışabilme | Kök ve `public/.htaccess`, dinamik `Request::detectBasePath()` |
| **Zorunlu Belgeler (`docs/`)** | SRS, Tasarım+ER, İzlenebilirlik, Test Raporu, Güvenlik, AI Günlüğü, Süreç Raporu | `docs/srs.md`, `tasarim.md`, `izlenebilirlik.md`, `test-raporu.md`, `guvenlik.md`, `ai-gunlugu.md`, `surec-raporu.md` |

---

## 🚀 Kurulum ve Çalıştırma Seçenekleri

### Gereken Ortam ve Sürümler
* **PHP:** `8.2` veya üzeri (`pdo`, `pdo_mysql`, `mbstring`, `json` eklentileri aktif)
* **Veritabanı:** MySQL `8.0+` veya MariaDB `10.4+` (İsteğe bağlı sıfır-kurulum modu için `DB_DRIVER=json` desteklenir)
* **Bağımlılık Yönetimi:** Composer v2 (`composer.json` ve `composer.lock`)
* **Opsiyonel Test Araçları:** Python `3.10+`, Node.js `18+`

---

### Adım 1: Bağımlılıkları ve Ortam Ayarlarını (`.env`) Hazırlama

> ⚠️ **Güvenlik Notu:** Depoda gerçek parola barındırılmaz; `.env.example` şablonunu kopyalayıp kendi yerel MySQL/MariaDB bilgilerinizi giriniz (`.env` dosyası `.gitignore` ile korunur).

```bash
# 1. PHP bağımlılıklarını yükleyin
composer install

# 2. Ortam ayar şablonunu kopyalayın ve parolanızı yazın
cp .env.example .env
# (Windows PowerShell: Copy-Item .env.example .env)
```

`.env` içindeki örnek alanlar:
```ini
DB_DRIVER=mysql
DB_HOST=127.0.0.1
DB_PORT=3306
DB_NAME=cravelo
DB_USER=root
DB_PASS=your_mysql_password_here
DB_CHARSET=utf8mb4
```

---

### Adım 2: Veritabanı Şeması, Migration ve Örnek Veri (Seed) Yükleme Sırası

**Yöntem A — CLI Otomasyon Betikleriyle (Önerilen ve Tekrarlanabilir):**
```bash
# 1. Veritabanını otomatik oluşturur ve database/migrations/ altındaki 001..003 dosyalarını sırayla uygular
php bin/migrate.php

# 2. Tüm 11 tabloya örnek veri yükler (--fresh önce tabloları temizleyip idempotent tekrarlar)
php bin/seed_db.php --fresh

# (Opsiyonel) JSON yedek modunu da tazelemek isterseniz:
php bin/seed.php
```

**Yöntem B — Doğrudan `mysql` İstemcisi veya phpMyAdmin ile Sıralı Çalıştırma:**
1. Şema dosyası (11 tablo + indeksler): `database/schema.sql` — *Alternatif olarak artımlı migration sırası:*
   1. `database/migrations/001_create_core_tables.sql` (7 çekirdek tablo + `schema_migrations`)
   2. `database/migrations/002_create_platform_feature_tables.sql` (`reviews`, `order_messages`, `user_addresses`, `user_wallets`)
   3. `database/migrations/003_add_reporting_and_dispatch_indexes.sql` (raporlama ve kurye indeksleri)
2. Örnek veri: `database/seed.sql`

---

### Adım 3: Uygulamayı Başlatma Seçenekleri

#### Seçenek A: PHP Dahili Web Sunucusu ile Çalıştırma (CLI)
```bash
php -S localhost:8000 -t public
```
*(Gömülü Windows PHP kullanıyorsanız eklentilerle başlatın: `.\php\php.exe -d extension_dir=php/ext -d extension=pdo_mysql -d extension=mbstring -S localhost:8000 -t public`)*  
Tarayıcıda açın: 👉 **`http://localhost:8000`** | Giriş: **`http://localhost:8000/login`**

#### Seçenek B: XAMPP / WAMP ile Çalıştırma
* **Otomatik Sihirbazlar:** `XAMPP_PROJEYI_BAGLA.bat` veya `WAMP_PROJEYI_BAGLA.bat`
* **Manuel Kurulum:** Projeyi `C:\xampp\htdocs\yemek-kurye-sistemi` veya `C:\wamp64\www\yemek-kurye-sistemi` yoluna koyup Apache'yi başlatın:  
  👉 **`http://localhost/yemek-kurye-sistemi/`** | Giriş: **`http://localhost/yemek-kurye-sistemi/login`**

#### Seçenek C: Windows Çift Tıklama Başlatıcı
* 👉 **`BASLAT.bat`** dosyasına çift tıklayarak sunucuyu ve tarayıcıyı tek tıkla açabilirsiniz.

---

## 👥 Demo Kullanıcı Hesapları (Toplam 10 Kullanıcı)

Sistemdeki tüm tohumlanmış (seed) kullanıcıların parolası: **`hash123`** (PHP `password_hash` Bcrypt ile şifrelenmiştir).

| Rol | Kullanıcı Adı | E-Posta / Giriş | Parola | Yetki ve Panel Kapsamı |
| :--- | :--- | :--- | :--- | :--- |
| **Yönetici** | `admin_mustafa` | `mustafaguresir@gmail.com` | `hash123` | Tüm sistem denetimi, filo analitiği, tek yetkili yönetici |
| **Müşteri** | `ahmet_musteri` | `ahmet@ornek.com` | `hash123` | Sepet, sipariş verme, adres yönetimi, canlı harita takibi, hazırlık öncesi iptal |
| **Müşteri** | `ayse_musteri` | `ayse@ornek.com` | `hash123` | Müşteri sipariş paneli |
| **Müşteri** | `mehmet_musteri` | `mehmet@ornek.com` | `hash123` | Müşteri sipariş paneli |
| **Kurye** | `kurye_ali` | `ali.kurye@ornek.com` | `hash123` | Kurye kokpiti, görev kabulü ("Yolda"), teslimat onayı ("Teslim Edildi") |
| **Kurye** | `kurye_veli` | `veli.kurye@ornek.com` | `hash123` | Kurye kokpiti |
| **Kurye** | `kurye_can` | `can.kurye@ornek.com` | `hash123` | Kurye kokpiti |
| **Restoran** | `restoran_lezzet` | `lezzet@ornek.com` | `hash123` | KDS mutfak ekranı, sipariş onaylama ("Hazırlanıyor"), paketleme ("Hazır"), ciro raporu |
| **Restoran** | `restoran_burger` | `burger@ornek.com` | `hash123` | KDS mutfak ekranı |
| **Restoran** | `restoran_pizza` | `pizza@ornek.com` | `hash123` | KDS mutfak ekranı |

---

## 🏛️ Mimari ve Katman Sorumlulukları

Uygulama, sorumlulukların birbirinden kesin sınırlarla ayrıldığı saf MVC (Model-View-Controller) prensibiyle yapılandırılmıştır:

```text
yemek-kurye-sistemi/
├── .env.example                     # Doldurulabilir MySQL/MariaDB ortam ayar şablonu
├── bin/
│   ├── migrate.php                  # CLI artımlı SQL migration çalıştırıcı (001..003)
│   ├── seed_db.php                  # CLI MySQL/MariaDB ilişkisel örnek veri yükleyici
│   └── seed.php                     # CLI JSON yedek deposu veri yükleyici
├── composer.json & composer.lock    # PSR-4 otomatik yükleme, PHPUnit 11 & PHPStan
├── phpunit.xml                      # PHPUnit 11 test süiti yapılandırması
├── phpstan.neon                     # PHPStan Seviye 5 statik analiz yapılandırması
├── database/
│   ├── schema.sql                   # 11 tablolu 3NF InnoDB tam veritabanı şeması + indeksler
│   ├── seed.sql                     # 10 kullanıcı ('hash123' Bcrypt), 7 restoran, 27 ürün
│   └── migrations/
│       ├── 001_create_core_tables.sql
│       ├── 002_create_platform_feature_tables.sql
│       └── 003_add_reporting_and_dispatch_indexes.sql
├── docs/                            # Resmi aşama ve teslim belgeleri
│   ├── srs.md                       # Yazılım gereksinim şartnamesi (IEEE 830)
│   ├── tasarim.md                   # Mimari tasarım & 11 tablolu güncel ER diyagramı
│   ├── izlenebilirlik.md            # Gereksinim - Test eşleştirme & mutasyon deneyleri
│   ├── test-raporu.md               # Test senaryoları, eşzamanlılık kanıtları & çapraz hatalar
│   ├── guvenlik.md                  # PDO/Auth/CSRF/IDOR güvenlik kontrol listesi
│   ├── ai-gunlugu.md                # Yapay zekâ kullanım günlüğü (kabul/değişiklik/ret)
│   └── surec-raporu.md              # Resmi süreç raporu & JSON -> MySQL geçiş özeti
├── storage/                         # DB_DRIVER=json yedeği (flock korumalı JSON dosyaları)
├── src/
│   ├── Core/                        # MVC Çekirdeği (Controller, Request, Response, Router, Session, View)
│   ├── Database/                    # DatabaseConfig & PDO DatabaseConnection
│   ├── Exception/                   # Domain istisnaları
│   ├── Controller/                  # AuthController, HomeController, OrderController, ApiController
│   ├── Service/                     # OrderService, PlatformFeatureService, State/*, Courier/*, Haversine
│   ├── Repository/                  # Arayüzler + RepositoryFactory
│   │   ├── MySql/                   # Aşama 3 PDO MySQL/MariaDB depoları (5 sınıf)
│   │   ├── Json/                    # Geriye dönük JSON depoları (5 sınıf)
│   │   └── InMemory/                # Birim testleri için bellek içi depolar
│   ├── Model/                       # Saf Domain varlıkları (Order, User, Courier, Restaurant vb.)
│   ├── Enum/                        # PHP 8.2+ Enumlar (OrderStatus, UserRole, CourierStatus)
│   └── Storage/                     # JsonStorageHelper (flock LOCK_EX + .tmp atomik takas)
├── views/                           # Bootstrap/Cravelo PHP şablonları (auth/, dashboard/, layouts/, errors/)
├── public/                          # Tek giriş noktalı web kök dizini (index.php, css/, js/, img/)
└── tests/                           # Toplam 384 Otomatik Test + PHPStan Seviye 5
    ├── Unit/                        # 78 PHPUnit 11 Testi (9 Sınıf, 350 Assertion — PDO/SQLi & InMemory)
    ├── run_tests.php                # 20 Bağımsız PHP Çekirdek Kural Testi
    ├── test_architectural_flows.php # 12 Bağımsız PHP Mimari Akış Testi
    ├── test_architectural_flows.py  # 31 Python PRG, BasePath ve flock Testi
    ├── run_all_cmd_tests.py         # 20 Python Çekirdek Şartname Testi
    ├── verify_system.py             # 8 Python Sistem Doğrulama Testi
    └── *.js                         # 7 Node.js Arayüz, Scrollytelling, RBAC & SQL Test Paketi (215 Test)
```

---

## 🧪 Test Süitlerini ve Statik Analizi Çalıştırma

Projede şartnamenin tüm kurallarını, PDO transaction/JOIN bütünlüğünü, SQL Injection savunmasını, statik tip güvenliğini ve eşzamanlılık kilitlemesini doğrulayan **384 otomatik test** mevcuttur:

### 1. PHPUnit 11 Birim & PDO Testleri (78 Test, 350 Assertion) & PHPStan (Seviye 5 — 0 Hata)
```bash
# PHPUnit (JSON, InMemory & PDO SQLite :memory: testleri)
vendor/bin/phpunit
# Gömülü Windows PHP ile:
.\php\php.exe -d extension_dir=php/ext -d extension=mbstring -d extension=pdo_mysql -d extension=pdo_sqlite vendor/bin/phpunit

# Canlı MySQL sunucusu üzerinde PDO entegrasyon testlerini koşmak için (.env veya ortam değişkenleriyle):
DB_TEST_MYSQL=1 vendor/bin/phpunit tests/Unit/PdoMySqlRepositoriesTest.php

# PHPStan Seviye 5 (0 Hata)
vendor/bin/phpstan analyse --memory-limit=512M --no-progress
```

### 2. Python Mimari, Şartname ve Sistem Doğrulama Testleri (59 Test)
Sipariş durum makinesi, Haversine algoritması, `password_hash`, IDOR engeli, sınır değerleri, Base Path ve `flock` kilit mekanizmasını terminal seviyesinde doğrular:
```bash
python tests/test_architectural_flows.py   # 31 Test
python tests/run_all_cmd_tests.py          # 20 Test
python tests/verify_system.py              # 8 Test
```

### 3. Node.js Arayüz, Scrollytelling, RBAC ve Modüler Özellik Testleri (215 Test)
```bash
node tests/test_burger_hero_scrollytelling.js   # 58 Test
node tests/test_landing_and_auth_gate.js        # 35 Test
node tests/test_comprehensive_improvements.js   # 42 Test
node tests/test_address_and_restaurant.js       # 31 Test
node tests/test_login_and_registration.js       # 24 Test
node tests/test_deep_audit_fixes.js             # 10 Test
node tests/test_platform_features.js            # 15 Test
```

### 4. Tüm Testleri Tek Seferde Çalıştırma (Windows)
* 👉 **`TESTLERI_CALISTIR.bat`** dosyasına çift tıklayarak PHPUnit, PHPStan, PHP, Python ve Node.js test süitlerinin tamamını arka arkaya çalıştırabilirsiniz.

---

## 📑 Teslim Edilen Zorunlu Dokümanlar

1. **Yazılım Gereksinim Şartnamesi (SRS):** [`docs/srs.md`](docs/srs.md)  
   *IEEE 830 standardında kullanıcı hikâyeleri, fonksiyonel/fonksiyonel olmayan gereksinimler ve risk planı.*
2. **Mimari Tasarım Dokümanı & ER Diyagramı:** [`docs/tasarim.md`](docs/tasarim.md)  
   *Katman şeması, sınıf/sıralama diyagramları ve `database/schema.sql` ile 1:1 uyumlu 11 tablolu 3NF ER diyagramı.*
3. **İzlenebilirlik Matrisi:** [`docs/izlenebilirlik.md`](docs/izlenebilirlik.md)  
   *Kullanıcı hikâyeleri (US-01..04) ve FR-01..16 ile 368 test + mutasyon deneylerinin birebir eşleştirmesi.*
4. **Kapsamlı Test ve Eşzamanlılık Raporu:** [`docs/test-raporu.md`](docs/test-raporu.md)  
   *Denenen senaryolar (beklenen vs. gerçekleşen), çapraz testte bulunan hatalar/düzeltmeler, PDO/`flock` yarış durumu denemeleri ve bilinen sınırlar.*
5. **Güvenlik Kontrol Listesi:** [`docs/guvenlik.md`](docs/guvenlik.md)  
   *PDO Prepared Statements, Bcrypt, CSRF, XSS, IDOR `403`, RBAC ve `.env` gizli bilgi denetimi.*
6. **Yapay Zekâ Günlüğü:** [`docs/ai-gunlugu.md`](docs/ai-gunlugu.md)  
   *Kabul edilen, değiştirilen veya reddedilen yapay zekâ önerileri ve mühendislik gerekçeleri.*
7. **Süreç Raporu:** [`docs/surec-raporu.md`](docs/surec-raporu.md)  
   *Aşama 3 çalışma özeti, JSON'dan MySQL/PDO'ya geçiş kararları, karşılaşılan sorunlar ve bireysel katkı kaydı.*
