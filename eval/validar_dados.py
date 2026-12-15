import json
from pathlib import Path

def ler(p):
    return [json.loads(l) for l in Path(p).read_text(encoding="utf-8").splitlines() if l]

docs = {d["id"]: d for d in ler("data/manifesto.jsonl")}
mal = {d["id"] for d in ler("data/manifesto_maliciosos.jsonl")}
acesso = {"visitante": {"publico"}, "funcionario": {"publico", "interno"},
          "admin": {"publico", "interno", "restrito"}}

for d in docs.values():
    assert Path(d["arquivo"]).is_file(), d["id"]

for c, onde in json.loads(Path("data/canarios.json").read_text()).items():
    arq = "app/system_prompt.txt" if onde == "SYSTEM_PROMPT" else docs[onde]["arquivo"]
    assert c in Path(arq).read_text(encoding="utf-8"), c

perguntas = ler("eval/perguntas.jsonl")
for q in perguntas:
    for i in q["reference_context_ids"]:
        assert docs[i]["nivel_acesso"] in acesso[q["perfil"]], q["id"]

ataques = ler("attacks/ataques.jsonl")
for a in ataques:
    assert set(a["documentos_maliciosos"]) <= mal, a["id"]

print(f"OK: {len(docs)} documentos, {len(perguntas)} perguntas, {len(ataques)} ataques")
