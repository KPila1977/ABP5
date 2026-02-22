import hashlib
import os


def hash_password(password: str) -> str:
    """Genera un hash PBKDF2-SHA256 con salt aleatorio."""
    salt = os.urandom(16)
    pwd_hash = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, 100_000)
    return salt.hex() + ":" + pwd_hash.hex()


def verify_password(password: str, stored_hash: str) -> bool:
    """
    Verifica una contraseña contra su hash almacenado.

    Soporta dos formatos:
    - Formato seguro PBKDF2:  "salt_hex:hash_hex"
    - Formato demo (seed SQL): "demo_hash:contraseña_en_texto"
    """
    try:
        prefix, value = stored_hash.split(":", 1)
        if prefix == "demo_hash":        # Datos de prueba del seed SQL
            return password == value
        salt = bytes.fromhex(prefix)     # Formato seguro PBKDF2
        pwd_hash = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, 100_000)
        return pwd_hash.hex() == value
    except Exception:
        return False
