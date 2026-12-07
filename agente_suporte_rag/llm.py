"""Clientes de LLM: um local (sem custo) e um via API compatível com OpenAI.

A ideia é separar *o que* o agente quer dizer (os trechos recuperados)
de *como* a resposta é redigida. Trocar de provedor — OpenAI, Azure,
Groq, OpenRouter, Ollama local etc. — é só mudar ``LLM_BASE_URL``,
``LLM_MODELO`` e ``LLM_API_KEY`` no ``.env``; o resto do código não muda.
"""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from dataclasses import dataclass

from agente_suporte_rag.config import Configuracao
from agente_suporte_rag.recuperacao import TrechoRecuperado

PROMPT_SISTEMA = (
    "Você é um agente de suporte. Responda apenas com base nos trechos "
    "da base de conhecimento abaixo. Se a resposta não estiver nos trechos, "
    "diga que não encontrou essa informação. Seja direto e cite as fontes "
    "no fim, no formato [fonte: nome-do-ficheiro]."
)


def _formatar_contexto(trechos: list[TrechoRecuperado]) -> str:
    """Monta o contexto que vai para o LLM, com a fonte de cada trecho."""
    partes = []
    for item in trechos:
        partes.append(f"[fonte: {item.trecho.fonte}]\n{item.trecho.texto}")
    return "\n\n".join(partes)


class ClienteLLMLocal:
    """Resposta extrativa: devolve os trechos, sem chamar nenhum LLM.

    É o modo padrão (sem chave). Serve para demonstração, testes e
    avaliação offline — e garante que a resposta nunca inventa factos
    fora da base, porque é feita só com texto da própria base.
    """

    def gerar_resposta(self, pergunta: str, trechos: list[TrechoRecuperado]) -> str:
        linhas = ["Com base na nossa base de conhecimento:"]
        for item in trechos:
            linhas.append("")
            linhas.append(item.trecho.texto.strip())
        fontes = sorted({item.trecho.fonte for item in trechos})
        linhas.append("")
        linhas.append("Fontes: " + ", ".join(f"[{fonte}]" for fonte in fontes))
        return "\n".join(linhas)


@dataclass
class ClienteLLMAPI:
    """Cliente HTTP mínimo para APIs compatíveis com OpenAI.

    Usa só a biblioteca padrão (``urllib``), por isso não precisa de
    instalar o SDK de nenhum provedor. A chave vem da configuração,
    nunca do código.
    """

    config: Configuracao

    def gerar_resposta(self, pergunta: str, trechos: list[TrechoRecuperado]) -> str:
        corpo = {
            "model": self.config.llm_modelo,
            "temperature": self.config.temperatura,
            "messages": [
                {"role": "system", "content": PROMPT_SISTEMA},
                {
                    "role": "user",
                    "content": (
                        f"Pergunta: {pergunta}\n\n"
                        f"Trechos da base de conhecimento:\n{_formatar_contexto(trechos)}"
                    ),
                },
            ],
        }
        requisicao = urllib.request.Request(
            f"{self.config.llm_base_url.rstrip('/')}/chat/completions",
            data=json.dumps(corpo).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.config.llm_api_key}",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(requisicao, timeout=30) as resposta:
                dados = json.loads(resposta.read().decode("utf-8"))
            return dados["choices"][0]["message"]["content"].strip()
        except urllib.error.HTTPError as erro:
            detalhe = erro.read().decode("utf-8", errors="ignore")
            raise RuntimeError(
                f"A API do LLM devolveu {erro.code}: {detalhe[:300]}"
            ) from erro


def criar_cliente_llm(config: Configuracao):
    """Escolhe o cliente: API quando há chave, local quando não há."""
    if config.llm_api_key:
        return ClienteLLMAPI(config)
    return ClienteLLMLocal()
