<?php
declare(strict_types=1);

/**
 * Cravelo — Aşama 3 Veritabanı Migration Koşucusu (MySQL / MariaDB)
 * Kullanım: php bin/migrate.php
 */

if (PHP_SAPI !== 'cli') {
    http_response_code(403);
    exit("Bu betik yalnızca CLI üzerinden çalıştırılabilir.\n");
}

$composerAutoload = __DIR__ . '/../vendor/autoload.php';
if (file_exists($composerAutoload)) {
    require_once $composerAutoload;
} else {
    spl_autoload_register(static function (string $class): void {
        if (str_starts_with($class, 'App\\')) {
            $file = __DIR__ . '/../src/' . str_replace('\\', '/', substr($class, 4)) . '.php';
            if (file_exists($file)) {
                require_once $file;
            }
        }
    });
}

use App\Database\DatabaseConfig;
use App\Database\DatabaseConnection;

$cfg = DatabaseConfig::fromEnvironment();
if ($cfg['driver'] === 'json') {
    // CLI migration her zaman ortam/varsayılan MySQL hedefler
    $cfg['driver'] = 'mysql';
}

echo "==============================================================\n";
echo "Cravelo Aşama 3: Veritabanı Migration Koşucusu ({$cfg['driver']})\n";
echo "==============================================================\n";

$serverPdo = DatabaseConnection::getServerPdo($cfg);
if ($cfg['driver'] === 'mysql') {
    $safeDb = str_replace('`', '``', $cfg['name']);
    $safeCharset = preg_replace('/[^a-zA-Z0-9_]/', '', $cfg['charset']) ?: 'utf8mb4';
    $serverPdo->exec("CREATE DATABASE IF NOT EXISTS `{$safeDb}` CHARACTER SET {$safeCharset} COLLATE {$safeCharset}_unicode_ci");
    echo "[OK] Veritabanı '{$cfg['name']}' doğrulandı / oluşturuldu.\n";
}

$pdo = DatabaseConnection::getPdo($cfg);
$pdo->exec(
    'CREATE TABLE IF NOT EXISTS schema_migrations (
        id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
        filename VARCHAR(190) NOT NULL UNIQUE,
        applied_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci'
);

$appliedRows = $pdo->query('SELECT filename FROM schema_migrations')->fetchAll();
$applied = array_flip(array_map(static fn(array $r): string => (string)$r['filename'], $appliedRows));

$files = glob(dirname(__DIR__) . '/database/migrations/*.sql') ?: [];
sort($files);

$ranCount = 0;
foreach ($files as $file) {
    $name = basename($file);
    if (isset($applied[$name])) {
        echo "[ATLANDI] {$name} (daha önce uygulandı)\n";
        continue;
    }

    $sql = file_get_contents($file);
    if ($sql === false) {
        fwrite(STDERR, "[HATA] Migration okunamadı: {$file}\n");
        exit(1);
    }

    $statements = [];
    $buffer = '';
    $inSingle = false;
    $len = strlen($sql);
    for ($i = 0; $i < $len; $i++) {
        $ch = $sql[$i];
        if (!$inSingle && $ch === '-' && ($i + 1 < $len) && $sql[$i + 1] === '-') {
            while ($i < $len && $sql[$i] !== "\n") {
                $i++;
            }
            continue;
        }
        if ($ch === "'" && ($i === 0 || $sql[$i - 1] !== '\\')) {
            $inSingle = !$inSingle;
        }
        if ($ch === ';' && !$inSingle) {
            $clean = preg_replace('/^\s*--.*$/m', '', $buffer);
            if (trim((string)$clean) !== '') {
                $statements[] = trim($buffer);
            }
            $buffer = '';
        } else {
            $buffer .= $ch;
        }
    }
    $cleanTail = preg_replace('/^\s*--.*$/m', '', $buffer);
    if (trim((string)$cleanTail) !== '') {
        $statements[] = trim($buffer);
    }

    try {
        foreach ($statements as $stmt) {
            $pdo->exec($stmt);
        }
    } finally {
        if ($cfg['driver'] === 'mysql') {
            $pdo->exec('SET FOREIGN_KEY_CHECKS = 1');
        }
    }

    $ins = $pdo->prepare('INSERT INTO schema_migrations (filename) VALUES (:fn)');
    $ins->execute([':fn' => $name]);
    echo "[UYGULANDI] {$name}\n";
    $ranCount++;
}

echo "--------------------------------------------------------------\n";
echo "Tamamlandı: {$ranCount} yeni migration çalıştırıldı.\n";
echo "==============================================================\n";
