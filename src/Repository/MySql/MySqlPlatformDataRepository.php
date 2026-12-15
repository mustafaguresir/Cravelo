<?php
declare(strict_types=1);

namespace App\Repository\MySql;

use App\Database\DatabaseConnection;
use App\Repository\PlatformDataRepositoryInterface;
use InvalidArgumentException;
use PDO;
use Throwable;

final class MySqlPlatformDataRepository implements PlatformDataRepositoryInterface
{
    private PDO $pdo;

    public function __construct(?PDO $pdo = null)
    {
        $this->pdo = $pdo ?? DatabaseConnection::getPdo();
    }

    public function getAuditLogs(int $limit = 50): array
    {
        $safeLimit = max(1, min(200, $limit));
        $stmt = $this->pdo->prepare(
            "SELECT order_id, previous_status, new_status, actor_label, comment, created_at FROM order_status_log ORDER BY id DESC LIMIT {$safeLimit}"
        );
        $stmt->execute();
        $rows = $stmt->fetchAll();

        $out = [];
        foreach ($rows as $row) {
            $createdAt = (string)($row['created_at'] ?? '');
            $out[] = [
                'time' => strlen($createdAt) >= 19 ? substr($createdAt, 11, 8) : date('H:i:s'),
                'created_at' => $createdAt,
                'action' => (string)($row['new_status'] ?? ''),
                'user' => (string)($row['actor_label'] ?? 'Sistem'),
                'detail' => (string)($row['comment'] ?? ''),
            ];
        }
        return $out;
    }

    public function appendAuditLog(
        string $action,
        string $user,
        string $detail,
        ?int $orderId = null,
        ?string $prevStatus = null,
        ?string $newStatus = null,
        ?int $userId = null
    ): void {
        try {
            $stmt = $this->pdo->prepare(
                'INSERT INTO order_status_log (order_id, previous_status, new_status, changed_by_user_id, actor_label, comment, created_at) VALUES (:oid, :prev, :new_st, :uid, :actor, :comment, :created_at)'
            );
            $stmt->execute([
                ':oid' => ($orderId !== null && $orderId > 0) ? $orderId : null,
                ':prev' => $prevStatus,
                ':new_st' => substr($newStatus ?? $action, 0, 64),
                ':uid' => ($userId !== null && $userId > 0) ? $userId : null,
                ':actor' => substr($user, 0, 120),
                ':comment' => substr($detail, 0, 255),
                ':created_at' => date('Y-m-d H:i:s'),
            ]);
        } catch (Throwable $e) {
            error_log('[MySqlPlatformDataRepository::appendAuditLog] ' . $e->getMessage());
        }
    }

    public function getReviews(?int $restaurantId = null): array
    {
        if ($restaurantId !== null && $restaurantId > 0) {
            $stmt = $this->pdo->prepare(
                'SELECT r.id, r.order_id, r.restaurant_id, r.user_id, u.full_name AS author, r.taste_score, r.speed_score, r.service_score, r.avg_rating, r.tags_json, r.comment, r.created_at
                 FROM reviews r
                 INNER JOIN users u ON u.id = r.user_id
                 WHERE r.restaurant_id = :rid
                 ORDER BY r.id DESC'
            );
            $stmt->execute([':rid' => $restaurantId]);
        } else {
            $stmt = $this->pdo->query(
                'SELECT r.id, r.order_id, r.restaurant_id, r.user_id, u.full_name AS author, r.taste_score, r.speed_score, r.service_score, r.avg_rating, r.tags_json, r.comment, r.created_at
                 FROM reviews r
                 INNER JOIN users u ON u.id = r.user_id
                 ORDER BY r.id DESC'
            );
        }

        $out = [];
        foreach ($stmt->fetchAll() as $row) {
            $tagsDecoded = is_string($row['tags_json'] ?? null) ? json_decode((string)$row['tags_json'], true) : [];
            $out[] = [
                'id' => (int)$row['id'],
                'order_id' => isset($row['order_id']) ? (int)$row['order_id'] : 0,
                'restaurant_id' => (int)$row['restaurant_id'],
                'user_id' => (int)$row['user_id'],
                'author' => (string)($row['author'] ?? 'Cravelo Müşterisi'),
                'taste' => (int)$row['taste_score'],
                'speed' => (int)$row['speed_score'],
                'service' => (int)$row['service_score'],
                'rating' => (float)$row['avg_rating'],
                'tags' => is_array($tagsDecoded) ? $tagsDecoded : [],
                'comment' => (string)($row['comment'] ?? ''),
                'created_at' => (string)($row['created_at'] ?? ''),
            ];
        }
        return $out;
    }

    public function hasUserReviewedOrder(int $orderId, int $userId): bool
    {
        if ($orderId <= 0 || $userId <= 0) {
            return false;
        }
        $stmt = $this->pdo->prepare('SELECT id FROM reviews WHERE order_id = :oid AND user_id = :uid LIMIT 1');
        $stmt->execute([':oid' => $orderId, ':uid' => $userId]);
        return $stmt->fetch() !== false;
    }

    public function addReview(array $review): array
    {
        $orderId = (int)($review['order_id'] ?? 0);
        $userId = (int)($review['user_id'] ?? 0);
        if ($orderId > 0 && $this->hasUserReviewedOrder($orderId, $userId)) {
            throw new InvalidArgumentException('Bu sipariş için daha önce değerlendirme yaptınız.');
        }

        $tags = is_array($review['tags'] ?? null) ? $review['tags'] : [];
        $createdAt = (string)($review['created_at'] ?? date('Y-m-d H:i:s'));

        $stmt = $this->pdo->prepare(
            'INSERT INTO reviews (order_id, restaurant_id, user_id, taste_score, speed_score, service_score, avg_rating, tags_json, comment, created_at)
             VALUES (:oid, :rid, :uid, :taste, :speed, :service, :avg, :tags, :comment, :created_at)'
        );
        $stmt->execute([
            ':oid' => $orderId > 0 ? $orderId : null,
            ':rid' => (int)($review['restaurant_id'] ?? 0),
            ':uid' => $userId,
            ':taste' => (int)($review['taste'] ?? 5),
            ':speed' => (int)($review['speed'] ?? 5),
            ':service' => (int)($review['service'] ?? 5),
            ':avg' => (float)($review['rating'] ?? 5.0),
            ':tags' => json_encode($tags, JSON_UNESCAPED_UNICODE),
            ':comment' => (string)($review['comment'] ?? ''),
            ':created_at' => $createdAt,
        ]);

        return [
            'id' => (int)$this->pdo->lastInsertId(),
            'order_id' => $orderId,
            'restaurant_id' => (int)($review['restaurant_id'] ?? 0),
            'user_id' => $userId,
            'author' => (string)($review['author'] ?? 'Cravelo Müşterisi'),
            'taste' => (int)($review['taste'] ?? 5),
            'speed' => (int)($review['speed'] ?? 5),
            'service' => (int)($review['service'] ?? 5),
            'rating' => (float)($review['rating'] ?? 5.0),
            'tags' => $tags,
            'comment' => (string)($review['comment'] ?? ''),
            'created_at' => $createdAt,
        ];
    }

    public function getOrderMessages(int $orderId): array
    {
        $stmt = $this->pdo->prepare(
            'SELECT id, order_id, sender_id, sender_role, sender_name, message_text, created_at FROM order_messages WHERE order_id = :oid ORDER BY id ASC'
        );
        $stmt->execute([':oid' => $orderId]);
        $out = [];
        foreach ($stmt->fetchAll() as $row) {
            $createdAt = (string)($row['created_at'] ?? '');
            $out[] = [
                'id' => (int)$row['id'],
                'order_id' => (int)$row['order_id'],
                'sender_id' => (int)$row['sender_id'],
                'sender_role' => (string)$row['sender_role'],
                'sender_name' => (string)$row['sender_name'],
                'text' => (string)$row['message_text'],
                'time' => strlen($createdAt) >= 16 ? substr($createdAt, 11, 5) : date('H:i'),
                'created_at' => $createdAt,
            ];
        }
        return $out;
    }

    public function addOrderMessage(array $message): array
    {
        $createdAt = (string)($message['created_at'] ?? date('Y-m-d H:i:s'));
        $stmt = $this->pdo->prepare(
            'INSERT INTO order_messages (order_id, sender_id, sender_role, sender_name, message_text, created_at)
             VALUES (:oid, :sid, :srole, :sname, :txt, :created_at)'
        );
        $stmt->execute([
            ':oid' => (int)($message['order_id'] ?? 0),
            ':sid' => (int)($message['sender_id'] ?? 0),
            ':srole' => (string)($message['sender_role'] ?? 'customer'),
            ':sname' => (string)($message['sender_name'] ?? 'Kullanıcı'),
            ':txt' => (string)($message['text'] ?? ''),
            ':created_at' => $createdAt,
        ]);

        return [
            'id' => (int)$this->pdo->lastInsertId(),
            'order_id' => (int)($message['order_id'] ?? 0),
            'sender_id' => (int)($message['sender_id'] ?? 0),
            'sender_role' => (string)($message['sender_role'] ?? 'customer'),
            'sender_name' => (string)($message['sender_name'] ?? 'Kullanıcı'),
            'text' => (string)($message['text'] ?? ''),
            'time' => (string)($message['time'] ?? substr($createdAt, 11, 5)),
            'created_at' => $createdAt,
        ];
    }

    public function getUserProfile(int $userId): array
    {
        if ($userId <= 0) {
            return ['wallet_points' => 145, 'addresses' => [], 'active_location' => null];
        }

        $wStmt = $this->pdo->prepare('SELECT wallet_points FROM user_wallets WHERE user_id = :uid LIMIT 1');
        $wStmt->execute([':uid' => $userId]);
        $wRow = $wStmt->fetch();
        $walletPoints = is_array($wRow) ? (int)$wRow['wallet_points'] : 145;

        $aStmt = $this->pdo->prepare(
            'SELECT id, title, address_desc, location_x, location_y, latitude, longitude, neighborhood, is_default FROM user_addresses WHERE user_id = :uid ORDER BY id ASC'
        );
        $aStmt->execute([':uid' => $userId]);
        $addresses = [];
        $activeLoc = null;
        foreach ($aStmt->fetchAll() as $row) {
            $isDef = (bool)(int)($row['is_default'] ?? 0);
            $item = [
                'id' => (int)$row['id'],
                'title' => (string)$row['title'],
                'desc' => (string)$row['address_desc'],
                'x' => (int)$row['location_x'],
                'y' => (int)$row['location_y'],
                'lat' => (float)$row['latitude'],
                'lon' => (float)$row['longitude'],
                'neighborhood' => (string)($row['neighborhood'] ?? 'Kadıköy'),
                'isDefault' => $isDef,
            ];
            $addresses[] = $item;
            if ($isDef && $activeLoc === null) {
                $activeLoc = [
                    'x' => $item['x'],
                    'y' => $item['y'],
                    'lat' => $item['lat'],
                    'lon' => $item['lon'],
                    'name' => $item['title'],
                ];
            }
        }
        if ($activeLoc === null && !empty($addresses)) {
            $first = $addresses[0];
            $activeLoc = [
                'x' => $first['x'],
                'y' => $first['y'],
                'lat' => $first['lat'],
                'lon' => $first['lon'],
                'name' => $first['title'],
            ];
        }

        return [
            'wallet_points' => $walletPoints,
            'addresses' => $addresses,
            'active_location' => $activeLoc,
        ];
    }

    public function saveUserAddresses(int $userId, array $addresses, ?array $activeLocation = null): array
    {
        $startedTx = false;
        if (!$this->pdo->inTransaction()) {
            $this->pdo->beginTransaction();
            $startedTx = true;
        }

        try {
            $del = $this->pdo->prepare('DELETE FROM user_addresses WHERE user_id = :uid');
            $del->execute([':uid' => $userId]);

            $ins = $this->pdo->prepare(
                'INSERT INTO user_addresses (user_id, title, address_desc, location_x, location_y, latitude, longitude, neighborhood, is_default)
                 VALUES (:uid, :title, :descr, :lx, :ly, :lat, :lon, :nb, :is_def)'
            );

            $activeName = is_array($activeLocation) ? trim((string)($activeLocation['name'] ?? '')) : '';
            foreach ($addresses as $idx => $a) {
                $title = (string)($a['title'] ?? 'Adres');
                $isDef = $activeName !== ''
                    ? ($title === $activeName)
                    : ((bool)($a['isDefault'] ?? ($idx === 0)));
                $ins->execute([
                    ':uid' => $userId,
                    ':title' => $title,
                    ':descr' => (string)($a['desc'] ?? 'Kadıköy'),
                    ':lx' => (int)($a['x'] ?? 18),
                    ':ly' => (int)($a['y'] ?? 14),
                    ':lat' => (float)($a['lat'] ?? 40.9840),
                    ':lon' => (float)($a['lon'] ?? 29.0270),
                    ':nb' => (string)($a['neighborhood'] ?? 'Kadıköy'),
                    ':is_def' => $isDef ? 1 : 0,
                ]);
            }

            if ($startedTx) {
                $this->pdo->commit();
            }

            $prof = $this->getUserProfile($userId);
            return [
                'user_id' => $userId,
                'wallet_points' => $prof['wallet_points'],
                'addresses' => $prof['addresses'],
                'active_location' => $activeLocation ?? $prof['active_location'],
                'updated_at' => date('Y-m-d H:i:s'),
            ];
        } catch (Throwable $e) {
            if ($startedTx) {
                try {
                    $this->pdo->rollBack();
                } catch (Throwable) {
                }
            }
            throw $e;
        }
    }

    public function adjustWalletPoints(int $userId, int $delta): int
    {
        $startedTx = false;
        if (!$this->pdo->inTransaction()) {
            $this->pdo->beginTransaction();
            $startedTx = true;
        }

        try {
            $sel = $this->pdo->prepare('SELECT wallet_points FROM user_wallets WHERE user_id = :uid LIMIT 1');
            $sel->execute([':uid' => $userId]);
            $row = $sel->fetch();

            if (is_array($row)) {
                $next = max(0, ((int)$row['wallet_points']) + $delta);
                $upd = $this->pdo->prepare('UPDATE user_wallets SET wallet_points = :pts, updated_at = :upd WHERE user_id = :uid');
                $upd->execute([':pts' => $next, ':upd' => date('Y-m-d H:i:s'), ':uid' => $userId]);
            } else {
                $next = max(0, 145 + $delta);
                $ins = $this->pdo->prepare('INSERT INTO user_wallets (user_id, wallet_points, updated_at) VALUES (:uid, :pts, :upd)');
                $ins->execute([':uid' => $userId, ':pts' => $next, ':upd' => date('Y-m-d H:i:s')]);
            }

            if ($startedTx) {
                $this->pdo->commit();
            }
            return $next;
        } catch (Throwable $e) {
            if ($startedTx) {
                try {
                    $this->pdo->rollBack();
                } catch (Throwable) {
                }
            }
            throw $e;
        }
    }
}
