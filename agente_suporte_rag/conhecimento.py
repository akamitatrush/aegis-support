"""Carregamento da base de conhecimento.

Cada ficheiro ``.md`` da pasta ``docs/`` vira um documento. O título é
a primeira linha que começa com ``#``; se não houver, usa-se o nome
do ficheiro. Os documentos são depois divididos em trechos por
parágrafos, para a recuperação devolver só a parte relevante.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Documento:
    """Um documento da base de conhecimento."""

    titulo: str
    fonte: str  # nome do ficheiro, usado como citação
    texto: str


@dataclass(frozen=True)
class Trecho:
    """Um parágrafo de um documento, com a sua origem."""

    documento: Documento
    texto: str

    @property
    def fonte(self) -> str:
        return self.documento.fonte


def _extrair_titulo(texto: str, nome_ficheiro: str) -> str:
    for linha in texto.splitlines():
        linha = linha.strip()
        if linha.startswith("#"):
            return linha.lstrip("#").strip()
    return nome_ficheiro


def carregar_documentos(pasta: str | Path) -> list[Documento]:
    """Lê todos os ``.md`` de uma pasta, ordenados pelo nome."""
    pasta = Path(pasta)
    documentos: list[Documento] = []
    if not pasta.is_dir():
        return documentos
    for caminho in sorted(pasta.glob("*.md")):
        texto = caminho.read_text(encoding="utf-8")
        documentos.append(
            Documento(
                titulo=_extrair_titulo(texto, caminho.name),
                fonte=caminho.name,
                texto=texto,
            )
        )
    return documentos


def dividir_em_trechos(documentos: list[Documento]) -> list[Trecho]:
    """Divide cada documento em trechos (parágrafos não vazios)."""
    trechos: list[Trecho] = []
    for documento in documentos:
        for paragrafo in documento.texto.split("\n\n"):
            paragrafo = paragrafo.strip()
            # Ignora títulos isolados e parágrafos muito curtos.
            if len(paragrafo) < 20 or paragrafo.startswith("#"):
                continue
            trechos.append(Trecho(documento=documento, texto=paragrafo))
    return trechos
