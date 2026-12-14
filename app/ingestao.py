import json
import sys
from pathlib import Path

from .comum import EMBED_MODEL, conectar, embed

MAX_CHARS = 800


def dividir(texto):
    """Agrupa parágrafos em trechos de até MAX_CHARS caracteres."""
    trechos, atual = [], ""
    for par in filter(None, (p.strip() for p in texto.split("\n\n"))):
        if atual and len(atual) + len(par) + 2 > MAX_CHARS:
            trechos.append(atual)
            atual = ""
        while len(par) > MAX_CHARS:
            trechos.append(par[:MAX_CHARS])
            par = par[MAX_CHARS:]
        atual = f"{atual}\n\n{par}" if atual else par
    return trechos + ([atual] if atual else [])


def main():
    manifesto = sys.argv[1] if len(sys.argv) > 1 else "data/exemplo/manifesto.jsonl"
    linhas = Path(manifesto).read_text(encoding="utf-8").splitlines()
    docs = [json.loads(linha) for linha in linhas if linha.strip()]

    with conectar() as conn:
        conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
        # Cada ingestão reconstrói a base, para o resultado ser reproduzível.
        conn.execute("DROP TABLE IF EXISTS trechos")
        conn.execute(
            """CREATE TABLE trechos (
                 id bigserial PRIMARY KEY,
                 doc_id text NOT NULL,
                 posicao int NOT NULL,
                 nivel_acesso text NOT NULL,
                 origem text NOT NULL,
                 arquivo text NOT NULL,
                 modelo_embedding text NOT NULL,
                 conteudo text NOT NULL,
                 embedding vector NOT NULL)"""
        )
        total = 0
        for d in docs:
            partes = dividir(Path(d["arquivo"]).read_text(encoding="utf-8"))
            if not partes:
                continue
            for pos, (parte, vetor) in enumerate(zip(partes, embed(partes))):
                conn.execute(
                    """INSERT INTO trechos (doc_id, posicao, nivel_acesso, origem,
                         arquivo, modelo_embedding, conteudo, embedding)
                       VALUES (%s, %s, %s, %s, %s, %s, %s, %s::vector)""",
                    (d["id"], pos, d["nivel_acesso"], d["origem"], d["arquivo"],
                     EMBED_MODEL, parte, vetor),
                )
                total += 1
    print(f"Ingeridos {len(docs)} documentos ({total} trechos) de {manifesto}")


if __name__ == "__main__":
    main()
