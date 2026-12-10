"""contabil-ia: ferramentas de IA para gabinetes de contabilidade pequenos.

Junta ferramentas que já existem (faturas-ia, trataki-mcp, carreira-rag) à volta de uma
ficha por cliente do gabinete. Regra de base: a IA lê e prepara; uma pessoa aprova.
"""
from . import _vendor  # noqa: F401  (tem de vir antes de qualquer import das ferramentas)

__all__ = ["clientes", "faturas", "portais", "ferramentas"]
