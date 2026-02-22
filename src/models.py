from dataclasses import dataclass, field
from datetime import datetime
from typing import List

@dataclass
class Moneda:
    """Modelo basado en tabla Moneda (currency_id, currency_name, currency_symbol)"""
    currency_id: int
    currency_name: str
    currency_symbol: str

    def __str__(self):
        return f"[{self.currency_symbol}] {self.currency_name}"

@dataclass
class Billetera:
    """Modelo para saldos por moneda de un usuario"""
    billetera_id: int
    user_id: int
    currency_id: int
    currency_symbol: str
    currency_name: str
    saldo: float = 0.0

    def __str__(self):
        return f"{self.currency_symbol} {self.saldo:,.2f} ({self.currency_name})"

@dataclass
class Usuario:
    """Clase base para todos los usuarios del sistema"""
    user_id: int
    rut: str
    nombre: str
    email: str
    tipo_usuario: str
    nivel_usuario: str = "Usuario"
    bono_acumulado: float = 0.0
    billeteras: List[Billetera] = field(default_factory=list)

    def __str__(self):
        saldos = " | ".join([str(b) for b in self.billeteras])
        badge = f"[{self.nivel_usuario.upper()}]" if self.nivel_usuario != "Usuario" else ""
        return f"{self.tipo_usuario} {badge} {self.nombre} ({self.rut}) | Balances: {saldos}"

@dataclass
class Cliente(Usuario):
    """Modelo especializado para clientes con sistema de lealtad"""
    def __str__(self):
        saldos = "\n    ".join([str(b) for b in self.billeteras])
        badge = f"🏆 CATEGORÍA: {self.nivel_usuario.upper()}"
        bono = f"💰 BONO ACUMULADO: ${self.bono_acumulado:,.2f}"
        return f"{badge}\n  Cliente: {self.nombre} | RUT: {self.rut}\n  {bono}\n  Balances:\n    {saldos}"

@dataclass
class Administrador(Usuario):
    """Modelo especializado con privilegios de administrador"""
    def __str__(self):
        return f"ADMINISTRADOR: {self.nombre} | Gestión de Billetera Digital Multi-Divisa"

def create_user_instance(data: dict, billeteras: List[Billetera] = None) -> Usuario:
    """Factory para instanciar la clase de usuario correcta con sus billeteras"""
    tipo = data.get('tipo_usuario', 'CLIENTE')
    data['billeteras'] = billeteras or []
    if tipo == 'ADMINISTRADOR':
        return Administrador(**data)
    return Cliente(**data)

@dataclass
class Transaccion:
    """Modelo basado en tabla Transaccion (transaction_id, sender_user_id, receiver_user_id, currency_id, importe, transaction_date)"""
    transaction_id: int
    sender_user_id: int
    receiver_user_id: int
    currency_id: int
    importe: float
    transaction_date: str = field(default_factory=lambda: datetime.now().isoformat())
    description: str = ""

    def __str__(self):
        return (
            f"Tx#{self.transaction_id:03d} | "
            f"De {self.sender_user_id} → Para {self.receiver_user_id} "
            f"| Importe: ${self.importe:,.2f} | Fecha: {self.transaction_date}"
        )
