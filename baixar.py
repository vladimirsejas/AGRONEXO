"""Atalho para rodar sem instalar o pacote: python baixar.py tudo"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from agronexo.__main__ import principal  # noqa: E402

if __name__ == "__main__":
    sys.exit(principal())
