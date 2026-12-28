"""Modelo de dados compartilhado pelas etapas do protótipo."""

from dataclasses import dataclass


@dataclass
class ItemPreco:
    codigo: str
    produto: str
    variacao: str
    preco: float | None
    pagina: int
    observacao: str = ""
    status: str = "ok"
    motivo: str = ""
