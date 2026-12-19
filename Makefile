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
.PHONY: eval-generalization verify-generalization train-policy test-policy test-policy-redis eval-transfer verify-transfer
.PHONY: eval-roles train-context eval-context eval-followup eval-planning eval-handoff eval-grounding eval-continuity eval-topics eval-retention eval-context-regression verify-context
.PHONY: check-transfer-versions eval-transfer-version check-topic-replicas check-triple-replicas check-interruption-replicas check-return-replicas check-revisit-replicas
.PHONY: eval-agent-photos verify-agent-photos eval-planner-audit eval-planner-decisions eval-planner-validation eval-planner-paraphrases eval-price-limits eval-price-limits-ltr dev-qwen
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

train-policy:
	$(LTR_RUN) -m eval.train_policy

train-context:
	$(LTR_RUN) -m scripts.rebuild_context --output "$(REPORT_DIR)/context-training/context_policy.npz"

INTENT_REBUILD = $(REPORT_DIR)/intent/context_policy.npz
.PHONY: train-intent train-roles train-binding eval-reopens verify-reopens check-reopen-replicas
.PHONY: train-ordinals verify-ordinals eval-ordinals eval-reopen-pilot eval-limits verify-limits verify-intervals check-limit-replicas
.PHONY: train-review eval-intervals check-interval-replicas verify-reviews
.PHONY: eval-reviews verify-transitions check-review-replicas
.PHONY: eval-navigation verify-navigation check-navigation-replicas
.PHONY: eval-journeys verify-journeys check-journey-replicas
.PHONY: eval-renewals verify-renewals check-renewal-replicas check-renewal-decisions check-renewal-memory
.PHONY: eval-references verify-references check-reference-replicas check-reference-decisions check-reference-memory
.PHONY: eval-depth verify-depth
.PHONY: eval-inventory verify-inventory check-inventory-replicas check-inventory-decisions
.PHONY: eval-evidence verify-evidence check-evidence-replicas check-evidence-decisions
.PHONY: eval-clauses verify-clauses check-clauses-replicas check-clause-decisions
.PHONY: eval-conditions verify-conditions check-conditions-replicas check-condition-decisions
.PHONY: eval-discourse verify-discourse check-discourse-replicas check-discourse-decisions
.PHONY: eval-pointers verify-pointers check-pointer-replicas check-pointer-decisions
.PHONY: eval-itineraries verify-itineraries check-itinerary-replicas check-itinerary-decisions check-itinerary-memory
.PHONY: eval-boundaries verify-switches check-boundary-replicas
.PHONY: eval-transitions verify-boundaries check-transition-replicas eval-chat verify-chat eval-detours verify-detours
# Bound per-process CPU use by default for the local policy experiments.
SERIAL_POLICY_TARGETS = eval-inventory verify-inventory check-inventory-replicas check-inventory-decisions \
    eval-evidence verify-evidence check-evidence-replicas check-evidence-decisions \
    eval-clauses verify-clauses check-clauses-replicas check-clause-decisions \
    eval-conditions verify-conditions check-conditions-replicas check-condition-decisions \
    eval-discourse verify-discourse check-discourse-replicas check-discourse-decisions \
    eval-pointers verify-pointers check-pointer-replicas check-pointer-decisions \
    eval-depth verify-depth eval-itineraries verify-itineraries check-itinerary-replicas check-itinerary-decisions check-itinerary-memory \
    eval-references verify-references check-reference-replicas check-reference-decisions check-reference-memory \
    eval-renewals verify-renewals check-renewal-replicas check-renewal-decisions check-renewal-memory \
    eval-journeys verify-journeys check-journey-replicas \
    eval-navigation verify-navigation check-navigation-replicas \
    eval-boundaries verify-switches check-boundary-replicas \
    eval-transitions verify-boundaries check-transition-replicas eval-chat verify-chat eval-detours verify-detours \
    test-policy test-policy-redis train-context train-roles train-intent train-binding train-ordinals train-review \
    eval-bindings eval-reopens eval-reopen-pilot eval-ordinals eval-limits eval-intervals eval-reviews \
    verify-bindings verify-reopens verify-ordinals verify-limits verify-intervals verify-reviews verify-transitions \
    check-binding-replicas check-reopen-replicas check-limit-replicas check-interval-replicas check-review-replicas
$(SERIAL_POLICY_TARGETS): export OMP_NUM_THREADS ?= 1
$(SERIAL_POLICY_TARGETS): export VECLIB_MAXIMUM_THREADS ?= 1
$(SERIAL_POLICY_TARGETS): export OPENBLAS_NUM_THREADS ?= 1
$(SERIAL_POLICY_TARGETS): export MKL_NUM_THREADS ?= 1
$(SERIAL_POLICY_TARGETS): export NUMEXPR_NUM_THREADS ?= 1

train-binding:
	$(LTR_RUN) -m scripts.replay_bindings --rebuild "$(REPORT_DIR)/binding/context_policy.npz"
	$(PYTHON) -m scripts.check_intent_rebuild --binding "$(REPORT_DIR)/binding/context_policy.npz"

train-review:
	$(LTR_RUN) -m eval.train_review --output "$(REPORT_DIR)/training/review_policy.npz" --compare

train-ordinals:
	$(LTR_RUN) -m eval.train_ordinals --output "$(REPORT_DIR)/training/ordinal_policy.npz" --compare

train-intent:
	$(LTR_RUN) -m scripts.replay_filter_release returns --rebuild-intent "$(INTENT_REBUILD)"
	$(PYTHON) -m scripts.check_intent_rebuild "$(INTENT_REBUILD)"

train-roles:
	$(LTR_RUN) -m scripts.rebuild_context --roles-only --output "$(REPORT_DIR)/roles-training/context_policy.npz"

test-policy:
	RUN_QWEN_INTEGRATION=1 $(LTR_RUN) -m unittest tests.test_grounding tests.test_pointers tests.test_discourse tests.test_discourse_eval tests.test_conditions tests.test_conditions_eval tests.test_clauses tests.test_clauses_eval tests.test_evidence tests.test_evidence_eval tests.test_inventory tests.test_inventory_eval -v
	RUN_QWEN_INTEGRATION=1 $(LTR_RUN) -m unittest discover -s tests -p test_itineraries.py -v
	RUN_QWEN_INTEGRATION=1 $(LTR_RUN) -m unittest discover -s tests -p test_references.py -v
	RUN_QWEN_INTEGRATION=1 $(LTR_RUN) -m unittest discover -s tests -p test_renewals.py -v
	RUN_QWEN_INTEGRATION=1 $(LTR_RUN) -m unittest discover -s tests -p test_journeys.py -v
	RUN_QWEN_INTEGRATION=1 $(LTR_RUN) -m unittest discover -s tests -p test_switches.py -v
	$(LTR_RUN) -m unittest discover -s tests -p test_review.py -v
	$(LTR_RUN) -m unittest discover -s tests -p test_transitions.py -v
	$(LTR_RUN) -m unittest discover -s tests -p test_ordinals.py -v
	$(LTR_RUN) -m unittest discover -s tests -p test_reopen_study.py -v
	$(LTR_RUN) -m unittest discover -s tests -p test_binding_study.py -v
	$(LTR_RUN) -m unittest discover -s tests -p test_category_pages.py -v
	RUN_QWEN_INTEGRATION=1 $(LTR_RUN) -m unittest discover -s tests -p test_model_policy.py -v
	$(LTR_RUN) -m unittest discover -s tests -p test_retention.py -v
	RUN_QWEN_INTEGRATION=1 $(LTR_RUN) -m unittest discover -s tests -p 'test_context_*.py' -v

test-policy-redis: build-local-indexes
	RUN_QWEN_INTEGRATION=1 RUN_LTR_INTEGRATION=1 LTR_PYTHON="$(PYTHON)" $(OFFLINE_ENV) $(PYTHON) scripts/with_redis.py ./scripts/ltr-python.sh -m unittest discover -s tests -p test_context_topics.py -k alternating_real -v

check-triple-replicas: REPLICA_SAMPLE = --triples
check-interruption-replicas: REPLICA_SAMPLE = --interruptions
check-return-replicas: REPLICA_SAMPLE = --returns
check-revisit-replicas: REPLICA_SAMPLE = --revisits
.PHONY: check-binding-replicas
check-binding-replicas: REPLICA_SAMPLE = --bindings
check-limit-replicas: REPLICA_SAMPLE = --reopens
REPLICA_RUN = SESSION_BACKEND=redis LTR_PYTHON="$(PYTHON)" $(OFFLINE_ENV) $(PYTHON) scripts/with_redis.py ./scripts/ltr-python.sh -m
check-topic-replicas check-triple-replicas check-interruption-replicas check-return-replicas check-revisit-replicas check-binding-replicas check-limit-replicas: build-local-indexes
	$(REPLICA_RUN) scripts.replay_limits --replicas $(if $(REPLICA_SAMPLE),$(patsubst --%,%,$(REPLICA_SAMPLE)),topics)

check-interval-replicas: build-local-indexes
	$(REPLICA_RUN) scripts.replay_intervals --replicas

check-review-replicas: build-local-indexes
	$(REPLICA_RUN) scripts.replay_reviews --replicas

check-transition-replicas: build-local-indexes
	$(REPLICA_RUN) scripts.replay_transitions --replicas

check-journey-replicas: build-local-indexes
	$(REPLICA_RUN) eval.journeys --replicas

check-renewal-replicas: build-local-indexes
	$(REPLICA_RUN) eval.journeys --renewals --replicas

check-renewal-decisions: build-local-indexes
	$(LTR_RUN) -m eval.journeys --renewals --decisions

check-renewal-memory: build-local-indexes
	$(LTR_RUN) -m eval.journeys --renewals --memory "$(REPORT_DIR)/renewal-memory"

check-reference-replicas: build-local-indexes
	$(REPLICA_RUN) eval.journeys --references --replicas

check-reference-decisions: build-local-indexes
	$(LTR_RUN) -m eval.journeys --references --decisions

check-reference-memory: build-local-indexes
	$(LTR_RUN) -m eval.journeys --references --memory "$(REPORT_DIR)/reference-memory"

check-itinerary-replicas: build-local-indexes
	$(REPLICA_RUN) eval.journeys --itineraries --replicas

check-itinerary-decisions: build-local-indexes
	$(LTR_RUN) -m eval.journeys --itineraries --decisions

check-itinerary-memory: build-local-indexes
	$(LTR_RUN) -m eval.journeys --itineraries --memory "$(REPORT_DIR)/itinerary-memory"

check-navigation-replicas: build-local-indexes
	$(REPLICA_RUN) eval.chat_sessions --navigation --replicas

check-boundary-replicas: build-local-indexes
	$(REPLICA_RUN) scripts.replay_boundaries --replicas

check-reopen-replicas: build-local-indexes
	$(REPLICA_RUN) eval.reopen_study --replicas

eval-context: build-local-indexes
	@test "$(abspath $(REPORT_DIR)/context)" != "$(abspath eval/results/context)" || { echo "Choose a REPORT_DIR outside the recorded study"; exit 1; }
	$(LTR_RUN) -m eval.context_study --dir $(REPORT_DIR)/context
	$(OFFLINE_ENV) $(PYTHON) -m eval.context_policy_report --dir $(REPORT_DIR)/context

eval-followup: build-local-indexes
	@test "$(abspath $(REPORT_DIR)/followup)" != "$(abspath eval/results/followup)" || { echo "Choose a REPORT_DIR outside the recorded study"; exit 1; }
	$(LTR_RUN) -m eval.context_study --followup --dir $(REPORT_DIR)/followup
	$(OFFLINE_ENV) $(PYTHON) -m eval.context_policy_report --followup --dir $(REPORT_DIR)/followup

eval-planning eval-handoff eval-grounding eval-continuity eval-topics eval-retention: STUDY = $(@:eval-%=%)
eval-planning eval-handoff eval-grounding eval-continuity eval-topics eval-retention: build-local-indexes
	@test "$(abspath $(REPORT_DIR)/$(STUDY))" != "$(abspath eval/results/$(STUDY))" || { echo "Choose a REPORT_DIR outside the recorded study"; exit 1; }
	$(LTR_RUN) -m eval.context_study --$(STUDY) --dir $(REPORT_DIR)/$(STUDY)
	$(OFFLINE_ENV) $(PYTHON) -m eval.context_policy_report --$(STUDY) --dir $(REPORT_DIR)/$(STUDY)
	$(OFFLINE_ENV) $(PYTHON) -m eval.planning_combinations --study $(STUDY) --dir $(REPORT_DIR)/$(STUDY)
	$(LTR_RUN) -m eval.planning_ablation --study $(STUDY) --dir $(REPORT_DIR)/$(STUDY)
	@if test "$(STUDY)" = retention; then $(LTR_RUN) -m eval.topic_routing --retention --dir $(REPORT_DIR)/$(STUDY); fi
	@if test "$(STUDY)" = topics; then $(LTR_RUN) -m eval.topic_routing --dir $(REPORT_DIR)/$(STUDY); fi
	@if test "$(STUDY)" != planning; then $(OFFLINE_ENV) $(PYTHON) -m scripts.plot_planner --study $(STUDY) --dir $(REPORT_DIR)/$(STUDY); fi

.PHONY: eval-filters eval-triples eval-interruptions eval-returns eval-revisits eval-bindings verify-bindings
eval-bindings: build-local-indexes
	@test "$(abspath $(REPORT_DIR)/bindings)" != "$(abspath eval/results/bindings)" || { echo "Choose another report directory"; exit 1; }
	$(LTR_RUN) -m scripts.replay_bindings --dir "$(REPORT_DIR)/bindings"

verify-bindings:
	$(OFFLINE_ENV) $(PYTHON) -m scripts.replay_bindings --verify

eval-reopen-pilot: build-local-indexes
	$(LTR_RUN) -m scripts.replay_reopens --dir "$(REPORT_DIR)/reopens"

eval-ordinals: build-local-indexes
	$(LTR_RUN) -m scripts.replay_ordinals --dir "$(REPORT_DIR)/ordinals"

eval-limits: build-local-indexes
	$(LTR_RUN) -m scripts.replay_limits --dir "$(REPORT_DIR)/limits"

eval-intervals: build-local-indexes
	$(LTR_RUN) -m scripts.replay_intervals --dir "$(REPORT_DIR)/intervals"

eval-reviews: build-local-indexes
	$(LTR_RUN) -m scripts.replay_reviews --dir "$(REPORT_DIR)/reviews"

eval-transitions: build-local-indexes
	$(LTR_RUN) -m scripts.replay_transitions --dir "$(REPORT_DIR)/transitions"

eval-journeys: build-local-indexes
	$(LTR_RUN) -m eval.journeys --run "$(REPORT_DIR)/journeys"

eval-renewals: build-local-indexes
	$(LTR_RUN) -m eval.journeys --renewals --run "$(REPORT_DIR)/renewals"

eval-references: build-local-indexes
	$(LTR_RUN) -m eval.journeys --references --run "$(REPORT_DIR)/references"

eval-inventory: build-local-indexes
	$(LTR_RUN) -m eval.inventory --run "$(REPORT_DIR)/inventory"

check-inventory-decisions: build-local-indexes
	$(LTR_RUN) -m scripts.check_inventory_decisions --record "$(REPORT_DIR)/inventory-decisions"

check-inventory-replicas: build-local-indexes
	$(REPLICA_RUN) eval.inventory --replicas

verify-inventory:
	$(OFFLINE_ENV) $(PYTHON) -m eval.inventory --verify
	$(OFFLINE_ENV) $(PYTHON) -m scripts.check_inventory_decisions --verify
	$(OFFLINE_ENV) $(PYTHON) -m unittest tests.test_inventory tests.test_inventory_eval -q

eval-evidence: build-local-indexes
	$(LTR_RUN) -m eval.evidence --run "$(REPORT_DIR)/evidence"

check-evidence-decisions: build-local-indexes
	$(LTR_RUN) -m scripts.check_evidence_decisions --record "$(REPORT_DIR)/evidence-decisions"

check-evidence-replicas: build-local-indexes
	$(REPLICA_RUN) eval.evidence --replicas

verify-evidence:
	$(OFFLINE_ENV) $(PYTHON) -m eval.evidence --verify
	$(OFFLINE_ENV) $(PYTHON) -m scripts.check_evidence_decisions --verify
	$(OFFLINE_ENV) $(PYTHON) -m unittest tests.test_evidence tests.test_evidence_eval -q

eval-clauses: build-local-indexes
	$(LTR_RUN) -m eval.clauses --run "$(REPORT_DIR)/clauses"

check-clause-decisions: build-local-indexes
	$(LTR_RUN) -m scripts.check_clause_decisions --record "$(REPORT_DIR)/clause-decisions"

check-clauses-replicas: build-local-indexes
	$(REPLICA_RUN) eval.clauses --replicas

verify-clauses:
	$(OFFLINE_ENV) $(PYTHON) -m eval.clauses --verify
	$(OFFLINE_ENV) $(PYTHON) -m scripts.check_clause_decisions --verify
	$(OFFLINE_ENV) $(PYTHON) -m unittest tests.test_clauses tests.test_clauses_eval -q

eval-conditions: build-local-indexes
	$(LTR_RUN) -m eval.conditions --run "$(REPORT_DIR)/conditions"

check-condition-decisions: build-local-indexes
	$(LTR_RUN) -m scripts.check_condition_decisions --record "$(REPORT_DIR)/condition-decisions"

check-conditions-replicas: build-local-indexes
	$(REPLICA_RUN) eval.conditions --replicas

verify-conditions:
	$(OFFLINE_ENV) $(PYTHON) -m eval.conditions --verify
	$(OFFLINE_ENV) $(PYTHON) -m scripts.check_condition_decisions --verify
	$(OFFLINE_ENV) $(PYTHON) -m unittest tests.test_conditions tests.test_conditions_eval -q

eval-discourse: build-local-indexes
	$(LTR_RUN) -m eval.discourse --run "$(REPORT_DIR)/discourse"

check-discourse-decisions: build-local-indexes
	$(LTR_RUN) -m scripts.check_discourse_decisions --record "$(REPORT_DIR)/discourse-decisions"

check-discourse-replicas: build-local-indexes
	$(REPLICA_RUN) eval.discourse --replicas

verify-discourse:
	$(OFFLINE_ENV) $(PYTHON) -m eval.discourse --verify
	$(OFFLINE_ENV) $(PYTHON) -m scripts.check_discourse_decisions --verify
	$(OFFLINE_ENV) $(PYTHON) -m unittest tests.test_discourse tests.test_discourse_eval -q

eval-pointers: build-local-indexes
	$(LTR_RUN) -m eval.pointers --run "$(REPORT_DIR)/pointers"

check-pointer-decisions: build-local-indexes
	$(LTR_RUN) -m scripts.check_pointer_decisions --record "$(REPORT_DIR)/pointer-decisions"

check-pointer-replicas: build-local-indexes
	$(REPLICA_RUN) eval.pointers --replicas

verify-pointers:
	$(OFFLINE_ENV) $(PYTHON) -m eval.pointers --verify
	$(OFFLINE_ENV) $(PYTHON) -m scripts.check_pointer_decisions --verify
	$(OFFLINE_ENV) $(PYTHON) -m unittest tests.test_grounding tests.test_pointers -q

eval-depth: build-local-indexes
	$(LTR_RUN) -m eval.depth_probe --run "$(REPORT_DIR)/depth"

verify-depth:
	$(OFFLINE_ENV) $(PYTHON) -m eval.depth_probe --verify

eval-itineraries: build-local-indexes
	$(LTR_RUN) -m eval.journeys --itineraries --run "$(REPORT_DIR)/itineraries"
	$(OFFLINE_ENV) $(PYTHON) -m scripts.plot_renewals --dir "$(REPORT_DIR)/itineraries"

eval-navigation: build-local-indexes
	$(LTR_RUN) -m eval.chat_sessions --navigation --run "$(REPORT_DIR)/navigation"

eval-detours: build-local-indexes
	$(LTR_RUN) -m eval.chat_sessions --detours --run "$(REPORT_DIR)/detours"

eval-chat: build-local-indexes
	$(LTR_RUN) -m eval.chat_sessions --run "$(REPORT_DIR)/chat"

eval-boundaries: build-local-indexes
	$(LTR_RUN) -m scripts.replay_boundaries --dir "$(REPORT_DIR)/boundaries"

eval-reopens: build-local-indexes
	@test "$(abspath $(REPORT_DIR)/switches)" != "$(abspath eval/results/switches)" || { echo "Choose another report directory"; exit 1; }
	$(LTR_RUN) -m eval.reopen_study --run all --dir "$(REPORT_DIR)/switches"
	$(LTR_RUN) -m eval.reopen_study --report --dir "$(REPORT_DIR)/switches"

verify-reopens: verify-ordinals verify-limits verify-intervals verify-reviews verify-transitions verify-boundaries verify-switches
	$(OFFLINE_ENV) $(PYTHON) -m scripts.replay_reopens --verify

verify-ordinals:
	$(OFFLINE_ENV) $(PYTHON) -m scripts.replay_ordinals --verify

verify-limits:
	$(OFFLINE_ENV) $(PYTHON) -m scripts.replay_limits --verify

verify-intervals:
	$(OFFLINE_ENV) $(PYTHON) -m scripts.replay_intervals --verify

verify-reviews:
	$(OFFLINE_ENV) $(PYTHON) -m scripts.replay_reviews --verify

verify-transitions:
	$(OFFLINE_ENV) $(PYTHON) -m scripts.replay_transitions --verify

verify-journeys:
	$(OFFLINE_ENV) $(PYTHON) -m eval.journeys --verify

verify-renewals:
	$(OFFLINE_ENV) $(PYTHON) -m eval.journeys --renewals --verify

verify-references:
	$(OFFLINE_ENV) $(PYTHON) -m eval.journeys --references --verify

verify-itineraries:
	$(OFFLINE_ENV) $(PYTHON) -m eval.journeys --itineraries --verify
	$(OFFLINE_ENV) $(PYTHON) -m unittest tests.test_renewal_replays -q
	$(OFFLINE_ENV) $(PYTHON) -m scripts.audit_renewal_memory --itineraries --verify
	$(OFFLINE_ENV) $(PYTHON) -m scripts.plot_renewals --verify

verify-navigation:
	$(OFFLINE_ENV) $(PYTHON) -m eval.chat_sessions --navigation --verify
	$(OFFLINE_ENV) $(PYTHON) -m unittest tests.test_navigation_analysis -q
	$(OFFLINE_ENV) $(PYTHON) -m scripts.inspect_navigation --with-continuity
	$(OFFLINE_ENV) $(PYTHON) -m eval.comparison_audit navigation --verify

verify-detours:
	$(OFFLINE_ENV) $(PYTHON) -m eval.chat_sessions --detours --verify
	$(OFFLINE_ENV) $(PYTHON) -m eval.comparison_audit detours --verify

verify-chat:
	$(OFFLINE_ENV) $(PYTHON) -m eval.chat_sessions --verify

verify-boundaries:
	$(OFFLINE_ENV) $(PYTHON) -m scripts.replay_boundaries --verify

verify-switches:
	$(OFFLINE_ENV) $(PYTHON) -m eval.reopen_study --verify

eval-revisits: build-local-indexes
	@test "$(abspath $(REPORT_DIR)/revisits)" != "$(abspath eval/results/revisits)" || { echo "Choose another report directory"; exit 1; }
	$(LTR_RUN) -m scripts.replay_filter_release revisits --dir $(REPORT_DIR)/revisits

eval-returns: build-local-indexes
	@test "$(abspath $(REPORT_DIR)/returns)" != "$(abspath eval/results/returns)" || { echo "Choose another report directory"; exit 1; }
	$(LTR_RUN) -m scripts.replay_filter_release returns --dir $(REPORT_DIR)/returns

eval-interruptions: build-local-indexes
	$(LTR_RUN) -m scripts.replay_filter_release interruptions --dir $(REPORT_DIR)/interruptions

eval-triples: build-local-indexes
	@test "$(abspath $(REPORT_DIR)/triples)" != "$(abspath eval/results/triples)" || { echo "Choose another report directory"; exit 1; }
	$(LTR_RUN) -m scripts.replay_filter_release triples --dir $(REPORT_DIR)/triples

eval-filters: build-local-indexes
	@test "$(abspath $(REPORT_DIR)/filters)" != "$(abspath eval/results/filters)" || { echo "Choose another report directory"; exit 1; }
	$(LTR_RUN) -m scripts.replay_filter_release filters --dir $(REPORT_DIR)/filters
	$(OFFLINE_ENV) $(PYTHON) -m scripts.plot_planner --study filters --dir $(REPORT_DIR)/filters

eval-roles: build-local-indexes
	@test "$(abspath $(REPORT_DIR)/roles)" != "$(abspath eval/results/roles)" || { echo "Choose a REPORT_DIR outside the recorded study"; exit 1; }
	$(LTR_RUN) -m eval.role_study --run all --dir $(REPORT_DIR)/roles
	$(OFFLINE_ENV) $(PYTHON) -m eval.role_study --report --dir $(REPORT_DIR)/roles

eval-context-regression: build-local-indexes
	@test "$(abspath $(REPORT_DIR)/retention)" != "$(abspath eval/results/retention)" || { echo "Choose a REPORT_DIR outside the recorded study"; exit 1; }
	$(LTR_RUN) -m eval.context_regression --retention --dir $(REPORT_DIR)/retention

verify-context: verify-bindings verify-reopens verify-chat verify-detours verify-navigation verify-journeys verify-renewals verify-references verify-itineraries verify-depth verify-pointers verify-discourse verify-conditions verify-clauses verify-evidence verify-inventory
	$(OFFLINE_ENV) $(PYTHON) -m eval.context_policy_report --verify
	$(OFFLINE_ENV) $(PYTHON) -m eval.context_regression --verify
	$(OFFLINE_ENV) $(PYTHON) -m eval.context_policy_report --followup --verify
	$(OFFLINE_ENV) $(PYTHON) -m eval.context_regression --followup --verify
	@set -e; for study in planning handoff grounding continuity topics retention; do \
		$(OFFLINE_ENV) $(PYTHON) -m eval.context_policy_report --$$study --verify; \
		$(OFFLINE_ENV) $(PYTHON) -m eval.context_regression --$$study --verify; \
		$(OFFLINE_ENV) $(PYTHON) -m eval.planning_combinations --study $$study --verify; \
		$(OFFLINE_ENV) $(PYTHON) -m eval.planning_ablation --study $$study --verify; \
	done
	$(OFFLINE_ENV) $(PYTHON) -m scripts.plot_planner --study handoff --verify
	$(OFFLINE_ENV) $(PYTHON) -m scripts.plot_planner --study grounding --verify
	$(OFFLINE_ENV) $(PYTHON) -m scripts.plot_planner --study continuity --verify
	$(OFFLINE_ENV) $(PYTHON) -m scripts.plot_planner --study topics --verify
	$(OFFLINE_ENV) $(PYTHON) -m scripts.plot_planner --study retention --verify
	$(OFFLINE_ENV) $(PYTHON) -m eval.topic_routing --verify
	$(OFFLINE_ENV) $(PYTHON) -m eval.topic_routing --retention --verify
	$(OFFLINE_ENV) $(PYTHON) -m scripts.check_topic_pairs --verify
	$(OFFLINE_ENV) $(PYTHON) -m eval.role_study --verify
	$(OFFLINE_ENV) $(PYTHON) -m scripts.replay_filter_release filters
	$(OFFLINE_ENV) $(PYTHON) -m scripts.plot_planner --study filters --verify
	$(OFFLINE_ENV) $(PYTHON) -m scripts.check_topic_triples --verify
	$(OFFLINE_ENV) $(PYTHON) -m scripts.replay_filter_release interruptions
	$(OFFLINE_ENV) $(PYTHON) -m scripts.replay_filter_release returns
	$(OFFLINE_ENV) $(PYTHON) -m scripts.replay_filter_release revisits

eval-transfer: build-local-indexes
	@test "$(abspath $(REPORT_DIR)/transfer)" != "$(abspath eval/results/transfer)" || { echo "Choose a REPORT_DIR outside the recorded study"; exit 1; }
	@set -e; for arm in qwen rules selective; do \
		$(LTR_RUN) -m eval.transfer --arm $$arm --dir $(REPORT_DIR)/transfer; \
		$(LTR_RUN) -m eval.transfer --arm $$arm --tasks eval/transfer_audit_tasks.jsonl --dir $(REPORT_DIR)/transfer/audit; \
		$(LTR_RUN) -m eval.transfer --arm $$arm --tasks eval/transfer_release_tasks.jsonl --dir $(REPORT_DIR)/transfer/release; \
		$(LTR_RUN) -m eval.transfer --arm $$arm --tasks eval/transfer_confirm_tasks.jsonl --dir $(REPORT_DIR)/transfer/confirm; \
		$(LTR_RUN) -m eval.transfer --arm $$arm --tasks eval/transfer_guard_tasks.jsonl --dir $(REPORT_DIR)/transfer/guard; \
		$(LTR_RUN) -m eval.transfer --arm $$arm --tasks eval/transfer_final_tasks.jsonl --dir $(REPORT_DIR)/transfer/final; \
	done
	$(OFFLINE_ENV) $(PYTHON) -m eval.transfer_report --dir $(REPORT_DIR)/transfer
	$(OFFLINE_ENV) $(PYTHON) -m eval.transfer_report --audit --dir $(REPORT_DIR)/transfer/audit
	$(OFFLINE_ENV) $(PYTHON) -m eval.transfer_report --release --dir $(REPORT_DIR)/transfer/release
	$(OFFLINE_ENV) $(PYTHON) -m eval.transfer_report --confirm --dir $(REPORT_DIR)/transfer/confirm
	$(OFFLINE_ENV) $(PYTHON) -m eval.transfer_report --guard --dir $(REPORT_DIR)/transfer/guard
	$(OFFLINE_ENV) $(PYTHON) -m eval.transfer_report --final --dir $(REPORT_DIR)/transfer/final
	$(LTR_RUN) -m eval.policy_ablation --dir $(REPORT_DIR)/transfer/audit
	$(LTR_RUN) -m eval.policy_ablation --final --dir $(REPORT_DIR)/transfer/final
	$(LTR_RUN) -m eval.policy_regression --dir $(REPORT_DIR)/transfer/scripts

verify-transfer:
	$(OFFLINE_ENV) $(PYTHON) -m eval.transfer_report --verify
	$(OFFLINE_ENV) $(PYTHON) -m eval.transfer_report --audit --verify
	$(OFFLINE_ENV) $(PYTHON) -m eval.transfer_report --release --verify
	$(OFFLINE_ENV) $(PYTHON) -m eval.transfer_report --confirm --verify
	$(OFFLINE_ENV) $(PYTHON) -m eval.transfer_report --guard --verify
	$(OFFLINE_ENV) $(PYTHON) -m eval.transfer_report --final --verify
	$(OFFLINE_ENV) $(PYTHON) -m eval.transfer_report --recheck --verify
	$(OFFLINE_ENV) $(PYTHON) -m eval.policy_ablation --verify
	$(OFFLINE_ENV) $(PYTHON) -m eval.policy_ablation --final --verify
	$(OFFLINE_ENV) $(PYTHON) -m eval.policy_regression --verify

check-transfer-versions:
	$(OFFLINE_ENV) $(PYTHON) -m eval.transfer_snapshot --check

TRANSFER_SUITE ?= final
TRANSFER_ARM ?= original-selective
eval-transfer-version: build-local-indexes
	$(LTR_RUN) -m eval.transfer_snapshot --suite $(TRANSFER_SUITE) --arm $(TRANSFER_ARM) --dir $(REPORT_DIR)/transfer/reproduction

eval-planner-qwen: build-local-indexes
	$(LTR_RUN) -m eval.planner_benchmark --provider qwen --profile ltr-guarded --output $(REPORT_DIR)/planner-qwen.jsonl $(PLANNER_ARGS)

eval-planner-audit: build-local-indexes
	$(LTR_RUN) -m eval.planner_benchmark --provider qwen --profile ltr-guarded --suite audit --output $(REPORT_DIR)/planner-audit.jsonl $(PLANNER_ARGS)

eval-planner-decisions: build-local-indexes
	$(LTR_RUN) -m eval.planner_benchmark --provider qwen --profile ltr-guarded --suite decisions --output $(REPORT_DIR)/planner-decisions.jsonl $(PLANNER_ARGS)

eval-planner-validation: build-local-indexes
	$(LTR_RUN) -m eval.planner_benchmark --provider qwen --profile ltr-guarded --suite validation --output $(REPORT_DIR)/planner-validation.jsonl $(PLANNER_ARGS)

eval-planner-paraphrases: check-eval-data build-local-indexes
	$(LTR_RUN) -m eval.planner_paraphrases --output $(REPORT_DIR)/planner-paraphrases.jsonl

eval-generalization: build-local-indexes
	@set -e; for policy in local selective hybrid model; do \
		$(LTR_RUN) -m eval.generalization --policy $$policy --dir $(REPORT_DIR)/generalization; \
	done
	$(LTR_RUN) -m eval.choice_probe --dir $(REPORT_DIR)/generalization
	$(OFFLINE_ENV) $(PYTHON) -m eval.generalization_report --dir $(REPORT_DIR)/generalization

verify-generalization:
	$(OFFLINE_ENV) $(PYTHON) -m eval.generalization_report --verify

eval-price-limits:
	$(OFFLINE_ENV) $(PYTHON) -m eval.price_limits --output $(EVAL_DIR)/price-limits.jsonl

eval-price-limits-ltr: build-local-indexes
	$(LTR_RUN) -m eval.price_limits --profile ltr-guarded --output $(REPORT_DIR)/prices-ltr.jsonl

eval-planner-openai: build-local-indexes
	$(LTR_RUN) -m eval.planner_benchmark --provider openai --profile ltr-guarded --output $(EVAL_DIR)/planner-openai.jsonl $(PLANNER_ARGS)

# CI uses the shipped replays. The optional verify-context suite also needs
# historical development recordings listed in docs/model-policy.md.
verify-planner: verify-generalization verify-transfer verify-inventory
	$(OFFLINE_ENV) $(PYTHON) -m eval.planner_benchmark --verify --output eval/results/planner-qwen-first.jsonl
	$(OFFLINE_ENV) $(PYTHON) -m eval.planner_benchmark --verify --output eval/results/planner-qwen.jsonl
	$(OFFLINE_ENV) $(PYTHON) -m eval.planner_benchmark --verify --output eval/results/planner-audit.jsonl
	$(OFFLINE_ENV) $(PYTHON) -m eval.decision_report --verify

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

dev-qwen:
	LOCAL_PLANNER=qwen PLANNER_ROUTING=model OMP_NUM_THREADS=$${OMP_NUM_THREADS:-4} $(MAKE) dev-ltr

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
