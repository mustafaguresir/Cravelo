-- ============================================================================
-- Migration 003: Raporlama ve Kurye Dağıtım Performans İndeksleri
-- ============================================================================

CREATE INDEX idx_orders_rest_date ON orders (restaurant_id, created_at);
CREATE INDEX idx_orders_mode ON orders (delivery_mode);
CREATE INDEX idx_reviews_rest_created ON reviews (restaurant_id, created_at);
