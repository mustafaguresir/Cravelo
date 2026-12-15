<?php
declare(strict_types=1);

namespace App\Repository\MySql;

use App\Database\DatabaseConnection;
use App\Enum\UserRole;
use App\Model\User;
use App\Repository\UserRepositoryInterface;
use InvalidArgumentException;
use PDO;

final class MySqlUserRepository implements UserRepositoryInterface
{
    private PDO $pdo;

    public function __construct(?PDO $pdo = null)
    {
        $this->pdo = $pdo ?? DatabaseConnection::getPdo();
    }

    public function findById(int $id): ?User
    {
        $stmt = $this->pdo->prepare('SELECT id, username, email, password_hash, full_name, phone, role, created_at FROM users WHERE id = :id LIMIT 1');
        $stmt->execute([':id' => $id]);
        $row = $stmt->fetch();
        return is_array($row) ? $this->hydrate($row) : null;
    }

    public function findByUsername(string $username): ?User
    {
        $clean = trim($username);
        $stmt = $this->pdo->prepare(
            'SELECT id, username, email, password_hash, full_name, phone, role, created_at FROM users WHERE LOWER(username) = LOWER(:uname) OR LOWER(email) = LOWER(:uemail) LIMIT 1'
        );
        $stmt->execute([':uname' => $clean, ':uemail' => $clean]);
        $row = $stmt->fetch();
        return is_array($row) ? $this->hydrate($row) : null;
    }

    public function save(User $user): int
    {
        if ($user->id > 0) {
            $existing = $this->findById($user->id);
            if ($existing !== null) {
                $stmt = $this->pdo->prepare(
                    'UPDATE users SET username = :username, email = :email, password_hash = :password_hash, full_name = :full_name, phone = :phone, role = :role WHERE id = :id'
                );
                $stmt->execute([
                    ':username' => $user->username,
                    ':email' => $user->email ?? ($user->username . '@cravelo.local'),
                    ':password_hash' => $user->passwordHash,
                    ':full_name' => $user->fullName,
                    ':phone' => $user->phone,
                    ':role' => $user->role->value,
                    ':id' => $user->id,
                ]);
                return $user->id;
            }
        }

        $dup = $this->pdo->prepare('SELECT id FROM users WHERE LOWER(username) = LOWER(:uname) LIMIT 1');
        $dup->execute([':uname' => trim($user->username)]);
        if ($dup->fetch() !== false) {
            throw new InvalidArgumentException('Bu kullanıcı adı zaten kullanımda.');
        }

        $email = $user->email !== null && trim($user->email) !== ''
            ? trim($user->email)
            : (strtolower(trim($user->username)) . '@cravelo.local');

        $stmt = $this->pdo->prepare(
            'INSERT INTO users (username, email, password_hash, full_name, phone, role, created_at) VALUES (:username, :email, :password_hash, :full_name, :phone, :role, :created_at)'
        );
        $stmt->execute([
            ':username' => $user->username,
            ':email' => $email,
            ':password_hash' => $user->passwordHash,
            ':full_name' => $user->fullName,
            ':phone' => $user->phone,
            ':role' => $user->role->value,
            ':created_at' => $user->createdAt ?? date('Y-m-d H:i:s'),
        ]);

        $user->id = (int)$this->pdo->lastInsertId();
        return $user->id;
    }

    /**
     * @return User[]
     */
    public function findAll(): array
    {
        $stmt = $this->pdo->query('SELECT id, username, email, password_hash, full_name, phone, role, created_at FROM users ORDER BY id ASC');
        $rows = $stmt->fetchAll();
        return array_map(fn(array $row): User => $this->hydrate($row), $rows);
    }

    public function delete(int $id): bool
    {
        $stmt = $this->pdo->prepare('DELETE FROM users WHERE id = :id');
        $stmt->execute([':id' => $id]);
        return $stmt->rowCount() > 0;
    }

    /**
     * @param array<string, mixed> $row
     */
    private function hydrate(array $row): User
    {
        return new User(
            id: (int)$row['id'],
            username: (string)$row['username'],
            passwordHash: (string)$row['password_hash'],
            fullName: (string)$row['full_name'],
            phone: (string)($row['phone'] ?? ''),
            role: UserRole::from((string)$row['role']),
            email: isset($row['email']) ? (string)$row['email'] : null,
            createdAt: isset($row['created_at']) ? (string)$row['created_at'] : null
        );
    }
}
