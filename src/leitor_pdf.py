"""Leitura do PDF.

Há duas formas de uso:

1. ``LeitorExemplo``: usa os dados já extraídos do PDF fictício do case.
   É o fallback para rodar a demonstração sem chave de API.
2. ``LeitorIAVisao``: renderiza cada página como imagem e envia para uma
   API de IA com visão compatível com o formato de chat completions.
   A chave e o modelo vêm de variáveis de ambiente, nunca do código.

A leitura do PDF de exemplo foi assistida por IA durante a construção do
case, incluindo a página escaneada. Este módulo deixa a entrada da API
pronta para plugar, mas não finge que o fallback é leitura automática.
"""

from __future__ import annotations

import base64
import json
import os
import urllib.request
from pathlib import Path
from typing import Protocol

from .dados_exemplo import ITENS_EXEMPLO
from .modelos import ItemPreco


class LeitorPDF(Protocol):
    def ler(self, caminho_pdf: str | Path | None = None) -> list[ItemPreco]:
        """Retorna os itens lidos do PDF."""
        ...


class LeitorExemplo:
    """Fallback com os dados extraídos do PDF fictício de exemplo."""

    def ler(self, caminho_pdf: str | Path | None = None) -> list[ItemPreco]:
        return [ItemPreco(**item) for item in ITENS_EXEMPLO]


PROMPT_LEITURA = """
Leia esta página de uma tabela de preços de fornecedor.
Retorne somente JSON válido, neste formato:
{"itens": [{"codigo": "...", "produto": "...", "variacao": "...",
"preco": 1234.56, "pagina": 1, "observacao": "..."}]}
Regras:
- Uma linha para cada combinação de produto, variação e preço.
- Se não houver preço, use null e explique em observacao.
- Registre correções, promoções com prazo, saída de linha e item sob
  consulta em observacao.
- Não invente preço nem corrija valor suspeito; registre a observação.
""".strip()


class LeitorIAVisao:
    """Leitor plugável para uma API de IA com visão.

    Variáveis de ambiente:
    - AI_API_KEY: chave da API (obrigatória para este leitor)
    - AI_MODEL: nome do modelo com visão
    - AI_API_URL: endpoint compatível com chat completions (opcional)
    """

    def __init__(
        self,
        api_key: str | None = None,
        modelo: str | None = None,
        api_url: str | None = None,
    ) -> None:
        self.api_key = api_key or os.getenv("AI_API_KEY", "")
        self.modelo = modelo or os.getenv("AI_MODEL", "")
        self.api_url = api_url or os.getenv(
            "AI_API_URL", "https://api.openai.com/v1/chat/completions"
        )

    def ler(self, caminho_pdf: str | Path | None = None) -> list[ItemPreco]:
        if not self.api_key or not self.modelo:
            raise RuntimeError(
                "Defina AI_API_KEY e AI_MODEL para usar a leitura por API, "
                "ou rode com --exemplo para usar os dados do case."
            )
        if caminho_pdf is None:
            raise ValueError("Informe o caminho do PDF para leitura por API.")

        itens: list[ItemPreco] = []
        for numero_pagina, imagem_png in self._renderizar_paginas(caminho_pdf):
            resposta = self._chamar_api(imagem_png)
            for item in resposta.get("itens", []):
                item.setdefault("pagina", numero_pagina)
                itens.append(ItemPreco(**item))
        return itens

    @staticmethod
    def _renderizar_paginas(caminho_pdf: str | Path):
        try:
            import fitz  # PyMuPDF
        except ImportError as exc:
            raise RuntimeError(
                "Instale as dependências com: pip install -r requirements.txt"
            ) from exc

        documento = fitz.open(caminho_pdf)
        for indice, pagina in enumerate(documento, start=1):
            pixmap = pagina.get_pixmap(dpi=170)
            yield indice, pixmap.tobytes("png")

    def _chamar_api(self, imagem_png: bytes) -> dict:
        imagem_b64 = base64.b64encode(imagem_png).decode("ascii")
        corpo = {
            "model": self.modelo,
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": PROMPT_LEITURA},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/png;base64,{imagem_b64}"
                            },
                        },
                    ],
                }
            ],
            "response_format": {"type": "json_object"},
        }
        requisicao = urllib.request.Request(
            self.api_url,
            data=json.dumps(corpo).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        with urllib.request.urlopen(requisicao, timeout=120) as resposta:
            dados = json.loads(resposta.read().decode("utf-8"))
        conteudo = dados["choices"][0]["message"]["content"]
        return json.loads(conteudo)
