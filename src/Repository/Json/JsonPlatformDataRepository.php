<?php
declare(strict_types=1);

namespace App\Repository\Json;

use App\Repository\PlatformDataRepositoryInterface;
use App\Storage\JsonStorageHelper;
use InvalidArgumentException;

final class JsonPlatformDataRepository implements PlatformDataRepositoryInterface
{
    private string $auditLogFile;
    private string $reviewsFile;
    private string $messagesFile;
    private string $profilesFile;

    public function __construct(?string $storageDir = null, ?string $auditLogFile = null)
    {
        $base = $storageDir ?? (dirname(__DIR__, 3) . '/storage');
        $this->auditLogFile = $auditLogFile ?? ($base . '/audit_logs.json');
        $this->reviewsFile = $base . '/reviews.json';
        $this->messagesFile = $base . '/messages.json';
        $this->profilesFile = $base . '/user_profiles.json';
    }

    public function getAuditLogs(int $limit = 50): array
    {
        if (!file_exists($this->auditLogFile)) {
            return [];
        }
        $records = JsonStorageHelper::read($this->auditLogFile);
        if (empty($records)) {
            return [];
        }
        $slice = array_slice($records, 0, max(1, $limit));
        return array_values(array_map(static fn(array $row): array => [
            'time' => (string)($row['time'] ?? date('H:i:s')),
            'created_at' => (string)($row['created_at'] ?? ''),
            'action' => (string)($row['action'] ?? ''),
            'user' => (string)($row['user'] ?? ''),
            'detail' => (string)($row['detail'] ?? ''),
        ], $slice));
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
            $entry = [
                'time' => date('H:i:s'),
                'created_at' => date('Y-m-d H:i:s'),
                'action' => $action,
                'user' => $user,
                'detail' => $detail,
                'order_id' => $orderId,
                'previous_status' => $prevStatus,
                'new_status' => $newStatus ?? $action,
                'changed_by_user_id' => $userId,
            ];
            JsonStorageHelper::update($this->auditLogFile, static function (array $records) use ($entry): array {
                array_unshift($records, $entry);
                if (count($records) > 200) {
                    $records = array_slice($records, 0, 200);
                }
                return ['data' => $records, 'result' => true];
            });
        } catch (\Throwable $e) {
            error_log('[JsonPlatformDataRepository::appendAuditLog] ' . $e->getMessage());
        }
    }

    public function getReviews(?int $restaurantId = null): array
    {
        $all = file_exists($this->reviewsFile) ? JsonStorageHelper::read($this->reviewsFile) : [];
        if ($restaurantId !== null && $restaurantId > 0) {
            return array_values(array_filter(
                $all,
                static fn(array $r): bool => (int)($r['restaurant_id'] ?? 0) === $restaurantId
            ));
        }
        return $all;
    }

    public function hasUserReviewedOrder(int $orderId, int $userId): bool
    {
        if ($orderId <= 0 || $userId <= 0 || !file_exists($this->reviewsFile)) {
            return false;
        }
        foreach (JsonStorageHelper::read($this->reviewsFile) as $row) {
            if ((int)($row['order_id'] ?? 0) === $orderId && (int)($row['user_id'] ?? 0) === $userId) {
                return true;
            }
        }
        return false;
    }

    public function addReview(array $review): array
    {
        $orderId = (int)($review['order_id'] ?? 0);
        $userId = (int)($review['user_id'] ?? 0);

        return (array)JsonStorageHelper::update($this->reviewsFile, static function (array $records) use ($review, $orderId, $userId): array {
            $maxId = 0;
            foreach ($records as $row) {
                $rid = (int)($row['id'] ?? 0);
                if ($rid > $maxId) {
                    $maxId = $rid;
                }
                if ($orderId > 0 && (int)($row['order_id'] ?? 0) === $orderId && (int)($row['user_id'] ?? 0) === $userId) {
                    throw new InvalidArgumentException('Bu sipariş için daha önce değerlendirme yaptınız.');
                }
            }
            $entry = [
                'id' => $maxId + 1,
                'order_id' => $orderId,
                'restaurant_id' => (int)($review['restaurant_id'] ?? 0),
                'user_id' => $userId,
                'author' => (string)($review['author'] ?? 'Cravelo Müşterisi'),
                'taste' => (int)($review['taste'] ?? 5),
                'speed' => (int)($review['speed'] ?? 5),
                'service' => (int)($review['service'] ?? 5),
                'rating' => (float)($review['rating'] ?? 5.0),
                'tags' => is_array($review['tags'] ?? null) ? $review['tags'] : [],
                'comment' => (string)($review['comment'] ?? ''),
                'created_at' => (string)($review['created_at'] ?? date('Y-m-d H:i:s')),
            ];
            array_unshift($records, $entry);
            return ['data' => $records, 'result' => $entry];
        });
    }

    public function getOrderMessages(int $orderId): array
    {
        $all = file_exists($this->messagesFile) ? JsonStorageHelper::read($this->messagesFile) : [];
        return array_values(array_filter(
            $all,
            static fn(array $m): bool => (int)($m['order_id'] ?? 0) === $orderId
        ));
    }

    public function addOrderMessage(array $message): array
    {
        return (array)JsonStorageHelper::update($this->messagesFile, static function (array $records) use ($message): array {
            $maxId = 0;
            foreach ($records as $row) {
                $mid = (int)($row['id'] ?? 0);
                if ($mid > $maxId) {
                    $maxId = $mid;
                }
            }
            $entry = [
                'id' => $maxId + 1,
                'order_id' => (int)($message['order_id'] ?? 0),
                'sender_id' => (int)($message['sender_id'] ?? 0),
                'sender_role' => (string)($message['sender_role'] ?? 'customer'),
                'sender_name' => (string)($message['sender_name'] ?? 'Kullanıcı'),
                'text' => (string)($message['text'] ?? ''),
                'time' => (string)($message['time'] ?? date('H:i')),
                'created_at' => (string)($message['created_at'] ?? date('Y-m-d H:i:s')),
            ];
            $records[] = $entry;
            if (count($records) > 1000) {
                $records = array_slice($records, -1000);
            }
            return ['data' => $records, 'result' => $entry];
        });
    }

    public function getUserProfile(int $userId): array
    {
        if ($userId <= 0 || !file_exists($this->profilesFile)) {
            return ['wallet_points' => 145, 'addresses' => [], 'active_location' => null];
        }
        $profiles = JsonStorageHelper::read($this->profilesFile);
        foreach ($profiles as $row) {
            if ((int)($row['user_id'] ?? 0) === $userId) {
                return [
                    'wallet_points' => isset($row['wallet_points']) ? (int)$row['wallet_points'] : 145,
                    'addresses' => is_array($row['addresses'] ?? null) ? $row['addresses'] : [],
                    'active_location' => is_array($row['active_location'] ?? null) ? $row['active_location'] : null,
                ];
            }
        }
        return ['wallet_points' => 145, 'addresses' => [], 'active_location' => null];
    }

    public function saveUserAddresses(int $userId, array $addresses, ?array $activeLocation = null): array
    {
        return (array)JsonStorageHelper::update($this->profilesFile, static function (array $records) use ($userId, $addresses, $activeLocation): array {
            $found = -1;
            foreach ($records as $i => $row) {
                if ((int)($row['user_id'] ?? 0) === $userId) {
                    $found = $i;
                    break;
                }
            }
            $entry = $found >= 0 ? $records[$found] : ['user_id' => $userId, 'wallet_points' => 145];
            $entry['addresses'] = $addresses;
            if ($activeLocation !== null) {
                $entry['active_location'] = $activeLocation;
            }
            $entry['updated_at'] = date('Y-m-d H:i:s');
            if ($found >= 0) {
                $records[$found] = $entry;
            } else {
                $records[] = $entry;
            }
            return ['data' => $records, 'result' => $entry];
        });
    }

    public function adjustWalletPoints(int $userId, int $delta): int
    {
        return (int)JsonStorageHelper::update($this->profilesFile, static function (array $records) use ($userId, $delta): array {
            $found = -1;
            foreach ($records as $i => $row) {
                if ((int)($row['user_id'] ?? 0) === $userId) {
                    $found = $i;
                    break;
                }
            }
            $entry = $found >= 0 ? $records[$found] : ['user_id' => $userId, 'wallet_points' => 145, 'addresses' => []];
            $current = (int)($entry['wallet_points'] ?? 145);
            $next = max(0, $current + $delta);
            $entry['wallet_points'] = $next;
            $entry['updated_at'] = date('Y-m-d H:i:s');
            if ($found >= 0) {
                $records[$found] = $entry;
            } else {
                $records[] = $entry;
            }
            return ['data' => $records, 'result' => $next];
        });
    }
}
