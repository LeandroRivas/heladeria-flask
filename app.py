"""Punto de entrada para iniciar la heladería desde la raíz."""

import sys
from pathlib import Path

# Mantiene las importaciones y los recursos del proyecto dentro de src.
SRC = Path(__file__).resolve().parent / "src"
sys.path.insert(0, str(SRC))

from src.app import app

if __name__ == "__main__":
    app.run()
