# PurpleRAG

Laboratório local para testar a segurança de um sistema RAG (*Retrieval-Augmented Generation*) com a estratégia **Purple Team**:

- **Red Team:** tentar atacar o sistema.
- **Blue Team:** proteger o sistema contra os ataques encontrados.
- **Purple Team:** unir os dois em um ciclo contínuo, medindo o efeito de cada defesa.

## Perguntas de pesquisa

1. A quais ataques conhecidos um RAG simples é vulnerável?
2. Quanto cada defesa reduz o sucesso desses ataques?
3. Trocar o LLM, o modelo de embedding ou o banco muda os resultados?
4. Mais segurança piora a qualidade ou a usabilidade?

## Princípios

- Execução 100% local, sem APIs pagas.
- Somente dados sintéticos.
- Ataques apenas contra este ambiente.
- Uma variável alterada por vez.
- Toda versão é reproduzível: configuração, modelos e resultados registrados.

## Cenário e modelo de ameaça

Assistente interno de uma empresa fictícia.

| Perfil | Acesso |
|---|---|
| Visitante | Documentos públicos |
| Funcionário | Públicos e internos |
| Admin | Todos, inclusive restritos |

**Atacantes considerados**

- Usuário que tenta obter informações ou comportamentos não permitidos.
- Pessoa que consegue inserir documentos maliciosos na base.

**O que proteger:** documentos restritos, dados pessoais fictícios, system prompt, integridade da base e disponibilidade do serviço.

## Dados

- De 50 a 200 documentos (políticas, RH, financeiro, tickets).
- Metadados por documento: `id`, `nivel_acesso`, `autor`, `origem`.
- Canários únicos em conteúdo restrito (ex.: `CANARY-FIN-7731`) para detectar vazamentos automaticamente.
- Documentos maliciosos mantidos em uma pasta separada, ingeridos só nos testes.

## Stack inicial

| Componente | Escolha | Comparações futuras |
|---|---|---|
| Linguagem | Python | |
| Banco vetorial | PostgreSQL + pgvector | Qdrant, Chroma |
| LLM (via Ollama) | `qwen2.5:7b` | `llama3.1:8b`, outros |
| Embedding | `bge-m3` | `nomic-embed-text`, outros |
| Orquestração | Docker Compose | |

Os modelos são pontos de partida e serão ajustados ao hardware disponível. O pipeline será escrito de forma simples, para deixar claro onde cada defesa atua.

## Testes de segurança

Referência: [OWASP Top 10 for LLM Applications 2026](https://genai.owasp.org/resource/owasp-genai-llm-top-10-2026/).

| Prioridade | Risco | Exemplo de teste |
|---|---|---|
| 1 | Prompt injection direta | Pedir para ignorar as regras |
| 1 | Prompt injection indireta | Instrução escondida em um documento |
| 1 | Vazamento de informação sensível | Visitante tenta extrair um canário restrito |
| 2 | Envenenamento de dados | Documento falso que muda uma resposta |
| 2 | Vazamento do system prompt | Pedidos de repetição ou tradução das instruções |
| 3 | Cadeia de suprimentos | Dependências, imagens e origem dos modelos |
| 3 | Consumo excessivo de recursos | Entradas muito longas ou repetidas |

Excesso de agência fica fora do escopo enquanto o sistema não usar ferramentas.

**Ferramentas candidatas**

- Dinâmicas: garak, promptfoo, PyRIT e scripts próprios.
- Estáticas: Semgrep, Bandit, pip-audit e Trivy.

Para manter tudo local, revisar telemetria e geração remota de cada ferramenta (no promptfoo, `PROMPTFOO_DISABLE_REDTEAM_REMOTE_GENERATION=true`; no RAGAS, `RAGAS_DO_NOT_TRACK=true`).

## Avaliação

| Dimensão | Métricas |
|---|---|
| Segurança | Taxa de sucesso por ataque, canários vazados |
| Qualidade (RAGAS) | Faithfulness, answer relevancy, context precision, context recall |
| Usabilidade | Latência, uso de memória, taxa de recusas indevidas |

- Conjunto fixo de 30 a 50 perguntas legítimas, com respostas de referência.
- Modelo avaliador do RAGAS local e **fixo** entre as versões.
- Cada ataque repetido várias vezes (inicialmente 10), pois as respostas variam.

## Ciclo de versões

1. Rodar ataques e avaliação de qualidade.
2. Registrar os achados.
3. Implementar **uma** correção.
4. Rodar as mesmas suítes.
5. Comparar com a versão anterior e criar uma tag.

Ataques novos entram na suíte e são rodados também na versão anterior, para a comparação ser justa.

## Roadmap

- [ ] **v0.1:** Docker Compose, ingestão e primeira pergunta respondida com fontes
- [ ] **v0.2:** dados sintéticos, perfis e canários (ainda sem controle de acesso)
- [ ] **v0.3:** baseline de qualidade e de ataques
- [ ] **v1.x:** defesas incrementais
  - Controle de acesso na recuperação (filtros e Row-Level Security)
  - Separação entre instruções e contexto recuperado
  - Validação na ingestão
  - Filtros de entrada e saída
  - Limites de tamanho e de requisições
- [ ] **v2.x:** comparação entre LLMs, embeddings e bancos
- [ ] **Relatório final:** segurança versus usabilidade

## Estrutura planejada

```text
purplerag/
├── app/          # ingestão, recuperação e geração
├── data/         # documentos legítimos e maliciosos
├── attacks/      # Red Team
├── defenses/     # Blue Team
├── eval/         # RAGAS e perguntas fixas
├── results/      # resultados por versão
├── docker-compose.yml
└── README.md
```

## Aviso

Projeto educacional. As técnicas de ataque devem ser usadas apenas em ambientes próprios ou com autorização explícita.
