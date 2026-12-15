"""Bounded shopping tool loop shared by local and model-driven conversations."""

from __future__ import annotations

import base64
import io
import json
import logging
import re
from dataclasses import replace
from uuid import uuid4

from PIL import Image, ImageOps

from . import bundle_agent, clarification, memory
from . import shopping_responses as replies
from .config import get_settings
from .constraints import Constraints, is_generic_visual_query
from .dialogue import (
    CONVERSATION_MEMORY,
    Conversation,
    Search,
    conflict,
    merge_filters,
    remember,
    session_lock,
    without,
)
from .embeddings import (
    get_image_embedding,
    get_openai_client,
    resolve_catalog_image_path,
)
from .feedback import FEEDBACK_TOOLS, feedback_action
from .personalization import (
    clear_profile,
    default_profile,
    log_event,
    profile_for_query,
    save_profile,
)
from .planning import (
    SEARCH_TOOLS,
    Action,
    Planner,
    PlanRejected,
    local_action,
    model_action,
    model_messages,
    observation,
    openai_call,
    openai_completion,
    read_only,
    validate_plan,
)
from .retrieval import get_lexical_index, retrieve_products
from .shared_session import device_profile
from .shopping_language import Request, normalize, topic_terms

settings = get_settings()
logger = logging.getLogger(__name__)
__all__ = [
    "CONVERSATION_MEMORY",
    "get_agent_response",
    "process_catalog_image_query",
    "process_image_query",
    "process_multimodal_query",
]


def _model_errors() -> tuple[type[Exception], ...]:
    errors = (OSError, ValueError, TypeError, IndexError, AttributeError)
    try:
        from openai import OpenAIError
    except ImportError:
        return errors
    return (*errors, OpenAIError)


def get_product_by_id(product_id: str) -> dict | None:
    return get_lexical_index().by_id.get(str(product_id))


def get_planner() -> Planner | None:
    if settings.use_mock_openai:
        return None

    def propose(messages, tools):
        return openai_call(openai_completion(get_openai_client(), messages, tools))

    return Planner("openai", propose)


def _selected_products(content: str | None, candidates: list) -> list:
    match = re.search(r"\[.*?\]", content or "", flags=re.DOTALL)
    if not match:
        return []
    try:
        values = json.loads(match.group(0))
    except json.JSONDecodeError:
        return []
    if not isinstance(values, list):
        return []
    ids = {str(value) for value in values if type(value) in (int, str)}
    return [p for p in candidates if str(p["id"]) in ids]


def _inline_image(path: str) -> dict:
    # Re-encode a bounded preview without EXIF or a persistent remote file.
    buffer = io.BytesIO()
    with Image.open(path) as source:
        preview = ImageOps.exif_transpose(source).convert("RGB")
        preview.thumbnail((1024, 1024))
        preview.save(buffer, format="JPEG", quality=85)
    url = "data:image/jpeg;base64," + base64.b64encode(buffer.getvalue()).decode("ascii")
    return {"type": "input_image", "image_url": url, "detail": "auto"}


def refine_image_matches(original_img_path: str, candidates: list) -> list:
    try:
        reference = _inline_image(original_img_path)
    except OSError:
        logger.warning("Cannot prepare image for vision filtering")
        return []

    vision_content = [
        {
            "type": "input_text",
            "text": (
                "The user provided this image and some candidate product images. "
                "Identify which products are visually similar or match the style. "
                'Please return only an array of product IDs (e.g., ["p001", "p002"]).'
            ),
        },
        reference,
    ]
    shown = []
    for product in candidates:
        try:
            candidate_image_path = resolve_catalog_image_path(
                product.get("image_path") or product.get("image")
            )
            if not candidate_image_path:
                continue
            vision_content.append(_inline_image(candidate_image_path))
        except OSError:
            logger.warning("Could not prepare a candidate for vision filtering")
            continue
        shown.append(product)
        vision_content.append(
            {
                "type": "input_text",
                "text": (
                    f"{product['name']} (ID: {product['id']}) - {product['description']}. "
                    f"Features: {', '.join(product.get('features', []))}."
                ),
            }
        )
    if not shown:
        return []
    try:
        response = get_openai_client().responses.create(
            model=settings.chat_model,
            input=[{"role": "user", "content": vision_content}],
            store=False,
            timeout=settings.agent_timeout_seconds,
        )
        return _selected_products(response.output_text, shown)
    except _model_errors():
        logger.warning("Vision filtering failed, using retrieval results")
        return []


def _visual_reference(path: str):
    with Image.open(path) as image:
        return get_image_embedding(ImageOps.exif_transpose(image).convert("RGB"))


def _effective_query(topic: str, filters: Constraints) -> str:
    terms = [*sorted(filters.colors), *sorted(filters.brands), topic]
    for article in sorted(filters.subcategories):
        label = article.replace("_", " ")
        if label not in topic:
            terms.append(label)
    return " ".join(term for term in terms if term).strip()


def _relaxation(search: Search) -> str | None:
    """Only suggest a change that would actually admit a catalog item."""
    for slot in ("budget", "color", "brand", "stock"):
        relaxed = without(search.filters, slot)
        if relaxed != search.filters and any(
            pid != search.exclude_id and pid not in search.rejected and relaxed.matches(p)
            for pid, p in get_lexical_index().by_id.items()
        ):
            return slot
    return None


class ShoppingTurn:
    """One session snapshot. Bundle tools can fan out to at most four catalog queries."""

    def __init__(self, user_id: str, message: str):
        self.user_id = user_id
        self.state, self.profile = memory.snapshot(user_id)
        self.initial = self.state
        self.vocabulary = get_lexical_index().vocabulary
        count = len(self.state.visible)
        if self.state.pending == "category" and self.state.search:
            count = len(self.state.search.options)
        self.request = Request.parse(message, self.vocabulary, count, self.state.pending)
        self.model = get_planner()
        self.planner = self.model.name if self.model else "local"
        self.messages = []
        self.steps = []
        self.fallback = None
        self.write_profile = False
        self.defer_commit = False

    def commit(self, result):
        self.record_actions()
        state = self.state
        erase = (
            any(step["name"] == "forget_preferences" for step in self.steps) and not self.profile["paused"]
        )
        if device_profile.get():
            if (
                self.write_profile
                and not erase
                and (
                    not self.profile["epoch"]
                    or any(step["name"] in {"pause_memory", "resume_memory"} for step in self.steps)
                )
            ):
                self.profile["epoch"] = uuid4().hex
            state = replace(state, memory_epoch=self.profile["epoch"])
        if erase:
            clear_profile(self.user_id)
        elif self.write_profile:
            save_profile(self.user_id, self.profile)
        if "agent" not in result:
            return
        result["agent"]["turn"] = remember(
            self.user_id,
            state,
            self.request.raw or "[image attachment]",
            result["response"],
            private=bool(state.bundle)
            or result["type"] in {"memory", "preference", "bundle-clarification"},
        )

    def record_actions(self):
        """Log exposures only for a delivered page. Resolve feedback on the previous page."""
        state = self.state
        if memory.status(state, self.profile) not in {"device", "session"}:
            return
        before = self.initial
        for step in self.steps:
            name = step["name"]
            positions = step.get("positions", ())
            if step["status"] == "unavailable":
                continue
            if name in {"refine_visual_reference", "find_similar"} and positions:
                log_event(
                    self.profile,
                    before,
                    "like" if name == "refine_visual_reference" else "reference",
                    positions,
                )
            elif name == "reject_results":
                explicit = len(positions) == 1 and bool(self.request.refs)
                kind = (
                    "dislike"
                    if explicit and memory.DISLIKE.search(self.request.raw.lower().replace("’", "'"))
                    else "hide"
                )
                for pos in positions:
                    log_event(self.profile, before, kind, (pos,))
            elif name in {"correct_attribute", "confirm_category"}:
                log_event(self.profile, before, "correction")
            else:
                continue
            self.write_profile = True
        if state.visible and any(
            s["name"]
            in SEARCH_TOOLS
            | FEEDBACK_TOOLS
            | {"search_image", "search_multimodal", "accept_relaxation", "optimize_bundle"}
            and s.get("count")
            for s in self.steps
        ):
            log_event(self.profile, state, "impression")
            self.write_profile = True
        for step in self.steps:
            name = step["name"]
            if name in {"get_product_details", "compare_products"} and step["status"] == "ok":
                kind = "compare" if name == "compare_products" else "click"
                log_event(self.profile, state, kind, step["positions"])
                self.write_profile = True

    def plan(self, *, after_search: bool = False) -> Action:
        local = local_action(self.request, self.state, after_search=after_search)
        if (
            not after_search
            and local.name not in {"start_over", "read_only", "accept_relaxation", "decline"}
            and (feedback := feedback_action(self.request, self.state))
        ):
            self.planner = "local"
            return feedback
        # Confirmation and clearing context require the user's explicit words.
        if local.name in {"start_over", "decline", "accept_relaxation", "read_only"} or local.args.get(
            "field", ""
        ).startswith("relax_"):
            self.planner = "local"
        if not self.model or self.planner != self.model.name:
            return local
        if not self.messages:
            self.messages = model_messages(self.state, self.request)
        try:
            action, message = model_action(self.model, self.messages, self.state, after_search=after_search)
            validate_plan(action, local, self.request, self.state)
        except _model_errors() as exc:
            if not self.model.fallback:
                raise PlanRejected from exc
            logger.warning("Planner unavailable or invalid (%s), using local actions", type(exc).__name__)
            self.planner = "fallback"
            self.fallback = "planner"
            return local
        self.messages.append(message)
        return action

    def reply(self, kind: str, answer: str, products=(), *, selected=(), commit=True) -> dict:
        state = self.state
        if state.bundle:
            products = state.visible
        if state.pending == "preference":
            products = [state.visible[i - 1] for i in state.pair]
            selected = state.pair
        result = {
            "type": kind,
            "response": answer,
            "products": list(products),
            "agent": {
                "turn": state.turn,
                "planner": self.planner,
                "fallback": self.fallback,
                "steps": self.steps,
                "filters": state.public_filters(),
                "visual": bool(state.search and state.search.image_embedding is not None),
                "reference_id": state.search.exclude_id if state.search else None,
                "category_options": list(state.search.options) if state.pending == "category" else [],
                "visible_ids": [str(p["id"]) for p in state.visible],
                "focus": state.focus,
                "compared": list(state.compared),
                "selected": list(selected),
                "pending": state.pending,
                "suggestions": replies.suggestions(self.request, state, kind),
                "memory": memory.status(state, self.profile),
                "can_compare_styles": bool(
                    not state.pending
                    and memory.status(state, self.profile) in {"session", "device"}
                    and memory.pair_choices(state)
                ),
            },
        }
        if state.bundle:
            result["agent"]["bundle"] = bundle_agent.public(state.bundle, get_lexical_index().by_id)
        # Finish the answer before changing either local store. Redis stages
        # these writes until the outermost shopping call completes.
        if commit and not self.defer_commit:
            self.commit(result)
        return result

    def clarify(self, field: str) -> dict:
        if field == "category":
            self.state = replace(
                self.state,
                search=replace(self.state.search, asked=True),
                visible=(),
                compared=(),
                focus=None,
                seen=frozenset(),
                has_more=False,
            )
        if field == "priority" and self.request.refs:
            self.state = replace(self.state, compared=tuple(self.request.refs))
        self.state = replace(self.state, pending=field)
        self.steps.append({"name": "ask_clarification", "status": "needs_input", "field": field})
        products = self.state.visible if len(self.steps) > 1 else ()
        return self.reply("clarification", replies.question(self.request, self.state, field), products)

    def inspect(self, action: Action) -> dict:
        if action.name == "ask_clarification":
            return self.clarify(action.args["field"])
        if action.name == "choose_product":
            priority = action.args["priority"]
            positions = self.request.refs or self.state.compared or range(1, len(self.state.visible) + 1)
            options = [(pos, self.state.visible[pos - 1]) for pos in positions]
            # Ties retain shortlist order. Scores and prices come only from the displayed items.
            if priority == "price":
                winner, product = min(options, key=lambda pair: pair[1]["price"])
            else:
                winner, product = max(options, key=lambda pair: pair[1]["rating"])
            products = self.state.visible if self.steps else [product]
            self.state = replace(self.state, focus=winner, pending=None, compared=tuple(positions))
            self.steps.append(
                {
                    "name": action.name,
                    "status": "ok",
                    "positions": list(positions),
                    "priority": priority,
                    "count": 1,
                }
            )
            answer = replies.choice(self.request, winner, product, priority, positions)
            return self.reply("decision", answer, products, selected=[winner])
        comparing = action.name == "compare_products"
        positions = action.args["positions"] if comparing else [action.args["position"]]
        selected = [self.state.visible[i - 1] for i in positions]
        # A compound request must display the search list that subsequent ordinals refer to.
        products = self.state.visible if self.steps else selected
        self.steps.append(
            {"name": action.name, "status": "ok", "positions": positions, "count": len(selected)}
        )
        self.state = replace(
            self.state,
            focus=None if comparing else positions[0],
            pending=None,
            compared=tuple(positions) if comparing else self.state.compared,
        )
        if comparing:
            answer = replies.compare(self.request, positions, selected)
            return self.reply("comparison", answer, products, selected=positions)
        answer = replies.describe(self.request, positions[0], selected[0])
        return self.reply("product-details", answer, products, selected=positions)

    def run(self, expected_turn: int | None = None) -> dict:
        if expected_turn is not None and expected_turn != self.state.turn:
            # An aborted request may already have committed a new list. Let the browser
            # see it before interpreting an ordinal or accepting a pending relaxation.
            self.planner = "direct"
            self.steps.append(
                {"name": "restore_context", "status": "needs_input", "count": len(self.state.visible)}
            )
            if self.state.turn:
                answer = self.request.say(
                    "The conversation changed. I've refreshed the current options. Please repeat your request.",
                    "对话已经更新，请确认当前选项后重新发送请求。",
                )
                pending = self.state.pending
                if pending and pending.startswith("relax_"):
                    answer += " " + replies.no_results(self.request, pending.removeprefix("relax_"))
                elif pending:
                    answer += " " + replies.question(self.request, self.state, pending)
            else:
                answer = self.request.say(
                    "This session expired or was cleared. What should I find?",
                    "上次对话已过期或被清空，请重新告诉我想找什么商品。",
                )
            return self.reply("context-sync", answer, self.state.visible, commit=False)
        control = memory.handle(self.request, self.state, self.profile, get_lexical_index().by_id)
        if control:
            self.planner = "local"
            self.state, self.profile, self.write_profile = control.state, control.profile, control.write
            pairing = control.tool == "ask_preference"
            self.steps.append({"name": control.tool, "status": "needs_input" if pairing else "ok"})
            return self.reply(
                "preference" if pairing else "memory",
                control.message,
                self.state.visible,
                selected=control.selected,
            )
        if memory.in_gift_request(self.request.raw) and not self.state.gift:
            self.state = Conversation(turn=self.state.turn, gift=True)
        if self.request.text.startswith("new search") and not self.request.carry:
            self.state = Conversation(turn=self.state.turn, gift=self.state.gift)
        if not read_only(self.request.text) and self.request.text not in {
            "start over",
            "reset",
            "clear search",
            "new search",
        }:
            result = bundle_agent.handle(self, retrieve_products, get_lexical_index().by_id)
            if result is not None:
                return result
            if self.state.bundle:
                self.state = Conversation(turn=self.state.turn, gift=self.state.gift)
        action = self.plan()
        say = self.request.say
        if action.name in {"start_over", "help", "decline", "read_only", "general_chat"}:
            self.steps.append({"name": action.name, "status": "ok"})
            if action.name == "general_chat":
                answer = action.args["text"].strip()
            elif action.name == "start_over":
                self.state = Conversation(turn=self.state.turn, gift=self.state.gift)
                answer = say(
                    "Started a new search. What would you like to find?", "已清空本次搜索，想找什么？"
                )
            elif action.name == "decline":
                self.state = replace(self.state, pending=None)
                answer = say(
                    "I kept all the filters. What would you like to change?",
                    "已保留全部条件，想修改哪一项？",
                )
            elif action.name == "read_only":
                answer = say(
                    "I can compare catalog items here. Checkout and cart changes are unavailable.",
                    "这里可以查找和比较商品，暂不支持下单或修改购物车。",
                )
            else:
                answer = say(
                    "I can find items by text or photo, adjust filters, compare options and look for cheaper alternatives.",
                    "我可以根据文字或图片找商品，调整条件、比较款式，也能找更便宜的选择。",
                )
            return self.reply("chat", answer)
        if action.name == "ask_clarification":
            field = action.args["field"]
            if not self.state.search and self.request.changes != Constraints():
                changes = self.request.changes
                if issue := conflict(changes):
                    field = issue
                    changes = without(changes, issue)
                self.state = replace(self.state, search=Search(filters=changes))
            return self.clarify(field)
        if action.name not in SEARCH_TOOLS | FEEDBACK_TOOLS and action.name != "accept_relaxation":
            return self.inspect(action)
        return self.search(action)

    def search(self, action: Action) -> dict:
        state, req = self.state, self.request
        if action.name == "skip_clarification":
            return self.retrieve(action, state.search)
        if action.name == "reject_results":
            hidden = frozenset(str(state.visible[i - 1]["id"]) for i in action.args["positions"])
            return self.retrieve(action, replace(state.search, rejected=state.search.rejected | hidden))
        if action.name == "show_more":
            if not state.has_more:
                self.steps.append({"name": "show_more", "status": "empty", "count": 0})
                return self.reply(
                    "recommendation",
                    req.say(
                        "There are no more matches with these filters.", "当前条件下没有更多匹配商品。"
                    ),
                )
            return self.retrieve(action, state.search)

        fresh = action.name == "search_products"
        base = Search() if fresh or not state.search else state.search
        changes, clear = req.changes, set(req.clear)
        if action.name == "confirm_category" and "category" in action.args:
            changes = replace(changes, subcategories=frozenset({action.args["category"]}))
        if fresh and req.carry:
            base = Search(
                filters=replace(
                    state.filters, subcategories=frozenset(), excluded_subcategories=frozenset()
                )
            )
            clear.update({"budget", "brand", "color", "stock"} - req.carry)
        if state.pending == "budget" and (changes.max_price is not None or changes.min_price is not None):
            clear.add("budget")
        if action.name == "accept_relaxation":
            clear.add(state.pending.removeprefix("relax_"))
            action = Action("refine_search", {})
        filters = merge_filters(base.filters, changes, clear)
        if action.name in {"find_cheaper", "find_similar", "refine_visual_reference"}:
            reference = state.visible[action.args["position"] - 1]
            if not changes.subcategories and reference.get("subcategory"):
                filters = replace(filters, subcategories=frozenset({reference["subcategory"]}))
            if action.name == "find_cheaper":
                limit = reference["price"]
                if filters.max_price is None or limit <= filters.max_price:
                    filters = replace(filters, max_price=limit, max_inclusive=False)
            else:
                image_path = resolve_catalog_image_path(
                    reference.get("image_path") or reference.get("image")
                )
                if not image_path:
                    return self.unavailable(action.name)
                return self.visual(image_path, reference=reference, filters=filters, action=action)

        terms = action.args.get("query", "")
        if re.search("[\u4e00-\u9fff]", terms):
            # Small planners can echo Chinese search terms into an English catalog.
            terms = normalize(terms) or req.query
        topic = req.topic if terms == req.query else topic_terms(normalize(terms), self.vocabulary)
        if not fresh:
            if not terms or changes.subcategories or not topic:
                topic = base.topic or topic
            else:
                topic = " ".join(dict.fromkeys((base.topic + " " + topic).split()))[:500]
        if action.name in {"confirm_category", "correct_attribute"} and changes.subcategories:
            topic = self.vocabulary.article_pattern.sub(" ", base.topic).strip()
        # A complete request after a bare upload has the same inputs as a
        # combined upload. For a bare slot change, keep the concise slot query.
        first_photo_request = (
            base.image_embedding is not None
            and not base.query
            and base.filters == Constraints()
            and (topic or re.search(r"\b(?:this|same|similar|like|alternatives?)\b", req.text))
        )
        query = (
            terms if (fresh and not req.carry) or first_photo_request else _effective_query(topic, filters)
        )
        search = replace(
            base,
            query=query,
            topic=topic,
            filters=filters,
            mode="multimodal" if base.image_embedding is not None else "text",
        )
        if field := conflict(filters):
            if fresh or not state.search:
                self.state = replace(
                    state,
                    visible=(),
                    seen=frozenset(),
                    compared=(),
                    focus=None,
                    pair=(),
                    has_more=False,
                    search=replace(search, filters=without(filters, field)),
                )
            return self.clarify(field)
        if not (topic or filters.subcategories or search.image_embedding is not None):
            self.state = replace(state, search=search)
            return self.clarify("product")
        return self.retrieve(action, search)

    def unavailable(self, tool: str) -> dict:
        self.steps.append({"name": tool, "status": "unavailable", "count": 0})
        return self.reply(
            "image-search",
            self.request.say(
                "I couldn't open that product image. Please choose another photo.",
                "无法打开图片，请换一张再试。",
            ),
        )

    def visual(
        self,
        path: str,
        *,
        reference: dict | None = None,
        filters: Constraints | None = None,
        action: Action | None = None,
        multimodal: bool = False,
    ) -> dict:
        req = self.request
        if memory.in_gift_request(req.raw) and not self.state.gift:
            self.state = Conversation(turn=self.state.turn, gift=True)
        self.state = replace(self.state, pair=(), pending=None, bundle=None)
        if not action:
            self.planner = "direct"
            action = Action(
                "find_similar" if reference else ("search_multimodal" if multimodal else "search_image"), {}
            )
        filters = filters if filters is not None else req.changes
        if reference:
            if not filters.subcategories and reference.get("subcategory"):
                filters = replace(filters, subcategories=frozenset({reference["subcategory"]}))
            multimodal = False
        try:
            vector = _visual_reference(path)
        except (OSError, Image.DecompressionBombError):
            return self.unavailable(action.name)
        query = req.query if multimodal else ""
        topic = req.topic if multimodal and not is_generic_visual_query(query) else ""
        search = Search(
            query=query,
            topic=topic,
            filters=filters,
            mode="multimodal" if multimodal else "image",
            image_embedding=vector,
            exclude_id=str(reference["id"]) if reference else None,
            rejected=(
                self.state.search.rejected
                if self.state.search and action.name == "refine_visual_reference"
                else frozenset()
            ),
        )
        if field := conflict(filters):
            self.state = replace(
                self.state,
                search=replace(search, filters=without(filters, field)),
                visible=(),
                compared=(),
                focus=None,
                seen=frozenset(),
                has_more=False,
            )
            return self.clarify(field)
        return self.retrieve(action, search, vision_path=path if not multimodal else None)

    def retrieve(self, action: Action, search: Search, *, vision_path: str | None = None) -> dict:
        req, state = self.request, self.state
        limit = {
            "text": settings.text_top_k,
            "image": settings.image_top_k,
            "multimodal": max(settings.text_top_k, settings.image_top_k),
        }[search.mode]
        paging = action.name == "show_more"
        seen = state.seen if paging else frozenset()
        if action.name == "reject_results":
            # Refill this page without resurrecting an earlier page.
            seen = state.seen.difference(str(p["id"]) for p in state.visible)
        blocked = seen | search.rejected
        update = action.name in {
            "search_products",
            "refine_search",
            "search_multimodal",
            "correct_attribute",
            "confirm_category",
        } and not is_generic_visual_query(req.text)
        remove_budget = "budget" in req.clear or (state.pending == "relax_budget" and not action.args)
        active = memory.status(state, self.profile) in {"device", "session"}
        if update and active:
            self.profile = profile_for_query(
                self.user_id, req.text, remove_budget=remove_budget, profile=self.profile
            )
            self.write_profile = True
        profile = memory.ranking_profile(state, self.profile) if active else default_profile()
        params = {
            "query": search.query,
            "image_embedding": search.image_embedding,
            "constraints": search.filters,
            "exclude_id": search.exclude_id,
            "mode": search.mode,
            "user_profile": profile,
            "top_k": min(settings.rerank_candidate_pool_size, max(len(blocked) + limit + 1, 5)),
        }
        observations = []
        if (
            search.mode == "multimodal"
            and action.name in {"search_multimodal", "refine_search"}
            and not search.asked
            and not search.rejected
            and not (req.refs or req.compare or req.details_after_search)
        ):
            params["on_category"] = observations.append
        try:
            candidates = retrieve_products(**params)
        except _model_errors() as exc:
            if settings.clip_text_enabled or not search.query:
                raise
            logger.warning("Remote text retrieval failed (%s), using local retrieval", type(exc).__name__)
            if search.image_embedding is not None:
                self.fallback = "visual"
                # Keep the image and explicit filters. The empty query skips the failed text encoder.
                params.update(query="", original_query=search.query, strategy="rules")
            else:
                self.fallback = "retrieval"
                params.update(strategy="bm25-rules")
            candidates = retrieve_products(**params)
        candidates = [p for p in candidates if str(p["id"]) not in blocked]
        if vision_path and candidates and not settings.use_mock_openai:
            candidates = refine_image_matches(vision_path, candidates) or candidates
        products = tuple(candidates[:limit])
        if observations:
            evidence = observations[0]
            search = replace(search, options=evidence.options)
            if clarification.should_ask(evidence, settings.clarification_policy):
                # No preview is exposed. During this question, ordinals refer only to types.
                self.steps.append({"name": action.name, "status": "needs_input"})
                self.state = replace(state, search=search)
                return self.clarify("category")
        elif search.options and not paging and action.name != "skip_clarification":
            search = replace(search, options=())
        step = {"name": action.name, "status": "ok" if products else "empty", "count": len(products)}
        if "position" in action.args:
            step["positions"] = [action.args["position"]]
        if action.name == "reject_results":
            step["positions"] = action.args["positions"]
        self.steps.append(step)
        self.state = replace(
            state,
            search=search,
            visible=products,
            compared=(),
            focus=None,
            pending=None,
            pair=(),
            seen=seen.union(str(p["id"]) for p in products),
            has_more=len(candidates) > limit,
        )
        kind = {"text": "recommendation", "image": "image-search", "multimodal": "multimodal-search"}[
            search.mode
        ]
        if not products:
            slot = _relaxation(search)
            if slot:
                self.state = replace(self.state, pending=f"relax_{slot}")
            return self.reply(kind, replies.no_results(req, slot))

        if self.model and self.planner == self.model.name:
            self.messages.append(
                {
                    "role": "tool",
                    "tool_call_id": self.messages[-1]["tool_calls"][0]["id"],
                    "content": json.dumps(observation(self.state), ensure_ascii=False),
                }
            )
        follow = self.plan(after_search=True)
        if follow.name != "finish":
            return self.inspect(follow)
        answer = replies.matches(req, products)
        if active and (
            note := memory.override_note(self.profile, products[0].get("subcategory"), search.filters, req)
        ):
            answer = note + " " + answer
        if action.name == "find_cheaper":
            n = action.args["position"]
            price = state.visible[n - 1]["price"]
            answer = (
                req.say(
                    f"Below #{n}'s price of USD {price:.2f}. ",
                    f"已筛选比第 {n} 款（{price:.2f} 美元）更便宜的商品。",
                )
                + answer
            )
        return self.reply(kind, answer, products)


def get_agent_response(
    user_input: str, user_id: str = "default", *, expected_turn: int | None = None
) -> dict:
    with session_lock(user_id):
        return ShoppingTurn(user_id, user_input).run(expected_turn)


def process_multimodal_query(
    user_input: str, image_path: str, user_id: str = "default", *, expected_turn=None
) -> dict:
    with session_lock(user_id):
        turn = ShoppingTurn(user_id, user_input)
        if expected_turn is not None and expected_turn != turn.state.turn:
            return turn.run(expected_turn)
        return turn.visual(image_path, multimodal=True)


def process_image_query(
    image_path: str,
    user_id: str = "default",
    *,
    exclude_id: str | None = None,
    turn: ShoppingTurn | None = None,
    expected_turn: int | None = None,
) -> dict:
    with session_lock(user_id):
        turn = turn or ShoppingTurn(user_id, "")
        if expected_turn is not None and expected_turn != turn.state.turn:
            return turn.run(expected_turn)
        if exclude_id is None:
            return turn.visual(image_path)
        reference = get_product_by_id(exclude_id)
        if not reference:
            return turn.unavailable("find_similar")
        current = any(str(p["id"]) == exclude_id for p in turn.state.visible)
        return turn.visual(
            image_path, reference=reference, filters=turn.state.filters if current else Constraints()
        )


def process_catalog_image_query(product_id: str, user_id: str = "default", *, expected_turn=None) -> dict:
    with session_lock(user_id):
        turn = ShoppingTurn(user_id, "")
        if expected_turn is not None and expected_turn != turn.state.turn:
            return turn.run(expected_turn)
        product = get_product_by_id(product_id)
        if not product:
            return {
                "type": "image-search",
                "response": "Could not find that catalog product.",
                "products": [],
            }
        path = resolve_catalog_image_path(product.get("image_path") or product.get("image"))
        if not path:
            return {
                "type": "image-search",
                "response": "Could not resolve that product image.",
                "products": [],
            }
        # Commit the reference and subsequent impression in one turn, only
        # after the image tool has succeeded. Direct links can lack a page.
        turn.defer_commit = True
        result = process_image_query(path, user_id, exclude_id=str(product_id), turn=turn)
        before = turn.initial
        if memory.status(before, turn.profile) in {"session", "device"} and not any(
            s["status"] == "unavailable" for s in turn.steps
        ):
            page = before.visible
            position = next((i for i, p in enumerate(page, 1) if str(p["id"]) == str(product_id)), None)
            log_event(
                turn.profile, before, "reference", (position or 1,), slate=page if position else [product]
            )
            turn.write_profile = True
        turn.commit(result)
        return result
