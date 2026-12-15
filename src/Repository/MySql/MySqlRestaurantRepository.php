<?php
declare(strict_types=1);

namespace App\Repository\MySql;

use App\Database\DatabaseConnection;
use App\Model\MenuItem;
use App\Model\Restaurant;
use App\Repository\RestaurantRepositoryInterface;
use PDO;

final class MySqlRestaurantRepository implements RestaurantRepositoryInterface
{
    private PDO $pdo;

    public function __construct(?PDO $pdo = null)
    {
        $this->pdo = $pdo ?? DatabaseConnection::getPdo();
    }

    /**
     * @return Restaurant[]
     */
    public function findAll(): array
    {
        $stmt = $this->pdo->query(
            'SELECT id, user_id, name, location_x, location_y, latitude, longitude, neighborhood, phone, is_active FROM restaurants ORDER BY id ASC'
        );
        return array_map(fn(array $r): Restaurant => $this->hydrateRestaurant($r), $stmt->fetchAll());
    }

    public function findById(int $id): ?Restaurant
    {
        $stmt = $this->pdo->prepare(
            'SELECT id, user_id, name, location_x, location_y, latitude, longitude, neighborhood, phone, is_active FROM restaurants WHERE id = :id LIMIT 1'
        );
        $stmt->execute([':id' => $id]);
        $row = $stmt->fetch();
        return is_array($row) ? $this->hydrateRestaurant($row) : null;
    }

    public function findByUserId(int $userId): ?Restaurant
    {
        $stmt = $this->pdo->prepare(
            'SELECT id, user_id, name, location_x, location_y, latitude, longitude, neighborhood, phone, is_active FROM restaurants WHERE user_id = :uid ORDER BY id ASC LIMIT 1'
        );
        $stmt->execute([':uid' => $userId]);
        $row = $stmt->fetch();
        return is_array($row) ? $this->hydrateRestaurant($row) : null;
    }

    public function save(Restaurant $restaurant): int
    {
        if ($restaurant->id > 0 && $this->findById($restaurant->id) !== null) {
            $stmt = $this->pdo->prepare(
                'UPDATE restaurants SET user_id = :user_id, name = :name, location_x = :lx, location_y = :ly, latitude = :lat, longitude = :lon, neighborhood = :nb, phone = :phone, is_active = :active WHERE id = :id'
            );
            $stmt->execute([
                ':user_id' => $restaurant->userId,
                ':name' => $restaurant->name,
                ':lx' => $restaurant->locationX,
                ':ly' => $restaurant->locationY,
                ':lat' => $restaurant->latitude,
                ':lon' => $restaurant->longitude,
                ':nb' => $restaurant->neighborhood,
                ':phone' => $restaurant->phone,
                ':active' => $restaurant->isActive ? 1 : 0,
                ':id' => $restaurant->id,
            ]);
            return $restaurant->id;
        }

        $stmt = $this->pdo->prepare(
            'INSERT INTO restaurants (user_id, name, location_x, location_y, latitude, longitude, neighborhood, phone, is_active) VALUES (:user_id, :name, :lx, :ly, :lat, :lon, :nb, :phone, :active)'
        );
        $stmt->execute([
            ':user_id' => $restaurant->userId,
            ':name' => $restaurant->name,
            ':lx' => $restaurant->locationX,
            ':ly' => $restaurant->locationY,
            ':lat' => $restaurant->latitude,
            ':lon' => $restaurant->longitude,
            ':nb' => $restaurant->neighborhood,
            ':phone' => $restaurant->phone,
            ':active' => $restaurant->isActive ? 1 : 0,
        ]);
        $restaurant->id = (int)$this->pdo->lastInsertId();
        return $restaurant->id;
    }

    /**
     * @return MenuItem[]
     */
    public function getMenuItems(int $restaurantId): array
    {
        $stmt = $this->pdo->prepare(
            'SELECT id, restaurant_id, name, description, price, category, image_url, is_available FROM menu_items WHERE restaurant_id = :rid ORDER BY id ASC'
        );
        $stmt->execute([':rid' => $restaurantId]);
        return array_map(fn(array $row): MenuItem => $this->hydrateMenuItem($row), $stmt->fetchAll());
    }

    public function findMenuItemById(int $id): ?MenuItem
    {
        $stmt = $this->pdo->prepare(
            'SELECT id, restaurant_id, name, description, price, category, image_url, is_available FROM menu_items WHERE id = :id LIMIT 1'
        );
        $stmt->execute([':id' => $id]);
        $row = $stmt->fetch();
        return is_array($row) ? $this->hydrateMenuItem($row) : null;
    }

    public function saveMenuItem(MenuItem $item): int
    {
        if ($item->id > 0 && $this->findMenuItemById($item->id) !== null) {
            $stmt = $this->pdo->prepare(
                'UPDATE menu_items SET restaurant_id = :rid, name = :name, description = :descr, price = :price, category = :cat, image_url = :img, is_available = :avail WHERE id = :id'
            );
            $stmt->execute([
                ':rid' => $item->restaurantId,
                ':name' => $item->name,
                ':descr' => $item->description,
                ':price' => $item->price,
                ':cat' => $item->category,
                ':img' => $item->image,
                ':avail' => $item->isAvailable ? 1 : 0,
                ':id' => $item->id,
            ]);
            return $item->id;
        }

        $stmt = $this->pdo->prepare(
            'INSERT INTO menu_items (restaurant_id, name, description, price, category, image_url, is_available) VALUES (:rid, :name, :descr, :price, :cat, :img, :avail)'
        );
        $stmt->execute([
            ':rid' => $item->restaurantId,
            ':name' => $item->name,
            ':descr' => $item->description,
            ':price' => $item->price,
            ':cat' => $item->category,
            ':img' => $item->image,
            ':avail' => $item->isAvailable ? 1 : 0,
        ]);
        $item->id = (int)$this->pdo->lastInsertId();
        return $item->id;
    }

    /**
     * @param array<string, mixed> $row
     */
    private function hydrateRestaurant(array $row): Restaurant
    {
        return new Restaurant(
            id: (int)$row['id'],
            userId: (int)$row['user_id'],
            name: (string)$row['name'],
            locationX: (int)$row['location_x'],
            locationY: (int)$row['location_y'],
            phone: (string)($row['phone'] ?? ''),
            isActive: (bool)(int)($row['is_active'] ?? 1),
            latitude: (float)($row['latitude'] ?? 0.0),
            longitude: (float)($row['longitude'] ?? 0.0),
            neighborhood: (string)($row['neighborhood'] ?? '')
        );
    }

    /**
     * @param array<string, mixed> $row
     */
    private function hydrateMenuItem(array $row): MenuItem
    {
        return new MenuItem(
            id: (int)$row['id'],
            restaurantId: (int)$row['restaurant_id'],
            name: (string)$row['name'],
            description: (string)($row['description'] ?? ''),
            price: (float)$row['price'],
            category: (string)($row['category'] ?? 'Ana Yemek'),
            isAvailable: (bool)(int)($row['is_available'] ?? 1),
            image: isset($row['image_url']) && $row['image_url'] !== '' ? (string)$row['image_url'] : null
        );
    }
}
