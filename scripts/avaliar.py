"""Avaliação do agente: verifica se as respostas contêm os factos esperados.

Uso:
    python scripts/avaliar.py
    python scripts/avaliar.py --ficheiro eval/perguntas.json --limite 0.8

Para cada pergunta, verifica:
  1. se cada facto esperado aparece na resposta (sem distinguir maiúsculas);
  2. se pelo menos uma fonte esperada foi citada.

No fim imprime a taxa de acerto. Sai com código 1 se ficar abaixo do
limite (padrão: 80%), para poder usar em CI. Não chama nenhuma API
paga: corre no modo local, salvo se ``LLM_API_KEY`` estiver definida.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

# Permite correr o script a partir da raiz do projeto.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from agente_suporte_rag.agente import AgenteSuporte  # noqa: E402
from agente_suporte_rag.config import carregar_configuracao  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Avaliar o agente de suporte")
    parser.add_argument("--ficheiro", default="eval/perguntas.json")
    parser.add_argument("--limite", type=float, default=0.8,
                        help="Taxa mínima de acerto (0 a 1)")
    args = parser.parse_args()

    casos = json.loads(Path(args.ficheiro).read_text(encoding="utf-8"))
    agente = AgenteSuporte(carregar_configuracao())

    acertos = 0
    for caso in casos:
        resposta = agente.responder(caso["pergunta"])
        texto = resposta.texto.lower()
        factos_ok = all(facto.lower() in texto for facto in caso["fatos_esperados"])
        fontes_ok = any(fonte in resposta.fontes for fonte in caso["fontes_esperadas"])
        passou = factos_ok and fontes_ok
        acertos += int(passou)
        estado = "OK  " if passou else "FALHOU"
        print(f"[{estado}] {caso['pergunta']}")
        if not passou:
            print(f"       factos: {factos_ok} | fontes: {fontes_ok} "
                  f"| resposta: {resposta.texto[:200]}")

    taxa = acertos / len(casos) if casos else 0.0
    print(f"\nAcerto: {acertos}/{len(casos)} = {taxa:.0%} (limite: {args.limite:.0%})")
    return 0 if taxa >= args.limite else 1


if __name__ == "__main__":
    raise SystemExit(main())
