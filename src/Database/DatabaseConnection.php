<?php
declare(strict_types=1);

namespace App\Database;

use PDO;
use PDOException;
use RuntimeException;

/**
 * Cravelo — PDO Veritabanı Bağlantı Yöneticisi (MySQL / MariaDB / SQLite Test).
 *
 * Güvenli PDO varsayılanları:
 * - PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION
 * - PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC
 * - PDO::ATTR_EMULATE_PREPARES => false (Gerçek sunucu tarafı Prepared Statements)
 */
final class DatabaseConnection
{
    private static ?PDO $pdo = null;

    /** @var array<string, mixed>|null */
    private static ?array $cachedConfig = null;

    /**
     * @param array<string, mixed>|null $configOverride
     */
    public static function getPdo(?array $configOverride = null): PDO
    {
        if ($configOverride === null && self::$pdo !== null) {
            return self::$pdo;
        }

        $cfg = $configOverride ?? DatabaseConfig::fromEnvironment();
        $driver = strtolower((string)($cfg['driver'] ?? 'mysql'));

        $options = [
            PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
            PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
            PDO::ATTR_EMULATE_PREPARES => false,
        ];

        try {
            if ($driver === 'sqlite') {
                $dsn = (string)($cfg['dsn'] ?? 'sqlite::memory:');
                $pdo = new PDO($dsn, null, null, $options);
                $pdo->exec('PRAGMA foreign_keys = ON');
            } else {
                $host = (string)($cfg['host'] ?? '127.0.0.1');
                $port = (int)($cfg['port'] ?? 3306);
                $dbName = (string)($cfg['name'] ?? 'cravelo');
                $charset = (string)($cfg['charset'] ?? 'utf8mb4');
                $user = (string)($cfg['user'] ?? 'root');
                $pass = (string)($cfg['pass'] ?? '');

                $dsn = sprintf('mysql:host=%s;port=%d;dbname=%s;charset=%s', $host, $port, $dbName, $charset);
                $pdo = new PDO($dsn, $user, $pass, $options);
            }
        } catch (PDOException $e) {
            throw new RuntimeException('Veritabanı bağlantısı kurulamadı: ' . $e->getMessage(), (int)$e->getCode(), $e);
        }

        if ($configOverride === null) {
            self::$pdo = $pdo;
            self::$cachedConfig = $cfg;
        }

        return $pdo;
    }

    /**
     * Veritabanı adı belirtmeden MySQL/MariaDB sunucusuna bağlanır (bin/migrate.php için).
     *
     * @param array<string, mixed>|null $configOverride
     */
    public static function getServerPdo(?array $configOverride = null): PDO
    {
        $cfg = $configOverride ?? DatabaseConfig::fromEnvironment();
        $driver = strtolower((string)($cfg['driver'] ?? 'mysql'));
        if ($driver === 'sqlite') {
            return self::getPdo($cfg);
        }

        $host = (string)($cfg['host'] ?? '127.0.0.1');
        $port = (int)($cfg['port'] ?? 3306);
        $charset = (string)($cfg['charset'] ?? 'utf8mb4');
        $user = (string)($cfg['user'] ?? 'root');
        $pass = (string)($cfg['pass'] ?? '');

        $dsn = sprintf('mysql:host=%s;port=%d;charset=%s', $host, $port, $charset);
        try {
            return new PDO($dsn, $user, $pass, [
                PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
                PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
                PDO::ATTR_EMULATE_PREPARES => false,
            ]);
        } catch (PDOException $e) {
            throw new RuntimeException('Veritabanı sunucusuna bağlanılamadı: ' . $e->getMessage(), (int)$e->getCode(), $e);
        }
    }

    public static function reset(): void
    {
        self::$pdo = null;
        self::$cachedConfig = null;
    }

    /**
     * @return array<string, mixed>|null
     */
    public static function getCachedConfig(): ?array
    {
        return self::$cachedConfig;
    }
}
