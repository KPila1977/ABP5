-- ============================================================
-- PROYECTO: Alke Wallet Pro 2026
-- AUTOR: Carlos Pizarro Layana
-- DESCRIPCIÓN: Creación de estructura DDL según Diagrama de Flujo
-- ============================================================
PRAGMA foreign_keys = ON;

-- Tabla: Moneda
CREATE TABLE IF NOT EXISTS Moneda (
    currency_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    currency_name   TEXT NOT NULL UNIQUE,
    currency_symbol TEXT NOT NULL
);

-- Tabla: Usuario
CREATE TABLE IF NOT EXISTS Usuario (
    user_id         INTEGER PRIMARY KEY AUTOINCREMENT,
    rut             TEXT NOT NULL UNIQUE,
    nombre          TEXT NOT NULL,
    email           TEXT NOT NULL UNIQUE,
    password_hash   TEXT NOT NULL,
    tipo_usuario    TEXT NOT NULL DEFAULT 'CLIENTE', -- CLIENTE o ADMINISTRADOR
    nivel_usuario   TEXT NOT NULL DEFAULT 'Usuario', -- Usuario, Gold, Premium
    bono_acumulado  REAL NOT NULL DEFAULT 0.0 CHECK(bono_acumulado >= 0)
);

-- Tabla: Billetera (Saldos por tipo de moneda)
CREATE TABLE IF NOT EXISTS Billetera (
    billetera_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id         INTEGER NOT NULL,
    currency_id     INTEGER NOT NULL,
    saldo           REAL NOT NULL DEFAULT 0.0 CHECK(saldo >= 0),
    FOREIGN KEY (user_id) REFERENCES Usuario(user_id) ON DELETE CASCADE,
    FOREIGN KEY (currency_id) REFERENCES Moneda(currency_id) ON UPDATE CASCADE,
    UNIQUE(user_id, currency_id)
);

-- Tabla: Transaccion (Relación N:N implícita entre usuarios)
CREATE TABLE IF NOT EXISTS Transaccion (
    transaction_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    sender_user_id   INTEGER NOT NULL,
    receiver_user_id INTEGER NOT NULL,
    currency_id      INTEGER NOT NULL,
    importe          REAL NOT NULL CHECK(importe > 0),
    transaction_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    description      TEXT, -- Mantenemos para robustez
    FOREIGN KEY (sender_user_id)   REFERENCES Usuario(user_id) ON DELETE RESTRICT,
    FOREIGN KEY (receiver_user_id) REFERENCES Usuario(user_id) ON DELETE RESTRICT,
    FOREIGN KEY (currency_id)      REFERENCES Moneda(currency_id) ON UPDATE CASCADE
);

-- Índices para optimización (Punto 8 del diagrama)
CREATE INDEX IF NOT EXISTS idx_tx_sender    ON Transaccion(sender_user_id);
CREATE INDEX IF NOT EXISTS idx_tx_receiver  ON Transaccion(receiver_user_id);
CREATE INDEX IF NOT EXISTS idx_user_email   ON Usuario(email);
