# Uso del Makefile

El Makefile es la interfaz principal para operar el laboratorio.

Internamente encapsula `docker compose` con múltiples ficheros y carga automática de `.env`.

---

## Inicialización

```bash
make init
````

Crea:

* directorios `data/`
* red Docker (`ai-lab-net`)

---

## Validación GPU

```bash
make check-gpu
```

Valida:

* GPU visible en host (WSL2)
* GPU accesible desde Docker

---

## Perfiles principales

### Chat (mínimo funcional)

```bash
make up-chat
```

Incluye:

* Ollama
* Open WebUI

---

### RAG completo

```bash
make up-rag
```

Incluye:

* Ollama
* Open WebUI
* Qdrant
* PostgreSQL + pgvector
* Redis
* MinIO
* API RAG

---

### Desarrollo

```bash
make up-dev
```

Incluye:

* Jupyter
* MLflow

---

### Monitoring

```bash
make up-monitoring
```

Incluye:

* Prometheus
* Grafana
* cAdvisor
* DCGM exporter (GPU)

---

## Parada de servicios

### Completa

```bash
make down
```

Detiene todos los servicios definidos en el laboratorio.

---

### Por perfil (si está definido)

```bash
make down-chat
make down-rag
```

---

### Limpieza agresiva

```bash
make down-clean
```

Incluye:

* eliminación de contenedores
* eliminación de volúmenes (⚠️ datos)
* eliminación de huérfanos

---

## Modelos

```bash
make pull-models
```

Descarga:

* modelo de embeddings
* modelo generativo

---

## RAG

```bash
make ingest-sample
make query-sample
```

---

## Logs

```bash
make logs
```

---

## Estado

```bash
make ps
```

---

## Arquitectura del Makefile

El Makefile usa:

```makefile
docker compose --env-file .env
```

Y múltiples ficheros:

```text
compose/base/
compose/inference/
compose/rag/
compose/apps/
compose/monitoring/
```

Esto permite:

* modularidad
* composición dinámica
* evitar un docker-compose monolítico
