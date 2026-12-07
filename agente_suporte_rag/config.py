"""Configuração do agente, lida de variáveis de ambiente e de ``.env``.

Nenhum segredo é colocado no código. A chave da API do LLM, quando
existir, vem de ``LLM_API_KEY`` (ou de um ficheiro ``.env`` local,
que nunca deve ser enviado ao Git — ver ``.gitignore``).
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Configuracao:
    """Todas as opções do agente, com valores padrão seguros."""

    # Chave da API do LLM. Sem ela, o agente usa o modo local.
    llm_api_key: str | None = None
    # URL base da API (compatível com OpenAI). Permite trocar de
    # provedor — OpenAI, Azure, Groq, OpenRouter etc. — sem mudar código.
    llm_base_url: str = "https://api.openai.com/v1"
    # Modelo usado quando há chave. O padrão é um modelo leve e barato.
    llm_modelo: str = "gpt-4o-mini"
    # Quantos trechos da base entram no contexto da resposta.
    top_k: int = 3
    # Pasta com os documentos Markdown da base de conhecimento.
    pasta_docs: Path = Path("docs")
    # Temperatura da geração (0 = mais fiel aos trechos, 1 = mais livre).
    temperatura: float = 0.0


def _carregar_dotenv(caminho: Path) -> None:
    """Lê um ficheiro ``.env`` simples (``CHAVE=valor``) sem dependências.

    Só preenche variáveis que ainda não existem no ambiente, para o
    ambiente continuar a ter prioridade sobre o ficheiro.
    """
    if not caminho.is_file():
        return
    for linha in caminho.read_text(encoding="utf-8").splitlines():
        linha = linha.strip()
        if not linha or linha.startswith("#") or "=" not in linha:
            continue
        chave, _, valor = linha.partition("=")
        chave = chave.strip()
        valor = valor.strip().strip('"').strip("'")
        os.environ.setdefault(chave, valor)


def carregar_configuracao(pasta_docs: str | Path | None = None) -> Configuracao:
    """Monta a configuração a partir do ambiente (e de ``.env``, se existir)."""
    _carregar_dotenv(Path(".env"))

    chave = os.environ.get("LLM_API_KEY") or None
    return Configuracao(
        llm_api_key=chave,
        llm_base_url=os.environ.get("LLM_BASE_URL", "https://api.openai.com/v1"),
        llm_modelo=os.environ.get("LLM_MODELO", "gpt-4o-mini"),
        top_k=int(os.environ.get("TOP_K", "3")),
        pasta_docs=Path(pasta_docs) if pasta_docs else Path("docs"),
        temperatura=float(os.environ.get("LLM_TEMPERATURA", "0.0")),
    )
