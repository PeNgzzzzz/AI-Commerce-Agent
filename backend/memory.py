"""Shopper-controlled memory. No planner output can create, remove or confirm a preference."""

from __future__ import annotations

import re
import secrets
import time
from dataclasses import dataclass, replace
from itertools import combinations

from .config import get_settings
from .dialogue import Conversation, recall, session_lock
from .personalization import default_profile, load_profile, log_event
from .shared_session import MAX_EVENTS, device_profile
from .taste import opinions, preference

GIFT = re.compile(
    r"\b(?:as a gift|shopping for (?:a gift|someone else)|for a gift|a gift for|as a present)\b"
    r"|送人|送给|帮别人买"
    r"|(?:作为|当作|买|挑|选)(?:一份|一个|个)?礼物(?!卡|盒)"
    r"|礼物(?=(?:我|我们)?(?:想|要|打算|准备|希望|需要)?(?:选|挑|买|找))|(?:给|帮)(?:妈妈|爸爸|朋友|女友|男友|女朋友|男朋友|别人)买"
)
DISLIKE = re.compile(r"\b(?:dislike|don't like|do not like)\b|不喜欢")
INSPECT = {
    "show my preferences",
    "what do you remember",
    "my preferences",
    "show memory",
    "查看偏好",
    "你记得什么",
    "我的偏好",
}
FORGET = {
    "forget my preferences",
    "clear preferences",
    "forget my history",
    "forget everything",
    "删除偏好",
    "忘记我的偏好",
    "清空偏好",
}
PAUSE = {
    "pause memory",
    "ignore my preferences",
    "pause personalization",
    "暂停记忆",
    "忽略我的偏好",
    "暂停个性化",
}
RESUME = {
    "resume memory",
    "use my preferences",
    "resume personalization",
    "恢复记忆",
    "使用我的偏好",
    "恢复个性化",
}
FOR_GIFT = {
    "gift mode",
    "shopping for a gift",
    "shopping for someone else",
    "送礼模式",
    "这次是送人的",
    "这次送人",
}
FOR_ME = {
    "shopping for myself",
    "back to my preferences",
    "exit gift mode",
    "自己用",
    "给自己买",
    "退出送礼模式",
}
PAIR = {"compare styles", "learn my style", "pick a style", "选择偏好", "比较款式", "二选一"}
SKIP = {"skip", "no preference", "neither", "都不选", "没偏好", "跳过"}


@dataclass(frozen=True)
class Response:
    state: Conversation
    profile: dict
    tool: str
    message: str
    selected: tuple[int, ...] = ()
    write: bool = False


def in_gift_request(raw):
    text = raw.lower().replace("’", "'")
    return any(
        not re.search(
            r"\b(?:not|isn't|don't)\s*$|(?:不是|不想|不需要|不用|不要|不打算|没有|别|不)$",
            text[: m.start()],
        )
        for m in GIFT.finditer(text)
    )


def status(state, profile):
    if not get_settings().enable_personalization or get_settings().personalization_policy == "off":
        return "disabled"
    if state.gift:
        return "gift"
    if profile.get("paused"):
        return "paused"
    return "device" if device_profile.get() else "session"


def snapshot(user_id):
    """Read inside the shopping-turn lock. Discard lists invalidated in a different tab."""
    state = recall(user_id)
    profile = load_profile(user_id)
    if device_profile.get() and state.memory_epoch and state.memory_epoch != profile["epoch"]:
        state = Conversation(gift=state.gift)
    return state, profile


def memory_status(user_id):
    """Read the mode and retention limits without returning personal data or extending its TTL."""
    with session_lock(user_id):
        state, profile = snapshot(user_id)
        mode = status(state, profile)
    return {
        "memory": mode,
        "turn": state.turn,
        "device_ttl_seconds": get_settings().device_memory_ttl_seconds,
        "session_ttl_seconds": get_settings().agent_session_ttl_seconds,
        "event_limit": MAX_EVENTS,
    }


def ranking_profile(state, profile):
    current = {**profile, "_episode": state.episode}
    # A visual reference can be a one-off search. In tab-only mode a fresh
    # task drops weak style signals, keeping deliberate selections and votes.
    if not device_profile.get():
        current["events"] = [
            event
            for event in profile.get("events", ())
            if event["episode"] == state.episode or event["kind"] not in {"reference", "like"}
        ]
    return current


def _summary(profile, catalog, say):
    saved = []
    for key, data in profile.get("saved", {}).items():
        scope = say("All items", "全部商品") if key == "*" else key.replace("_", " ")
        parts = [str(data.get(k) or "") for k in ("color", "brand")]
        if data.get("budget") is not None:
            parts.append(f"≤ ${data['budget']:g}")
        saved.append(scope + " · " + " ".join(filter(None, parts)))
    if profile.get("price_band"):
        saved.append(say("Price preference ", "价格偏好 ") + profile["price_band"])
    recent = []
    for event, product in opinions(profile, catalog, time.time())[:3]:
        label = (
            say("Less like", "减少类似推荐")
            if event["kind"] == "dislike"
            else say("More like", "偏好的款式")
        )
        recent.append(label + " · " + product["name"])
    if not saved and not recent:
        return say("I have no style or price preferences saved.", "目前没有保存款式或价格偏好。")
    return "\n\n".join(saved + recent)


def pair_choices(state):
    return [
        (i + 1, j + 1)
        for (i, a), (j, b) in combinations(enumerate(state.visible), 2)
        if a.get("subcategory") and a.get("subcategory") == b.get("subcategory")
    ]


def describe_pair(req):
    return req.say(
        "Which style do you prefer? Choose one or skip. This only tunes recommendations.",
        "更喜欢哪种款式？可任选一款或跳过，只用于个性化推荐。",
    )


def handle(req, state, profile, catalog):
    """Interpret explicit commands against the acknowledged conversation snapshot."""
    say = req.say
    raw = req.raw.lower().replace("’", "'").strip(" \n.!?。！？")
    enabled = get_settings().enable_personalization and get_settings().personalization_policy != "off"
    mode = status(state, profile)
    active = mode in {"session", "device"}

    def answer(tool, text, *, new=state, save=False, chosen=()):
        return Response(new, profile, tool, text, chosen, save)

    def unavailable():
        return answer(
            "memory_status",
            say(
                "Memory is off for this search. No preference was saved.",
                "本次搜索未使用记忆，没有保存偏好。",
            ),
        )

    question = bool(re.search(r"[?？]", req.raw))
    if question and raw in FORGET | PAUSE | RESUME | FOR_GIFT | FOR_ME:
        return answer(
            "memory_status",
            say(
                "No changes made. Use a direct command to change memory.",
                "没有修改记忆。请用明确的指令修改偏好。",
            ),
        )
    if raw in FORGET:
        # Drop old prompts, inferred signals and cached explanations as well as explicit choices.
        cleared = default_profile()
        cleared["paused"] = profile.get("paused", False)
        return Response(
            Conversation(turn=state.turn),
            cleared,
            "forget_preferences",
            say(
                "Preferences and activity cleared. Started a new search.",
                "已清空偏好和行为记录，重新开始搜索。",
            ),
            write=True,
        )
    if raw in FOR_GIFT or raw in FOR_ME:
        gift = raw in FOR_GIFT
        return answer(
            "gift_mode" if gift else "personal_mode",
            say(
                "Gift mode is on. I won't use or learn your preferences here.",
                "已开启送礼模式。本次不使用或记录个人偏好。",
            )
            if gift
            else say("Back to shopping for you. What should I find?", "已切换为自己选购。想找什么？"),
            new=Conversation(turn=state.turn, gift=gift),
        )
    if raw in PAUSE or raw in RESUME:
        if not enabled:
            return unavailable()
        profile["paused"] = raw in PAUSE
        return answer(
            "pause_memory" if profile["paused"] else "resume_memory",
            say("Personalization paused. I won't use or update preferences.", "已暂停使用和记录偏好。")
            if profile["paused"]
            else say("Personalization is back on.", "已恢复个性化推荐。"),
            new=Conversation(turn=state.turn),
            save=True,
        )
    if raw in INSPECT:
        if mode in {"gift", "disabled"}:
            return unavailable()
        return answer("show_preferences", _summary(ranking_profile(state, profile), catalog, say))

    if re.match(
        r"^(?:remember (?:that )?(?:i (?:like|prefer) |my )?|save my preference|记住|保存偏好)", raw
    ):
        changes = req.changes
        if (
            question
            and state.visible
            and (req.refs or (changes.subcategories and not req.clear))
            and not re.search(
                r"\b(?:preferences?|profile|i (?:like|prefer)|save|forget)\b|偏好|喜欢|喜爱|保存|清除", raw
            )
            and re.match(r"^(?:remember\b|记住)", raw)
            and re.search(r"[?？]\s*\S", raw)
            and not (
                changes.colors
                or changes.brands
                or changes.max_price is not None
                or changes.min_price is not None
            )
        ):
            # A question about an earlier selection followed by a new
            # list or inspection has no preference to save. Let the planner
            # interpret the request without writing a preference.
            return None
        if not active or in_gift_request(raw):
            return unavailable()
        if (
            not (changes.colors or changes.brands or changes.max_price is not None)
            or any(len(f) > 1 for f in (changes.colors, changes.brands, changes.subcategories))
            or changes.excluded_subcategories
            or changes.excluded_colors
            or changes.excluded_brands
            or re.search(
                r"\b(?:no|not|don't|never|maybe|dislike|avoid|hate|exclude|except|ignore|without)\b|不|别|讨厌|排除|也许",
                raw.replace("不超过", ""),
            )
            or question
            or changes.min_price is not None
        ):
            return answer(
                "memory_status",
                say(
                    "Name one preferred color, brand or budget, optionally with an item type.",
                    "请指定一种颜色、品牌或预算，也可以加上商品品类。",
                ),
            )
        scope = next(iter(changes.subcategories), "*")
        data = dict(profile["saved"].get(scope, {}))
        if changes.colors:
            data["color"] = next(iter(changes.colors))
        if changes.brands:
            data["brand"] = next(iter(changes.brands))
        if changes.max_price is not None:
            data["budget"] = changes.max_price
        profile["saved"][scope] = data
        note = say(
            "Saved as a preference. Explicit search filters take priority.",
            "已保存为偏好，具体搜索条件优先。",
        )
        return answer(
            "save_preference", note + "\n\n" + _summary({"saved": {scope: data}}, catalog, say), save=True
        )

    if raw in PAIR and state.pending != "preference":
        if not active:
            return unavailable()
        pairs = pair_choices(state)
        if not pairs or state.pending:
            return answer(
                "memory_status",
                say("First show at least two items of the same type.", "请先搜索至少两件同品类的商品。"),
            )
        pair = secrets.choice(pairs)
        if secrets.randbelow(2):
            pair = pair[::-1]
        return answer(
            "ask_preference",
            describe_pair(req),
            new=replace(state, pair=pair, pending="preference"),
            chosen=pair,
        )

    if (
        state.pending == "preference"
        and req.text not in {"start over", "reset", "clear search"}
        and not req.text.startswith("new search")
    ):
        if not active:
            return answer(
                "memory_status",
                say("Memory is paused.", "已暂停记忆。"),
                new=replace(state, pair=(), pending=None),
            )
        chosen = req.refs[0] if len(req.refs) == 1 else None
        if raw in SKIP and not question:
            log_event(profile, state, "skip", state.pair)
            return answer(
                "skip_preference",
                say("Skipped. I kept your original list.", "已跳过，保留原商品列表。"),
                new=replace(state, pending=None, pair=()),
                save=True,
            )
        affirmative = re.fullmatch(
            r"(?:(?:i )?(?:prefer|choose|like) )?#?\d+|(?:我)?(?:更?喜欢|选)?第[一二三四五六七八九十\d]+[个件款]?",
            raw,
        )
        if chosen not in state.pair or not affirmative or question:
            return answer("ask_preference", describe_pair(req), chosen=state.pair)
        log_event(profile, state, "pair", (chosen, next(i for i in state.pair if i != chosen)))
        return answer(
            "save_preference",
            say(
                f"Saved your choice of #{chosen}. Your list stays in place.",
                f"已记录你更喜欢第 {chosen} 款。保留原有排序。",
            ),
            new=replace(state, pair=(), pending=None, focus=chosen),
            save=True,
            chosen=(chosen,),
        )

    if state.visible and re.fullmatch(
        r"(?:why(?: did you recommend)? (?:option )?#?\d+|为什么推荐第.{1,5})", raw
    ):
        if len(req.refs) != 1 or req.refs[0] not in range(1, len(state.visible) + 1):
            return answer(
                "explain_preference", say("Pick a visible product number.", "请选择当前列表中的编号。")
            )
        p = state.visible[req.refs[0] - 1]
        debug = p.get("match_debug", {})
        reasons = debug.get("preference_reasons", []) if active else []
        message = say("This matches your search.", "这件商品符合本次搜索条件。")
        if reasons:
            message += (
                say(" Preference signals include ", " 使用的偏好信号包括 ") + ", ".join(reasons) + "."
            )
        else:
            message += say(
                " No preference reason was recorded for this item.", "这件商品没有额外的偏好推荐原因。"
            )
        return answer("explain_preference", p["name"] + "\n\n" + message)
    if (
        state.visible
        and not state.pending
        and re.fullmatch(r"(?:i (?:choose|select)|select|pick) (?:option )?#?\d+|我选第.{1,5}", raw)
    ):
        if question or len(req.refs) != 1 or req.refs[0] not in range(1, len(state.visible) + 1):
            return answer(
                "memory_status", say("Choose a visible product number.", "请用当前商品编号选择。")
            )
        selected = req.refs[0]
        if active:
            log_event(profile, state, "select", (selected,))
        return answer(
            "select_product",
            say(f"Selected #{selected}. No order was placed.", f"已选中第 {selected} 件商品，未下单。"),
            new=replace(state, focus=selected),
            save=active,
            chosen=(selected,),
        )
    return None


def override_note(profile, article, filters, req):
    saved = preference(profile, article)
    fields = []
    for name in ("color", "brand"):
        active = getattr(filters, name + "s")
        if saved.get(name) and (
            active
            and saved[name] not in active
            or saved[name] in getattr(filters, "excluded_" + name + "s")
        ):
            fields.append(req.say(name, "颜色" if name == "color" else "品牌"))
    if (
        saved.get("budget") is not None
        and filters.min_price is not None
        and (
            filters.min_price > saved["budget"]
            or filters.min_price == saved["budget"]
            and not filters.min_inclusive
        )
    ):
        fields.append(req.say("budget", "预算"))
    if fields:
        return req.say(
            "I used the requested " + ", ".join(fields) + " and kept your saved preference unchanged.",
            "已优先使用本次指定的" + "、".join(fields) + "，之前保存的偏好不变。",
        )
    return ""
