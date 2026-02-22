# Alke Wallet Pro 2026 — Billetera Digital

![Estatus](https://img.shields.io/badge/Status-Activo-green)
![Versión](https://img.shields.io/badge/Versión-5.0.0-blue)
![Autor](https://img.shields.io/badge/Autor-Carlos_Pizarro_Layana-orange)

**Alke Wallet Pro 2026** es una aplicación de terminal (CLI) interactiva diseñada para la gestión segura y eficiente de finanzas personales. Implementada en Python con persistencia en SQLite, sigue principios de diseño robustos (ACID) y ofrece una experiencia de usuario premium con menús especializados y autenticación multicuenta.

## 🚀 Características Principales

- **Gestión Multi-Usuario**: Identificación automática de roles (Cliente vs. Administrador).
- **Acceso Flexible**: Inicio de sesión mediante Email o RUT.
- **Transacciones Seguras**: Transferencias entre usuarios con validación de saldo y atomicidad SQL.
- **Privacidad de Saldo**: Consulta de fondos con diseño centrado en la confidencialidad.
- **Historial Transaccional**: Registro detallado de ingresos y egresos por usuario.
- **Seguridad Criptográfica**: Hash de contraseñas robusto (PBKDF2-SHA256).

## 📂 Estructura del Proyecto

```text
ABP5/
├── main.py                # Punto de entrada de la aplicación
├── requirements.txt       # Dependencias del proyecto
├── alke_wallet.plantuml   # Diagrama de base de datos
├── scripts/               # Scripts SQL (Estructura y Datos)
│   ├── 01_create_database.sql
│   ├── 02_create_tables.sql
│   ├── 03_insert_data.sql
│   └── 04_queries.sql
├── src/                   # Lógica central del sistema
│   ├── models.py          # Clases de dominio (Cliente, Administrador)
│   ├── queries.py         # Capa de datos y lógica de negocio
│   ├── db_connection.py   # Gestión de conexión SQLite
│   ├── security.py        # Herramientas de encriptación
│   └── config.py          # Configuraciones globales
└── docs/                  # Documentación y diagramas ER
    └── diagrama_er.png
```

## 🛠️ Instalación y Uso

1. **Clonar el repositorio** y navegar a la carpeta raíz.
2. **Instalar dependencias**:
   ```bash
   pip install -r requirements.txt
   ```
3. **Ejecutar la aplicación**:
   ```bash
   python main.py
   ```
   *Nota: La base de datos se inicializa automáticamente en la primera ejecución.*

## 🚀 Cuentas Maestras y Acceso Demo

> [!IMPORTANT]
> Estas cuentas están pre-configuradas para pruebas inmediatas del sistema. Puede usar cualquiera de los siguientes identificadores:

| Usuario | Identificador (Email o RUT) | Contraseña | Rol / Permisos |
| :--- | :--- | :--- | :--- |
| **Admin Alke** | `admin@email.com` / `11.111.111-1` | `admin2026` | **Administrador** (Control Total) |
| **Carlos Pizarro** | `carlos@email.com` / `12.345.678-9` | `segura2026` | **Cliente** (Gestión Personal) |
| **Ana Gómez** | `ana@email.com` / `9.876.543-2` | `clave1234` | **Cliente** (Gestión Personal) |

---
*Desarrollado como parte del proyecto ABP5. Autor: Carlos Pizarro Layana (2026).*
