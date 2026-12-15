PYTHON ?= $(if $(wildcard .venv/bin/python),.venv/bin/python,python3)
export PYTHON_BIN ?= $(PYTHON)
export HF_HOME ?= $(CURDIR)/backend/.artifacts/huggingface
export TOKENIZERS_PARALLELISM ?= false
EVAL_SPLIT ?= dev
EVAL_DIR ?= backend/.artifacts/eval
REPORT_DIR ?= $(EVAL_DIR)
CLARIFICATION_MODEL ?= $(REPORT_DIR)/clarification-model.json
LOCAL_STRATEGIES ?= keyword bm25 bm25-rules dense cross image hybrid filtered rules
OFFLINE_ENV = USE_MOCK_OPENAI=true HF_HUB_OFFLINE=1 OMP_NUM_THREADS=$${OMP_NUM_THREADS:-4}
LTR_RUN = LTR_PYTHON="$(PYTHON)" $(OFFLINE_ENV) ./scripts/ltr-python.sh
LTR_REPEATS ?= 3
LTR_SERVING ?= ltr-guarded
PLANNER_ARGS ?=
API_REPEATS ?= 3
API_CONCURRENCY ?= 4
API_BENCH = -m eval.benchmark_api --repeats $(API_REPEATS) --concurrency $(API_CONCURRENCY)
LOCAL_SERVER = BACKEND_HOST=127.0.0.1 FRONTEND_HOST=127.0.0.1 VITE_BACKEND_URL=http://127.0.0.1:8000 ALLOWED_ORIGINS=http://127.0.0.1:3000,http://localhost:3000 HF_HUB_OFFLINE=1 BUILD_INDEXES_ON_RUN=false
NPM ?= npm
KAGGLE_MAX_PRODUCTS ?= 1200
KAGGLE_MAX_PER_ARTICLE ?= 60
KAGGLE_MIN_ARTICLE_COUNT ?= 20
KAGGLE_SAMPLE_SEED ?= 42

.PHONY: eval-unseen install-core check-eval-data eval-data eval-local eval-legacy build-local-indexes dev-local
.PHONY: install-ltr test-ltr train-ltr eval-ltr verify-ltr dev-ltr check-ltr-data
.PHONY: eval-agent eval-agent-local eval-agent-ltr check-agent-search dev-openai-ltr test-agent-stack
.PHONY: eval-planner eval-planner-local download-planner eval-planner-qwen eval-planner-openai verify-planner
.PHONY: eval-agent-photos verify-agent-photos eval-planner-audit
.PHONY: check-category-data eval-category-dev eval-category-test eval-category-masked eval-category-api eval-category verify-category
.PHONY: check-clarification-data train-clarification eval-clarification verify-clarification
.PHONY: train-personalization eval-personalization eval-memory download-retail eval-retail verify-personalization dev-personalized
.PHONY: eval-bundles eval-basket-completion verify-bundles check-bundle-replicas
.PHONY: dev-redis dev-redis-ltr test-redis test-all check-replicas check-replicas-ltr bench-api bench-api-redis verify-api
.PHONY: docker-check docker-up-ltr docker-monitor docker-smoke
.PHONY: install install-backend install-frontend prepare-catalog prepare-catalog-small prepare-catalog-large build-indexes rebuild-indexes test eval eval-debug backend backend-reload frontend dev dev-reload dev-bootstrap docker-build docker-build-nobuildkit docker-up docker-down run

install: install-backend install-frontend

install-core:
	$(PYTHON) -m pip install -r requirements-core.txt

install-backend:
	$(PYTHON) -m pip install -r requirements.txt

install-ltr:
	$(PYTHON) -m pip install -r requirements-ltr.txt

install-frontend:
	cd frontend && $(NPM) ci

prepare-catalog:
	$(PYTHON) -m backend.prepare_kaggle_catalog --max-products $(KAGGLE_MAX_PRODUCTS) --max-per-article $(KAGGLE_MAX_PER_ARTICLE) --min-article-count $(KAGGLE_MIN_ARTICLE_COUNT) --seed $(KAGGLE_SAMPLE_SEED)

prepare-catalog-small:
	$(PYTHON) -m backend.prepare_kaggle_catalog --max-products 400 --max-per-article 25 --min-article-count 20 --seed $(KAGGLE_SAMPLE_SEED)

prepare-catalog-large:
	$(PYTHON) -m backend.prepare_kaggle_catalog --max-products 2500 --max-per-article 100 --min-article-count 20 --seed $(KAGGLE_SAMPLE_SEED)

build-indexes:
	$(PYTHON) -m backend.build_indexes

rebuild-indexes:
	$(PYTHON) -m backend.build_indexes --force

test:
	PYTHONPATH=. $(PYTHON) -m unittest discover -s tests -v

test-ltr:
	PYTHONPATH=. RUN_LTR_INTEGRATION=1 $(LTR_RUN) -m unittest discover -s tests -v

test-agent-stack: build-local-indexes
	RUN_AGENT_INTEGRATION=1 RUN_LTR_INTEGRATION=1 $(LTR_RUN) -m unittest discover -s tests -v

test-redis:
	$(PYTHON) scripts/with_redis.py $(PYTHON) -m unittest discover -s tests -p test_shared_session.py -v

test-all: build-local-indexes
	RUN_AGENT_INTEGRATION=1 RUN_LTR_INTEGRATION=1 LTR_PYTHON="$(PYTHON)" $(OFFLINE_ENV) $(PYTHON) scripts/with_redis.py ./scripts/ltr-python.sh -m unittest discover -s tests -v

check-replicas: build-local-indexes
	$(OFFLINE_ENV) $(PYTHON) scripts/with_redis.py $(PYTHON) -m eval.check_replicas --output $(EVAL_DIR)/replicas-rules.json

check-replicas-ltr: build-local-indexes
	LTR_PYTHON="$(PYTHON)" $(OFFLINE_ENV) $(PYTHON) scripts/with_redis.py ./scripts/ltr-python.sh -m eval.check_replicas --ranker ltr-guarded --output $(EVAL_DIR)/replicas-ltr.json

bench-api: build-local-indexes
	$(OFFLINE_ENV) $(PYTHON) $(API_BENCH) --output $(EVAL_DIR)/api-local.json --report $(REPORT_DIR)/api-local.md

bench-api-redis: build-local-indexes
	$(OFFLINE_ENV) $(PYTHON) scripts/with_redis.py $(PYTHON) $(API_BENCH) --redis --output $(EVAL_DIR)/api-redis.json --report $(REPORT_DIR)/api-redis.md

verify-api:
	$(PYTHON) -m eval.benchmark_api --verify

eval-data:
	$(PYTHON) -m eval.build_queries

check-eval-data:
	$(PYTHON) -m eval.build_queries --check

eval: check-eval-data
	$(PYTHON) -m eval.eval_retrieval --split $(EVAL_SPLIT) --modes text --strategies keyword bm25 bm25-rules --warmup --output $(EVAL_DIR)/lexical-$(EVAL_SPLIT).json

eval-agent:
	USE_MOCK_OPENAI=true $(PYTHON) -m eval.eval_agent --profile lexical --output $(EVAL_DIR)/agent-lexical.json --report $(REPORT_DIR)/agent-lexical.md
	USE_MOCK_OPENAI=true $(PYTHON) -m eval.agent_search --profile lexical --output $(EVAL_DIR)/agent-search-lexical.json

check-agent-search: check-eval-data build-local-indexes
	USE_MOCK_OPENAI=true HF_HUB_OFFLINE=1 OMP_NUM_THREADS=$${OMP_NUM_THREADS:-4} $(PYTHON) -m eval.agent_search --profile rules --output $(EVAL_DIR)/agent-search-rules.json
	$(LTR_RUN) -m eval.agent_search --profile ltr-guarded --output $(EVAL_DIR)/agent-search-ltr.json

eval-agent-local: build-local-indexes
	USE_MOCK_OPENAI=true HF_HUB_OFFLINE=1 OMP_NUM_THREADS=$${OMP_NUM_THREADS:-4} $(PYTHON) -m eval.eval_agent --profile rules --output $(EVAL_DIR)/agent-local.json --report $(REPORT_DIR)/agent-local.md

eval-agent-ltr: build-local-indexes
	$(LTR_RUN) -m eval.eval_agent --profile ltr-guarded --output $(EVAL_DIR)/agent-ltr.json --report $(REPORT_DIR)/agent-ltr.md

eval-planner:
	$(OFFLINE_ENV) $(PYTHON) -m eval.planner_benchmark --output $(EVAL_DIR)/planner-lexical.jsonl

eval-planner-local: build-local-indexes
	$(LTR_RUN) -m eval.planner_benchmark --profile ltr-guarded --output $(REPORT_DIR)/planner-local.jsonl

download-planner:
	HF_HUB_DISABLE_XET=1 HF_HUB_DOWNLOAD_TIMEOUT=120 $(PYTHON) -c "from eval.planner_models import download; print(download())"

eval-planner-qwen: build-local-indexes
	$(LTR_RUN) -m eval.planner_benchmark --provider qwen --profile ltr-guarded --output $(REPORT_DIR)/planner-qwen.jsonl $(PLANNER_ARGS)

eval-planner-audit: build-local-indexes
	$(LTR_RUN) -m eval.planner_benchmark --provider qwen --profile ltr-guarded --suite audit --output $(REPORT_DIR)/planner-audit.jsonl $(PLANNER_ARGS)

eval-planner-openai: build-local-indexes
	$(LTR_RUN) -m eval.planner_benchmark --provider openai --profile ltr-guarded --output $(EVAL_DIR)/planner-openai.jsonl $(PLANNER_ARGS)

verify-planner:
	$(OFFLINE_ENV) $(PYTHON) -m eval.planner_benchmark --verify --output eval/results/planner-qwen-first.jsonl
	$(OFFLINE_ENV) $(PYTHON) -m eval.planner_benchmark --verify --output eval/results/planner-qwen.jsonl
	$(OFFLINE_ENV) $(PYTHON) -m eval.planner_benchmark --verify --output eval/results/planner-audit.jsonl

eval-agent-photos: check-ltr-data
	$(LTR_RUN) -m eval.agent_photos --dir $(REPORT_DIR)

verify-agent-photos:
	$(OFFLINE_ENV) $(PYTHON) -m eval.agent_photos --dir eval/results --verify

check-category-data: check-ltr-data
	$(OFFLINE_ENV) $(PYTHON) -m eval.build_category_edits --check

eval-category-dev: check-category-data
	$(LTR_RUN) -m eval.category_benchmark --split dev --dir $(REPORT_DIR)

eval-category-test: check-category-data
	$(LTR_RUN) -m eval.category_benchmark --split test --dir $(REPORT_DIR)

eval-category-masked: check-ltr-data
	$(LTR_RUN) -m eval.category_benchmark --split masked --dir $(REPORT_DIR)

eval-category-api: eval-category-test
	$(LTR_RUN) -m eval.category_api --dir $(REPORT_DIR)

eval-category: eval-category-dev eval-category-masked eval-category-api

verify-category:
	$(OFFLINE_ENV) $(PYTHON) -m eval.category_benchmark --split dev --dir eval/results --verify
	$(OFFLINE_ENV) $(PYTHON) -m eval.category_benchmark --split test --dir eval/results --verify
	$(OFFLINE_ENV) $(PYTHON) -m eval.category_benchmark --split masked --dir eval/results --verify
	$(OFFLINE_ENV) $(PYTHON) -m eval.category_api --dir eval/results --verify

check-clarification-data: check-category-data
	$(OFFLINE_ENV) $(PYTHON) -m eval.build_category_edits --audit --check

train-clarification: check-clarification-data
	$(LTR_RUN) -m eval.clarification_replay --split dev --dir $(REPORT_DIR)
	$(OFFLINE_ENV) $(PYTHON) -m eval.clarification_model --dir $(REPORT_DIR) --output $(CLARIFICATION_MODEL)

eval-clarification: train-clarification
	$(LTR_RUN) -m eval.clarification_replay --split test --dir $(REPORT_DIR)
	CLARIFICATION_MODEL_PATH="$(CLARIFICATION_MODEL)" $(LTR_RUN) -m eval.clarification_replay --split audit --dir $(REPORT_DIR)
	CLARIFICATION_MODEL_PATH="$(CLARIFICATION_MODEL)" $(OFFLINE_ENV) $(PYTHON) -m eval.clarification_report --dir $(REPORT_DIR)

verify-clarification:
	CLARIFICATION_MODEL_PATH=backend/data/clarification.json $(OFFLINE_ENV) $(PYTHON) -m eval.clarification_report --dir eval/results --verify

train-personalization: check-ltr-data
	$(LTR_RUN) -m eval.preference_benchmark --train-only

eval-personalization: check-ltr-data
	$(LTR_RUN) -m eval.preference_benchmark --dir $(REPORT_DIR)
	$(LTR_RUN) -m eval.memory_replay --dir $(REPORT_DIR)

eval-memory: check-ltr-data
	$(LTR_RUN) -m eval.memory_replay --dir $(REPORT_DIR)

download-retail:
	$(PYTHON) -m eval.retail_data

eval-retail:
	$(LTR_RUN) -m eval.retail_benchmark --dir $(REPORT_DIR)

verify-personalization:
	$(OFFLINE_ENV) $(PYTHON) -m eval.preference_benchmark --dir eval/results --verify
	$(OFFLINE_ENV) $(PYTHON) -m eval.memory_replay --dir eval/results --verify
	$(OFFLINE_ENV) $(PYTHON) -m eval.retail_benchmark --dir eval/results --verify

eval-bundles: check-ltr-data
	$(LTR_RUN) -m eval.bundle_benchmark --dir $(REPORT_DIR)
	$(LTR_RUN) -m eval.bundle_replay --dir $(REPORT_DIR)

eval-basket-completion:
	$(LTR_RUN) -m eval.basket_completion --dir $(REPORT_DIR)

check-bundle-replicas: check-ltr-data
	PERSONALIZATION_POLICY=profile LTR_PYTHON="$(PYTHON)" $(OFFLINE_ENV) $(PYTHON) scripts/with_redis.py ./scripts/ltr-python.sh -m eval.bundle_replay --dir eval/results --replicas

verify-bundles:
	$(OFFLINE_ENV) $(PYTHON) -m eval.bundle_benchmark --dir eval/results --verify
	$(OFFLINE_ENV) $(PYTHON) -m eval.bundle_replay --dir eval/results --verify
	$(OFFLINE_ENV) $(PYTHON) -m eval.basket_completion --dir eval/results --verify

build-local-indexes:
	USE_MOCK_OPENAI=true $(PYTHON) -m backend.build_indexes

check-ltr-data: check-eval-data build-local-indexes
	$(PYTHON) -m eval.build_unseen --check

train-ltr: check-ltr-data
	$(LTR_RUN) -m eval.train_ltr --report $(REPORT_DIR)/ltr-dev.md

eval-ltr: check-ltr-data
	$(LTR_RUN) -m eval.eval_ltr --repeats $(LTR_REPEATS) --report $(REPORT_DIR)/ltr-test.md --output $(EVAL_DIR)/ltr-test.json
	$(PYTHON) -m eval.replay_ltr --export $(EVAL_DIR)/ltr-test.json --report $(REPORT_DIR)/ltr-test.md --predictions $(REPORT_DIR)/ltr-predictions.jsonl

verify-ltr:
	$(PYTHON) -m eval.replay_ltr

eval-local: check-eval-data build-local-indexes
	USE_MOCK_OPENAI=true HF_HUB_OFFLINE=1 $(PYTHON) -m eval.eval_retrieval --split $(EVAL_SPLIT) --strategies $(LOCAL_STRATEGIES) --warmup --output $(EVAL_DIR)/local-$(EVAL_SPLIT).json --report $(REPORT_DIR)/local-$(EVAL_SPLIT).md

eval-unseen: build-local-indexes
	$(PYTHON) -m eval.build_unseen --check
	USE_MOCK_OPENAI=true HF_HUB_OFFLINE=1 $(PYTHON) -m eval.eval_retrieval --queries eval/unseen.jsonl --split $(EVAL_SPLIT) --strategies image hybrid filtered rules --warmup --output $(EVAL_DIR)/unseen-$(EVAL_SPLIT).json --report $(REPORT_DIR)/unseen-$(EVAL_SPLIT).md

eval-legacy: build-local-indexes
	USE_MOCK_OPENAI=true HF_HUB_OFFLINE=1 $(PYTHON) -m eval.eval_retrieval --queries eval/queries.jsonl --strategies rules --warmup --output $(EVAL_DIR)/legacy.json

eval-debug: build-local-indexes
	USE_MOCK_OPENAI=true HF_HUB_OFFLINE=1 $(PYTHON) -m eval.eval_retrieval --queries eval/queries.jsonl --strategies rules --debug-query text_running_shoes --debug-query multimodal_running_from_formal --debug-query multimodal_basketball_from_sandal --debug-output $(EVAL_DIR)/debug.json

backend:
	$(PYTHON) -m uvicorn backend.main:app --host 0.0.0.0 --port 8000

backend-reload:
	$(PYTHON) -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload

frontend:
	cd frontend && $(NPM) run dev

dev:
	bash ./scripts/run.sh

dev-local: build-local-indexes
	$(LOCAL_SERVER) USE_MOCK_OPENAI=true bash ./scripts/run.sh

dev-redis:
	SESSION_BACKEND=redis $(PYTHON) scripts/with_redis.py $(MAKE) dev-local

dev-redis-ltr:
	SESSION_BACKEND=redis $(PYTHON) scripts/with_redis.py $(MAKE) dev-ltr

dev-ltr: build-local-indexes
	$(LTR_RUN) -c "from backend.ltr import get_ranker; get_ranker()"
	LTR_PYTHON="$(PYTHON)" LOCAL_RANKER=$(LTR_SERVING) ENABLE_RERANKING=true $(MAKE) dev-local PYTHON_BIN=./scripts/ltr-python.sh

dev-personalized:
	PERSONALIZATION_POLICY=$${PERSONALIZATION_POLICY:-visual} $(MAKE) dev-ltr LTR_SERVING=ltr-guarded

dev-openai-ltr: build-local-indexes
	$(LTR_RUN) -c "from backend.ltr import get_ranker; get_ranker()"
	USE_MOCK_OPENAI=false $(PYTHON) -c "from backend.embeddings import get_openai_client; get_openai_client()"
	$(LOCAL_SERVER) LTR_PYTHON="$(PYTHON)" PYTHON_BIN=./scripts/ltr-python.sh LOCAL_RANKER=$(LTR_SERVING) ENABLE_RERANKING=true USE_LOCAL_TEXT_EMBEDDINGS=true USE_MOCK_OPENAI=false bash ./scripts/run.sh

dev-bootstrap:
	PREPARE_CATALOG_ON_RUN=true bash ./scripts/run.sh

dev-reload:
	BACKEND_RELOAD=true bash ./scripts/run.sh

run: dev

docker-build:
	docker compose build

docker-build-nobuildkit:
	DOCKER_BUILDKIT=0 docker compose build

docker-up:
	docker compose up --build --wait

docker-up-ltr:
	docker compose -f docker-compose.yml -f deploy/compose.ltr.yml up --build --wait

docker-monitor:
	docker compose --profile monitoring up --build --wait
	$(PYTHON) scripts/smoke_deployment.py --monitoring

docker-check:
	docker compose --profile monitoring config --quiet
	docker compose -f docker-compose.yml -f deploy/compose.ltr.yml config --quiet

docker-smoke:
	$(PYTHON) scripts/smoke_deployment.py

docker-down:
	docker compose --profile monitoring down
