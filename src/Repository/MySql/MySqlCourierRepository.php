<?php
declare(strict_types=1);

namespace App\Repository\MySql;

use App\Database\DatabaseConnection;
use App\Enum\CourierStatus;
use App\Model\Courier;
use App\Repository\CourierRepositoryInterface;
use PDO;

final class MySqlCourierRepository implements CourierRepositoryInterface
{
    private PDO $pdo;

    public function __construct(?PDO $pdo = null)
    {
        $this->pdo = $pdo ?? DatabaseConnection::getPdo();
    }

    /**
     * @return Courier[]
     */
    public function findAll(): array
    {
        $stmt = $this->pdo->query(
            'SELECT id, user_id, name, vehicle_type, current_x, current_y, latitude, longitude, neighborhood, active_orders_count, status FROM couriers ORDER BY id ASC'
        );
        return array_map(fn(array $r): Courier => $this->hydrate($r), $stmt->fetchAll());
    }

    /**
     * @return Courier[]
     */
    public function findAvailable(): array
    {
        $stmt = $this->pdo->prepare(
            'SELECT id, user_id, name, vehicle_type, current_x, current_y, latitude, longitude, neighborhood, active_orders_count, status FROM couriers WHERE status = :st ORDER BY active_orders_count ASC, id ASC'
        );
        $stmt->execute([':st' => CourierStatus::MUSAIT->value]);
        return array_map(fn(array $r): Courier => $this->hydrate($r), $stmt->fetchAll());
    }

    public function findById(int $id): ?Courier
    {
        $stmt = $this->pdo->prepare(
            'SELECT id, user_id, name, vehicle_type, current_x, current_y, latitude, longitude, neighborhood, active_orders_count, status FROM couriers WHERE id = :id LIMIT 1'
        );
        $stmt->execute([':id' => $id]);
        $row = $stmt->fetch();
        return is_array($row) ? $this->hydrate($row) : null;
    }

    public function findByUserId(int $userId): ?Courier
    {
        if ($userId <= 0) {
            return null;
        }
        $stmt = $this->pdo->prepare(
            'SELECT id, user_id, name, vehicle_type, current_x, current_y, latitude, longitude, neighborhood, active_orders_count, status FROM couriers WHERE user_id = :uid LIMIT 1'
        );
        $stmt->execute([':uid' => $userId]);
        $row = $stmt->fetch();
        return is_array($row) ? $this->hydrate($row) : null;
    }

    public function save(Courier $courier): int
    {
        $userIdParam = $courier->userId > 0 ? $courier->userId : null;

        if ($courier->id > 0 && $this->findById($courier->id) !== null) {
            $stmt = $this->pdo->prepare(
                'UPDATE couriers SET user_id = :uid, name = :name, current_x = :cx, current_y = :cy, latitude = :lat, longitude = :lon, neighborhood = :nb, active_orders_count = :active, status = :st WHERE id = :id'
            );
            $stmt->execute([
                ':uid' => $userIdParam,
                ':name' => $courier->name,
                ':cx' => $courier->currentX,
                ':cy' => $courier->currentY,
                ':lat' => $courier->latitude,
                ':lon' => $courier->longitude,
                ':nb' => $courier->neighborhood,
                ':active' => max(0, $courier->activeOrdersCount),
                ':st' => $courier->status->value,
                ':id' => $courier->id,
            ]);
            return $courier->id;
        }

        $stmt = $this->pdo->prepare(
            'INSERT INTO couriers (user_id, name, vehicle_type, current_x, current_y, latitude, longitude, neighborhood, active_orders_count, status) VALUES (:uid, :name, :veh, :cx, :cy, :lat, :lon, :nb, :active, :st)'
        );
        $stmt->execute([
            ':uid' => $userIdParam,
            ':name' => $courier->name,
            ':veh' => 'Motor',
            ':cx' => $courier->currentX,
            ':cy' => $courier->currentY,
            ':lat' => $courier->latitude,
            ':lon' => $courier->longitude,
            ':nb' => $courier->neighborhood,
            ':active' => max(0, $courier->activeOrdersCount),
            ':st' => $courier->status->value,
        ]);
        $courier->id = (int)$this->pdo->lastInsertId();
        return $courier->id;
    }

    public function incrementActiveOrders(int $courierId): void
    {
        $stmt = $this->pdo->prepare('UPDATE couriers SET active_orders_count = active_orders_count + 1 WHERE id = :id');
        $stmt->execute([':id' => $courierId]);
    }

    public function decrementActiveOrders(int $courierId): void
    {
        $stmt = $this->pdo->prepare(
            'UPDATE couriers SET active_orders_count = CASE WHEN active_orders_count > 0 THEN active_orders_count - 1 ELSE 0 END WHERE id = :id'
        );
        $stmt->execute([':id' => $courierId]);
    }

    /**
     * @param array<string, mixed> $row
     */
    private function hydrate(array $row): Courier
    {
        $statusStr = (string)($row['status'] ?? 'musait');
        return new Courier(
            id: (int)$row['id'],
            userId: isset($row['user_id']) ? (int)$row['user_id'] : 0,
            name: (string)$row['name'],
            currentX: (int)$row['current_x'],
            currentY: (int)$row['current_y'],
            activeOrdersCount: (int)$row['active_orders_count'],
            status: CourierStatus::tryFrom($statusStr) ?? CourierStatus::MUSAIT,
            latitude: (float)($row['latitude'] ?? 0.0),
            longitude: (float)($row['longitude'] ?? 0.0),
            neighborhood: (string)($row['neighborhood'] ?? '')
        );
    }
}
