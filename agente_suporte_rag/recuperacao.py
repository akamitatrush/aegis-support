"""Recuperação (retrieval) com TF-IDF, só com a biblioteca padrão.

Não usa embeddings nem serviços externos: cada trecho e cada pergunta
viram um vetor TF-IDF e a similaridade de cosseno decide o que é
mais relevante. É simples, rápido e suficiente para uma base pequena
de suporte — e fácil de trocar depois por embeddings, sem mudar a
interface do agente (basta implementar ``recuperar``).
"""

from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass

from agente_suporte_rag.conhecimento import Trecho

# Palavras muito comuns em português que não ajudam a distinguir trechos.
STOPWORDS = {
    "a", "o", "e", "de", "do", "da", "dos", "das", "em", "um", "uma",
    "uns", "umas", "para", "com", "por", "que", "se", "os", "as", "ao",
    "aos", "no", "na", "nos", "nas", "é", "são", "ser", "estar", "como",
    "qual", "quais", "quando", "onde", "meu", "minha", "seu", "sua",
    "você", "eu", "ele", "ela", "eles", "elas", "isso", "isto", "esse",
    "essa", "este", "esta", "não", "sim", "mais", "muito", "também",
}


def tokenizar(texto: str) -> list[str]:
    """Minúsculas, só palavras, sem stopwords."""
    palavras = re.findall(r"\w+", texto.lower(), flags=re.UNICODE)
    return [palavra for palavra in palavras if palavra not in STOPWORDS]


@dataclass(frozen=True)
class TrechoRecuperado:
    """Um trecho com a sua pontuação de relevância (0 a 1)."""

    trecho: Trecho
    pontuacao: float


class Recuperador:
    """Índice TF-IDF construído sobre os trechos da base."""

    def __init__(self, trechos: list[Trecho]) -> None:
        self.trechos = trechos
        total = len(trechos) or 1
        # IDF: palavras raras valem mais do que palavras frequentes.
        df = Counter()
        for trecho in trechos:
            for palavra in set(tokenizar(trecho.texto)):
                df[palavra] += 1
        self._idf = {
            palavra: math.log(total / (1 + contagem)) + 1.0
            for palavra, contagem in df.items()
        }
        self._vetores = [self._vetorizar(trecho.texto) for trecho in trechos]

    def _vetorizar(self, texto: str) -> dict[str, float]:
        contagem = Counter(tokenizar(texto))
        return {
            palavra: (quantidade / len(contagem)) * self._idf.get(palavra, 1.0)
            for palavra, quantidade in contagem.items()
        }

    @staticmethod
    def _cosseno(a: dict[str, float], b: dict[str, float]) -> float:
        """Similaridade de cosseno entre dois vetores esparsos."""
        if not a or not b:
            return 0.0
        produto = sum(a.get(palavra, 0.0) * peso for palavra, peso in b.items())
        norma_a = math.sqrt(sum(peso**2 for peso in a.values()))
        norma_b = math.sqrt(sum(peso**2 for peso in b.values()))
        if norma_a == 0 or norma_b == 0:
            return 0.0
        return produto / (norma_a * norma_b)

    def recuperar(self, pergunta: str, top_k: int = 3) -> list[TrechoRecuperado]:
        """Devolve os ``top_k`` trechos mais parecidos com a pergunta."""
        if not self.trechos or not pergunta.strip():
            return []
        vetor_pergunta = self._vetorizar(pergunta)
        pontuados = [
            TrechoRecuperado(trecho=trecho, pontuacao=self._cosseno(vetor, vetor_pergunta))
            for trecho, vetor in zip(self.trechos, self._vetores)
        ]
        # Só entram trechos com alguma sobreposição real de palavras.
        relevantes = [item for item in pontuados if item.pontuacao > 0]
        relevantes.sort(key=lambda item: item.pontuacao, reverse=True)
        return relevantes[:top_k]
