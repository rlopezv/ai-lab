# Architecture

## Objetivo

Este repositorio define un laboratorio local modular para desarrollo con IA, orientado a:

- inferencia local con GPU
- experimentación con modelos
- prototipado RAG
- automatización de servicios mediante Docker Compose
- operación reproducible en equipos personales con WSL2 + Docker Desktop

---

## Vista general

```mermaid
flowchart LR
    User[Usuario / Navegador] --> WebUI[Open WebUI]
    User --> Jupyter[JupyterLab]
    User --> RAGAPI[RAG API]

    WebUI --> Ollama[Ollama]
    RAGAPI --> Ollama
    RAGAPI --> Qdrant[Qdrant Vector DB]
    RAGAPI --> Postgres[PostgreSQL + pgvector]
    RAGAPI --> MinIO[MinIO S3 Local]
    RAGAPI --> Redis[Redis]

    Jupyter --> Ollama
    Jupyter --> Qdrant
    Jupyter --> Postgres
    Jupyter --> MinIO

    Ollama --> GPU[NVIDIA GPU]

    Prometheus[Prometheus] --> Grafana[Grafana]
    cAdvisor[cAdvisor] --> Prometheus
    DCGM[DCGM Exporter] --> Prometheus
````

---

## Capas de arquitectura

```mermaid
flowchart TB
    A[Interfaz de usuario] --> B[Aplicaciones IA]
    B --> C[Model Serving]
    B --> D[Capa RAG]
    D --> E[Persistencia]
    F[Observabilidad] --> B
    F --> C
    F --> E

    A --> A1[Open WebUI]
    A --> A2[JupyterLab]

    B --> B1[RAG API]
    B --> B2[Ejemplos Python]

    C --> C1[Ollama]
    C --> C2[vLLM opcional]

    D --> D1[Chunking]
    D --> D2[Embeddings]
    D --> D3[Retrieval]
    D --> D4[Prompt Assembly]

    E --> E1[Qdrant]
    E --> E2[PostgreSQL + pgvector]
    E --> E3[MinIO]
    E --> E4[Redis]

    F --> F1[Prometheus]
    F --> F2[Grafana]
    F --> F3[cAdvisor]
    F --> F4[DCGM Exporter]
```

---

## Servicios principales

| Servicio              | Rol                                      |         Puerto |
| --------------------- | ---------------------------------------- | -------------: |
| Ollama                | Inferencia local y embeddings            |        `11434` |
| Open WebUI            | Interfaz web para chat                   |         `3000` |
| RAG API               | API propia para ingestión y consulta RAG |         `8088` |
| Qdrant                | Base vectorial                           |         `6333` |
| PostgreSQL + pgvector | Base relacional con soporte vectorial    |         `5432` |
| Redis                 | Cache / colas / estado temporal          |         `6379` |
| MinIO                 | Almacenamiento tipo S3                   | `9000`, `9001` |
| JupyterLab            | Experimentación interactiva              |         `8888` |
| MLflow                | Tracking de experimentos                 |         `5000` |
| Prometheus            | Métricas                                 |         `9090` |
| Grafana               | Dashboards                               |         `3002` |
| cAdvisor              | Métricas de contenedores                 |         `8089` |
| DCGM Exporter         | Métricas GPU NVIDIA                      |         `9400` |

---

## Flujo de inferencia simple

```mermaid
sequenceDiagram
    participant User as Usuario
    participant WebUI as Open WebUI
    participant Ollama as Ollama
    participant GPU as NVIDIA GPU

    User->>WebUI: Envía prompt
    WebUI->>Ollama: POST /api/chat
    Ollama->>GPU: Ejecuta inferencia
    GPU-->>Ollama: Tokens generados
    Ollama-->>WebUI: Respuesta
    WebUI-->>User: Muestra respuesta
```

---

## Flujo RAG

```mermaid
sequenceDiagram
    participant User as Usuario
    participant API as RAG API
    participant Ollama as Ollama
    participant Qdrant as Qdrant
    participant LLM as Modelo generativo

    User->>API: Pregunta
    API->>Ollama: Generar embedding de la pregunta
    Ollama-->>API: Vector
    API->>Qdrant: Buscar chunks similares
    Qdrant-->>API: Top-K documentos
    API->>Ollama: Prompt + contexto recuperado
    Ollama-->>API: Respuesta generada
    API-->>User: Respuesta + fuentes
```

---

## Flujo de ingesta RAG

```mermaid
sequenceDiagram
    participant Dev as Usuario / Script
    participant API as RAG API
    participant Ollama as Ollama
    participant Qdrant as Qdrant

    Dev->>API: POST /ingest/text o /ingest/file
    API->>API: Divide documento en chunks
    loop Por cada chunk
        API->>Ollama: Generar embedding
        Ollama-->>API: Vector embedding
        API->>Qdrant: Upsert vector + metadata
    end
    API-->>Dev: Resultado de ingesta
```

---

## Organización Docker Compose

El repositorio evita un único `docker-compose.yml` monolítico.

Se organiza por piezas:

```text
compose/
  base/
    network.compose.yml

  inference/
    ollama.compose.yml
    open-webui.compose.yml
    vllm.compose.yml

  rag/
    qdrant.compose.yml
    postgres-pgvector.compose.yml
    redis.compose.yml
    minio.compose.yml
    rag-api.compose.yml

  apps/
    jupyter.compose.yml
    mlflow.compose.yml

  monitoring/
    prometheus.compose.yml
    grafana.compose.yml
    cadvisor.compose.yml
    dcgm-exporter.compose.yml
```

Los perfiles operativos se construyen desde el `Makefile`.

---

## Perfiles operativos

```mermaid
flowchart LR
    Chat[make up-chat] --> Ollama
    Chat --> WebUI[Open WebUI]

    RAG[make up-rag] --> Ollama
    RAG --> WebUI
    RAG --> Qdrant
    RAG --> Postgres
    RAG --> Redis
    RAG --> MinIO
    RAG --> RAGAPI[RAG API]

    Dev[make up-dev] --> Jupyter
    Dev --> MLflow

    Mon[make up-monitoring] --> Prometheus
    Mon --> Grafana
    Mon --> cAdvisor
    Mon --> DCGM[DCGM Exporter]
```

---

## Red Docker

Todos los servicios comparten una red Docker externa:

```text
ai-lab-net
```

Definida mediante:

```yaml
networks:
  ai-lab-net:
    external: true
    name: ${AI_LAB_NETWORK:-ai-lab-net}
```

Esto permite que los contenedores se resuelvan por nombre:

```text
http://ollama:11434
http://qdrant:6333
http://postgres:5432
http://minio:9000
```

---

## Persistencia

Los datos runtime se almacenan fuera de Git en `data/`:

```text
data/
  ollama/
  open-webui/
  qdrant/
  postgres/
  redis/
  minio/
  grafana/
  prometheus/
  mlflow/
```

Los modelos y cachés se almacenan en:

```text
models/
  gguf/
  hf-cache/
```

Estos directorios no deben versionarse.

---

## Uso de GPU

```mermaid
flowchart LR
    Docker[Docker Container] --> Runtime[NVIDIA Container Runtime]
    Runtime --> WSL[WSL2 CUDA Layer]
    WSL --> Driver[NVIDIA Windows Driver]
    Driver --> GPU[NVIDIA GPU]
```

Servicios con GPU:

| Servicio      | GPU           |
| ------------- | ------------- |
| Ollama        | Sí            |
| vLLM          | Sí            |
| Jupyter       | Opcional / Sí |
| DCGM Exporter | Sí            |

Ejemplo Compose:

```yaml
services:
  ollama:
    image: ollama/ollama:latest
    gpus: all
```

---

## Decisiones de diseño

### Modularidad

Cada servicio vive en su propio fichero Compose para permitir combinaciones flexibles.

### Reproducibilidad

Toda la configuración está versionada excepto datos, modelos, secretos y runtime.

### Separación de responsabilidades

* Ollama sirve modelos.
* Open WebUI proporciona interfaz humana.
* RAG API implementa la lógica de negocio.
* Qdrant almacena vectores.
* PostgreSQL almacena datos estructurados.
* MinIO almacena documentos.
* Prometheus/Grafana observan el entorno.

### Escalabilidad local

El diseño permite mover servicios entre máquinas en el futuro cambiando URLs internas o usando Docker contexts.

---

## Estado recomendado de operación

### Desarrollo diario

```bash
make up-chat
```

### RAG completo

```bash
make up-rag
```

### Experimentación

```bash
make up-dev
```

### Observabilidad

```bash
make up-monitoring
```

### Parada completa

```bash
make down
```

---

## Futuras extensiones

* multi-máquina con Docker contexts
* soporte para perfiles por GPU
* dashboards Grafana específicos para VRAM
* pipelines de evaluación RAG
* integración con LangGraph / LangChain / LlamaIndex
* versionado de datasets
* CI para validar Compose y scripts
