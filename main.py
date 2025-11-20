"""
Computador 2.0 - Emulador
Archivo principal de ejecución
"""

import sys
from pathlib import Path

# Agregar directorio al path
sys.path.insert(0, str(Path(__file__).parent))

from src.views.interfaz import main

if __name__ == "__main__":
    main()
