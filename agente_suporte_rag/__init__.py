"""Agente de suporte com RAG.

Responde perguntas a partir de uma base de conhecimento em Markdown,
sempre citando as fontes usadas. Funciona em dois modos:

- Local (sem chave de API): resposta extrativa, montada com os trechos
  mais relevantes da base. Não chama nenhum serviço externo.
- Com LLM: usa uma API compatível com OpenAI (GPT, Claude via
  gateway compatível, Gemini, Grok etc.) para redigir a resposta
  a partir dos mesmos trechos recuperados.

A chave nunca é colocada no código: ela vem de variável de ambiente
(ver ``.env.example``).
"""

from agente_suporte_rag.agente import AgenteSuporte, Resposta
from agente_suporte_rag.config import Configuracao, carregar_configuracao

__all__ = ["AgenteSuporte", "Configuracao", "Resposta", "carregar_configuracao"]
__version__ = "0.1.0"
