<?php
declare(strict_types=1);

namespace App\Repository\MySql;

use App\Database\DatabaseConnection;
use App\Enum\OrderStatus;
use App\Model\Order;
use App\Model\OrderItem;
use App\Repository\OrderRepositoryInterface;
use PDO;
use Throwable;

final class MySqlOrderRepository implements OrderRepositoryInterface
{
    private PDO $pdo;

    public function __construct(?PDO $pdo = null)
    {
        $this->pdo = $pdo ?? DatabaseConnection::getPdo();
    }

    public function getPdo(): PDO
    {
        return $this->pdo;
    }

    /**
     * Çoklu tablo işlemlerini (sipariş + kurye ataması/düşümü) tek PDO transaction içinde atomik yürütür.
     *
     * @template T
     * @param callable(): T $callback
     * @return T
     */
    public function runInTransaction(callable $callback): mixed
    {
        $startedTx = false;
        if (!$this->pdo->inTransaction()) {
            $this->pdo->beginTransaction();
            $startedTx = true;
        }

        try {
            $result = $callback();
            if ($startedTx) {
                $this->pdo->commit();
            }
            return $result;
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

    public function save(Order $order): int
    {
        return $this->saveWithTransaction($order, $order->items);
    }

    /**
     * PDO Transaction ile atomik sipariş ve kalem kaydı.
     * Hata durumunda tüm işlem rollBack() ile geri alınır (yarım/yetim kayıt oluşmaz).
     *
     * @param array<int, OrderItem> $items
     */
    public function saveWithTransaction(Order $order, array $items = []): int
    {
        $startedTx = false;
        if (!$this->pdo->inTransaction()) {
            $this->pdo->beginTransaction();
            $startedTx = true;
        }

        try {
            $existing = $order->id > 0 ? $this->findById($order->id) : null;

            if ($existing !== null) {
                $stmt = $this->pdo->prepare(
                    'UPDATE orders SET customer_id = :cid, restaurant_id = :rid, courier_id = :courier_id, status = :st, delivery_mode = :mode, total_amount = :total, delivery_x = :dx, delivery_y = :dy, delivery_latitude = :dlat, delivery_longitude = :dlon, estimated_delivery_time = :eta WHERE id = :id'
                );
                $stmt->execute([
                    ':cid' => $order->customerId,
                    ':rid' => $order->restaurantId,
                    ':courier_id' => $order->courierId,
                    ':st' => $order->status->value,
                    ':mode' => $order->deliveryMode,
                    ':total' => $order->totalAmount,
                    ':dx' => $order->deliveryX ?? 18,
                    ':dy' => $order->deliveryY ?? 14,
                    ':dlat' => $order->deliveryLatitude,
                    ':dlon' => $order->deliveryLongitude,
                    ':eta' => $order->estimatedDeliveryTime,
                    ':id' => $order->id,
                ]);
            } else {
                $stmt = $this->pdo->prepare(
                    'INSERT INTO orders (customer_id, restaurant_id, courier_id, status, delivery_mode, total_amount, delivery_x, delivery_y, delivery_latitude, delivery_longitude, estimated_delivery_time, created_at) VALUES (:cid, :rid, :courier_id, :st, :mode, :total, :dx, :dy, :dlat, :dlon, :eta, :created_at)'
                );
                $stmt->execute([
                    ':cid' => $order->customerId,
                    ':rid' => $order->restaurantId,
                    ':courier_id' => $order->courierId,
                    ':st' => $order->status->value,
                    ':mode' => $order->deliveryMode,
                    ':total' => $order->totalAmount,
                    ':dx' => $order->deliveryX ?? 18,
                    ':dy' => $order->deliveryY ?? 14,
                    ':dlat' => $order->deliveryLatitude,
                    ':dlon' => $order->deliveryLongitude,
                    ':eta' => $order->estimatedDeliveryTime,
                    ':created_at' => $order->createdAt ?? date('Y-m-d H:i:s'),
                ]);
                $order->id = (int)$this->pdo->lastInsertId();
            }

            $itemsToPersist = !empty($items) ? $items : $order->items;
            if (!empty($itemsToPersist)) {
                $delStmt = $this->pdo->prepare('DELETE FROM order_items WHERE order_id = :oid');
                $delStmt->execute([':oid' => $order->id]);

                $insStmt = $this->pdo->prepare(
                    'INSERT INTO order_items (order_id, menu_item_id, item_name, quantity, unit_price, subtotal) VALUES (:oid, :mid, :iname, :qty, :uprice, :sub)'
                );
                foreach ($itemsToPersist as $it) {
                    $it->orderId = $order->id;
                    $insStmt->execute([
                        ':oid' => $order->id,
                        ':mid' => $it->menuItemId,
                        ':iname' => $it->name,
                        ':qty' => $it->quantity,
                        ':uprice' => $it->unitPrice,
                        ':sub' => $it->subtotal,
                    ]);
                    $it->id = (int)$this->pdo->lastInsertId();
                }
                $order->items = $itemsToPersist;
            }

            if ($startedTx) {
                $this->pdo->commit();
            }
            return $order->id;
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

    public function findById(int $id): ?Order
    {
        $stmt = $this->pdo->prepare(
            'SELECT id, customer_id, restaurant_id, courier_id, status, delivery_mode, total_amount, delivery_x, delivery_y, delivery_latitude, delivery_longitude, estimated_delivery_time, created_at FROM orders WHERE id = :id LIMIT 1'
        );
        $stmt->execute([':id' => $id]);
        $row = $stmt->fetch();
        if (!is_array($row)) {
            return null;
        }
        return $this->hydrateOrder($row, $this->fetchOrderItems((int)$row['id']));
    }

    /**
     * @return Order[]
     */
    public function findAll(): array
    {
        $stmt = $this->pdo->query(
            'SELECT id, customer_id, restaurant_id, courier_id, status, delivery_mode, total_amount, delivery_x, delivery_y, delivery_latitude, delivery_longitude, estimated_delivery_time, created_at FROM orders ORDER BY id ASC'
        );
        return $this->hydrateOrderList($stmt->fetchAll());
    }

    /**
     * @return Order[]
     */
    public function findByCustomerId(int $customerId): array
    {
        $stmt = $this->pdo->prepare(
            'SELECT id, customer_id, restaurant_id, courier_id, status, delivery_mode, total_amount, delivery_x, delivery_y, delivery_latitude, delivery_longitude, estimated_delivery_time, created_at FROM orders WHERE customer_id = :cid ORDER BY id ASC'
        );
        $stmt->execute([':cid' => $customerId]);
        return $this->hydrateOrderList($stmt->fetchAll());
    }

    /**
     * @return Order[]
     */
    public function findByCourierId(int $courierId): array
    {
        $stmt = $this->pdo->prepare(
            'SELECT id, customer_id, restaurant_id, courier_id, status, delivery_mode, total_amount, delivery_x, delivery_y, delivery_latitude, delivery_longitude, estimated_delivery_time, created_at FROM orders WHERE courier_id = :cid ORDER BY id ASC'
        );
        $stmt->execute([':cid' => $courierId]);
        return $this->hydrateOrderList($stmt->fetchAll());
    }

    /**
     * SQL JOIN ile sipariş + restoran + müşteri + kurye detayı.
     *
     * @return array<string, mixed>|null
     */
    public function getOrderWithDetails(int $id): ?array
    {
        $sql = 'SELECT o.id, o.status, o.total_amount, o.delivery_latitude, o.delivery_longitude,
                       o.estimated_delivery_time, o.created_at,
                       u.full_name AS customer_name, u.phone AS customer_phone,
                       r.name AS restaurant_name,
                       c.name AS courier_name
                FROM orders o
                INNER JOIN users u ON u.id = o.customer_id
                INNER JOIN restaurants r ON r.id = o.restaurant_id
                LEFT JOIN couriers c ON c.id = o.courier_id
                WHERE o.id = :id
                LIMIT 1';

        $stmt = $this->pdo->prepare($sql);
        $stmt->execute([':id' => $id]);
        $row = $stmt->fetch();
        if (!is_array($row)) {
            return null;
        }

        $items = $this->fetchOrderItems((int)$row['id']);

        return [
            'id' => (int)$row['id'],
            'status' => (string)$row['status'],
            'total_amount' => (float)$row['total_amount'],
            'delivery_latitude' => (float)$row['delivery_latitude'],
            'delivery_longitude' => (float)$row['delivery_longitude'],
            'estimated_delivery_time' => $row['estimated_delivery_time'] !== null ? (string)$row['estimated_delivery_time'] : null,
            'created_at' => $row['created_at'] !== null ? (string)$row['created_at'] : null,
            'customer_name' => (string)($row['customer_name'] ?? 'Bilinmeyen Müşteri'),
            'customer_phone' => (string)($row['customer_phone'] ?? ''),
            'restaurant_name' => (string)($row['restaurant_name'] ?? 'Bilinmeyen Restoran'),
            'courier_name' => $row['courier_name'] !== null ? (string)$row['courier_name'] : null,
            'items' => array_map(static fn(OrderItem $i): array => $i->toArray(), $items),
        ];
    }

    /**
     * @return array<int, array<string, mixed>>
     */
    public function getCustomerOrdersWithJoin(int $customerId): array
    {
        return $this->getOrdersWithJoinByColumn('o.customer_id', $customerId);
    }

    /**
     * @return array<int, array<string, mixed>>
     */
    public function getRestaurantOrdersWithJoin(int $restaurantId): array
    {
        return $this->getOrdersWithJoinByColumn('o.restaurant_id', $restaurantId);
    }

    public function updateStatusConditional(int $id, OrderStatus $currentStatus, OrderStatus $newStatus): bool
    {
        $stmt = $this->pdo->prepare(
            'UPDATE orders SET status = :new_status WHERE id = :id AND status = :current_status'
        );
        $stmt->execute([
            ':new_status' => $newStatus->value,
            ':id' => $id,
            ':current_status' => $currentStatus->value,
        ]);
        return $stmt->rowCount() === 1;
    }

    public function assignCourier(int $orderId, int $courierId): void
    {
        $stmt = $this->pdo->prepare('UPDATE orders SET courier_id = :cid WHERE id = :oid');
        $stmt->execute([':cid' => $courierId, ':oid' => $orderId]);
    }

    /**
     * @return array{date: string, total_orders: int, total_revenue: float}
     */
    public function getDailyReport(int $restaurantId, string $date): array
    {
        $effectiveDate = trim($date) !== '' ? trim($date) : date('Y-m-d');
        $dt = \DateTimeImmutable::createFromFormat('!Y-m-d', $effectiveDate);
        if ($dt === false || $dt->format('Y-m-d') !== $effectiveDate) {
            return [
                'date' => $effectiveDate,
                'total_orders' => 0,
                'total_revenue' => 0.0,
            ];
        }

        $dayStart = $dt->format('Y-m-d') . ' 00:00:00';
        $dayEnd = $dt->modify('+1 day')->format('Y-m-d') . ' 00:00:00';

        $stmt = $this->pdo->prepare(
            'SELECT COUNT(*) AS total_orders, COALESCE(SUM(total_amount), 0) AS total_revenue
             FROM orders
             WHERE restaurant_id = :rid
               AND status <> :cancelled
               AND created_at >= :day_start
               AND created_at < :day_end'
        );
        $stmt->execute([
            ':rid' => $restaurantId,
            ':cancelled' => OrderStatus::IPTAL->value,
            ':day_start' => $dayStart,
            ':day_end' => $dayEnd,
        ]);
        $row = $stmt->fetch();

        return [
            'date' => $effectiveDate,
            'total_orders' => is_array($row) ? (int)$row['total_orders'] : 0,
            'total_revenue' => is_array($row) ? (float)$row['total_revenue'] : 0.0,
        ];
    }

    /**
     * @return array<int, array<string, mixed>>
     */
    private function getOrdersWithJoinByColumn(string $columnSql, int $filterId): array
    {
        $sql = "SELECT o.id, o.status, o.total_amount, o.delivery_latitude, o.delivery_longitude,
                       o.estimated_delivery_time, o.created_at,
                       u.full_name AS customer_name, u.phone AS customer_phone,
                       r.name AS restaurant_name,
                       c.name AS courier_name
                FROM orders o
                INNER JOIN users u ON u.id = o.customer_id
                INNER JOIN restaurants r ON r.id = o.restaurant_id
                LEFT JOIN couriers c ON c.id = o.courier_id
                WHERE {$columnSql} = :filter_id
                ORDER BY o.id ASC";

        $stmt = $this->pdo->prepare($sql);
        $stmt->execute([':filter_id' => $filterId]);
        $rows = $stmt->fetchAll();
        if (empty($rows)) {
            return [];
        }

        $orderIds = array_map(static fn(array $r): int => (int)$r['id'], $rows);
        $itemsByOrder = $this->fetchOrderItemsForOrders($orderIds);

        $result = [];
        foreach ($rows as $row) {
            $oid = (int)$row['id'];
            $result[] = [
                'id' => $oid,
                'status' => (string)$row['status'],
                'total_amount' => (float)$row['total_amount'],
                'delivery_latitude' => (float)$row['delivery_latitude'],
                'delivery_longitude' => (float)$row['delivery_longitude'],
                'estimated_delivery_time' => $row['estimated_delivery_time'] !== null ? (string)$row['estimated_delivery_time'] : null,
                'created_at' => $row['created_at'] !== null ? (string)$row['created_at'] : null,
                'customer_name' => (string)($row['customer_name'] ?? 'Bilinmeyen Müşteri'),
                'customer_phone' => (string)($row['customer_phone'] ?? ''),
                'restaurant_name' => (string)($row['restaurant_name'] ?? 'Bilinmeyen Restoran'),
                'courier_name' => $row['courier_name'] !== null ? (string)$row['courier_name'] : null,
                'items' => array_map(static fn(OrderItem $i): array => $i->toArray(), $itemsByOrder[$oid] ?? []),
            ];
        }
        return $result;
    }

    /**
     * @param int[] $orderIds
     * @return array<int, OrderItem[]>
     */
    private function fetchOrderItemsForOrders(array $orderIds): array
    {
        $uniqueIds = array_values(array_unique(array_filter($orderIds, static fn(int $id): bool => $id > 0)));
        if (empty($uniqueIds)) {
            return [];
        }

        $placeholders = implode(', ', array_fill(0, count($uniqueIds), '?'));
        $stmt = $this->pdo->prepare(
            "SELECT id, order_id, menu_item_id, item_name, quantity, unit_price, subtotal FROM order_items WHERE order_id IN ({$placeholders}) ORDER BY order_id ASC, id ASC"
        );
        $stmt->execute($uniqueIds);

        $grouped = [];
        foreach ($stmt->fetchAll() as $row) {
            $oid = (int)$row['order_id'];
            $grouped[$oid][] = new OrderItem(
                id: (int)$row['id'],
                orderId: $oid,
                menuItemId: (int)$row['menu_item_id'],
                name: (string)$row['item_name'],
                quantity: (int)$row['quantity'],
                unitPrice: (float)$row['unit_price'],
                subtotal: (float)$row['subtotal']
            );
        }
        return $grouped;
    }

    /**
     * @return OrderItem[]
     */
    private function fetchOrderItems(int $orderId): array
    {
        $stmt = $this->pdo->prepare(
            'SELECT id, order_id, menu_item_id, item_name, quantity, unit_price, subtotal FROM order_items WHERE order_id = :oid ORDER BY id ASC'
        );
        $stmt->execute([':oid' => $orderId]);
        $rows = $stmt->fetchAll();
        $items = [];
        foreach ($rows as $row) {
            $items[] = new OrderItem(
                id: (int)$row['id'],
                orderId: (int)$row['order_id'],
                menuItemId: (int)$row['menu_item_id'],
                name: (string)$row['item_name'],
                quantity: (int)$row['quantity'],
                unitPrice: (float)$row['unit_price'],
                subtotal: (float)$row['subtotal']
            );
        }
        return $items;
    }

    /**
     * @param array<int, array<string, mixed>> $rows
     * @return Order[]
     */
    private function hydrateOrderList(array $rows): array
    {
        if (empty($rows)) {
            return [];
        }
        $orderIds = array_map(static fn(array $r): int => (int)$r['id'], $rows);
        $itemsByOrder = $this->fetchOrderItemsForOrders($orderIds);

        $orders = [];
        foreach ($rows as $row) {
            $oid = (int)$row['id'];
            $orders[] = $this->hydrateOrder($row, $itemsByOrder[$oid] ?? []);
        }
        return $orders;
    }

    /**
     * @param array<string, mixed> $row
     * @param OrderItem[] $items
     */
    private function hydrateOrder(array $row, array $items): Order
    {
        return new Order(
            id: (int)$row['id'],
            customerId: (int)$row['customer_id'],
            restaurantId: (int)$row['restaurant_id'],
            courierId: isset($row['courier_id']) ? (int)$row['courier_id'] : null,
            status: OrderStatus::from((string)$row['status']),
            totalAmount: (float)$row['total_amount'],
            deliveryLatitude: (float)($row['delivery_latitude'] ?? 40.9850),
            deliveryLongitude: (float)($row['delivery_longitude'] ?? 29.0280),
            estimatedDeliveryTime: isset($row['estimated_delivery_time']) ? (string)$row['estimated_delivery_time'] : null,
            createdAt: isset($row['created_at']) ? (string)$row['created_at'] : null,
            items: $items,
            deliveryX: isset($row['delivery_x']) ? (int)$row['delivery_x'] : 18,
            deliveryY: isset($row['delivery_y']) ? (int)$row['delivery_y'] : 14,
            deliveryMode: ((string)($row['delivery_mode'] ?? 'courier') === 'takeaway') ? 'takeaway' : 'courier'
        );
    }
}
