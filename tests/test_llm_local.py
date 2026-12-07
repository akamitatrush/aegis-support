"""Testes do cliente local (sem API): a resposta só usa a base."""

from agente_suporte_rag.conhecimento import Documento, Trecho
from agente_suporte_rag.llm import ClienteLLMLocal
from agente_suporte_rag.recuperacao import TrechoRecuperado


def test_cliente_local_cita_a_fonte():
    documento = Documento(titulo="Teste", fonte="teste.md", texto="Texto.")
    trecho = Trecho(documento=documento, texto="O reembolso leva 10 dias úteis.")
    resposta = ClienteLLMLocal().gerar_resposta(
        "Quanto tempo leva o reembolso?",
        [TrechoRecuperado(trecho=trecho, pontuacao=0.9)],
    )
    assert "10 dias úteis" in resposta
    assert "[teste.md]" in resposta
