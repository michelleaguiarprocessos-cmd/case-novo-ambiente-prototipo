"""Regras fixas de conferência.

A IA lê. A regra confere. A pessoa decide só a exceção.
Nenhuma regra inventa ou corrige preço: ela apenas marca para conferência.
"""

from __future__ import annotations

import re
from collections import defaultdict

from .modelos import ItemPreco

GRADES = ["Grade 1", "Grade 2", "Grade 3", "Grade 4", "Couro"]

PALAVRAS_CONFERENCIA = (
    "correção",
    "promoção",
    "sai de linha",
    "sob consulta",
    "indisponível",
)


def _marcar(item: ItemPreco, motivo: str) -> None:
    item.status = "conferir"
    item.motivo = motivo


def _conferir_sem_preco_e_observacoes(itens: list[ItemPreco]) -> None:
    for item in itens:
        observacao = item.observacao.lower()
        if item.preco is None:
            _marcar(item, item.observacao or "Sem preço no PDF")
        elif any(palavra in observacao for palavra in PALAVRAS_CONFERENCIA):
            _marcar(item, item.observacao)


def _conferir_ordem_das_grades(itens: list[ItemPreco]) -> None:
    """Preço de grade superior menor que o da anterior é exceção."""
    grupos: dict[tuple[str, str], list[ItemPreco]] = defaultdict(list)
    for item in itens:
        for grade in GRADES:
            if item.variacao.endswith(grade):
                base = item.variacao[: -len(grade)].strip(" ·")
                grupos[(item.codigo, base)].append(item)
                break

    for grupo in grupos.values():
        ordenado = sorted(
            grupo,
            key=lambda item: next(
                indice
                for indice, grade in enumerate(GRADES)
                if item.variacao.endswith(grade)
            ),
        )
        preco_anterior: float | None = None
        grade_anterior = ""
        for item in ordenado:
            grade = next(g for g in GRADES if item.variacao.endswith(g))
            if (
                item.preco is not None
                and preco_anterior is not None
                and item.preco < preco_anterior
                and item.status == "ok"
            ):
                _marcar(
                    item,
                    f"Preço fora da faixa: {grade} menor que {grade_anterior}, "
                    "provável dígito faltando no PDF",
                )
            if item.preco is not None:
                preco_anterior = item.preco
                grade_anterior = grade


def aplicar_regras(itens: list[ItemPreco]) -> list[ItemPreco]:
    _conferir_sem_preco_e_observacoes(itens)
    _conferir_ordem_das_grades(itens)
    for item in itens:
        if item.status == "ok" and item.observacao:
            item.motivo = item.observacao
    return itens


def resumir(itens: list[ItemPreco]) -> dict[str, int]:
    conferir = sum(1 for item in itens if item.status == "conferir")
    return {
        "total": len(itens),
        "ok": len(itens) - conferir,
        "conferir": conferir,
    }
