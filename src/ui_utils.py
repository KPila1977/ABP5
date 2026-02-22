import os

# Binance Colors & UI Constants
YELLOW = "\033[38;2;243;186;47m" # Binance Yellow
DARK_GREY = "\033[38;2;43;49;57m" # Dashboard Secondary
GREEN = "\033[38;2;2;192;118m"   # Binance Success
RED = "\033[38;2;207;48;74m"     # Binance Error
CYAN = "\033[36m"
WHITE = "\033[97m"
BOLD = "\033[1m"
RESET = "\033[0m"

def clear():
    os.system('cls' if os.name == 'nt' else 'clear')

def draw_header():
    """Genera el header estilo Binance Web3"""
    print(f"{YELLOW}{BOLD}")
    print("  " + "═" * 46)
    print("     ⬡  ALKE WALLET PRO 2026 — CONSOLA WEB3")
    print("  " + "═" * 46)
    print(f"     {WHITE}Estado Seguridad: {GREEN}PROTEGIDO  {DARK_GREY}| {WHITE}Red: Mainnet")
    print(f"{YELLOW}  " + "═" * 46 + f"{RESET}")

def draw_box(title, content_lines, color=YELLOW):
    """Interfaz tipo card para el dashboard"""
    width = 50
    print(f"{color}┏" + "━" * (width - 2) + "┓")
    print(f"┃ {BOLD}{title:<{width-4}}{RESET}{color} ┃")
    print("┠" + "─" * (width - 2) + "┨")
    for line in content_lines:
        print(f"┃ {RESET}{line:<{width-4}} {color}┃")
    print("┗" + "━" * (width - 2) + "┛" + RESET)

def format_currency_list(billeteras):
    """Lista de tokens profesional"""
    print(f"\n{BOLD}{WHITE}  Activos Actuales{RESET}")
    print(f"  {'Token':<15} | {'Saldo':>12} | {'Valor (CLP)':>15}")
    print(f"  " + "-" * 46)
    
    total_clp = 0
    # Diccionario de iconos para mayor fidelidad
    icons = {
        "CLP": "💵", "USD": "💵", "EUR": "💶", "BTC": "₿ ", "ETH": "Ξ "
    }
    
    for b in billeteras:
        icon = icons.get(b.currency_symbol, "🪙")
        # Simulación simple de valor en CLP para el dashboard
        val_clp = b.saldo
        if b.currency_symbol == "USD": val_clp = b.saldo * 950
        elif b.currency_symbol == "EUR": val_clp = b.saldo * 1020
        elif b.currency_symbol == "BTC": val_clp = b.saldo * 48000000
        elif b.currency_symbol == "ETH": val_clp = b.saldo * 2400000
        
        total_clp += val_clp
        
        print(f"  {icon} {b.currency_name:<11} | {b.saldo:>12,.2f} | {val_clp:>15,.0f}")
    
    return total_clp
