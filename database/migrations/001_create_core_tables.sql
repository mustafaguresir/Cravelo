-- ============================================================================
-- Migration 001: Temel 7 Çekirdek Tablo (3NF / InnoDB / utf8mb4)
-- Geliştirici: Mustafa Güreşir (mustafaguresir@gmail.com)
-- ============================================================================

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

CREATE TABLE IF NOT EXISTS users (
    id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(64) NOT NULL UNIQUE,
    email VARCHAR(120) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(120) NOT NULL,
    phone VARCHAR(32) NOT NULL DEFAULT '',
    role ENUM('customer', 'restaurant', 'courier', 'admin') NOT NULL DEFAULT 'customer',
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS restaurants (
    id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    user_id INT UNSIGNED NOT NULL,
    name VARCHAR(140) NOT NULL,
    location_x SMALLINT NOT NULL DEFAULT 12,
    location_y SMALLINT NOT NULL DEFAULT 8,
    latitude DECIMAL(9,6) NOT NULL DEFAULT 40.985000,
    longitude DECIMAL(9,6) NOT NULL DEFAULT 29.028000,
    neighborhood VARCHAR(120) NOT NULL DEFAULT 'Moda, Kadıköy',
    phone VARCHAR(32) NOT NULL DEFAULT '',
    is_active TINYINT(1) NOT NULL DEFAULT 1,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_restaurants_user (user_id),
    INDEX idx_restaurants_active (is_active),
    CONSTRAINT fk_restaurants_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS menu_items (
    id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    restaurant_id INT UNSIGNED NOT NULL,
    name VARCHAR(140) NOT NULL,
    description TEXT,
    price DECIMAL(10,2) NOT NULL,
    category VARCHAR(64) NOT NULL DEFAULT 'Ana Yemek',
    image_url VARCHAR(512) NULL,
    is_available TINYINT(1) NOT NULL DEFAULT 1,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_menu_restaurant_avail (restaurant_id, is_available),
    CONSTRAINT fk_menu_restaurant FOREIGN KEY (restaurant_id) REFERENCES restaurants(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS couriers (
    id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    user_id INT UNSIGNED NULL UNIQUE,
    name VARCHAR(140) NOT NULL,
    vehicle_type VARCHAR(40) NOT NULL DEFAULT 'Motor',
    current_x SMALLINT NOT NULL DEFAULT 14,
    current_y SMALLINT NOT NULL DEFAULT 10,
    latitude DECIMAL(9,6) NOT NULL DEFAULT 40.991000,
    longitude DECIMAL(9,6) NOT NULL DEFAULT 29.025000,
    neighborhood VARCHAR(120) NOT NULL DEFAULT 'Rıhtım, Kadıköy',
    active_orders_count INT UNSIGNED NOT NULL DEFAULT 0,
    status ENUM('musait', 'mesgul', 'offline') NOT NULL DEFAULT 'musait',
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_couriers_status_load (status, active_orders_count),
    CONSTRAINT fk_couriers_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS orders (
    id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    customer_id INT UNSIGNED NOT NULL,
    restaurant_id INT UNSIGNED NOT NULL,
    courier_id INT UNSIGNED NULL,
    status ENUM('alindi', 'hazirlaniyor', 'hazir', 'yolda', 'teslim_edildi', 'iptal') NOT NULL DEFAULT 'alindi',
    delivery_mode ENUM('courier', 'takeaway') NOT NULL DEFAULT 'courier',
    total_amount DECIMAL(10,2) NOT NULL,
    delivery_x SMALLINT NOT NULL DEFAULT 18,
    delivery_y SMALLINT NOT NULL DEFAULT 14,
    delivery_latitude DECIMAL(9,6) NOT NULL DEFAULT 40.985000,
    delivery_longitude DECIMAL(9,6) NOT NULL DEFAULT 29.028000,
    estimated_delivery_time VARCHAR(40) NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_orders_status (status),
    INDEX idx_orders_customer (customer_id),
    INDEX idx_orders_restaurant (restaurant_id),
    INDEX idx_orders_courier (courier_id),
    CONSTRAINT fk_orders_customer FOREIGN KEY (customer_id) REFERENCES users(id),
    CONSTRAINT fk_orders_restaurant FOREIGN KEY (restaurant_id) REFERENCES restaurants(id),
    CONSTRAINT fk_orders_courier FOREIGN KEY (courier_id) REFERENCES couriers(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS order_items (
    id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    order_id INT UNSIGNED NOT NULL,
    menu_item_id INT UNSIGNED NOT NULL,
    item_name VARCHAR(140) NOT NULL,
    quantity INT UNSIGNED NOT NULL,
    unit_price DECIMAL(10,2) NOT NULL,
    subtotal DECIMAL(10,2) NOT NULL,
    INDEX idx_order_items_order (order_id),
    CONSTRAINT fk_order_items_order FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE,
    CONSTRAINT fk_order_items_menu FOREIGN KEY (menu_item_id) REFERENCES menu_items(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS order_status_log (
    id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    order_id INT UNSIGNED NULL,
    previous_status VARCHAR(32) NULL,
    new_status VARCHAR(64) NOT NULL,
    changed_by_user_id INT UNSIGNED NULL,
    actor_label VARCHAR(120) NOT NULL DEFAULT 'Sistem',
    comment VARCHAR(255) NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_audit_order (order_id),
    INDEX idx_audit_created (created_at),
    CONSTRAINT fk_audit_order FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE,
    CONSTRAINT fk_audit_user FOREIGN KEY (changed_by_user_id) REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

SET FOREIGN_KEY_CHECKS = 1;
