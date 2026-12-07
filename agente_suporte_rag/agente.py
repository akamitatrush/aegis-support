"""O agente de suporte: recuperar -> responder -> citar fontes."""

from __future__ import annotations

from dataclasses import dataclass, field

from agente_suporte_rag.conhecimento import carregar_documentos, dividir_em_trechos
from agente_suporte_rag.config import Configuracao
from agente_suporte_rag.llm import criar_cliente_llm
from agente_suporte_rag.recuperacao import Recuperador


@dataclass(frozen=True)
class Resposta:
    """A resposta do agente, com as fontes que a sustentam."""

    pergunta: str
    texto: str
    fontes: list[str] = field(default_factory=list)
    usou_llm: bool = False
    # Melhor pontuação de recuperação (0 a 1). Baixa = resposta fraca.
    pontuacao: float = 0.0


class AgenteSuporte:
    """Orquestra recuperação e geração de resposta."""

    def __init__(self, config: Configuracao) -> None:
        self.config = config
        documentos = carregar_documentos(config.pasta_docs)
        self.recuperador = Recuperador(dividir_em_trechos(documentos))
        self.cliente = criar_cliente_llm(config)

    def responder(self, pergunta: str) -> Resposta:
        """Responde uma pergunta, sempre com citações quando houver base."""
        pergunta = pergunta.strip()
        if not pergunta:
            return Resposta(pergunta=pergunta, texto="Faça uma pergunta, por favor.")

        trechos = self.recuperador.recuperar(pergunta, top_k=self.config.top_k)
        if not trechos:
            return Resposta(
                pergunta=pergunta,
                texto=(
                    "Não encontrei essa informação na base de conhecimento. "
                    "Tente reformular a pergunta ou fale com o suporte humano."
                ),
            )

        texto = self.cliente.gerar_resposta(pergunta, trechos)
        fontes = sorted({item.trecho.fonte for item in trechos})
        return Resposta(
            pergunta=pergunta,
            texto=texto,
            fontes=fontes,
            usou_llm=self.config.llm_api_key is not None,
            pontuacao=trechos[0].pontuacao,
        )
