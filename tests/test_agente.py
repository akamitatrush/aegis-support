"""Testes do agente (ponta a ponta, em modo local, sem LLM)."""

from agente_suporte_rag.agente import AgenteSuporte
from agente_suporte_rag.config import Configuracao


def _agente(tmp_path):
    pasta = tmp_path / "docs"
    pasta.mkdir()
    (pasta / "devolucao.md").write_text(
        "# Devolução\n\nDevolução em até 30 dias após a entrega.\n",
        encoding="utf-8",
    )
    return AgenteSuporte(Configuracao(pasta_docs=pasta))


def test_resposta_traz_facto_e_fonte(tmp_path):
    agente = _agente(tmp_path)
    resposta = agente.responder("Em quantos dias posso devolver?")
    assert "30 dias" in resposta.texto
    assert resposta.fontes == ["devolucao.md"]
    assert resposta.usou_llm is False


def test_pergunta_fora_da_base_avisa_que_nao_encontrou(tmp_path):
    agente = _agente(tmp_path)
    resposta = agente.responder("Qual é a capital da França?")
    assert "Não encontrei" in resposta.texto
    assert resposta.fontes == []


def test_pergunta_vazia_pede_uma_pergunta(tmp_path):
    agente = _agente(tmp_path)
    resposta = agente.responder("   ")
    assert "pergunta" in resposta.texto.lower()
