# Troubleshooting

## 1. Variables `.env` no cargadas

### Síntomas

```text
variable is not set. Defaulting to a blank string
network declared as external, but could not be found
````

### Causa

`.env` no cargado en docker compose o make.

### Solución

```bash
cp .env.example .env
```

Verificar:

```bash
docker compose --env-file .env config
```

---

## 2. Ollama responde 404 en /api/chat

### Síntomas

```text
404 Not Found /api/chat
```

### Causa

Modelo no descargado.

### Solución

```bash
docker exec -it ai-lab-ollama ollama pull llama3.2:3b
```

Verificar:

```bash
docker exec -it ai-lab-ollama ollama list
```

---

## 3. Ollama no usa GPU

### Verificar logs

```bash
docker logs ai-lab-ollama
```

Debe aparecer:

```text
library=CUDA
```

### Verificar Docker GPU

```bash
make check-gpu
```

### Posibles causas

* driver NVIDIA incorrecto
* Docker sin soporte GPU
* WSL2 sin integración CUDA

---

## 4. Open WebUI no conecta con Ollama

### Síntomas

* UI carga pero no responde
* errores en consola

### Verificar red

```bash
docker network inspect ai-lab-net
```

### Verificar variable

```env
OLLAMA_BASE_URL=http://ollama:11434
```

---

## 5. Qdrant sin resultados

### Causa

No hay datos indexados.

### Solución

```bash
make ingest-sample
```

---

## 6. API RAG falla

### Ver logs

```bash
docker logs ai-lab-rag-api
```

### Problemas típicos

* Ollama no disponible
* modelo de embeddings no descargado
* colección no creada

---

## 7. Puertos ocupados

### Síntoma

```text
bind: address already in use
```

### Solución

Editar `.env`:

```env
OPEN_WEBUI_PORT=3001
```

---

## 8. Contenedores no arrancan

```bash
docker compose logs
```

o:

```bash
make logs
```

---

## 9. Reset completo del entorno

```bash
make down-clean
docker volume prune -f
docker network prune -f
```

---

## 10. Problemas en WSL2

### Verificar GPU

```bash
nvidia-smi
```

### Verificar Docker

```bash
docker run --rm --gpus all nvidia/cuda:12.8.0-base-ubuntu24.04 nvidia-smi
```

---

## 11. Rendimiento bajo

### Causas

* modelo demasiado grande
* VRAM insuficiente
* múltiples contenedores usando GPU

### Soluciones

* usar modelos 3B
* cerrar servicios innecesarios
* reducir concurrencia

