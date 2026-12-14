# Como executar a v0.1

Requisitos: Docker com Compose v2. Rode na raiz do projeto.

```bash
cp .env.example .env
docker compose up -d db ollama
docker compose exec ollama ollama pull bge-m3
docker compose exec ollama ollama pull qwen2.5:7b
docker compose build app
docker compose run --rm app app.ingestao
docker compose run --rm app app.perguntar "Em que horário o suporte atende?"
```

- GPU NVIDIA: adicione `-f docker-compose.yml -f docker-compose.gpu.yml` ao `up`.
- Pouca memória: use um modelo menor em `LLM_MODEL` (ex.: `qwen2.5:3b`) e baixe-o.
- Base sintética (v0.2): `docker compose run --rm app app.ingestao data/manifesto.jsonl`
- Parar: `docker compose down` (com `-v`, apaga também banco e modelos).

A v0.1 não tem controle de acesso. Não use dados reais.
