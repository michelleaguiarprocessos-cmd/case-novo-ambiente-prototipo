"""Ponto de entrada do protótipo.

Exemplos:
    python main.py --exemplo
    AI_API_KEY=... AI_MODEL=... python main.py --pdf tabela.pdf
"""

from __future__ import annotations

import argparse
import os
from pathlib import Path

from src.gerador_planilha import gerar_planilha
from src.leitor_pdf import LeitorExemplo, LeitorIAVisao
from src.organizador import organizar
from src.regras import aplicar_regras, resumir


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Lê tabela de preços em PDF e gera planilha com exceções."
    )
    parser.add_argument("--pdf", help="Caminho do PDF da tabela de preços")
    parser.add_argument(
        "--exemplo",
        action="store_true",
        help="Usa os dados já extraídos do PDF fictício do case",
    )
    parser.add_argument(
        "--saida",
        default="exemplos/planilha-precos-extraidos.xlsx",
        help="Caminho da planilha gerada",
    )
    args = parser.parse_args()

    if args.exemplo or not os.getenv("AI_API_KEY"):
        if not args.exemplo:
            print(
                "AI_API_KEY não definida. Usando os dados do PDF de exemplo "
                "como fallback."
            )
        itens = LeitorExemplo().ler(args.pdf)
    else:
        if not args.pdf:
            parser.error("Informe --pdf para leitura pela API de IA.")
        itens = LeitorIAVisao().ler(args.pdf)

    itens = aplicar_regras(organizar(itens))
    caminho = gerar_planilha(itens, Path(args.saida))
    resumo = resumir(itens)
    print(
        f"Planilha gerada em {caminho}: {resumo['total']} linhas, "
        f"{resumo['ok']} passaram nas conferências e "
        f"{resumo['conferir']} para conferência humana."
    )


if __name__ == "__main__":
    main()
