import os
from pathlib import Path

# Ruta base del proyecto (directorio donde está main.py)
BASE_DIR = Path(__file__).resolve().parent.parent

# Ruta de la base de datos SQLite
DATABASE_PATH = BASE_DIR / "alkewallet.db"

# Nivel de logging
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
