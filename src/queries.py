import logging
from typing import Optional, List, Tuple
from src.db_connection import DatabaseConnection
from src.security import hash_password, verify_password
from src.models import Usuario, Transaccion

class WalletQueries:
    """
    Sistema Alke Wallet Pro 2026
    Autor: Carlos Pizarro Layana
    Lógica de Negocio Interactiva y Gestión de Fondos
    """

    # ══════════════════════════════════════════════════════════════
    # GESTIÓN DE SALDOS (MULTI-DIVISA)
    # ══════════════════════════════════════════════════════════════
    def get_saldo_especifico(self, user_id: int, currency_id: int) -> float:
        """Obtiene el saldo de un usuario en una moneda específica"""
        try:
            with DatabaseConnection() as db:
                db.cursor.execute(
                    "SELECT saldo FROM Billetera WHERE user_id = ? AND currency_id = ?",
                    (user_id, currency_id)
                )
                row = db.cursor.fetchone()
                return float(row['saldo']) if row else 0.0
        except Exception as e:
            logging.error(f"Error al obtener saldo específico: {e}")
            return 0.0

    def get_perfil(self, user_id: int) -> Optional[Usuario]:
        """Obtiene el perfil completo con todas sus billeteras y nivel de lealtad"""
        from src.models import create_user_instance, Billetera
        try:
            # Primero Recalibramos el nivel antes de mostrar el perfil para precisión en tiempo real
            self.recalcular_niveles_usuario(user_id)
            
            with DatabaseConnection() as db:
                # 1. Obtener datos básicos del usuario
                db.cursor.execute("SELECT * FROM Usuario WHERE user_id = ?", (user_id,))
                user_row = db.cursor.fetchone()
                if not user_row:
                    return None
                
                user_data = dict(user_row)
                if 'password_hash' in user_data:
                    del user_data['password_hash']
                
                # 2. Obtener todas sus billeteras con info de moneda
                db.cursor.execute(
                    """
                    SELECT b.*, m.currency_symbol, m.currency_name
                    FROM   Billetera b
                    JOIN   Moneda m ON b.currency_id = m.currency_id
                    WHERE  b.user_id = ?
                    """,
                    (user_id,)
                )
                wallet_rows = db.cursor.fetchall()
                billeteras = [
                    Billetera(
                        billetera_id=w['billetera_id'],
                        user_id=w['user_id'],
                        currency_id=w['currency_id'],
                        currency_symbol=w['currency_symbol'],
                        currency_name=w['currency_name'],
                        saldo=w['saldo']
                    ) for w in wallet_rows
                ]
                
                return create_user_instance(user_data, billeteras)
        except Exception as e:
            logging.error(f"Error al obtener perfil: {e}")
            return None

    # ══════════════════════════════════════════════════════════════
    # PROCESOS TRANSACCIONALES (ACID) + LOYALTY
    # ══════════════════════════════════════════════════════════════
    def transferir_fondos(self, sender_id: int, receiver_identifier: str, monto: float, currency_id: int) -> Tuple[bool, str]:
        """Realiza una transferencia multi-divisa aplicando recompensas de lealtad"""
        if monto <= 0:
            return False, "El monto debe ser mayor a cero."

        try:
            with DatabaseConnection() as db:
                # 1. Obtener perfil del remitente para calcular beneficios
                db.cursor.execute("SELECT nivel_usuario FROM Usuario WHERE user_id = ?", (sender_id,))
                sender_meta = db.cursor.fetchone()
                nivel = sender_meta['nivel_usuario'] if sender_meta else 'Usuario'

                # 2. Verificar saldo en la billetera específica
                db.cursor.execute(
                    "SELECT saldo FROM Billetera WHERE user_id = ? AND currency_id = ?",
                    (sender_id, currency_id)
                )
                sender_wallet = db.cursor.fetchone()
                if not sender_wallet or sender_wallet['saldo'] < monto:
                    return False, "Saldo insuficiente en la divisa seleccionada."

                # 3. Identificar destinatario
                db.cursor.execute(
                    "SELECT user_id FROM Usuario WHERE email = ? OR rut = ? OR nombre = ?",
                    (receiver_identifier, receiver_identifier, receiver_identifier)
                )
                dest = db.cursor.fetchone()
                if not dest:
                    return False, "El destinatario no existe."
                
                receiver_id = dest['user_id']
                if sender_id == receiver_id:
                    return False, "Operación no permitida a cuenta propia."

                # 4. Calcular Beneficio de Lealtad (Cashback)
                # Premium: 0.5%, Gold: 0.1% (Solo en CLP para simplificar)
                beneficio = 0.0
                if currency_id == 3: # Solo si es CLP
                    if nivel == 'Premium': beneficio = monto * 0.005
                    elif nivel == 'Gold': beneficio = monto * 0.001

                # 5. Asegurar que el destinatario tenga la billetera de esa divisa
                db.cursor.execute(
                    "INSERT OR IGNORE INTO Billetera (user_id, currency_id, saldo) VALUES (?, ?, 0.0)",
                    (receiver_id, currency_id)
                )

                # 6. Transacción Atómica
                db.cursor.execute(
                    "UPDATE Billetera SET saldo = saldo - ? WHERE user_id = ? AND currency_id = ?",
                    (monto, sender_id, currency_id)
                )
                db.cursor.execute(
                    "UPDATE Billetera SET saldo = saldo + ? WHERE user_id = ? AND currency_id = ?",
                    (monto, receiver_id, currency_id)
                )
                
                # Aplicamos el bono de lealtad al remitente
                if beneficio > 0:
                    db.cursor.execute(
                        "UPDATE Usuario SET bono_acumulado = bono_acumulado + ? WHERE user_id = ?",
                        (beneficio, sender_id)
                    )

                db.cursor.execute(
                    "INSERT INTO Transaccion (sender_user_id, receiver_user_id, currency_id, importe, description) VALUES (?, ?, ?, ?, ?)",
                    (sender_id, receiver_id, currency_id, monto, f"Transferencia Multi-Divisa (Bono: ${beneficio:,.2f})")
                )
                
                return True, f"Operación exitosa. {'Bono acumulado: $' + format(beneficio, ',.2f') if beneficio > 0 else ''}"
        except Exception as e:
            logging.error(f"Error en transferencia: {e}")
            return False, "Error interno del sistema."

    # ══════════════════════════════════════════════════════════════
    # MONITOREO ADMINISTRATIVO Y AUDITORÍA
    # ══════════════════════════════════════════════════════════════
    def get_lista_usuarios_admin(self) -> List[dict]:
        """Obtiene la vista ejecutiva de todos los usuarios para el admin"""
        try:
            with DatabaseConnection() as db:
                db.cursor.execute(
                    """
                    SELECT u.user_id, u.nombre, u.rut, u.nivel_usuario, u.bono_acumulado,
                           COALESCE(SUM(b.saldo), 0) as saldo_total_clp
                    FROM   Usuario u
                    LEFT JOIN Billetera b ON u.user_id = b.user_id AND b.currency_id = 3
                    GROUP BY u.user_id
                    """
                )
                return [dict(r) for r in db.cursor.fetchall()]
        except Exception as e:
            logging.error(f"Error en monitoreo admin: {e}")
            return []

    def get_auditoria_global(self, limite: int = 50) -> List[str]:
        """Obtiene el log de auditoría global para administradores"""
        try:
            with DatabaseConnection() as db:
                db.cursor.execute(
                    """
                    SELECT t.transaction_id, r.nombre AS remitente, d.nombre AS destino, 
                           t.importe, m.currency_symbol, t.transaction_date, t.description
                    FROM   Transaccion t
                    JOIN   Usuario r ON t.sender_user_id = r.user_id
                    JOIN   Usuario d ON t.receiver_user_id = d.user_id
                    JOIN   Moneda m ON t.currency_id = m.currency_id
                    ORDER  BY t.transaction_date DESC
                    LIMIT  ?
                    """,
                    (limite,)
                )
                rows = db.cursor.fetchall()
            
            resultado = []
            for r in rows:
                linea = (f"{r['transaction_date'][:19]} | {r['currency_symbol']} {r['importe']:>12,.2f} | "
                         f"{r['remitente'][:15]:<15} -> {r['destino'][:15]:<15} | {r['description']}")
                resultado.append(linea)
            return resultado
        except Exception as e:
            logging.error(f"Error en auditoría global: {e}")
            return []

    def recalcular_niveles_usuario(self, user_id: int):
        """Lógica de negocio para asignar Premium/Gold basado en actividad"""
        try:
            with DatabaseConnection() as db:
                # 1. Contar transacciones
                db.cursor.execute(
                    "SELECT COUNT(*) as total FROM Transaccion WHERE sender_user_id = ? OR receiver_user_id = ?",
                    (user_id, user_id)
                )
                tx_count = db.cursor.fetchone()['total']

                # 2. Sumar saldo total convertido a CLP (simplificado)
                db.cursor.execute(
                    "SELECT SUM(saldo) as total FROM Billetera WHERE user_id = ? AND currency_id = 3",
                    (user_id,)
                )
                saldo_clp = db.cursor.fetchone()['total'] or 0.0

                # 3. Determinar Nivel
                nuevo_nivel = 'Usuario'
                if saldo_clp >= 5000000 or tx_count >= 50:
                    nuevo_nivel = 'Premium'
                elif saldo_clp >= 1000000 or tx_count >= 10:
                    nuevo_nivel = 'Gold'
                
                db.cursor.execute(
                    "UPDATE Usuario SET nivel_usuario = ? WHERE user_id = ?",
                    (nuevo_nivel, user_id)
                )
        except Exception as e:
            logging.error(f"Error al recalcular niveles: {e}")

    # ══════════════════════════════════════════════════════════════
    # CONSULTAS DE HISTORIAL (SEGURIDAD/PRIVACIDAD)
    # ══════════════════════════════════════════════════════════════
    def get_historial_personal(self, user_id: int) -> List[str]:
        """Obtiene solo las transacciones del usuario autenticado (Confidencialidad)"""
        try:
            with DatabaseConnection() as db:
                db.cursor.execute(
                    """
                    SELECT t.transaction_id, r.nombre AS remitente, d.nombre AS destino, 
                           t.importe, m.currency_symbol, t.transaction_date, t.description
                    FROM   Transaccion t
                    JOIN   Usuario r ON t.sender_user_id = r.user_id
                    JOIN   Usuario d ON t.receiver_user_id = d.user_id
                    JOIN   Moneda m ON t.currency_id = m.currency_id
                    WHERE  t.sender_user_id = ? OR t.receiver_user_id = ?
                    ORDER  BY t.transaction_date DESC
                    """,
                    (user_id, user_id)
                )
                rows = db.cursor.fetchall()
            
            resultado = []
            for r in rows:
                tipo = "[-] EGRESO" if r['remitente'] != r['destino'] and r['destino'] != 'Carlos Pizarro' else "[+] INGRESO" # Lógica simple de visualización
                # Mejora de visualización para el usuario
                linea = (f"{r['transaction_date'][:16]} | {r['currency_symbol']} {r['importe']:>10,.2f} | "
                         f"{r['remitente']} -> {r['destino']} | {r['description']}")
                resultado.append(linea)
            return resultado
        except Exception as e:
            logging.error(f"Error en get_historial_personal: {e}")
            return []

    # ══════════════════════════════════════════════════════════════
    # REGISTRO Y ENROLAMIENTO (EJECUTIVO)
    # ══════════════════════════════════════════════════════════════
    def registrar_usuario(self, rut: str, nombre: str, email: str, password: str, tipo: str = 'CLIENTE', divisas_iniciales: List[Tuple[int, float]] = None) -> Tuple[bool, str]:
        """Registra un nuevo usuario y enrola sus billeteras iniciales"""
        try:
            with DatabaseConnection() as db:
                # 1. Insertar Usuario
                db.cursor.execute(
                    """
                    INSERT INTO Usuario (rut, nombre, email, password_hash, tipo_usuario)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (rut, nombre, email, hash_password(password), tipo)
                )
                user_id = db.cursor.lastrowid

                # 2. Enrolar divisas
                if divisas_iniciales:
                    for curr_id, saldo_ini in divisas_iniciales:
                        db.cursor.execute(
                            "INSERT INTO Billetera (user_id, currency_id, saldo) VALUES (?, ?, ?)",
                            (user_id, curr_id, saldo_ini)
                        )
                else:
                    # Por defecto enrolar en CLP con saldo 0
                    db.cursor.execute(
                        "INSERT INTO Billetera (user_id, currency_id, saldo) VALUES (?, 3, 0.0)",
                        (user_id,)
                    )
                
                return True, "Registro completado exitosamente."
        except Exception as e:
            logging.error(f"Error en registro: {e}")
            return False, f"Error: El RUT o Email ya se encuentran registrados."

    def get_monedas_disponibles(self) -> List[dict]:
        """Lista todas las monedas configuradas en el sistema"""
        try:
            with DatabaseConnection() as db:
                db.cursor.execute("SELECT * FROM Moneda")
                return [dict(r) for r in db.cursor.fetchall()]
        except Exception as e:
            logging.error(f"Error al listar monedas: {e}")
            return []

    # ══════════════════════════════════════════════════════════════
    # SEGURIDAD — Autenticación Robusta
    # ══════════════════════════════════════════════════════════════
    def authenticate_user(self, identifier: str, password: str) -> Optional[int]:
        """Autentica al usuario con limpieza de espacios (Robustez)"""
        if not identifier or not password:
            return None
        
        identifier = identifier.strip()
        password = password.strip()
        
        try:
            with DatabaseConnection() as db:
                db.cursor.execute(
                    "SELECT user_id, password_hash FROM Usuario WHERE email = ? OR rut = ? OR nombre = ?",
                    (identifier, identifier, identifier)
                )
                row = db.cursor.fetchone()
            if row and verify_password(password, row['password_hash']):
                return row['user_id']
            return None
        except Exception as e:
            logging.error(f"Error en autenticación: {e}")
            return None

    def update_email_usuario(self, user_id: int, nuevo_email: str) -> bool:
        """Permite al usuario actualizar su propio email"""
        try:
            with DatabaseConnection() as db:
                db.cursor.execute(
                    "UPDATE Usuario SET email = ? WHERE user_id = ?",
                    (nuevo_email, user_id)
                )
                return db.cursor.rowcount > 0
        except Exception as e:
            logging.error(f"Error en update_email_usuario: {e}")
            return False
