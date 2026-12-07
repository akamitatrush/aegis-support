"""Interface de linha de comando do agente.

Uso:
    python -m agente_suporte_rag.cli "Qual é o horário de suporte?"
    python -m agente_suporte_rag.cli          # modo interativo
"""

from __future__ import annotations

import argparse
import sys

from agente_suporte_rag.agente import AgenteSuporte
from agente_suporte_rag.config import carregar_configuracao


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Agente de suporte com RAG")
    parser.add_argument("pergunta", nargs="?", help="Pergunta a responder")
    parser.add_argument("--pasta-docs", default="docs", help="Pasta da base de conhecimento")
    parser.add_argument("--top-k", type=int, default=3, help="Trechos usados na resposta")
    args = parser.parse_args(argv)

    config = carregar_configuracao(args.pasta_docs)
    # Permite ajustar top_k pela linha de comando sem tocar no .env.
    object.__setattr__(config, "top_k", args.top_k)
    agente = AgenteSuporte(config)

    modo = "LLM" if config.llm_api_key else "local (sem LLM)"
    print(f"Agente de suporte — modo {modo}. Base: {config.pasta_docs}\n")

    if args.pergunta:
        perguntas = [args.pergunta]
    else:
        print("Digite a pergunta (ou 'sair' para terminar):")
        perguntas = []
        while True:
            try:
                entrada = input("> ").strip()
            except (EOFError, KeyboardInterrupt):
                print()
                break
            if entrada.lower() in {"sair", "exit", "quit"}:
                break
            if entrada:
                perguntas.append(entrada)

    for pergunta in perguntas:
        resposta = agente.responder(pergunta)
        print(f"\nPergunta: {resposta.pergunta}")
        print(f"Resposta: {resposta.texto}")
        # O cliente local já inclui as fontes no texto; evita duplicar.
        if resposta.fontes and "Fontes:" not in resposta.texto:
            print("Fontes: " + ", ".join(resposta.fontes))
    return 0


if __name__ == "__main__":
    sys.exit(main())
