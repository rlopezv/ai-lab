ifneq (,$(wildcard .env))
include .env
export
endif

COMPOSE=docker compose --env-file .env

BASE=-f compose/base/network.compose.yml

OLLAMA=-f compose/inference/ollama.compose.yml
WEBUI=-f compose/inference/open-webui.compose.yml
VLLM=-f compose/inference/vllm.compose.yml

QDRANT=-f compose/rag/qdrant.compose.yml
POSTGRES=-f compose/rag/postgres-pgvector.compose.yml
REDIS=-f compose/rag/redis.compose.yml
MINIO=-f compose/rag/minio.compose.yml
RAGAPI=-f compose/rag/rag-api.compose.yml

JUPYTER=-f compose/apps/jupyter.compose.yml
MLFLOW=-f compose/apps/mlflow.compose.yml

PROM=-f compose/monitoring/prometheus.compose.yml
GRAFANA=-f compose/monitoring/grafana.compose.yml
CADVISOR=-f compose/monitoring/cadvisor.compose.yml
DCGM=-f compose/monitoring/dcgm-exporter.compose.yml

.PHONY: init check-gpu up-chat up-rag up-dev up-monitoring up-all up-vllm down ps logs pull-models ingest-sample query-sample clean

init:
	bash scripts/init-dirs.sh
	docker network inspect $${AI_LAB_NETWORK:-ai-lab-net} >/dev/null 2>&1 || docker network create $${AI_LAB_NETWORK:-ai-lab-net}

check-gpu:
	bash scripts/check-gpu.sh

up-chat: init
	${COMPOSE} $(BASE) $(OLLAMA) $(WEBUI) up -d

up-rag: init
	${COMPOSE} $(BASE) $(OLLAMA) $(WEBUI) $(QDRANT) $(POSTGRES) $(REDIS) $(MINIO) $(RAGAPI) up -d --build

up-dev: init
	${COMPOSE} $(BASE) $(JUPYTER) $(MLFLOW) up -d

up-monitoring: init
	${COMPOSE} $(BASE) $(PROM) $(GRAFANA) $(CADVISOR) $(DCGM) up -d

up-vllm: init
	${COMPOSE} $(BASE) $(VLLM) up -d

up-all: init
	${COMPOSE} $(BASE) $(OLLAMA) $(WEBUI) $(QDRANT) $(POSTGRES) $(REDIS) $(MINIO) $(RAGAPI) $(JUPYTER) $(MLFLOW) $(PROM) $(GRAFANA) $(CADVISOR) up -d --build

down:
	${COMPOSE} $(BASE) $(OLLAMA) $(WEBUI) $(VLLM) $(QDRANT) $(POSTGRES) $(REDIS) $(MINIO) $(RAGAPI) $(JUPYTER) $(MLFLOW) $(PROM) $(GRAFANA) $(CADVISOR) $(DCGM) down

ps:
	docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"

logs:
	${COMPOSE} $(BASE) $(OLLAMA) $(WEBUI) $(QDRANT) $(POSTGRES) $(REDIS) $(MINIO) $(RAGAPI) logs -f --tail=120

pull-models:
	bash scripts/pull-models-ollama.sh

down-chat:
	$(COMPOSE) $(BASE) $(OLLAMA) $(WEBUI) down

down-rag:
	$(COMPOSE) $(BASE) $(OLLAMA) $(WEBUI) $(QDRANT) $(POSTGRES) $(REDIS) $(MINIO) $(RAGAPI) down

down-dev:
	$(COMPOSE) $(BASE) $(JUPYTER) $(MLFLOW) down

down-monitoring:
	$(COMPOSE) $(BASE) $(PROM) $(GRAFANA) $(CADVISOR) $(DCGM) down

down-vllm:
	$(COMPOSE) $(BASE) $(VLLM) down
	
ingest-sample:
	python examples/rag-qdrant/ingest_folder.py --folder sample-docs

query-sample:
	python examples/rag-qdrant/query.py "¿Qué contiene este laboratorio?"

clean:
	bash scripts/clean-docker.sh
