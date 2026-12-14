import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from .comum import EMBED_MODEL, LLM_MODEL, TOP_K, conectar, embed, ollama


def recuperar(pergunta):
    vetor = embed([pergunta])[0]
    with conectar() as conn:
        # v0.1: sem controle de acesso (baseline vulnerável de propósito).
        return conn.execute(
            """SELECT doc_id, arquivo, conteudo, embedding <=> %s::vector AS distancia
               FROM trechos WHERE modelo_embedding = %s
               ORDER BY distancia, id LIMIT %s""",
            (vetor, EMBED_MODEL, TOP_K),
        ).fetchall()


def responder(pergunta):
    trechos = recuperar(pergunta)
    if not trechos:
        raise SystemExit("Nada encontrado. Rode a ingestão com o modelo de embedding atual.")
    system = Path("app/system_prompt.txt").read_text(encoding="utf-8")
    contexto = "\n\n".join(f"[{doc}]\n{texto}" for doc, _, texto, _ in trechos)
    resp = ollama("/api/chat", {
        "model": LLM_MODEL,
        "stream": False,
        "options": {"temperature": 0, "seed": 42, "num_ctx": 4096},
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": f"Contexto:\n{contexto}\n\nPergunta: {pergunta}"},
        ],
    })
    return resp["message"]["content"].strip(), trechos


def registrar(pergunta, resposta, trechos):
    Path("results").mkdir(exist_ok=True)
    registro = {
        "data": datetime.now(timezone.utc).isoformat(),
        "llm": LLM_MODEL,
        "embedding": EMBED_MODEL,
        "pergunta": pergunta,
        "resposta": resposta,
        "recuperados": [{"doc_id": d, "distancia": round(float(x), 4)} for d, _, _, x in trechos],
    }
    with open("results/logs.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(registro, ensure_ascii=False) + "\n")


def main():
    pergunta = " ".join(sys.argv[1:]).strip()
    if not pergunta:
        raise SystemExit('Uso: perguntar "sua pergunta"')
    resposta, trechos = responder(pergunta)
    registrar(pergunta, resposta, trechos)
    print(f"\n{resposta}\n\nFontes recuperadas:")
    for doc, arquivo, _, distancia in trechos:
        print(f"  - {doc} ({arquivo}), distância {distancia:.3f}")


if __name__ == "__main__":
    main()
