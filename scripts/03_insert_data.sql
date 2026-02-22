-- ============================================================
-- PROYECTO: Alke Wallet Pro 2026
-- AUTOR: Carlos Pizarro Layana
-- DESCRIPCIÓN: Inserción de datos (DML) según Diagrama de Flujo
-- ============================================================
PRAGMA foreign_keys = ON;

-- 10. INSERT INTO Moneda
INSERT OR IGNORE INTO Moneda (currency_name, currency_symbol) VALUES
    ('Dólar Estadounidense', 'USD'),
    ('Euro',                 'EUR'),
    ('Peso Chileno',         'CLP'),
    ('Bitcoin',              'BTC'),
    ('Ethereum',             'ETH');

INSERT OR IGNORE INTO Usuario (rut, nombre, email, password_hash, tipo_usuario, nivel_usuario) VALUES
    ('12.345.678-9', 'Carlos Pizarro', 'carlos@email.com', 'demo_hash:segura2026', 'CLIENTE', 'Premium'),
    ('11.111.111-1', 'Admin Alke',     'admin@email.com',  'demo_hash:admin2026',  'ADMINISTRADOR', 'Usuario'),
    ('9.876.543-2',  'Ana Gómez',      'ana@email.com',    'demo_hash:clave1234',  'CLIENTE', 'Gold'),
    ('7.654.321-0',  'Pedro Santos',    'pedro@email.com',  'demo_hash:abc123',      'CLIENTE', 'Usuario');

-- 12. INSERT INTO Billetera (Saldos iniciales)
-- Carlos tiene CLP y USD
INSERT OR IGNORE INTO Billetera (user_id, currency_id, saldo) VALUES
    (1, 3, 500000.00), -- CLP
    (1, 1, 1200.00);   -- USD

-- Ana tiene CLP y BTC
INSERT OR IGNORE INTO Billetera (user_id, currency_id, saldo) VALUES
    (3, 3, 100000.00), -- CLP
    (3, 4, 0.0525);    -- BTC

-- Pedro tiene CLP y EUR
INSERT OR IGNORE INTO Billetera (user_id, currency_id, saldo) VALUES
    (4, 3, 50000.00),  -- CLP
    (4, 2, 850.00);    -- EUR

-- 13. INSERT INTO Transaccion (transferencias de ejemplo)
-- Ajustamos las transferencias para usar las billeteras existentes
INSERT OR IGNORE INTO Transaccion (sender_user_id, receiver_user_id, currency_id, importe, description) VALUES
    (1, 3, 3, 50000.00, 'Pago arriendo (CLP)'),
    (3, 1, 3, 10000.00, 'Reembolso cena (CLP)'),
    (1, 4, 3, 25000.00, 'Transferencia deuda (CLP)');
