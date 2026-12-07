"""Testes da configuração (variáveis de ambiente)."""

import os

from agente_suporte_rag.config import carregar_configuracao


def test_padrao_e_modo_local_sem_chave(monkeypatch):
    monkeypatch.delenv("LLM_API_KEY", raising=False)
    config = carregar_configuracao()
    assert config.llm_api_key is None
    assert config.top_k == 3


def test_chave_e_modelo_vem_do_ambiente(monkeypatch):
    monkeypatch.setenv("LLM_API_KEY", "chave-de-teste")
    monkeypatch.setenv("LLM_MODELO", "gpt-4o")
    monkeypatch.setenv("TOP_K", "5")
    config = carregar_configuracao()
    assert config.llm_api_key == "chave-de-teste"
    assert config.llm_modelo == "gpt-4o"
    assert config.top_k == 5


def test_dotenv_e_lido_quando_existe(monkeypatch, tmp_path):
    # O .env só é lido na pasta atual; usa monkeypatch.chdir para isolar.
    monkeypatch.delenv("LLM_API_KEY", raising=False)
    monkeypatch.chdir(tmp_path)
    (tmp_path / ".env").write_text("LLM_API_KEY=chave-do-env\n", encoding="utf-8")
    config = carregar_configuracao()
    assert config.llm_api_key == "chave-do-env"
    # Limpa para não vazar para outros testes.
    os.environ.pop("LLM_API_KEY", None)
