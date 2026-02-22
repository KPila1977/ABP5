-- ============================================================
-- PROYECTO: Alke Wallet Pro 2026
-- AUTOR: Carlos Pizarro Layana
-- DESCRIPCIÓN: Consultas de auditoría y prueba (DQL)
-- ============================================================

-- 1. Ver saldo global por tipo de moneda
SELECT m.currency_name, SUM(u.saldo) as total_fondos
FROM   Usuario u
CROSS JOIN Moneda m -- Simplificación para propósitos de reporte
GROUP BY m.currency_name;

-- 2. Historial de transacciones con nombres de usuarios
SELECT t.transaction_date, r.nombre as remitente, d.nombre as destino, 
       t.importe, m.currency_symbol
FROM   Transaccion t
JOIN   Usuario r ON t.sender_user_id = r.user_id
JOIN   Usuario d ON t.receiver_user_id = d.user_id
JOIN   Moneda m ON t.currency_id = m.currency_id
ORDER BY t.transaction_date DESC;

-- 3. Usuarios ordenados por saldo de mayor a menor
SELECT nombre, rut, email, tipo_usuario, saldo
FROM   Usuario
ORDER BY saldo DESC;
