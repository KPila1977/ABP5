import logging
import os
import sys
from src.queries import WalletQueries
from src.config import DATABASE_PATH
from src.ui_utils import clear, draw_header, draw_box, format_currency_list, YELLOW, RESET, BOLD, GREEN, RED, WHITE

# ============================================================
# PROYECTO: Alke Wallet Pro 2026 — Web3 Overhaul
# ============================================================

logging.basicConfig(
    level=logging.ERROR,
    format="%(asctime)s [%(levelname)s] %(message)s"
)

def setup_database():
    from src.db_connection import DatabaseConnection
    try:
        with DatabaseConnection() as db:
            with open('scripts/02_create_tables.sql', 'r', encoding='utf-8') as f:
                db.cursor.executescript(f.read())
            with open('scripts/03_insert_data.sql', 'r', encoding='utf-8') as f:
                db.cursor.executescript(f.read())
    except Exception as e:
        print(f"Error crítico al inicializar la base de datos: {e}")
        sys.exit(1)

def menu_principal():
    clear()
    draw_header()
    print(f"\n  {YELLOW}1.{RESET} Sesión de Mercados (Conectar Billetera)")
    print(f"  {YELLOW}2.{RESET} Registrar Nueva Cuenta (Onboarding)")
    print(f"  {YELLOW}3.{RESET} Acerca de la Terminal Web3")
    print(f"  {YELLOW}0.{RESET} Desconectar")
    print(f"\n  " + "═" * 46)
    return input(f"  {BOLD}Seleccionar opción: {RESET}")

def menu_usuario(perfil):
    clear()
    draw_header()
    
    # Dashboard Header
    badge = f" {YELLOW}[ {perfil.nivel_usuario.upper()} ]{RESET}"
    print(f"\n  {WHITE}Billetera: {BOLD}{perfil.nombre}{RESET}{badge}")
    print(f"  {WHITE}Estado: {BOLD}Verificado{RESET} | RUT: {perfil.rut}")
    
    # Card de Balance Total
    total_clp = format_currency_list(perfil.billeteras)
    
    draw_box("Balance del Portafolio", [
        f"  Valor Estimado Total:",
        f"  {YELLOW}{BOLD}${total_clp:,.0f} CLP{RESET}",
        f"  Bono de Lealtad: {GREEN}${perfil.bono_acumulado:,.2f}{RESET}"
    ])
    
    print(f"\n  {YELLOW}1.{RESET} Transferir Activos")
    print(f"  {YELLOW}2.{RESET} Historial de Transacciones")
    print(f"  {YELLOW}3.{RESET} Gestionar Perfil")
    print(f"  {YELLOW}0.{RESET} Desconectar Billetera")
    print(f"\n  " + "═" * 46)
    return input(f"  {BOLD}Acción: {RESET}")

def menu_administrador(usuario_nombre):
    clear()
    draw_header()
    draw_box("CONSOLA DE ADMINISTRACIÓN", [
        f"  Administrador: {usuario_nombre}",
        f"  Nivel de Acceso: {RED}SUPERUSUARIO{RESET}"
    ], color=RED)
    
    print(f"\n  {RED}1.{RESET} Monitoreo Global de Usuarios")
    print(f"  {RED}2.{RESET} Configuración de Seguridad")
    print(f"  {RED}3.{RESET} Registro de Auditoría en Tiempo Real")
    print(f"  {RED}0.{RESET} Salir del Nodo Admin")
    print(f"\n  " + "═" * 46)
    return input(f"  {BOLD}Acción Admin: {RESET}")

def flujo_registro_ejecutivo(q):
    print("\n--- ENROLAMIENTO EJECUTIVO DE NUEVA CUENTA ---")
    print("Por favor, ingrese los datos del nuevo titular:")
    nombre = input("  Nombre Completo: ")
    rut = input("  RUT (Ej: 12.345.678-9): ")
    email = input("  Correo Electrónico: ")
    password = input("  Establezca una Contraseña Segura: ")
    
    print("\n--- SELECCIÓN DE DIVISAS INICIALES ---")
    monedas = q.get_monedas_disponibles()
    divisas_a_enrolar = []
    
    for m in monedas:
        op = input(f"  ¿Desea enrolar {m['currency_name']} ({m['currency_symbol']})? (s/n): ")
        if op.lower() == 's':
            try:
                saldo_ini = float(input(f"    Ingrese carga inicial para {m['currency_symbol']}: "))
                divisas_a_enrolar.append((m['currency_id'], saldo_ini))
            except ValueError:
                print("    [!] Saldo inválido, se enrolará con 0.0")
                divisas_a_enrolar.append((m['currency_id'], 0.0))
    
    success, msj = q.registrar_usuario(rut, nombre, email, password, 'CLIENTE', divisas_a_enrolar)
    if success:
        print(f"\n  ✔ {msj}")
    else:
        print(f"\n  ✘ Error: {msj}")
    input("\n  Presione Enter para continuar...")

def main():
    if not os.path.exists(DATABASE_PATH):
        setup_database()

    q = WalletQueries()

    while True:
        opcion = menu_principal()
        
        if opcion == "1":
            print("\n--- INICIO DE SESIÓN INTEGRADO ---")
            print("  (Si no conoce sus credenciales, consulte 'Cuentas Maestras' en README.md)")
            identifier = input("  Email, RUT o Nombre: ")
            password = input("  Contraseña: ")
            
            user_id = q.authenticate_user(identifier, password)
            
            if user_id:
                # Bucle de sesión de usuario
                while True:
                    perfil = q.get_perfil(user_id)
                    from src.models import Administrador
                    
                    if isinstance(perfil, Administrador):
                        sub_opcion = menu_administrador(perfil.nombre)
                        if sub_opcion == "1":
                            print("\n--- MONITOREO GLOBAL DE USUARIOS ---")
                            usuarios = q.get_lista_usuarios_admin()
                            if usuarios:
                                print(f"  {'ID':<4} | {'NOMBRE':<20} | {'NIVEL':<10} | {'SALDO CLP':>15} | {'BONO':>10}")
                                print("  " + "-" * 65)
                                for u in usuarios:
                                    print(f"  {u['user_id']:<4} | {u['nombre'][:20]:<20} | {u['nivel_usuario']:<10} | {u['saldo_total_clp']:>15,.2f} | {u['bono_acumulado']:>10,.2f}")
                            else:
                                print("  No hay usuarios registrados.")
                            input("\n  Presione Enter para continuar...")
                        elif sub_opcion == "2":
                            print("\n  [INFO] Panel de Gestión de Seguridad (Solo lectura en demo)")
                            print("  - Nivel de Encriptación: PBKDF2-SHA256")
                            print("  - Tiempos de Expiración: 30 min (Inactivo)")
                            input("\n  Presione Enter para continuar...")
                        elif sub_opcion == "3":
                            print("\n--- AUDITORÍA GLOBAL DE TRANSACCIONES ---")
                            auditoria = q.get_auditoria_global(20)
                            if auditoria:
                                for log in auditoria:
                                    print(f"  {log}")
                            else:
                                print("  No se registran movimientos globales.")
                            input("\n  Presione Enter para continuar...")
                        elif sub_opcion == "0":
                            print("\n  Cerrando sesión administrativa...")
                            break
                    else:
                        sub_opcion = menu_usuario(perfil)
                        if sub_opcion == "1":
                            print("\n--- REALIZAR TRANSFERENCIA MULTI-DIVISA ---")
                            print("  Divisas disponibles para transferir:")
                            validez = {}
                            for i, b in enumerate(perfil.billeteras, 1):
                                print(f"    {i}. {b.currency_name} (Saldo: {b.saldo:,.2f})")
                                validez[str(i)] = b.currency_id
                            
                            sel = input("\n  Seleccione moneda a enviar: ")
                            if sel in validez:
                                curr_id = validez[sel]
                                dest_id = input("  Email, RUT o Nombre del destinatario: ")
                                try:
                                    monto = float(input("  Monto a transferir: "))
                                    confirm = input(f"  ¿Confirmar envío? (s/n): ")
                                    if confirm.lower() == 's':
                                        exito, msj = q.transferir_fondos(user_id, dest_id, monto, curr_id)
                                        print(f"  {'✔' if exito else '✘'} {msj}")
                                    else:
                                        print("  Operación cancelada.")
                                except ValueError:
                                    print("  ✘ Error: Monto inválido.")
                            else:
                                print("  ✘ Opción de moneda no válida.")
                            input("\n  Presione Enter para continuar...")
                        elif sub_opcion == "2":
                            print("\n--- MI HISTORIAL PERSONAL ---")
                            historial = q.get_historial_personal(user_id)
                            if historial:
                                for h in historial:
                                    print(f"  {h}")
                            else:
                                print("  No registra transacciones aún.")
                            input("\n  Presione Enter para continuar...")
                        elif sub_opcion == "3":
                            print("\n--- ACTUALIZAR MIS DATOS ---")
                            nuevo_mail = input("  Ingrese su nuevo email: ")
                            if q.update_email_usuario(user_id, nuevo_mail):
                                print("  ✔ Datos actualizados exitosamente.")
                            else:
                                print("  ✘ Error al actualizar datos.")
                            input("\n  Presione Enter para continuar...")
                        elif sub_opcion == "0":
                            print("\n  Cerrando sesión de forma segura...")
                            break
            else:
                print("\n  ✘ Error: Credenciales incorrectas o usuario no activo.")
                input("\n  Presione Enter para reintentar...")
        
        elif opcion == "2":
            flujo_registro_ejecutivo(q)

        elif opcion == "3":
            print("\n--- ACERCA DE ALKE WALLET 2026 ---")
            print("  Billetera Digital Multi-Divisa con Arquitectura ACID.")
            print("  Soporte para: CLP, USD, EUR, BTC, ETH.")
            print("  Autor: Carlos Pizarro Layana.")
            input("\n  Presione Enter para volver...")
            
        elif opcion == "0":
            print("\n  Gracias por usar Alke Wallet Pro 2026. ¡Hasta pronto!")
            break
        else:
            print("\n  Opción no válida.")
            input("\n  Presione Enter...")

if __name__ == "__main__":
    main()