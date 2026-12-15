<?php
declare(strict_types=1);

namespace App\Repository;

/**
 * Yardımcı platform verileri (Audit Log, Değerlendirmeler, Mesajlaşma, Adresler, Cüzdan Puanı)
 * için depolama motorundan (JSON / MySQL PDO) bağımsız Repository sözleşmesi.
 */
interface PlatformDataRepositoryInterface
{
    /**
     * @return array<int, array<string, mixed>>
     */
    public function getAuditLogs(int $limit = 50): array;

    public function appendAuditLog(
        string $action,
        string $user,
        string $detail,
        ?int $orderId = null,
        ?string $prevStatus = null,
        ?string $newStatus = null,
        ?int $userId = null
    ): void;

    /**
     * @return array<int, array<string, mixed>>
     */
    public function getReviews(?int $restaurantId = null): array;

    public function hasUserReviewedOrder(int $orderId, int $userId): bool;

    /**
     * @param array<string, mixed> $review
     * @return array<string, mixed>
     */
    public function addReview(array $review): array;

    /**
     * @return array<int, array<string, mixed>>
     */
    public function getOrderMessages(int $orderId): array;

    /**
     * @param array<string, mixed> $message
     * @return array<string, mixed>
     */
    public function addOrderMessage(array $message): array;

    /**
     * @return array{wallet_points: int, addresses: array<int, array<string, mixed>>, active_location: ?array<string, mixed>}
     */
    public function getUserProfile(int $userId): array;

    /**
     * @param array<int, array<string, mixed>> $addresses
     * @param array<string, mixed>|null $activeLocation
     * @return array<string, mixed>
     */
    public function saveUserAddresses(int $userId, array $addresses, ?array $activeLocation = null): array;

    public function adjustWalletPoints(int $userId, int $delta): int;
}
