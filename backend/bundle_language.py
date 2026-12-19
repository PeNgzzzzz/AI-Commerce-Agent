"""Parse bilingual item clauses separately. Never give a model permission to unlock or raise a cap."""

from __future__ import annotations

import re
from dataclasses import dataclass, replace
from itertools import pairwise

from .bundle import MAX_ITEMS, Bundle, Plan, Slot, cents
from .constraints import CatalogVocabulary, Constraints
from .dialogue import merge_filters
from .shopping_language import Request, normalize, positions

# Preserve words that the single-product vocabulary intentionally drops.
_PHRASES = (
    (r"价格更低|价格低一些", "cheaper"),
    (r"只换|换双|换顶|换件", "replace"),
    (
        r"(?:其他|其余|其它)(?:的|商品|几件)?(?:保持不变|不要动|不要变|别动|不动|不变|照旧)|(?:keep|preserve|lock|leave) (?:the )?(?:others|everything else|rest)(?: unchanged| alone| the same)?",
        "preserverest",
    ),
    (r"取消锁定|解除锁定|解锁|不再保留", "unlock"),
    (r"锁定|固定|别动|不动|不变动|不要换|不要动|保持不变|不变|保留(?!预算)|不换", "lock"),
    (r"再加|加入组合|增加", "add"),
    (r"移除|删掉|去掉", "remove"),
    (r"换个|换一(?:个|件|双|顶|条|款|块)|换掉|替换|换款|换新", "replace"),
    (r"改为|换成|改成|改到|调整到|降到|降至|压到|提高到|涨到|调到", "change to"),
    (r"优先考虑|尽量(?:选|要|是)?|最好(?:是|选)?|偏好|更喜欢|preferably", "prefer"),
    (r"取消同色|allow (?:the )?same colou?rs?|remove matching colou?rs?", "independentcolors"),
    (r"取消同品牌|允许同品牌|allow (?:the )?same brands?", "independentbrands"),
    (r"同色系?|相同颜色|颜色相同|same colou?rs?|matching colou?rs?", "monochrome"),
    (r"颜色不同|不同颜色|different colou?rs?|distinct colou?rs?", "distinctcolors"),
    (r"品牌不同|不同品牌|不重复品牌|different brands|distinct brands", "distinctbrands"),
    (r"相同品牌|同品牌|品牌相同|same brands?", "samebrand"),
    (r"总预算|总价|总计|一共|合计|加起来|加(?:在)?(?:一起|一块儿?)(?!手表)|合共|总额|总共|预算", "budget"),
    (r"重新搭配|重新组合|新组合", "new bundle"),
    (r"组合|搭配|一套|采购清单", "bundle"),
    (r"每件|各自|单价", "each"),
    (r"腰带|皮带", "belts"),
    (r"袜子", "socks"),
    (r"运动裤", "track pants"),
    (r"围巾", "scarves"),
    (r"高跟鞋", "heels"),
    (r"手套", "gloves"),
    (r"领带", "ties"),
    (r"\bhats?\b", "caps"),
    (r"\bsneakers?\b", "sports shoes"),
    (r"以及|加上|还有|加一(?:个|件|顶|双)|跟|与", "and"),
    (r"都要|全部|都选", "all"),
    (r"便宜的方案|最低价方案|最便宜的方案", "cheapest bundle"),
    (r"比价|比较方案|对比方案|为什么这样搭", "compare bundles"),
)
_PRICE = re.compile(
    r"(?<![\w#.$])(?:(?P<op>under|below|less than|at most|up to|no more than|<=|<|maximum|max|budget|total|to|for)\s*)?"
    r"(?P<dollar>\$)?\s*(?P<amount>\d+(?:\.\d+)?)(?![\d.a-z])"
)
_OPERATION = re.compile(r"\b(lock|keep|pin|unlock|unpin|replace|swap|change|switch|another|different)\b")
_JOIN = re.compile(r"\s*(?:[,，、;；+&。]|\band\b|\bplus\b)\s*")
# A count applies to the list. A remaining "each" can still qualify a price.
_SINGLE_UNIT = re.compile(
    r"\b(?:one|1)(?: (?:item|piece|product|pair|unit))? "
    r"(?:(?:(?:of|from) )?each(?: (?:type|kind|category))?|per (?:type|kind|category))"
    r"\b(?=$|[,.!?;:]| (?:of|for|with|in|and|at|under|below|within|up to)\b)"
)
_ONE_PER_TYPE = re.compile(
    r"(?:每(?:个)?(?:种|类|款|品类)|各)(?:自)?(?:来|要|取|拿|选|买|挑)?一[件双个条顶副块款]"
)
_ZH_JOIN = re.compile(
    r"(?<![再增])加(?!起来|在?(?:一起|一块儿?)(?!手表)|价|入|上)|再(?:来|配)(?:一?[个件条双顶块副])?"
)
_NEGATED_CHANGE = re.compile(
    r"\b(?:not|never|don't|do not)\s+(?:want (?:to |a )?)?(?:unlock|change|replace|different|swap|lock|"
    r"raise|increase|decrease|reduce|lower|cut|remove|drop|add|use|accept|go over)\b"
    r"|(?:别|不要|不用|不想|不能)(?:再|把|将)?(?:我的|总)?(?:预算|总价)?(?:加|解锁|锁定|提高|调|涨|增|减|降|改|替换|移除)"
)


class Ambiguous(ValueError):
    """A turn that cannot be interpreted without guessing a hard constraint."""


@dataclass(frozen=True)
class Edit:
    plan: Plan
    action: str
    touched: frozenset[int] = frozenset()
    fresh: bool = False
    preceding: tuple[str, ...] = ()


def _text(raw):
    raw = raw.lower().replace("’", "'")
    raw = re.sub(r"[，、；。]", ", ", raw)
    raw = re.sub(r"(?<=\d),(?=\d{3}\b)", "", raw)
    raw = re.sub(r"\b(?:budget|total|spending) cap\b", "budget", raw)
    raw = re.sub(r"\b(?:keep|preserve) (?:the |my )?(?:same )?budget\b", "same budget", raw)
    raw = re.sub(r"^(?:帮我|请)?加(?=一[顶件块条双个])", "add ", raw)
    raw = re.sub(r"\b(keep|lock|unlock) items? (\d+) and (\d+)(?: fixed)?\b", r"\1 #\2 and #\3", raw)
    # Preserve "by" vs "to" before translation strips the budget verb.
    raw = re.sub(
        r"(?:总价|预算)再?(?:降(?:低)?|减(?:少)?|少)\s*(?=\$?\d)|\b(?:lower|reduce|cut|decrease) (?:the |my )?(?:total )?budget by\b",
        " decreasebudget budget ",
        raw,
    )
    raw = re.sub(
        r"(?:总价|预算)再?(?:加|增加|涨|提高)\s*(?=\$?\d)|\b(?:raise|increase) (?:the |my )?(?:total )?budget by\b",
        " increasebudget budget ",
        raw,
    )
    raw = raw.replace("预算不变", " same budget ").replace("保留预算", " same budget ")
    raw = raw.replace("颜色不变", " same shade ")
    # "One each under $X" can still impose a per-item limit. A syntactic
    # quantity like "one of each" never changes the unit of a shared cap.
    raw = re.sub(
        r"\b(?:one|1)(?: (?:item|piece|product|pair|unit))? each"
        r"(?= (?:under|below|at most|up to|within) \$?\d)",
        "each",
        raw,
    )
    raw = _SINGLE_UNIT.sub(" ", raw)
    raw = _ONE_PER_TYPE.sub(" ", raw)
    raw = _ZH_JOIN.sub(" and ", raw)
    for pattern, word in _PHRASES:
        raw = re.sub(pattern, f" {word} ", raw)
    raw = re.sub(r"(?<=\d)\s*(?:美元|美金|元)(?!以内|以下)", " usd ", raw)
    text = normalize(raw).replace("necklace and chains", "necklace_and_chains")
    return re.sub(r"\b(lock|unlock|replace|swap|remove|keep) (\d+)\b", r"\1 #\2", text)


def _clauses(text):
    for clause in _JOIN.split(text):
        if clause.strip():
            yield clause.strip().replace("necklace_and_chains", "necklace and chains")


def _join_items(text, vocab):
    """Split 'with' between named products in an explicit list, preserving modifiers."""
    if " with " not in text:
        return text
    words = _articles(text, vocab)
    if len(words) < 2 or (
        len(words) < 3
        and not re.search(r"\b(?:set|bundle|outfit|together|each)\b", text)
        and not _JOIN.search(text)
    ):
        return text
    pieces = text.split(" with ")
    joined = pieces[0]
    for left, right in pairwise(pieces):
        before = _JOIN.split(left)[-1]
        after = _JOIN.split(right)[0]
        unknown = re.match(
            r"(?:a|an|one) (?!total|price|shared|combined|budget|maximum|limit|cap|cost)", after
        )
        separator = (
            " and " if _articles(before, vocab) and (_articles(after, vocab) or unknown) else " with "
        )
        joined += separator + right
    return joined


def _articles(text, vocab):
    words = re.sub(r"[^a-z0-9]+", " ", text)
    return [vocab.articles[m[0]] for m in vocab.article_pattern.finditer(words)]


def _money(text, req):
    if re.search(r"(?<!\d)-\s*\$?\d|\$\s*-|[€£¥￥%％]|\b(?:over|above|at least|between)\s*\$?\d", text):
        raise Ambiguous(req.say("Use a single USD ceiling.", "请提供一个美元总价上限。"))
    values = []
    for m in _PRICE.finditer(text):
        if not (m["op"] or m["dollar"] or "usd" in text or text == m["amount"]):
            continue
        if not re.fullmatch(r"\d{1,8}(?:\.\d{1,2})?", m["amount"]):
            raise Ambiguous(req.say("Use dollars and at most two decimals.", "金额最多保留两位小数。"))
        values.append((cents(m["amount"]), m["op"] in {"under", "below", "less than", "<"}))
    if len(values) > 1:
        raise Ambiguous(req.say("Please give one total budget.", "请指定一个总预算。"))
    return values[0] if values else None


def _attributes(text, vocab):
    parsed = vocab.parse(text, include_brands=True)
    return replace(
        parsed,
        subcategories=frozenset(),
        excluded_subcategories=frozenset(),
        min_price=None,
        max_price=None,
        min_inclusive=True,
        max_inclusive=True,
        in_stock=False,
    )


def _slot_update(slot, attrs, clause, money):
    clear = {key for key in ("color", "brand") if f"any {key}" in clause}
    if "any price" in clause:
        clear.add("budget")
    filters = merge_filters(slot.filters, attrs, clear)
    if money is not None:
        filters = replace(filters, max_price=money[0] / 100, max_inclusive=not money[1])
    return replace(slot, filters=filters)


def _command(current, raw, say):
    """Whole-turn controls. Never infer consent from an ambiguous yes/no."""
    if re.fullmatch(
        r"undo(?: (?:last )?(?:change|edit))?|cancel (?:edit|changes?)|撤销(?:修改)?|取消修改|恢复原方案",
        raw,
    ):
        if current.previous:
            return Edit(current.previous.plan, "restore_bundle")
        raise Ambiguous(say("There is no pending edit to undo.", "目前没有待撤销的修改。"))
    if re.fullmatch(
        r"compare bundles?|show (?:the )?trade-?offs?|why this bundle|对比方案|比较方案|为什么这样搭",
        raw.strip("?？"),
    ):
        return Edit(current.current.plan, "explain_tradeoff")
    if re.fullmatch(
        r"(?:(?:use|choose|show|get me) )?(?:(?:the|a) )?(?:cheapest|cheaper|lowest price) (?:bundle|plan)|便宜一点的组合|更便宜的方案|最低价方案|最便宜的方案|选最低价方案",
        raw,
    ):
        return Edit(current.current.plan, "choose_cheapest")
    if re.fullmatch(r"(?:use |show )?(?:best match|recommended bundle)|推荐方案|重新优化", raw):
        return Edit(
            current.current.plan, "optimize_bundle", frozenset(range(len(current.current.plan.slots)))
        )
    if re.fullmatch(r"(?:un)?lock (?:everything|all(?: items)?)|全部(?:解锁|锁定)", raw):
        unlocking = raw.startswith("unlock") or "解锁" in raw
        current_plan = current.current.plan
        if not unlocking and not current.current.ids:
            raise Ambiguous(say("Choose a set before locking it.", "请先选择一套可锁定的商品。"))
        slots = tuple(
            replace(s, locked=None if unlocking else current.current.ids[i])
            for i, s in enumerate(current_plan.slots)
        )
        return Edit(replace(current_plan, slots=slots), "unlock_item" if unlocking else "lock_item")

    return None


def _remove(old, named, text, req):
    say = req.say
    existing = old.slots
    refs = positions(text, len(existing))
    candidates = [i for i, s in enumerate(old.slots) if s.article in named or i + 1 in refs]
    if (
        len(candidates) != 1
        or len(existing) <= 2
        or any(i not in range(1, len(existing) + 1) for i in refs)
    ):
        raise Ambiguous(say("Remove one item and leave at least two.", "请移除一件商品并至少保留两件。"))
    if old.slots[candidates[0]].locked:
        raise Ambiguous(say("Unlock that item before removing it.", "请先解锁要移除的商品。"))
    if _money(text, req) or _JOIN.search(text):
        raise Ambiguous(say("Remove the item first, then edit the budget.", "请先移除商品，再调整预算。"))
    return Edit(
        replace(old, slots=tuple(s for i, s in enumerate(old.slots) if i not in candidates)),
        "remove_item",
    )


def _relationships(plan, clauses, say):
    hard = " ".join(c.partition("prefer ")[0] for c in clauses)
    soft = " ".join(c.partition("prefer ")[2] for c in clauses)
    updated = False
    for same, distinct, attr in (
        ("monochrome", "distinctcolors", "color"),
        ("samebrand", "distinctbrands", "brand"),
    ):
        if (same in hard and distinct in hard) or (same in soft and distinct in soft):
            raise Ambiguous(say("Choose matching or distinct items.", "请明确是要求相同还是不同。"))
        if same in hard or distinct in hard or f"independent{attr}s" in hard:
            plan = replace(plan, **{f"same_{attr}": same in hard, f"different_{attr}s": distinct in hard})
            updated = True
        if same in soft or distinct in soft or f"independent{attr}s" in hard:
            plan = replace(
                plan,
                prefer_matching=(plan.prefer_matching - {attr}) | ({attr} if same in soft else set()),
                prefer_distinct=(plan.prefer_distinct - {attr}) | ({attr} if distinct in soft else set()),
            )
            updated = True

    return plan, updated


def _target(group, clause, slots, fresh, money, say):
    """Resolve positions against the list as edited so far. Switch one article type atomically."""
    existing = [s.article for s in slots]
    refs = positions(clause, len(slots)) if not fresh and not (money and clause.isdecimal()) else []
    if "shoes" in clause and not group and not fresh:
        group = [a for a in existing if a.endswith("_shoes")]
    if re.search(r"\bbags?\b", clause) and not group and not fresh:
        group = [a for a in existing if a.endswith("_bag") or a in {"backpacks", "handbags"}]
    switch = False
    if (
        not fresh
        and group
        and group[-1] not in existing
        and re.search(r"\b(swap|switch|change|replace)\b", clause)
    ):
        if len(group) == 2 and group[0] in existing and not refs:
            index = existing.index(group[0])
        elif len(group) == 1 and len(refs) == 1 and 1 <= refs[0] <= len(slots):
            index = refs[0] - 1
        else:
            raise Ambiguous(say("Which item should it replace?", "想用它替换第几件？"))
        if slots[index].locked:
            raise Ambiguous(say("Unlock that item first.", "请先解锁该商品。"))
        existing[index] = group[-1]
        slots[index] = Slot(group[-1])
        group = [group[-1]]
        switch = True
    if len(group) > 1 or len(refs) > 1 or (group and group[0] not in existing):
        raise Ambiguous(say("Which item number should I change?", "请指明要修改的商品编号。"))
    pos = existing.index(group[0]) if group else refs[0] - 1 if refs else None
    if pos is not None and (not 0 <= pos < len(slots) or refs and pos != refs[0] - 1):
        raise Ambiguous(say("Use a number from this bundle.", "请使用当前方案中的编号。"))

    return pos, switch


def _operate(slot, op, pos, pid, catalog, cheaper, edits, say):
    if op in {"unlock", "unpin"}:
        return replace(slot, locked=None), "unlock_item"
    if op in {"keep", "pin", "lock"}:
        if not pid:
            raise Ambiguous(say("Choose a set before locking an item.", "请先选择一套商品。"))
        return replace(slot, locked=pid), "lock_item"

    if slot.locked:
        raise Ambiguous(say(f"Unlock #{pos + 1} before replacing it.", f"请先解锁第 {pos + 1} 件。"))
    if not pid and (cheaper or not edits):
        raise Ambiguous(say("There is no selected item to swap.", "当前没有可替换的商品。"))
    if cheaper:
        price = catalog[pid]["price"]
        if slot.filters.max_price is None or price <= slot.filters.max_price:
            slot = replace(slot, filters=replace(slot.filters, max_price=price, max_inclusive=False))
    elif pid and (not edits or op in {"replace", "swap", "another", "different"}):
        slot = replace(slot, omitted=slot.omitted | {pid})
    return slot, "replace_item"


def _cap(plan, money, clause, say):
    if "decreasebudget" not in clause and "increasebudget" not in clause:
        return money
    if plan.budget is not None:
        new = plan.budget + (-money[0] if "decreasebudget" in clause else money[0])
        if 0 <= new <= 9999999999:
            return new, plan.strict
    raise Ambiguous(say("Please specify the new total budget in USD.", "请直接给出新的美元总预算。"))


def _check_types(raw, clauses, names, vocab, say):
    """Fail closed on a requested article the catalog cannot resolve."""
    multiple = r"(?<![#.$\d])\b(?:two|three|four|five|six|seven|eight|nine|ten|[2-9]|[1-9]\d+)"
    if re.search(
        multiple + r" (?:items? |products? |pairs? )?(?:(?:of |from )?each|per (?:kind|category|type))\b",
        raw,
    ):
        raise Ambiguous(say("Request one of each product type.", "每个品类只能选一件商品。"))
    quantity = re.compile(multiple + r" (?:pairs? of )?")
    for clause, group in zip(clauses, names, strict=True):
        words = re.sub(r"[^a-z0-9]+", " ", clause)
        if len(group) > 1 or any(
            quantity.search(clause, 0, match.start())
            for match in vocab.article_pattern.finditer(words)
            if not re.search(r"\b(?:under|at most|budget|total)\b", words[: match.start()])
        ):
            raise Ambiguous(say("Request one of each product type.", "每个品类只能选一件商品。"))
        if not group and re.search(r"\b(?:shoes?|bags?)\b", clause):
            raise Ambiguous(
                say(
                    "Please repeat the list with specific types, such as running shoes or a backpack.",
                    "请写出完整清单，并明确鞋或包的种类，例如运动鞋、休闲鞋、双肩包。",
                )
            )
        if not group and re.match(
            r"^(?:a|an|one) (?!budget|total|maximum|minimum|limit|set|bundle)\w+", clause
        ):
            raise Ambiguous(
                say(
                    f"I couldn't identify “{clause}”. Please repeat the complete list.",
                    "有一个品类未识别，请重新列出完整清单。",
                )
            )
    # Normalization removes unknown Chinese nouns. Retain the original item boundaries here.
    for segment in re.split(r"[,，；;。]", raw):
        parts = re.split(
            r"[、+&和与]|(?<!增)(?:再)?加(?:上)?(?!起来|在?(?:一起|一块儿?)(?!手表)|价|入)", segment
        )
        for part in parts:
            if _ONE_PER_TYPE.fullmatch(part.strip()):
                continue
            if (
                (
                    "、" in segment
                    or ("加" in segment and len(parts) > 1)
                    or re.search(r"一[个件顶双条副块]", part)
                )
                and re.search(r"[\u4e00-\u9fff]", part)
                and not _text(part)
            ):
                raise Ambiguous(
                    say(
                        "Please repeat the list with all product types.",
                        "有一个品类未识别，请重新列出完整清单。",
                    )
                )


def parse(req: Request, current: Bundle | None, vocab: CatalogVocabulary, catalog) -> Edit | None:
    raw = req.raw.strip().lower()
    if (
        not current
        and len(req.changes.subcategories) < 2
        and not re.search(
            r"\b(?:bundle|hats?|sneakers?)\b|总价|总预算|合计|一套|组合|腰带|皮带|袜子|运动裤|围巾|高跟鞋|手套|领带|[+、]",
            raw,
        )
    ):
        return None
    text = _text(raw)
    # In a new list, 再加 between two product nouns joins two slots.
    # Preserve the leading add command when editing an existing list.
    if not current and "再加" in raw:
        text = re.sub(r"(?<=\w) add (?=[a-z])", " and ", text)
    if (not current or not _OPERATION.search(text)) and not re.search(
        r"\b(?:to (?:go|wear) with|with (?:my|our|your|his|her))\b", text
    ):
        text = _join_items(text, vocab)
    clauses = list(_clauses(text))
    names = [_articles(c, vocab) for c in clauses]
    articles = [a for group in names for a in group]
    named = set(articles)
    bundle_word = bool(re.search(r"\bbundles?\b", text))
    if not current:
        if re.search(r"\b(?:versus|vs|rather than|instead of|to (?:go|wear) with|to match my)\b", text):
            return None
        if " or " in text and sum(bool(_articles(part, vocab)) for part in text.split(" or ")) > 1:
            return None
        # Repeating a product type around multiple item references is not
        # sufficient authority to create a new shopping list.
        if not bundle_word and len(named) == 1 and len(req.refs) > 1:
            return None
        if len(articles) < 2 and not bundle_word:
            return None
        if not bundle_word and (not _JOIN.search(text) or req.changes.excluded_subcategories):
            return None
    say = req.say
    if _NEGATED_CHANGE.search(raw.replace("’", "'")):
        raise Ambiguous(
            say(
                "Please specify the items or budget you want to use.",
                "请明确要使用的商品或预算，原方案未更改。",
            )
        )
    if current:
        command = _command(current, raw, say)
        if command is not None:
            return command

    old = current.current.plan if current else None
    existing = [s.article for s in old.slots] if old else []
    adding = current and re.match(r"^(?:please )?(?:add|include)\b", text) and named
    removing = (
        current
        and re.match(r"^(?:please )?(?:remove|drop)\b", text)
        and (named or positions(text, len(existing)))
    )
    if removing and not req.clear:
        return _remove(old, named, text, req)
    if adding:
        if len(articles) != 1 or named.intersection(existing) or len(existing) >= MAX_ITEMS:
            raise Ambiguous(
                say("Add one new type, up to four items in total.", "请添加一个新品类，最多四件。")
            )
        existing.append(articles[0])
        old = replace(old, slots=(*old.slots, Slot(articles[0])))
    fresh = (
        not current
        or "new bundle" in text
        or (
            len(named) >= 2
            and not _OPERATION.search(text)
            and not req.refs
            and not re.search(r"\b(?:make|same)\b", text)
        )
    )
    if current and len(named) == 1 and not named.intersection(existing) and not _OPERATION.search(text):
        return None
    if fresh:
        _check_types(raw, clauses, names, vocab, say)
        if not 2 <= len(articles) <= MAX_ITEMS or len(articles) != len(named):
            raise Ambiguous(
                say(
                    "Name two to four different product types, one item each.",
                    "请列出 2 至 4 个不同品类，每类选一件。",
                )
            )
        plan = Plan(tuple(Slot(a) for a in articles))
    else:
        plan = old

    if re.search(
        r"(?<!第)[两二三四五六七八九十]\s*[个件顶双条副](?!总|合|加|共|一共|都|商品|算(?:在)?一起)",
        raw,
    ):
        raise Ambiguous(
            say("Separate the items and request one of each type.", "请分开列出各个品类，每类一件。")
        )
    saved = (current.previous or current.current) if current and not fresh else None
    ids = dict(zip((s.article for s in saved.plan.slots), saved.ids)) if saved else {}
    action = "plan_bundle" if fresh else "add_item" if adding else "replan_bundle"
    draft = _edit_clauses(plan, action, names, clauses, ids, vocab, catalog, req)
    if draft:
        return draft
    if (
        current
        and not bundle_word
        and (req.changes.subcategories or re.search(r"\b(?:show|find|search|look for)\b", text))
    ):
        return None
    raise Ambiguous(
        say("Tell me the total budget or name an item to change.", "请提供总预算，或指明要修改的商品。")
    )


def _edit_clauses(plan, action, names, clauses, ids, vocab, catalog, req):
    say = req.say
    text = " ".join(clauses)
    fresh = action == "plan_bundle"
    slots = list(plan.slots)
    touched = set()
    actions = []
    plan, updated = _relationships(plan, clauses, say)
    if updated and "prefer " in text:
        touched.update(range(len(slots)))
    new_cap = None
    carry = None
    # In "背包和帽子保留", the verb applies to both consecutive nouns.
    if not fresh:
        for i in reversed(range(1, len(clauses))):
            verb = re.search(r"\b(lock|unlock|keep)$", clauses[i])
            if verb and clauses[i - 1] in vocab.articles:
                clauses[i - 1] += " " + verb[0]
    last_item = max((i for i, group in enumerate(names) if group), default=None)
    for idx, (group, clause) in enumerate(zip(names, clauses, strict=True)):
        # A bare number after "lock 1 and ..." is a position. A standalone
        # numeric turn is a reply to a budget question.
        numeric_ref = clause.isdecimal() and len(clauses) > 1
        money = None if numeric_ref else _money(clause, req)
        pos, switch = _target(group, clause, slots, fresh, money, say)
        per_item = money is not None and (
            "each" in clause
            or (
                not fresh
                and pos is not None
                and not re.search(r"\b(?:budget|total)\b|总价|合计|预算", req.raw.lower())
                and re.search(r"\b(?:under|below|at most|less than)\b", clause)
            )
        )
        if money is not None and not per_item:
            if new_cap is not None:
                raise Ambiguous(
                    say(
                        "Use one total cap and mark per-item limits with ‘each’.",
                        "请使用一个总预算，单件限价请注明“单价”。",
                    )
                )
            new_cap = _cap(plan, money, clause, say)
            updated = True

        # A soft preference must not turn into a filter on the final noun.
        hard, _, soft = clause.partition("prefer ")
        if (
            carry == "exclude"
            and pos is None
            and not money
            and not soft
            and (vocab.color_pattern.fullmatch(hard) or vocab.brand_pattern.fullmatch(hard))
        ):
            hard = "exclude " + hard
        elif (
            carry
            and carry != "exclude"
            and pos is not None
            and not _OPERATION.search(hard)
            and not money
            and not re.search(r"\b(?:cheap|cheaper|less expensive|make)\b", hard)
        ):
            hard = carry + " " + hard
        carry = None
        if soft:
            wish = _attributes(soft, vocab)
            if wish.colors or wish.brands:
                plan = replace(
                    plan,
                    prefer_colors=wish.colors or plan.prefer_colors,
                    prefer_brands=wish.brands or plan.prefer_brands,
                )
                touched.update(range(len(slots)))
                updated = True

        attrs = _attributes(hard, vocab)
        if attrs.excluded_colors or attrs.excluded_brands:
            carry = "exclude"
            plan = replace(
                plan,
                excluded_colors=plan.excluded_colors | attrs.excluded_colors,
                excluded_brands=plan.excluded_brands | attrs.excluded_brands,
            )
            attrs = replace(attrs, excluded_colors=frozenset(), excluded_brands=frozenset())
            updated = True
        clear = "any color" in hard or "any brand" in hard
        edits = attrs != Constraints() or clear or "any price" in hard or bool(per_item)
        if pos is None and clear:
            if "any brand" in hard:
                plan = replace(plan, excluded_brands=frozenset(), same_brand=False, different_brands=False)
            if "any color" in hard:
                plan = replace(plan, excluded_colors=frozenset(), same_color=False, different_colors=False)
        if pos is None and edits and not clear and not re.search(r"\b(?:all|both|each)\b", clause):
            raise Ambiguous(
                say("Which item needs that filter? Give its number.", "请指明这个条件适用于第几件。")
            )
        if edits:
            for index in range(len(slots)) if pos is None else [pos]:
                slots[index] = _slot_update(slots[index], attrs, hard, money if per_item else None)
                touched.add(index)
            if fresh and per_item and idx == last_item and text.count("each") == 1:
                # A single trailing "each" scopes the price, never the final item's color.
                for index, slot in enumerate(slots):
                    if index != pos:
                        slots[index] = _slot_update(slot, Constraints(), "", money)
            updated = True

        operation = _OPERATION.search(hard)
        cheaper = bool(re.search(r"\b(?:cheap|cheaper|less expensive)\b", hard))
        if not fresh and (operation or cheaper):
            op = operation[0] if operation else "change"
            if pos is None:
                if money or "same budget" in hard:
                    continue
                raise Ambiguous(say("Which item number should I change?", "请指明要修改的商品编号。"))
            pid = ids.get(slots[pos].article)
            slots[pos], tool = _operate(slots[pos], op, pos, pid, catalog, cheaper, edits or switch, say)
            if tool == "replace_item":
                touched.add(pos)
            else:
                carry = op
            if tool not in actions:
                actions.append(tool)
            updated = True

    if "preserverest" in text:
        if not touched or not ids:
            raise Ambiguous(say("Which item should change?", "请指明要更换的那一件。"))
        for i, slot in enumerate(slots):
            if i not in touched:
                slots[i] = replace(slot, locked=ids.get(slot.article))
    if new_cap is not None:
        plan = replace(plan, budget=new_cap[0], strict=new_cap[1])
    if not updated and action == "replan_bundle":
        return None
    if not actions:
        actions.append(action)
    return Edit(
        replace(plan, slots=tuple(slots)), actions[-1], frozenset(touched), fresh, tuple(actions[:-1])
    )
