import os

import psycopg
import requests

DATABASE_URL = os.environ["DATABASE_URL"]
OLLAMA_URL = os.environ["OLLAMA_URL"]
LLM_MODEL = os.environ["LLM_MODEL"]
EMBED_MODEL = os.environ["EMBED_MODEL"]
TOP_K = int(os.environ.get("TOP_K", "4"))


def ollama(rota, corpo):
    r = requests.post(f"{OLLAMA_URL}{rota}", json=corpo, timeout=600)
    if not r.ok:
        raise SystemExit(f"Erro do Ollama ({r.status_code}): {r.text}")
    return r.json()


def embed(textos):
    """Retorna vetores no formato textual aceito pelo pgvector."""
    resp = ollama("/api/embed", {"model": EMBED_MODEL, "input": textos})
    return [str(v) for v in resp["embeddings"]]


def conectar():
    return psycopg.connect(DATABASE_URL)
