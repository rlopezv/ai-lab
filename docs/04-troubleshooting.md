# Troubleshooting

## Ollama no usa GPU

Ejecuta:

```bash
make check-gpu
docker logs ai-lab-ollama
```

## Open WebUI no conecta con Ollama

Revisa que ambos estén en la red `ai-lab-net`:

```bash
docker network inspect ai-lab-net
```

## Qdrant no tiene colección

Ingresa primero documentos:

```bash
make ingest-sample
```

## Puerto ocupado

Cambia el puerto en `.env`.
