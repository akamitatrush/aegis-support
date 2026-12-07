"""Testes da recuperação (TF-IDF)."""

from agente_suporte_rag.conhecimento import carregar_documentos, dividir_em_trechos
from agente_suporte_rag.recuperacao import Recuperador


def _recuperador(tmp_path):
    """Cria um recuperador pequeno, só para os testes."""
    pasta = tmp_path / "docs"
    pasta.mkdir()
    (pasta / "a.md").write_text(
        "# Devoluções\n\nDevolução em até 30 dias após a entrega.\n",
        encoding="utf-8",
    )
    (pasta / "b.md").write_text(
        "# Horários\n\nO suporte atende de segunda a sexta, das 8h às 18h.\n",
        encoding="utf-8",
    )
    return Recuperador(dividir_em_trechos(carregar_documentos(pasta)))


def test_recupera_documento_certo(tmp_path):
    recuperador = _recuperador(tmp_path)
    resultados = recuperador.recuperar("quantos dias para devolver?")
    assert resultados
    assert resultados[0].trecho.fonte == "a.md"
    assert resultados[0].pontuacao > 0


def test_respeita_top_k(tmp_path):
    recuperador = _recuperador(tmp_path)
    assert len(recuperador.recuperar("suporte devolução dias", top_k=1)) == 1


def test_pergunta_sem_relacao_nao_devolve_nada(tmp_path):
    recuperador = _recuperador(tmp_path)
    assert recuperador.recuperar("receita de bolo de chocolate") == []


def test_pergunta_vazia_nao_devolve_nada(tmp_path):
    recuperador = _recuperador(tmp_path)
    assert recuperador.recuperar("   ") == []
