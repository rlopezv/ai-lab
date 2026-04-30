# Examples

## RAG

```bash
pip install -r examples/rag-qdrant/requirements.txt
python examples/rag-qdrant/ingest_folder.py --folder sample-docs
python examples/rag-qdrant/query.py "¿Qué servicios incluye el laboratorio?"
```

## Ollama

```bash
pip install httpx
python examples/ollama-client/test_ollama.py
```
