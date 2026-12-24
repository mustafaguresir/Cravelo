<?php
declare(strict_types=1);

namespace App\Tests\Unit;

use App\Database\DatabaseConfig;
use App\Database\DatabaseConnection;
use App\Enum\CourierStatus;
use App\Enum\OrderStatus;
use App\Enum\UserRole;
use App\Model\Courier;
use App\Model\MenuItem;
use App\Model\Order;
use App\Model\OrderItem;
use App\Model\Restaurant;
use App\Model\User;
use App\Repository\MySql\MySqlCourierRepository;
use App\Repository\MySql\MySqlOrderRepository;
use App\Repository\MySql\MySqlPlatformDataRepository;
use App\Repository\MySql\MySqlRestaurantRepository;
use App\Repository\MySql\MySqlUserRepository;
use App\Service\OrderService;
use App\Service\PlatformFeatureService;
use InvalidArgumentException;
use PDO;
use PDOException;
use PHPUnit\Framework\TestCase;

final class PdoMySqlRepositoriesTest extends TestCase
{
    private PDO $pdo;
    private MySqlUserRepository $userRepo;
    private MySqlRestaurantRepository $restRepo;
    private MySqlCourierRepository $courierRepo;
    private MySqlOrderRepository $orderRepo;
    private MySqlPlatformDataRepository $platformRepo;

    protected function setUp(): void
    {
        DatabaseConnection::reset();

        if (getenv('DB_TEST_MYSQL') === '1') {
            $cfg = DatabaseConfig::fromEnvironment();
            $cfg['driver'] = 'mysql';
            $this->pdo = DatabaseConnection::getPdo($cfg);
            $this->pdo->exec('SET FOREIGN_KEY_CHECKS = 0');
            foreach ([
                'user_wallets', 'user_addresses', 'order_messages', 'reviews',
                'order_status_log', 'order_items', 'orders', 'couriers', 'menu_items', 'restaurants', 'users'
            ] as $tbl) {
                $this->pdo->exec("TRUNCATE TABLE {$tbl}");
            }
            $this->pdo->exec('SET FOREIGN_KEY_CHECKS = 1');
        } else {
            $this->pdo = DatabaseConnection::getPdo([
                'driver' => 'sqlite',
                'dsn' => 'sqlite::memory:',
            ]);
            $this->createSqliteSchema($this->pdo);
        }

        $this->userRepo = new MySqlUserRepository($this->pdo);
        $this->restRepo = new MySqlRestaurantRepository($this->pdo);
        $this->courierRepo = new MySqlCourierRepository($this->pdo);
        $this->orderRepo = new MySqlOrderRepository($this->pdo);
        $this->platformRepo = new MySqlPlatformDataRepository($this->pdo);
    }

    protected function tearDown(): void
    {
        DatabaseConnection::reset();
    }

    private function createSqliteSchema(PDO $pdo): void
    {
        $pdo->exec('CREATE TABLE users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            full_name TEXT NOT NULL,
            phone TEXT NOT NULL DEFAULT "",
            role TEXT NOT NULL DEFAULT "customer",
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )');

        $pdo->exec('CREATE TABLE restaurants (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            location_x INTEGER NOT NULL DEFAULT 12,
            location_y INTEGER NOT NULL DEFAULT 8,
            latitude REAL NOT NULL DEFAULT 40.985,
            longitude REAL NOT NULL DEFAULT 29.028,
            neighborhood TEXT NOT NULL DEFAULT "Moda, Kadıköy",
            phone TEXT NOT NULL DEFAULT "",
            is_active INTEGER NOT NULL DEFAULT 1,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )');

        $pdo->exec('CREATE TABLE menu_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            restaurant_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            description TEXT,
            price REAL NOT NULL,
            category TEXT NOT NULL DEFAULT "Ana Yemek",
            image_url TEXT NULL,
            is_available INTEGER NOT NULL DEFAULT 1,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (restaurant_id) REFERENCES restaurants(id) ON DELETE CASCADE
        )');

        $pdo->exec('CREATE TABLE couriers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NULL UNIQUE,
            name TEXT NOT NULL,
            vehicle_type TEXT NOT NULL DEFAULT "Motor",
            current_x INTEGER NOT NULL DEFAULT 14,
            current_y INTEGER NOT NULL DEFAULT 10,
            latitude REAL NOT NULL DEFAULT 40.991,
            longitude REAL NOT NULL DEFAULT 29.025,
            neighborhood TEXT NOT NULL DEFAULT "Rıhtım, Kadıköy",
            active_orders_count INTEGER NOT NULL DEFAULT 0,
            status TEXT NOT NULL DEFAULT "musait",
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
        )');

        $pdo->exec('CREATE TABLE orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER NOT NULL,
            restaurant_id INTEGER NOT NULL,
            courier_id INTEGER NULL,
            status TEXT NOT NULL DEFAULT "alindi",
            delivery_mode TEXT NOT NULL DEFAULT "courier",
            total_amount REAL NOT NULL,
            delivery_x INTEGER NOT NULL DEFAULT 18,
            delivery_y INTEGER NOT NULL DEFAULT 14,
            delivery_latitude REAL NOT NULL DEFAULT 40.985,
            delivery_longitude REAL NOT NULL DEFAULT 29.028,
            estimated_delivery_time TEXT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (customer_id) REFERENCES users(id),
            FOREIGN KEY (restaurant_id) REFERENCES restaurants(id),
            FOREIGN KEY (courier_id) REFERENCES couriers(id) ON DELETE SET NULL
        )');

        $pdo->exec('CREATE TABLE order_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER NOT NULL,
            menu_item_id INTEGER NOT NULL,
            item_name TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            unit_price REAL NOT NULL,
            subtotal REAL NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE,
            FOREIGN KEY (menu_item_id) REFERENCES menu_items(id)
        )');

        $pdo->exec('CREATE TABLE order_status_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER NULL,
            previous_status TEXT NULL,
            new_status TEXT NOT NULL,
            changed_by_user_id INTEGER NULL,
            actor_label TEXT NOT NULL DEFAULT "Sistem",
            comment TEXT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )');

        $pdo->exec('CREATE TABLE reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER NULL,
            restaurant_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            taste_score INTEGER NOT NULL DEFAULT 5,
            speed_score INTEGER NOT NULL DEFAULT 5,
            service_score INTEGER NOT NULL DEFAULT 5,
            avg_rating REAL NOT NULL DEFAULT 5.0,
            tags_json TEXT NULL,
            comment TEXT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(order_id, user_id)
        )');

        $pdo->exec('CREATE TABLE order_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER NOT NULL,
            sender_id INTEGER NOT NULL,
            sender_role TEXT NOT NULL,
            sender_name TEXT NOT NULL,
            message_text TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )');

        $pdo->exec('CREATE TABLE user_addresses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            address_desc TEXT NOT NULL,
            location_x INTEGER NOT NULL DEFAULT 18,
            location_y INTEGER NOT NULL DEFAULT 14,
            latitude REAL NOT NULL DEFAULT 40.984,
            longitude REAL NOT NULL DEFAULT 29.027,
            neighborhood TEXT NOT NULL DEFAULT "Moda, Kadıköy",
            is_default INTEGER NOT NULL DEFAULT 0,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )');

        $pdo->exec('CREATE TABLE user_wallets (
            user_id INTEGER PRIMARY KEY,
            wallet_points INTEGER NOT NULL DEFAULT 145,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP
        )');
    }

    /**
     * @return array{customer_id: int, rest_owner_id: int, restaurant_id: int, item_id: int, courier_user_id: int, courier1_id: int, courier2_id: int}
     */
    private function seedMinimalFixtures(): array
    {
        $custId = $this->userRepo->save(new User(0, 'ahmet_musteri', User::hashPassword('hash123'), 'Ahmet Yılmaz', '05551112233', UserRole::CUSTOMER, 'ahmet@ornek.com'));
        $restOwnerId = $this->userRepo->save(new User(0, 'restoran_lezzet', User::hashPassword('hash123'), 'Lezzet Kebap', '02163334455', UserRole::RESTAURANT, 'lezzet@ornek.com'));
        $courUserId = $this->userRepo->save(new User(0, 'kurye_ali', User::hashPassword('hash123'), 'Ali Kaya', '05554445566', UserRole::COURIER, 'ali.kurye@ornek.com'));
        $cour2UserId = $this->userRepo->save(new User(0, 'kurye_veli', User::hashPassword('hash123'), 'Veli Demir', '05555556677', UserRole::COURIER, 'veli.kurye@ornek.com'));

        $restId = $this->restRepo->save(new Restaurant(0, $restOwnerId, 'Lezzet Kebap Salonu', 12, 8, '0216 444 10 01', true, 40.9850, 29.0280, 'Moda, Kadıköy'));
        $itemId = $this->restRepo->saveMenuItem(new MenuItem(0, $restId, 'Adana Zırh Dürüm', 'Zırh kıyması', 190.0, 'Kebap', true, null));

        $c1Id = $this->courierRepo->save(new Courier(0, $courUserId, 'Ali Kaya (Rıhtım)', 14, 10, 2, CourierStatus::MUSAIT, 40.9910, 29.0250, 'Rıhtım, Kadıköy'));
        $c2Id = $this->courierRepo->save(new Courier(0, $cour2UserId, 'Veli Demir (Fenerbahçe)', 30, 28, 0, CourierStatus::MUSAIT, 40.9760, 29.0380, 'Fenerbahçe, Kadıköy'));

        return [
            'customer_id' => $custId,
            'rest_owner_id' => $restOwnerId,
            'restaurant_id' => $restId,
            'item_id' => $itemId,
            'courier_user_id' => $courUserId,
            'courier1_id' => $c1Id,
            'courier2_id' => $c2Id,
        ];
    }

    public function testUserRepositoryCrudAndDuplicateUsernameRejection(): void
    {
        $id = $this->userRepo->save(new User(0, 'zeynep_test', User::hashPassword('secret123'), 'Zeynep Test', '05551234567', UserRole::CUSTOMER, 'zeynep@ornek.com'));
        $this->assertGreaterThan(0, $id);

        $byName = $this->userRepo->findByUsername('ZEYNEP_TEST');
        $this->assertNotNull($byName);
        $this->assertTrue($byName->verifyPassword('secret123'));

        $byEmail = $this->userRepo->findByUsername('zeynep@ornek.com');
        $this->assertNotNull($byEmail);
        $this->assertSame($id, $byEmail->id);

        $byName->fullName = 'Zeynep Güncel';
        $this->userRepo->save($byName);
        $reloaded = $this->userRepo->findById($id);
        $this->assertNotNull($reloaded);
        $this->assertSame('Zeynep Güncel', $reloaded->fullName);

        // Mükerrer kullanıcı adı engeli
        try {
            $this->userRepo->save(new User(0, 'zeynep_test', User::hashPassword('secret123'), 'Kopya', '05550000000', UserRole::CUSTOMER, 'kopya@ornek.com'));
            $this->fail('Mükerrer kullanıcı adı InvalidArgumentException fırlatmalıydı.');
        } catch (InvalidArgumentException $e) {
            $this->assertStringContainsString('kullanımda', $e->getMessage());
        }

        $this->assertTrue($this->userRepo->delete($id));
        $this->assertNull($this->userRepo->findById($id));
    }

    public function testRestaurantAndMenuItemRepositoryCrud(): void
    {
        $ownerId = $this->userRepo->save(new User(0, 'chef_owner', User::hashPassword('hash123'), 'Chef Owner', '05551110000', UserRole::RESTAURANT, 'chef@ornek.com'));
        $restId = $this->restRepo->save(new Restaurant(0, $ownerId, 'Moda Kitchen', 12, 8, '0216 111 22 33', true, 40.985, 29.028, 'Moda'));

        $foundRest = $this->restRepo->findByUserId($ownerId);
        $this->assertNotNull($foundRest);
        $this->assertSame($restId, $foundRest->id);

        $itemId = $this->restRepo->saveMenuItem(new MenuItem(0, $restId, 'Özel Iskender', 'Tereyağlı', 295.5, 'Kebap', true, 'https://example.com/isk.jpg'));
        $item = $this->restRepo->findMenuItemById($itemId);
        $this->assertNotNull($item);
        $this->assertSame('https://example.com/isk.jpg', $item->image);

        $item->isAvailable = false;
        $item->price = 310.0;
        $this->restRepo->saveMenuItem($item);

        $items = $this->restRepo->getMenuItems($restId);
        $this->assertCount(1, $items);
        $this->assertFalse($items[0]->isAvailable);
        $this->assertEqualsWithDelta(310.0, $items[0]->price, 0.01);
    }

    public function testCourierRepositoryFindAvailableAndWorkloadCounters(): void
    {
        $fx = $this->seedMinimalFixtures();
        // userId <= 0 olan kurye SQL NULL olarak saklanmalı ve findByUserId(0) null dönmeli
        $guestCourierId = $this->courierRepo->save(new Courier(0, 0, 'Mehmet (Mola)', 10, 6, 0, CourierStatus::MESGUL, 40.995, 29.028, 'Yeldeğirmeni'));
        $this->assertNull($this->courierRepo->findByUserId(0));

        $available = $this->courierRepo->findAvailable();
        $availIds = array_map(static fn(Courier $c): int => $c->id, $available);
        $this->assertContains($fx['courier1_id'], $availIds);
        $this->assertContains($fx['courier2_id'], $availIds);
        $this->assertNotContains($guestCourierId, $availIds);

        // İş yükü artırma & azaltma (0'ın altına düşmeme koruması)
        $this->courierRepo->incrementActiveOrders($fx['courier2_id']);
        $c2 = $this->courierRepo->findById($fx['courier2_id']);
        $this->assertNotNull($c2);
        $this->assertSame(1, $c2->activeOrdersCount);

        $this->courierRepo->decrementActiveOrders($fx['courier2_id']);
        $this->courierRepo->decrementActiveOrders($fx['courier2_id']);
        $c2After = $this->courierRepo->findById($fx['courier2_id']);
        $this->assertNotNull($c2After);
        $this->assertSame(0, $c2After->activeOrdersCount);
    }

    public function testOrderRepositorySaveWithTransactionCommitsAndRollsBackOnError(): void
    {
        $fx = $this->seedMinimalFixtures();

        // 1. Geçerli Transaction Commit
        $goodOrder = new Order(0, $fx['customer_id'], $fx['restaurant_id'], $fx['courier2_id'], OrderStatus::ALINDI, 380.0);
        $goodItems = [new OrderItem(0, 0, $fx['item_id'], 'Adana Zırh Dürüm', 2, 190.0, 380.0)];
        $savedId = $this->orderRepo->saveWithTransaction($goodOrder, $goodItems);
        $this->assertGreaterThan(0, $savedId);

        $reloaded = $this->orderRepo->findById($savedId);
        $this->assertNotNull($reloaded);
        $this->assertCount(1, $reloaded->items);

        // 2. FK Hatalı kalemle Transaction Rollback (yetim sipariş kaydı kalmamalı!)
        $badOrder = new Order(0, $fx['customer_id'], $fx['restaurant_id'], null, OrderStatus::ALINDI, 100.0);
        $badItems = [new OrderItem(0, 0, 999999, 'Var Olmayan Ürün', 1, 100.0, 100.0)];

        try {
            $this->orderRepo->saveWithTransaction($badOrder, $badItems);
            $this->fail('FK ihlali nedeniyle PDOException fırlatılmalı ve rollback çalışmalıydı.');
        } catch (PDOException $e) {
            $this->assertFalse($this->pdo->inTransaction());
        }

        // Yalnızca ilk geçerli sipariş kalmalı
        $this->assertCount(1, $this->orderRepo->findAll());
    }

    public function testOrderRepositoryJoinQueriesAndDailyReport(): void
    {
        $fx = $this->seedMinimalFixtures();
        $today = date('Y-m-d');

        $o1 = new Order(0, $fx['customer_id'], $fx['restaurant_id'], $fx['courier1_id'], OrderStatus::ALINDI, 380.0, 40.985, 29.028, '25 dk', $today . ' 12:00:00');
        $id1 = $this->orderRepo->saveWithTransaction($o1, [new OrderItem(0, 0, $fx['item_id'], 'Adana Zırh Dürüm', 2, 190.0, 380.0)]);

        $o2 = new Order(0, $fx['customer_id'], $fx['restaurant_id'], null, OrderStatus::IPTAL, 190.0, 40.985, 29.028, 'İptal', $today . ' 12:30:00');
        $this->orderRepo->saveWithTransaction($o2, [new OrderItem(0, 0, $fx['item_id'], 'Adana Zırh Dürüm', 1, 190.0, 190.0)]);

        $details = $this->orderRepo->getOrderWithDetails($id1);
        $this->assertNotNull($details);
        $this->assertSame('Ahmet Yılmaz', $details['customer_name']);
        $this->assertSame('Lezzet Kebap Salonu', $details['restaurant_name']);
        $this->assertSame('Ali Kaya (Rıhtım)', $details['courier_name']);
        $this->assertCount(1, $details['items']);

        $custJoin = $this->orderRepo->getCustomerOrdersWithJoin($fx['customer_id']);
        $this->assertCount(2, $custJoin);

        $restJoin = $this->orderRepo->getRestaurantOrdersWithJoin($fx['restaurant_id']);
        $this->assertCount(2, $restJoin);

        $report = $this->orderRepo->getDailyReport($fx['restaurant_id'], $today);
        $this->assertSame(1, $report['total_orders']); // İptal hariç
        $this->assertEqualsWithDelta(380.0, $report['total_revenue'], 0.01);
    }

    public function testUpdateStatusConditionalPreventsConcurrentDoubleTransition(): void
    {
        $fx = $this->seedMinimalFixtures();
        $o = new Order(0, $fx['customer_id'], $fx['restaurant_id'], $fx['courier2_id'], OrderStatus::ALINDI, 190.0);
        $id = $this->orderRepo->saveWithTransaction($o, [new OrderItem(0, 0, $fx['item_id'], 'Adana Zırh Dürüm', 1, 190.0, 190.0)]);

        // İlk eşzamanlı geçiş kazanır
        $first = $this->orderRepo->updateStatusConditional($id, OrderStatus::ALINDI, OrderStatus::HAZIRLANIYOR);
        // İkinci eşzamanlı geçiş eski 'alindi' beklentisiyle 0 satır günceller ve reddedilir
        $second = $this->orderRepo->updateStatusConditional($id, OrderStatus::ALINDI, OrderStatus::IPTAL);

        $this->assertTrue($first);
        $this->assertFalse($second);

        $reloaded = $this->orderRepo->findById($id);
        $this->assertNotNull($reloaded);
        $this->assertSame(OrderStatus::HAZIRLANIYOR, $reloaded->status);
    }

    public function testOrderServiceAndPlatformFeatureServiceRunEndToEndOnPdoRepositories(): void
    {
        $fx = $this->seedMinimalFixtures();

        $orderService = new OrderService(
            orderRepo: $this->orderRepo,
            restaurantRepo: $this->restRepo,
            courierRepo: $this->courierRepo,
            userRepo: $this->userRepo,
            platformDataRepo: $this->platformRepo
        );
        $featureService = new PlatformFeatureService(
            orderRepo: $this->orderRepo,
            restaurantRepo: $this->restRepo,
            courierRepo: $this->courierRepo,
            userRepo: $this->userRepo,
            orderService: $orderService,
            platformDataRepo: $this->platformRepo
        );

        // 1. Sipariş oluşturma -> Veli (boşta, 1.31 km) otomatik seçilmeli
        $created = $orderService->createOrder(
            customerId: $fx['customer_id'],
            restaurantId: $fx['restaurant_id'],
            totalAmount: 380.0,
            items: [['menu_item_id' => $fx['item_id'], 'quantity' => 2, 'price' => 190.0]]
        );
        $this->assertSame('success', $created['status']);
        $this->assertSame($fx['courier2_id'], $created['assigned_courier']['id']);
        $orderId = (int)$created['order_id'];

        // 2. Durum geçişleri (State Pattern -> PDO, tam teslimat akışı)
        $orderService->transitionStatus($orderId, 'hazirlaniyor', 'restaurant', $fx['rest_owner_id']);
        $orderService->transitionStatus($orderId, 'hazir', 'restaurant', $fx['rest_owner_id']);
        $orderService->transitionStatus($orderId, 'yolda', 'admin');
        $orderService->transitionStatus($orderId, 'teslim_edildi', 'admin');

        // 3. Müşteri & Kurye çift yönlü mesajlaşma -> PDO
        $custSession = ['id' => $fx['customer_id'], 'role' => 'customer', 'fullName' => 'Ahmet Yılmaz'];
        $featureService->sendOrderMessage($custSession, $orderId, 'Zili çalmayınız lütfen.');
        $msgs = $featureService->getOrderMessages($custSession, $orderId);
        $this->assertCount(1, $msgs['messages']);
        $this->assertSame('Zili çalmayınız lütfen.', $msgs['messages'][0]['text']);

        // 4. Değerlendirme -> +25 Puan -> PDO user_wallets & reviews
        $rev = $featureService->submitReview($custSession, [
            'order_id' => $orderId,
            'restaurant_id' => $fx['restaurant_id'],
            'taste' => 5,
            'speed' => 5,
            'service' => 5,
            'tags' => ['Sıcacık Geldi'],
            'comment' => 'PDO ile kusursuz çalıştı!',
        ]);
        $this->assertSame(170, $rev['wallet_points']);

        // 5. KDS yeni ürün ekleme -> PDO menu_items
        $ownerSession = ['id' => $fx['rest_owner_id'], 'role' => 'restaurant', 'fullName' => 'Lezzet Kebap'];
        $savedMenu = $featureService->saveMenuItem($ownerSession, [
            'restaurant_id' => $fx['restaurant_id'],
            'name' => 'PDO Künefe',
            'price' => 160.0,
            'category' => 'Tatlı',
        ]);
        $this->assertSame('PDO Künefe', $savedMenu['item']['name']);

        // 6. Audit Log -> PDO order_status_log
        $logs = $orderService->getAuditLogs();
        $this->assertNotEmpty($logs);
    }

    public function testMigrationSqlFilesExistAndSeedSqlUsesValidHash123Bcrypt(): void
    {
        $root = dirname(__DIR__, 2);
        $this->assertFileExists($root . '/.env.example');
        $this->assertFileExists($root . '/database/migrations/001_create_core_tables.sql');
        $this->assertFileExists($root . '/database/migrations/002_create_platform_feature_tables.sql');
        $this->assertFileExists($root . '/database/migrations/003_add_reporting_and_dispatch_indexes.sql');

        $seedSql = (string)file_get_contents($root . '/database/seed.sql');
        $this->assertGreaterThan(0, preg_match('~\\\'(\\$2y\\$10\\$[^\\\']+)\\\'~', $seedSql, $matches));
        $this->assertTrue(password_verify('hash123', $matches[1]), 'database/seed.sql içindeki Bcrypt özeti hash123 parolasıyla doğrulanmalıdır.');
    }

    public function testWalletPointsAtomicUpsertAndFloorAtZero(): void
    {
        $fx = $this->seedMinimalFixtures();
        $first = $this->platformRepo->adjustWalletPoints($fx['customer_id'], 25);
        $this->assertSame(170, $first);

        $second = $this->platformRepo->adjustWalletPoints($fx['customer_id'], -500);
        $this->assertSame(0, $second);
    }

    public function testDailyReportHandlesInvalidCalendarDatesSafelyAndDuplicateEmailUpdateBlocked(): void
    {
        $fx = $this->seedMinimalFixtures();

        // Geçersiz takvim tarihleri 500 veya silent rollover üretmeden 0 dönmeli
        $invalid1 = $this->orderRepo->getDailyReport($fx['restaurant_id'], '2026-99-99');
        $this->assertSame(0, $invalid1['total_orders']);
        $invalid2 = $this->orderRepo->getDailyReport($fx['restaurant_id'], '2026-02-31');
        $this->assertSame(0, $invalid2['total_orders']);

        // Mevcut kullanıcı güncellemesinde başka kullanıcının e-postasını alma engellenmeli
        $cust = $this->userRepo->findById($fx['customer_id']);
        $this->assertNotNull($cust);
        $cust->email = 'lezzet@ornek.com';
        $this->expectException(InvalidArgumentException::class);
        $this->userRepo->save($cust);
    }

    public function testPreparedStatementsBlockSqlInjectionPayloadsAcrossRepositories(): void
    {
        $fx = $this->seedMinimalFixtures();
        $initialUserCount = count($this->userRepo->findAll());

        // 1. Login / kullanıcı aramada klasik SQL Injection payload'ları hiçbir kullanıcı döndürmemeli ve tabloyu bozmamalı
        $payloads = [
            "' OR '1'='1",
            "ahmet_musteri' --",
            "'; DROP TABLE users; --",
            "' UNION SELECT 1,2,3,4,5,6,7,8 --",
        ];
        foreach ($payloads as $payload) {
            $this->assertNull($this->userRepo->findByUsername($payload));
        }
        $this->assertCount($initialUserCount, $this->userRepo->findAll());

        // 2. Rapor tarih parametresinde SQL Injection denemesi 0 dönmeli ve tablolar sağlam kalmalı
        $injectedReport = $this->orderRepo->getDailyReport($fx['restaurant_id'], "2026-01-01' OR '1'='1");
        $this->assertSame(0, $injectedReport['total_orders']);
        $this->assertSame(0.0, $injectedReport['total_revenue']);

        // 3. Yorum metninde SQL Injection payload'ı kod olarak çalışmadan düz metin saklanmalı
        $maliciousComment = "Harika'); DROP TABLE reviews; --";
        $saved = $this->platformRepo->addReview([
            'order_id' => 0,
            'restaurant_id' => $fx['restaurant_id'],
            'user_id' => $fx['customer_id'],
            'author' => 'Ahmet Yılmaz',
            'taste' => 5,
            'speed' => 5,
            'service' => 5,
            'rating' => 5.0,
            'tags' => ['Güvenli'],
            'comment' => $maliciousComment,
        ]);
        $this->assertSame($maliciousComment, $saved['comment']);
        $reviews = $this->platformRepo->getReviews($fx['restaurant_id']);
        $this->assertCount(1, $reviews);
        $this->assertSame($maliciousComment, $reviews[0]['comment']);
    }
}
