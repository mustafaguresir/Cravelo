<?php
declare(strict_types=1);

namespace App\Repository;

use App\Database\DatabaseConfig;
use App\Repository\Json\JsonCourierRepository;
use App\Repository\Json\JsonOrderRepository;
use App\Repository\Json\JsonPlatformDataRepository;
use App\Repository\Json\JsonRestaurantRepository;
use App\Repository\Json\JsonUserRepository;
use App\Repository\MySql\MySqlCourierRepository;
use App\Repository\MySql\MySqlOrderRepository;
use App\Repository\MySql\MySqlPlatformDataRepository;
use App\Repository\MySql\MySqlRestaurantRepository;
use App\Repository\MySql\MySqlUserRepository;

/**
 * Ortam ayarına göre (.env DB_DRIVER) uygun Repository uygulamasını (MySQL PDO veya JSON) üretir.
 */
final class RepositoryFactory
{
    public static function driver(): string
    {
        return DatabaseConfig::fromEnvironment()['driver'];
    }

    public static function isMySql(): bool
    {
        return self::driver() === 'mysql' || self::driver() === 'sqlite';
    }

    public static function orderRepository(): OrderRepositoryInterface
    {
        return self::isMySql() ? new MySqlOrderRepository() : new JsonOrderRepository();
    }

    public static function restaurantRepository(): RestaurantRepositoryInterface
    {
        return self::isMySql() ? new MySqlRestaurantRepository() : new JsonRestaurantRepository();
    }

    public static function courierRepository(): CourierRepositoryInterface
    {
        return self::isMySql() ? new MySqlCourierRepository() : new JsonCourierRepository();
    }

    public static function userRepository(): UserRepositoryInterface
    {
        return self::isMySql() ? new MySqlUserRepository() : new JsonUserRepository();
    }

    public static function platformDataRepository(): PlatformDataRepositoryInterface
    {
        return self::isMySql() ? new MySqlPlatformDataRepository() : new JsonPlatformDataRepository();
    }
}
