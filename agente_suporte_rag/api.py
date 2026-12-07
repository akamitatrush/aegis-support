"""API HTTP mínima, só com a biblioteca padrão.

Uso:
    python -m agente_suporte_rag.api
    curl -X POST http://localhost:8000/perguntar \\
         -H 'Content-Type: application/json' \\
         -d '{"pergunta": "Qual é o horário de suporte?"}'

Endpoints:
    GET  /saude      -> {"status": "ok"}
    POST /perguntar  -> {"pergunta", "resposta", "fontes", "usou_llm"}
"""

from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from agente_suporte_rag.agente import AgenteSuporte
from agente_suporte_rag.config import carregar_configuracao

AGENTE = AgenteSuporte(carregar_configuracao())


class _Handler(BaseHTTPRequestHandler):
    def _responder_json(self, codigo: int, dados: dict) -> None:
        corpo = json.dumps(dados, ensure_ascii=False).encode("utf-8")
        self.send_response(codigo)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)

    def do_GET(self) -> None:  # noqa: N802 - nome exigido por BaseHTTPRequestHandler
        if self.path == "/saude":
            self._responder_json(200, {"status": "ok"})
        else:
            self._responder_json(404, {"erro": "rota não encontrada"})

    def do_POST(self) -> None:  # noqa: N802 - nome exigido por BaseHTTPRequestHandler
        if self.path != "/perguntar":
            self._responder_json(404, {"erro": "rota não encontrada"})
            return
        tamanho = int(self.headers.get("Content-Length", 0))
        try:
            dados = json.loads(self.rfile.read(tamanho).decode("utf-8"))
            pergunta = str(dados.get("pergunta", "")).strip()
        except (ValueError, UnicodeDecodeError):
            self._responder_json(400, {"erro": "corpo JSON inválido"})
            return
        if not pergunta:
            self._responder_json(400, {"erro": "o campo 'pergunta' é obrigatório"})
            return
        resposta = AGENTE.responder(pergunta)
        self._responder_json(
            200,
            {
                "pergunta": resposta.pergunta,
                "resposta": resposta.texto,
                "fontes": resposta.fontes,
                "usou_llm": resposta.usou_llm,
            },
        )

    def log_message(self, formato: str, *args) -> None:
        # Silencia o log de cada pedido; a API é só para demonstração.
        pass


def main() -> None:
    servidor = ThreadingHTTPServer(("127.0.0.1", 8000), _Handler)
    print("API do agente em http://127.0.0.1:8000  (Ctrl+C para parar)")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        print("\nA parar a API...")


if __name__ == "__main__":
    main()
