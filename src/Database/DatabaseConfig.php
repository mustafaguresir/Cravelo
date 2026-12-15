<?php
declare(strict_types=1);

namespace App\Database;

/**
 * Cravelo — Ortam ve .env Tabanlı Veritabanı Yapılandırma Okuyucusu.
 *
 * Öncelik sırası:
 *   1. İşletim sistemi ortam değişkenleri (getenv() / $_ENV)
 *   2. Proje kökündeki .env dosyası
 *   3. Varsayılan ayar (driver: 'json' — mevcut .env'siz test ve demoların kesintisiz çalışması için)
 */
final class DatabaseConfig
{
    /**
     * @return array{
     *     driver: string,
     *     host: string,
     *     port: int,
     *     name: string,
     *     user: string,
     *     pass: string,
     *     charset: string
     * }
     */
    public static function fromEnvironment(?string $envPath = null): array
    {
        $resolvedPath = $envPath ?? (dirname(__DIR__, 2) . '/.env');
        $fileVars = self::parseEnvFile($resolvedPath);

        $get = static function (string $key, string $default) use ($fileVars): string {
            $envVal = getenv($key);
            if ($envVal !== false && $envVal !== '') {
                return trim($envVal);
            }
            if (isset($_ENV[$key]) && is_string($_ENV[$key]) && $_ENV[$key] !== '') {
                return trim($_ENV[$key]);
            }
            if (array_key_exists($key, $fileVars) && $fileVars[$key] !== '') {
                return $fileVars[$key];
            }
            return $default;
        };

        $driver = strtolower($get('DB_DRIVER', 'json'));
        if (!in_array($driver, ['mysql', 'sqlite', 'json'], true)) {
            $driver = 'json';
        }

        $portRaw = (int)$get('DB_PORT', '3306');

        return [
            'driver' => $driver,
            'host' => $get('DB_HOST', '127.0.0.1'),
            'port' => $portRaw > 0 ? $portRaw : 3306,
            'name' => $get('DB_NAME', 'cravelo'),
            'user' => $get('DB_USER', 'root'),
            'pass' => $get('DB_PASS', ''),
            'charset' => $get('DB_CHARSET', 'utf8mb4'),
        ];
    }

    /**
     * @return array<string, string>
     */
    private static function parseEnvFile(string $path): array
    {
        if (!is_file($path) || !is_readable($path)) {
            return [];
        }

        $lines = @file($path, FILE_IGNORE_NEW_LINES | FILE_SKIP_EMPTY_LINES);
        if (!is_array($lines)) {
            return [];
        }

        $vars = [];
        foreach ($lines as $line) {
            $trimmed = trim($line);
            if ($trimmed === '' || str_starts_with($trimmed, '#')) {
                continue;
            }
            $eqPos = strpos($trimmed, '=');
            if ($eqPos === false || $eqPos === 0) {
                continue;
            }
            $key = trim(substr($trimmed, 0, $eqPos));
            $val = trim(substr($trimmed, $eqPos + 1));

            // Çift veya tek tırnak sarmalamasını temizle
            $len = strlen($val);
            if ($len >= 2 && (($val[0] === '"' && $val[$len - 1] === '"') || ($val[0] === "'" && $val[$len - 1] === "'"))) {
                $val = substr($val, 1, -1);
            }
            $vars[$key] = $val;
        }

        return $vars;
    }
}
