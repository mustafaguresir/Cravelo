<?php
declare(strict_types=1);

/**
 * Cravelo — Aşama 3 Veritabanı Örnek Veri Yükleyici (MySQL / MariaDB Seeder)
 * Kullanım:
 *   php bin/seed_db.php          (Idempotent yükleme)
 *   php bin/seed_db.php --fresh  (Tabloları temizleyip sıfırdan yükleme)
 */

if (PHP_SAPI !== 'cli') {
    http_response_code(403);
    exit("Bu betik yalnızca CLI üzerinden çalıştırılabilir.\n");
}

$composerAutoload = __DIR__ . '/../vendor/autoload.php';
if (file_exists($composerAutoload)) {
    require_once $composerAutoload;
} else {
    spl_autoload_register(static function (string $class): void {
        if (str_starts_with($class, 'App\\')) {
            $file = __DIR__ . '/../src/' . str_replace('\\', '/', substr($class, 4)) . '.php';
            if (file_exists($file)) {
                require_once $file;
            }
        }
    });
}

use App\Database\DatabaseConfig;
use App\Database\DatabaseConnection;

$cfg = DatabaseConfig::fromEnvironment();
if ($cfg['driver'] === 'json') {
    $cfg['driver'] = 'mysql';
}

$fresh = in_array('--fresh', $argv ?? [], true);
$pdo = DatabaseConnection::getPdo($cfg);

echo "==============================================================\n";
echo "Cravelo Aşama 3: MySQL / MariaDB Örnek Veri Yükleyici (Seeder)\n";
echo "==============================================================\n";

$pdo->exec('SET FOREIGN_KEY_CHECKS = 0');
try {
if ($fresh) {
    foreach (['user_wallets', 'user_addresses', 'order_messages', 'reviews', 'order_status_log', 'order_items', 'orders', 'couriers', 'menu_items', 'restaurants', 'users'] as $tbl) {
        $pdo->exec("TRUNCATE TABLE {$tbl}");
    }
    echo "[TEMİZLENDİ] Tüm tablolar --fresh moduyla sıfırlandı.\n";
}

$demoHash = password_hash('hash123', PASSWORD_DEFAULT);

$users = [
    [1, 'ahmet_musteri', 'ahmet@ornek.com', $demoHash, 'Ahmet Yılmaz', '05551112233', 'customer', '2026-10-20 10:00:00'],
    [2, 'ayse_musteri', 'ayse@ornek.com', $demoHash, 'Ayşe Kaya', '05552223344', 'customer', '2026-10-20 10:05:00'],
    [3, 'mehmet_musteri', 'mehmet@ornek.com', $demoHash, 'Mehmet Demir', '05553334455', 'customer', '2026-10-20 10:10:00'],
    [4, 'restoran_lezzet', 'lezzet@ornek.com', $demoHash, 'Lezzet Kebap', '02163334455', 'restaurant', '2026-10-20 09:00:00'],
    [5, 'restoran_burger', 'burger@ornek.com', $demoHash, 'Burger Lab', '02164445566', 'restaurant', '2026-10-20 09:10:00'],
    [6, 'restoran_pizza', 'pizza@ornek.com', $demoHash, 'Pizza Roma', '02165556677', 'restaurant', '2026-10-20 09:20:00'],
    [7, 'kurye_ali', 'ali.kurye@ornek.com', $demoHash, 'Ali Kaya', '05554445566', 'courier', '2026-10-20 08:30:00'],
    [8, 'kurye_veli', 'veli.kurye@ornek.com', $demoHash, 'Veli Demir', '05555556677', 'courier', '2026-10-20 08:35:00'],
    [9, 'kurye_can', 'can.kurye@ornek.com', $demoHash, 'Can Öz', '05556667788', 'courier', '2026-10-20 08:40:00'],
    [10, 'admin_mustafa', 'mustafaguresir@gmail.com', $demoHash, 'Mustafa Güreşir', '05557778899', 'admin', '2026-10-20 08:00:00'],
];

$stmtUser = $pdo->prepare(
    'INSERT INTO users (id, username, email, password_hash, full_name, phone, role, created_at)
     VALUES (?, ?, ?, ?, ?, ?, ?, ?)
     ON DUPLICATE KEY UPDATE email = VALUES(email), password_hash = VALUES(password_hash), full_name = VALUES(full_name), phone = VALUES(phone)'
);
foreach ($users as $u) {
    $stmtUser->execute($u);
}
echo "[OK] 10 Kullanıcı (demo parola: hash123 -> Bcrypt) yüklendi.\n";

$restaurants = [
    [1, 4, 'Lezzet Kebap Salonu', 12, 8, 40.985000, 29.028000, 'Moda, Kadıköy', '0216 444 10 01', 1],
    [2, 5, 'Burger Lab', 16, 12, 40.988000, 29.031000, 'Bahariye, Kadıköy', '0216 444 20 02', 1],
    [3, 6, 'Pizza Roma', 8, 19, 40.991000, 29.025000, 'Çarşı, Kadıköy', '0216 333 30 03', 1],
    [4, 4, 'Sushico Express', 14, 16, 40.983000, 29.029000, 'Moda, Kadıköy', '0216 222 40 04', 1],
    [5, 5, 'Tatlı Dünyası', 10, 14, 40.975000, 29.035000, 'Fenerbahçe, Kadıköy', '0216 777 50 05', 1],
    [6, 6, 'Tavuk Dünyası', 18, 10, 40.989000, 29.034000, 'Altıyol, Kadıköy', '0216 888 60 06', 1],
    [7, 4, 'Deniz Balık Lokantası', 5, 28, 40.963000, 29.062000, 'Caddebostan Sahil, Kadıköy', '0216 999 70 07', 1],
];
$stmtRest = $pdo->prepare(
    'INSERT INTO restaurants (id, user_id, name, location_x, location_y, latitude, longitude, neighborhood, phone, is_active)
     VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
     ON DUPLICATE KEY UPDATE name = VALUES(name), latitude = VALUES(latitude), longitude = VALUES(longitude), neighborhood = VALUES(neighborhood), is_active = VALUES(is_active)'
);
foreach ($restaurants as $r) {
    $stmtRest->execute($r);
}
echo "[OK] 7 Restoran yüklendi.\n";

$menuItems = [
    [1, 1, 'Adana Zırh Dürüm', 'Zırh kıyması, köz biber, domates, sumaklı soğan', 190.00, 'Kebap', 1],
    [2, 1, 'Urfa Kebap Porsiyon', 'Acısız zırh eti, bulgur pilavı, köz sebze', 240.00, 'Kebap', 1],
    [3, 1, 'Fındık Lahmacun (3 Adet)', 'Taş fırında çıtır hamur, taze kıymalı harç', 135.00, 'Kebap', 1],
    [4, 1, 'İskender Kebap', 'Dana et, tereyağlı pide, domates sosu ve yoğurt', 290.00, 'Kebap', 1],
    [5, 1, 'Köpüklü Yayık Ayran', '300ml doğal manda-inek sütü karışımı', 35.00, 'İçecek', 1],
    [6, 2, 'Smash Cheeseburger', '140gr dana köfte, çifte cheddar, karamelize soğan', 250.00, 'Burger', 1],
    [7, 2, 'BBQ Bacon Burger', 'Çıtır dana bacon, BBQ sos, cheddar, soğan halkası', 280.00, 'Burger', 1],
    [8, 2, 'Truffle Parmesan Fries', 'Trüf yağı, rendelenmiş parmesan, cajun baharatı', 95.00, 'Yan Ürün', 1],
    [9, 2, 'Nane Limonata', '330ml taze sıkım ev yapımı limonata', 50.00, 'İçecek', 1],
    [10, 3, 'Margherita Pizza', 'San Marzano domates, manda mozzarella, fesleğen', 230.00, 'Pizza', 1],
    [11, 3, 'Pepperoni Pizza', 'İtalyan sucuk, kekik, bol mozzarella', 280.00, 'Pizza', 1],
    [12, 3, '4 Mevsim Pizza', 'Mantar, zeytin, biber, sucuk ve mozzarella', 265.00, 'Pizza', 1],
    [13, 3, 'İtalyan Tiramisu', 'Mascarpone peyniri, espresso, kedi dili bisküvi', 120.00, 'Tatlı', 1],
    [14, 4, 'California Roll (8 Parça)', 'Yengeç, avokado, salatalık, tobiko kaplamalı', 310.00, 'Sushi', 1],
    [15, 4, 'Somon Teriyaki Bowl', 'Izgara somon, buharda pirinç, edamame, teriyaki', 360.00, 'Sushi', 1],
    [16, 4, 'Çıtır Tavuk Noodle', 'Wok tavada sebzeler, kızarmış tavuk, susam', 220.00, 'Noodle', 1],
    [17, 4, 'Ebi Tempura (6 Adet)', 'Çıtır hamurlu karides tempura, tatlı biber sosu', 290.00, 'Sushi', 1],
    [18, 5, 'Belçika Waffle', 'Çilek, muz, fındık, sıcak Belçika çikolatası', 175.00, 'Tatlı', 1],
    [19, 5, 'San Sebastian Cheesecake', 'Karamelize yanık üst tabaka, akışkan krema dolgu', 140.00, 'Tatlı', 1],
    [20, 5, 'Buzlu Karamel Macchiato', 'Espresso, soğuk süt, vanilya, karamel şurubu', 75.00, 'Kahve', 1],
    [21, 5, 'Çikolatalı Profiterol', 'Choux hamur, vanilyalı krema, sıcak çikolata', 110.00, 'Tatlı', 1],
    [22, 6, 'Çıtır Tavuk Menü', '4 parça çıtır tavuk, patates, sos ve içecek', 195.00, 'Tavuk', 1],
    [23, 6, 'Izgara Tavuk Wrap', 'Izgara tavuk, marul, domates, sarı mustard sos', 150.00, 'Tavuk', 1],
    [24, 6, 'Tavuk Kanat (10 Adet)', 'Acılı/sade sos seçenekli, ranch dip sos ile', 180.00, 'Tavuk', 1],
    [25, 7, 'Lüfer Izgara', 'Taze günün lüferi, zeytinyağlı, limon ve roka', 380.00, 'Balık', 1],
    [26, 7, 'Karides Güveç', 'Tereyağlı sarımsaklı sos, ekmek ile servis', 320.00, 'Balık', 1],
    [27, 7, 'Levrek Buğulama', 'Buharda pişirilmiş, taze sebzeler ve limon', 340.00, 'Balık', 1],
];
$stmtMenu = $pdo->prepare(
    'INSERT INTO menu_items (id, restaurant_id, name, description, price, category, is_available)
     VALUES (?, ?, ?, ?, ?, ?, ?)
     ON DUPLICATE KEY UPDATE name = VALUES(name), price = VALUES(price), category = VALUES(category)'
);
foreach ($menuItems as $m) {
    $stmtMenu->execute($m);
}
echo "[OK] 27 Menü Ürünü yüklendi.\n";

$couriers = [
    [1, 7, 'Ali Kaya (Kadıköy Rıhtım)', 'Motor', 14, 10, 40.991000, 29.025000, 'Rıhtım, Kadıköy', 1, 'musait'],
    [2, 8, 'Veli Demir (Fenerbahçe)', 'Motor', 30, 28, 40.976000, 29.038000, 'Fenerbahçe, Kadıköy', 1, 'musait'],
    [3, 9, 'Can Yıldız (Bahariye)', 'E-Bisiklet', 8, 16, 40.988000, 29.031000, 'Bahariye, Kadıköy', 0, 'musait'],
    [4, null, 'Mehmet Arslan (Yeldeğirmeni)', 'Scooter', 10, 6, 40.995000, 29.028000, 'Yeldeğirmeni, Kadıköy', 0, 'mesgul'],
];
$stmtCourier = $pdo->prepare(
    'INSERT INTO couriers (id, user_id, name, vehicle_type, current_x, current_y, latitude, longitude, neighborhood, active_orders_count, status)
     VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
     ON DUPLICATE KEY UPDATE latitude = VALUES(latitude), longitude = VALUES(longitude), status = VALUES(status), active_orders_count = VALUES(active_orders_count)'
);
foreach ($couriers as $c) {
    $stmtCourier->execute($c);
}
echo "[OK] 4 Kurye yüklendi.\n";

$orders = [
    [1, 1, 1, 2, 'alindi', 'courier', 380.00, 18, 14, 40.986000, 29.029000, '30 dk', date('Y-m-d H:i:s', strtotime('-15 minutes'))],
    [2, 2, 2, null, 'hazirlaniyor', 'courier', 345.00, 15, 11, 40.989000, 29.027000, '25 dk', date('Y-m-d H:i:s', strtotime('-10 minutes'))],
    [3, 1, 3, 1, 'yolda', 'courier', 280.00, 18, 14, 40.985000, 29.028000, '10 dk', date('Y-m-d H:i:s', strtotime('-30 minutes'))],
    [4, 3, 1, 3, 'teslim_edildi', 'courier', 480.00, 20, 26, 40.984000, 29.030000, 'Tamamlandı', date('Y-m-d H:i:s', strtotime('-120 minutes'))],
];
$stmtOrder = $pdo->prepare(
    'INSERT INTO orders (id, customer_id, restaurant_id, courier_id, status, delivery_mode, total_amount, delivery_x, delivery_y, delivery_latitude, delivery_longitude, estimated_delivery_time, created_at)
     VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
     ON DUPLICATE KEY UPDATE courier_id = VALUES(courier_id), status = VALUES(status), total_amount = VALUES(total_amount)'
);
foreach ($orders as $o) {
    $stmtOrder->execute($o);
}

$orderItems = [
    [1, 1, 1, 'Adana Zırh Dürüm', 2, 190.00, 380.00],
    [2, 2, 6, 'Smash Cheeseburger', 1, 250.00, 250.00],
    [3, 2, 8, 'Truffle Parmesan Fries', 1, 95.00, 95.00],
    [4, 3, 11, 'Pepperoni Pizza', 1, 280.00, 280.00],
    [5, 4, 2, 'Urfa Kebap Porsiyon', 2, 240.00, 480.00],
];
$stmtOI = $pdo->prepare(
    'INSERT INTO order_items (id, order_id, menu_item_id, item_name, quantity, unit_price, subtotal)
     VALUES (?, ?, ?, ?, ?, ?, ?)
     ON DUPLICATE KEY UPDATE quantity = VALUES(quantity), subtotal = VALUES(subtotal)'
);
foreach ($orderItems as $oi) {
    $stmtOI->execute($oi);
}
echo "[OK] 4 Başlangıç Siparişi ve 5 Sipariş Kalemi yüklendi.\n";

$audits = [
    [1, 4, 'yolda', 'Sipariş Teslim Edildi', 9, 'Can Yıldız (Kurye)', 'Sipariş #4 — Lezzet Kebap Salonu • 480.00 ₺', date('Y-m-d H:i:s', strtotime('-120 minutes'))],
    [2, 3, 'hazir', 'Durum Geçişi: yolda', 7, 'Ali Kaya (Kurye)', 'Sipariş #3 — Pizza Roma • 280.00 ₺', date('Y-m-d H:i:s', strtotime('-30 minutes'))],
    [3, 2, 'alindi', 'Durum Geçişi: hazirlaniyor', 5, 'Burger Lab (Mutfak)', 'Sipariş #2 — 345.00 ₺', date('Y-m-d H:i:s', strtotime('-10 minutes'))],
    [4, 1, null, 'Yeni Sipariş Oluşturuldu', 1, 'Ahmet Yılmaz (Müşteri)', 'Sipariş #1 — Lezzet Kebap Salonu • 380.00 ₺ (Kurye: Veli Demir)', date('Y-m-d H:i:s', strtotime('-15 minutes'))],
];
$stmtAudit = $pdo->prepare(
    'INSERT INTO order_status_log (id, order_id, previous_status, new_status, changed_by_user_id, actor_label, comment, created_at)
     VALUES (?, ?, ?, ?, ?, ?, ?, ?)
     ON DUPLICATE KEY UPDATE comment = VALUES(comment)'
);
foreach ($audits as $a) {
    $stmtAudit->execute($a);
}

$reviews = [
    [1, 4, 1, 3, 5, 5, 5, 5.00, '["Sıcacık Geldi","Süper Hızlı"]', 'Urfa kebap porsiyonu tam kıvamında ve dumanı üstünde geldi, teşekkürler!'],
    [2, null, 2, 1, 5, 5, 4, 4.70, '["Doyurucu Porsiyon","Özenli Paket"]', 'Smash Cheeseburger ve trüflü patates Kadıköy\'de tek geçilir.'],
    [3, null, 3, 2, 5, 4, 5, 4.70, '["Sıcacık Geldi","Kurye Çok Kibardı"]', 'İnce çıtır hamur, bol mozzarella. Kurye Ali Bey çok nazikti.'],
];
$stmtRev = $pdo->prepare(
    'INSERT INTO reviews (id, order_id, restaurant_id, user_id, taste_score, speed_score, service_score, avg_rating, tags_json, comment)
     VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
     ON DUPLICATE KEY UPDATE comment = VALUES(comment)'
);
foreach ($reviews as $rev) {
    $stmtRev->execute($rev);
}

$stmtMsg = $pdo->prepare(
    'INSERT INTO order_messages (id, order_id, sender_id, sender_role, sender_name, message_text)
     VALUES (?, ?, ?, ?, ?, ?)
     ON DUPLICATE KEY UPDATE message_text = VALUES(message_text)'
);
$stmtMsg->execute([
    1,
    3,
    7,
    'courier',
    'Ali Kaya',
    'Merhaba Ahmet Bey! Pizza Roma siparişinizi aldım, Moda Caddesi üzerinden 5 dakika içinde kapınızdayım.',
]);

$addresses = [
    [1, 1, 'Evim (Moda)', 'Moda Cad. No:14/2 Kadıköy', 18, 14, 40.984000, 29.027000, 'Moda, Kadıköy', 1],
    [2, 1, 'İş Yerim (Bahariye)', 'Bahariye Cad. Süreyya Plaza No:22 K:3', 15, 11, 40.988500, 29.031500, 'Bahariye, Kadıköy', 0],
    [3, 1, 'Sahil / Kalamış', 'Münir Nurettin Selçuk Cad. No:8/4 Kalamış', 20, 26, 40.974000, 29.041000, 'Kalamış Marina, Kadıköy', 0],
];
$stmtAddr = $pdo->prepare(
    'INSERT INTO user_addresses (id, user_id, title, address_desc, location_x, location_y, latitude, longitude, neighborhood, is_default)
     VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
     ON DUPLICATE KEY UPDATE address_desc = VALUES(address_desc)'
);
foreach ($addresses as $addr) {
    $stmtAddr->execute($addr);
}

$pdo->exec('INSERT INTO user_wallets (user_id, wallet_points) VALUES (1, 145) ON DUPLICATE KEY UPDATE wallet_points = VALUES(wallet_points)');
} finally {
    $pdo->exec('SET FOREIGN_KEY_CHECKS = 1');
}

echo "[OK] Denetim kayıtları (4), Değerlendirmeler (3), Mesajlar (1), Adresler (3) & Cüzdan yüklendi.\n";
echo "==============================================================\n";
echo "AŞAMA 3 VERİTABANI TOHUMLAMA BAŞARIYLA TAMAMLANDI!\n";
echo "==============================================================\n";
