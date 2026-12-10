"""Põe no caminho de importação as ferramentas que já existem (submódulos em vendor/).

Não se copia código: cada ferramenta continua no seu repositório, presa a um commit.
Atualizar uma ferramenta = `git submodule update --remote vendor/<nome>` + correr os testes.
"""
from __future__ import annotations

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
VENDOR = RAIZ / "vendor"

for nome in ("faturas-ia", "trataki-mcp"):
    caminho = VENDOR / nome
    if not caminho.is_dir() or not any(caminho.iterdir()):
        raise ImportError(
            f"Falta o submódulo vendor/{nome}. Corre: git submodule update --init --recursive")
    if str(caminho) not in sys.path:
        sys.path.insert(0, str(caminho))
