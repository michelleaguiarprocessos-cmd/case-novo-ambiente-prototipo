"""Organização dos itens lidos, antes da conferência por regras."""

from __future__ import annotations

import re

from .modelos import ItemPreco


def _limpar_texto(valor: str) -> str:
    return re.sub(r"\s+", " ", str(valor or "")).strip()


def _converter_preco(valor) -> float | None:
    if valor is None or valor == "":
        return None
    if isinstance(valor, (int, float)):
        return float(valor)
    texto = str(valor).replace("R$", "").strip()
    if "," in texto:
        texto = texto.replace(".", "").replace(",", ".")
    try:
        return float(texto)
    except ValueError:
        return None


def organizar(itens: list[ItemPreco]) -> list[ItemPreco]:
    """Limpa textos, converte preços e remove duplicidades exatas."""
    organizados: list[ItemPreco] = []
    vistos: set[tuple] = set()

    for item in itens:
        item.codigo = _limpar_texto(item.codigo).upper()
        item.produto = _limpar_texto(item.produto)
        item.variacao = _limpar_texto(item.variacao)
        item.preco = _converter_preco(item.preco)
        item.observacao = _limpar_texto(item.observacao)
        item.status = "ok"
        item.motivo = ""

        chave = (item.codigo, item.produto, item.variacao, item.preco, item.pagina)
        if chave in vistos:
            continue
        vistos.add(chave)
        organizados.append(item)

    return organizados
