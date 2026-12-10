"""Coisas comuns aos testes. Todos os NIF são fictícios, gerados aqui."""
from __future__ import annotations

import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import contabil  # noqa: F401  (prepara o caminho para as ferramentas em vendor/)
from diane.tools import modulos as trataki_modulos

from contabil.clientes import Registo


def nif_ficticio(oito_digitos: str) -> str:
    """Acrescenta o dígito de controlo (módulo 11) a 8 dígitos."""
    soma = sum(int(d) * (9 - i) for i, d in enumerate(oito_digitos))
    resto = soma % 11
    return oito_digitos + str(0 if resto < 2 else 11 - resto)


NIF_A = nif_ficticio("50000001")
NIF_B = nif_ficticio("50000002")
NIF_FORNECEDOR = nif_ficticio("50999999")


def fatura(cliente_nif: str | None, numero="FT 2026/1", data="2026-11-15") -> dict:
    return {
        "supplier_name": "Papelaria Exemplo, Lda", "supplier_nif": NIF_FORNECEDOR,
        "supplier_postcode": "2500-100", "customer_name": "Cliente", "customer_nif": cliente_nif,
        "invoice_number": numero, "invoice_date": data, "atcud": "ABCD1234-1",
        "lines": [{"description": "Papel", "quantity": "2", "unit_price": "10.00",
                   "vat_rate": "23", "line_total": "20.00"},
                  {"description": "Livro", "quantity": "1", "unit_price": "10.00",
                   "vat_rate": "6", "line_total": "10.00"}],
        "net_total": "30.00", "vat_total": "5.20", "total": "35.20",
    }


class ComPastaTemporaria(unittest.TestCase):
    """Cada teste tem a sua pasta de dados e o seu ficheiro de módulos do trataki."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.registo = Registo(self.tmp / "dados")
        trataki_dir = self.tmp / "trataki"
        trataki_dir.mkdir()
        patcher = mock.patch.object(trataki_modulos, "_data_dir", lambda: trataki_dir)
        patcher.start()
        self.addCleanup(patcher.stop)
