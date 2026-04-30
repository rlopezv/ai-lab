# Flujo RAG

1. Levantar servicios:

```bash
make up-rag
```

2. Descargar modelos:

```bash
make pull-models
```

3. Ingestar documentos:

```bash
make ingest-sample
```

4. Consultar:

```bash
make query-sample
```

La API RAG expone:

- `GET /health`
- `POST /ingest/text`
- `POST /ingest/file`
- `POST /query`
