"""Ground explicit shopper feedback in the active search, before model planning."""

from __future__ import annotations

import re

from .constraints import Constraints
from .dialogue import Conversation
from .planning import Action, selection
from .shopping_language import Request, confirmation_reply

# These transitions are local. A model cannot invent a rejection or a confirmation.
FEEDBACK_TOOLS = {
    "confirm_category",
    "correct_attribute",
    "reject_results",
    "refine_visual_reference",
    "skip_clarification",
}
_CATEGORY_ERROR = re.compile(
    r"\b(?:wrong (?:product |item )?(?:category|type|kind)|(?:category|type) (?:is )?(?:wrong|incorrect))\b"
    r"|(?:品类|种类|类别|类型|分类)(?:搞|弄|选|识别)?(?:不对|错|有误)|不是这个(?:品类|类别|类型)"
)
_REJECT = re.compile(
    r"^(?:(?:please )?(?:hide|dismiss|remove|dislike|reject|skip|i (?:don't|do not) like) "
    r"(?:option |item |the )?(?:#?\d+|first|second|third|last)(?: one)?|"
    r"(?:i (?:don't|do not) like |reject |hide )(?:any of these|these|these ones|all of these|all)|"
    r"none of (?:these|those|them)(?: work(?: for me)?)?|show (?:me )?different (?:ones|options))$"
)
_PREFER = re.compile(
    r"^(?:(?:i (?:like|prefer)|more like|use) (?:the )?(?:#?\d+|first|second|third|last)(?: one)?"
    r"|(?:the )?(?:#?\d+|first|second|third|last)(?: one)? (?:is )?(?:a better match|closer))$"
)
_NEGATIVE_CHOICE = re.compile(
    r"\b(?:not|no|exclude|except|avoid|hide|reject|skip|don't)\b|不要|不选|别选|不想|不是"
)
_INSPECT = re.compile(r"\b(?:details?|how much|price of|price$|material|tell me about)\b")


def protected_feedback(req: Request, state: Conversation) -> Action | None:
    """Only explicit controls can confirm, reject or replace a visual reference."""
    if not state.search or req.text.startswith("new search"):
        return None
    if state.pending in {"category", "reject"}:
        return feedback_action(req, state)
    if state.search.image_embedding is not None and _CATEGORY_ERROR.fullmatch(req.raw.strip().casefold()):
        return Action("ask_clarification", {"field": "category"})
    if (
        state.visible
        and req.changes == Constraints()
        and not req.text.startswith("show ")
        and (
            _REJECT.fullmatch(req.text)
            or re.fullmatch(r"i like #\d+", req.text)
            or re.search(
                r"(?:都不喜欢|都不合适|^都不要)(?:了|啦|啊)?[。！!]*$"
                r"|隐藏第|不喜欢第|不要第|第.{1,4}不太喜欢",
                req.raw.strip(),
            )
        )
    ):
        return feedback_action(req, state)
    return None


def feedback_action(req: Request, state: Conversation) -> Action | None:
    search = state.search
    text, raw, changes = req.text, req.raw.strip().lower().replace("’", "'"), req.changes
    if not search or text.startswith("new search"):
        return None
    if state.pending == "category":
        if text in {
            "skip",
            "skip it",
            "skip question",
            "show results anyway",
            "not sure",
            "i don't know",
            "any type",
        } or raw in {
            "跳过",
            "跳过吧",
            "先看结果",
            "不确定",
            "都可以",
        }:
            return Action("skip_clarification", {})
        reply = confirmation_reply(raw)
        if req.refs:
            if (
                len(req.refs) == 1
                and 1 <= req.refs[0] <= len(search.options)
                and not req.compare
                and not _INSPECT.search(text)
                and not _NEGATIVE_CHOICE.search(text + " " + raw)
                and reply not in {"decline", "uncertain"}
            ):
                selected = search.options[req.refs[0] - 1]
                if not changes.subcategories or selected in changes.subcategories:
                    return Action("confirm_category", {"category": selected})
        elif (
            changes.subcategories
            and not req.compare
            and reply != "uncertain"
            and (reply != "decline" or changes.excluded_subcategories or changes.excluded_colors)
        ):
            return Action("confirm_category", {})
        elif (
            (changes != Constraints() or req.clear)
            and not (changes.subcategories or changes.excluded_subcategories)
            and reply != "uncertain"
        ):
            # An edit to the requested color or price can proceed without a type answer.
            return Action("correct_attribute", {})
        # An unknown answer must not become an unrelated search or a product ordinal.
        return Action("ask_clarification", {"field": "category"})

    if _CATEGORY_ERROR.search(raw) and not changes.subcategories:
        return Action("ask_clarification", {"field": "category"})
    if re.search(r"\bwrong colou?r\b|颜色(?:不对|错)", raw) and not changes.colors:
        return Action("ask_clarification", {"field": "color"})
    if state.visible:
        if (
            _REJECT.fullmatch(text)
            or re.search(r"都不喜欢|都不要|都不合适|隐藏第|不喜欢第|不要第|第.{1,4}不太喜欢", raw)
            or (
                state.pending == "reject"
                and req.refs
                and not req.compare
                and not _INSPECT.search(text)
                and not _NEGATIVE_CHOICE.search(raw)
            )
        ):
            positions = req.refs or list(range(1, len(state.visible) + 1))
            if not all(1 <= i <= len(state.visible) for i in positions):
                return Action("ask_clarification", {"field": "reject"})
            return Action("reject_results", {"positions": positions})
        if (_PREFER.fullmatch(text) or re.search(r"(?<!不)喜欢第|第.+(?:更|比较)接近", raw)) and req.refs:
            selected = selection("similar", req, state)
            if selected.name == "find_similar":
                return Action("refine_visual_reference", selected.args)
            return selected

    if changes == Constraints():
        return None
    correction = (
        (state.pending == "color" and changes.colors)
        or _CATEGORY_ERROR.search(raw)
        or re.search(
            r"\b(?:i meant|i mean|wrong colou?r|rather than|instead of)\b|我指的是|我要的是|不是|颜色不对",
            raw,
        )
        or (changes.subcategories and changes.excluded_subcategories)
        or (search.image_embedding is not None and changes.colors and changes.excluded_colors)
    )
    # After skipping, a bare label from the suggested types can still repair a
    # photo. A different bare product starts a new task unless explicitly corrected.
    bare_type = (
        search.image_embedding is not None
        and not search.filters.subcategories
        and any(text == sub.replace("_", " ") for sub in changes.subcategories)
    )
    if bare_type and search.options and changes.subcategories.isdisjoint(search.options):
        return Action.checked("search_products", query=req.query)
    if correction or bare_type:
        return Action("correct_attribute", {})
    return None
