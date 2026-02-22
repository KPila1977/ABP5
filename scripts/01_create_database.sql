-- ============================================================
-- PROYECTO: Alke Wallet Pro 2026
-- AUTOR: Carlos Pizarro Layana
-- DESCRIPCIÓN: Script de inicio de Base de Datos SQLite
-- ============================================================

-- Nota: En SQLite, la base de datos se crea al conectar. 
-- Este script sirve como documentación del proceso inicial.

.open alkewallet.db
PRAGMA encoding = "UTF-8";
PRAGMA foreign_keys = ON;

SELECT 'Base de datos Alke Wallet Pro 2026 lista para estructura.' as info;
