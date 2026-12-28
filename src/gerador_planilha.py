"""Geração da planilha final em Excel."""

from __future__ import annotations

from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from .modelos import ItemPreco
from .regras import resumir

CABECALHOS = [
    "Código",
    "Produto",
    "Variação",
    "Preço (R$)",
    "Página de origem",
    "Status",
    "Motivo da conferência",
]


def gerar_planilha(itens: list[ItemPreco], caminho_saida: str | Path) -> Path:
    caminho_saida = Path(caminho_saida)
    caminho_saida.parent.mkdir(parents=True, exist_ok=True)

    wb = Workbook()
    ws = wb.active
    ws.title = "Preços extraídos"
    ws.append(CABECALHOS)

    preenchimento_cabecalho = PatternFill("solid", fgColor="0F3443")
    fonte_cabecalho = Font(color="FFFFFF", bold=True)
    for celula in ws[1]:
        celula.fill = preenchimento_cabecalho
        celula.font = fonte_cabecalho
        celula.alignment = Alignment(horizontal="center", vertical="center")

    preenchimento_excecao = PatternFill("solid", fgColor="FBE3D5")
    for item in itens:
        ws.append(
            [
                item.codigo,
                item.produto,
                item.variacao,
                item.preco,
                item.pagina,
                item.status,
                item.motivo,
            ]
        )
        linha = ws.max_row
        ws.cell(linha, 4).number_format = "R$ #,##0.00"
        if item.status == "conferir":
            for coluna in range(1, 8):
                ws.cell(linha, coluna).fill = preenchimento_excecao

    for indice, largura in enumerate([12, 28, 52, 15, 16, 12, 62], start=1):
        ws.column_dimensions[get_column_letter(indice)].width = largura
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.print_title_rows = "1:1"

    resumo = resumir(itens)
    aba_resumo = wb.create_sheet("Resumo e conferência")
    informacoes = [
        ["Case Novo Ambiente, protótipo de extração", ""],
        [
            "Fonte",
            "Tabela de preços nº 27, Oficina Modelo Móveis, vigência "
            "04/01/2027, 5 páginas",
        ],
        ["Linhas produto/variação/preço", resumo["total"]],
        ["Linhas que passaram nas conferências", resumo["ok"]],
        ["Linhas para conferência humana", resumo["conferir"]],
        [
            "Regra",
            "Humano confere só exceções: preço fora da faixa, sob consulta, "
            "grade indisponível, correção, promoção com prazo e saída de linha",
        ],
        [
            "Condições da tabela",
            "Preços sem IPI de 5%, entrega Rio de Janeiro, produção 45 dias "
            "úteis, 30% de sinal, desconto à vista 3%, tecido do cliente "
            "Grade 1 mais 8%",
        ],
    ]
    for linha in informacoes:
        aba_resumo.append(linha)
    aba_resumo.column_dimensions["A"].width = 42
    aba_resumo.column_dimensions["B"].width = 110
    for linha in aba_resumo.iter_rows(
        min_row=1, max_row=len(informacoes), max_col=2
    ):
        linha[0].font = Font(bold=True)
        for celula in linha:
            celula.alignment = Alignment(vertical="center", wrap_text=True)

    wb.save(caminho_saida)
    return caminho_saida
