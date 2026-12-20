# 🪽 Enochiel Agent

> Um agente de suporte AI/SI em Python que responde perguntas a partir de uma base de conhecimento em Markdown — **sempre citando as fontes**, e dizendo que não encontrou em vez de inventar. Sem chave de API, funciona de graça em modo local. Com uma chave, usa um LLM para redigir a resposta a partir dos mesmos trechos recuperados. Ainda em construção e aprimoramento.

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?style=flat-square&logo=python)
![Dependências](https://img.shields.io/badge/depend%C3%AAncias-s%C3%B3%20stdlib-blueviolet?style=flat-square)
![Testes](https://img.shields.io/badge/testes-11%20passing-brightgreen?style=flat-square)
![Avaliação](https://img.shields.io/badge/avalia%C3%A7%C3%A3o-6%2F6%20%28100%25%29-brightgreen?style=flat-square)
![Licença](https://img.shields.io/badge/licen%C3%A7a-a%20definir-lightgrey?style=flat-square)

> **English summary:** A Python support agent with RAG. It answers questions from a Markdown knowledge base, always citing its sources. It runs for free in local mode (no API key) and can use an OpenAI-compatible LLM when a key is provided via environment variable. Includes retrieval tests, an evaluation script, a CLI and a small HTTP API. **Tests:** 11 passing · **Evaluation:** 6/6 (100%).

---

## 📖 Índice

- [O que ele faz](#-o-que-ele-faz)
- [Para quem serve](#-para-quem-serve)
- [Como funciona](#-como-funciona)
- [Arquitetura](#-arquitetura)
- [Instalação](#-instalação)
- [Como usar](#-como-usar)
- [Usar um LLM (opcional)](#-usar-um-llm-opcional)
- [Adicionar conhecimento](#-adicionar-conhecimento)
- [Avaliação](#-avaliação)
- [Testes](#-testes)
- [Estrutura de pastas](#-estrutura-de-pastas)
- [Limitações](#-limitações)
- [Próximos passos](#-próximos-passos)

---

## ✨ O que ele faz

| Recurso | Como funciona |
| --- | --- |
| 🔍 **Recuperação (RAG)** | Lê os ficheiros `.md` de `docs/`, divide-os em trechos e usa **TF-IDF** (só biblioteca padrão) para encontrar os mais relevantes para cada pergunta. |
| 📎 **Resposta com citações** | Cada resposta traz as fontes (`[horarios-suporte.md]` etc.). Se nada na base responder, ele diz que não encontrou — **não inventa**. |
| 🧠 **Dois modos** | **Local** (extrativo, sem custo, sem internet) ou **com LLM** (API compatível com OpenAI — GPT, Azure, Groq, OpenRouter, Ollama etc.). |
| ✅ **Avaliação** | `scripts/avaliar.py` verifica se as respostas contêm os factos esperados e as fontes certas, e devolve a taxa de acerto. |
| 💻 **CLI e API** | Pergunta pela linha de comando ou por HTTP (`POST /perguntar`), com endpoint de saúde (`GET /saude`). |

## 🎯 Para quem serve

- **Para quem está a aprender RAG:** um exemplo pequeno e legível, sem dependências pesadas — dá para ler o código inteiro numa tarde e perceber cada etapa (carregar → dividir → recuperar → responder).
- **Para equipas de suporte:** uma base para responder perguntas frequentes a partir dos próprios documentos, com fontes citadas em cada resposta.
- **Para portfólio de Forward Deployed Engineer / AI Engineer:** demonstra recuperação com citação de fontes, avaliação medida (não só "parece bom") e duas interfaces (CLI + API).

## 🔄 Como funciona

```mermaid
flowchart LR
    P[Pergunta do utilizador] --> R[Recuperador<br/>TF-IDF + cosseno]
    R --> T[Trechos mais relevantes<br/>+ fontes]
    T --> L{Tem chave de LLM?}
    L -->|Sim| A[Cliente de API<br/>OpenAI-compatível]
    L -->|Não| C[Cliente local<br/>extrativo, gratuito]
    A --> RESP[Resposta + fontes citadas]
    C --> RESP
```

1. **Carregar** — os `.md` de `docs/` são lidos e divididos em trechos (`conhecimento.py`).
2. **Recuperar** — a pergunta é comparada com os trechos por TF-IDF e similaridade de cosseno; por omissão entram os **3 trechos** mais relevantes (`TOP_K=3`).
3. **Responder** — sem chave, o modo local devolve os trechos relevantes; com chave, o LLM redige a resposta **apenas** a partir desses trechos.
4. **Citar** — a resposta final traz sempre a lista de fontes usadas.

## 🏛️ Arquitetura

| Ficheiro | Papel |
| --- | --- |
| `agente_suporte_rag/config.py` | Configuração por variável de ambiente / `.env` (`LLM_API_KEY`, `LLM_BASE_URL`, `LLM_MODELO`, `TOP_K`) |
| `agente_suporte_rag/conhecimento.py` | Lê os `.md` e divide-os em trechos |
| `agente_suporte_rag/recuperacao.py` | TF-IDF + similaridade de cosseno |
| `agente_suporte_rag/llm.py` | Cliente local e cliente de API (OpenAI-compatível) |
| `agente_suporte_rag/agente.py` | Orquestra recuperar → responder → citar |
| `agente_suporte_rag/cli.py` | Interface de linha de comando |
| `agente_suporte_rag/api.py` | API HTTP mínima (biblioteca padrão) |
| `scripts/avaliar.py` | Avaliação contra `eval/perguntas.json` |
| `docs/` | Base de conhecimento de exemplo (horários, planos, devoluções, redefinir senha) |

## 📦 Instalação

**Pré-requisitos:** Python **3.10 ou superior**. Não há dependências de execução — só a biblioteca padrão. Para os testes, é preciso o `pytest`.

```bash
# 1. Clonar o repositório
git clone https://github.com/akamitatrush/enochiel-agent.git
cd enochiel-agent

# 2. Criar e ativar o ambiente virtual
python3 -m venv .venv
source .venv/bin/activate   # no Windows: .venv\Scripts\activate

# 3. Instalar a dependência de testes
pip install -r requirements.txt

# 4. Confirmar que está tudo a funcionar
python -m pytest
```

## 🚀 Como usar

### Perguntar pela CLI (modo local, sem chave — já funciona)

```bash
python -m agente_suporte_rag.cli "Qual é o horário de suporte no sábado?"
```

Saída:

```text
Agente de suporte — modo local (sem LLM). Base: docs

Pergunta: Qual é o horário de suporte no sábado?
Resposta: Com base na nossa base de conhecimento:

O nosso suporte atende de segunda a sexta-feira, das 8h às 18h, e no
sábado, das 8h às 12h. No domingo o suporte está fechado.

Fontes: [horarios-suporte.md], [planos-e-precos.md]
```

```bash
# Modo interativo (sem argumento, pergunta várias vezes)
python -m agente_suporte_rag.cli

# Usar outra pasta de documentos ou mais trechos
python -m agente_suporte_rag.cli "Quanto custa o plano Pro?" --pasta-docs docs --top-k 3
```

### Subir a API (opcional)

```bash
python -m agente_suporte_rag.api
# API do agente em http://127.0.0.1:8000  (Ctrl+C para parar)
```

```bash
curl -X POST http://127.0.0.1:8000/perguntar \
  -H 'Content-Type: application/json' \
  -d '{"pergunta": "Quanto custa o plano Pro?"}'
```

Resposta (JSON):

```json
{
  "pergunta": "Quanto custa o plano Pro?",
  "resposta": "O Plano Pro custa R$ 99 por mês e inclui 5 utilizadores, suporte prioritário por chat, 100 GB de armazenamento e relatórios avançados.",
  "fontes": ["planos-e-precos.md"],
  "usou_llm": false
}
```

| Endpoint | Método | Descrição |
| --- | --- | --- |
| `/saude` | `GET` | Saúde da API → `{"status": "ok"}` |
| `/perguntar` | `POST` | Corpo `{"pergunta": "..."}` → resposta com `resposta`, `fontes` e `usou_llm` |

### Usar em Python

```python
from agente_suporte_rag.agente import AgenteSuporte
from agente_suporte_rag.config import carregar_configuracao

agente = AgenteSuporte(carregar_configuracao())
resposta = agente.responder("O suporte atende no domingo?")
print(resposta.texto)    # resposta com os trechos da base
print(resposta.fontes)   # ['horarios-suporte.md', ...]
```

## 🤖 Usar um LLM (opcional)

1. Copie o exemplo e preencha a sua chave — **nunca coloque a chave no código nem no Git**:

   ```bash
   cp .env.example .env
   ```

2. No `.env`, defina `LLM_API_KEY` e, se quiser trocar de provedor, `LLM_BASE_URL` e `LLM_MODELO`:

   | Variável | Descrição | Exemplo |
   | --- | --- | --- |
   | `LLM_API_KEY` | Chave da API do LLM | `sk-...` |
   | `LLM_BASE_URL` | URL base da API | `https://api.openai.com/v1` |
   | `LLM_MODELO` | Modelo usado quando há chave | `gpt-4o-mini` |
   | `TOP_K` | Quantos trechos entram no contexto | `3` (omissão) |

   Exemplos de provedor:
   - **OpenAI:** `LLM_BASE_URL=https://api.openai.com/v1`, `LLM_MODELO=gpt-4o-mini`
   - **Groq / OpenRouter / Azure:** só muda a URL base e o modelo.
   - **Ollama (local):** aponte `LLM_BASE_URL` para o servidor local do Ollama.

3. Rode o CLI normalmente — **com chave, ele usa o LLM; sem chave, volta ao modo local**.

## 📚 Adicionar conhecimento

Basta criar um ficheiro `.md` em `docs/` com um título (`# ...`) e parágrafos. Na próxima execução ele já entra na base. Para novas perguntas de avaliação, acrescente entradas em `eval/perguntas.json` com `pergunta`, `fatos_esperados` e `fontes_esperadas`.

## 📊 Avaliação

```bash
python scripts/avaliar.py
```

Resultado verificado (base de exemplo, 6 perguntas):

```text
[OK  ] Como faço para redefinir minha senha?
[OK  ] Quanto custa o plano Pro?
[OK  ] O suporte atende no domingo?
...
Acerto: 6/6 = 100% (limite: 80%)
```

## 🧪 Testes

```bash
python -m pytest
```

```text
11 passed in 0.08s
```

Os testes cobrem a recuperação (TF-IDF), a configuração e o cliente LLM local — sem chamar nenhuma API paga.

## 🗂️ Estrutura de pastas

```text
enochiel-agent/
├── agente_suporte_rag/
│   ├── __init__.py
│   ├── agente.py        # orquestra recuperar → responder → citar
│   ├── api.py           # API HTTP (GET /saude, POST /perguntar)
│   ├── cli.py           # CLI (pergunta única ou modo interativo)
│   ├── config.py        # variáveis de ambiente / .env
│   ├── conhecimento.py  # lê .md e divide em trechos
│   ├── llm.py           # cliente local e cliente de API
│   └── recuperacao.py   # TF-IDF + similaridade de cosseno
├── docs/                # base de conhecimento de exemplo
│   ├── horarios-suporte.md
│   ├── planos-e-precos.md
│   ├── politica-devolucao.md
│   └── como-redefinir-senha.md
├── eval/perguntas.json  # perguntas de avaliação
├── scripts/avaliar.py   # avaliação (factos + fontes)
├── tests/               # 11 testes (pytest)
├── .env.example
├── requirements.txt     # só pytest
└── pyproject.toml
```

## ⚠️ Limitações

- **A recuperação é lexical (TF-IDF):** perguntas com palavras muito diferentes das da base podem recuperar trechos fracos. Não usa embeddings nem pesquisa semântica.
- **O modo local é extrativo:** devolve os trechos recuperados tal como estão — pode incluir um trecho vizinho pouco relevante junto com a resposta certa.
- **O LLM só vê os trechos recuperados:** se a recuperação falhar, o LLM não tem como inventar a resposta certa — e é suposto ser assim.
- **A base de exemplo é fictícia:** horários, preços e contactos de `docs/` são dados de exemplo, não de uma empresa real.

## 🔮 Próximos passos (ideias)

- Trocar o TF-IDF por embeddings (ex.: `sentence-transformers`) mantendo a mesma interface `recuperar()`.
- Guardar o índice num vector store (Chroma / FAISS) em vez de recalcular a cada arranque.
- Adicionar avaliação com LLM-as-judge e registo das perguntas sem resposta, para melhorar a base.
- Deploy da API com Docker e testes de integração.
