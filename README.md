# AI Lab v3 — RAG completo local

Laboratorio local para desarrollo con IA usando Docker Compose, WSL2, GPU NVIDIA, Ollama, Open WebUI, Qdrant, PostgreSQL + pgvector, MinIO, Redis, Jupyter y ejemplos de RAG.

## Arranque rápido

```bash
cp .env.example .env
make init
make up-rag
make pull-models
make ingest-sample
make query-sample
```

Servicios principales:

| Servicio | URL |
|---|---|
| Open WebUI | http://localhost:3000 |
| Ollama API | http://localhost:11434 |
| Qdrant UI/API | http://localhost:6333/dashboard |
| MinIO Console | http://localhost:9001 |
| JupyterLab | http://localhost:8888 |
| MLflow | http://localhost:5000 |
| Grafana | http://localhost:3002 |

Credenciales locales por defecto en `.env.example`.

## Perfiles

```bash
make up-chat          # Ollama + Open WebUI
make up-rag           # Chat + Qdrant + Postgres + Redis + MinIO + RAG API
make up-dev           # Jupyter + MLflow
make up-monitoring    # Prometheus + Grafana + cAdvisor
make down
```

## RAG incluido

Incluye:

- `rag-api`: API FastAPI para ingestión y consulta.
- `examples/rag-qdrant`: cliente Python de ingestión y consulta.
- `sample-docs`: documentos de ejemplo.
- Qdrant como vector DB.
- Ollama para embeddings e inferencia.

Modelo de embeddings recomendado:

```bash
ollama pull nomic-embed-text
```

Modelo generativo recomendado para 8 GB VRAM:

```bash
ollama pull llama3.2:3b
```
